# Ground Units That Appear to Levitate

## What the video shows
On the left are a stock Zealot and Ultralisk (0-pixel shadows) and a Vulture (7 pixels); on the right are five units: a Zealot, High Templar, Ultralisk, Vulture and Marine.

- `[L]`: the shadows of the five on the right drop 42 pixels below them, so they look like they are floating. They walk over to the enemy Pylon on the right, fight, and return to formation, keeping the 42 pixels throughout.
- `[K]`: all five go to the same 7-pixel low hover as the stock Vulture on the left. `[J]`: all five, the Vulture included, get their shadows right under their feet (0 pixels).
- Pressing `[L]` again brings back the 42-pixel levitation and they charge once more.

## Concepts
```
 ① Stop in place ── stop a moving unit where it is and set its arrival point to its current position
        │
        ├─▶ ② 42 px: straight to lift-off state 3 ── skip lift-off and its animation, write only 42 as the shadow's vertical offset
        ├─▶ ③ 7 px:  Drone Mutate order          ── when the target does not match, cleanup writes 7 to the shadow
        └─▶ ④ 0 px:  start mutate → landing state 2 → intercept the queued order
                       landing drops the shadow to 0, and the trigger blocks the 7 that would follow
```

### ① Stop in place — make the orders finish where the unit stands, even mid-move
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Lift-off and landing orders only move on once the unit has arrived, so first stop the unit on the spot.
- Write the current [Position X](reference.md#cunit-28) coordinates into [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18) and [Next Target Waypoint X](reference.md#cunit-1c), and set [Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c), [Move Speed On X-Axis](reference.md#cunit-40) and [Move Speed On Y-Axis](reference.md#cunit-44) to 0.
- Clear only the deceleration bit (`0x04`) in [Movement Flags](reference.md#cunit-20) and keep the moving bit, to trigger the walk-to-stop motion. In [Status Flags](reference.md#cunit-dc), clear the movement-failure bits (`0x40000`, `0x80000`).
- Write `9` (the step leading into a stop) to [Movement State](reference.md#cunit-97). Leave units already in the fixed state (`2`) alone. Writing `2` to a moving unit freezes it forever, but with `9` it walks right away when ordered again, without leaking the path pool.

### ② 42 px — borrows only the last step of the lift-off order
→ Concept card: [Current order](concepts/current-order.md)

Write [Main Order State](reference.md#cunit-4e) `3`, `0x10` (completion signal) into [Order Signal](reference.md#cunit-4f) and [Order Queue Timer](reference.md#cunit-85) `0`, then `74` ([Is Lifting Off](reference.md#dat-orders-74)) into [Main Order ID](reference.md#cunit-4d).
- Entering state 3 directly skips the rising movement, the lift-off animation and the deceleration step.
- It restores a non-building unit's top speed to the stock value, then writes `42` as the vertical offset of the tail shadow (drawing function `10`) for non-workers, or `7` for workers, and returns to the default idle order.
- It never touches the air flag, collision box, sprite elevation or position. The unit keeps its ground status and looks airborne on that very frame, in both SD and HD.

```eps
function setShadow42(u) {
    if (canControlShadow(u) == 0) return 0;
    prepareStaticStop(u);                     // ① stop in place
    bwrite(u + 0x4E, 3);                      // Main Order State: straight to state 3
    bwrite(u + 0x4F, bread(u + 0x4F) | 0x10); // Order Signal: completion signal
    bwrite(u + 0x85, 0);                      // Order Queue Timer: run next frame
    bwrite(u + 0x4D, 74);                     // Main Order ID: Is Lifting Off
    return 1;
}
```

### ③ 7 px — the cleanup step of the Drone Mutate order
Write `0xFFFF` into the low 2 bytes of [Order Target X](reference.md#cunit-58) and switch the order to `26` ([Drone Mutate](reference.md#dat-orders-26)).
- The target X reads as `-1` and can never match the current position, so it skips the placement check and goes to cleanup. Cleanup sets the shadow to `7` and returns to idle by way of [Reset Collision (2 Units)](reference.md#dat-orders-150).

### ④ 0 px — borrow the landing order and intercept the 7 that follows
The building landing order [Land (Building)](reference.md#dat-orders-71) does drop the shadow to 0, but on a ground combat unit it forces the landed-building mark on. Vultures, Ultralisks, Dragoons, tanks, Goliaths and Reavers, whose placement size is 32 pixels or more, leave permanent building tile occupation behind; multi-selections break; and burrowed units underneath get crushed. So it uses a two-tick chain instead.
- **First tick**: stop the unit as in ①, set Order Target to the current position, queue timer `0` and order `25` ([Drone Start Mutate](reference.md#dat-orders-25)). This order switches to [Land (Drone)](reference.md#dat-orders-70) and queues a Drone Mutate along with it.
- **When the landing order shows up**: stop it again, set Order Target to the current position, clear `0x00800000` in [Status Flags](reference.md#cunit-dc), then write state `2` and queue timer `0`. Landing state 2 drops the tail shadow to `0`, then sees the queued Drone Mutate, skips its own `7` overwrite, pops that order and ends.
- **When the popped Drone Mutate shows up**: before it runs on the next tick, the same frame's trigger switches the order to [Units.dat - Idle Order](reference.md#eud-664898), locking in 0 pixels. If `0x00800000` is on at that point, the landing order turned it back on because the unit is AI-controlled, so clear the bit and send it back to [Script (Computer)](reference.md#dat-orders-156) instead. Reading [AI Data](reference.md#cunit-134) directly halts trigger execution until the game ends, so this bit stands in for that check.
- Tell it apart from the Drone Mutate in ③ (which carries `0xFFFF`) by the Order Target X value, so only the one popped right after landing is intercepted.

```eps
if (ord == 70) {                                      // stepShadow0, every frame: landing order shows up
    prepareStaticStop(u);
    dwwrite(u + 0x58, dwread(u + 0x28));              // Order Target = current position
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFF7FFFFF); // clear 0x00800000
    bwrite(u + 0x4E, 2);                              // landing state 2
    bwrite(u + 0x85, 0);
} else if (ord == 26 && wread(u + 0x58) != 0xFFFF) {  // Drone Mutate popped after landing
    var retOrd = bread(0x664898 + uid);               // this type's slot in the global Units.dat - Idle Order table
    if ((dwread(u + 0xDC) & 0x00800000) != 0) {       // AI-controlled unit
        dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFF7FFFFF);
        retOrd = 156;                                 // Script (Computer)
    }
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4D, retOrd);                         // switch before it runs: 0 px locked in
}
```

## Caveats
- **Workers cannot be raised to 42 pixels.** The lift-off order writes 7 instead of 42 for SCVs, Drones and Probes, which have the worker bit (`0x08`) in [Units.dat - Advanced Flags](reference.md#eud-664080). Archons, Dark Archons, Dark Templar, Larvae, Scarabs and turret subunits have no tail shadow; calling it on them does not crash, but nothing visible changes.
- **The 0-pixel chain needs a per-frame check with hyper triggers.** The popped Drone Mutate must be intercepted before the next frame, so set [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) to 0 and check every frame. Without hyper triggers nothing crashes, but Drone Mutate runs and the unit ends at 7 pixels.
- **The changed shadow only reverts when the sprite is rebuilt.** It holds through walking, attacking, skills, taking hits, and cloaking and decloaking, and returns to the stock value on burrow, unburrow, siege mode switches and [Unit Morph](reference.md#dat-orders-42).
- **Applying 42 pixels resets top speed to the stock value.** Speed upgrades, Stim Packs and Ensnare are still accounted for, but units whose [Flingy Top Speed](reference.md#cunit-34) you changed directly need it reapplied after the call.
- **Filter out states where it must not be used.** Exclude units in an uninterruptible attack motion ([Status Flags](reference.md#cunit-dc) `0x3000`), units in the middle of orders `25`, `26`, `70`, `74` or `150`, burrowed or loaded units, and units with [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running ([Status timers and disable checks](concepts/status-timers.md)). No global table is changed, so other units and other players are unaffected.
