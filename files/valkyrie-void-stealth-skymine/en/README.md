# Cloaked Sky Mines Laid by Valkyries

## What the video shows
A one-tile-wide space chasm runs vertically through the middle, with a Valkyrie on the western deck.

- A mine button (`[I]`) appears on the Valkyrie's command card, and the magazine count at the top drops each time it lays a mine in the air over the chasm. The laid mines hover cloaked.
- `[K]`: When an enemy air formation flies in from the east, the mines fly out on their own, ram it and detonate. With Stasis the formation freezes, with EMP the Scouts lose their shields, and with enemy splash the Wraiths go down. The Valkyrie's magazine is refilled too.
- `[J]`: The warhead cycles through Stasis → EMP → Ensnare → Maelstrom → enemy splash.

## Concepts
```
 ① Borrow button and magazine ── Vulture card + tech use requirement + a real magazine
        │  [I] click → place order
        ▼
 ② Lay over the chasm, hover  ── terrain check off · mine becomes a cloaked flyer · Guard instead of burrowing
        │  when an enemy air unit enters seek range
        ▼
 ③ Ram and detonate           ── attack order = Infested Terran charge → fires cast weapon W6 after closing in
                                 changing only W6's effect gives a different spell warhead
```

### ① Borrow button and magazine — give the Valkyrie the Vulture's mines
→ Concept card: [Command card](concepts/button-set.md) · [Temporary unit type swap](concepts/type-swap.md)

The mine button lights up only when the command card, tech availability and the tech use requirement all agree.
- **Card**: copy the Vulture's 12-byte row in [s_button Offset](reference.md#eud-5187e8) onto the Valkyrie's row. The Vulture card has the mine button in slot 7. Then write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw it right away.
- **Tech**: set that player's Spider Mines (tech 3) cell to `1` in both [SC Technologies Available (0-23)](reference.md#game-dd34) and [SC Technologies Researched (0-23)](reference.md#game-de54).
- **Use requirement**: in the Spider Mines entry of [Tech Use Req Data](reference.md#eud-514a48), `[Vulture, Or, CurrentUnitIs, Hero Vulture]`, replace the final Hero Vulture (`0x0013`) cell with the Valkyrie (`0x003A`). Find its position by scanning the table.
- **Magazine**: the "at least 1 mine left" check at the end of the requirement stays, so a real magazine is needed. The magazine field [Vulture - Spider Mines](reference.md#cunit-c0) is a shared slot whose meaning depends on the unit type; written while the unit is a Valkyrie, it is not read as a mine count. Inside one trigger, switch [Unit Type](reference.md#cunit-64) to Vulture, write it and switch back; the engine then decrements it on every placement and turns the button off at 0.

```eps
function loadSkyMineMagazine(u, count) {
    const origUid = wread(u + 0x64);
    if (origUid != 58) return 0;     // Valkyries only
    wwrite(u + 0x64, 2);             // briefly a Vulture
    bwrite(u + 0xC0, count);         // Vulture - Spider Mines
    wwrite(u + 0x64, origUid);       // restore inside the same trigger
    return 1;
}
```

### ② Lay over the chasm, hover — the mine becomes a cloaked flyer
- The stock place order [Place Spider Mine](reference.md#dat-orders-132) checks through its tech field whether the spot is walkable ground. Setting this order's [Orders.dat - Energy Technology](reference.md#eud-664e00) to `44` (no tech) lets it lay mines over a space chasm. Set its [Orders.dat - Dat Requirement Offset](reference.md#eud-665580) to `173`, the same as the normal attack, so the place command passes validation.
- Add `0x00000004` (flyer) and `0x00400000` (permanent cloak) to the Spider Mine's (13) [Units.dat - Advanced Flags](reference.md#eud-664080), and lift it into the air with [Units.dat - Elevation Level](reference.md#eud-663150) `16` and [Units.dat - Movement Flags](reference.md#eud-660fc8) `0xC5`.
- A mine normally enters the burrow order [Script (Spider Mine)](reference.md#dat-orders-20) as soon as it spawns; left alone, it burrows after about 60 frames, dropping its elevation to 1, and ignores air targets. Setting [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Units.dat - Human Init Action](reference.md#eud-662268) and [Units.dat - Idle Order](reference.md#eud-664898) to [Guard (Normal)](reference.md#dat-orders-2) (`2`) leaves it hovering on guard.

### ③ Ram and detonate — a spell warhead on the Infested Terran charge
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

The check that keeps cloaked units from auto-attacking only looks at Ghost-type units. So a permanently cloaked mine still acquires enemy air units by itself as long as it has an air weapon and a seek range.
- **Acquire**: set the mine's [Units.dat - Air Weapon](reference.md#eud-6616e0) to `6` (the Spider Mines weapon), [Units.dat - Seek Range](reference.md#eud-662db8) and [Units.dat - Sight Range](reference.md#eud-663238) to `6` tiles, and widen weapon 6's [Weapons.dat - Target Flags](reference.md#eud-657998) to `3` (air and ground).
- **Charge**: set the mine's [Units.dat - Attack Unit Order](reference.md#eud-663320) to `134` ([Attack Unit (Infested Terran)](reference.md#dat-orders-134)). This field alone is enough for the mine to seek out and charge enemies on its own. To let a player order the mine to attack directly, replace the Infested Terran (`0x0032`) cell with the Spider Mine (`0x000D`) in the order 134 entry of [Order Req Data](reference.md#eud-514cf8). The mine charges at its own flight speed (16 pixels/frame).
- **Detonate**: once the mine closes in on the target (within a 4-pixel gap), the detonation animation fires the current order's cast weapon. Set order 134's [Orders.dat - Targeting](reference.md#eud-665880) to `6`. Leave [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) of weapon 54 (Infested Terran suicide) at its stock value `60`.
- **Warhead**: changing only weapon 6's [Weapons.dat - Effect](reference.md#eud-6566f8) makes the same mine detonate differently: `12` Stasis, `8` EMP, `10` Ensnare, `22` Maelstrom, `3` enemy splash. It can be changed at any time during the game.

## Caveats
- **The changed tables are shared by every player.** All fields for the Spider Mine, weapon 6 and orders 132/134 are global, so mines laid by Vultures also become cloaked air mines and detonate with the same warhead. The Hero Vulture (Jim Raynor) drops out of the mine button requirement.
- **If the order 134 entry is changed, Infested Terrans can no longer be ordered to charge directly.**
- **Use only the five chosen warheads.** `19`, `20`, `23` and `25` or above crash the game the moment the mine detonates, so `setSkyMineWarhead()` rejects them. Enemy splash (`3`) is explosive 125 damage, so small units (Mutalisk) take half and large units (Wraith) go down in one hit. Maelstrom only affects biological units.
- **Finish the type swap for reading or writing the magazine inside one trigger.** `loadSkyMineMagazine()` returns `0` for anything that is not a Valkyrie.
- Mines vanish the moment they detonate. Being permanently cloaked, they cannot be seen or attacked without a detector.
