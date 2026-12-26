# One-Shield Overkill Block and 20× Bare-Health Damage

## What the video shows
- Scene 1: The 0-shield Zealot on the left is the baseline target and dies to one 500-damage shell at the stock 1× multiplier. The 1-shield Zealot on the right takes three 500-damage Siege Tank shells in a row at a 0 multiplier and stays at 100 health. The on-screen text shows the multiplier, shields, hit count and remaining health.
- Scene 2: A 10-damage Marine fires. The Zealot on the left, which still has shields, loses no health; the 0-shield Zealot on the right loses 180 per shot and dies in three.

## Concepts
```
 Weapon hit
   │  invincibility · hallucination 2× · splash divisor · Acid Spores · Defensive Matrix
   ▼
 ① Shields first     ── with 1.0+ shields, shields are cut by the pre-multiplier damage and the absorbed amount is noted
   ▼
 ② Remaining damage  ── (remaining − armor) × multiplier ÷ 256 → health damage
   ▼
 ③ Minimum damage    ── the 0.5 floor applies only when nothing was absorbed
```

### ① Shields first — cut by damage before the multiplier
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

The shared damage handler goes through invincibility, the hallucination 2×, the splash divisor (1, 2, 4), Acid Spores and Defensive Matrix, then enters the shield step. If the target's type has [Units.dat - Has Shields](reference.md#eud-6647b0) on and [Shield Points](reference.md#cunit-60) is at least `256` (1.0), the shields are cut first by the damage before any multiplier (minus the shield upgrade unless it ignores armor), and the amount actually absorbed is recorded.

### ② Multiplier on the remainder only — one cell of the table
Only the damage that got through the shields has armor ([Units.dat - Armor](reference.md#eud-65fec8) plus armor upgrades) subtracted, is multiplied by the (damage type, size) cell of [Damage type/factor multipliers vs unit size](reference.md#eud-515b84), and is shifted right 8 bits to give health damage.
- Inside this global table, a cell is at `0x515B88 + (dt × 5 + sz) × 4`, and `256` means 1.0×. Only the 20 cells with damage type `dt = 0..4` and size `sz = 0..3` are usable.
- Explosive × small is the fixed cell `0x515BA0` in the table (stock `128`), and normal × small is `0x515BC8` (stock `256`).
- The table and shields are synced state every client computes the same way, so multiplayer games do not desync.

```eps
function setDamageFactor(dt, sz, factor) {
    if (dt > 4 || sz > 3 || factor > 65535) return 0;   // only the 20 valid cells
    dwwrite(0x515B88 + (dt * 5 + sz) * 4, factor);       // 256 = 1.0×
    return 1;
}

setDamageFactor(1, 1, 0);      // explosive × small: one shield point blocks overkill
setDamageFactor(3, 1, 5120);   // normal × small: 20× on bare health only
```

### ③ Minimum-damage floor — skipped if shields absorbed anything
Finally, if the shield absorption is non-zero, the minimum `0.5` (`128`) damage floor is skipped. This order creates the asymmetry.
- Multiplier `0`: for a target with 1.0+ shields, the remaining overkill becomes 0 and the floor is skipped too, so health loss is exactly 0. Below 1.0 shields, absorption is 0, the floor applies, and each hit deals 0.5.
- Shields regenerate by `7` (in 1/256 units) in [Shield Points](reference.md#cunit-60) every frame, so even when depleted, a 1.0 shield gate comes back every 37 frames.
- Multiplier `5120` (20×): shields wear down by the raw damage at 1×, and only bare health with no shields left takes `(remaining − armor) × 20`.
- Ranged, splash, melee, Feedback and Irradiate all go through this path.

## Caveats
- **The multiplier table is shared by the whole map.** With explosive × small at `0`, not just Siege Tanks but every explosive weapon on the map, such as Dragoons, Vulture mines and Goliath anti-air, deals 0 (0.5 without shields) to small units' health. With normal × small at `5120`, Zealots and Zerglings deal 20× to small bare health too, not just Marines. Restore the stock multipliers when done, or confine the change to a rarely used damage type such as ignore-armor (`dt = 4`) paired with a dedicated size.
- **Never read or write outside the 20 valid cells.** `sz = 4` (indexes 4, 9, 14, 19) holds the next row's number, and from index 24 (global fixed address `0x515BE8`) on lies neighboring command card data outside the table.
- **Keep the multiplication within 32 bits.** The shift is unsigned, so it never crashes on negatives, but when `remaining damage × multiplier ≥ 16777216` it wraps to the low 32 bits and damage drops sharply or becomes 0. Keep `remaining damage × multiplier ≤ 8388607` (remaining damage of 1638 or less at 20×).
- **Do not turn shields on for units without a shield-hit graphic.** Map Revealers, doors, traps and Start Locations have none. Terran and Zerg units and buildings can use shields with [Units.dat - Has Shields](reference.md#eud-6647b0) turned on.
- **0.5 still gets through when Defensive Matrix absorbs all the damage.** It comes off shields if shields are 1 or more, and off health if shields are below 1 or the weapon ignores armor (`dt = 4`).
