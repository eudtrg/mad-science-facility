# Per-Weapon Custom Attack Upgrades

## What the video shows
A Ghost on the left (stock infantry weapons upgrade), a Marine in the center (new upgrade 166) and a Hydralisk on the right (new upgrade 167) fire at enemy Vultures below. All three weapons are set to 6 base damage and +1 per level.

- Raising the center Marine's level takes its shot from 6 to 16 to 31 damage, and the selected Marine's weapon level number in the status panel follows.
- The right Hydralisk goes up to 21 only when its own slot rises, and the left Ghost stays at 6 throughout.

## Concepts
```
 Weapons.dat - Upgrade = u (166-180, out-of-range ID)
        │
        ▼ upgrade level lookup
 ① u < 46  → SC upgrade table
    u ≥ 46 → 1 byte at 15 × p + (u − 46) in the BW upgrade table, no bounds check
              p = 0-3, u = 166-180 → map one-to-one onto 60 unused bytes of P9-P12 cells
        │
        ▼ four places use this value (none look at upgrades.dat)
 ② bullet hit damage · melee/instant damage · status panel weapon tooltip · status panel level number
        │
 ③ shared cells the engine never overwrites → synced if every client writes in the same frame
```

### ① Out-of-range ID — reads unused P9-P12 cells as the level
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

The upgrade level lookup reads [SC Upgrades Researched (0-45)](reference.md#game-e1c0) for IDs below `46`. For `46` and up, it checks neither the upper bound (`< 61`) nor expansion mode and simply returns one byte at `15 × p + (u − 46)` in [BW Upgrades Researched (46-60)](reference.md#game-1023c).
- With a 15-byte stride per player, giving `p = 0-3` (four players or fewer) the IDs `u = 166-180` (15 upgrades) places them one-to-one, with no overlap, in the 60 unused bytes of the P9-P12 cells right after the stock Brood War upgrade cells of P1-P8 (fixed global addresses `0x58F3A4`-`0x58F3DF`).
- Set a weapon's [Weapons.dat - Upgrade](reference.md#eud-6571d0) to such an ID and write `0-255` into the player's cell, and that weapon alone has its own level. Damage is base damage + [Weapons.dat - Upgrade Bonus](reference.md#eud-657678) × level.

```eps
function bindWeaponUpgrade(weaponId, upgSlot) {
    if (weaponId >= MAX_WEAPONS) return 0;
    if (upgSlot < OOB_MIN || upgSlot > OOB_MAX) return 0;   // 166..180
    bwrite(WEAP_UPG_ADDR + weaponId, upgSlot);              // Weapons.dat - Upgrade
    bwrite(UI_REFRESH, 1);
    return 1;
}

function setWeaponUpgradeLv(player, upgSlot, lv) {
    if (player >= MAX_PLAYERS) return 0;                    // p = 0..3
    if (upgSlot < OOB_MIN || upgSlot > OOB_MAX) return 0;
    if (lv > 255) return 0;
    bwrite(0x58F32C + 15 * player + (upgSlot - 46), lv);    // BW_UPG_BASE (0x58F2FE) + 15*p + u
    bwrite(UI_REFRESH, 1);                                  // Selection Status Refresh Flag
    return 1;
}
```

### ② Four readers that never touch upgrades.dat — no extra tables to line up
[Weapons.dat - Upgrade](reference.md#eud-6571d0) is read in four places: bullet hit damage, melee/instant damage, the status panel weapon tooltip and the status panel weapon level number. All four pass the ID only to the level lookup and never index `upgrades.dat`.
- The weapon name comes from [Weapons.dat - Label](reference.md#eud-6572e0) and the icon from [Weapons.dat - Icon](reference.md#eud-656780), both looked up by weapon ID, and the level number prints 0-255 as is.
- So unlike armor upgrades ([Units.dat - Armor Upgrade](reference.md#eud-6635d0)), there is no other table to prepare and no risk of a crash from an icon outside the icon sheet.

### ③ Shared cells nothing overwrites — synced when written in the same frame
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The engine does not overwrite the P9-P12 Brood War upgrade cells during normal play. [Weapons.dat - Upgrade](reference.md#eud-6571d0) and the level cells are both synced state shared by every client, so if all clients write them in the same frame, combat damage and levels match everywhere. Only writing [Selection Status Refresh Flag](reference.md#eud-59723c) is local, redrawing that client's selection panel.

## Caveats
- **Use it only for P1-P4 weapons on maps with four players or fewer.** [Weapons.dat - Upgrade](reference.md#eud-6571d0) applies to that whole weapon type. For `u = 166-180`, `p ≥ 4` (P5-P8) overlaps the [BW Upgrade In Progress](reference.md#game-102f0) bit table directly. Writing there breaks normal upgrade state, and when P5-P8 units fire that weapon they misread research-in-progress bits as attack levels.
- **P4's last cell is shared with neutral's upgrade 60.** The cell for `p = 3`, `u = 180` overlaps the neutral player's (`p = 11`) upgrade `60` (none) cell. If neutral units on your map use a weapon with [Weapons.dat - Upgrade](reference.md#eud-6571d0) `60` and [Weapons.dat - Upgrade Bonus](reference.md#eud-657678) above 0, limit P4 to `u = 166-179` (14 upgrades).
- **Keep upgrade bonus × level × hits at 32767 or less.** Bullet damage computes `bonus × level` in 32 bits (except nuclear explosion `5`), but melee damage truncates to the low 16 bits unsigned and the weapon tooltip prints the bonus as a signed 16-bit value. Combat damage and the tooltip agree only within this range.
- **A tooltip under a resting cursor updates late.** The refresh flag redraws the selected unit's level number at once, but a tooltip already open with the cursor sitting on the icon shows the new level only after the cursor leaves the icon and comes back.
