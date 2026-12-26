# Shielded Marines and Ultralisks

## What the video shows
- Act 1 (`[J]`): a Terran Marine and a Zerg Ultralisk with 100 shields fight enemy Marines and a Hydralisk. Their shields take hits without crashing, the blue shield bar shows, the shields regenerate on their own, get recharged by a Shield Battery, and refill after a Science Vessel's EMP drains them.
- Act 2 (`[K]`): three Dragoons each hit a target whose size class is changed to 0, 4 or 9. Sizes 0 and 4 lose only 0.5 per shot, while size 9 takes four times the damage. A stock Zealot on the right hits as usual.
- Act 3 (`[L]`): after the changed tables are restored, the same scenes can be replayed.

## Concepts
```
 ① Hit that leaves shields → shield ripple overlay is created
        │  Terran and Zerg units and buildings have a ripple table (.los), so the ripple draws
        │  only Map Revealers, doors/traps and Start Locations lack one and crash here
        ▼  checks "weapon damage type != 0" right before the ripple → 0 skips it
 ② Enable shields ── regen, shield bar, EMP and order-66 recharge only read the two shield fields, so they work as is
        │
 ③ Multiplier cell for a type-0 weapon = table[0 × 5 + size] = table[size]
        12 of the 24 cells are never read by stock combat: 0–5, 9, 10, 14, 15, 19, 20
        size 4 → cell 4 (stock value 1)  → 1/256
        size 9 → write 1024 to cell 9    → 4×
```

### ① The ripple gate — damage type 0 skips the shield ripple
When a unit with shields left is hit, the engine draws a ripple overlay on the shield. Terran and Zerg unit and building graphics also have a ripple position table (`.los`), so the ripple appears. Graphics for Map Revealers, doors and traps, and Start Locations lack this table, so the game crashes on the spot.
- Both the real damage path and the hallucination (0-damage) hit path check whether [Weapons.dat - Damage Type](reference.md#eud-657258) is non-zero right before calling the ripple. The real damage path enters the ripple when shields remain after [Shield Points](reference.md#cunit-60) are reduced.
- Setting every weapon that can hit the unit (normal attacks, hallucinations, splash) to damage type `0` skips the ripple entirely, so units whose graphics lack a ripple table can also take hits with shields on. EMP zeroes shields directly, so it never triggers a ripple. The ripple table is left alone.

### ② Enabling shields — every other shield feature keeps working
Before creating the unit, set [Units.dat - Has Shields](reference.md#eud-6647b0) to `1` and [Units.dat - Shield Amount](reference.md#eud-660e00) to the value you want (9999 or less; above that the wireframe numbers no longer show), and it spawns with full shields.
- Automatic regeneration (`7/256` per tick), the HD and SD shield bar, shield drain from [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), and Shield Battery recharge when [Recharge Shields (Unit)](reference.md#dat-orders-66) is issued directly by a trigger only read these two fields, so they work as they do for Protoss. Right-clicking a Shield Battery or having it call nearby units only recharges units whose race flag in `Units.dat - Group Flags` is Protoss.

```eps
function setWeaponDamageTypeZero(wid) {
    if (wid >= 130) return 0;
    bwrite(0x657258 + wid, 0);           // Weapons.dat - Damage Type = 0
    return 1;
}
function enableUnitShield(uid, maxShield) {
    if (uid >= 228 || maxShield == 0 || maxShield > 9999) return 0;
    bwrite(0x6647B0 + uid, 1);           // Units.dat - Has Shields
    wwrite(0x660E00 + uid * 2, maxShield); // Units.dat - Shield Amount
    return 1;
}
```

### ③ The 12 blind cells of the multiplier table — reachable only by damage type 0
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

[Damage type/factor multipliers vs unit size](reference.md#eud-515b84) holds 5 cells (20 bytes) for each damage type 0–4; counting from the first multiplier cell, `cell = damage type × 5 + size` gives 24 cells (0–23).
- The fifth cell of each row (4, 9, 14, 19) holds the next row's number, `1`, `2`, `3`, `4`. The size-0 column (0, 5, 10, 15, 20) and the damage-type-0 row (0–3) are not read by stock combat between damage types 1–4 and sizes 1–3 either. Together that is 12 cells.
- The multiplier lookup does not check an upper bound on size, so a damage-type-0 weapon reaches these 12 cells directly as `cell = size` once the target's [Units.dat - Size Class](reference.md#eud-662180) is set to that number. Usable size values are `0–5, 9, 10, 14, 15, 19, 20`.
- Size 4: cell 4 holds `1` by default, so a 1/256 multiplier applies without writing the table. By multiplier that is about 99.6% reduction, but with the 0.5 minimum damage, 40 damage becomes 0.5, an actual reduction of 98.75%.
- Size 9: writing `1024` to cell 9 (the fixed cell `0x515BAC` in the global multiplier table) gives 4×, so 40 damage lands as 160. Stock normal weapons read cells 16–18 and are unaffected.
- Size 0: cell 0 holds `0` by default, so only the 0.5 minimum lands per shot.

```eps
function isBlindSpotSlot(idx) {
    if (idx <= 5) return 1;
    if (idx == 9 || idx == 10 || idx == 14 || idx == 15 || idx == 19 || idx == 20) return 1;
    return 0;
}
function setDamageFactor(idx, val) {     // first multiplier cell = 0x515B88
    if (idx >= 24 || isBlindSpotSlot(idx) == 0 || val > 4096) return 0;
    dwwrite(0x515B88 + idx * 4, val);
    return 1;
}
```

## Caveats
- **When shielding graphics without a ripple table (such as doors and traps), set every weapon that can hit them to damage type 0.** If a weapon with a non-zero damage type hits and shields remain, it enters the ripple path and crashes at once. When restoring, remove those shielded units first, then restore the tables.
- **A weapon switched to damage type 0 reads its HP multiplier from row 0 (cells 0–3).** That is not its original row, so if you need the weapon's original firepower, check and set cells 0–3.
- **Never read or write cell 24 (`0x515BE8`) or beyond.** [Button Set Records (98 sets)](reference.md#buttons-sets-summary) starts at EUD address `0x515BE8`, and when the game reads cell 24, it gets a non-multiplier value. Keep targets with size 5 or more isolated so only damage-type-0 weapons hit them, preserving `damage type × 5 + size < 24`. For example, a normal (3) weapon hitting size 9 lands on cell 24.
- **Keep multipliers at 4096 or below.** The multiplication is unsigned 32-bit, so it stays linear without overflow while `remaining HP damage × multiplier < 16,777,216`.
- **Shield Battery recharge has conditions.** It needs a powered [Protoss Shield Battery](reference.md#dat-units-172), and units with changed sizes recharge too. To let players recharge by right-clicking the battery, also set the target's `Units.dat - Group Flags` to Protoss. The changed weapons, units and multiplier cells are shared by every player and every unit of the same type.
