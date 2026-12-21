# Donut Splash That Kills Only the Outer Ring

## What the video shows
- Siege Tank shells land on both sides at once. With the stock multiplier on the left, all 4 center and middle-ring units die and the 5 outer-ring units live. With the donut multiplier on the right it is the exact opposite: the 4 center units live and only the 5 outer-ring units all die.
- Marines fire at 4 targets on each side. On the left (armor threshold, armor 7, 6, 5, 4), armor 7 and 6 survive and 5 and 4 die instantly. On the right (even/odd rule, armor 2, 3, 4, 5), armor 2 and 4 survive and 3 and 5 die instantly.

## Concepts
```
 Hit damage (×256 fixed point, splash rings ÷1, 2, 4)
        │  residual EBX after shields and armor
        ▼
 ① Multiply   ── (EBX × DF) mod 2^32 >> 8   → result is always 0 to 0x00FFFFFF
        │
        ├─ ② DF = 0x01000000 ── keeps only the low 8 bits (fraction)  → only rings with a fraction die
        ├─ ③ DF = 0x00800000 ── keeps only whole-HP parity            → only odd residuals die
        └─ ④ DF = 0xFFFFFFFF ── 0 stays 0, anything above is near max → armor pierce kills
```

### ① Multiply — wraps at 32 bits and never goes negative
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

HP damage takes the 256× fixed-point damage divided by `1`, `2` or `4` for the inner, middle and outer splash rings, subtracts shields and armor to get the residual (EBX), and multiplies it by the multiplier DF from [Damage type/factor multipliers vs unit size](reference.md#eud-515b84). The product keeps only the low 32 bits (`(EBX × DF) mod 2^32`) and is immediately shifted right unsigned by `>> 8`.
- So whatever 32-bit value is used as the multiplier, the result is always a non-negative number from `0` to `0x00FFFFFF` (about 65,535.996 HP). No negative damage, so no HP underflow crash.
- Multiplier cells sit at the fixed global address `0x515B88 + (dt × 5 + sz) × 4` (not a unit field). `dt` is [Weapons.dat - Damage Type](reference.md#eud-657258) `0-4`, `sz` is the target's [Units.dat - Size Class](reference.md#eud-662180) `0-3`, and `256` means 1.0×.

```eps
function setDamageFactorRaw(dt, sz, factor) {
    if (isValidDamageFactorPair(dt, sz) == 0) return 0;   // dt 0..4, sz 0..3 only
    const idx = dt * DF_STRIDE + sz;                      // DF_STRIDE = 5
    const addr = DF_TABLE + idx * 4;                      // DF_TABLE = 0x515B88
    if (bakSaved[idx] == 0) {
        bakFactor[idx] = dwread(addr);                    // save the original on first change
        bakSaved[idx] = 1;
    }
    dwwrite(addr, factor);
    return 1;
}
```

### ② Fraction donut — `0x01000000` blows up only the outer ring
With `DF = 0x01000000` (2^24), `((EBX × 2^24) mod 2^32) >> 8 = (EBX & 0xFF) << 16`, which amplifies only the low 8 bits of the damage, that is, the fraction.
- The stock Siege Tank weapon (`27`, damage 70) and Duke turret weapon (`28`, damage 150) have `damage mod 4 = 2`. The inner (70.0, 150.0) and middle rings (35.0, 75.0) have a fraction of `0x00`, wrap to `0` and deal only the 0.5 minimum.
- Only the outer ring (17.5, 37.5) keeps the fraction `0x80` and dies to `0x00800000` (32,768 HP) damage. The weapon's damage and type are not touched.
- Whole-number armor and Acid Spores (`<< 8`) do not change the low 8 bits, so the ring pattern holds while armor is within `0` to `damage/4`.
- Writing it to the explosive vs medium cell (`dt 1`, `sz 2`, stock `192`) applies this rule to medium targets.

### ③ Even/odd rule and isolated donut — `0x00800000` blows up only odd values
With `DF = 0x00800000` (2^23), `((EBX × 2^23) mod 2^32) >> 8 = (EBX & 0x1FF) << 15`. If the whole residual damage `N = max(0, damage − armor)` is even, it wraps to `0` and deals 0.5; if odd, it deals 32,768 HP and kills.
- In the normal vs small cell (`dt 3`, `sz 1`), a Marine with damage 6 spares targets with armor 2 and 4 (residual 4 and 2) and kills those with armor 3 and 5 (residual 3 and 1).
- Paired with ignore-armor (`dt 4`) and a weapon whose damage is `4 × (2k + 1)`, it becomes an isolated donut where only the outer ring dies regardless of armor.

### ④ Armor threshold — `0xFFFFFFFF` kills on any pierce
With `DF = 0xFFFFFFFF` (−1), when `EBX = 0` after armor (damage ≤ armor, armor 1 or more), `0 × (−1) = 0` and only 0.5 goes in. The moment it pierces by even 1 HP and `EBX ≥ 0x100`, it becomes `(2^32 − EBX) >> 8` (about 65,535.99 HP) and kills instantly.
- In the normal vs medium cell (`dt 3`, `sz 2`), a Marine with damage 6 cannot pierce targets with armor 7 and 6, and kills those with armor 5 and 4 instantly.

## Caveats
- **The multiplier table is shared by the whole map.** Changing one cell instantly affects every combination of that damage type's weapons and that size's units for all players. Setting explosive vs medium to `0x01000000` changes medium damage not only for the Siege Tank but for every explosive weapon, including the Dragoon (damage 20, a multiple of 4, neutralized to 0.5) and Vulture mines. Normal vs small and medium hits every normal weapon, Zealots and Zerglings as well as Marines; ignore-armor vs medium is shared with Irradiate, Psionic Storm, Plague, Ensnare and Feedback. Restore the original multipliers after the fight, or apply the rule only to a size class you keep free for it.
- **Stay inside the table.** The table is five records with a stride of 5, so the only usable cells are `dt 0-4` × `sz 0-3`, 20 cells. `sz = 4` (indices 4, 9, 14, 19) holds record numbers, and from index 24 (`0x515BE8`) on lies the neighboring button set area outside the table, so block both reads and writes there.
- **Upgrades and shields flip the rings.** Under the donut multiplier, if an attack upgrade (+5) or the like makes `damage mod 4` equal 1 or 3, both the middle and outer rings die; if it makes it 0 (or hallucination ×2), every ring is safe. On shielded targets, shields absorb raw damage first, and any absorption skips the 0.5 floor. So the HP loss is exactly 0.0 only when the residual after piercing whole-number shields and subtracting armor is a whole number. The Siege outer ring gives 17.5 − 10 shields − 1 armor = 6.5, leaving a fraction and dealing 32,768 HP. If natural Protoss shield regeneration (+7/256 per frame) leaves fractional shields to pierce, or odd shields flip the parity, even the safe rings and even targets blow up at once, so unshielded targets are recommended.
- **The threshold multiplier kills armor-0 targets outright.** With `0xFFFFFFFF` and armor `0`, the 0.5 floor (`0x80`) right after the division remains, so even 0 damage kills. Give targets that should be safe at least 1 armor.
- **The status panel's damage display does not read the multiplier table.** Tell players about the rules with separate on-screen text. Every client computes multiplier table changes identically, so multiplayer games do not desync.
