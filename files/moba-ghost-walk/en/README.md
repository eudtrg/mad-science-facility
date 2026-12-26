# A Ghost Hero Walking Through Unit Walls

## What the video shows
In an arena ringed by Supply Depots, eight Dragoons stand in two rows as a wall in the middle.

- A Marine and a Zealot with ghost walk on head for the wall side by side (`[J]`). The Marine is stopped at the wall; the Zealot walks straight through without pushing a single Dragoon.
- With a wall of Warp Gate buildings set up on the right and the Zealot sent again (`[K]`), it passes the Dragoon wall but stops at the building wall.
- Ghost walk is turned off on the spot and the Zealot is sent back left, where the same Dragoon wall it just passed now blocks it.

## Concepts
```
 ① Turn the bit on     ── set Status Flags bit 23 (0x00800000) once on a non-worker ground hero
        │
        ▼ every time it moves
 ② Three collision paths ── pathfinding, the movement collision check and push collection look at the mover's bit first
        │                    a normal unit in the way is passed through, a grounded building collides
        ▼
 ③ Persist and clear   ── non-workers run the orders that clear this bit only when Templar merge, so it stays; clearing it restores collision at once
```

### ① Turn the bit on — borrow the "gathering" mark
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Bit 23 (`0x00800000`) of [Status Flags](reference.md#cunit-dc) is normally set while a worker is gathering. Set it once on a non-worker ground hero and it ignores unit collision only. No global data is written.
- Eligible units are living ground units that are not workers, buildings or air units. Worker status is only read from the worker bit `0x08` of [Units.dat - Advanced Flags](reference.md#eud-664080); building and air status come from the grounded building bit `0x2` and in-air bit `0x4` of [Status Flags](reference.md#cunit-dc).
- To turn it off, mask any living unit with `0xFF7FFFFF` to clear only bit 23.

```eps
function isEligibleHero(u) {
    if (isAliveUnit(u) == 0) { return 0; }
    if (isWorkerUnit(u) != 0) { return 0; }   // Units.dat worker bit 0x08
    if ((dwread(u + 0xDC) & (FLAG_GROUNDED_BLDG | FLAG_IN_AIR)) != 0) { return 0; }
    return 1;
}

function setGhostWalk(u, enable) {
    if (enable != 0) {
        if (isEligibleHero(u) == 0) { return 0; }
        dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_GHOST_WALK);       // 0x00800000
        return 1;
    }
    if (isAliveUnit(u) == 0) { return 0; }
    dwwrite(u + 0xDC, dwread(u + 0xDC) & FLAG_GHOST_WALK_MASK);      // 0xFF7FFFFF
    return 1;
}
```

### ② Three collision paths — the mover's bit decides
The engine's A* pathfinding obstacle check, the actual movement collision check and the push candidate collector all decide in the same order.
1. If the moving unit's bit 23 is off, it collides as usual.
2. If it is on, the obstacle's grounded building bit in [Status Flags](reference.md#cunit-dc) is checked first. Pathfinding and the movement check return `1` (collide) for a grounded building and `0` (no collision) for a normal unit.
3. The push candidate collector filters candidates by the same rule. Normal units drop out of the push candidates, so the units in the way are not shoved aside.

So the hero neither paths around nor pushes units; it walks straight through the unit wall.
- Grounded buildings still collide. Unwalkable terrain minitiles are checked separately from unit collision, so cliffs and building walls block normally. The hero does not dig into buildings or off the map.
- The check is from the mover's side. When a normal unit with the bit off walks toward a ghost hero, the hero still blocks it as a solid unit.
- If the obstacle also has bit 23 on, the result depends on both units' orders. Unless one is a gathering order they pass each other, so two ghost heroes walk through each other.

### ③ Persist and clear — set once it stays, cleared it returns
→ Concept card: [Current order](concepts/current-order.md)

The only places the engine writes `0` to bit 23 are the collision reset orders [Reset Collision (2 Units)](reference.md#dat-orders-150) and [Reset Collision (Harvester&Mine)](reference.md#dat-orders-151), called when workers finish gathering or construction and when High or Dark Templar merge.
- Non-worker combat units run these orders only when Templar merge. So once set, the bit survives moves and commands such as [Hold Position (Normal)](reference.md#dat-orders-107). There is no need to set it again every frame.
- Clearing it with one mask line when the buff ends brings normal unit collision back immediately. It fits on/off abilities such as a phasing buff, a charge skill or a move that ignores body-blocks.

## Caveats
- **Do not set it on workers, buildings or air units.** For workers such as SCVs, Drones and Probes, the engine clears bit 23 on its own during gather or build commands. The eligibility check rejects workers, buildings and air units up front.
- **Passing through is one-way.** Only the side with the bit on passes through units while it moves. A normal unit walking into a ghost hero is blocked, and two ghost heroes pass each other unless one is on a gathering order.
- **It is safe for multiplayer as is.** The only write is to one unit's [Status Flags](reference.md#cunit-dc), which every player simulates alike, and no global table is touched. Set and clear it in the same order for all players.
