# Beacon Turrets Built in Indoor Corridors

## What the video shows
Two Probes stand in an Installation indoor corridor. The left one builds a stock Photon Cannon with its power requirement removed; the right one builds a cannon made from a beacon slot. The on-screen text shows each side's cannon count and kills.

- On `[J]`, the stock cannon on the left is blocked every time, while the beacon cannon on the right warps in and completes, taking 150 minerals each.
- On `[K]`, a Zergling wave comes in and the finished beacon cannons shoot it down on their own.

## Concepts
```
 ① Indoor floor bit    ── only Installation indoor floor tiles carry a build-exception bit
        │
        ▼ building placement check
 ② Beacon exception    ── if the type is a beacon (194–199) and the tile has that bit, terrain errors are skipped
        │                  occupancy, unit overlap, resources and power are still checked
        ▼
 ③ Beacon as building  ── load beacon 196 with the Photon Cannon's look, weapons, cost and requirements
        │
        ▼
 ④ Probe build order   ── put the type and position in, then give the Probe a build order
```

### ① Indoor floor bit — a mark only Installation has
When a map loads, the engine copies bit 15 (`0x8000`) of the tileset's CV5 ([CV5 Pointer](reference.md#eud-6d5ec8)) group flags into the top bit (`0x80000000`) of the runtime tile flags that [Tile Flags Pointer](reference.md#eud-6d1260) points to.
- Across all eight stock tilesets, this bit exists only in the 153 indoor floor groups of Installation ([Tileset](reference.md#game-ec) value `2`). The other seven tilesets have none.
- The bit is copied from the tileset at map load. You cannot paint it onto arbitrary tiles during the game to create new build exceptions.

### ② Beacon exception — only terrain errors are skipped
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)

The placement ghost, placement command packets, worker build orders ([Build (SCV)](reference.md#dat-orders-30), [Build (Probe)](reference.md#dat-orders-31), and the Drone's [Drone Mutate](reference.md#dat-orders-26)) and Terran building landing ([Land (Building)](reference.md#dat-orders-71)) all call the same tile placement check.
- Where it would raise an unbuildable (`Unbuildable`, `0x00800000`), cliff or creep error, it skips the terrain error and allows placement if the type is one of the six beacons ([Zerg Beacon](reference.md#dat-units-194) to [Protoss Flag Beacon](reference.md#dat-units-199), `194`–`199`) and the tile's top bit is set.
- The checks that follow are unchanged. Existing building occupancy (`Occupied`, `0x08000000`), unit overlap, resources and power requirement (`RequiresPsi`) are checked as usual.
- The exception is keyed on the type number. That is why a stock [Protoss Photon Cannon](reference.md#dat-units-162) stays blocked on the same floor even with its power requirement removed.

### ③ Beacon as building — load the Photon Cannon onto beacon 196
→ Concept card: [Requirement table](concepts/unit-reqs.md)

A stock [Protoss Beacon](reference.md#dat-units-196) gets stuck in three places. It has no entry in the requirement table, so the first check rejects it; its default gas cost is `100`; and its stock iscript has no warp-in animation, so warping in leaves a rock. Write these values once in `onPluginStart()`.
- Look: set [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) to `60` (the Photon Cannon flingy). It has warp-in, attack and death animations, so no rock appears.
- Traits: set [Units.dat - Advanced Flags](reference.md#eud-664080) to `0x54008001` (building, detector, auto-attack, mechanical, no power requirement) and [Units.dat - Size Class](reference.md#eud-662180) to `3` (large). With the stock size `0` (independent), every hit only takes off 0.5.
- Size and cost: [Units.dat - Building Dimensions](reference.md#eud-662860) width `64`, height `64` (64×64 pixels, 2×2 tiles), [Units.dat - Mineral Cost](reference.md#eud-663888) `150`, [Units.dat - Gas Cost](reference.md#eud-65fd00) `0`.
- Combat: put the Photon Cannon weapons `80` and `81` in [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0), set the init and idle orders to [Guard (Building)](reference.md#dat-orders-18), and set [Units.dat - Attack Unit Order](reference.md#eud-663320) to [Attack (Building)](reference.md#dat-orders-19).
- Availability: [Player Units available](reference.md#game-18c) is a fixed entry in the global table, 228 cells per player. Write `1` at `player×228 + 196` from the table start `0x57F27C`. For P1 that is `0x57F340`.
- Requirements: change cell 534 of [Unit Reqs data](reference.md#eud-514178) to `196` and cell 537 to `0xFFFF`, and point [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) straight at `535`. The entry that was `[171, 0xFF02, 64, 0x009B, 0xFFFF]` becomes `[196, 0xFF02, 64, 0xFFFF]`, so a Probe can build it with no prerequisite building.

### ④ Probe build order — have a worker build it from a trigger
→ Concept card: [Current order](concepts/current-order.md)

Put the type in the [Build Queue 1](reference.md#cunit-98) cell that the Probe's [Build Queue Slot](reference.md#cunit-a4) points to, write a position aligned to the 32-pixel tile grid into [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), then set [Main Order ID](reference.md#cunit-4d) to `31` ([Build (Probe)](reference.md#dat-orders-31)). The Probe walks there, pays the normal cost and warps the building in.

```eps
function orderProbeBuild(probe, uid, x, y) {
    const slot = bread(probe + 0xA4);          // Build Queue Slot
    if (slot >= 5) return 0;
    wwrite(probe + 0x98 + slot * 2, uid);      // type to build
    wwrite(probe + 0x58, x & 0xFFE0);          // Order Target X (32-pixel aligned)
    wwrite(probe + 0x5A, y & 0xFFE0);          // Order Target Y
    dwwrite(probe + 0x5C, 0);                  // Order Target Unit
    bwrite(probe + 0x4E, 0);                   // Main Order State
    bwrite(probe + 0x4D, 31);                  // Build (Probe)
    return 1;
}
```

## Caveats
- **It only works on Installation indoor floors.** The seven outdoor tilesets have none of this bit, so building on water, cliffs or space void cannot be unlocked this way. Even inside Installation, the 447 wall, pit, ramp and doodad groups lack the bit and stay blocked.
- **The data you change is shared by the whole map.** Beacon 196's Units.dat values and requirement table cell 534 change the same way for every player. Cell 534 is the entry of stock building 171 ([Protoss Robotics Support Bay](reference.md#dat-units-171)), so use another spot if your map needs that building. Patch in `onPluginStart()` so it lands before the first requirement lookup.
- **Beacons bring their own traits.** Right after a `194`–`199` unit spawns, the engine sets bit 21 (no collision) in its [Status Flags](reference.md#cunit-dc). To use it as a wall that blocks paths, clear that bit after it completes. Right-clicking it gives a move instead of an attack, while attack-move still attacks it normally. Computer AI skips this building only when picking the next region to attack, and AI units that come nearby shoot it too.
- **The occupancy check remains.** You cannot stack a building on top of an existing one.
- **Respect the size limits.** Keep the footprint at 6×8 tiles or less and [Units.dat - Sight Range](reference.md#eud-663238) at `11` or less.
