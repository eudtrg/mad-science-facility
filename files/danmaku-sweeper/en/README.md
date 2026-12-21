# A Dragoon Spraying Symmetric Bullet Curtains

## What the video shows
- A Dragoon in the middle keeps aiming at and firing on a single Overlord above it, yet its shots leave in mirrored pairs whose angle keeps turning, opening a butterfly-wing curtain.
- In the second act the angle turns faster and it becomes a 360-degree double spiral.
- Zerglings rushing in from all sides are swept away by the explosions along the bullet paths. The launch angle value and kill count show at the top.

## Concepts
```
 Weapon Damage Factor = 2 ── two bullets at once
        │  the engine adds +launch spin to the first and -launch spin to the second
        ▼
 Weapon Behavior = 9 ── ignores the target position, flies straight that way to (max range + 20px)
        │
        ▼
 Bullet flingy → sprite 510 ── explosions (sprite 511) and ground splash along the path as it flies
        │
 Every frame: launch spin = (spin + step) & 127 ── 7 gives a butterfly, 15 a double spiral
```

### ① The bullet body — a Lurker spine sprite on an unused flingy
→ Concept card: [Flingy](concepts/flingy.md)

Use [Right Upper Level Door](reference.md#dat-flingy-174) (flingy 174), which no other unit uses, as the bullet.
- Link [Flingy.dat - Sprite](reference.md#eud-6ca318) to the Lurker spine sprite [Subterranean Spines Hit](reference.md#dat-sprites-510) (`510`).
- [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1536` (256 is 1 px/frame, so 6 px/frame), [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `1536` (full speed from the start), [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `127`, [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1` (moves by flingy values).
- Changing [Sprites.dat - Image](reference.md#eud-666160) of sprite [Subterranean Spines](reference.md#dat-sprites-511) (`511`) to a bright explosion such as [Explosion2 (Small)](reference.md#dat-images-332) (`332`) makes the trail easy to see.

### ② Explosions along the path — sprite 510's stock script does it all
→ Concept card: [Images and iscript](concepts/iscript.md)

While the bullet is alive, sprite 510's stock script creates a child sprite 511 on the ground at each step of its path and keeps calling ground splash. So explosions and enemy splash damage follow the entire path. The engine handles launch direction and path splash; the trigger only updates the launch angle byte.

### ③ Mirrored pairs and straight piercing — the weapon fields
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Pick an ordinary weapon `W`, not the Lurker's ([Subterranean Spines](reference.md#dat-weapons-109), `109`). The example uses the Dragoon weapon [Phase Disruptor (Normal)](reference.md#dat-weapons-66) (`66`).
- [Weapons.dat - Damage Factor](reference.md#eud-6564e0) `2`: when creating two bullets at once, the engine first adds `+launch spin` to the first bullet's direction and `-launch spin` to the second. They come out as a mirrored pair.
- [Weapons.dat - Behavior](reference.md#eud-656670) `9`: instead of the target position, the endpoint is fixed straight along the launch direction at `max range + 20px`. With [Weapons.dat - Maximum Range](reference.md#eud-657470) `300`, it pierces 320 px in a straight line.
- [Weapons.dat - Graphics](reference.md#eud-656ca8) `174`, [Weapons.dat - Target Flags](reference.md#eud-657998) `3` (ground and air), [Weapons.dat - Effect](reference.md#eud-6566f8) `3` (enemy splash), [Weapons.dat - Splash Inner Radius](reference.md#eud-656888), [Middle](reference.md#eud-6570c8) and [Outer](reference.md#eud-657780) all `22`, [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `20`, [Weapons.dat - Cooldown](reference.md#eud-656fb8) `5`.

### ④ Turning the launch angle — one byte per frame
Add a fixed step to [Weapons.dat - Launch Spin](reference.md#eud-657888) every frame. `step = 7` gives a mirrored butterfly; `step = 15` gives a 360-degree double spiral. To update every frame, run it with hyper triggers (`SetMemory(0x6509A0, SetTo, 0)`).

```eps
function stepLaunchSpin(w, curSpin, step) {
    if (w >= 130) return curSpin;
    var nextSpin = (curSpin + step) & 127;
    bwrite(0x657888 + w, nextSpin);   // Weapons.dat - Launch Spin
    return nextSpin;
}

// every frame
spin = stepLaunchSpin(66, spin, 7);   // 7: butterfly, 15: double spiral
```

### When there is nothing to shoot
To keep it firing with no enemies around, place an enemy dummy in range whose HP is refilled every frame (the example keeps an Overlord at `5000 × 256` HP) and lock onto it with [Attack Unit (Normal)](reference.md#dat-orders-10). An invincible unit drops out of the target list, so refill HP instead.

## Caveats
- **Shots are skipped when bullet or effect slots fill up.** There are 100 bullets and 500 effects. If the fire rate is too fast or the range too long, they fill first and some shots are dropped; use `Cooldown >= 5` and `Maximum Range <= 320` as a baseline.
- **Do not use the Lurker weapon 109.** It goes through a separate duplicate-hit table and owner-exclusion branch, so path explosions do not stack as intended.
- **The changed weapon, flingy and sprite are shared by the whole map.** Every unit using weapon `W` (every Dragoon in the example) fires the same curtain, and changing sprite 511's image changes the Lurker spine effect too.
