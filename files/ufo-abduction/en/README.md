# Fighters That Abduct Ground Units

## What the video shows
- `[Q]`: a Wraith skims over a neutral Khaydarin Crystal on the ground in the middle, snatches it and carries it to the sky on the right. The crystal disappears from the ground and flies hanging under the Wraith.
- `[W]`: a Battlecruiser abducts an enemy Medic the same way.
- `[E]`: when the Goliaths on the right shoot the fighters down, the abducted crystal and Medic come down alive right where the fighters fell.

## Concepts
```
 ① Worker bit       ── setting worker flag 0x08 on a fighter type makes it a carrier that picks up power-ups
 ② Abduction order  ── giving the target the power-up idle order makes it find a worker within 24 pixels and get picked up
        │               the target is hidden and a carry graphic hangs under the fighter
        ▼ when the fighter is shot down
 ③ Return on shoot-down ── death cleanup drops what it carried at the crash point and gives the power-up idle order again
        │                  wait on the queue timer until it is unhidden, then switch to a normal order
 ④ Emergency cleanup ── if the target dies first, the engine leaves the carrier's slot set, so a trigger clears it
```

### ① Worker bit — turns a fighter into a power-up carrier
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md) · [Images and iscript](concepts/iscript.md)

Set the worker bit `0x08` in the carrier type's [Units.dat - Advanced Flags](reference.md#eud-664080). Once at map start is enough.
- To position the carry graphic, the engine reads the special overlay coordinate table of the carrier's main image ([Images.dat - Special Overlay](reference.md#eud-667b00)) without a NULL check. Leaving out stock workers, resource buildings and turrets that cannot be controlled alone, only 15 carriers have this table.
- 9 air: Wraith (`8`, `21`), Science Vessel (`9`, `22`), Battlecruiser (`12`, `27`, `28`, `29`, `102`). 6 ground: Goliath (`3`, `17`), Siege Tank (`5`, `23`, `25`, `30`). Giving the worker bit to any other unit and letting it pick something up crashes the game at once.

