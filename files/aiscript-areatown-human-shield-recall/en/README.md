# A Shield Battery That Calls Wounded Protoss Back

## What the video shows
- Act 1 (`[J]`): once the AI is attached to one battery, two Zealots, two Dragoons and an Arbiter with depleted shields, scattered in every direction, gather at the battery squad by squad and refill their shields.
- Act 2 (`[K]`): while it is off, units sent far away stay where they are; as soon as it is turned on they come back to the battery.
- Act 3 (`[L]`): killing, removing, or giving a battery to another player and back causes no trouble. A new Probe beside the minerals is not pulled into the town. A Probe stranded on an island across the water ties the battery up for a while, until that Probe's shields are full.

## Concepts
```
 Once at game start
   04 24 in the AI script tail (start_areatown · stop)
        │
        ▼ for each battery
 ① Wrap just 3×2 tiles ── run with the "PB3F" name over an 88×56 location around the battery
        │                 → a real town and building AI attach to that battery only
        ▼
 ② On and off          ── Main Order ID 156 on · 23 off
        │
        ▼ every 45 ticks while on
 ③ Calling the wounded ── first Protoss with low shields → battery runs Recharge Shields (Global)
        │                 → every wounded unit within 256×256 around it follows and recharges
        ▼
 ④ Cleanup             ── Kill, Remove and Give all leave cleanly through engine cleanup
```

### ① Wrap just 3×2 tiles — puts a single battery in the town
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

At game start, write two bytes, `0x04` (start_areatown) and `0x24` (stop), at a 4-byte-aligned spot after the end of the header in the buffer [AIScript pointer](reference.md#eud-68c104) points to, and back up the original `PB3F` start position.
- Check that the target is a Shield Battery (`172`) with Pylon power and at least 50 energy. Set a location of `±44 × ±28` pixels from the battery's center (88×56, within 96×64).
- Point `PB3F` at the tail, call `RunAIScriptAt` with the battery's owner as current player, and restore it in the same flow. `PB3F` is a name open to human slots too, so it runs even for a pure human player.
- `start_areatown` attaches a real town and building AI to the Shield Battery inside the location through the normal path, and the following `stop` returns the thread slot at once. Not a byte of global unit data changes.

```eps
function boxBattery3x2(loc, u) {
    if (isAliveUnit(u) == 0 || wread(u + 0x64) != 172) return 0;
    const bx = wread(u + 0x28);
    const by = wread(u + 0x2A);
    var x1 = 0;
    var y1 = 0;
    if (bx > 44) x1 = bx - 44;
    if (by > 28) y1 = by - 28;
    setloc(loc, x1, y1, bx + 44, by + 28);   // only the 88×56 around the battery
    return 1;
}
```

### ② On and off — switched by one order byte
→ Concept card: [Current order](concepts/current-order.md)

Right after the town attaches, the battery sits in its default idle order [Nothing 2 (Normal)](reference.md#dat-orders-23). So it has to be switched on separately.
- Two or three ticks after attaching, write `156` ([Script (Computer)](reference.md#dat-orders-156)) to [Main Order ID](reference.md#cunit-4d) and `0` to [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85) to turn it on.
- Writing `23` back (State `0`) stops the scan at once, so units the player sent far away are not pulled back.

```eps
function setBatteryRecallEnabled(u, on) {
    if (isAliveUnit(u) == 0 || wread(u + 0x64) != 172) return 0;
    if (on != 0) {
        bwrite(u + 0x4D, 156);   // Script (Computer)
        bwrite(u + 0x4E, 0);
        bwrite(u + 0x85, 0);
    } else {
        bwrite(u + 0x4D, 23);    // Nothing 2 (Normal)
        bwrite(u + 0x4E, 0);
    }
    return 1;
}
```

### ③ Calling the wounded — whole squads every 45 ticks
When a battery in order 156 has Pylon power and [Energy](reference.md#cunit-a2) of 50 or more (raw 12800 or more), it walks its owner's unit list from the front every 45 ticks.
- It looks for the first Protoss unit with no combat target and shields at 40 or below but under maximum. The shield test shifts the raw [Shield Points](reference.md#cunit-60) value right by 8 bits and checks for 40 or less, which means a raw value of 10495 or less.
- When found, the battery gives itself [Recharge Shields (Global)](reference.md#dat-orders-67). On the next tick that order gives [Follow](reference.md#dat-orders-49) to every wounded Protoss within ±128 pixels on each axis around that unit — a 256×256 square. When Follow starts, units that meet the recharge check switch straight to [Recharge Shields (Unit)](reference.md#dat-orders-66) and move up to the battery to recharge; if the battery has 0 energy or their shields are full at that moment, they stay on Follow and return to their default order within 96 pixels of the battery.

### ④ Cleanup — rides the engine's own cleanup path
Because it follows the real town and building AI structures, when the battery leaves through `KillUnit`, `RemoveUnit` or `GiveUnits`, the engine's cleanup returns the building AI and the empty town slot too. No separate detach step is needed.

## Caveats
- **Put only the battery in the location.** If a Probe, Nexus or other building overlaps, it joins the town as well, and the town AI drags Probes off to mine every 60 game seconds. Wrap only the battery's footprint (within 96×64) and place Pylons inside power range but outside the location.
- **One stranded wounded unit can tie up the battery.** The battery checks from the front of the unit list (most recently created first) and passes human units without checking whether a recharge was already tried. If a wounded Protoss trapped behind water or cliffs is at the front, it calls only that one unit every 45 ticks. Clear it by switching off (`23`), restoring that unit's shields (full or above 40), or using air units.
- **The buffer is shared by all players.** Always restore the 4-byte `PB3F` start position within the same tick. Use only player numbers below 8 (P1–P8), and call it only in synced code outside local branches.
- **Never read or write a unit's [AI Data](reference.md#cunit-134) field.** It causes an access error.
