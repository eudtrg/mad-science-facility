# Per-Unit Custom Armor Upgrades

## What the video shows
The center P1 Marine gets a new armor upgrade (Chitinous icon), and Dragoons with 30 damage fire at once at a Firebat on the left, the center P1 Marine and a P2 Marine on the right.

- Selecting the center Marine shows the new icon, name and level number in the status panel. At level 25 the Firebat loses 29, the center P1 Marine 5 and the P2 Marine 30.
- Raising the level to 100 or 255, the center Marine loses only 0.5 per hit. Swapping the icon for another picture while it stays selected changes it right away.
- Setting the level back to 0, the center Marine loses 30 per hit again.

## Concepts
```
 Units.dat - Armor Upgrade = u (126-155, out-of-range ID)
        │
        ├─▶ ① Armor level   reads 1 byte of the BW upgrade table at 15 × p + (u − 46)
        │                   → combat reduction (base armor + level, up to 510) · panel level number
        │
        └─▶ ② Icon / name   indexed 2 bytes at a time with no bounds check
                            → lands exactly on the Race and Brood War Flag fields nobody reads in game
        │
 ③ Usable ID bands ── avoid real players' cells, neutral upgrade 60 and the in-progress table
```

### ① Armor level — an out-of-range ID reads an unused upgrade cell
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

The Brood War upgrade level lookup does not check the upgrade ID's upper bound (`< 61`). For player `p` and ID `u`, it reads one unsigned byte at `15 × p + (u − 46)` in the [BW Upgrades Researched (46-60)](reference.md#game-1023c) table. That value feeds straight into combat damage reduction (base armor + level, up to 255 + 255 = 510) and the status panel's level number (`0-255`).
- Set a unit type's [Units.dat - Armor Upgrade](reference.md#eud-6635d0) to one of `126-155` and that unit reads an unused player cell as its armor level. The seven stock armor upgrades and their research levels stay as they are.
- After writing a level, writing `1` to [Selection Status Refresh Flag](reference.md#eud-59723c) redraws the selected unit's icon, level and tooltip right away.

```eps
function setCustomArmorLv(p, u, lv) {
    if (p >= MAX_PLAYERS) return 0;                 // p = 0..5
    if (u < OOB_MIN || u > OOB_MAX) return 0;       // u = 126..155
    if (15 * p + u > MAX_SLOT_OFF) return 0;        // 15p + u <= 224
    if (lv > 255) return 0;
    bwrite(BW_UPG_BASE + 15 * p + u, lv);
    bwrite(UI_REFRESH_ADDR, 1);                     // Selection Status Refresh Flag
    return 1;
}
```

### ② Icon and name — write them first into two fields nothing reads
The status panel's armor icon lookup and the hover name lookup also index 2 bytes at a time with no upper bound on the upgrade ID. In the 32-bit client's memory layout, those two lookups for `u = 126-155` (30 IDs, 60 bytes) land exactly inside [Upgrades.dat - Race](reference.md#eud-655bfc) (61 bytes) and [Upgrades.dat - Brood War Flag](reference.md#eud-655b3c) (61 bytes). The engine never reads either field during a game.
- So write an icon ID (`0-389`) at offset `2 × (u − 126)` in [Upgrades.dat - Race](reference.md#eud-655bfc), and a name string ID (`1-1539`) at the same offset in [Upgrades.dat - Brood War Flag](reference.md#eud-655b3c), and they show up in the status panel.
- The status panel's icon renderer does not check the icon ID's upper bound and reads `ID × 16` directly. Reading the stock Race field's byte pairs as is (for example `514` at `u = 145`, `771` at `u = 155`) crashes on the spot. Write a valid icon before changing [Units.dat - Armor Upgrade](reference.md#eud-6635d0).
- The name lookup checks a `< 1539` bound internally, so any ID within it shows the armor name you want.

```eps
function initCustomArmor(uid, u, iconId, lblId) {
    if (uid >= 228) return 0;
    if (u < OOB_MIN || u > OOB_MAX) return 0;
    if (iconId > MAX_ICON_ID) return 0;                          // 0..389
    if (lblId < MIN_LABEL_ID || lblId > MAX_LABEL_ID) return 0;  // 1..1539
    const off = (u - OOB_MIN) * 2;
    wwrite(UPG_RACE_ADDR + off, iconId);   // icon first, into Upgrades.dat - Race
    wwrite(UPG_BW_ADDR + off, lblId);      // name into Upgrades.dat - Brood War Flag
    bwrite(UNIT_ARMOR_UPG_ADDR + uid, u);  // then link Units.dat - Armor Upgrade
    bwrite(UI_REFRESH_ADDR, 1);
    return 1;
}
```

### ③ Usable ID bands — they depend on the player count
To avoid the Brood War upgrade cells of real players `P1-PN` with a one-byte ID, you need `46 + 15N ≤ u ≤ 240 − 15N`. Also, `15 × p + u` of 225 is the neutral player's upgrade 60 cell, and 226 on is the [BW Upgrade In Progress](reference.md#game-102f0) table, so keep `15 × p + u ≤ 224`.
- 6-player maps: `u = 136-149` (14 upgrades). `p` is limited to `0-5` by the six-player cap.
- 5 players or fewer: `u = 126-140` (15 upgrades, neutral cells untouched).
- 1-player maps: `u = 126-155` (30 upgrades).

## Caveats
- **It relies on the 32-bit memory layout.** The combat armor side lives inside one structure and is the same everywhere, but the status panel icon and name landing on unused fields depends on how the 32-bit client's global arrays sit next to each other. If alignment padding or layout order differs in the 64-bit client, the icon lookup can read the wrong value and crash that client alone. Do not use it in mixed 32-bit and 64-bit setups until you have tested it yourself.
- **Icon first, link second.** [Units.dat - Armor Upgrade](reference.md#eud-6635d0) applies to that whole unit type (all players). Always write [Upgrades.dat - Race](reference.md#eud-655bfc) (`0-389`) and [Upgrades.dat - Brood War Flag](reference.md#eud-655b3c) (`1-1539`) before linking. Icons 390 and up crash, and `u = 156` and up runs past the array's end padding, so block them.
- **Keep `15 × p + u` at 224 or less.** 225 is neutral's upgrade 60 cell and 226 on is the in-progress table. For example, with `p = 5`, use `u` up to 149 only.
- **Ultralisks and Torrasque stop at 253.** In Brood War mode ([Is Expansion](reference.md#game-10350) not 0), the stock Ultralisk (`39`) with upgrade 52 (Chitinous Plating) researched, and the Torrasque (`48`) by default, get `+2` added to their armor bonus in 8 bits. Levels of 254 or more wrap to `0` or `1`, so cap them at 253.
