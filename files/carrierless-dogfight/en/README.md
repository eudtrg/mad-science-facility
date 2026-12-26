# Fighters That Strafe and Loop Like Interceptors

## What the video shows
The text at the bottom shows, per act, the distance flown, loops and damage, shots per class, and kills and Order 69 catches.

- `[J]`: the same duel of 2 Wraiths and 2 Scouts, side by side. On the left they use the stock attack order, so they hover at weapon range and fire in place. On the right they use Order 64, so they fire as they swoop past, overshoot and swing wide to come back in.
- `[K]`: a Wraith, Scout, Corsair, Mutalisk and Battlecruiser strafe an air target (a Battlecruiser) and a ground target (a Siege Tank) with the same three writes. The Battlecruiser loops slowly and wide.
- `[L]`: 4 Wraiths take on 4 Scouts and a flagship Battlecruiser. Every kill drops fighters into Order 69, and each one is re-aimed at the nearest enemy in the same frame. Drag-selecting the squadron and right-clicking the flagship turns that attack command into Order 64 too, and clearing a wave brings the next one in.

## Concepts
```
 ① Three writes          ── Order Target Unit = enemy · Main Order State = 3 · Main Order ID = 64
        │                   parent (+0xC0) 0 → shield and distance recalls off · the no-parent kill is only in state 0
        ▼
 ② Strafe and loop        ── state 3: fire on the move, within 50 px + stopping distance of the target → point ±128 px from it (state 4)
        │                   state 4: within 50 px of that point → point ±256 px from the target (state 5) → on arrival, state 3
        ▼ when the target dies
 ③ Catch Order 69         ── 69 kills a unit with no parent on its next update
        │                   units update before triggers, so a trigger in the same frame rewrites ① at the nearest enemy
        ▼
 ④ Choose the fighters    ── only air units that do not use the +0xC0..+0xCC union for something else
```

### ① Three writes — Interceptor attack with no parent
→ Concept card: [Current order](concepts/current-order.md)

