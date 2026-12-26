# Carriers That Launch Interceptors From Far Away

## What the video shows
- `[J]`: With an enemy outpost 45 tiles away, the stock Carrier launches nothing. The fortress Carrier stays perfectly still and launches its interceptors one after another to destroy the target.
- `[K]`: Interceptors fighting far away return when a single bit on their Carrier is turned off. Then a moving target flees: in the direction opposite the Carrier's, the interceptors keep chasing; in the same direction, the leash snaps and they return.
- `[L]`: A cruise-mode Carrier launches interceptors at a distant target while flying. The stock Carrier beside it does not.

## Concepts
```
 Interceptor launch check (256px stock) ─┐
 Interceptor leash check  (320px stock) ─┴─▶ + the Carrier's halt-distance bonus
                                                │ when Movement Flags 0x02 is on
                                                ▼
 ① bonus = Move Speed² ÷ (2 × Flingy Acceleration) >> 8
           speed 1024 · acceleration 1 → +2,048px
                                                │
 ② Fortress     ── Movement State 6: locked in place, launch cleanup keeps 0x02 so the bonus stays
 ③ Recall       ── turn off just 0x02 → bonus 0 → interceptors beyond the leash return
 ④ Cruise mode  ── Movement State 0 + acceleration 1: up to +1,421px while flying
```

### ① Halt-distance bonus — launch and leash add the same value
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- The range check that decides whether a Carrier launches interceptors (256 pixels stock) and the leash check that decides whether an interceptor has strayed too far from its Carrier (320 pixels stock) both compute the Carrier's halt-distance bonus and add it to their base value. Distance is measured between the two units' collision boxes.
- When the Carrier's [Movement Flags](reference.md#cunit-20) `0x02` (bit 1) is on, the bonus is `Move Speed² ÷ (2 × Flingy Acceleration) >> 8`. With [Flingy Acceleration](reference.md#cunit-48) `1` and [Move Speed](reference.md#cunit-3c) `1024`, exactly `+2,048` pixels (64 tiles) are added.
- So the launch check goes from 256 to 2,304 pixels (8→72 tiles) and the leash check from 320 to 2,368 pixels (10→74 tiles). Center-to-center, the distance is longer by the units' sizes.
- Only one Carrier's fields are written; not a byte of any global table changes, and no per-frame loop runs. Other Carriers stay stock.

### ② Fortress — movement state 6 holds the bonus in place
→ Concept card: [Flingy](concepts/flingy.md)
- The halt cleanup a Carrier runs when launching interceptors clears only bits 4, 5 and 6 of Movement Flags and keeps bit 1.
- Add [Movement State](reference.md#cunit-97) `6` and the air deceleration update stops, locking the Carrier in place with 0 pixels of drift, and the bonus stays without any loop.
- Launching starts right away, but interceptors leave one at a time. While it waits in place you can give [Main Order ID](reference.md#cunit-4d) [Hold Position (Carrier)](reference.md#dat-orders-57).

```eps
function armCarrierFortress(u, accel, speed2, dir) {
    if (isCarrierAlive(u) == 0) return 0;            // Carrier or Gantrithor, airborne, alive
    var safeAccel = clampAccel(accel);               // at least 1 (no division by zero)
    var safeSpeed = clampSpeed2(speed2);             // at most 2048 (+8,192px at accel 1, covers whole map)
    bwrite(u + 0x97, 6);                             // Movement State: fortress
    wwrite(u + 0x48, safeAccel);                     // Flingy Acceleration
    dwwrite(u + 0x3C, safeSpeed);                    // Move Speed
    bwrite(u + 0x23, dir & 0xFF);                    // Velocity Direction 1: away from the front
    bwrite(u + 0x20, (bread(u + 0x20) & 0xEF) | 0x02); // clear bit 4, set bit 1
    return 1;
}
```

### ③ Emergency recall — turn off just 0x02
→ Concept card: [Current order](concepts/current-order.md)
- Turning off only `0x02` in the Carrier's Movement Flags during combat (`& 0xFD`) drops the bonus to 0 at the interceptors' next leash check, shrinking the leash to 10 tiles.
- Interceptors fighting beyond it with [Move&Attack (Interceptor)](reference.md#dat-orders-64) switch to [Return To Parent (Interceptor)](reference.md#dat-orders-69) right away and fly back to the Carrier. Turning the bit on again stretches the leash again.

```eps
function cutLeashRecall(u) {
    if (isCarrierAlive(u) == 0) return 0;
    bwrite(u + 0x20, bread(u + 0x20) & 0xFD);        // clear only bit 1
    return 1;
}
```

### ④ Cruise mode — launch far while flying
- Set [Movement State](reference.md#cunit-97) back to `0` for normal flight and keep only [Flingy Acceleration](reference.md#cunit-48) `1`, and while the Carrier flies at top speed (853) a bonus of up to `+1,421` pixels (44 tiles) stays alive. It launches far even on the move.
- To return to stock, write movement state `0` and acceleration `27`.

## Caveats
- **The leash snaps against moving targets fleeing in the same direction.** If a moving target flees in the same direction as the Carrier's [Velocity Direction 1](reference.md#cunit-23), within ±46.4 degrees (under `0x21`), the engine skips the bonus as 0 and the leash snaps to 10 tiles at once. It holds against stationary targets and opposite-direction fights, so when facing moving targets, set Velocity Direction 1 away from the front.
- **A fortress Carrier cannot see for itself.** In movement state 6 the Carrier's own sight drops to 0 tiles. You need an Observer or scout to reveal distant targets.
- **Keep acceleration and speed in range.** Clamp Flingy Acceleration to at least 1 (0 divides by zero and crashes) and Move Speed to at most 2048 (this value already covers the whole map). Do not touch [Order Queue Head](reference.md#cunit-74), [AI Data](reference.md#cunit-134), or the sprite's [Elevation Level](reference.md#csprite-0d) and [Draw Flags](reference.md#csprite-0e).
- **It cannot be combined with the in-place air speed pre-spool technique.** The engine clears Movement Flags bit 4 (`0x10`) when a Carrier launches interceptors.
