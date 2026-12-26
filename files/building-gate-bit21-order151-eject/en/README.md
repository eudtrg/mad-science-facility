# Buildings That Let Units Through and Push Them Out When Closed

## What the video shows
- `[J]` A Supply Depot and a Photon Cannon sit in a gap of a wall made of neutral Warp Gates. While closed, the Marines and Dragoon cannot pass; once open, the allies walk east and enemy Zerglings walk west straight through the middle of the buildings. The Photon Cannon keeps firing the whole time.
- `[K]` Eight units (Tanks, Ultralisks, SCVs, Zealots) gather in the middle of an open Supply Depot. In the video 7 of them overlap the building (`Inside Depot 7/8`). The moment it closes, every overlapping unit is pushed outside and all 8 survive outside the building; a Marine sent to the middle afterwards cannot get in.
- `[L]` A Barracks training a Marine and a Photon Cannon shooting Zerglings and a Dragoon are opened and closed 20 times in quick succession. An SCV walks across the open Barracks, the Marine still comes out and the cannon keeps firing.

## Concepts
```
 ① Open               ── set 0x00200000 in a completed ground building's Status Flags
        │                 pathing, movement collision, push and placement checks skip this building
        │                 supply, power, production and firing don't check the bit, so they keep running
        ▼
 ② Pre-close checks   ── is the main order an idle/tower order, and is no immobile unit inside the collision box
        ▼
 ③ Close with order 151 ── write main order 151 and state 0
        │                   next tick: clear 0x00200000 → mark every ground unit in the box for push-out
        ▼
     overlapping units are pushed outside, and the building returns to its idle order
```

### ① Open — one bit turns off collision only
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md), [Status timers and disable checks](concepts/status-timers.md)

A unit with `0x00200000` set in [Status Flags](reference.md#cunit-dc) is treated as "no collision" by all four of the engine's collision checks: the pathfinding obstacle check, the collision check while moving, the check that gathers units to push aside, and the unit placement check. A building's supply, Pylon power, production via the secondary order and turret firing do not look at this bit, so the building keeps doing its job.
- A building can be opened if it is alive and has both `0x01` (completed) and `0x02` (ground building) set in [Status Flags](reference.md#cunit-dc).
- Disabled buildings are excluded: if it is unpowered (`0x400`) or any of [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) is nonzero, it is neither opened nor closed.

```eps
function openBuildingGate(bldg) {
    if (isEligibleGateBuilding(bldg) == 0) return 0; // alive + completed ground building + not disabled
    dwwrite(bldg + 0xDC, dwread(bldg + 0xDC) | 0x00200000); // Status Flags: collision off
    return 1;
}
```

### ② Pre-close checks — filter out work that must not be cut and units that cannot get out
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md), [Unit linked lists and free pool](concepts/unit-lists.md)

The closing order overwrites the building's main order, so two things are checked first.
- **Main order**: close only when [Main Order ID](reference.md#cunit-4d) is [Nothing 2 (Normal)](reference.md#dat-orders-23), [Guard (Building)](reference.md#dat-orders-18) or [Attack (Building)](reference.md#dat-orders-19). Production runs on the secondary order, so it does not trip this check.
- **Immobile units**: walk the visible units from [First Unit Pointer](reference.md#eud-628430) through [Next Unit](reference.md#cunit-04), looking for units that are neither air (`0x04`) nor ground buildings (`0x02`) and have can-move (`0x20000`) off or burrowed (`0x10`) on. Sieged Tanks and burrowed units fall here.
- Overlap is two boxes built around each unit's [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a), spread by the four side distances in [Units.dat - Unit Dimensions](reference.md#eud-6617c8). If any such unit overlaps, the building is not closed.

### ③ Close with order 151 — the engine restores collision and pushes units out in one go
→ Concept card: [Current order](concepts/current-order.md)

Write `151` to [Main Order ID](reference.md#cunit-4d) and `0` to [Main Order State](reference.md#cunit-4e), one byte each. On the next tick [Reset Collision (Harvester&Mine)](reference.md#dat-orders-151) runs and does the following in order.
- It clears the building's own `0x00200000` and `0x00800000` (the mark for passing through other units), restoring solid collision.
- It finds every unit inside the building's [Units.dat - Unit Dimensions](reference.md#eud-6617c8) box. When the caller is a ground building, it does not skip units with `0x00800000` set (such as workers carrying resources), and sets `0x00040000` (push-out) in all their [Status Flags](reference.md#cunit-dc). From the next tick, the engine's movement handling pushes those units outside the building.
- When done, it returns the main order to [Units.dat - Idle Order](reference.md#eud-664898): [Nothing 2 (Normal)](reference.md#dat-orders-23) for Supply Depots and Barracks, [Guard (Building)](reference.md#dat-orders-18) for Photon Cannons.

```eps
function closeBuildingGate(bldg) {
    if (isEligibleGateBuilding(bldg) == 0) return 0;
    if (isSafeCloseOrder(bldg) == 0) return 0;  // only when the main order is 23, 18 or 19
    if (hasImmobileInAABB(bldg) != 0) return 0; // refuse if a sieged Tank or burrowed unit is in the box
    bwrite(bldg + 0x4D, 151); // Main Order ID: Reset Collision (Harvester&Mine)
    bwrite(bldg + 0x4E, 0);   // Main Order State
    return 1;
}
```

Order 151 changes only the main order and leaves production alone. [Train (Normal)](reference.md#dat-orders-38) in [Secondary Order ID](reference.md#cunit-a6), the five slots of the [Build queue](concepts/build-queue.md) starting at [Build Queue 1](reference.md#cunit-98), and the unit in progress in [Unit beingBuilt](reference.md#cunit-ec) all stay, so production continues. It also plays no animation, so no "rock" appears from calling a missing animation.

## Caveats
- **Close only while the main order is an idle or tower order.** Writing order 151 to a building whose main order is busy, such as [Is Researching Technology](reference.md#dat-orders-75), [Is Performing Upgrade](reference.md#dat-orders-76), [Place Add-On](reference.md#dat-orders-36), [Land (Building)](reference.md#dat-orders-71) or [Lift Off (Building)](reference.md#dat-orders-72), interrupts that work, and research or upgrades stall in progress without refunding resources. Filter out disabled buildings too.
- **Do not close while an immobile unit overlaps.** A sieged Tank (`0x20000` off) or a burrowed unit (`0x10` on) cannot move even with the push-out mark and gets stuck inside the closed building. Unsiege or unburrow it first.
- **Not every unit overlaps at once.** Gathering 8 units in the middle of an open building, they jostle each other and only about 6–7 overlap at a time. On closing, every overlapping unit comes out.
- **Leave at least 2 frames between opening and closing.** Order 151 clears the bit and returns to idle on the next tick, so do not call open and close in the same tick.
- **Only one building's synced fields are written.** No DAT table changes, so other buildings of the same type are unaffected. But [Status Flags](reference.md#cunit-dc), [Main Order ID](reference.md#cunit-4d) and [Main Order State](reference.md#cunit-4e) are game state, so call it outside any local branch so every client writes them on the same frame.
