# A Dragoon That Bounces Off Walls or Slams Into Them

## What the video shows
- `[J]`: inside a square arena walled with Pylons, a Dragoon glides diagonally and bounces off all four walls like a pinball. A Scanner Sweep flashes at each hit, and its speed never drops.
- `[K]` top lane: a Dragoon gliding right hits the Pylon wall, loses shields and health, and freezes briefly under Lockdown. Once it clears, it walks to the flag as usual.
- `[K]` bottom lane: another Dragoon rebounds back and forth between two walls a few times, then stops gliding and walks to the flag.

## Concepts
```
 ① Straight glide   ── write only that unit's movement fields once and the engine pushes it along the vector every frame
        │               the engine handles movement, collision, position indexing and vision updates
        ▼ on hitting a wall
 ② Impact signal    ── on that frame Current Speed 1 becomes exactly 0, and the target and movement flag are cleared
        │
        ├─▶ ③ Elastic bounce ── pick the wall, flip that axis's sign and rewrite every glide field
        └─▶ ④ Wall slam      ── restore movement values, apply damage and a Lockdown stun; normal walking once it clears
```

### ① Straight glide — the engine pushes it from per-unit fields alone
→ Concept card: [Flingy](concepts/flingy.md) · [Current order](concepts/current-order.md)

