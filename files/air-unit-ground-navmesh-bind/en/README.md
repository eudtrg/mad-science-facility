# Air Units That Follow Ground Paths

## What the video shows
- Act 1 (`[J]`): a Wraith and a Battlecruiser bound in mode A pass straight over four friendly Marines, yet route around the central water moat and the Supply Depot wall through the southern passage.
- Act 2 (`[K]`): twelve Mutalisks bound in mode B, all ordered to one point, keep a formation without overlapping.
- Act 3 (`[L]`): returned to free flight, they clump into one point like stock and fly straight across the moat.

## Concepts
```
 Air unit (in-air bit · altitude 12+ · 42-pixel shadow unchanged)
        │ written once
        ▼
 ① Ground state machine ── Status Flags 0x100000 · Pathing Flags 0x01 · Movement State 11
        │                    pathfinding, terrain and unit collision never check the in-air bit
        ▼
 ② Mode choice          ── 0x800000 on: passes units while moving, blocked only by terrain and buildings (mode A)
        │                    0x800000 off: air units push each other by collision box (mode B)
        ▼
 ③ Repulse grid parking ── move the unit's air repulse count to the corner cell (170,170)
        │
        ▼ to undo
 ④ Back to free flight  ── clear 0x100000 first → order 151 → movement state 7 again
```

### ① Ground state machine — changes the path, not the air properties
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

When a unit initializes with [Units.dat - Elevation Level](reference.md#eud-663150) of 12 or more, the engine clears `0x01` in [Pathing Flags](reference.md#cunit-105) and sets [Movement State](reference.md#cunit-97) to `7` (free flight). But ground A* pathfinding, terrain collision and unit collision never check the in-air bit ([Status Flags](reference.md#cunit-dc) `0x04`). They only look at [Status Flags](reference.md#cunit-dc) `0x100000`, [Pathing Flags](reference.md#cunit-105) `0x01` and the ground state machine starting at movement state `11`.
- So writing only those fields, with the in-air bit left alone, binds the unit to ground paths while its air status and graphics stay as they are. Ground weapons still cannot hit it.
- Clear the brake bit `0x04` in [Movement Flags](reference.md#cunit-20) so it takes the ground-entry branch.
- No global table is touched, and once written nothing needs correcting every frame.

```eps
function bindAirToGroundNav(u, ghostPassGroundUnits) {
    if (isBindableAirUnit(u) == 0) return 0;
    if (parkRepulseToken(u) == 0) return 0;          // ③ repulse grid parking
    var flags = dwread(u + 0xDC) | 0x00100000;       // ground path
    if (ghostPassGroundUnits != 0) flags = flags | 0x00800000;  // mode A
    else flags = flags & 0xFF7FFFFF;                            // mode B
    dwwrite(u + 0xDC, flags);
    bwrite(u + 0x105, bread(u + 0x105) | 1);         // region and collision checks
    bwrite(u + 0x20, bread(u + 0x20) & 0xFB);        // clear the brake bit
    bwrite(u + 0x97, 11);                            // enter the ground state machine
    return 1;
}
```

### ② Mode choice — one bit decides what it collides with
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)

Air units are registered in the shared spatial tree when they spawn too. Once in the ground collision state, they go through the usual [Units.dat - Unit Dimensions](reference.md#eud-6617c8) box checks against other units.
- With [Status Flags](reference.md#cunit-dc) `0x800000` on (mode A), only landed buildings and unwalkable terrain block them while they move; regular units are passed through. Ground units without that bit are blocked when walking into a mode A unit.
- With it off (mode B), air units push each other by their real boxes (44×44 pixels for a Mutalisk) and never overlap.

### ③ Repulse grid parking — moves the leftover count to the corner cell
The air repulse grid ([repulseMap Pointer](reference.md#eud-6d5cd8)), which nudges flyers apart, is a 171×171 array of one-byte counts over 48-pixel cells. Once a unit leaves free-flight state `7`, the engine stops updating its cell. Left alone, the count stays in the old cell and causes phantom repulsion that pushes other flyers away.
- When binding, subtract 1 from the old cell, add 1 to the corner cell `(170, 170)`, and set [Drift X](reference.md#cunit-14e) and [Drift Y](reference.md#cunit-14f) to `170`.
- Then whether the unit dies while bound or returns to free flight, the engine subtracts exactly 1 from the corner cell. No count leaks.

### ④ Back to free flight — clear the bit first, then order the cleanup
→ Concept card: [Current order](concepts/current-order.md)

[Reset Collision (Harvester&Mine)](reference.md#dat-orders-151) clears only `0x200000` and `0x800000`, not `0x100000`. So clear `0x100000` first, then write `151` to [Main Order ID](reference.md#cunit-4d) and `0` to [Main Order State](reference.md#cunit-4e).
- On the next order tick the engine returns the internal path structure, resets the movement state to `0`, and, seeing altitude 12 or more, sets [Pathing Flags](reference.md#cunit-105) `0x01` back by itself.
- On the following movement tick it returns to state `7`, subtracts the corner cell count and registers its current cell in the repulse grid again.

```eps
function unbindAirFromGroundNav(u) {
    if (isBindableAirUnit(u) == 0) return 0;
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFEFFFFF); // clear the ground path
    bwrite(u + 0x4D, 151);                            // Reset Collision (Harvester&Mine)
    bwrite(u + 0x4E, 0);
    return 1;
}
```

## Caveats
- **Mode B also collides with ground units.** By the same rule that blocks air units from each other, it blocks and is blocked by ground units. To pass over ground troops and avoid only terrain and buildings, use mode A. A mode A unit standing still also blocks ground troops' path.
- **The repulse grid is shared by every player's flyers.** The corner cell is one byte, so at most 255 air units can be bound at once; when it reaches 255, no more are bound. On a 256×256 map, the corner cell overlaps the bottom-right 32 pixels, so a flyer sent into that corner by writing its movement target fields (`CUnit+0x10`, `+0x18`) directly is pushed away. The pointer value can differ per client, so use it only for zero checks and address math.
- **Bind over walkable flat ground.** Bound over water, cliffs or landed buildings, the unit is caught by terrain collision at once and gets shoved or loops on failed paths.
- **Bind only eligible units.** They must be alive, at altitude 12 or more, and not a building or Interceptor. Under lockdown, stasis, maelstrom or disable ([Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119), [Maelstrom Timer](reference.md#cunit-124)) the engine skips order 151, so neither bind nor unbind them. The full conditions are in [Status timers and disable checks](concepts/status-timers.md).
- **Give no other order for 2 frames after unbinding.** Overwriting it with a move or other order in the same frame cancels order 151.
