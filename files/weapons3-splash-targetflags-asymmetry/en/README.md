# Splash Weapons That Pick Their Victims

## What the video shows
- `[J]`: The left Siege Tanks shoot a Zergling (the decoy); the Zergling is untouched and only the Mutalisk above the same spot is hit. The right Valkyries shoot an Overlord (the decoy); the Overlord is untouched and only the Marines and Zerglings right below it are hit.
- `[K]`: Siege Tank fire destroys only the Vulture and Goliath, while the Marines mixed in take no damage. On the right, a nuke called by a Ghost wipes out the troops while the Barracks and Supply Depot stay intact.
- `[L]`: The left Psionic Storm hits only the SCV among a Marine, Vulture, Archon and Drone; the right storm hits the Vulture and Marines but does no damage to the Archon and Dark Archon.

## Concepts
```
 When firing or casting                   When splash explodes (Effect 2/3/5/24)
 ──────────────────────                   ─────────────────────────────────────
 Normal attack: only checks for a weapon    forces the 9-bit Target Flags check on every
 Storm, nuke: Use Weapon Targeting 0        candidate in the radius (main target included)
   → Target Flags are not checked             → a non-matching unit takes 0, main target or not
          │                                              ▲
          └───────────── firing passes ──────────────────┘

 ① Where the checks split      ② AND and OR of the mechanical/organic bits
```

### ① Firing versus exploding — target flags are checked in different places
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

- The normal attack check only looks at whether the unit has a ground or air weapon and skips [Weapons.dat - Target Flags](reference.md#eud-657998).
- [Use Ability (Psionic Storm)](reference.md#dat-orders-142) (storm) and [Attack (Nuke)](reference.md#dat-orders-125) (nuke) have [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `0`, so they do not check target flags when casting either.
- On the other hand, when a bullet with [Weapons.dat - Effect](reference.md#eud-6566f8) `2` (radial), `3` (enemy splash), `5` (nuclear) or `24` (air splash) explodes, it walks the candidates in its radius and forces the 9-bit target flags check on all of them, main target included. There is no separate direct-hit path, so a main target that does not match takes 0 damage.

So changing just the 2-byte target flags of one splash weapon gives a blast that is fired at a decoy, leaves the decoy untouched and hits only other kinds of units around it. No per-frame trigger is needed.
- **Siege Tank shock cannon (weapon 27, stock `2`)**: `0x0001` (air only) makes an anti-air gun that shoots a ground decoy and downs only the flyers above. `0x0006` hits only mechanical ground units and `0x000A` only organic ground units.
- **Valkyrie Halo Rockets (weapon 103, stock `1`)**: `0x0002` (ground only) makes a carpet bombing that shoots an air decoy and hits only the ground troops right below. To spare buildings use `0x0012` (non-building ground).
- **Nuclear missile (weapon 31, stock `3`)**: `0x0013` (air and ground, no buildings) makes a neutron nuke that leaves buildings standing and wipes out only troops.
- **Psionic Storm (weapon 84, stock `83`)**: `0x000E` hits only SCVs, and `0x0082` hits everything except units like the Archon (see ②).

```eps
function isSafeSplashWeapon(w) {
    if (w >= 130) return 0;
    var exp = bread(0x6566F8 + w);                   // Weapons.dat - Effect
    if (exp == 2 || exp == 3 || exp == 5 || exp == 24) return 1;
    return 0;
}

function setSplashTargetFlags(w, flags) {
    if (isSafeSplashWeapon(w) == 0) return 0;        // reject targeted spell weapons
    if (flags == 0 || (flags & 0x0100) != 0) return 0; // own-side bit is meaningless here
    saveOriginals();
    wwrite(0x657998 + w * 2, flags);                 // Weapons.dat - Target Flags
    return 1;
}
```

### ② Mechanical and organic bits — AND and OR
The target flags check tests the mechanical bit (`0x0004`) and the organic bit (`0x0008`) one after the other, separately. With both on, only units that have both pass (AND).
- Among the 228 stock units, the Terran SCV (7) is the only one that is both mechanical and organic. So `0x000E` (ground, mechanical, organic) lets only SCVs through.
- `0x0080` needs only one of organic or mechanical (OR). `0x0082` (ground + organic or mechanical) hits only ground targets with an organic or mechanical attribute. Units with neither, such as the Archon (68), Dark Archon (63), Tassadar/Zeratul (76) and Spider Mine (13), are immune.

## Caveats
- **Target flags are global and take effect immediately.** They apply at once to every player, every unit using that weapon number and even storms already on the ground. Psionic Storm (weapon 84) reads the current value every tick while active, so do not overlap different storm presets at the same time. When the stock behavior is needed, `restoreOriginals()` restores all four weapons.
- **The nuke is weapon 31; do not use this on targeted spell weapons.** Weapon 30 is the Yamato Gun. Targeted spell weapons with [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `1` (Yamato Gun 30, Lockdown 32, Parasite 56, Spawn Broodlings 57) check target flags at the cursor and cast stage, so the cast itself is refused. Apply it only to the four splash types `isSafeSplashWeapon()` accepts.
- **Ground-only Valkyrie (`0x0002`, Effect `24`) has three hidden behaviors.** First, the one ground unit that takes the random direct hit (100%) in the first pass gets hit again for 50% or 25%, because the second pass only excludes the original air target, for 150% or 125% in total. Second, the first pass does not check for burrowing, so burrowed ground units take the direct hit too (only the second pass skips them). Third, only the same player is excluded, so allied ground troops are hit in team games. Use `0x0012` to spare buildings.
- **SCVs are hit by both selective modes.** Being both mechanical and organic, they are hit by `0x0006` (mechanical) and `0x000A` (organic) alike.
- **Allies get hit, and `0x0100` cannot act as an ally filter.** Effect `2` (weapons 27 and 84) and `5` (weapon 31) hit allies too. The splash check passes the hit unit itself as both caster and target, so the `0x0100` (own side only) bit is always true. `setSplashTargetFlags()` rejects this bit.
