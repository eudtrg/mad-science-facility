# Bullets Aimed Forward That Fly Backward

## What the video shows
A single Fenix (Dragoon) aims at the Ultralisk on the right.

- `[J]`: The bullet flies backward and bursts, and the five Zerglings behind fall. The Ultralisk in front is untouched.
- `[K]`: The moment the bullet bursts over the Marine behind, only the Ultralisk in front freezes. The Marine does not.
- `[L]`: The bullet bursts right at the shooter's feet, and the Ultralisk 448 pixels away is hit at once. After the three scenes you can move Fenix and fire yourself.

## Concepts
```
 Weapons.dat - Maximum Range = 0x01000000 − (D + 20)
        │
        ├─▶ ① Range check ── read as a positive 32-bit value → about 16.77 million pixels, anywhere on the map
        │
        └─▶ ① Destination (Behavior 9) ── (value + 20) << 8 → top bits are lost, giving −D × 256
                                           → D pixels opposite the shooter's facing
                  │
                  ▼ bursting behind (the bullet still holds its target)
 ② Damage spot  ── bullet position: behind · target coordinate: front target's spot · target unit: front target
 ③ Launch rules ── a bullet that departs after wait 1, an angle that faces the target before firing
```

### ① Two readings of the range field — the check sees the whole map, the destination is behind
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- The range check adds upgrade bonuses to [Weapons.dat - Maximum Range](reference.md#eud-657470) and compares it with the distance as a positive 32-bit value. A value near 2^24 puts anywhere on the map in range.
- The destination calculation for [Weapons.dat - Behavior](reference.md#eud-656670) `9` (go to max range) reads the same field straight from the table, adds 20, shifts it left 8 bits, then builds the direction vector with a signed multiply.
- With D = 180 the field holds `0x00FFFF38`. Adding 20 gives `0x00FFFF4C`; shifting 8 bits drops the top bits and leaves `0xFFFF4C00`, which is `−180 × 256`. The destination is 180 pixels directly opposite the shooter's facing. With D = 0 (`0x00FFFFEC`) the destination is the shooter's own spot, so the bullet bursts at its feet.
- Upgrade range bonuses are added only to the range check; the backward distance uses only the table value.

```eps
function encodeBackfireRange(dist) {
    return 0x01000000 - (dist + 20);   // D = 180 → 0x00FFFF38
}

// key fields from applyBackfireWeapon
dwwrite(WEP_FLINGY + w * 4, fl);                       // a bullet that departs after wait 1
dwwrite(WEP_MAX_RNG + w * 4, encodeBackfireRange(dist));
bwrite(WEP_BEHAVIOR + w, 9);                           // go to max range
bwrite(WEP_REMOVE + w, 255);                           // do not expire before the destination
bwrite(WEP_EXPLOSION + w, expType);                    // 1, 3, 12, 15
bwrite(WEP_ATK_ANGLE + w, 8);                          // face the target before firing
```

### ② The target the bullet carries — rechecked at the moment of bursting
- The bullet carries the front target it was aimed at as it flies backward. When it reaches the destination or its lifetime runs out, as long as that target is alive, it rewrites the target-coordinate field with the target's current position and then bursts. Set the lifetime with [Weapons.dat - Remove After](reference.md#eud-657040) `255` so it does not vanish before the destination.
- The bullet's actual position stays behind the shooter, so [Weapons.dat - Effect](reference.md#eud-6566f8) decides where the damage lands.
  - `3` (Splash (Enemy)): bursts at the bullet position. A backblast hits behind and the front target is untouched. For the radii, put the chosen radius (at least `16`) in [Weapons.dat - Splash Outer Radius](reference.md#eud-657780), 5/6 of it in [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) and 2/3 in [Weapons.dat - Splash Inner Radius](reference.md#eud-656888).
  - `12` (Stasis Field): lands at the target coordinate. The moment it bursts behind, the area around the front target freezes, while units at the burst spot behind do not. Other units around the front target freeze too. Check it with a non-zero [Stasis Timer](reference.md#cunit-119).
  - `15` (Yamato Gun): goes straight into the target unit. With D = 0 it bursts at the shooter's feet at once, and the damage lands on the front target however far away it is, making a snipe.
- Set damage with [Weapons.dat - Damage Amount](reference.md#eud-656eb0) (the video uses `120` for the backblast, `0` for Stasis and `140` for the snipe).
- The recheck happens only if the target is alive at the moment of bursting. If the target dies or disappears mid-flight, the reference point for remote effects like Stasis stays at the bullet's spot behind the shooter.

### ③ Launch rules — one frame before departure, and the firing angle
→ Concept card: [Flingy](concepts/flingy.md)
- When a bullet is created, its first iscript run happens before the destination is calculated. If the first command sends the departure signal `sigorder 1` without `wait 1`, flight runs before the destination is set and the bullet bursts in place or fizzles. Pick [Weapons.dat - Graphics](reference.md#eud-656ca8) from bullets that depart after `wait 1`: the Yamato bullet (`158`), Phase Disruptor bullet (`159`), Fragmentation Grenade bullet (`145`) and Subterranean Spines bullet (`203`).
- Set the bullet speed with [Flingy.dat - Top Speed](reference.md#eud-6c9ef8). 256 is 1 pixel per frame; the video uses `1536`, covering 180 pixels in about 30 frames.
- The bullet's initial direction is the shooter's facing at the moment of firing. Weapon 67's stock angle lets the shooter fire without turning, so narrow [Weapons.dat - Attack Angle](reference.md#eud-656990) to `8`. The shooter turns until its facing is within 8 units of the target direction before firing, so the bullet flies directly opposite its facing, nearly in line with the target.
- At the map edge, if the point behind is off the map, the bullet bursts immediately at the spot pulled back inside the map on the frame it reaches the edge.

## Caveats
- **The tables you change are shared by every player.** Weapon fields and bullet speed are global tables, so changing weapon 67 (exclusive to Fenix (Dragoon)) as in the video gives every player's Fenix (Dragoon) the same weapon. Bullet speed applies to that whole bullet graphic: while `158` is at `1536`, Battlecruiser Yamato shots also fly about 5.5 times slower than stock (`8533`). Run setup and restore identically in every player's triggers on the same frame, and never branch on local values.
- **The shooter sees enemies anywhere on the map as in range.** To keep it from aiming at the wrong enemy, the video issues the attack order on the front target in the frame the shooter is placed, and delays only the first shot by 12 frames of cooldown.
- **Do not change the effect while a bullet is in flight.** Effect and damage are read again from the weapon table when the bullet bursts, so a bullet already in flight bursts with the new effect. The video clears the arena and waits 36 frames before applying the next scene's setup.
- **Limit the accepted values.** Use a backward distance of 0 or 32–4096 pixels, only the four bullets above, and only effects `1`, `3`, `12` and `15`. The Arbiter's cloaking field truncates its air weapon range to 16 bits to build its search box and breaks with huge ranges, so never use the weapon number in the Arbiter's [Units.dat - Air Weapon](reference.md#eud-6616e0).
- **The demo map's scene keys work only in single player.** It picks scenes from keyboard state. P2 is allied to P1 so it does not retaliate when hit.
