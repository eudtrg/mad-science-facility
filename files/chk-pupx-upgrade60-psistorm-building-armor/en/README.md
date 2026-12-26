# Psionic Storm and Building Armor Boosted by a Hidden Upgrade

## What the video shows
- Act 1: three High Templars each cast Psionic Storm on a Battlecruiser (500 HP). The top one at level 0 survives with 388 HP, the middle one at level 50 dies as the storm ends, and the bottom one at level 255 blows up on the second hit.
- Act 2: identical squads of 6 Marines fire at a Command Center on the left (armor 1) and one on the right (armor 51). While the left one loses 310, the right one loses only 31.
- Act 3: cast storms yourself with level-50 High Templars and select the boosted Bunker. The High Templar shows an armor icon, while the Bunker's status panel shows no armor icon.

## Concepts
```
 Map file PUPx ── per-player start and max level L in upgrade slot 60
        │ copied as-is at map load
        ▼
 Slot 60 of the extended upgrade table (1 byte per player)
        │
        ├─▶ ② the upgrade Psionic Storm and SCV weapons read = 60 → Storm 14 + L per tick, SCV 5 + L
        └─▶ ③ the upgrade read by 135 unit types (95 buildings) without their own armor upgrade = 60 → armor + L
 Map file PTEx ── also store Psionic Storm as researched and it can be cast from the first frame
```

### ① Filling the hidden slot — slot 60 in PUPx
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

Map editors only show upgrades 0–59, but the `PUPx` chunk (2318 bytes) has 61 slots per player. The loader copies the last one, [Unknown Upgrade60](reference.md#dat-upgrades-60), into the last cell of the extended upgrade tables: start level [BW Upgrades Researched (46-60)](reference.md#game-1023c) and max level [BW Upgrades Available (46-60)](reference.md#game-10188).
- Sections inside `PUPx`: per-player max level (12×61) at `0`, per-player start level (12×61) at `732`, global max at `1464`, global start at `1525`, per-player use-default flags (12×61) at `1586`.
- For player `p`, slot 60: write `0` to `1586 + 61p + 60` (use-default off), the max level `L` to `61p + 60`, and the start level `L` (0–255) to `732 + 61p + 60`. Also set slot 60 of the global max and start to `0`.
- At run time, level 60 is the 15th byte of each player's 15-byte row in the table. The P1 cell is the fixed entry `0x58F33A` in that global table, and each player is 15 bytes further on.

```eps
const BW_UPG_LVL_BASE = 0x58F32C; // extended upgrades (46-60) current level, 15B x 12P
const UPG_60_SLOT = 14;           // 60 - 46

function readUpgrade60Level(player) {
    if (player >= 12) return 0;
    return bread(BW_UPG_LVL_BASE + player * 15 + UPG_60_SLOT);
}
```

### ② Storm damage — the weapon reads upgrade 60
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

The [Psi Storm](reference.md#dat-weapons-84) weapon's [Weapons.dat - Upgrade](reference.md#eud-6571d0) points to 60 and its [Weapons.dat - Upgrade Bonus](reference.md#eud-657678) is 1. So if the caster's owner has level `L` in slot 60, each tick deals `14 + L`.
- One storm is 8 ticks, so the total ranges from `112` (L=0) to `2152` (L=255).
- A 500 HP Battlecruiser dies to 512 over 8 ticks at L=50 (64 per tick), and to 538 over 2 ticks at L=255 (269 per tick). At L=0 it takes only 112 and keeps 388.
- Psionic Storm research goes into `PTEx` (1672 bytes). Its sections are per-player available (12×44) at `0`, per-player researched (12×44) at `528`, global available at `1056`, global researched at `1100` and per-player use-default flags (12×44) at `1144`. For tech 19, write `0` to `1144 + 44p + 19` and `1` to `44p + 19` and `528 + 44p + 19`. [Use Ability (Psionic Storm)](reference.md#dat-orders-142) is then usable from the first frame, and at run time it shows as researched in [SC Technologies Researched (0-23)](reference.md#game-de54).

### ③ Building armor — the empty armor upgrade slot is 60
The 135 unit types without their own armor upgrade (including 95 buildings) all have [Units.dat - Armor Upgrade](reference.md#eud-6635d0) set to 60. If the unit's owner has level `L` in slot 60, its armor becomes [Units.dat - Armor](reference.md#eud-65fec8) `+ L`.
- A Command Center with stock armor 1 has armor 51 at L=50.
- A Marine shot (6) deals 5 against armor 1, but only the minimum 0.5 against armor 51. That is a tenfold difference.

## Caveats
- **How `PUPx` and `PTEx` are loaded depends on map revision.** Maps with `VER` 59, 63 or 64 read the classic sections first and apply `PUPx` and `PTEx` on top if present; maps with `VER` 205 or 206 require these sections.
- **Storm, armor and SCV attack share one level.** A player's slot 60 level changes that player's Psionic Storm damage, the armor of all 135 unit types and SCV attack damage (1 per level) at once. To raise only one of them, put the roles in different player slots.
- **No armor icon appears on the status panel.** Upgrade 60 has name and icon index 0, and buildings whose armor upgrade is 60 have no armor icon on the status panel.
- **The Psionic Storm weapon itself is not changed.** It keeps stock damage 14 and upgrade bonus 1, so changing weapon 84's upgrade slot or bonus elsewhere changes the math.