[Move&Attack (Interceptor)](reference.md#dat-orders-64) reads its parent Carrier straight from the [Vulture - Spider Mines](reference.md#cunit-c0) slot (`+0xC0`). A fighter that never came out of a hangar has 0 there.
- With parent 0, two recall checks are off: returning when the current [Shield Points](reference.md#cunit-60) drop below 1/4 of the Interceptor's max shield ([Units.dat - Shield Amount](reference.md#eud-660e00)[73]), and returning when the target gets farther than the parent's seek range (Units.dat - Seek Range) + 2 tiles.
- The code that kills a unit with parent 0 is only in state 0 (launch). Writing `3` to [Main Order State](reference.md#cunit-4e) skips the launch and goes straight to the fight.
- The three fields are [Order Target Unit](reference.md#cunit-5c), Main Order State and [Main Order ID](reference.md#cunit-4d), with the order number written last. The order runs every 9 frames and rewrites [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a) to the target's position.
- If invincible (`0x04000000`) is on in the target's [Status Flags](reference.md#cunit-dc), Order 64 treats the target as lost.

```eps
function strafe(u, t) {
    if (!canStrafe(u) || !validTarget(u, t)) return 0;  // type and parent 0 from ④ / living, non-invincible enemy
    dwwrite(u + 0x5C, t);        // Order Target Unit
    bwrite(u + 0x4E, 3);         // Main Order State 3: skip the launch state
    bwrite(u + 0x4D, 64);        // Main Order ID: Move&Attack (Interceptor)
    return 1;
}
```

### ② Strafe, overshoot, loop — states 3 → 4 → 5 → 3
→ Concept card: [flingy](concepts/flingy.md)

- State 3: while the target is in weapon range the fighter fires without stopping, using its air weapon on air targets and its ground weapon on ground targets. Once within 50 px plus its stopping distance of the target, it turns toward the target's position plus −127..128 px on each axis and moves to state 4.
- State 4: within 50 px of that point it picks one twice as far (−254..256 px) and moves to state 5.
- State 5: within 50 px of that point it flies back at the target and returns to state 3.
- The points come from the game's random numbers and are flipped back if they fall off the map. Loop size and speed follow the unit's movement values (Top Speed, Turn Radius).
- To keep the fight on screen, the demo sets Main Order State back to `3` when a fighter leaves the arena box in state 4 or 5. State 3 turns it straight back at the target.

### ③ Catch Order 69 — re-aim in the frame the target dies
- When the target dies, the engine clears every Order Target Unit and [Auto-Target Unit](reference.md#cunit-7c) that pointed at it.
- The next Order 64 update with no target looks at Auto-Target Unit, and if that is empty too it switches to [Return To Parent (Interceptor)](reference.md#dat-orders-69).
- Order 69 kills a unit with parent 0 on its next update. Units update before triggers, so rewriting ① at the nearest enemy in that same frame's trigger brings the fighter back before it dies. With no enemy left, it is parked on [Guard (Player)](reference.md#dat-orders-3).
- If Auto-Target Unit holds an enemy, Order 64 gives that enemy the stock attack order ([Attack Unit (Normal)](reference.md#dat-orders-10) for a Wraith) instead of 69, and the fighter goes back to hovering. Being attacked writes the attacker into this slot, so the demo keeps it at 0 every frame while the fighter is on Order 64.
- Attack-family orders ([Attack](reference.md#dat-orders-8) to [Attack Move](reference.md#dat-orders-14)) from a right-click, attack-move or automatic pickup get ① written on the same target, turning them into Order 64. The flagship right-click in `[L]` takes this path. Move, Stop and Hold are left alone.

```eps
// Every frame, for every fighter (trigger phase)
function recover(u) {
    const order = bread(u + 0x4D);
    if (order == 64) { dwwrite(u + 0x7C, 0); return 0; }  // empty Auto-Target Unit
    if (order != 69) return 0;                            // Return To Parent: dies on the next update
    const t = nearestFoe(u);
    if (t == 0 || strafe(u, t) == 0) park(u);             // no enemy left: Guard (Player)
    return 1;
}
```

### ④ Choose the fighters — air units that leave the union alone
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

`+0xC0`..`+0xCC` is a union whose meaning depends on the unit type. Order 64 reads `+0xC0` as the parent without checking the type, so it is never given to a unit that uses this slot for something else.
- Types that use the union: buildings, the Carrier and Reaver family (`72`, `81`, `82`, `83`), Interceptors and Scarabs (`73`, `85`), Vultures (`2`, `19`), the Ghost family (`1`, `16`, `99`, `100`, `104`), workers, resource units and carried pickups.
- Air units that can be used: Wraith `8`, Battlecruiser `12`, Mutalisk `43`, Guardian `44`, Valkyrie `58`, Corsair `60`, Devourer `62`, Scout `70`. The demo uses five of them (Wraith, Scout, Corsair, Mutalisk and Battlecruiser) and checks every frame that `+0xC0` is still 0.
- No DAT field changes. The Interceptor shield threshold ([Units.dat - Shield Amount](reference.md#eud-660e00)[73]) is not read either because the parent is 0, so real Carriers and Interceptors on the map behave as stock.

## Caveats
- **Catch Order 69 every frame.** Missing a single frame lets the fighter die on its next update. Use it with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
- **Invincible targets cannot be held.** With the target's invincible bit on, Order 64 loses it at once and goes to 69.
- **Units with no ground weapon only fly past ground targets.** Corsairs, Valkyries and Devourers loop over a ground target but never fire.
- **The loops are wide.** The state 5 point can be 256 px from the target on each axis. In tight spaces, pull fighters that leave a box back to state 3 as in ②.
- **Player commands take a fighter off Order 64.** Move, Stop and Hold become stock orders, and putting the fighter back on Order 64 is up to the trigger. The demo only converts attack-family orders and idle Guard.
