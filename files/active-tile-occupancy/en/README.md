# Unbuildable Empty Ground and Stacked Buildings

## What the video shows
- Left: only occupancy is painted on a 2×2 patch of empty ground. No unit is on screen; a Zealot walks straight across those tiles, but the Probe's build order is refused.
- Right: ordering a Pylon on top of a Nexus is refused at first. After the 4×4 occupancy under the Nexus is cleared and the order is given again, the Pylon starts warping in on the Nexus and minerals drop from 500 to 400.
- So the build finishes within the short clip, the demo map shortens the Pylon's [Units.dat - Build Time](reference.md#eud-660428) to 72 frames.

## Concepts
```
 Paint (barrier on empty ground)             Erase (under an existing building)
 ① footprint = paint size → CreateUnit      ① footprint = 0 → CreateUnit
    creating it turns tile occupancy on          check and registration run 0 times, so it passes even on a building
 ② footprint = 0 → RemoveUnitAt             ② footprint = erase size → RemoveUnitAt
    release runs 0 times, so the tiles stay      removing it clears the existing building's tiles too
        │                                            │
        └──── restore the original size inside the same trigger ────┘
              the dummy never stays on screen for even one frame
                          │
                          ▼
 ③ Occupied tiles   ── block building, landing and creep spread; ground pathing ignores them
 ④ Cleared tiles    ── skip existing ground buildings and start a new building on top
```

### ① Mismatched sizes at create and remove — how tiles get turned on and off
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)

