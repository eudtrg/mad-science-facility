# Detour Waypoints Pulled from Engine Pathfinding

## What the video shows
A wall of Supply Depots stands in the middle, with the start (Terran Beacon) on the left and the goal (Protoss Beacon) on the right. A marker Scourge sits on each extracted waypoint.

- `[J]`: with the south gap of the wall open, the markers line up along the route around the south, and a Marine passes them one by one to the goal. Markers it has passed change color.
- `[K]`: with the south gap sealed and the north opened, the markers move to the northern detour and the Marine follows it all the way.

## Concepts
```
 T    ① Issue query      ── MoveUnit the helper to the start and give it a move order to the goal
         │
 T+1     ▼ order phase    ── the move target becomes the goal and the old path is invalidated
 T+2     ▼ movement phase ── engine A* writes the first detour waypoint
         │
 T+3  ② Read waypoint    ── read the next-waypoint field, append it, and issue ① again from there
         │
         ▼ repeat
      ③ Finish           ── stop on arrival, unreachable, stall, revisit or hop limit, then park the helper
```

### ① Issue query — give the helper a move order
→ Concept card: [Current order](concepts/current-order.md)
The helper is a neutral (P12) Terran Civilian. Engine pathfinding decides what is passable using the helper's own collision box, and a Civilian (17×20) is exactly the size of a Marine, so you get the infantry detour as is.
- In the trigger phase of frame `T`, `MoveUnit` the helper to the current start point.
- Write the goal to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), and `0` to [Order Target Unit](reference.md#cunit-5c) so it takes the move-to-position path instead of following a unit.
- Write [Order Signal](reference.md#cunit-4f) `0`, [Main Order State](reference.md#cunit-4e) `0` and [Main Order ID](reference.md#cunit-4d) `6` ([Ignore (Normal)](reference.md#dat-orders-6), the stock move order). With [Order Queue Timer](reference.md#cunit-85) at `0`, it runs on the next tick instead of waiting for the normal order cycle.

```eps
// Place the helper at (cx, cy) and give it a move order to the goal
function issueStep(loc, cx, cy) {
    setLocBox(loc, cx, cy, 4);
    MoveUnit(1, UID_CIVILIAN, P12, $L("Anywhere"), loc);
    placedX = wread(helperU + 0x28);                  // Position X: where it actually landed
    placedY = wread(helperU + 0x2A);                  // Position Y
    dwwrite(helperU + 0x58, goalX + goalY * 65536);   // Order Target X/Y
    dwwrite(helperU + 0x5C, 0);                       // Order Target Unit
    bwrite(helperU + 0x4F, 0);                        // Order Signal
    bwrite(helperU + 0x4E, 0);                        // Main Order State
    bwrite(helperU + 0x4D, 6);                        // Main Order ID: move
    bwrite(helperU + 0x85, 0);                        // Order Queue Timer
}
```

### ② Read waypoint — one leg every 3 frames
A frame runs the movement phase, then the order phase, then the trigger phase.
- `T+1` order phase: the move target ([Target Pos X](reference.md#cunit-10) and [Target Pos Y](reference.md#cunit-12)) becomes the goal and the old path is invalidated.
- `T+2` movement phase: the region-graph A* and fine building/terrain avoidance run, and the first detour waypoint is written to [Next Movement Waypoint X](reference.md#cunit-18) and [Next Movement Waypoint Y](reference.md#cunit-1a).
- Reading it in the `T+3` trigger phase, with margin for state transitions, gives the first waypoint reliably. Append it, then issue ① again with that point as the new start.

The engine's move-target setter skips path invalidation if the current move target already equals the new one. `MoveUnit` updates the unit's position and spatial index and also resets the move target to the new start, so re-issuing the same goal still runs a fresh A* for the new leg every time. No global table is changed, so when buildings are built or destroyed mid-game and the passage changes, the very next query returns the changed route.

### ③ Finish — filter blocked goals and endless loops
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Right after the move order is set, the engine pre-fills the next-waypoint field with the goal. When no path can be built at all, it does not overwrite that field and moves [Movement State](reference.md#cunit-97) to a failure wait (`0x0F`, `0x10`). When it builds a partial path as far as it can reach, it writes that path's first bend to the next-waypoint field and sets bit 19 (unreachable, `0x00080000`) in [Status Flags](reference.md#cunit-dc). To avoid misreading the leftover goal as a one-step straight arrival, check all of the following.
- Movement state `0x0F` or `0x10`, or a waypoint of `(0, 0)`: end as unreachable.
- Unreachable bit on and the waypoint more than 16 pixels from the goal: end as unreachable.
- Waypoint within 4 pixels of the current start or of where the helper actually landed ([Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a)): it is stalled. End as arrived if within 16 pixels of the goal, otherwise unreachable.
- Meeting an already collected waypoint again counts as a loop and ends the query. Reaching the hop limit (at most 16) ends it too.
- A waypoint within 16 pixels of the goal means arrival. However it ends, move the helper back to its parking spot and return it to the [Guard (Player)](reference.md#dat-orders-3) order.

## Caveats
- **Each waypoint takes 3 frames.** Extracting 6 to 9 waypoints takes about 18 to 27 frames (about 0.8 to 1.1 seconds).
- **The helper briefly stands on each waypoint.** If another ground unit is there, `MoveUnit` may push the helper to a neighboring spot. That is why the actual landing position is recorded and compared to detect stalls.
- **The route is based on the helper's collision box.** A Civilian is Marine-sized, so the result is the infantry route.
- **Create the helper in an active slot, then hand it to neutral.** Creating it as neutral directly may silently fail, so `CreateUnit` it for an active slot such as `P1`, `GiveUnits` it to `P12`, and set bit 26 (invincible, `0x04000000`) in [Status Flags](reference.md#cunit-dc).
- **The ground path pool is shared by the whole map.** The engine's ground path object pool has 1,023 entries shared map-wide, so park the helper after each query to release its path. No global table is changed and only shared `MoveUnit` plus unit orders and paths are used, so running it in the same frame for every player keeps sync.
