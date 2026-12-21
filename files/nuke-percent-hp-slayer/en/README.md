# Lurker Spines That Deal Percent Max HP Damage

## What the video shows
- Two Lurkers fire in turns, 18 frames apart. The P1 Marine in the line is untouched, and the small Firebat loses only 0.5 per hit. A 1,000 HP Vulture and a 10,000 HP Dragoon boss each lose the same share (about 9.89%) per hit and fall together on the 11th hit.
- Hitting a Reaver with 5,000 shields and 10,000 HP alongside one with 0 shields: the first loses all its shields and 742 HP, the second loses 1,484 HP.
- The shooting player's Marine stays safe, but the allied P4 Marine and the enemy take damage. Hitting 20 enemy Marines at once, 16 are hit once and 4 are hit twice.

## Concepts
```
 Lurker spine (weapon 109) hits
        │
 ③ Dedicated check  ── skips the shooter's other units of the same owner (allies of other players are hit)
        │
        ▼ for each unit hit
 ① Nuke formula (5) ── raw damage = (max HP + max shields) × 2/3, minimum 500
        │               shields absorb the raw damage first
        ▼
 ② Size multiplier  ── multiply by the ignore-armor row's small/medium/large cell / 256
                        large 38 → (2/3) × (38/256) ≈ 9.89%,  small 0 → minimum 0.5
```

### ① Nuke formula — uses the target's max HP instead of the weapon's damage
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

With [Weapons.dat - Effect](reference.md#eud-6566f8) at `5` (nuclear), raw damage is `2/3` of the target's max HP plus max shields instead of the weapon's base damage, with a minimum of `500`. Switching the Lurker spine weapon (`109`) to this and setting [Weapons.dat - Damage Type](reference.md#eud-657258) to `4` (ignore armor) picks the ignore-armor row for the multiplier in the next step.
- Fields used: [Weapons.dat - Effect](reference.md#eud-6566f8) `5`, [Weapons.dat - Damage Type](reference.md#eud-657258) `4`, [Weapons.dat - Maximum Range](reference.md#eud-657470) `256`, [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) and [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) `32`, and the Lurker's (`103`) [Units.dat - Seek Range](reference.md#eud-662db8) `9` (tiles).

```eps
function enablePercentSlayer(maxRange, acquireRange) {
    backupSlayerWeapon();                                    // save originals
    bwrite(WEAP_EXPLOSION + WEP_LURKER, EXP_NUKE);           // Effect = 5
    bwrite(WEAP_DMG_TYPE + WEP_LURKER, DT_IGNORE_ARMOR);     // Damage Type = 4
    dwwrite(WEAP_MAX_RANGE + WEP_LURKER * 4, maxRange);      // 256
    bwrite(UNITS_ACQUIRE + UID_LURKER, acquireRange);        // 9
    return 1;
}
```

### ② Size multiplier — scales 2/3 down to the percentage you want
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

The HP damage step multiplies by `multiplier / 256` from [Damage type/factor multipliers vs unit size](reference.md#eud-515b84), so the nuke formula's fixed 2/3 can be scaled to exactly the share you want. The ignore-armor row's cells are fixed entries in that global table: small `0x515BDC`, medium `0x515BE0`, large `0x515BE4`.
- Large `38`: an unshielded target with 750 HP or more loses `(2/3) × (38/256)` of its max HP, about 9.89%. Whether it has 1,000 or 10,000 HP, the share is the same, so it falls after the same number of hits.
- Small `0`: with a zero multiplier only the 0.5 minimum goes in. To exclude medium fodder too, set the medium cell to `0`; to include it, `38`.
- Targets under 750 HP hit the nuke formula's 500 minimum and take `500 × (multiplier / 256)`.

```eps
setSlayerSplash(32, 32);                              // outer radius ≥ inner radius
setDamageFactor(DT_IGNORE_ARMOR, SZ_SMALL, 0);        // small → 0.5
setDamageFactor(DT_IGNORE_ARMOR, SZ_MEDIUM, 0);       // to exclude medium too (38 to include)
setDamageFactor(DT_IGNORE_ARMOR, SZ_LARGE, 38);       // large → about 9.89%
```

### ③ Lurker spine check — skips only the same owner's other units
Unlike ordinary nuclear splash, weapon `109` goes through the Lurker spine's own hit check.
- It compares the owner number of each unit in range with the bullet's, and skips only non-target units of the same player. A same-owner unit that is the direct target is not excluded.
- It looks only at owner numbers, so allied units of other players are hit.
- It ignores [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) and uses only the inner and outer radii.
- To keep one spine from hitting the same unit repeatedly, it uses a dedupe table of 16 pairs per frame.

## Caveats
- **Never write past the multiplier table.** The cell after the table, `0x515BE8` (index 24), is memory outside the table; never write there. Use damage types `0-4` and sizes `0-3` only.
- **Allies get hit too.** Only units with the same owner number are skipped, so allied units belonging to other players take damage.
- **Shields absorb first.** On shielded targets, shields absorb the raw damage before the multiplier, and only the excess goes into HP at the multiplier's rate. Max shields count toward the raw damage, so a target with empty shields loses that much more HP.
- **Hitting 17 or more units in one frame causes double hits.** The Lurker dedupe table holds 16 pairs per frame, so units beyond that can be hit two or more times.
- **The ignore-armor row and weapon fields are shared by the whole map.** The ignore-armor row applies the same multiplier to the map's other ignore-armor weapons, and the weapon `109` fields apply to every player's Lurkers. Restore the saved originals when done.
