# Units Moved Between Draw Layers in Real Time

## What the video shows
- `[J]`: the Battlecruiser drops to layer 1 and flies beneath ground buildings and units, while the Ultralisk and Siege Tank rise to layer 24 (the tank turret to 25) and walk over Dark Swarm and air units.
- `[K]`: the Battlecruiser goes to layer 25 above Dark Swarm, while the Ultralisk and Siege Tank go to layer 17 (turret 18), sandwiched above air units and below Dark Swarm.
- `[L]`: back to layer 16 for the Battlecruiser and layer 4 for the Ultralisk and Siege Tank (turret 5). Selection, HP and movement never break during the changes. The on-screen text is each unit's layer number.

## Concepts
```
 ① 32 layers            ── the screen draws in order of the low 5 bits (0-31) of the sprite elevation · direct writes do not show
        │
        ▼ so
 ② One-frame table + Close Door ── write the target layer into the type's elevation field and the Close Door order copies it to the sprite
        │                           movement, pathing and collision are left alone
        ▼ if there is a turret
 ③ Raise the turret too ── the uninterruptible bit keeps the turret order from being wiped; the turret goes one layer up
        │
        ▼ very start of the next frame
 ④ Restore and correct  ── restore the table, and give units delayed by the 150-frame timer reshuffle one more push
```

### ① 32 layers — the elevation field sets the draw order
A sprite's [Elevation Level](reference.md#csprite-0d) is fenced off so that reads and writes only reach a virtual store separate from the real sprite; writing it directly does not show on screen.
- The renderer uses the low 5 bits of the real elevation (`0`-`31`, 32 layers) as its top sort key and draws from the lowest layer to the highest.
- Stock units only use layer `0` (beacons `194`-`199`), `1` (`191`-`193`, `204`, `214`), `2` (Larva and Spawning Pool), `3` (Bunker), `4` (normal ground units and buildings), `16` (large air), `18` (small air) and `19` (Dark Swarm and Disruption Web); `20`-`31` are empty.

### ② One-frame table + Close Door — the engine copies the elevation for you
→ Concept card: [Current order](concepts/current-order.md)

When the [Close Door](reference.md#dat-orders-169) order is entered with its signal bit on, it copies that unit type's [Units.dat - Elevation Level](reference.md#eud-663150) value into the real sprite elevation and then returns to the default idle order ([Units.dat - Idle Order](reference.md#eud-664898)).
- Write the target layer (`0`-`31`) into that type's Units.dat - Elevation Level, set [Order Queue Timer](reference.md#cunit-85) to `0`, turn on `1` in [Order Signal](reference.md#cunit-4f), then write `169` to [Main Order ID](reference.md#cunit-4d). It runs on the next frame.
- Unlike the similar [Reset Collision (2 Units)](reference.md#dat-orders-150), it does not touch [Movement State](reference.md#cunit-97), [Pathing Pointer](reference.md#cunit-100), [Pathing Flags](reference.md#cunit-105) or the ground collision mark. A Battlecruiser lowered to layer 1 keeps flying, and an Ultralisk raised to layer 24 keeps its ground pathing and collision.
- No animation change is called, so no rock appears.
- If the same type is called several times in one tick, keep the original value read the first time and use it for the restore.

```eps
// Change only this type's (uid) slot in the global Units.dat - Elevation Level table (0x663150) for one frame
function queueElevationSingle(u, uid, layer) {
    bwrite(0x663150 + uid, layer & 31);           // target layer (0-31)
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x1000); // Status Flags: uninterruptible (③)
    bwrite(u + 0x85, 0);                          // Order Queue Timer: run next tick
    bwrite(u + 0x4F, bread(u + 0x4F) | 1);        // Order Signal: signal bit
    bwrite(u + 0x4D, 169);                        // Main Order ID: Close Door
}
```

### ③ Raise the turret too — keep the body from wiping the turret order
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md), [Unit status and advanced flags](concepts/unit-flags.md)

For units with a [Sub Unit](reference.md#cunit-70), like tanks and Goliaths, the turret's order runs right after the body's in the same frame. As the body returns to idle, it overwrites the turret's order with [Guard (Subunit)](reference.md#dat-orders-4), wiping the turret's Close Door before it ever runs.
- Turn on `0x1000` (order cannot be interrupted) in [Status Flags](reference.md#cunit-dc) on both the body and the turret. The body's chained overwrite and same-tick command cancels are blocked, so the turret also runs Close Door in the same frame. When it finishes, the engine clears `0x1000` by itself and the turret returns to its usual idle.
- Write one layer higher than the body (up to 31) into the turret type's elevation field so the turret is always drawn right above the body. When going back to stock, the body ends up on layer 4 and the turret on 5, while both table values return to the original 4.

### ④ Restore and correct — getting past the 150-frame reshuffle
At the very start of each frame's triggers, restore Units.dat - Elevation Level for every type whose Close Door has finished.
- Every 150 frames the engine redistributes every unit's Order Queue Timer over `0`-`7`. If the frame after the request lands on that tick, Close Door is delayed and may read the original elevation after the table is already restored.
- So on the next frame, if the order is still `169` with the signal bit still set, put `0` into Order Queue Timer once more and restore only after it finishes.

```eps
// flushElevationRestores(): start of next frame's triggers, for each queued unit
if (bread(u + 0x4D) == 169 && (bread(u + 0x4F) & 1) != 0 && age < 2) {
    bwrite(u + 0x85, 0);          // delayed by the reshuffle: push once more
} else {
    bwrite(0x663150 + uid, orig); // finished: restore the table slot
}
```

## Caveats
- **The elevation field is shared by every player's units of that type.** During the one changed frame (up to two if it overlaps the 150-frame reshuffle), units of that type (and of the turret type, if any) that get created or run an elevation-resetting order may inherit the temporary layer. Sending two units of the same type to different layers in the same frame unifies them on the later value, so split the calls one frame apart.
- **Passing through movement state 0 re-decides ground versus air, or resets the layer.** When [Movement State](reference.md#cunit-97) passes through `0` because of an unload from a transport or Bunker, a `MoveUnit` or a Recall, the engine re-decides ground pathing versus air flight by whether the elevation at that moment is below 12. A layer-1 Battlecruiser then moves like a ground unit and a layer-24 Ultralisk like an air unit, so do not use `MoveUnit` on units whose layer you changed. Unburrowing and Reset Collision (order `150`) restore the Units.dat elevation first, so movement stays intact while the layer resets and must be applied again.
- **Overlap and projectile height follow the layer too.** Layers 4 and below also apply Y-coordinate sorting; layers 5 and above overlap by layer number and sprite order. Projectiles are created on the target's elevation + 1 (the attacker's, for ground-position attacks).
- **The order is interrupted once on the switch frame.** The unit returns to its default idle order, so a pending move is cut once, and special units with the ignore-collision bit get it cleared. Called during an uninterruptible attack motion, the unit returns to idle 2-3 frames after the motion ends.
- **Filter out units that cannot take it.** Exclude burrowed, incomplete, loaded (transport or Bunker) and disabled units, units with [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running, buildings that are upgrading, calls on a turret alone, and units with special return orders such as nukes, Scanner Sweeps, Interceptors and Scarabs.
