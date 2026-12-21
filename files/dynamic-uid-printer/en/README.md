# A Unit Printer That Copies Buffs Too

## What the video shows
The printer in the middle (a twin-hatch graphic) prints one unit each time `[J]` is pressed, and the printed unit walks to a display spot beside it.

- A Battlecruiser, a Zealot and an Ultralisk come out in turn, all three wrapped in Defensive Matrix. The shield graphic fits each unit's size.
- After `[K]` turns matrix copying off, the next Dragoon comes out bare.

## Concepts
```
 ① Printer setup       ── swap the Civilian graphic to twin-hatch image 56, which has a two-point .lob
        │
        ▼ for one frame per print
 ② Type swap and hatch ── set the printer's type to uid, turn on that type's twin flag, start Zerg Birth
        │
        ▼ twin-spawn branch
 ③ New unit, status copy ── create the uid unit at the second .lob point and copy the printer's status fields wholesale
        │
        ▼ next frame
 ④ Printer restore     ── type, command card, order and flag go back
```

### ① Printer setup — attach an image with two offset points
→ Concept card: [Images and iscript](concepts/iscript.md)
The twin-spawn routine reads two `.lob` offset points from the printer's primary image: it moves the printer to point 0 and creates the new unit at point 1. It never checks whether the `.lob` pointer is empty, so the printer carries stock image `56` (twin hatch), which has a two-point `.lob 57`.
- The printer is a Civilian (`15`). Follow [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) to its sprite (`226`), and set that sprite's [Sprites.dat - Image](reference.md#eud-666160) to `56`.
- Lock image `56` in [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0`. This stops it from entering animations `2..12`, which image 56 lacks, and leaving a rock on top of the unit.

### ② Type swap and hatch — for one frame the printer becomes the unit to print
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)
The Zerg hatch order [Zerg Birth](reference.md#dat-orders-41) runs every frame. When both the hatch-done bit (`4`) in [Order Signal](reference.md#cunit-4f) and `0x400` (two units in one egg) in that unit type's [Units.dat - Advanced Flags](reference.md#eud-664080) are on, it goes to the twin-spawn routine. The 42-pixel upward adjustment for air units is skipped on this path.
- Turn on `0x400` in the advanced flags of the unit number `uid` to print, for one frame only.
- Set the printer's [Unit Type](reference.md#cunit-64) to `uid`, then write hatch-done signal `4`, [Main Order State](reference.md#cunit-4e) `0` and [Main Order ID](reference.md#cunit-4d) `41`.
- Read the slot the new unit will take from [First Empty Unit](reference.md#eud-628438) beforehand.

```eps
// Start printing one uid unit with the printer (finishPrint restores it next frame)
function beginPrint(printer, uid) {
    savedFlags = dwread(0x664080 + uid * 4);           // global Units.dat - Advanced Flags
    savedBtnSet = wread(printer + 0x94);               // Button Set
    expectedNew = dwread(0x628438);                    // First Empty Unit
    dwwrite(0x664080 + uid * 4, savedFlags | 0x400);   // two units in one egg
    wwrite(printer + 0x64, uid);                       // Unit Type
    bwrite(printer + 0x4F, 4);                         // Order Signal: hatch done
    bwrite(printer + 0x4E, 0);                         // Main Order State
    bwrite(printer + 0x4D, 41);                        // Main Order ID: Zerg Birth
}
```

### ③ New unit, status copy — the printer's buffs carry over
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)
The twin-spawn routine creates and completes a new unit at point 1, of the printer's [Unit Type](reference.md#cunit-64) and owned by the same player. No `CreateUnit`, no location moves, no 228-way branch per unit type.
- For types with a turret subunit, such as the Siege Tank (`5`), the engine's creation routine also creates and attaches the turret.
- Right after completion, the engine copies the printer's whole block of status fields (Defensive Matrix, Stim Pack, Ensnare, Lockdown, Irradiate, Stasis, Plague, Maelstrom, Acid Spores) to the new unit and recalculates its movement speed.
- Stim Pack copies only its timer. For the other 8, a nonzero value calls the function that rebuilds the effect graphic, so the graphic matches the new unit's size (small, medium, large).
- So writing [Matrix Damage Absorption](reference.md#cunit-112) (absorb amount × 256) and [Matrix Timer](reference.md#cunit-114) (`1..255`) on the printer makes every printed unit come out with a matrix. Set the timer to `0` and units come out bare.

### ④ Printer restore — back to normal the next frame
The printer-side completion routine pairs the supply subtraction and addition in the `0x400` branch, so the printer's supply is not counted twice. However, it overwrites the printer's [Button Set](reference.md#cunit-94) with `uid`.
- The next frame, restore [Unit Type](reference.md#cunit-64) to the Civilian, [Button Set](reference.md#cunit-94) to the saved value and [Main Order ID](reference.md#cunit-4d) to `2` ([Guard (Normal)](reference.md#dat-orders-2)).
- Restore the `uid` entry of [Units.dat - Advanced Flags](reference.md#eud-664080) to its saved original value too. Zerglings and Scourge have `0x400` on by default, so write back the saved value instead of clearing the bit.
- Confirm the new unit by checking that the slot read in ② is alive and has type `uid`.

## Caveats
- **The tables used are shared by the whole map.** The Civilian sprite's (`226`) [Sprites.dat - Image](reference.md#eud-666160), image `56`'s [Images.dat - Use Full Iscript](reference.md#eud-66d4d8), and the `uid` entry of [Units.dat - Advanced Flags](reference.md#eud-664080) swapped for one frame are shared by all players and unit types. Every unit using the Civilian sprite takes on image 56, and a Zerg hatch of the same `uid` in that one frame is affected. Run it in the same frame for every player.
- **Always use stock image `56` for the printer.** The twin-spawn routine does not check the `.lob` pointer, so Zerg Birth with `0x400` on an ordinary unit image crashes at once.
- **Filter out `uid` values that must not be printed.** For the Scanner Sweep (`33`) and Map Revealer (`101`), the completion routine moves the printer itself from the visible unit list to the hidden list and breaks it. Also block types with the building (`0x1`), subunit (`0x10`) or critter/powerup (`0x800`) flags, the Nuclear Missile (`14`), Infested Duran (`104`), Disruption Web (`105`), traps and doors (`203` and up), and `228` and up.
- **The printer drifts a little and the completed count runs one high.** Each print moves the printer by `.lob` point 0 (about 13 pixels in X). That `uid`'s [Completed Unit Counts Table](reference.md#game-5cf4) value also counts one extra for the printer, so maps sensitive to `Command` conditions should use a helper player or correct the count.
