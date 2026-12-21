# Damage multipliers, armor and upgrades

> The calculation run when a weapon hits: add upgrades to the damage, take shields first, then subtract armor from what is left and apply the size multiplier before reducing health.

```
At the moment of impact (raw value = shown value × 256)
damage = (Damage Amount + Upgrade Bonus × attack upgrade level) × 256
   │  hallucination × 2 · splash ÷ 1·2·4 · Defensive Matrix absorbs first
   ▼
Shields  (Has Shields on, raw shields 256 or more)
   damage − shield upgrade level → shields absorb what they hold   (no size multiplier)
   ▼ remaining damage
Health
   (remaining − (Armor + armor upgrade level)) × size multiplier ÷ 256
   if shields absorbed 0, at least 0.5 (raw 128)
```

### Damage and attack upgrades
Base damage is [Weapons.dat - Damage Amount](../reference.md#eud-656eb0) plus [Weapons.dat - Upgrade Bonus](../reference.md#eud-657678) × level.
- The level is read from the attacking player's entry for the upgrade chosen by [Weapons.dat - Upgrade](../reference.md#eud-6571d0). Upgrades 0-45 live in [SC Upgrades Researched (0-45)](../reference.md#game-e1c0), 46-60 in [BW Upgrades Researched (46-60)](../reference.md#game-1023c).
- A projectile carries only its weapon number and reads these values on impact. Change them between firing and impact and the impact uses the new values.
- [HP](../reference.md#cunit-08) and [Shield Points](../reference.md#cunit-60) use the same ×256 raw values.

### Shields first
If the target's [Units.dat - Has Shields](../reference.md#eud-6647b0) is on and its raw shields are 256 or more, shields take the hit first.
- Unless the weapon ignores armor, the [Protoss Plasma Shields](../reference.md#dat-upgrades-15) level is subtracted (minimum 0.5), and shields absorb as much of that as they hold.
- No size multiplier is applied here. Whatever the damage type and size, shields lose raw damage.
- Before that, any remaining [Matrix Damage Absorption](../reference.md#cunit-112) absorbs first.

### Damage that reaches health
Damage that gets past shields has armor subtracted, then the multiplier applied.
- Armor is [Units.dat - Armor](../reference.md#eud-65fec8) plus the target player's level of the upgrade chosen by [Units.dat - Armor Upgrade](../reference.md#eud-6635d0). Below 0 after subtracting, it is 0.
- The multiplier comes from [Damage type/factor multipliers vs unit size](../reference.md#eud-515b84), picked by [Weapons.dat - Damage Type](../reference.md#eud-657258) and the target's [Units.dat - Size Class](../reference.md#eud-662180). 256 is 100%, and fractions are dropped.
- Defaults against small, medium and large: explosive 50/75/100%, concussive 100/50/25%, normal and ignore armor 100%. Size 0 (Independent) is 0 for every type.
- Ignore armor only skips armor and the shield upgrade; it still applies the multiplier.

## Caveats
- **Armor comes off before the multiplier.** Concussive 10 against a large unit with armor 2 does (10 − 2) × 25% = 2. The worth of one armor point scales with the multiplier too.
- **If shields absorb anything, there is no 0.5 floor.** With a multiplier of 0, a target with 1 or more shields loses no health; under 1 shield, each hit still does 0.5.
- **The multiplier table and weapon and unit fields are shared by all players.** Changing one entry applies to every weapon and unit of that combination. Restore anything changed temporarily.
- **Upgrade levels written to the table apply from the next hit.** Edit the attacking player's entry for attack, and the target player's entry for armor and shields.
