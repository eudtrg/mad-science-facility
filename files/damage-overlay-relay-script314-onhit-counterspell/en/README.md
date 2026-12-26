# Buildings That Answer Hits With Spells

## What the video shows
- Act 1 (`[J]`): Marines and Dragoons shoot a Photon Cannon from range, and each time the damage grows a Psionic Storm drops on the group the cannon is aiming at, melting the attack.
- Act 2 (`[K]`): a lifted Terran Barracks keeps an attacker targeted and fires Yamato each time it is hit. After the fight, 6 SCVs repair it in the air, the flames disappear, and when the next wave comes it answers with Yamato again.
- Act 3 (`[L]`): each press cycles the counter spell Storm → Yamato → EMP → Stasis and sends in a new wave.

## Concepts
```
 A building is hit and its damage stage drops ── a damage overlay (images 450–493) is created
        │  for ranged or splash damage, "the unit being processed" is empty at this moment
        ▼
 ① overlay iscript = 90 ── waits 1 tick, then attaches image 252
        │  1 tick later it is the normal unit update, so the owner unit is set
        ▼
 ② image 252 iscript = 314 ── castspell in the owner's context after 44 ticks, removes itself at 50
        │
        ▼
 ③ castspell ── casts the current order's (10 or 19) Targeting weapon at the target being aimed at
        │
 ④ repair or regeneration restores HP → a counter also fires when large flames change to small ones, then it reloads
```

### ① A relay delayed by one tick — avoiding the empty context
→ Concept card: [Images and iscript](concepts/iscript.md)

When a completed building's HP stage drops, a damage overlay ([Flames1 Type1 (Small)](reference.md#dat-images-450) through [Flames8 Type3 (Large)](reference.md#dat-images-493)) is created. If the hit came from a ranged bullet or splash, this happens during the bullet update, so the global "unit being processed" value is 0.
- Putting script 314, which reads the owner unit from its first tick, directly on the overlay crashes the game on the spot.
- So set [Images.dat - Iscript ID](reference.md#eud-66ec48) of images 450–493 to `90`. Script 90 rests with `wait 1` on its first tick, then attaches image 252.
- One tick later it is the normal unit update, the hit building is set as the owner, and image 252's script starts.

### ② Cast script 314 — casts 44 ticks after it attaches
Set [Images.dat - Iscript ID](reference.md#eud-66ec48) of image [Siege Tank (Tank) Base Shadow](reference.md#dat-images-252) to `314`, the stock `Init castspell` script.
- Script 314 runs `castspell` in the owner's context 44 ticks after it appears (45 ticks after the hit including the relay, about 1.9 seconds), and removes itself with `end` at tick 50.
- Image 252 is a 51-frame shadow, so set its [Images.dat - Graphics Turns](reference.md#eud-66e860) to `0` to pin it to frames 0–10. That range is safe in both HD and SD.

```eps
function installCounterspellRelay() {
    for (var j = 0; j < 44; j++) {                    // images 450-493
        dwwrite(0x66EC48 + (450 + j) * 4, 90);        // wait 1 -> image 252
    }
    bwrite(0x66E860 + 252, 0);                        // turn off 252's rotation
    dwwrite(0x66EC48 + 252 * 4, 314);                 // Init castspell
}
```

### ③ Casting through a combat order — no mana or tech, at the aimed target
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

`castspell` casts the [Orders.dat - Targeting](reference.md#eud-665880) weapon of the building's current order at the target and position that order is aiming at in that moment. The ordinary combat orders [Attack Unit (Normal)](reference.md#dat-orders-10) and [Attack (Building)](reference.md#dat-orders-19) have [Orders.dat - Energy Technology](reference.md#eud-664e00) `44` (none) and [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `1`, so the spell goes off with no mana, tech, range or vision check.
- Put the counter spell into both orders' Targeting: [Yamato Gun](reference.md#dat-weapons-30) `30`, [Psi Storm](reference.md#dat-weapons-84) `84`, [EMP Shockwave](reference.md#dat-weapons-33) `33`, [Stasis Field](reference.md#dat-weapons-83) `83`.
- A Photon Cannon is in order 19 while aiming and a lifted Barracks is in order 10, so each fires the spell from its own entry.
- The spell lands not on whoever hit the building, but on the target the building is aiming at 45 ticks after the hit.

### ④ The flying Barracks fortress and automatic reload
→ Concept card: [Current order](concepts/current-order.md)

The Barracks has no attack animation header, so giving it a normal weapon leaves a rock the moment it fires. Turn the unused weapon [Unknown129](reference.md#dat-weapons-129) into an aim-only weapon.
- Weapon 129: [Weapons.dat - Target Flags](reference.md#eud-657998) `0x0003` (ground and air), [Weapons.dat - Minimum Range](reference.md#eud-656a18) `10000`, [Weapons.dat - Maximum Range](reference.md#eud-657470) `500`. With the minimum above the maximum, the Barracks grabs the attacker with order 10 and stops in range, but bails out at the minimum range check just before firing and only holds the target.
- [Terran Barracks](reference.md#dat-units-111): set [Units.dat - Human Init Action](reference.md#eud-662268), [Computer Init Action](reference.md#eud-662ea0) and [Units.dat - Idle Order](reference.md#eud-664898) to [Guard (Player)](reference.md#dat-orders-3) (`3`), [Units.dat - Attack Unit Order](reference.md#eud-663320) to `10`, [Units.dat - Attack Move Order](reference.md#eud-663a50) to `14`, [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0) to `129` (1 hit), [Units.dat - Seek Range](reference.md#eud-662db8) to `10`, [Units.dat - Right-click Action](reference.md#eud-662098) to `1`, and add the auto-attack bit `0x10000000` to [Units.dat - Advanced Flags](reference.md#eud-664080).
- After lift-off it is still completed and mechanical, so SCVs can repair it in the air ([Repair Unit (SCV)](reference.md#dat-orders-34)). For the Photon Cannon, add the HP regeneration bit `0x80`.
- When HP comes back, the engine removes the damage overlay and restores [Building Overlay State](reference.md#cunit-a7). When large flames (`472`–`493`) change to small flames (`450`–`471`), a new overlay attaches and fires another counter, so a heavily damaged building being repaired or regenerating during a fight counters the enemy it is aiming at without being hit. The next time the stage drops, a new overlay is created and another counter fires.

## Caveats
- **Set HP so the damage stage division never hits zero.** The overlay's stage count `N` (that image's entry in [Images Damage Overlay Frame](reference.md#eud-5240d0)) must be `2` or more, and `(max HP - max HP / 3) >= N + 1` must hold. The demo sets [Units.dat - Max HP](reference.md#eud-662350) to `1000 × 256` for the Photon Cannon and `900 × 256` for the Barracks. A building's current [HP](reference.md#cunit-08) must never exceed its max HP.
- **Keep weapon targeting at `1` for orders 10 and 19.** At 0 the cast takes a different path.
- **Do not use Siege Tanks.** Relay image 252 is the stock Siege Tank shadow, so a Siege Tank on a map using this technique would have its shadow run script 314.
- **The changed tables are shared by every player and every unit of the same type.** Damage overlays 450–493, image 252, the Targeting of orders 10 and 19, weapon 129 and the Barracks and Photon Cannon fields are all global. Any building that uses damage overlays goes through this relay when hit, whoever owns it, so plan which buildings counter-cast on a map-wide basis.
