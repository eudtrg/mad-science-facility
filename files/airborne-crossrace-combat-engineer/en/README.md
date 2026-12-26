# Engineer Wraiths That Build Across Rivers and Repair Fleets

## What the video shows
South of a river float one Wraith and a Carrier, a Mutalisk and a Scout at 40% health. The on-screen text is the three ships' health.

- The Wraith is selected, a Supply Depot is picked from the basic build menu and placed on flat ground across the river to the north. The Wraith flies straight over the water and raises the building while welding with a blue beam.
- Right-clicking the damaged Carrier and Mutalisk makes it weld them in the air until their health is full.
- The stock Scout next to them only gets followed when right-clicked; its health does not change.

## Concepts
```
 ① Command card      ── 7 stock SCV buttons on the Wraith (move, stop, attack, repair, basic build, advanced build, halt)
 ② Requirements      ── "current unit is SCV" becomes "Wraith" for build/repair orders and 12 Terran buildings
        │
        ▼ when placing a building
 ③ Airborne builder  ── skips the "can it walk there" check · per-tile buildability check stays
 ④ Welding animation ── switched to the Probe iscript, so the work animation fires a beam
        │
        ▼ when repairing
 ⑤ Repair target     ── checks damaged · not in transport · complete · mechanical · Terran only (never air)
```

### ① Command card — moves the SCV buttons over as they are
→ Concept card: [Command card](concepts/button-set.md)

Copy the seven stock SCV buttons (move, stop, attack, repair, basic build, advanced build, halt construction) into the Wraith's button array and set the button count in the Wraith row of [s_button Offset](reference.md#eud-5187e8) to `7`. Writing `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) redraws it at once.
- The visibility conditions and actions are the stock SCV values, so condition checks, building selection, the placement preview and sync packets all run exactly as stock.
- With [Units.dat - Right-click Action](reference.md#eud-662098) at `5` (worker), right-clicking a damaged mechanical unit repairs it and right-clicking an unfinished Terran building resumes construction.

### ② Requirements — swaps a single operand word
→ Concept card: [Requirement table](concepts/unit-reqs.md)

No code deciding who can build or repair compares unit IDs directly. Only the "current unit is SCV" blocks in [Order Req Data](reference.md#eud-514cf8) and [Unit Reqs data](reference.md#eud-514178) pick out the SCV. Other commands are blocked during construction only for the SCV (`7`), so a Wraith stops building if given a right-click or move order while constructing.
- In the order requirements of [Build (SCV)](reference.md#dat-orders-30), [Is Building (SCV)](reference.md#dat-orders-33), [Repair Unit (SCV)](reference.md#dat-orders-34) and [Repair Unit (Obscured)](reference.md#dat-orders-35), and in the unit requirements of the 12 Terran buildings (`106`–`125`), change only the operand `7` (SCV) to `8` (Wraith).
- Block structure and length stay the same, so the requirement positions the engine precomputed still line up.

```eps
function initAirEngineer() {
    writeEngineerButtons();                                   // 7 SCV buttons
    orderReqHits = swapReqBuilder(ORDER_REQ_START, ORDER_REQ_END, 30, 35, SCV_UID, WRAITH_UID);
    unitReqHits = swapReqBuilder(UNIT_REQ_START, UNIT_REQ_END, 106, 125, SCV_UID, WRAITH_UID);
    if (orderReqHits == 0 || unitReqHits == 0) return 0;
    dwwrite(IMAGES_ISCRIPT + IMG_WRAITH * 4, SCR_PROBE);      // Probe iscript
    bwrite(UNITS_AIR_WPN + WRAITH_UID, WPN_NONE);             // no air weapon
    bwrite(UNITS_RCLICK + WRAITH_UID, RCLICK_WORKER);         // right-click = worker
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);            // redraw the card
    return 1;
}
```

### ③ Airborne builder — never asked whether it can walk there
When a builder is assigned, building placement first asks "can this builder reach that tile over land". If the builder is in the air, that path check is skipped entirely.
- The per-tile buildability check on the terrain remains, so it still cannot build on water.
- So the only new ground opened to the airborne builder is flat land across the river that a ground SCV could never reach.

### ④ Welding animation — borrows the Probe iscript
→ Concept card: [Images and iscript](concepts/iscript.md)

The stock Wraith iscript has an empty work animation (start position `0`). Ordering it to build or repair as is can produce a rock (the boulder from reading an empty animation) or a freeze.
- Switching the Wraith image's (`243`) [Images.dat - Iscript ID](reference.md#eud-66ec48) to the Probe iscript (`156`), which has the same one-frame layout, makes the work animation fire a particle beam while welding.
- The Probe iscript has an empty air attack animation. Setting the Wraith's [Units.dat - Air Weapon](reference.md#eud-6616e0) to `130` (none) closes off any path that would call it.

### ⑤ Repair target — flight is never checked
The repair order only checks that the target is damaged, not in a transport, complete, mechanical ([Units.dat - Advanced Flags](reference.md#eud-664080) `0x40000000`), and judged Terran. Neither caster nor target is checked for flight, so an airborne Wraith repairs an airborne fleet.
- The race check reads [Units.dat - Group Flags](reference.md#eud-6637a0) in the order Zerg (`0x01`), Protoss (`0x04`), Terran (`0x02`). Turn on the Terran bit and turn off the other two.
- The Carrier and Scout are already mechanical in stock, so the one field that separates them is the race group. The Mutalisk also gets the mechanical flag.

```eps
function makeRepairable(uid) {
    if (uid >= 228) return 0;
    const fAddr = UNITS_FLAGS + uid * 4;
    dwwrite(fAddr, dwread(fAddr) | 0x40000000);       // mechanical
    const g = bread(UNITS_GROUP + uid);
    bwrite(UNITS_GROUP + uid, (g & ~5) | 2);          // Zerg and Protoss off, Terran only
    return 1;
}
```

## Caveats
- **Everything changed is shared by the whole map.** The button array, requirement tables, Images.dat and Units.dat apply to every player and every unit of those types. Initialize once in `onPluginStart()` before any Wraith or repair target exists.
- **SCVs lose building and repair.** There is no room in the requirement block for an "or" clause, so the operand is swapped, and no SCV on the map can build or repair Terran buildings. Add-ons were never in the SCV block and are unaffected.
- **The hero Wraith changes too.** The Wraith and the hero Wraith (`21`) share a button array, so both get engineer buttons instead of cloaking. The Wraith cannot attack air, and with the iscript swap its shadow takes the Probe's shape.
- **Carriers and Mutalisks use Terran supply for every player.** Protoss or Zerg players without Terran supply cannot produce them. The Mutalisk keeps its health regeneration but becomes vulnerable to mechanical-only spells such as Lockdown.
- **Repair speed is set by build time when the target is created.** Units with long build times such as the Carrier repair very slowly as stock; lower [Units.dat - Build Time](reference.md#eud-660428) before creating them, as the demo does. Repair cost is stock: minerals and gas are drained in proportion to the target's price.
