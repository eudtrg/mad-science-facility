# Hero Temple Warped In by High Templar

## What the video shows
- Pressing the High Templar's warp button brings up a 4×3 grid like stock building placement. Water and ground outside the power field turn red and are refused; clicking inside the blue field goes through the warp anchor, blue hologram and warp flash until the Temple is complete.
- Selecting the Temple shows a Train Fenix button and a Cancel button on its command card. The first Fenix fights the Zerglings on the right.
- While the second Fenix trains, destroying the pylon (`[K]`) unpowers the Temple and training stops; rebuilding the pylon (`[J]`) restores power and the rest of the training finishes.

## Concepts
```
 ① Two-stage setup      ── the High Templar summons a building (the Temple); the Temple trains Fenix
        │
        ▼
 ② Three permissions    ── player availability · unit requirements · order requirements
        │                    the engine checks on its own who may build what
        ▼
 ③ Two command cards    ── a warp button on the High Templar, train/cancel on the empty Temple card
        │
        ▼
 ④ Fitting the Temple   ── requires-power flag · 4×3 size · Gateway script
                             warp-in, unpower and repower animations run without stalling
```

### ① Two-stage setup — why the hero is not summoned directly
Order 31 ([Build (Probe)](reference.md#dat-orders-31)) is the order a Probe uses to summon a Protoss building. The summoned structure finishes its warp-in under Order 48 ([Building Is Constructed (Protoss)](reference.md#dat-orders-48)).
- If the unit this order creates is a non-building, with the building bit of [Units.dat - Advanced Flags](reference.md#eud-664080) off, it is linked into the hidden unit list instead of the active list. Order 48's construction loop then never runs.
- If instead a combat unit gets the building bit, the completion step calls the Built (16) animation, and no stock combat unit has it.
- So the High Templar summons a real building, the Protoss Temple (`174`), and the hero Fenix (`77`) is trained by that Temple with the secondary order [Train (Normal)](reference.md#dat-orders-38). Both stages are flows the engine already runs.

### ② Three permissions — who builds what
→ Concept card: [Requirement table](concepts/unit-reqs.md)
- **Player availability**: the campaign Temple and hero Fenix have stock availability `0`, so their buttons stay hidden and build and train commands are refused. Write `1` to the `player * 228 + unit` cell of [Player Units available](reference.md#game-18c).
- **Unit requirements**: neither unit has a stock requirement entry, so the check always fails. Find the 8 words used by the Scourge (`47`) entry in [Unit Reqs data](reference.md#eud-514178) and split them into two entries: the Temple needs "current unit is High Templar", Fenix needs "current unit is Temple". It ends exactly within the 8 words, so nothing past it is overwritten.
- **Order requirements**: in stock, Order 31 only allows the Probe (`64`). Find the 10-word slot of the unused Order 155 ([Unknown CTF COP 2](reference.md#dat-orders-155)) in [Order Req Data](reference.md#eud-514cf8) and turn it into "Order 31: current unit is Probe or High Templar". The last three words keep a short Order 155 entry (`0x009B, 0xFF17, 0xFFFF`). This avoids two `0xFFFF` in a row, which would make later orders lose their positions, and leaves the Probe's stock building intact.

Requirement positions are filled by scanning the table at the first check, so these writes must finish before that first check for the new entries to be picked up.

```eps
// Split the Scourge entry's 8 words into Temple and Fenix entries
wwrite(uSlot + 0,  174); wwrite(uSlot + 2,  0xFF02); // Temple: current unit is
wwrite(uSlot + 4,  67);  wwrite(uSlot + 6,  0xFFFF); //         High Templar
wwrite(uSlot + 8,  77);  wwrite(uSlot + 10, 0xFF02); // Fenix: current unit is
wwrite(uSlot + 12, 174); wwrite(uSlot + 14, 0xFFFF); //        Temple
```

### ③ Two command cards — the High Templar's and the Temple's
→ Concept card: [Command card](concepts/button-set.md)
- Replace the 6th button of the High Templar's button set (Hallucination, position 8) with a Temple warp button. That button is a fixed entry inside [Button Set Records (98 sets)](reference.md#buttons-sets-summary) (global address `0x516EDC`). Its visibility condition and action are copied from the Probe's Protoss building buttons. Pressing it opens the stock placement ghost with the blue power field, and clicking issues Order 31 through a synced build command.
- The stock Temple command card is empty. Build two buttons in free space inside the button data area (fixed global address `0x517AB8`, 40 bytes). Position 1 trains Fenix with the same condition and action as the Gateway's train buttons, and position 9 takes the Gateway's Cancel button.
- Write the button count `2` and this array's location into the Temple's [s_button Offset](reference.md#eud-5187e8) row, then write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the card right away.
- To summon it from a trigger instead of the button, write the Temple's ID into the queue cell that the High Templar's or Probe's [Build Queue Slot](reference.md#cunit-a4) points to, write tile-aligned coordinates (offset by half a tile on odd-tile sides) to [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a), and set [Main Order ID](reference.md#cunit-4d) to `31`.

### ④ Fitting the Temple — power, size and script
→ Concept card: [Images and iscript](concepts/iscript.md)
- **Requires power**: add the requires-power bit `0x00080000` to the Temple's [Units.dat - Advanced Flags](reference.md#eud-664080), keeping the building bit. Placement then checks for a pylon field, and once built, the Temple gets the unpowered bit when its pylon dies, pausing training until the pylon returns. The unpowered state shows in the unit's [Status Flags](reference.md#cunit-dc).
- **4×3 size**: the buffer holding the placement grid is fixed at 6 tiles wide, so the stock Temple's 7×3 spills into the next row. Set [Units.dat - Building Dimensions](reference.md#eud-662860) to 128×96 (4×3 tiles, same as a Gateway) and [Units.dat - Unit Dimensions](reference.md#eud-6617c8) to L48·T32·R48·B40. The grid stays clean and Fenix gets an exit.
- **Gateway script**: the Temple image's (`207`) stock script (`189`) only goes up to animation 20, leaving WarpIn (21), Disable (24) and Enable (27) empty. Left alone, a rock appears when warp-in ends or when power drops or returns. Set [Images.dat - Iscript ID](reference.md#eud-66ec48) to the Gateway script `173`. It uses only frame 0 of the graphic and has all of `0, 1, 16, 19, 20, 21, 24, 27`, so warp-in, training, unpower, repower and death all run cleanly.
- Warp-in and training speed are set by the Temple and Fenix cells of [Units.dat - Build Time](reference.md#eud-660428).

```eps
const flagsAddr = 0x664080 + 174 * 4;
dwwrite(flagsAddr, dwread(flagsAddr) | 0x00080000);   // requires power
dwwrite(0x662860 + 174 * 4, 128 + 96 * 65536);        // placement 4x3 tiles
dwwrite(0x6617C8 + 174 * 8,     48 + 32 * 65536);     // collision L, T
dwwrite(0x6617C8 + 174 * 8 + 4, 48 + 40 * 65536);     // collision R, B
dwwrite(0x66EC48 + 207 * 4, 173);                     // Temple image -> Gateway script
```

## Caveats
- **Almost every setting is shared by the whole map.** Both requirement tables, the Temple's advanced flags, placement size, collision box and build time, the Temple image script, the High Templar button and the Temple command card apply to all players and every unit of those types. Only availability is per player, so only players with it turned on can use the warp and train buttons.
- **Initialize once in `onPluginStart()`, before the first requirement check.** No Protoss Temple may be on the map yet. Once a check has run, positions are already filled and the new entries are not picked up.
- **The Scourge loses its requirement entry.** Its slot is overwritten entirely, so Scourges cannot be built on that map.
- **The High Templar loses Hallucination.** The warp button takes position 8. Psionic Storm, Archon Merge and the Probe's stock building stay as they were.
- **Keep the Temple's placement size at 6 tiles wide or less.** Wider, the placement grid corrupts the next row, and if the collision box does not match the placement size, Fenix cannot get out. Without the script swap, a rock appears right away at warp-in completion and at power loss or recovery.
