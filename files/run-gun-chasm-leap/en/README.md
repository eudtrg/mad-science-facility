# A Strafing Dragoon That Fires and Glides Through Walls

## What the video shows
- `[J]`: a Dragoon keeps facing up while gliding sideways and diagonally back and forth, shooting Marines and Zerglings standing in two rows above and below it. The on-screen speed value does not drop while it fires.
- `[K]`: a Dragoon facing down hits a row of three Pylons and stops (Scanner Sweep marker). When it sets off again, it slides straight through the Pylons and the space void behind them and lands on the flat ground beyond.
- After landing, it walks to the flag with its normal gait.

## Concepts
```
 ① Straight glide   ── movement state 9 + a velocity vector written once; the engine pushes it every frame
        │               arrival, deceleration and turning branches are blocked, so the speed stays
        ▼ while gliding
 ② Hold-position fire ── the hold-position order's "stop" does not reach the glide; attack angle 128 opens all directions
        │
        ▼ at a wall
 ③ Collision bit off ── clearing status bit 20 skips building, unit and terrain checks so it passes through
        │
        ▼ on flat ground
 ④ Back to walking  ── restore the four saved movement values and bit 20, then give a normal move order
```

### ① Straight glide — pushes the unit by a velocity vector with no path
→ Concept card: [Flingy](concepts/flingy.md)

