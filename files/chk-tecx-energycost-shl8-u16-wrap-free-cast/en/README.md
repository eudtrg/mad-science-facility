# Spell Energy Cheaper Than Its Tooltip

## What the video shows
- `[J]`: The High Templar's Psionic Storm tooltip shows `Energy: 256`. A High Templar with 0 energy casts Storm three times in a row and stays at 0 energy.
- `[K]`: The Battlecruiser's Yamato Gun tooltip shows `Energy: 281`. A Battlecruiser with 50 energy fires twice (50 → 25 → 0), and the third shot is blocked for lack of energy.
- `[L]`: A sandbox opens where you select and use both units yourself.

## Concepts
```
 TECx energy cost (16-bit)      256 = 0x0100        281 = 0x0119
        │ copied as is at map load
        ▼
 Techdata.dat - Energy Cost
        ├─▶ ② Tooltip         full 16 bits → "Energy: 256"    "Energy: 281"
        └─▶ ③ Cast and spend  (cost << 8) & 0xFFFF → 0x0000      0x1900
                                                    = 0 energy    = 25 energy
```

### ① Map load — the TECx value goes into the table as is
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

The UMS map loader copies the 16-bit energy cost (0 to 65535) of every tech whose use-default flag is `0` from the 396-byte `TECx` section into [Techdata.dat - Energy Cost](reference.md#eud-656380) without loss. Not a single byte of memory is written during the game.
- Sections inside `TECx`: use-default flags (44×1) `0x000`, minerals (44×2) `0x02C`, gas (44×2) `0x084`, research time (44×2) `0x0DC`, energy cost (44×2) `0x134`.
- For tech `t`, write `0` at `0x000 + t` and the cost at `0x134 + 2t`. Psionic Storm (19) gets `256` and Yamato Gun (8) gets `281` (256 + 25).

### ② Tooltip — shows the raw 16-bit value
The command card tooltip widens this 16-bit value and prints it as is. So 256 and 281, beyond the usual maximum energy (200 to 250), still show up in the tooltip.

### ③ Cast and spend — the upper 8 bits are cut off
The cast command check, order execution, AI cast decisions and energy spending all shift the cost left by 8 bits within 16 bits (`(cost << 8) & 0xFFFF`) to turn it into 1/256 fixed point.
- The upper 8 bits fall off, so the real requirement and deduction become `(cost & 0xFF) × 256`.
- `256` deducts nothing. A unit with 0 energy can keep casting, and its [Energy](reference.md#cunit-a2) field never goes below 0 and wraps to 65535.
- `281` deducts exactly 25 energy per cast and blocks the cast when less than 25 remains.

```eps
const TECH_ENERGY_BASE = 0x656380; // Techdata.dat - Energy Cost, 2 bytes per tech

function readTechEnergyRaw(techId) {     // value shown in the tooltip
    if (techId >= 44) return 0;
    return wread(TECH_ENERGY_BASE + techId * 2);
}

function calcEffectiveEnergy(rawEnergy) { // energy actually spent
    return rawEnergy & 0xFF;
}
```

### ④ Usable from the first frame — PTEx splits research state
Write per-player availability and research into the 1,672-byte `PTEx` section. Its sections are per-player available (12×44) `0`, per-player researched (12×44) `528`, global available `1056`, global researched `1100` and per-player use-default flags (12×44) `1144`.
- For tech `t` of human player `p`, writing `0` at `1144 + 44p + t` and `1` at `44p + t` and `528 + 44p + t` makes [Use Ability (Psionic Storm)](reference.md#dat-orders-142) and [Use Ability (Yamato Gun)](reference.md#dat-orders-113) usable from the first frame. During the game it shows as researched in [SC Technologies Researched (0-23)](reference.md#game-de54).
- For computer player slots, set both availability and research of the same tech to `0`.

## Caveats
- **A research time of 0 crashes the game.** If a tech with its default turned off in `TECx` has a research time of `0`, the research progress UI divides by zero and crashes. Set the research time of all 44 techs, not just the edited ones, to 1 or more.
- **The AI uses the same cut value.** The computer's cast path shares the same 8-bit shift. If a tech that costs nothing is open to a computer player, its units spam it at 0 energy too, so block that tech for computer slots in `PTEx` with available `0` and researched `0`.
- **How `TECx` and `PTEx` load depends on the map version.** `VER` 59, 63 and 64 read the older sections (`TECS`, `PTEC`) first and overwrite them if `TECx` (396B) and `PTEx` (1672B) are present, while `VER` 205 and 206 require these sections to load.
- **It applies per tech, map-wide.** The energy cost table is shared by all players, so every unit using that tech gets the same tooltip and the same real cost.