Registering and releasing a ground building on the map reads [Units.dat - Building Dimensions](reference.md#eud-662860) fresh on every call. It converts that pixel size to 32-pixel tiles, then turns the occupancy bit (`0x08000000`, a per-tile bit in [Active Tile Buffer](reference.md#legacy-6d0e84)) on for that many tiles when registering and off when releasing.
- If the width or height is `0`, both the placement-check loop and the bit-update loop run 0 times. Creating at size `0` passes even on top of an existing building, and removing at size `0` leaves the tiles just painted alone.
- Painting creates at the paint size and removes at `0`. Erasing creates at `0` and removes at the erase size. The value is in pixels with width in the low 16 bits and height in the high 16 bits, so write `(tw << 5) | (th << 21)`.

```eps
// Paint core: create at paint size, remove at size 0, then restore
const boxAddr = 0x662860 + dummyUid * 4;   // Building Dimensions
const orig = dwread(boxAddr);
const u = dwread(0x628438);                // First Empty Unit: slot the new unit will take
dwwrite(boxAddr, (tw << 5) | (th << 21));
CreateUnit(1, dummyUid, loc, owner);       // registration: tile occupancy turns on
if (dwread(0x628438) == u) { dwwrite(boxAddr, orig); return 0; } // creation failed
const dx = wread(u + 0x28); const dy = wread(u + 0x2A);
setloc(loc, dx - 2, dy - 2, dx + 2, dy + 2); // narrow to where it actually landed
dwwrite(boxAddr, 0);
RemoveUnitAt(1, dummyUid, loc, owner);     // release runs 0 times, painted tiles stay
dwwrite(boxAddr, orig);
```

### ② Finish inside one trigger — no dummy left on screen
`CreateUnit` and `RemoveUnitAt` both finish registering and releasing the building while the action is still running.
- Right after releasing the tiles, `RemoveUnitAt` sets the hide bit (`0x20`) in the dummy sprite's [Draw Flags](reference.md#csprite-0e) and queues the [Die](reference.md#dat-orders-0) order. Next frame's cleanup skips a second release and only returns the unit and sprite slots.
- So changing the size, creating, switching the size, removing and restoring all finish in one tick, and the dummy is never visible for a single frame.
- Read [First Empty Unit](reference.md#eud-628438) (a global value pointing at the slot the next unit will take) before creating. If it has not changed afterwards, creation was blocked by terrain or occupancy, so restore the original size right away. If it succeeded, narrow the location to that unit's actual position (where it was snapped to the grid) and remove it there.

### ③ Occupied tiles — an invisible build barrier
The placement check of the Probe build order [Build (Probe)](reference.md#dat-orders-31) looks at the tile's occupancy bit first. If the bit is on, it blocks building construction, Terran building landing and creep spread at once.
- Ground pathing does not look at this bit. Infantry and workers walk right through the barrier.

### ④ Cleared tiles — stacking a building on an existing one
→ Concept card: [Current order](concepts/current-order.md), [Build queue](concepts/build-queue.md)

When the occupancy bit is `0`, the unit-overlap check that follows is built to skip existing ground buildings. So once the occupancy under a Nexus is cleared, a Pylon starts building on top of it normally.
- To give the Probe a build order, write the building ID into the current front slot among [Build Queue 1](reference.md#cunit-98)–5, write the target center to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), `0` to [Order Target Unit](reference.md#cunit-5c) and `0` to [Main Order State](reference.md#cunit-4e), then set [Main Order ID](reference.md#cunit-4d) to `31`.

```eps
function orderProbeBuild(probe, buildingUid, x, y) {
    const slot = bread(probe + 0xA4);            // Build Queue Slot (front slot)
    if (buildingUid >= 228 || slot >= 5) return 0;
    wwrite(probe + 0x98 + slot * 2, buildingUid); // building to place
    wwrite(probe + 0x58, x); wwrite(probe + 0x5A, y);
    dwwrite(probe + 0x5C, 0);                     // build on a ground position
    bwrite(probe + 0x4E, 0);                      // start from the approach step
    bwrite(probe + 0x4D, 31);                     // Build (Probe)
    return 1;
}
```

### Choosing the dummy building
Use only a type that is a ground building, not flying, not an add-on and not a resource, has no subunit ([Units.dat - Subunit 1](reference.md#eud-6607c0) is `228`) and can be created by triggers (`0x02` in [Units.dat - Staredit Availability Flags](reference.md#eud-661518)). Check its traits in [Units.dat - Advanced Flags](reference.md#eud-664080). Leave out buildings tied to something else, such as [Terran Nuclear Silo](reference.md#dat-units-108), [Zerg Nydus Canal](reference.md#dat-units-134) and [Protoss Pylon](reference.md#dat-units-156). Before creating, check that the spot plus the dummy's [Units.dat - Unit Dimensions](reference.md#eud-6617c8) margins fits inside [MapSize](reference.md#game-e4).

## Caveats
- **The footprint table is shared by all players.** It applies to every building of that type, so always restore the original value in the same tick. That keeps fog-of-war ghost checks and the placement preview clean. Pick a dedicated dummy type different from the building standing on the target tiles, so `RemoveUnitAt` does not remove the existing building.
- **A supply building as dummy shakes supply for one frame.** A [Terran Supply Depot](reference.md#dat-units-109) raises max supply for one frame before cleanup. To avoid any supply change, use a [Terran Engineering Bay](reference.md#dat-units-122), which gives no supply.
- **Paint at most 6×8 tiles per call.** The placement check in `CreateUnit` writes into a fixed 6×8 (48-byte) grid with no bounds check; right after it sits a second 48-byte grid for add-ons and then the placement preview type ID and sprite pointer, which get overwritten once `(height − 1) × 6 + width` exceeds 100. Split larger areas into several calls.
- **Guard map edges and size signs up front.** The engine's tile bit set and clear routines do not check the four map edges and treat width and height as signed 16-bit values. Check map-interior coordinates and collision box margins first, and never write sizes of `0x8000` or more (negative).
- **The occupancy bit is a single bit, not a count.** If one of two stacked buildings is destroyed, the other survives, but the shared tiles' occupancy is cleared to `0`.
- **The Probe only starts building within 70 pixels of the target center.** When stacking on a large building, give a target that reaches within 70 pixels of the existing building's collision edge.
- **The occupancy bit is part of the multiplayer sync check.** Call it on every client in the same synced frame, and use only P1–P8 (`0–7`) as owner.
