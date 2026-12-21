# A Wind Zone That Pushes Out Only Air Units

## What the video shows
On the left is the wind zone (4×4 cells) with its corners marked by four Pylons; inside are 4 Corsairs and some Marines, and there are Corsairs outside it. On the right is a 3×3-cell sensor zone. The on-screen text is the air unit count in both zones.

- Turning the wind on with `[J]` pushes the Corsairs in the zone out in every direction. The Marines standing inside and the Corsairs outside the zone do not move. Pressing it again turns the wind off.
- `[K]` switches the strength between strong (192) and weak (32). With weak wind they get pushed out more slowly.
- `[L]` calls the Corsairs back to the middle of the zone, and they get chased out again as soon as they arrive. As Corsairs come and go in the right-hand sensor zone, its count changes right away.

## Concepts
```
 repulseMap Pointer ──▶ 171×171 byte grid (one cell = 48×48 pixels)
                          cell value = number of air units over that cell
                          the engine only does +1 on spawn · −1/+1 on crossing cells · −1 on removal
        │
 ① Add strength      ── +strength once to turn on, − the same to turn off · no per-frame writes needed
        ▼
 ② Only air is pushed ── pushed when its own cell value CL ≥ 2
        │                 stopped/arrived: 0.25 × (⌊CL/4⌋ + 1) pixels per frame → driven out of the zone
        │                 while moving:    only ±0.5 pixel jitter → can cross if it does not stop
        ▼
 ③ Air density sensor ── just read the cell bytes for the area's air unit count (subtract strength in windy cells)
```

### ① Add strength — written once, it stays
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The air repulsion grid that [repulseMap Pointer](reference.md#eud-6d5cd8) points to is 171×171 bytes (29,241 bytes) regardless of map size. It is zeroed once at game start and is not cleared every frame.
- One cell is 48×48 pixels. The cell for pixel `(px, py)` is `cx = px / 48`, `cy = py / 48`, at address `start + cy × 171 + cx`.
- During the game, the engine only adds `+1` to a cell when an air unit spawns there, `−1` to the old cell and `+1` to the new one when it crosses a 48-pixel cell boundary, and `−1` when it disappears.
- So a non-zero strength added once just stays. Subtract the same value when turning it off and the real air unit count comes back intact.
- Only read the pointer cell. The pointer's numeric value can differ by client language pack, so do not store the number or compare it by size; only check whether it is `0` and use it as the start address. Used this way, the grid contents and the pushing are the same in every window.

```eps
// Add wind strength to cell (cx, cy) once (capped at 255)
function addWindCell(cx, cy, strength) {
    if (cx >= 171 || cy >= 171 || strength == 0) return;
    const base = dwread(0x6D5CD8);       // repulseMap Pointer (read only)
    if (base == 0) return;
    const addr = base + cy * 171 + cx;
    var next = bread(addr) + strength;
    if (next > 255) next = 255;
    bwrite(addr, next);
}
```

### ② Only air is pushed — stop and get thrown out, keep going and pass through
The air push step does not compare neighbouring cells; it reads only the 1-byte value of the cell the unit is on (`CL`) and pushes it if `CL ≥ 2`.
- A unit that is stopped or has arrived at its destination gets a multiplier of `⌊CL / 4⌋ + 1` and is pushed `0.25 × (⌊CL / 4⌋ + 1)` pixels per frame. Strength 32 gives 2.25, 128 gives 8.25, 192 gives 12.25 and 255 gives 16 pixels.
- The maximum of 16 pixels is less than the target-following limit (24 pixels), so the move target position gets pushed along too. The unit is driven out without stopping until it reaches a cell outside the zone with `CL ≤ 1`.
- While carrying out a move command, the multiplier is skipped and the unit gets only ±0.5 pixels of jitter per frame. It can cross without stopping, but the moment it stops or arrives inside the zone, it is thrown out fast.
- The push direction follows each unit's initial random angle (including bounces off the map edge), scattering them in all directions.
- Ground units, landed or lifted buildings, Carrier Interceptors, Cocoons and Map Revealers are neither registered in this grid nor pushed by it.

### ③ Air density sensor — counts without walking through units
In a normal frame, unit movement runs before triggers. Reading cells from a trigger gives the number of air units that just finished moving, without going through units one by one. Added strength takes effect from the next frame's movement.
- For a rectangular area, add up the cell values.
- In cells with wind turned on, subtract the added strength from each cell to get the real unit count.

## Caveats
- **The grid is shared by every player's air units.** In cells with wind on, all air units are pushed out regardless of ally or enemy.
- **A cell over 255 causes errors.** If `strength + real air unit count` goes over 255, it stops at 255, and the count is off by that much later when units leave or the wind is turned off. Use `192` normally (safe up to 63 units per cell) and `128` on maps with heavy air stacking (safe up to 127).
- **Pair on and off with the same strength.** When changing strength, subtract the current strength first and then add the new one.
- **It cannot stop air units that fly straight through without stopping.** The wind is a barrier that drives out units that stop or arrive; units crossing quickly pass through.
