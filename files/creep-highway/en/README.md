# A Creep Trail Laid by Flying Overlords

## What the video shows
On top is a normal Overlord; below is a formation of three creep-laying Overlords. Both start on the Hatchery's creep and fly east.

- A purple creep trail follows only where the lower formation passes, and it shows up on the minimap at once.
- Drones told to morph into Creep Colonies at the same spacing are refused on the bare ground above, while both morph on the creep trail below.
- With creep laying turned off, the trail stops growing even as the Overlords keep moving, and the two Creep Colonies on the trail complete.
- The demo map gives 1000 minerals and the Overlord speed upgrade, and shortens the completion scene by setting the Creep Colonies' [Remaining Build Time](reference.md#cunit-ac) to `12`.

## Concepts
```
 Start on existing creep
        │
        ▼ every frame
 ① Secondary order 102 ── Secondary Order ID = 102 (Spread Creep)
        │                   does not check for a building; spreads Hive-sized creep around the unit's position
        │                   when nothing is left to spread, the engine resets it to 23 (idle), so write it again
        ▼
 ② Spreads from neighbors only ── only into tiles with creep among their 8 neighbors, one tile at a time
        │                   moving no faster than the creep spreads keeps the chain unbroken
        ▼
 ③ Real creep          ── shows on the minimap and in terrain checks at once → Drones morph right there
```

### ① Secondary order 102 — spreads creep even from a non-building
→ Concept card: [Current order](concepts/current-order.md)

The creep-spreading secondary order [Script (Spread Creep&Spawn Larva)](reference.md#dat-orders-102) never checks whether the unit running it is a building like a Hatchery or Creep Colony. It only adds larva spawning for a Hatchery, Lair or Hive; an ordinary unit like an Overlord is not refused, and it runs a Hive-sized creep spread centered on that unit's position.
- The spread timer defaults to `15`. After spreading, it resets to 15, counts down 15 times, and spreads again on the 16th call.
- When there is nothing left to spread, the engine resets the secondary order to [Nothing 2 (Normal)](reference.md#dat-orders-23) (`23`). So write `102` to [Secondary Order ID](reference.md#cunit-a6) again every frame to keep the spread going while moving.
- No global data such as `units.dat` is changed by even one byte. Other Overlords of the same type are not affected.

```eps
// Call every frame only for the unit u that lays creep. Returns 0 if it died, to clear the pointer.
function sprayCreepStep(u, active) {
    if (u == 0 || bread(u + 0x4D) == 0) return 0;   // Main Order ID 0 = dying
    if (active == 1) {
        bwrite(u + 0xA6, 102);  // Secondary Order ID = Spread Creep
        bwrite(u + 0xCC, 0);    // timer field: only takes effect for buildings, hangar children and workers
    } else if (bread(u + 0xA6) == 102) {
        bwrite(u + 0xA6, 23);   // set back to idle when turning off
    }
    return u;
}
```

The library also writes `0` to the timer field [Scarab/Interceptor - In Hangar](reference.md#cunit-cc), but that write only reaches the real timer for buildings, hangar children (Interceptors and Scarabs) and workers. It does not for an Overlord, so what keeps an Overlord's trail going is reapplying `102` every frame, and spreading happens on the default cycle above.

### ② Creep spreads from neighbors only — starting point and pace
Terrain creep spread never seeds a new tile in the middle of fully bare ground. It only spreads into tiles that touch existing creep among their 8 neighbors, one tile per call.
- So the unit must start where it touches existing creep (at least one tile) from a Hatchery or Creep Colony.
- Moving no faster than the creep spreads keeps the neighbor chain unbroken, and the trail follows under the unit.

### ③ Real creep — build Zerg buildings right there
The new creep is real terrain creep, so the minimap and build checks see it at once. Even on a front far from any Hatchery, Drones can morph straight into Zerg buildings and set up an outpost.
- To stop laying creep, stop writing and put `23` into the secondary order once.

## Caveats
- **Clear the pointer variable to `0` as soon as the creep-laying unit dies.** If the pointer is kept and writing continues, a new unit placed into that reclaimed slot gets touched instead. An SCV in particular gets the low byte of its repair cost timer, which shares that field, overwritten and misbehaves.
- **Do not use it on units that already use the secondary order.** Cloaking Ghosts and Wraiths, Carriers building Interceptors and Reavers building Scarabs have their own secondary behavior overwritten and conflict. Use it on ordinary moving units with an empty secondary order.
- **Terran and Protoss buildings cannot be placed on the laid creep.** In maps where Zerg shares a team with other races, limit the laid stretch so it does not cover allied building areas.
- **Starting on bare ground or moving too fast lays nothing.** Turning it on with no creep around leaves no neighbor to seed from, and moving too fast or teleporting breaks the neighbor chain and stops the spread. A single Overlord flying fast can outrun the creep edge or leave the trail too narrow for a 2×2 building, so slow its pace or move a three-unit formation (one tile apart vertically) in steps as in the demo.
- **The creep trail stays after you turn it off.** Creep clears only when a Zerg building is gone or moved with `MoveUnit`, and only within the range it covered. If a Hatchery or Creep Colony next to the trail is destroyed, the stretch within its range clears with it.
