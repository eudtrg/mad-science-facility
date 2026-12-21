# Twin Fire Rings Orbiting the Target

## What the video shows
A Dragoon fires exactly one shot at an Ultralisk, first stock, then with this technique.

- The stock shot hits only the Ultralisk; the 8 Zerglings next to it survive.
- With the technique, the single shot becomes two fire bullets circling the Ultralisk clockwise and counterclockwise. The Dragoon backs off right after firing, and the incoming Zergling waves fall as they touch the ring.
- When the Ultralisk walks left and right, the ring follows it. The on-screen text shows shots fired, Zerglings killed and frames spent orbiting.

## Concepts
```
 ① Twin launch      ── Damage Factor 2 makes two bullets; Launch Spin 64 splits them +90° / -90°
        │
        ▼
 ② Circular orbit   ── a flingy outside the homing-missile range never tightens its turn, so it draws a fixed circle
        │
        ▼
 ③ Bounce tracking  ── Behavior 7 never counts down a lifetime and retargets the target's position every frame
        │
        ▼
 ④ 2-frame hits     ── the bullet sprite's iscript repeats a ground trail and a splash hit every 2 frames
```

### ① Twin launch — one shot becomes two that split left and right
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- With [Weapons.dat - Damage Factor](reference.md#eud-6564e0) at `2`, the weapon creates two bullets in the same frame.
- With [Weapons.dat - Launch Spin](reference.md#eud-657888) at `64`, each bullet created by the same shooter as the previous one flips the sign, adding +90° and -90° in turn. The two bullets enter orbit clockwise and counterclockwise.
- Point the weapon's projectile at flingy `173` with [Weapons.dat - Graphics](reference.md#eud-656ca8). [Weapons.dat - Target Flags](reference.md#eud-657998) `3` lets it fire at ground and air, [Weapons.dat - Minimum Range](reference.md#eud-656a18) `64` keeps it from snapping to "arrived" at point-blank range, and [Weapons.dat - Maximum Range](reference.md#eud-657470) `160` makes it enter orbit at roughly the orbit radius.

```eps
// Key fields that turn weapon w into a twin ring
dwwrite(0x656CA8 + w * 4, fid);  // Weapons.dat - Graphics: non-missile flingy
bwrite(0x656670 + w, 7);         // Behavior: bounce (no lifetime, tracks target position)
bwrite(0x6566F8 + w, 3);         // Effect: Splash (Enemy)
bwrite(0x6564E0 + w, 2);         // Damage Factor: two bullets in one frame
bwrite(0x657888 + w, 64);        // Launch Spin: alternate +90° / -90°
```

### ② Circular orbit — a flingy that never tightens
→ Concept card: [Flingy](concepts/flingy.md)
- Homing-missile flingies (`141`–`171`, `201`–`206`) increase their turn value by 1 every frame and eventually dive into the target's center. Flingy `173`, outside that range, skips this tightening step.
- With [Flingy.dat - Movement Control](reference.md#eud-6c9858) at `1`, it also skips braking and moves at a constant speed from the flingy values. Since the per-frame turn (Turn Radius ÷ 2) and [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) are both fixed, it keeps drawing the same circle.
- The orbit radius is `R ≈ Top Speed ÷ (2π × (Turn Radius ÷ 2))`. With the defaults, Top Speed `3072` (12 pixels per frame) and [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `8`, the radius is about 122 pixels and one lap takes 64 frames. [Flingy.dat - Acceleration](reference.md#eud-6c9c78) is also `3072` so the bullet hits full speed the moment it is fired.
- For the look, set [Flingy.dat - Sprite](reference.md#eud-6ca318) to `510` ([Subterranean Spines Hit](reference.md#dat-sprites-510)).

### ③ Bounce tracking — a bullet with no lifetime
A bullet with [Weapons.dat - Behavior](reference.md#eud-656670) `7` (bounce) enters a bounce-tracking state after its first signal. In that state it neither decreases nor checks its lifetime, and it sets the target's current position as its destination every frame.
- So the orbit and the tracking continue on the engine's bullet loop alone, with no trigger math, even when the shooter backs off or the target moves.
- When the target or the shooter dies, the engine keeps the last position and clears the unit link to 0. The bullet keeps circling that spot without crashing, and keeps dealing splash damage on behalf of its owning player.

### ④ 2-frame hits — the spine-hit sprite on repeat
→ Concept card: [Images and iscript](concepts/iscript.md)
The stock iscript of sprite `510`'s main image `985` repeats a ground trail (sprite `511`) and a ground splash hit every 2 frames.
- Setting image `985`'s [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` makes it ignore the move and bounce animation requests (Anim 2, Anim 13), so the loop never breaks and no rock appears.
- Damage uses [Weapons.dat - Effect](reference.md#eud-6566f8) `3` (Splash (Enemy)), radii [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) `28`, [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) `32` and [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) `36`, and [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `15` base damage per hit. [Weapons.dat - Cooldown](reference.md#eud-656fb8) is a long `240`, since one shot summons the ring.
- The weapon must not be the Lurker spine weapon (`109`). Any other number avoids the hit-once path, so units are hit again every 2 frames.
- For a fire look, set sprite `511`'s [Sprites.dat - Image](reference.md#eud-666160) to `332` ([Explosion2 (Small)](reference.md#dat-images-332)). The ground trail becomes an 18-frame fire explosion.

## Caveats
- **The weapon, flingy and sprite tables are shared by the whole map.** Changing the demo's Dragoon weapon (`66`) makes every player's units with that weapon fire twin rings. Flingy `173` is shared with the stock door doodad (Left Upper Level Door); if your map uses that doodad, use an unused non-missile flingy (`106`, `87`). Changing sprite `511` also turns every Lurker spine on the map into a fire explosion (Lurker damage is unchanged; skip it to keep the stock look).
- **Keep Turn Radius at `2` or more.** At `0` it divides by zero when close and the game crashes; at `1` the turn angle is 0 and the bullet flies off in a straight line.
- **Use only handled Effect values and avoid weapon `109`.** `19`, `20`, `23` or 25 and above crash the game. `109` takes the hit-once path. Splash (Enemy) only spares the shooter's own player, so other players' allied units are hit too.
- **Bullets hold their slots.** With no lifetime, each shot permanently takes 2 of the 100 bullet slots. If the target runs straight in one direction farther than the radius and overlaps a bullet within its arrival distance (Top Speed ÷ 256), that bullet can register as arrived and vanish early. The ground trail is only drawn on walkable terrain, but the splash damage applies regardless of terrain.
- **Keep Use Full Iscript at `0` for image `985`.** Otherwise rocks appear during the orbit. If you swap the ground-trail image, use only images whose Anim 0 ends with `end` (`332`, `961` and so on).
