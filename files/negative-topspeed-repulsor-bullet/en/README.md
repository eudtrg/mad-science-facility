# Repulsor Bombs That Flee Their Target

## What the video shows
A Dragoon fires at a target to the south, with enemies lined up along the northern map edge.

- Stock, the shot hits the southern target and the enemies on the north wall are untouched.
- As a repulsor, the shot flies away from the target, curving northwest or northeast as the target moves east and west, and explodes the moment it reaches the wall, wrecking the enemies there. A target driven toward the wall dies to that wall blast.
- Adding a launch spin turns it into a twin curved barrage, each shot swinging wide to alternating sides, and it sweeps away the 6 enemies on the north wall. At the end the changed DAT is restored.

## Concepts
```
 ① Negative top speed   ── facing and turning aim at the target; only the velocity is reversed
        │
 ② Arrival snap skipped ── a signed comparison means "arrived" is never reached
        │
        ▼ the moment it leaves the map
 ③ Wall detonation      ── life set to 0, position clamped inside the wall, explodes there
        │                  only explosion types that use the bullet's own position blow up at the wall
        │
 ④ Turn speed limit     ── keep the turn speed, which grows by 1 per turn, within 127
```

### ① Negative top speed — flying backwards while facing the target
→ Concept card: [Flingy](concepts/flingy.md)

When a homing bullet is created, the 32-bit value in [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) is copied as its top speed. With a negative `−V` there, the per-tick acceleration step uses a signed comparison, sees `current speed + acceleration > −V` as true and pins the current speed at `−V`. That speed is multiplied by the direction's trig values, so facing and turning still aim straight at the target while the movement vector alone points 180 degrees the other way.
- When the target moves sideways, the bullet keeps looking at it and curves away to the opposite side in real time.
- Apply it to the Dragoon's default weapon `66` (its own flingy `159`) as below: top speed `0xFFFFFA00` (−1536, −6 pixels per tick), [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) (turn speed) `16`, [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1` (flingy.dat control), [Weapons.dat - Behavior](reference.md#eud-656670) `1` (homing), [Weapons.dat - Remove After](reference.md#eud-657040) `100`, [Weapons.dat - Effect](reference.md#eud-6566f8) `3` (Splash (Enemy)), splash radii `100`, `118`, `136`, and [Weapons.dat - Graphics X Offset](reference.md#eud-657910) `20`.

```eps
// Act 2: repulsor (wepId, topSpeed, turn, removeAfter, exp, inner, middle, outer, launchSpin, fwdOffset)
T.armRepulsor(66, 0xFFFFFA00, 16, 100, 3, 100, 118, 136, 0, 20);
// Act 3: twin curved barrage
T.armRepulsor(66, 0xFFFFFA00, 10, 100, 3, 112, 136, 160, 64, 20);
// When done, put the 11 changed global DAT fields back
T.restoreRepulsor();
```

### ② Arrival snap skipped — never judged to have reached the target
The movement step also uses a signed comparison, `speed (−V) < remaining distance (0 or more)`. It is always true, so the arrival snap ("if moving faster than the remaining distance, snap to the target") is skipped forever. The bullet never reaches the target and keeps getting pushed back until the map wall.

### ③ Wall detonation — only explosions that use the bullet's own position blow up at the wall
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Right after moving, if the bullet leaves the map bounds (`x < 0`, `x ≥ map width`, `y < 0`, `y ≥ map height`), the engine cuts its remaining life to 0, clamps its position inside the wall (`0` to `map size − 1`), and runs the death animation in the same tick to detonate it.
- If the target is still alive at that point, the engine overwrites the bullet's target position with the target's location. So explosion types that use the target position or target pointer (`1`, `11`, `12`, `13`, `17`, `22`) go off at the target, not the wall.
- Only `2`, `3`, `5`, `8`, `10` and `24`, which use the bullet's own current position, work for wall detonation.
- Stock weapon `66` has zero splash radii, so fill in [Weapons.dat - Splash Inner Radius](reference.md#eud-656888), [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) and [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) as inner ≤ middle ≤ outer (above 0).

### ④ Turn speed limit — keep the growing turn speed within 127
For missile-range flingies (`141`-`171`, `201`-`206`), the bullet's internal turn speed byte grows by `+1` every tick it turns.
- At `0`, or wrapped to `0` past 256, the turn slowdown division below 32 pixels crashes with a divide by zero.
- At `128` or more, the signed 8-bit comparison flips by 180 degrees.
- So keep the turn speed at 1 or more and `turn speed + remove after ≤ 127`. Remove After caps the bullet's life, so the buildup cannot pass 127.

```eps
if (turnSpeed == 0) return ERR_TURN_ZERO;
if (turnSpeed > 127 || removeAfter == 0 || removeAfter > 255) return ERR_TURN_LIFE_OVERFLOW;
if (isMissileAutoIncFlingy(fl) == 1 && turnSpeed + removeAfter > 127) {
    return ERR_TURN_LIFE_OVERFLOW;
}
```

### Twin curved barrage
With [Weapons.dat - Launch Spin](reference.md#eud-657888) at `64` and turn speed `10`, each shot gets an initial 90-degree offset, alternating left and right. The wide twin arcs sweep the whole wall.

## Caveats
- **It changes global DAT.** These are `flingy.dat` and `weapons.dat` fields, so they apply to that weapon for every player and to weapons `67`, `77` and `78`, which share flingy `159`. Changing a flingy a unit uses breaks that unit's movement, so check that it is a missile-only flingy not listed in any unit's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8). Always restore the 11 changed fields afterwards.
- **Top speed and launch offset have limits.** Keep the top speed within `−8192` to `−256`. Keep [Weapons.dat - Graphics X Offset](reference.md#eud-657910) at 16 or more; below that, the bullet overlaps the shooter or target by a pixel at launch and explodes on the spot.
- **It stutters within 32 pixels of the target.** While turning within 32 pixels of the target, an unsigned shift misreads the negative speed as a huge positive radius, so the bullet alternates between `0` and `−V` every tick and moves in fits at half speed. Once beyond 32 pixels it accelerates to normal speed. If flight time must be exact, fire from 32 pixels or more away.
- **Use only allow-listed explosion types.** `1`, `11`, `12`, `13`, `17` and `22` explode at the target, and `19`, `20`, `23` and 25 and up crash.
