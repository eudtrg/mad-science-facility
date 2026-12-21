# Adjustable Flee Distance for Units Under Fire

## What the video shows
At the top, two P1 Zealots and two Firebats are hit by two Mutalisks; at the bottom, three Dragoons are hit by unseen Dark Templar.

- `[J]` stock (+192): the units that were hit fall back about 6 tiles away from the attacker.
- `[K]` reverse (−192): under the same attack they charge straight back at the attacker.
- `[L]` toggles between block (0) and wide (+448). With block they stand in place while being hit; with wide they scatter more than 14 tiles away.

## Concepts
```
 Hit it cannot answer (air attacker · undetected cloak) · worker hit
        │
        ▼
 ① Five-cell distance table ── takes [192][128][64][32][16] in order
        │
        ▼ direction away from attacker × distance
 ② Signed multiply          ── distance × sin/cos (±256) >> 8
        │                      0 stays in place; negative flips the direction 180 degrees
        ▼
 ③ Pick a spot and move     ── clamp to the map; ground units take the first reachable spot → move order
```

### ① Five-cell distance table — stock 192, 128, 64, 32, 16 pixels
[Flee Distance Table](reference.md#eud-51abfc) is five signed 4-byte integers, 20 bytes in all, at a fixed entry in a global table (`0x51ABFC`). Stock values are `192, 128, 64, 32, 16` pixels (6, 4, 2, 1 and 0.5 tiles).
- The engine tries a flee spot with the first cell's distance, and if a wall or terrain blocks it, moves on to the next cell, up to all five.
- Writing all five cells at once takes effect right away on units in their stock idle state, and the stock values can be restored at any time.

```eps
function setFleeDistances(d0, d1, d2, d3, d4) {
    if (isSafeFleeDistance(d0) == 0 || isSafeFleeDistance(d1) == 0
        || isSafeFleeDistance(d2) == 0 || isSafeFleeDistance(d3) == 0
        || isSafeFleeDistance(d4) == 0) return 0;  // write nothing if any is out of range
    backupFleeDistances();
    dwwrite(0x51ABFC + 0, d0);
    dwwrite(0x51ABFC + 4, d1);
    dwwrite(0x51ABFC + 8, d2);
    dwwrite(0x51ABFC + 12, d3);
    dwwrite(0x51ABFC + 16, d4);
    return 1;
}

// Charge straight back at the attacker (-192, -128, -64, -32, -16)
function setFleeReverseCharge() {
    setFleeDistances(0xFFFFFF40, 0xFFFFFF80, 0xFFFFFFC0, 0xFFFFFFE0, 0xFFFFFFF0);
}
```

### ② Signed multiply — 0 stays put, negative goes the other way
When a unit is hit by an attack it cannot answer, the engine's flee position calculation finds the angle pointing away from the attacker and feeds the table's distances, in order, into a polar conversion.
- The conversion multiplies the sine/cosine table (`-256` to `+256`) by the distance with a 32-bit signed multiply and divides with an arithmetic right shift (`>> 8`).
- With `0`, the offset is `(0, 0)`, so the flee spot is where the unit already is. A large positive value scatters it that much farther.
- A 32-bit two's complement negative (for example `-192` = `0xFFFFFF40`) flips the vector's sign, producing a spot turned 180 degrees toward the attacker.

### ③ Pick a spot and move — one stock move order
→ Concept card: [Current order](concepts/current-order.md)
- The candidate position is always clamped inside the map bounds. Ground units take the first spot in the same connected region that is actually reachable; air units take the first spot as is. If all five are blocked by walls or water, it returns the current position and stops.
- It only issues the stock move order [Ignore (Normal)](reference.md#dat-orders-6) to the chosen spot, so no rock appears from calling a missing animation.
- Even in stock, 13 idle and patrol orders ([Guard (Player)](reference.md#dat-orders-3), [Guard (Normal)](reference.md#dat-orders-2), [Patrol (Normal)](reference.md#dat-orders-152) and others) already have [Orders.dat - Can Flee When Attacked](reference.md#eud-664c80) at `1`. So without touching the order table, it works in the default idle state right after a unit spawns.

### Blocking with 0, and patrols
With every cell at `0`, the hit reaction issues [Ignore (Normal)](reference.md#dat-orders-6) to the current position, arrives at once and returns to [Guard (Player)](reference.md#dat-orders-3). The unit moves 0 pixels despite being hit.
- A human-owned unit on patrol does not run, but its patrol is cancelled and it idles in place.
- The computer-only flee path does not issue a move order at all when the flee spot equals the current position.

## Caveats
- **The five cells are shared by the whole game.** They apply to the flee reaction of allies, enemies, computers and critters alike. With reverse flee on, enemy workers and non-combat units also run toward you when hit. After restoring, the stock `192, 128, 64, 32, 16` applies from the next hit.
- **Keep distances within `±16384` pixels and cell indexes within `0` to `4`.** At an absolute distance of `8,388,608` or more the 32-bit multiply overflows and the direction goes wrong, and writing past the fifth cell overwrites the memory next to it. That range still covers the largest map diagonal (11,585 pixels).
- **It only applies when the unit cannot fight back.** If an enemy it can attack is visible, it fights back normally instead of fleeing. Workers flee when hit whether or not they have a weapon.
- **During combat orders such as hold and attack-move, units do not flee in stock.** To use this during [Hold Position (Normal)](reference.md#dat-orders-107) or [Attack Move](reference.md#dat-orders-14), also open those orders' flee flag with the "Squads Scattering From Attacks They Cannot Answer" technique.
- **Blocking with `0` cancels patrols.** A human-owned unit hit while patrolling switches to idling in place.
