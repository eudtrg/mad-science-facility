# Weapon behaviors and spell-order attacks

> Two weapon fields that decide how a projectile travels and what it does on impact, and three order fields that make a spell order fire that weapon.

```
Spell order ─┬─▶ Orders.dat - Use Weapon Targeting   1: weapon targeting · 0: tech targeting
             ├─▶ Orders.dat - Targeting             weapon number (range · angle · targets · projectile)
             └─▶ Orders.dat - Energy Technology     tech for energy cost and target (44 = none)
                      │  projectile created during the cast animation (Orders.dat - Animation)
                      ▼
              Weapon ─┬─▶ Weapons.dat - Behavior   how it travels
                      └─▶ Weapons.dat - Effect     what happens on impact
```

### Weapons.dat - Behavior
[Weapons.dat - Behavior](../reference.md#eud-656670) is how the projectile travels.
- `0` Fly & don't follow (straight to a point), `1` Fly & follow (homing), `2` Appear on target unit, `3` Persist on target site, `4` Appear on target site, `5` Appear on attacker, `6` Attack & Self-Destruct, `7` Bounce, `8` Attack 3x3 Area, `9` Go to max range.
- If a single-target weapon (effect Normal Hit) is set to `0`, the projectile graphic bursts at the initial spot and looks like a miss, while damage still hits the target. Use `1` so the graphic matches, or switch to an area effect to make a shot that can be dodged.

### Weapons.dat - Effect
[Weapons.dat - Effect](../reference.md#eud-6566f8) is what the projectile does on impact.
- Plain: `1` Normal Hit. Area: `2` Splash (Radial), `3` Splash (Enemy), `24` Splash (Air). The radius comes from [Weapons.dat - Splash Inner Radius](../reference.md#eud-656888) and its two sibling fields.
- Spell warheads: `4` Lockdown through `22` Maelstrom (Irradiate, Ensnare, Plague, Stasis Field, EMP Shockwave and more). Put on a normal attack weapon, they still apply their effect.
- Handled values are 0–18, 21, 22 and 24. A projectile with `19`, `20`, `23` or 25 and above crashes the game on impact.

### Three fields that tie a spell order to a weapon
During the cast animation, a spell order creates a projectile of the weapon named in [Orders.dat - Targeting](../reference.md#eud-665880). Range, minimum range and attack angle also come from this weapon.
- If [Orders.dat - Use Weapon Targeting](../reference.md#eud-664b00) is `1`, targets are chosen by that weapon's [Weapons.dat - Target Flags](../reference.md#eud-657998); if `0`, the tech's target check is used.
- [Orders.dat - Energy Technology](../reference.md#eud-664e00) is the tech that sets the energy cost and target. `44` (none) fires without energy. Research is checked only when a player issues a command from a button. Without enough energy the order ends at once; otherwise energy is spent before the cast animation.
- Set the shooter's [Units.dat - Attack Unit Order](../reference.md#eud-663320) to that spell order, and after each cast it returns to idle, seeks a target again, and keeps firing.

## Caveats
- **The shooter must have a cast animation.** A spell order requests the animation in [Orders.dat - Animation](../reference.md#eud-664d40) (usually `7` Cast Spell). A unit without it spawns a rock (dolmen) or crashes the game. Use stock ground casters such as the Ghost, High Templar, Defiler or Medic.
- **The order ends only after the cast animation creates the projectile and sends the end signal.** Without `0x02` in [Order Signal](../reference.md#cunit-4f), it stalls with the energy already spent. A move order frees it.
- **Area warheads hit allies too.** Splash (Radial) hits everything in range except the shooter. Splash (Enemy) only skips non-target units owned by the same player, so allied players' units still take damage. Radial, Enemy, Air and Nuclear Missile re-check Target Flags for every candidate.
- **The order and weapon tables are shared by the whole map.** If the map still needs a stock spell, pick a spell order it does not use and change that one.
