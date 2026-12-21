# Flying Defense Towers That Shoot

## What the video shows
A Photon Cannon, a Missile Turret and a Sunken Colony stand side by side on a north deck with no Pylon and no creep.

- All three lift off together, fly in formation over the space void, and automatically shoot down incoming air and ground enemies. No sprite glitches appear.
- They land in the middle of the void and fight the next enemy wave right there. The Cannon and the Sunken sit at pixel spots that do not match the tile grid.
- They lift off from the void again and fly back to the north deck in formation.

## Concepts
```
 ① Type setup (before spawning) ── flying building bit · power/creep off · guard as default order · flingy flight values
        │
        ▼
 ② Skipping lift-off       ── prefill order state 3 + signal 0x10, go airborne with no lift-off animation
        │
        ▼
 ③ Blocking walk animations ── movement flag 0x08 while moving; clear it once stopped and cooled down to fire
        │
        ▼
 ④ Pixel landing           ── speed 0 · movement state 6 · state 3: lands on that pixel with no placement check or landing animation
```

### ① Type setup — turning defense towers into flying buildings
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md) · [Flingy](concepts/flingy.md)

Before units spawn, write these values for each defense tower type.
- Set [Units.dat - Advanced Flags](reference.md#eud-664080) to `(original | 0x20) & 0xFFF5FFFF`. This turns on the flying building bit and turns off the creep requirement `0x20000` and the power requirement `0x80000`.
- Set [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Human Init Action](reference.md#eud-662268) and [Idle Order](reference.md#eud-664898) to `18` ([Guard (Building)](reference.md#dat-orders-18)). The Sunken Colony guards in place instead of running its creep-spreading order, and all three return to auto-firing guard after lifting off, stopping or landing.
- Set [Units.dat - Attack Move Order](reference.md#eud-663a50) to `14` ([Attack Move](reference.md#dat-orders-14)) to allow attack-moving in the air.
- Give flight values to the flingy that the type's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) points at: [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1280` or `1792`, [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `120` or `256`, [Flingy.dat - Halt Distance](reference.md#eud-6c9930) `1536`, [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `60` or `127`, and [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1` (flingy physics movement).

```eps
dwwrite(UNITS_FLAGS + uid * 4, (orig | 0x20) & 0xFFF5FFFF); // flying building, no power/creep
bwrite(UNITS_CIDLE + uid, 18); bwrite(UNITS_HIDLE + uid, 18);
bwrite(UNITS_RET_IDLE + uid, 18); bwrite(UNITS_ATKMOVE + uid, 14);
dwwrite(FLINGY_SPEED + fid * 4, spd); wwrite(FLINGY_ACCEL + fid * 2, acc);
dwwrite(FLINGY_HALT + fid * 4, 1536); bwrite(FLINGY_TURN + fid, trn);
bwrite(FLINGY_CTRL + fid, 1);
```

### ② Skipping lift-off — avoiding the missing lift-off animation
→ Concept card: [Current order](concepts/current-order.md)

[Lift Off (Building)](reference.md#dat-orders-72) releases tile occupancy, switches the unit to the airborne state (the air bit in [Status Flags](reference.md#cunit-dc), height 12) and hands over to [Is Lifting Off](reference.md#dat-orders-74). It does not reset [Main Order State](reference.md#cunit-4e) or [Order Signal](reference.md#cunit-4f) on the way.
- Before issuing the order, set the state to `3`, add `0x10` to the signal, and fill the movement target [Target Pos X](reference.md#cunit-10) with the current position.
- [Is Lifting Off](reference.md#dat-orders-74) then goes straight to step 3, skipping the lift-off animation (18) the towers lack and the slowdown branch, applies only the shadow offset (+42 pixels) and returns to [Guard (Building)](reference.md#dat-orders-18).

```eps
function liftTurret(u) {
    if (isTurretAlive(u) == 0 || (dwread(u + 0xDC) & 0x02) == 0) return 0;
    const pos = dwread(u + 0x28);
    dwwrite(u + 0x10, pos); dwwrite(u + 0x18, pos);  // movement target = current spot
    bwrite(u + 0x97, 0);
    bwrite(u + 0x4E, 3);                              // jump to step 3
    bwrite(u + 0x4F, bread(u + 0x4F) | 0x10);         // animation-done signal
    bwrite(u + 0x85, 0); bwrite(u + 0x4D, 72);        // lift off
    return 1;
}
```

### ③ Blocking walk animations — blocked in flight, firing once stopped
→ Concept card: [Images and iscript](concepts/iscript.md)

The Photon Cannon and Missile Turret main images, the Missile Turret's rotating turret overlay (image 297) and the Sunken Colony all lack the walking (11) and walk-to-idle (12) animations in their scripts.
- Movement processing skips both animation calls at departure and stop if `0x08` is set in [Movement Flags](reference.md#cunit-20).
- Keep `0x08` on while moving and slowing down, and clear it only after a full stop when [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56) are both `0`. The towers then fire automatically in the air through [Guard (Building)](reference.md#dat-orders-18), [Attack (Building)](reference.md#dat-orders-19) and [Attack Move](reference.md#dat-orders-14) without clashing with the attack script.
- To move, put a position clamped to a 64-pixel margin inside the map into [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a) and issue [Ignore (Normal)](reference.md#dat-orders-6) or [Attack Move](reference.md#dat-orders-14).
- With no target, the Missile Turret's rotating overlay pushes the body's facing and velocity clockwise every frame. Turn `127`, acceleration `256` and top speed `1792` keep its flight speed in line with the other two.

```eps
// Every frame: block walk animations while moving; clear once stopped and cooled down so it fires
if (dwread(u + 0x10) != dwread(u + 0x28) || (mf & 2) != 0 || ord == 6 || ord == 14)
    bwrite(u + 0x20, mf | 0x08);
else if ((ord == 18 || ord == 19) && bread(u + 0x55) == 0 && bread(u + 0x56) == 0)
    bwrite(u + 0x20, mf & 0xF7);
```

### ④ Pixel landing — sitting down with no placement check
[Land (Building)](reference.md#dat-orders-71) is sent straight to step 3 the same way.
- Clear leftover speed and momentum ([Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c), [Move Speed On X-Axis](reference.md#cunit-40), [Move Speed On Y-Axis](reference.md#cunit-44)) to `0`, and set [Movement State](reference.md#cunit-97) to `6` (stop at once) so the next frame's flying push-apart and position correction do not run.
- Filling state `3` and signal `0x10` skips both the terrain placement check and the landing animation (17).
- The engine clears the target tile occupancy, moves the unit straight to the [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a) pixel position without tile alignment, restores the grounded building state and movement state `0`, and writes occupancy anew. So the towers land on any pixel over the space void and can lift off again from there.
- If a large unit or building that can attack and is alive (order not `0`) overlaps the landing rectangle, the engine issues [Lift Off (Building)](reference.md#dat-orders-72) again. The every-frame guard must refill the state and signal during the lift-off and landing orders too.

## Caveats
- **The tables changed apply to the whole type for every player.** That is the three default order fields, the attack-move order, the advanced flags and five flingy values. The three towers' flingy entries (`60`, `101`, `25`) are not shared with other units, but with the power and creep requirements lifted, every player's towers of these types work without Pylons or creep. A Missile Turret burns below 33% HP like any Terran building, even in flight. Back up the original values and restore them.
- **Run the guard every frame.** When the attack loop script clears `0x08`, it must be set again before the next frame's movement processing. Set [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) to `0` so triggers run every frame, and call the guard there.
- **Give Photon Cannons and Sunken Colonies a turn value of `1` or more.** Their stock [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) is `0`, which divides by zero and crashes the game when they stop close to a point.
- **Clamp landing positions to a 64-pixel margin inside the map.** Positions past the edge write outside the tile array.
- **Do not give the Sunken Colony an air weapon.** It has no air attack animations (3, 6, 9). If an attack-capable large unit or building sits where a tower lands, the tower lifts off again, so keep the landing area clear.
