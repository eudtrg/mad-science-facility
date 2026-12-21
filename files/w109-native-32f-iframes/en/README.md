# Fire Rings with 32-Frame Hit Invincibility

## What the video shows
On the left and right there is one caster firing twin fire rings and one Ultralisk each. The two rings differ only in weapon number; their stats are identical.

- `[J]`: Both sides fire at once. The left ring (a normal weapon) hits every 2 frames and melts its Ultralisk in no time; the right ring (weapon 109) keeps circling its Ultralisk but lands only one hit per 32 frames.
- `[K]`: Removing the right caster turns the leftover ring into 2-frame hits at once, and the Ultralisk's HP drops fast.
- `[L]`: The arena resets and both fire again.

## Concepts
```
 Twin fire ring bullets (explosion check every 2 frames)
        │ effect is splash (2/3/5) and the weapon number is 109
        ▼
 ① Dedicated handler ── if (attacker, target) is in the 32-frame × 16-pair ring buffer, damage 0
        │
        ├─ different caster ── different pair → its own 32 frames
        └─ caster dies      ── source field is 0 → ring buffer skipped → 2-frame hits   ②

 ③ Orbiting ring     ── a non-missile flingy circles at about 122 px; splash 132 covers the target
```

### ① Weapon 109's dedicated handler — the same pair once per 32 frames
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Where an exploding bullet's damage is dispatched, if [Weapons.dat - Effect](reference.md#eud-6566f8) is a splash type (`2`, `3`, `5`), the game checks whether the weapon number is `109` (the stock Lurker spines), regardless of [Weapons.dat - Behavior](reference.md#eud-656670). If so, it goes to a dedicated handler instead of the normal splash.
- While the caster is alive, the handler scans a global ring buffer (32 frames × 16 pairs per frame, 512 entries). If the same `(attacker, target)` pair is already there, it returns 0 at once and neither HP nor shields drop.
- The engine clears one bucket (16 pairs) each frame in rotation. So after the first hit, exactly 32 frames (about 1.33 s) must pass before the next one lands.
- This handler uses only [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) as its 100% damage radius and uses [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) only as the search box size. Keep the outer radius at least as large as the inner one.

### ② Per-caster windows and orphaned bullets — the key is the (attacker, target) pair
The ring buffer is keyed by the attacker–target pair, not the target alone.
- When two weapon-109 casters hit the same target, the pairs differ, so each hits on its own 32-frame window.
- When a caster dies or is removed, the engine's bullet cleanup zeroes the source field of its live bullets. On the next 2-frame hit the handler sees a `0` source, skips the ring buffer check entirely and goes straight to damage. The leftover ring switches to 2-frame hits (16× faster) right away.

### ③ Orbiting ring — a non-missile bullet circling the target
→ Concept card: [Flingy](concepts/flingy.md) · [Images and iscript](concepts/iscript.md)

Give weapon 109 flingy 173, outside the homing-missile range, and a bounce behavior that chases the target, and its bullet circles the target without ever expiring. Its sprite repeats a splash every 2 frames, which makes the rapid hits.
- **Flingy 173**: [Flingy.dat - Sprite](reference.md#eud-6ca318) `510` (a sprite that repeats a splash every 2 frames), [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) and [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `3072` (12 pixels/frame, full speed at launch), [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `8`, [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1` (constant speed, no slowdown). The effective turn is 4/256 per frame, so it circles at a radius of about 122 pixels (3072 ÷ (2π × 4) ≈ 122) with a 64-frame period.
- **Weapon 109**: [Weapons.dat - Graphics](reference.md#eud-656ca8) `173`, [Weapons.dat - Behavior](reference.md#eud-656670) `7` (bounce chase), [Weapons.dat - Effect](reference.md#eud-6566f8) `3`, all three splash radii `132`, [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `20`. [Weapons.dat - Damage Factor](reference.md#eud-6564e0) `2` with [Weapons.dat - Launch Spin](reference.md#eud-657888) `64` fires a clockwise and a counter-clockwise bullet together. Range is [Weapons.dat - Minimum Range](reference.md#eud-656a18) `64` to [Weapons.dat - Maximum Range](reference.md#eud-657470) `160`, with [Weapons.dat - Target Flags](reference.md#eud-657998) `3`, [Weapons.dat - Damage Type](reference.md#eud-657258) `3` and [Weapons.dat - Attack Angle](reference.md#eud-656990) `128`.
- Fired from about 128 pixels away, the bullet circles at about 122 pixels and its 132-pixel splash covers the target's center. It does not get sucked into the target's collision box and keeps orbiting, checking every 2 frames.
- Keep [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) of main image 985 at `0`. It ignores `Anim 2` and `Anim 13` requests, so no rock appears while orbiting.
- Set the shooter's [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0) to `109`.
- Optionally, set [Sprites.dat - Image](reference.md#eud-666160) of ground trail sprite 511 to `332` for a fire trail that ends cleanly with `end` after 18 frames.

```eps
// configureOrbitWeapon: give weapon 109 the orbiting twin ring stats
dwwrite(0x656CA8 + wid * 4, fid);       // Graphics = flingy 173
bwrite(0x656670 + wid, 7);              // Behavior: bounce chase
bwrite(0x6566F8 + wid, expType);        // Effect: 2/3/5 only
wwrite(0x656888 + wid * 2, rad);        // Splash Inner = actual damage radius
wwrite(0x6570C8 + wid * 2, rad);        // Splash Middle
wwrite(0x657780 + wid * 2, rad);        // Splash Outer = search box
wwrite(0x656EB0 + wid * 2, dmg);        // Damage Amount
bwrite(0x6564E0 + wid, 2);              // Damage Factor: two bullets
bwrite(0x657888 + wid, 64);             // Launch Spin: split clockwise/counter-clockwise
```

## Caveats
- **Every changed field is global.** Weapon 109 (the same slot as the stock Lurker spines), flingy 173, sprite 511's image, image 985's full iscript field and the unit weapon fields are shared by all players. Lurker spines change too. Restore the original values with `restoreAll()`.
- **The ring buffer cannot be read or written directly, and new entries are capped at 16 pairs per frame.** That memory is out of EUD reach. From the 17th newly hit target in the same frame, the target still takes damage but is not registered, so it gets no invincibility from that frame.
- **Only units of the same owner are excluded.** Allied units are hit by the splash.
- **Keep the standard orbit.** Tight orbits of about 60 pixels or less get sucked into a large target's collision box, such as an Ultralisk's, within 32–45 frames and end early. Stick to about 128 pixels center distance, about 122 pixels radius and 132 pixels splash.
- **Keep the crash and rock guards.** Turn value `2` or more (below that, a divide-by-zero crash up close or the bullet flying off straight), a flingy outside the homing range (`141`–`171`, `201`–`206`), effect `2`, `3` or `5`, and image 985's full iscript at `0`. The functions enforce these.
- **Orbiting bullets keep occupying bullet slots (100 total).** Limit how many rings exist at once.
