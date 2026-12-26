# Infantry That Slide While Firing

## What the video shows
- Act 1: a stock Marine on top, a Marine using the technique below. On entering range the top one stops on the spot, while the bottom one slides in its firing pose and fires several shots. The on-screen text shows the slide distance and shot count. With a neutral Pylon in its sliding path, it stops cleanly in front of it without getting stuck.
- Act 2: a Marine with higher acceleration slides a short way, and one with its top speed raised 1.5× slides farther. Ordered to reverse 180°, the stock Marine turns in place while the technique Marine makes a curved U-turn.
- Act 3: a Marine restored to stock stops on the spot again, and a Hydralisk slides the same way.

## Concepts
```
 spawn ──▶ once, 1 tick later (after Flingy Top Speed is filled)
             Flingy Movement Type  2 → 0         walk-animation movement → flingy movement
             Flingy Acceleration   1 → 16–64     braking strength = slide distance
        │
        ▼ when an enemy comes into range
 ① Movement type switch ── skips the 45° stop-and-turn, takes the braking slide path
 ② Braking distance     ── sets the slide target v² / (512 × a) pixels ahead
 ③ Sliding while firing ── keeps the moving bit until the target is reached · deceleration and collision keep running
 ④ Drift U-turn         ── a reverse order keeps speed and turns by half the turn radius each frame
```

### ① Movement type switch — puts infantry on flingy movement
→ Concept card: [Flingy](concepts/flingy.md)
Stock infantry have [Flingy Movement Type](reference.md#cunit-27) `2`, so the walk animation supplies the speed, and on entering enemy range they stop moving at once and switch to the attack pose. Setting this field to `0` makes the engine skip the 45° stop-and-turn branch while moving, and take the braking slide path on entering range.
- Only that one unit's field changes, so other units of the same type and the global tables stay as they are.
- One write, 1 tick after spawning, is enough. No per-frame loop is needed.

```eps
// Once, at least 1 tick after spawning, on infantry unit u
function enableSlideGunfu(u, accel) {
    if (dwread(u + 0x34) == 0) return 0;   // Flingy Top Speed not filled yet
    if (bread(u + 0x22) < 2) return 0;     // skip units with Flingy Turn Radius under 2
    if (accel < 1) accel = 1;              // 0 divides by zero in the braking math
    bwrite(u + 0x27, 0);                   // Flingy Movement Type: flingy movement
    wwrite(u + 0x48, accel);               // Flingy Acceleration: 16-64
    return 1;
}
```

### ② Braking distance — acceleration is the friction
The braking math takes the current speed v and [Flingy Acceleration](reference.md#cunit-48) a, and sets the slide target `v² / (512 × a)` pixels ahead.
- At the Marine's base speed of `1024`, the theoretical distance is `128` pixels (4 tiles) with `a = 16` and `32` pixels (1 tile) with `a = 64`. The higher the acceleration, the shorter the stop. It can be set per unit and changed during the game.
- If braking starts at 1.5× the speed, the theoretical distance is 2.25×. In the demo, raising [Flingy Top Speed](reference.md#cunit-34) from `1024` to `1536` lengthened the slide from `109` to `128` pixels.

### ③ Sliding while firing — the move never ends
Even when the attack start mark and the ground attack animation kick in on the same tick, the engine keeps the moving bit of [Movement Flags](reference.md#cunit-20) on and keeps running deceleration and collision handling as long as the slide target differs from the current position.
- So the unit slides forward while firing in its attack pose.
- If an obstacle such as a Pylon is in the way, the collision correction step stops it in front without passing through or getting stuck.

### ④ Drift U-turn — a curve instead of turning in place
Clicking the opposite direction during a move order ([Ignore (Normal)](reference.md#dat-orders-6)) also skips the 45° stop-and-turn. The unit keeps its speed and turns its travel direction by half of [Flingy Turn Radius](reference.md#cunit-22) (rounded down) each frame, drawing a curved U-turn.

## Caveats
- **Never write `0` as the acceleration.** The braking math divides by zero and crashes at once. Always clamp it to `1` or more.
- **Do not write it on the spawn tick.** The engine fills the initial [Flingy Top Speed](reference.md#cunit-34) (Marine `1024`) on the first tick after spawning. Write at least 1 tick later, after checking that value is not `0`.
- **Only switch units whose turn radius is `2` or more.** Movement type `0` turns by half the turn radius rounded down, so units with [Flingy Turn Radius](reference.md#cunit-22) `0` or `1` cannot turn.
- **Restore all three fields together.** Movement type `2`, acceleration `1`, and the original top speed (Marine `1024`). For infantry with a different base speed, such as Hydralisks and Dragoons, save the original speed and write it back.
- **Do not touch internal pointer and sprite fields.** Never read or write [Order Queue Head](reference.md#cunit-74), [AI Data](reference.md#cunit-134), or the sprite's [Elevation Level](reference.md#csprite-0d) and [Draw Flags](reference.md#csprite-0e).
