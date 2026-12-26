# A Moving Dark Swarm Shield That Can Be Shot Down

## What the video shows
- P2's Dark Swarm patrols back and forth on its own, covering a Zealot in the middle. Marines fire in volleys, but the Zealot's HP does not move.
- Turning the gate off with `[J]` makes the Marines' shots land on the Zealot right away, even though the cloud is still there. Turning it back on restores the shield.
- Sending a P1 Wraith squad in with attack-move via `[K]` makes the Wraiths target the moving cloud on their own and shoot it down. `[L]` resets the arena.

## Concepts
```
 ① Map-wide switch ── the [Dark Swarm, P12] cell of the completed unit count table
        │  0 → skips the Dark Swarm check entirely / 1 or more → check runs
        ▼
 ② Finding clouds ── only checks whether a nearby unit's type is Dark Swarm (ignores owner)
        │  → a P2-owned Dark Swarm works as a shield too
        ▼
 ③ A moving body ── advanced flags (turn, move, flyer) + flingy speed and turning + HP and size
        │
        ▼
 ④ Patrol order ── keeps it from expiring and moves it between two points
```

### ① Map-wide switch — one table cell turns the whole map on or off
The Dark Swarm miss check for ranged bullets looks first at the Dark Swarm / P12 cell of [Completed Unit Counts Table](reference.md#game-5cf4), not [All Unit Counts Table](reference.md#game-3234). That cell is the fixed entry `0x5873F0` inside the global table.
- At `0`, the area search is skipped entirely and nothing misses because of Dark Swarm. Terrain-based misses, such as from high ground, still apply.
- At `1` or more, the Dark Swarm check is on. It switches within one frame without touching the cloud's graphic or position.
- When the engine's completed count update would go negative, it clamps to `0`. With no P12 Dark Swarm on the map, the engine never touches this cell and the trigger owns it.

### ② Ownerless cloud search — player Dark Swarms become shields too
The search that runs after the gate only checks whether a candidate unit's type is [Dark Swarm](reference.md#dat-units-202) (`202`). It does not look at the P12 unit list or [Player ID](reference.md#cunit-4c). So a Dark Swarm owned by an ordinary player such as P2 works as a ranged-miss shield as is, with no changes to unit lists.

### ③ A moving body — advanced flags and flingy
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

- [Units.dat - Staredit Availability Flags](reference.md#eud-661518) `0x1CF`: lets `CreateUnit` create it at run time.
- [Units.dat - Advanced Flags](reference.md#eud-664080) `0x18000004`: turns on can-turn (`0x10000000`), can-move (`0x08000000`) and flyer (`0x4`) and drops invincibility. The turn and move bits are copied into [Status Flags](reference.md#cunit-dc) when the unit is created, so giving only flyer leaves it frozen in movement state `2`. Using `0x18000000` without flyer makes a ground cloud that also shields itself from ranged attacks.
- [Units.dat - Size Class](reference.md#eud-662180) `3` (large): with stock `0`, damage is cut to the 0.5 minimum. [Units.dat - Movement Flags](reference.md#eud-660fc8) `197` (`0xC5`, the same air movement as a Wraith). [Units.dat - Max HP](reference.md#eud-662350) is `HP × 256` (1 or more).

→ Concept card: [Flingy](concepts/flingy.md)

- Dark Swarm flingy ([Dark Swarm](reference.md#dat-flingy-125)): [Flingy.dat - Movement Control](reference.md#eud-6c9858) `0` (moves by flingy values), [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `900`, [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `60`, [Flingy.dat - Halt Distance](reference.md#eud-6c9930) `100`.
- Always raise [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) to `1` or more (`40` recommended). At stock `0`, the cloud flies straight without turning while it is far from the destination, then the game divides by zero and crashes on a frame within 32 pixels of the destination where the heading is off.
- The Dark Swarm image ([Dark Swarm](reference.md#dat-images-337)) has [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0`, so the engine ignores walking animation requests other than init and death on its own, and death ends normally. So no rock appears whether it moves or is shot down.

### ④ Permanent patrol — keeping it alive and on the move
→ Concept card: [Current order](concepts/current-order.md)

Setting the created cloud's [Remove Timer](reference.md#cunit-110) to `0` keeps it from disappearing. For patrol, clear the target and order state, then give it [Patrol (Normal)](reference.md#dat-orders-152) directly.

```eps
function setDarkSwarmGate(enable) {
    if (enable != 0) dwwrite(0x5873F0, 1);  // completed count table [Dark Swarm, P12]
    else             dwwrite(0x5873F0, 0);
}
function patrolSwarm(u, dstX, dstY) {
    wwrite(u + 0x58, dstX);   // Order Target X
    wwrite(u + 0x5A, dstY);   // Order Target Y
    dwwrite(u + 0x5C, 0);     // Order Target Unit
    bwrite(u + 0x4E, 0);      // Main Order State
    bwrite(u + 0x54, 0);      // Main Order Timer
    bwrite(u + 0x85, 0);      // Order Queue Timer
    bwrite(u + 0x4D, 152);    // Patrol (Normal)
}
```

Write the turning point to [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a), write `0` to [Order Target Unit](reference.md#cunit-5c), [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85), and set [Main Order ID](reference.md#cunit-4d) to `152`.

### The shield can be widened up to 256 pixels
The Dark Swarm search clips its window to 256×160 pixels, the largest width and height computed at map load. Changing [Units.dat - Unit Dimensions](reference.md#eud-6617c8) before creating the cloud widens it up to 256 pixels horizontally (1.6×), while height still stops at 160 pixels. Unlike the Disruption Web, going beyond that does not widen the shield and instead shifts the covered area toward the lower right of the box.

## Caveats
- **The changed tables apply to every player's Dark Swarm.** P12 Dark Swarms cast by stock Defilers also become airborne and destructible. On top of that, the engine raises and lowers the switch cell every time a P12 cloud appears or disappears. Use it on maps without Defilers, or keep the invincible bit `0x04000000` in [Status Flags](reference.md#cunit-dc) on P12 clouds.
- **Keep all three safety guards.** Set Turn Radius to `1` or more before moving it, and never change image 337's Use Full Iscript to `1`. Removing `0x18000000` from Advanced Flags leaves it standing still even with a patrol order.
- **Dark Swarms cannot be selected.** They cannot be clicked or drag-selected and do not show on the minimap, so move them only with patrol or move orders or triggers. Enemy anti-air auto-targeting and attack-move shoot-downs work normally.
- **Some attacks pierce it by stock rules.** Melee attacks go straight through a Dark Swarm at full damage. Splash-type weapons ([Weapons.dat - Effect](reference.md#eud-6566f8) `2`, `3`, `5`) also deal damage, but detonate 30 pixels short of the target, so weapons with a small inner splash radius such as Siege Tank shells drop to half or a quarter damage inside the cloud.