Written once at launch, these fields let the engine do fixed-point 2D movement, building and terrain collision checks, position indexing and vision updates without triggers moving the unit every frame. No global table is written, so other units of the same type are unaffected.
- [Movement State](reference.md#cunit-97) `9` and bit `0x04` of [Movement Flags](reference.md#cunit-20): movement skips arrival checks, turning and path allocation and goes straight to trial integration and collision checks.
- Set [Main Order ID](reference.md#cunit-4d) to [Hold Position (Normal)](reference.md#dat-orders-107). The stop routine this order calls on its first tick also sees `0x04` and returns at once, so the glide is not cut. When switching the order, write `0` to [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85) as well.
- [Flingy Movement Type](reference.md#cunit-27) `3`: movement control only branches on `0`, `1` and `2`, so `3` drops both arrival deceleration and the walking script's speed zeroing.
- [Flingy Turn Radius](reference.md#cunit-22) `1`: an internal shift (`1 >> 1 = 0`) fixes the heading. With [Velocity Direction 1](reference.md#cunit-23) = [Current Direction 2](reference.md#cunit-4a), the trig table does not overwrite [Move Speed On X-Axis](reference.md#cunit-40) and [Move Speed On Y-Axis](reference.md#cunit-44).
- With [Current Speed 1](reference.md#cunit-38) = [Move Speed](reference.md#cunit-3c) ≤ [Flingy Top Speed](reference.md#cunit-34) and [Flingy Acceleration](reference.md#cunit-48) `0`, the written `(vx, vy)` (1/256 pixel per frame) is integrated unchanged every frame.
- Put a dummy point `(16, 16)` inside the map and away from the play area in [Target Pos X](reference.md#cunit-10) / [Y](reference.md#cunit-12) and [Next Movement Waypoint X](reference.md#cunit-18) / [Y](reference.md#cunit-1a).

```eps
bwrite(u + 0x27, 3);        // Flingy Movement Type: skip arrival/decel branches
bwrite(u + 0x22, 1);        // Flingy Turn Radius: fixed heading
wwrite(u + 0x48, 0);        // Flingy Acceleration
dwwrite(u + 0x34, topSpd);  // Flingy Top Speed: max(speed, 0x2000)
wwrite(u + 0x10, 16); wwrite(u + 0x12, 16); // dummy target
wwrite(u + 0x18, 16); wwrite(u + 0x1A, 16); // dummy waypoint
bwrite(u + 0x23, 0); bwrite(u + 0x4A, 0);   // keep both directions equal
dwwrite(u + 0x38, speed); dwwrite(u + 0x3C, speed);
dwwrite(u + 0x40, vx); dwwrite(u + 0x44, vy); // 2D velocity vector
bwrite(u + 0x20, (bread(u + 0x20) & 0x08) | 0x06);
bwrite(u + 0x97, 0x09);     // Movement State: direct integration
```

### ② Impact signal — speed drops to 0 on the frame it hits
Without a collision, the engine commits the trial position and updates position indexing and tile vision. On hitting a building or terrain, it cancels the trial position and does all of the following at once:
- Clears [Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c) and both axis speeds to `0`.
- Sets the targets ([Target Pos X](reference.md#cunit-10) through [Next Movement Waypoint Y](reference.md#cunit-1a)) back to the current position.
- Clears bit `0x04` of [Movement Flags](reference.md#cunit-20).

A trigger only has to check every frame whether [Current Speed 1](reference.md#cunit-38) is `0` to catch the exact tick of impact.

### ③ Elastic bounce — rewrite every glide field
On the impact tick, compare the unit's position with the distances to the arena's four sides to pick the wall it hit. If the two distances in the direction of travel are within 12 pixels of each other and both are 28 pixels or less, treat it as a corner and flip both axes. Otherwise flip only the axis of the nearer wall.
- When relaunching with the flipped velocity, rewrite not just the speed fields but every launch field, including target, waypoint and [Movement Flags](reference.md#cunit-20). The engine cleared the target and `0x04` on impact, so writing only the speed stops the unit on the next frame.
- Bouncing between two walls the same way, you can do just the restore from ④ whenever you like, and the unit goes back to walking from that spot.

### ④ Wall slam — damage and a Lockdown stun
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

Instead of bouncing, do the following in order:
- Restore the four fields saved before launch ([Flingy Movement Type](reference.md#cunit-27), [Flingy Turn Radius](reference.md#cunit-22), [Flingy Acceleration](reference.md#cunit-48), [Flingy Top Speed](reference.md#cunit-34)). If the saved turn radius is `0`, write `1`.
- Stop the glide (zero [Movement Flags](reference.md#cunit-20) and the four speed fields, set target and waypoint to the current position) and set [Movement State](reference.md#cunit-97) to `11`.
- Reduce [Shield Points](reference.md#cunit-60) and [HP](reference.md#cunit-08). Health never goes below 1.
- Write the stun length to [Lockdown Timer](reference.md#cunit-117) as a single byte. It drops by 1 every 8 frames, and when it reaches 0 the unit returns to its default order. A normal move order after that makes it walk as usual.

```eps
function applyWallSlam(u, origMoveType, origTurn, origAccel, origTopSpd, shieldDmg, hpDmg, stunTicks) {
    restoreNormal(u, origMoveType, origTurn, origAccel, origTopSpd); // 4 movement fields + state 11
    const curS = dwread(u + 0x60);                                   // Shield Points
    if (curS > shieldDmg * 256) dwwrite(u + 0x60, curS - shieldDmg * 256);
    else dwwrite(u + 0x60, 0);
    const curH = dwread(u + 0x08);                                   // HP: never below 1
    if (curH > hpDmg * 256 + 256) dwwrite(u + 0x08, curH - hpDmg * 256);
    else dwwrite(u + 0x08, 256);
    bwrite(u + 0x117, stunTicks);                                    // Lockdown Timer
    return 1;
}
```

## Caveats
- **After an impact, rewrite every launch field.** The engine sets the target back to the current position and clears `0x04` in [Movement Flags](reference.md#cunit-20), so rewriting only the speed fields stops the unit on the next frame.
- **Never use a turn radius of `0`.** The deceleration math for close turns divides by zero and the game crashes. Always `1` or more.
- **Keep the top speed at or above the launch speed.** If [Flingy Top Speed](reference.md#cunit-34) is below the launch speed, the engine trims the speed and overwrites both axis speeds.
- **Do not read or write [Pathing Pointer](reference.md#cunit-100).** EUD refuses this field, and even reading it once in a condition freezes the game in the first frames. Judge glide and impact only by [Movement State](reference.md#cunit-97), [Current Speed 1](reference.md#cunit-38) and [Movement Flags](reference.md#cunit-20).
- **Keep the dummy target inside the map and outside the play area.** If the unit gets near it, it can be judged as arrived and stop.
