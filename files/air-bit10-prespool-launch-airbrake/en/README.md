# Air Units That Launch at Full Speed

## What the video shows
The top row is stock, the bottom row uses this technique. The on-screen text is current speed as a percentage of top speed and the distance flown since launch.

- Act 1: while parked, only the bottom-row Valkyrie and Arbiter fill to 100% speed, without moving. Launched together, the bottom row leaves at top speed from the start and pulls far ahead, and on the return leg it again starts at top speed immediately.
- Act 2 (`[K]`): two Valkyries cruise at top speed, then only the bottom one turns on its airbrake and slows smoothly to 0. A Stop order clears the pre-spool, and turning it on again spools it back up.
- Act 3 (`[L]`): Valkyries and Battlecruisers run through pre-spool, launch, airbrake and restore in turn.

## Concepts
```
 Movement Flags (1 byte per unit)
   0x10 and 0x20 both off ── pins a standing unit's speed to 0 (stock)
   0x10 on                ── skips the pin and drops into acceleration
        │
        ▼
 ① Parked pre-spool ── 0x40 off: accelerates every frame up to top speed · moving bit is off, so it stays put
        │
        ▼ move order
 ② Rocket launch    ── already at top speed on frame one · bit and speed survive arrival, so the next launch is instant too
        │
        ▼ add 0x40 in flight
 ③ Airbrake         ── deceleration comes back in the approach and speed eases down to 0
```

### ① Parked pre-spool — fills speed while standing still
→ Concept card: [Flingy](concepts/flingy.md)

Air flingy movement first checks `0x30` in [Movement Flags](reference.md#cunit-20). Only when both bits are off does it pin a standing unit's speed to `0`. With `0x10` on, it skips the pin and drops into the acceleration step.
- It then checks `0x40`. If off, acceleration raises [Current Speed 1](reference.md#cunit-38) and [Move Speed](reference.md#cunit-3c) by [Flingy Acceleration](reference.md#cunit-48) every frame up to [Flingy Top Speed](reference.md#cunit-34).
- The moving bit (`0x02`) is off meanwhile, so the position does not change by a single pixel.
- Not a byte of any global table is touched, and no per-frame trigger is needed.

```eps
function armAirPrespool(u) {          // pre-spool/launch: 0x10 on, 0x40 off
    if (isAirPhysicsReady(u) == 0) return 0;
    var f = bread(u + 0x20);
    bwrite(u + 0x20, (f & 0xBF) | 0x10);
    return 1;
}

function setAirbrake(u) {             // in-flight airbrake: 0x10 + 0x40
    if (isAirPhysicsReady(u) == 0) return 0;
    bwrite(u + 0x20, bread(u + 0x20) | 0x50);
    return 1;
}
// restore: bwrite(u + 0x20, bread(u + 0x20) & 0xAF);
```

### ② Rocket launch — top speed from frame one
On the first frame the move order ([Ignore (Normal)](reference.md#dat-orders-6)) turns the moving bit on, speed is already at the top. Even a low-acceleration unit like the Valkyrie skips the whole acceleration phase and leaves at top speed.
- In the 24 frames after launch, a Valkyrie covers 151 pixels instead of the stock 70.
- The arrival path ([Ignore (Normal)](reference.md#dat-orders-6) → [Guard (Normal)](reference.md#dat-orders-2) → [Guard (Player)](reference.md#dat-orders-3)) never calls the stop-flag cleanup. After snapping to a halt from top speed, `0x10` and the top speed both remain, so every return leg launches instantly again.

### ③ Airbrake — eases down before arriving
Setting `0x40` as well during flight (`0x50`) brings deceleration back in the approach to the destination. Instead of snapping to a halt from top speed as with `0x40` off, speed eases down to `0`.
- To go back to pre-spool, clear only `0x40` and keep `0x10`.
- To return to stock, clear `0x10` and `0x40` together (`& 0xAF`).

## Caveats
- **Use it only on air units with flingy movement.** Check that the unit is alive ([HP](reference.md#cunit-08), [Sprite](reference.md#cunit-0c), [Main Order ID](reference.md#cunit-4d)), in the air ([Status Flags](reference.md#cunit-dc) `0x04`), uses flingy movement ([Flingy Movement Type](reference.md#cunit-27) `0`), and has [Flingy Acceleration](reference.md#cunit-48) and [Flingy Turn Radius](reference.md#cunit-22) of at least 1 before setting it.
- **Stop, hold and combat clear it.** On [Stop](reference.md#dat-orders-1), [Hold Position (Normal)](reference.md#dat-orders-107), or entering an enemy weapon's range, the engine's stop cleanup clears `0x10` and `0x40` together. Set it again to launch again afterwards.
- **Touch no internal field other than the movement flags.** [Order Queue Head](reference.md#cunit-74), [AI Data](reference.md#cunit-134) and the sprite's [Elevation Level](reference.md#csprite-0d) and [Draw Flags](reference.md#csprite-0e) are neither read nor written.
- **Set it in synced code.** It changes unit movement, so writing it inside a local branch puts units in different places on each client.
