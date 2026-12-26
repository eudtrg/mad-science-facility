# A Marine With Its Hit Point Numbers Hidden

## What the video shows
A stock Firebat stands on the left and a Marine with a maximum shield of 10000 on the right.

- `[J]`: Selecting the Firebat shows `50/50` under its wireframe; selecting the Marine keeps its 40 hit points but leaves the number area empty.
- `[K]`: As the Marine takes hits from 40 down to 10 hit points, no blue shield bar or shield absorption appears; only the wireframe color changes green → yellow → red.
- `[L]`: A sandbox opens where you select both units yourself to compare.

## Concepts
```
 UNIx Marine: max shield = 10000      (has shields = 0 as before)
        │ map load
        ▼
 Units.dat - Shield Amount = 10000
        ├─▶ ② Wireframe text    max shield > 9999 → blank the HP/shield text and stop
        │                        (the has-shields check comes after this)
        └─▶ ③ Shield absorption · regen · battery · overhead bar
                                 Units.dat - Has Shields = 0 → skipped right away
```

### ① Map load — the max shield goes in regardless of shields
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

The UMS map loader copies the 16-bit maximum shield of every unit whose use-default flag is `0` from the 4,168-byte `UNIx` section into [Units.dat - Shield Amount](reference.md#eud-660e00), regardless of [Units.dat - Has Shields](reference.md#eud-6647b0). Not a single byte of memory is written during the game.
- Sections inside `UNIx`: use-default flags (228×1) `0x000`, hit points (228×4, 256× fixed point) `0x0E4`, max shield (228×2) `0x474`, armor (228×1) `0x63C`, build time (228×2) `0x720`, minerals (228×2) `0x8E8`, gas (228×2) `0xAB0`, name string (228×2) `0xC78`, weapon base damage (130×2) `0xE40`, weapon upgrade bonus (130×2) `0xF44`.
- For the Marine (0), write `0` at `0x000` and `10000` at `0x474`, and fill the other fields with stock values.

### ② Wireframe text — blanks the text above 9999
To keep numbers longer than four digits from spilling out of their box, the wireframe's HP/shield text drawing first checks whether the max shield exceeds 9999. If it does, it overwrites the HP and shield text with empty strings and returns.
- The has-shields check comes after this branch, so even the shieldless Marine hides its numbers entirely once its max shield is 10000.

```eps
const UNIT_MAX_SHIELD_BASE = 0x660E00; // Units.dat - Shield Amount, 2 bytes per unit
const UNIT_HAS_SHIELD_BASE = 0x6647B0; // Units.dat - Has Shields, 1 byte per unit

function isPhantomShieldUnit(uid) {
    if (uid >= 228) return 0;
    if (bread(UNIT_HAS_SHIELD_BASE + uid) != 0) return 0;          // shieldless unit
    if (wread(UNIT_MAX_SHIELD_BASE + uid * 2) <= 9999) return 0;   // above 9999 hides text
    return 1;
}
```

### ③ Combat and health bar — behaves as shieldless
Shield absorption of combat damage, natural shield regeneration, Shield Battery recharge and the SD/HD overhead health bar all check [Units.dat - Has Shields](reference.md#eud-6647b0) first and skip shieldless units right away.
- Even if the [Shield Points](reference.md#cunit-60) field is filled with the maximum when the unit spawns, shield absorption in combat is always 0.
- There is no blue overhead shield bar, only [HP](reference.md#cunit-08) goes down, and the wireframe's green, yellow and red color changes stay stock.

## Caveats
- **A unit with defaults off takes all its stats from the section.** Setting the use-default flag to `0` in `UNIx` replaces its hit points, armor, build time, resource costs, name string id and linked weapon damage with the values in the section. For the Marine, also write hit points `10240` (40×256), armor `0`, build time `360`, minerals `50`, gas `0`, name `0`, and Gauss Rifle base damage `6` with upgrade bonus `1`, so it fights and trains like stock.
- **Keep the build time of all 228 units at 1 or more.** Set the whole section so no unit with defaults off is left with a build time of 0.
- **How `UNIx` loads depends on the map version.** `VER` 59, 63 and 64 read the older section (`UNIS`) first and overwrite it if a 4,168-byte `UNIx` is present, while `VER` 205 and 206 require `UNIx` to load.
- **It applies per unit type, map-wide.** Every Marine on the map hides its numbers. Other shieldless units left on defaults are unaffected; the control Firebat has an unused stock shield value of 100 (9999 or less), so its numbers still show.
