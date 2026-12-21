# A Sniper That Stays Hidden in the Fog

## What the video shows
Two game windows side by side show the sniping P1's screen and the defending P2's screen together. Both lanes have a sniper and a P2 Photon Cannon. The left lane has a Ghost with a normal weapon; the right lane has Stukov (not cloaked) with weapon 34.

- When the left Ghost fires, it appears on P2's screen, the cannon fires back and the Ghost dies.
- The right Stukov stays hidden in the fog on P2's screen, and the cannon is destroyed without firing a single shot.
- Then a P2 Probe moves north and lights up the area, and Stukov becomes a target at once, no detector needed, and goes down to return fire.

## Concepts
```
 Weapon damage handling ── when setting the hit notification value
   │
   ├─ weapon 34 ── notification 0 ──┬─▶ fog reveal at the attacker's spot skipped
   │                                 └─▶ under-attack voice · red minimap ping skipped   ①
   └─ others    ── notification 1 ──▶ attacker revealed, alert sounds

 ② Direct single hit (Effect 15) ── also skips the notification path for misses
 ③ Return fire                   ── fog visibility check right before firing → 0 shots in fog · targeted as soon as vision opens
```

### ① Only weapon 34 turns off the notification — no fog reveal, no alert
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

When weapon damage handling sets the hit notification value, it drops that value to `0` only when the weapon number is `34` (Irradiate), and passes it on. The path for hitting hallucinations does the same. With a notification value of `0`, two things are skipped together.
- The only reveal call that lights up the fog at the attacker's spot during combat is skipped. Even an uncloaked attacker stays hidden outside vision.
- The defender's under-attack voice alert and red minimap attack ping are skipped too.

So just turn weapon 34 into an ordinary sniper weapon and give it to the sniper.
- **Weapon 34**: [Weapons.dat - Graphics](reference.md#eud-656ca8) `143` (C-10 hit spark), [Weapons.dat - Behavior](reference.md#eud-656670) `2` (appears on the target, no trail), [Weapons.dat - Target Flags](reference.md#eud-657998) `3` (air and ground), [Weapons.dat - Maximum Range](reference.md#eud-657470) at the range you want (e.g. `288` = 9 tiles), [Weapons.dat - Damage Type](reference.md#eud-657258) `3` (normal 100%), [Weapons.dat - Damage Amount](reference.md#eud-656eb0) per shot, and [Weapons.dat - Cooldown](reference.md#eud-656fb8) of `1` or more.
- **Sniper unit**: [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0) set to `34`, and [Units.dat - Seek Range](reference.md#eud-662db8) matched to the range as `(range + 31) / 32 + 1` tiles (max 11).

```eps
if (cooldown < 1) { cooldown = 1; }              // avoid divide-by-zero crash
dwwrite(0x656CA8 + 34 * 4, 143);                 // Graphics: C-10 hit spark
wwrite(0x657998 + 34 * 2, 3);                    // Target Flags: air and ground
dwwrite(0x657470 + 34 * 4, rangePx);             // Maximum Range
bwrite(0x657258 + 34, 3);                        // Damage Type: normal
bwrite(0x656670 + 34, 2);                        // Behavior: appear on target
bwrite(0x6566F8 + 34, 15);                       // Effect: direct single hit
wwrite(0x656EB0 + 34 * 2, damage);               // Damage Amount
bwrite(0x656FB8 + 34, cooldown);                 // Cooldown
bwrite(0x6636B8 + unitId, 34);                   // Ground Weapon
bwrite(0x6616E0 + unitId, 34);                   // Air Weapon
```

### ② Direct single hit — also blocks the miss notification
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

With [Weapons.dat - Effect](reference.md#eud-6566f8) at the normal single hit `1`, a bullet that misses an AI target calls a separate reaction path directly with notification value `1`, which can leak the fog. With `15` (direct single hit), armor, size multipliers and shields are computed exactly as for a normal single hit, but the miss notification path is skipped entirely.

### ③ Return fire — 0 shots in the fog, targeted the moment vision opens
Photon Cannon and Siege Tank fixed-range attacks, and stationary fire from [Hold Position (Normal)](reference.md#dat-orders-107) and Bunkers, all have to pass a fog visibility check right before firing. The sniper stays in the fog, so not a single return shot is fired.
- On the other hand, the cloak bit in [Status Flags](reference.md#cunit-dc) is never used. The moment an ordinary scout comes close and opens vision, the sniper is targeted and fired upon, no detector needed.

## Caveats
- **Weapon 34 is shared by the whole map.** Weapon 34 and the unit weapon fields apply to every player, and while active they overwrite the Science Vessel's stock Irradiate. Restore the stock values with `restoreWeapon34()`.
- **Cooldown must be at least 1.** If some unit has its Irradiate timer running by another route while weapon 34's [Weapons.dat - Cooldown](reference.md#eud-656fb8) is `0`, the Irradiate tick calculation crashes with a divide by zero. `enableStealthSniper()` raises inputs below `1` to `1`.
- **Idle mobile combat units on open ground can come after it.** Fixed turrets, Siege Tanks, Bunkers and Hold Position fire 0 shots back, but a unit idling on auto-acquire ([Guard (Player)](reference.md#dat-orders-3)) remembers the attacker as its target when hit and can walk to its position in the fog. It cannot fire until the sniper is in vision, and it gives up across cliffs or walls.
- **It is not cloaking.** A scout that merely opens vision exposes the sniper without any detector. The design assumes the sniper sits outside enemy vision.
