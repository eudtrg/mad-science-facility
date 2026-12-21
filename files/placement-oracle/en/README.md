# Creep, Power and Buildability Check for Any Tile

## What the video shows
A Science Vessel hovers over the tile being checked, like a cursor. The on-screen text is the result for that tile.

- `[J]`: It visits four areas in turn, open ground, Hatchery creep, P8 Pylon power and a spot with a Bunker on it, and shows three checks for each area back to back: general buildability, creep and power.
- `[K]`: When the P8 Pylon is destroyed, the power check for the same tile turns off, and the Photon Cannon next to it loses power too. The number of frames until the check flipped is shown.
- `[L]`: Each press rebuilds or destroys the Pylon and re-checks the Pylon area.

## Concepts
```
 ① A check-only order     ── Drone Land (70) entered directly at state 1 calls the stock placement check with no movement
        │                    that check covers creep, Pylon power, terrain, occupancy and unit overlap
        ▼
 ② Passing the range test ── write the query point into the halt position and pin movement state 6 to pass the 128px test
        │
        ▼ next frame
 ③ One-bit result         ── order still 70 at state 2 means yes; 70 gone means no
        │
 ④ One tile only          ── shrink the check building to 1×1 tile for the one query frame
```

### ① A check-only order — enter Drone Land at state 1
→ Concept card: [Current order](concepts/current-order.md)

A tile's creep and buildability cannot be read straight from memory, and Pylon power is not stored on tiles at all. The engine computes it by walking the Pylon list each time a building is placed. Have the helper run that computation.
- [Land (Drone)](reference.md#dat-orders-70) is an order that only checks whether a Drone can settle and morph at that spot. The actual morph is handled by a different order that follows.
- Set [Main Order ID](reference.md#cunit-4d) `70`, [Main Order State](reference.md#cunit-4e) `1` and [Order Queue Timer](reference.md#cunit-85) `0`. Entering at state 1 skips the movement stage; the engine only checks whether the move target equals the current position (arrived) and then calls the stock placement check as is. With the timer at `0`, it runs next frame instead of waiting for the 8-frame cycle.
- Put the building to check in the [Build Queue 1](reference.md#cunit-98) cell that [Build Queue Slot](reference.md#cunit-a4) points to, and the query point in [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a) as the tile-center pixel.
- The building you put in decides what is asked. [Terran Supply Depot](reference.md#dat-units-109) checks general buildability and occupancy, [Zerg Sunken Colony](reference.md#dat-units-146) checks creep, and [Protoss Gateway](reference.md#dat-units-160) checks Pylon power.

### ② Passing the range test — without moving the helper
→ Concept card: [Flingy](concepts/flingy.md)

When the check passes, the engine also checks that the halt position is within 128px of the query point, then sets the state to `2`.
- Write the query point `×256` directly into [Halt X Coordinate](reference.md#cunit-2c) and [Halt Y Coordinate](reference.md#cunit-30).
- Pinning [Movement State](reference.md#cunit-97) at `6` makes movement processing bail out every frame without overwriting the halt position. So even spots more than 1,000px away pass without the helper moving.
- Right after creating the helper, pin its [Flingy Top Speed](reference.md#cunit-34) to `0` once and take its current position as the home point. After each read, set the order back to [Nothing 2 (Normal)](reference.md#dat-orders-23) and the move target, waypoints and halt position back to home. The next query can go out in the same frame as the read.

```eps
function issueQuery(oracle, homeX, homeY, probeUid, qx, qy) {
    resetOracle(oracle, homeX, homeY);         // back to home, movement state 6
    dwwrite(oracle + 0x2C, qx * 256);          // Halt X = query point
    dwwrite(oracle + 0x30, qy * 256);          // Halt Y
    wwrite(oracle + 0x58, qx);                 // Order Target X
    wwrite(oracle + 0x5A, qy);                 // Order Target Y
    dwwrite(oracle + 0x5C, 0);
    var slot = bread(oracle + 0xA4);
    wwrite(oracle + 0x98 + 2 * slot, probeUid); // building to check
    bwrite(oracle + 0x4E, 1);                  // state 1: check first
    bwrite(oracle + 0x4D, 70);                 // Land (Drone)
    bwrite(oracle + 0x85, 0);                  // run next frame
}
```

### ③ One-bit result — see whether the order survived
Read the helper's order next frame.
- Order `70` at state `2`: buildable.
- If the check fails, the order turns into the idle order and `70` is gone: not buildable.
- Order `70` still at state `1`: not run yet. Set the timer back to `0` and read once more next frame.

With an air helper, the ground connectivity (same island) check is skipped, so you can ask about spots beyond cliffs and sea. With a helper owned by a non-human player, the failure notice bails out at the local-player check so no sound plays, and the scouting and vision conditions of the creep and occupancy checks only apply to human players, so even tiles in fog are judged as they are.

### ④ One tile only — shrink the check building for one frame
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)

The placement check scans as many tiles as the building's footprint. A Depot is 3×2 and a Gateway 4×3 tiles, so left as is, neighboring tiles get mixed in.
- Only from the query frame until the result is read, shrink that type's [Units.dat - Building Dimensions](reference.md#eud-662860) to `0x00200020` (32×32px, 1×1 tile) and [Units.dat - Unit Dimensions](reference.md#eud-6617c8) to 15px each way (`0x000F000F` twice).
- Restore the original 12 bytes the moment the result is read. Asking without shrinking judges by the building's full footprint.

## Caveats
- **The shrunk size applies to the whole map for that frame.** That building type's footprint and collision box become 1×1 tile for every player, and existing buildings of that type have shrunk collision boxes meanwhile too. Pick a check building your map never actually builds.
- **Pylon power only counts Pylons owned by the helper's owner.** A P8 helper only senses P8 Pylons. To ask about a human player's Pylons you need a separate helper owned by that player, and then every failed check plays an error sound and minimap ping on that player's screen and brings that player's scouting and vision conditions into the check.
- **The helper must be an active air unit.** This order does not run for hidden units. A permanently cloaked [Protoss Observer](reference.md#dat-units-84) in an off-screen corner works well. If the helper dies, treat the result as `0` and restore the shrunk size right away.
- **Once every 150 frames a result may be delayed.** Every 150 frames the engine redistributes units' order queue timers to 0–7. If the frame after a query lands on that, the order has not run yet (state 1), so read again next frame. The 1×1 shrink lasts one extra frame meanwhile.
- **Air units over the tile do not affect the result.** The placement check's unit overlap test leaves out air units. Every write and check happens in synced game state without reading local values, so all clients get the same result in multiplayer.
