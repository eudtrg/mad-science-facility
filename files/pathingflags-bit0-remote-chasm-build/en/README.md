# SCVs Building on an Island Across a Channel

## What the video shows
A 2-tile-wide water channel separates the south shore from an island to the north.

- `[J]`: A stock SCV cannot build on the island across the channel.
- `[K]`: SCVs on the shore start a Missile Turret, a Bunker and a Barracks on the island and finish all three while standing on the shore, sparks flying. The SCVs never walk onto the water.
- `[L]`: After completion, remote building switches off by itself and the far side is blocked again; restoring the pathing flag to block it by hand is also shown.

## Concepts
```
 ① Pathing flag bit 0  ── clearing it skips only the placement check's walkable-region comparison (terrain collision and pathfinding unchanged)
        │
        ▼ build order to a shore SCV
 ② Start promotion     ── within 128 pixels, snap the move destination to its own position and raise the state to 1
        │                 (otherwise the SCV walks to the nearest reachable spot and stops, and the build is canceled)
        ▼ right after starting
 ③ Shore anchoring     ── restore the cleared collision bit and pin the construct order at state 7 → welds from the shore
        │
        ▼ completion
 ④ Automatic restore   ── the queued collision reset order sets bit 0 back to 1
```

### ① Pathing flag bit 0 — placement and movement collision read different bits
When the building placement check asks whether a ground worker is in the same walkable region as the target tile, it looks at bit 0 of [Pathing Flags](reference.md#cunit-105) first. If that bit is `0`, it skips the static region comparison and reports the spot as reachable.
- Ground terrain collision and pathfinding read [Status Flags](reference.md#cunit-dc) bit 20 (`0x00100000`). So with only bit 0 cleared, the SCV still cannot walk on water, yet the placement ghost turns green on the island and the [Build (SCV)](reference.md#dat-orders-30) start check passes.
- Setting bit 0 back to `1` blocks building across the channel again at once.
- Clearing the bit alone does not get anything started. The SCV wanders up to 158 pixels off the shore and builds nothing. You need ② and ③ as well.

### ② Start promotion — start building before it walks off
→ Concept card: [Current order](concepts/current-order.md)

When a shore SCV receives [Build (SCV)](reference.md#dat-orders-30) state 0 toward disconnected ground across water, pathfinding plots a route to the nearest reachable spot, moves [Target Pos X](reference.md#cunit-10) and [Target Pos Y](reference.md#cunit-12) there, and sets the unreachable bit ([Status Flags](reference.md#cunit-dc) bit 19, `0x00080000`). Once the SCV walks there and stops, the build order is canceled. Only when no path can be built at all does it retry about 10 frames later and snap the target back to its current position.
- Catch this state first in a trigger every frame. If the SCV's position ([Position X](reference.md#cunit-28), [Position Y](reference.md#cunit-2a)) is within 128 pixels of the building center ([Order Target X](reference.md#cunit-58), [Order Target Y](reference.md#cunit-5a)), snap the move destination to the current position, clear the unreachable bit, then set [Main Order State](reference.md#cunit-4e) to `1` and [Order Queue Timer](reference.md#cunit-85) to `0`. That starts construction right away before it walks off.
- Put the building to make, [Terran Missile Turret](reference.md#dat-units-124), [Terran Bunker](reference.md#dat-units-125) or [Terran Barracks](reference.md#dat-units-111), into the [Build Queue 1](reference.md#cunit-98) cell that [Build Queue Slot](reference.md#cunit-a4) `0` points to.

```eps
function promoteRemoteBuildInRange(scv) {
    if (bread(scv + 0x4D) != 30) return 0;                 // Build (SCV)
    if (bread(scv + 0x4E) > 1) return 0;                   // states 0 and 1 only
    if ((bread(scv + 0x105) & 1) != 0) return 0;           // only SCVs with bit 0 cleared
    const px = wread(scv + 0x28); const py = wread(scv + 0x2A);
    if (isWithinBuildRange(px, py, wread(scv + 0x58), wread(scv + 0x5A), 128) == 0) return 0;
    wwrite(scv + 0x10, px); wwrite(scv + 0x12, py);        // move destination = here
    const st = dwread(scv + 0xDC);
    if ((st & 0x00080000) != 0) dwwrite(scv + 0xDC, st - 0x00080000); // clear unreachable
    bwrite(scv + 0x4E, 1);                                 // promote to start check
    bwrite(scv + 0x85, 0);                                 // Order Queue Timer
    return 1;
}
```

### ③ Shore anchoring — weld without crossing the water
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Once construction starts, the SCV moves on to [Is Building (SCV)](reference.md#dat-orders-33) and the engine clears its collision bit (bit 20).
- Every frame, set that bit again, and while the construct order state is 3–6, snap the move destination to the current position and set the state to `7`.
- The SCV then stays on the shore without crossing the water and advances construction every tick until it completes.
- To have another SCV help, put the building under construction in its [Order Target Unit](reference.md#cunit-5c) and pin it to the same construct order.

### ④ Automatic restore — completion blocks it again
When [Build (SCV)](reference.md#dat-orders-30) starts construction, it queues the collision reset order [Reset Collision (2 Units)](reference.md#dat-orders-150) behind it. When the building completes, this order sets bit 0 back to `1` based on ground elevation, and the original region block returns at once.
- Distances: from an SCV (radius 11 pixels) on the south shore of a 2-tile (64-pixel) channel to the center of a building at the island's south edge, a 2×2 turret or 3×2 bunker is 108 pixels and a 4×3 barracks is 124 pixels. All are within the SCV's 128-pixel build range.

## Caveats
- **It does not work with Probes.** [Build (Probe)](reference.md#dat-orders-31) requires 70 pixels of range for regular buildings other than the [Protoss Assimilator](reference.md#dat-units-157) (88 pixels). Even across the narrowest 1-tile channel, Probe radius 11 + water 32 + half the height of a 2×2 Pylon 32 = at least 75 pixels, so no warp-in happens even with bit 0 cleared.
- **Wide channels do not work.** The building center must be within 128 pixels of the SCV on the shore for the start promotion to fire.
- **Apply it to a newly created SCV one tick later.** On its first movement tick, the movement-state reset sets bit 0 back to `1`.
- **Bit 0 comes back on after completion.** For continuous remote building, clear bit 0 again after each completion.
- **Run the start promotion and shore anchoring every frame.** Missing either one cancels the build order or lets the SCV leave the shore. Units.dat is untouched, so other SCVs are unaffected.
