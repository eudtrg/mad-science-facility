# A Spell Bullet That Chains Through Three Enemies

## What the video shows
The targets have their weapons removed so they do not fight back.

- `[1/3]`: A Mutalisk fires one shot at a charging Ultralisk and two Hydralisks, and all three freeze under Lockdown, a spell that normally only affects mechanical units.
- `[2/3]`: Kukulza (Mutalisk) fires one shot at an Archon and two Reavers; all three die in turn and six Broodlings emerge.
- `[3/3]`: One 150-damage shot each goes into two rows of Siege Tanks with 0 armor. In the top row, normal bouncing leaves two of three alive; in the bottom row, undecayed bouncing destroys all three.

## Concepts
```
 Weapons.dat - Behavior = 7 (bounce) + Graphics 165 (Glave Wurm)
        │ each hit jumps to the next enemy within 96 pixels, up to 3 hits
        │ each turn runs the bullet image's anim 13 → calls the explosion handler
        ▼
 ② Skip the cast check ── target type limits are checked only when casting
       Effect 4 Lockdown    → works on biological units
       Effect 7 Broodlings  → kills Archons and robotic units too
 ③ Undecayed bounce    ── the 1 → 1/3 → 1/9 division lives only in Effect 1
       Effect 15 · 18       → all 3 hits at 100%
```

### ① Bounce and explosion handler — the effect fires again on every hit
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- A [Weapons.dat - Behavior](reference.md#eud-656670) `7` (bounce) bullet jumps to another enemy within 96 pixels each time it hits, up to 3 hits. Every time it turns toward the next enemy, it runs the bullet image's anim 13 (`SpecialState1`), which calls the explosion handler.
- So fix [Weapons.dat - Graphics](reference.md#eud-656ca8) to `165` (Glave Wurm), whose anim 13 contains the hit command `domissiledmg`.
- What the explosion handler does is set by [Weapons.dat - Effect](reference.md#eud-6566f8). The first target is aimed at within [Weapons.dat - Maximum Range](reference.md#eud-657470).

```eps
function setupChainWeapon(w, expType, dmg, maxRange, cooldown) {
    if (w >= 130 || isValidExplosion(expType) == 0) return 0; // reject 19, 20, 23, 25+
    backupWeapon(w);
    dwwrite(WEAP_FLINGY + w * 4, 165);          // Glave Wurm bullet (hit command in anim 13)
    wwrite(WEAP_TARGET_FLAGS + w * 2, 0x0013);  // air + ground + non-building
    dwwrite(WEAP_MAX_RANGE + w * 4, maxRange);
    bwrite(WEAP_BEHAVIOR + w, 7);               // 3-hit bounce within 96 pixels
    bwrite(WEAP_EXPLOSION + w, expType);        // 4 Lockdown, 7 Broodlings, 15/18 undecayed
    wwrite(WEAP_DAMAGE + w * 2, dmg);
    bwrite(WEAP_COOLDOWN + w, cooldown);
    return 1;
}

setupChainWeapon(48, 4, 0, 320, 90);  // turn the Mutalisk weapon into a 3-chain Lockdown shot
```

### ② Skip the cast check — target limits are only checked when casting
- The limits that make Lockdown affect only mechanical units, and make Spawn Broodlings refuse robotic units (Reavers, Probes and so on) and units that are neither biological nor mechanical (such as Archons), exist only in the target check at the casting stage.
- In the explosion handler that runs when a bullet hits, Lockdown (`4`) sets [Lockdown Timer](reference.md#cunit-117) right away without checking for mechanical, as long as the target and its sprite exist and it is not in a death order. Broodlings (`7`) only checks for hallucinations, then creates two Broodlings and kills the target outright without any robotic or Archon check.
- So one shot can freeze three biological units, or kill three Archons and Reavers that are normally immune to Broodlings and hatch six Broodlings.

### ③ Undecayed bounce — the division lives only in effect 1
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)
- The division that shrinks damage 1 → 1/3 → 1/9 with each bounce lives only inside effect `1` (Normal Hit).
- With `15` (Yamato Gun, no acid spores) or `18` (Corrosive Acid, stacking acid spores), the engine processes damage with a divisor of 1, so all three hits deal the full [Weapons.dat - Damage Amount](reference.md#eud-656eb0).
- At 150 damage, normal bouncing destroys only one of three Siege Tanks and leaves two, while undecayed bouncing destroys all three.

## Caveats
- **Weapon tables are shared by every player.** The change applies to every unit of every player using that weapon, so use a dedicated or hero weapon that does not overlap with other units' normal attacks, and restore the original values when done.
- **Target flags of `0x0013` mean the weapon cannot hit buildings.** Setting [Weapons.dat - Target Flags](reference.md#eud-657998) to air, ground and non-building prevents Broodlings from instantly killing buildings, but the weapon can no longer attack buildings at all.
- **Broodling chains fill up the unit count fast.** Each shot can spawn up to six, so spamming it on a map crowded with enemies quickly hits the 1,700-unit limit. Keep [Weapons.dat - Cooldown](reference.md#eud-656fb8) generous or clean up separately.
- **Keep the bullet graphic at Glave Wurm `165`.** Other bullets lack a hit command in anim 13, so chain hits may go missing or a rock may appear.
- **Use only handled effect values.** `19`, `20`, `23` and 25 and up crash the game on impact. Choose from `0`–`18`, `21`, `22` and `24`.
