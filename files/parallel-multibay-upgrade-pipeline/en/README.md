# Three Engineering Bays Upgrading at Once

## What the video shows
- Act 1 (stock): once Bay 1 starts Infantry Weapons level 1, the same button is missing when Bay 2 is selected.
- Act 2: with no Science Facility at all, the three bays run levels 1, 2 and 3 together, and the Marines' attack readout below rises 6 → 6+1 → 6+2 → 6+3.
- Act 3: destroying Bays 1 and 2 while all three run, the weapons jump straight from 0 to 3 the moment the remaining Bay 3 finishes. Then two bays run and Bay 2 is canceled, and no resources are gained.

## Concepts
```
 ① Release the bit    ── clear the per-player, per-upgrade in-progress bit
        │                → other bays keep the button, and the prerequisite check is skipped at current level 0
        ▼ each time the stock button starts one
 ② Assign target levels ── write Upgrade Level 1, 2, 3 in order to newly started bays
        │
        ▼ each bay counts down its own time and finishes
 ③ Raise to the written level ── the player level jumps straight to the level written on the finished bay
        │
 ④ Economy guards     ── pay the difference up front, settle cancel/destroy refunds, relock after the max level is reserved
```

### ① Release the bit — opens the button and the prerequisite check
→ Concept card: [Command card](concepts/button-set.md)
The upgrade button condition first checks that the player's bit for that upgrade is 0 in [BW Upgrade In Progress](reference.md#game-102f0). This is a fixed table inside the global game structure: 8 bytes per player (`0x58F3E0` + player × 8), one bit per upgrade number. In the stock game, one building starting the upgrade sets this bit and the button disappears from other buildings at once.
- Next it checks prerequisite buildings based on the current upgrade level ([SC Upgrades Researched (0-45)](reference.md#game-e1c0)). With the current level at 0 and only the bit cleared, the branch that checks for a Science Facility, needed for level 2 and up, is skipped.
- So the same upgrade can be started in several buildings in a row through stock button clicks. No upgrade order is injected; only the player's clicks are detected.
- After clearing the bit, write `1` to [Selection Status Refresh Flag](reference.md#eud-59723c) on the owner's screen only, so idle bays light their buttons again right away.

```eps
// Turn on the status refresh flag on the owner's screen only (shared game state is untouched)
function refreshLocalUiForOwner(owner) {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    if (getcurpl() == owner) {
        bwrite(0x59723C, 1);   // global Selection Status Refresh Flag
    }
    setcurpl(cp);
}
```

### ② Assign target levels — a different level per bay
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
Every frame, read each bay's in-progress upgrade field ([Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9), `61` when idle) to find bays the player has just started with the stock button. This is a shared field whose meaning depends on the unit type; on buildings it holds the upgrade number.
- Write the highest level reserved so far + 1 to the new bay's [Building - Upgrade Level](reference.md#cunit-cd). The first bay gets 1, the second 2, the third 3.
- [Building - Upgrade Level](reference.md#cunit-cd) sits right next to [Scarab/Interceptor - In Hangar](reference.md#cunit-cc), so always write it as a single byte (`bwrite`).
- The observer production tab registers and removes entries by each unit's unique 32-bit handle rather than by upgrade number, so all three bays show together and only the finished one is removed.

```eps
// Write a bay's target level as one byte only (leaves the field before it alone)
function writeUpgradeTargetTier(bldg, tier) {
    bwrite(bldg + 0xCD, tier);   // Building - Upgrade Level
}
```

### ③ Raise to the written level — the last bay jumps from 0 to 3
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)
The stock upgrade order ([Is Performing Upgrade](reference.md#dat-orders-76)) counts down [Building - Upgrade/Research Time](reference.md#cunit-c6) separately for each building, and on completion it does not add 1 to the current level; it sets the player's level straight to the value written in that building's [Building - Upgrade Level](reference.md#cunit-cd).
- With three bays running, levels 1, 2 and 3 take effect in turn as each bay finishes.
- Even if Bays 1 and 2 are destroyed midway, the upgrade jumps from 0 to 3 the moment Bay 3, which holds level 3, finishes. The new level applies to real damage too: a Marine shot goes from `6` to `9`.

### ④ Economy guards — block resource duplication and evaporation
The engine's upgrade start deducts only the cost of the level current at start, but the cancel (100%) and destroy (75%) refunds pay back the cost of the level current at the end. The per-level cost is [Upgrades.dat - Mineral Cost Base](reference.md#eud-655740) + level × [Upgrades.dat - Mineral Cost Factor](reference.md#eud-6559c0), and gas is computed the same way from [Upgrades.dat - Gas Cost Base](reference.md#eud-655840) and [Upgrades.dat - Gas Cost Factor](reference.md#eud-6557c0).
- On the tick that writes target level `k`, deduct the difference `(k - 1 - current level) × factor` from [Player Minerals](reference.md#game-00) and [Player Gas](reference.md#game-30) right away. If resources fall short, write the current level to that bay to reject it; the engine cleans up the observer tab on the next tick and refunds it.
- On cancel or destruction, settle the gap between what the engine refunded and what is fair based on the amount actually paid, so the net gain is 0. Running all three Infantry Weapons levels at once costs exactly 525 minerals and 525 gas.
- When an earlier bay finishes, the engine clears the in-progress bit. If every level up to the max is already reserved, set it back to 1 immediately. Otherwise the button reappears, a fourth bay starts, and it evaporates with no refund.
- For pacing, the demo only lowers [Building - Upgrade/Research Time](reference.md#cunit-c6): to 120, 168 and 216 frames in Act 2, and to 110, 150 and 170 and to 48, 220 and 240 frames in Act 3.

## Caveats
- **Respect each field's scope.** Global data tables (Upgrades.dat, [s_button Offset](reference.md#eud-5187e8) and so on) are not changed by a single byte. [BW Upgrade In Progress](reference.md#game-102f0), [Player Minerals](reference.md#game-00) and [Player Gas](reference.md#game-30) are per-player shared state, so write the same values in the same frame on every window. [Selection Status Refresh Flag](reference.md#eud-59723c) (fixed global address `0x59723C`) only refreshes the local status panel, so write `1` on the owner's screen only. This keeps every player and observer window in sync.
- **Only ever shorten the remaining time.** The progress bar computes `stock total time - remaining time` unsigned, so never raise [Building - Upgrade/Research Time](reference.md#cunit-c6) above the stock total time of the current level ([Upgrades.dat - Time Base](reference.md#eud-655b80) + level × [Upgrades.dat - Time Factor](reference.md#eud-655940)).
- **Handing over an upgrading building with `GiveUnits` cancels its upgrade and refunds the cost to the old owner.** The refund is calculated from the level at handover time, so settle the difference with the economy guards. Handing over a building whose upgrade was started by writing order `76` directly crashes the game.
- **Start upgrades only through the stock button.** Never inject the [Is Performing Upgrade](reference.md#dat-orders-76) order directly.
- **Keep the economy guards on.** With the guards off, canceling a high-level reservation multiplies resources, and a bay started after the max level evaporates with no refund.