When [Movement State](reference.md#cunit-97) is `9` and bit `0x04` of [Movement Flags](reference.md#cunit-20) is set, engine movement skips building a path and goes straight to velocity integration and collision checks. Without triggers moving the unit, the engine handles fixed-point movement, collision checks, position indexing and vision updates every frame.
- Write signed velocities (1/256 pixel per frame) to [Move Speed On X-Axis](reference.md#cunit-40) and [Move Speed On Y-Axis](reference.md#cunit-44). These two values are integrated as is.
- [Flingy Movement Type](reference.md#cunit-27) `3` skips all movement control branches `0`, `1` and `2`, so there is no arrival deceleration and no zeroing of the speed.
- [Flingy Turn Radius](reference.md#cunit-22) `1` gives a turn step of `1 >> 1 = 0`, fixing the heading while avoiding a division by zero.
- With [Current Speed 1](reference.md#cunit-38) = [Move Speed](reference.md#cunit-3c) ≤ [Flingy Top Speed](reference.md#cunit-34), [Flingy Acceleration](reference.md#cunit-48) `0`, and [Velocity Direction 1](reference.md#cunit-23) = [Current Direction 2](reference.md#cunit-4a), the engine does not recompute and overwrite the velocity vector.
- Put a far-off dummy point `(16, 16)` in [Target Pos X](reference.md#cunit-10) / [Y](reference.md#cunit-12) and [Next Movement Waypoint X](reference.md#cunit-18) / [Y](reference.md#cunit-1a). The unit neither stops on arrival nor switches to its walking animation. If the unit is within 128 pixels of the map's top-left corner, use `(512, 512)`.

```eps
bwrite(u + 0x27, 3);        // Flingy Movement Type: skip arrival/decel branches
bwrite(u + 0x22, 1);        // Flingy Turn Radius: fixed heading, no div by zero
wwrite(u + 0x48, 0);        // Flingy Acceleration: no accel/decel
dwwrite(u + 0x34, topCap);  // Flingy Top Speed: at least the speed
wwrite(u + 0x10, dx); wwrite(u + 0x12, dy); // far dummy target
wwrite(u + 0x18, dx); wwrite(u + 0x1A, dy); // far dummy waypoint
bwrite(u + 0x23, 0); bwrite(u + 0x4A, 0);   // keep both velocity directions equal
dwwrite(u + 0x38, speed); dwwrite(u + 0x3C, speed);
dwwrite(u + 0x40, vx); dwwrite(u + 0x44, vy); // 2D velocity vector
bwrite(u + 0x20, (bread(u + 0x20) & 0x08) | 0x06);
bwrite(u + 0x97, 0x09);     // Movement State: pathless straight glide
```

### ② Hold-position fire — shoots in every direction while gliding
→ Concept card: [Current order](concepts/current-order.md)

Give the gliding unit [Hold Position (Normal)](reference.md#dat-orders-107) in [Main Order ID](reference.md#cunit-4d). Write `0` to [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85) at the same time so it starts from the first step.
- On its first tick, the hold-position order calls the routine that stops movement. That routine checks bit `0x04` of [Movement Flags](reference.md#cunit-20) first and returns right away, so the glide is not cut.
- In the weapon angle check that follows, [Weapons.dat - Attack Angle](reference.md#eud-656990) `128` makes any angle difference between facing and target (`0–128`) pass, so the attack animation plays without stopping movement. The Dragoon's weapon `66` is already `128` in stock; set `128` on weapons whose stock value is `16`, such as those of the Marine, Goliath and Siege Tank.
- With bit `0x02` of [Movement Flags](reference.md#cunit-20) set and `0x01` clear, the facing does not turn toward the target. The unit fires while holding the facing written to [Current Direction 1](reference.md#cunit-21) (`0` up, `128` down).

```eps
function armRunGun(u, weaponId, lockFacing) {
    const orig = bread(WEP_ATK_ANGLE + weaponId);
    bwrite(WEP_ATK_ANGLE + weaponId, 128); // Weapons.dat Attack Angle: fire all around
    bwrite(u + 0x21, lockFacing);          // Current Direction 1: lock facing
    bwrite(u + 0x4E, 0);                   // Main Order State
    bwrite(u + 0x85, 0);                   // Order Queue Timer
    bwrite(u + 0x4D, 107);                 // Main Order ID: Hold Position
    return orig + 1;                       // original value + 1, for restoring
}
```

### ③ Collision bit off — passes walls and voids while still on the ground
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

The engine's unit and building collision checks and its terrain, cliff and void walkability checks all look at bit 20 (`0x00100000`) of [Status Flags](reference.md#cunit-dc) first.
- With bit 20 set, a barricade or cliff edge produces a collision and [Current Speed 1](reference.md#cunit-38) through [Move Speed On Y-Axis](reference.md#cunit-44) drop to `0` on that tick. That is the first stop against the Pylons in the video.
- With bit 20 cleared, building and unit collisions and cliff and void walkability checks are all skipped; only the map's outer edge is checked. The air bit (`0x04`) stays `0`, so the unit does not become an air unit and passes through on the ground.

```eps
function launchChasmLeap(u, speed, vx, vy) {
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFEFFFFF); // clear Status Flags bit 20
    return launchGlide(u, speed, vx, vy);
}
```

### ④ Back to walking — walks normally from where it lands
Before gliding, save four fields: [Flingy Movement Type](reference.md#cunit-27), [Flingy Turn Radius](reference.md#cunit-22), [Flingy Acceleration](reference.md#cunit-48) and [Flingy Top Speed](reference.md#cunit-34). On reaching flat ground, do all of the following together.
- Restore the four fields. If the saved turn radius is `0`, write `1` instead.
- Stop the glide: zero [Movement Flags](reference.md#cunit-20) and the four speed fields, and set the move target and waypoint to the current position.
- Set bit 20 of [Status Flags](reference.md#cunit-dc) again and clear bit 27 (`0x08000000`, the hold-position mark). Set [Movement State](reference.md#cunit-97) to `11`.
- A normal move order afterwards returns it to walking with no ghosting or getting stuck.

## Caveats
- **The attack angle is a global weapon table.** Changing [Weapons.dat - Attack Angle](reference.md#eud-656990) on a weapon with stock value `16` (such as a Marine, Goliath or Siege Tank weapon) changes it for every player at once. Restore the original value when the run-and-gun ends.
- **Never set a moving unit's turn radius to `0`.** The deceleration math for close turns divides by zero and the game crashes. Always use `1` or more.
- **Do not read or write [Pathing Pointer](reference.md#cunit-100).** It is a field EUD cannot touch. Judge the glide only by [Movement State](reference.md#cunit-97), [Current Speed 1](reference.md#cunit-38) and [Movement Flags](reference.md#cunit-20).
- **Restore bit 20 only on walkable flat ground.** The unit passes buildings, units, cliffs and voids alike, so restoring it inside an obstacle leaves the unit stuck there.
- **After hitting a wall and stopping, rewrite every glide field before gliding again.** When it stops, the engine clears the move target and bit `0x04` of [Movement Flags](reference.md#cunit-20).
