# Upgrades That Get Cheaper and Faster Each Level

## What the video shows
An Engineering Bay researches Infantry Weapons (up to level 5) and Infantry Armor (up to level 3).

- `[J]`: Infantry Weapons levels 1–4 drop in cost from 500/200 → 400/150 → 300/100 → 200/50, and each level finishes faster.
- `[K]`: canceling Infantry Armor research refunds it in full, and destroying the building mid-research refunds 75%. Level 3 is a free 0/0, and canceling or destroying it adds no resources.
- `[L]`: Infantry Weapons level 5 costs 100/0 and finishes in 2 ticks.

## Concepts
```
 Map file UPGx ── per-level increment fields hold negatives as 16-bit values
   step −100 → 65436 · −50 → 65486 · −30 → 65506 · −25 → 65511
        │ loaded at game start
        ▼
 Upgrades.dat cost and time tables
        │
 ① value = (base + factor × L) & 0xFFFF ── drops by step each time level L rises by 1
        │
        ├─ ② deduction · 100% cancel · 75% destroy · tooltip · progress bar · observer tab ── all the same 16-bit value
        └─ ③ time T → T + 1 real ticks · T must be at least 1 at every level
```

### ① 16-bit negative increments — a fixed drop per level
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)
The engine computes an upgrade's mineral cost, gas cost and research time from the current level `L` with 16-bit multiplication and addition, then returns only the low 16 bits, zero-extended. So putting `(65536 − step) & 0xFFFF` in an increment field makes the value drop by exactly `step` each time `L` rises by 1. For example, `−100` is `65436`, `−50` is `65486`, `−30` is `65506` and `−25` is `65511`.
- In a Brood War UMS map's UPGx (794 bytes), turn off the target upgrade's use-default flag (cells `0`–`60`) by setting it to `0` and fill in its six 2-byte fields. On load they become [Upgrades.dat - Mineral Cost Base](reference.md#eud-655740) / [Upgrades.dat - Mineral Cost Factor](reference.md#eud-6559c0), [Upgrades.dat - Gas Cost Base](reference.md#eud-655840) / [Upgrades.dat - Gas Cost Factor](reference.md#eud-6557c0) and [Upgrades.dat - Time Base](reference.md#eud-655b80) / [Upgrades.dat - Time Factor](reference.md#eud-655940).
- Inside UPGx, the six fields start at positions `62`, `184`, `306`, `428`, `550` and `672`, with 2 bytes per upgrade ID.
- Setting the maximum level in PUPx (2318 bytes) fills [SC Upgrades Available (0-45)](reference.md#game-df98). The current level is in [SC Upgrades Researched (0-45)](reference.md#game-e1c0).

```eps
// Same 16-bit math as the engine: an increment of 65536 − step drops by step per level
function calcModular16(baseVal, factorU16, level) {
    return (baseVal + factorU16 * level) & 0xFFFF;
}
// Refund when the building is destroyed mid-research: (cost × 3) >> 2
function calcDestroyRefund75(cost16) {
    return ((cost16 & 0xFFFF) * 3) / 4;
}
```

### ② Deduction, refunds and display — all use the same value
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)
Resource deduction ([Player Minerals](reference.md#game-00), [Player Gas](reference.md#game-30)), the full refund on cancel, the 75% refund when the building is destroyed mid-research (`(cost × 3) >> 2`), the button tooltip, the progress bar and the observer production tab all use the same 16-bit result. What the tooltip shows is exactly what gets deducted.
- When a level costs `0`, deduction, cancel refund and destroy refund all come out to `0`, so there is no hole for multiplying resources.
- Destroying the building while the demo's Infantry Armor level 2 (50/25) is in progress refunds `37`/`18`.

### ③ Research time — a setting of T takes T + 1 real ticks
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
Each tick, upgrade processing reads [Building - Upgrade/Research Time](reference.md#cunit-c6), subtracts 1, and simply returns if the value before subtracting was not 0. With `time = 1`, the first tick goes `1 → 0` and the next tick sees `0` and finishes, taking exactly 2 ticks. In general, a time setting of `T` finishes in `T + 1` real ticks.
- Which upgrade a building is working on shows in [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9). On buildings this field holds the upgrade ID in progress, and `61` means nothing is being researched. While researching, the building's order is [Is Performing Upgrade](reference.md#dat-orders-76).
- Demo values: Infantry Weapons `500/200/121 ticks → 400/150/91 → 300/100/61 → 200/50/31 → 100/0/1`, Infantry Armor `100/50/100 ticks → 50/25/70 → 0/0/40`.

## Caveats
- **Keep research time at 1 or more at every reachable level.** If `(timeBase + timeFactor × L) & 0xFFFF` hits `0` at any level, selecting the researching building makes the progress bar divide by the total research time, a divide-by-zero exception crashes the game on the spot, and the observer production tab records 0. Keep `timeBase ≥ 1 + (max level − 1) × timeStep`.
- **Do not let the total drop exceed the base.** If it does, the 16-bit math sends values below `0` up to around `65535`. Check `mineralBase ≥ (max level − 1) × minStep` and `gasBase ≥ (max level − 1) × gasStep` together at build time.
- **Do not change the upgrade level during research.** The progress bar subtracts the remaining timer from the current level's total time as unsigned values. If the level is changed from outside during research (Out Hangar Count not `61`) and the new total time ends up smaller than the remaining time, the unsigned subtraction underflows. Reset or change levels only when nothing is being researched (`61`).
- **How UPGx and PUPx are read depends on the map version.** VER `59`/`63`/`64` read UPGS and UPGR first and overwrite them with UPGx and PUPx if present; VER `205`/`206` require both sections to load. Melee mode ignores them.
- **Stock requirements still apply.** Terran Infantry Weapons (`7`) and Armor (`0`) need a Science Facility (`116`) from level 2. The demo places one P1-owned Science Facility to open levels 1–5 without extra triggers.