The abducted unit's carry graphic is image number type `+ 177` (`958` for `128`, `959` for `129`). Setting that image's [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` keeps the carrier's movement and attack animations from spreading to it.

Workers run away when hit while idle. To stop that, set the values of [Guard (Normal)](reference.md#dat-orders-2) and [Guard (Player)](reference.md#dat-orders-3) to `0` in [Orders.dat - Can Flee When Attacked](reference.md#eud-664c80).

### ② Abduction order — the target gets itself picked up
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

When the target's [Order Queue Timer](reference.md#cunit-85) is `0`, [Idle (Power-Up)](reference.md#dat-orders-97) searches a 24-pixel square radius for a worker (`0x08` in [Units.dat - Advanced Flags](reference.md#eud-664080)) of any owner (except the flag `215`) that meets these conditions:
- Completed, not burrowed, not a hallucination, and with an empty carry slot (the [Vulture - Spider Mines](reference.md#cunit-c0) slot).
- When one is found, the target moves to the hidden list and gets [Nothing 2 (Normal)](reference.md#dat-orders-23). The carrier's carry slot gets the target, the target's [Silo - Ready](reference.md#cunit-d4) slot gets the carrier, `0x04` is set in the carrier's [Resource Type](reference.md#cunit-e0), and the carry graphic is attached to the carrier's sprite.

The trigger gives the order once the fighter is within 22 pixels of the target (a margin inside the engine's 24). Before that, it writes the ground position to drop at if shot down over unlandable ground (cliffs, water) into the target's [Resource - Resource Count](reference.md#cunit-d0) slot. That field can only be written while the unit is a power-up type, so for non-power-up targets, briefly switch the type to Khaydarin Crystal (`219`) and back within the same trigger.

```eps
function triggerAbduction(carrier, vic, retX, retY) {
    if (isInAbductRange(carrier, vic) == 0) return 0;      // within 22 pixels?
    const orig = wread(vic + 0x64);
    const isPwr = dwread(0x664080 + orig * 4) & 0x800;     // already a power-up?
    if (isPwr == 0) wwrite(vic + 0x64, 219);               // Unit Type: briefly a crystal
    dwwrite(vic + 0xD0, (retX & 0xFFFF) | ((retY & 0xFFFF) << 16)); // drop position
    if (isPwr == 0) wwrite(vic + 0x64, orig);              // restore
    bwrite(vic + 0x4E, 0);                                 // Main Order State
    bwrite(vic + 0x85, 0);                                 // Order Queue Timer: search now
    bwrite(vic + 0x4D, 97);                                // Main Order ID: Idle (Power-Up)
    return 1;
}
```

### ③ Return on shoot-down — comes down alive where it fell
→ Concept card: [Current order](concepts/current-order.md)

When the carrier is shot down or removed with `RemoveUnit`, death cleanup moves the target in the carry slot to the crash point (or to the stored position if the ground there is unlandable), gives it [Idle (Power-Up)](reference.md#dat-orders-97) again, and clears the carrier's [Resource Type](reference.md#cunit-e0) and carry slot.
- While carrying, write `8` to the target's [Order Queue Timer](reference.md#cunit-85) every frame.
- Right after the order changes, this timer resets to `0`. The watching trigger refills it with `8` when it sees `0`, delaying the next abduction. At the moment the unit comes down this timer has no effect, so if another carrier's collision box reaches within 24 pixels of it on any side, the unit is picked right back up.
- While the order unhides the unit in hidden-unit processing, `8` does not count down; on the first frame after the unit joins the visible list it becomes `7`. That value tells you the return is complete.
- Then set [Order Target X](reference.md#cunit-58) / [Y](reference.md#cunit-5a) to the current position, write `0` to [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85), and give [Guard (Player)](reference.md#dat-orders-3) or [Hold Position (Normal)](reference.md#dat-orders-107) to make it a normal unit again.

### ④ Emergency cleanup — when the target dies first
If a non-power-up target dies or is removed while being carried, the engine does not clear the carrier's carry slot. When the carrier later dies, it reads the dead unit and the game crashes.
- Every frame, check that the target in the carry slot is alive; if it has died, clear the carrier's side directly.
- Writing [Resource Type](reference.md#cunit-e0) through EUD also overwrites the [Visibility Status](reference.md#cunit-e4) right after it. So back up the visibility field first, clear the carry mark, restore the visibility field, then clear the carry slot.
- Reading the carrier from the target's side (the [Silo - Ready](reference.md#cunit-d4) slot) also needs the type briefly switched to `219` for non-power-ups.

```eps
function abortAbduction(carrier) {
    const vis = dwread(carrier + 0xE4); // back up Visibility Status
    dwwrite(carrier + 0xE0, 0);         // Resource Type: clear the carry mark
    dwwrite(carrier + 0xE4, vis);       // restore the overwritten visibility field
    dwwrite(carrier + 0xC0, 0);         // clear the carry slot
}
```

## Caveats
- **All three tables changed are shared by all players.** Fighters with the worker bit run when hit, do not retaliate when nearby allies are hit, and count as workers for the AI, for every player. Wraiths and Battlecruisers have [Units.dat - Right-click Action](reference.md#eud-662098) `1`, so right-clicking resources does not make them harvest. [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) is shared per image, so avoid targets whose image overlaps one used by stock buildings, and the flee suppression applies to every player's workers, including SCVs, Drones and Probes.
- **Use only the 15 carriers with a special overlay.** Units without that table, such as the Dropship (`11`) and Shuttle (`69`), crash the game the moment they pick something up, so filter them out.
- **Filter targets too.** Exclude types that read a shared field differently on death (Ghost line `1`, `16`, `99`, `100`, `104`, Nuclear Silo `108`, Hatchery line `131`–`133`, Nydus Canal `134`, Pylon `156`), buildings (`0x01`), air (`0x04`), workers (`0x08`), subunits (`0x10`), resources (`0x2000`), transports ([Units.dat - Transport Space Provided](reference.md#eud-660988) > 0) and burrowed units (`0x10` in [Status Flags](reference.md#cunit-dc)). A non-power-up target's carry graphic is not removed beforehand on a shoot-down and receives the `Death` animation directly, so also exclude the four types that lack it: Egg (`36`), Zergling (`37`), Hydralisk (`38`) and Hunter Killer (`53`).
- **Run the emergency cleanup every frame.** Split conditions so a single `RemoveUnitAt` never catches the carrier and the target together.
- **Restore the tables only when nothing is being carried.** The watching trigger recognizes carriers by the worker bit, so restoring it while a carrier of that type is mid-abduction leaves its carry slot unguarded. Return all three tables to their original values when no carrier is carrying anything.
