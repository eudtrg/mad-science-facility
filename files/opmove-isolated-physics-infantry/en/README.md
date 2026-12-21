# Infantry That Accelerate and Glide to a Stop

## What the video shows
- `[J]` Race: a regular Marine given the same physics values (top speed 1536, acceleration 36) jumps to speed 1024 on its first step. The Marine using this technique ramps from 0 up to 1536 and slows back to 0 as it stops in front of the destination. The on-screen text is both Marines' speed and the subunit's movement state (3).
- `[K]` Marine, Zealot, Hydralisk and Dragoon run along momentum curves with no trigger loop after spawning.
- `[L]` When the hull dies, the infantry-skinned subunit disappears with it. A regular Siege Tank created afterwards keeps its stock look, fights and switches to siege mode.

## Concepts
```
 Spawn tick: change five DAT fields around CreateUnit and restore them in the same tick
   Hull = Edmund Duke tank (23)  ── invisible hull · movement type 0 · top speed · acceleration
     └─ Subunit (24)             ── flingy swapped to infantry, so it looks like infantry · no weapons
        │
        ▼ every tick afterwards (no triggers)
 ① Walk animation's move   ── overwrites only the subunit's own speed field
 ② Hull                    ── accelerates, turns and brakes with flingy physics, untouched by the overwrite
 ③ Engine body-turret sync ── keeps the subunit on the hull's position and facing, switches walk and stop animations
```

### ① Speed overwrite — why infantry with physics movement breaks
→ Concept card: [Flingy](concepts/flingy.md)

Stock infantry use movement type 2, where iscript drives movement. The `move` command inside the walk animation writes that unit's [Move Speed](reference.md#cunit-3c) directly on every step.
- So putting [Flingy Movement Type](reference.md#cunit-27) `0` (flingy physics movement) and [Flingy Acceleration](reference.md#cunit-48) on a regular infantry unit is not enough: on its first step the speed snaps back to a fixed value (`1024` for a Marine), and the acceleration curve and braking collapse.
- The overwrite lands on the unit running the walk animation. This technique uses that by splitting the walking picture and the body that actually moves into two different units.

### ② Locking it in the subunit — move never reaches the hull's speed
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

Creating an Edmund Duke tank (23) as the hull makes the engine attach its turret subunit (24) in the same creation. When the engine runs the subunit's iscript, it switches the unit being run to the subunit.
- So `move` run by the infantry-skinned subunit is written only to the subunit's [Move Speed](reference.md#cunit-3c) and never touches the hull's speed field.
- The engine's body-turret sync passes the hull's movement on to the subunit: 32-direction rotation, 0-pixel position snap, and switching between walking (`Walking`) and walk-to-idle (`WalkingToIdle`) animations. So no trigger loop is needed after spawning, and when the hull dies the engine removes the subunit with it.
- Meanwhile the subunit's [Movement State](reference.md#cunit-97) stays at `3`.

The hull gets its physics values once, right after spawning: [Flingy Movement Type](reference.md#cunit-27) `0`, [Flingy Top Speed](reference.md#cunit-34) `1536`, [Flingy Acceleration](reference.md#cunit-48) `36`, [Flingy Turn Radius](reference.md#cunit-22) `36`–`48`. Once at the start, subunit 24's [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0) are set to `130` (none), and the hull flingy's [Flingy.dat - Halt Distance](reference.md#eud-6c9930) to `14569` to set where braking begins.

```eps
function applyHullPhysics(u, topSpd, accel, turnRate) {
    if (u == 0) return;
    var tr = turnRate;
    if (tr < 1) tr = 1;
    else if (tr > 126) tr = 126;   // turn rate 0 crashes
    bwrite(u + 0x27, 0);           // movement type 0: flingy physics
    dwwrite(u + 0x34, topSpd);     // top speed
    wwrite(u + 0x48, accel);       // acceleration
    bwrite(u + 0x22, tr);          // turn rate
}
```

### ③ Spawn bracket — five DAT fields changed for one tick
→ Concept card: [Images and iscript](concepts/iscript.md)

Change five fields right before `CreateUnit` and restore them right after, in the same tick.
- Set the hull sprite's [Sprites.dat - Image](reference.md#eud-666160) to `250` (the tank hull image that has the turret attachment table). The hull sprite number is read from the hull flingy's [Flingy.dat - Sprite](reference.md#eud-6ca318).
- Turn off [Images.dat - Graphics Turns](reference.md#eud-66e860) for image 250. The value is copied into the created image object's flags, which removes the slight jitter caused by the left-right flip sign switching in the tank attachment table.
- Turn off [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) for image 250 to block undeclared animations, and set its [Images.dat - Iscript ID](reference.md#eud-66ec48) to `76` (a script that keeps the hull invisible).
- Swap subunit 24's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) to an infantry flingy: Marine `78`, Zealot `49`, Hydralisk `8`, Dragoon `40`.

All five fields are restored in the same tick, so regular Siege Tanks (5, 6) created later keep their stock look, rotation, firing and siege morph. The new hull is found from the [First Empty Unit](reference.md#eud-628438) value read before creation, and physics values go in only if that value changed and [Unit Type](reference.md#cunit-64) is 23.

```eps
var u = dwread(0x628438);              // slot of the next unit to be created
CreateUnit(1, UID_HULL, loc, owner);   // hull 23 + infantry-skinned subunit 24

wwrite(SPRITES_IMG + hullSpr * 2, oSprImg);     // restore all five in the same tick
bwrite(IMAGES_DIR + IMG_TANK, oImgDir);
bwrite(IMAGES_FULL + IMG_TANK, oImgFull);
dwwrite(IMAGES_ISC + IMG_TANK * 4, oImgIsc);
bwrite(UNITS_FLINGY + UID_SUB, oSubFid);

if (dwread(0x628438) == u) return 0;
if (wread(u + 0x64) != UID_HULL) return 0;
applyHullPhysics(u, topSpd, accel, turnRate);
```

## Caveats
- **Know the reach of the changed DAT fields.** Subunit 24's [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0) apply to every Edmund Duke turret for all players (separate from regular Siege Tanks 5 and 6). [Flingy.dat - Halt Distance](reference.md#eud-6c9930) applies to every unit sharing the hull flingy. Always restore the five spawn-bracket fields in the same tick, right after `CreateUnit`.
- **Do not touch subunit 24's [Units.dat - Advanced Flags](reference.md#eud-664080).** It must stay at the stock value `0x30000010` for the subunit's [Movement State](reference.md#cunit-97) to stay at `3`. Changing it breaks the isolation.
- **Use turn rates from `1` to `126` only.** Writing `0` to a moving hull's [Flingy Turn Radius](reference.md#cunit-22) crashes the game.
- **It is a walking-only, non-combat setup.** The subunit's weapons are emptied. The hull uses an invisible script, so a single click passes through it; select with a drag box or a control group.
