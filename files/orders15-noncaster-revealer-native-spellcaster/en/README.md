# Vultures, Dragoons and Map Revealers Casting Spells

## What the video shows
- `[J]`: An invisible Map Revealer in the center fires Psionic Storm, Yamato Gun, Stasis Field and EMP Shockwave in four directions one after another, returning to idle each time.
- `[K]`: A Vulture running a Shift-queued route fires EMP and immediately continues the rest of the route. Laying Spider Mines and its grenade attack are stock as usual.
- `[L]`: A Dragoon fires Lockdown and Yamato Gun back to back with no wind-up, then returns to its normal walk and attack.

## Concepts
```
 Dedicated spell orders 180 · 181 · 185   (stock: Restoration · Disruption Web · Optical Flare)
   Orders.dat - Animation         ← 32 / 150 / 177   cast entry per unit family
   Orders.dat - Energy Technology ← 44               no tech or energy requirement
   Orders.dat - Targeting         ← swapped to the wanted spell weapon right before casting
        │ range and cast angle pass
        ▼
 ① Cast animation ── castspell creates a stock spell bullet from the Targeting weapon
        ▼ next frame
    sigorder 2     ── returns to default idle or the Shift-queued move
 ② No weapon targeting check, so point and unit spells swap freely
 ③ Map Revealer that cannot turn ── weapon cast angle 128 + range check
```

### ① Cast entry per unit family — hook into an animation that runs to the end
→ Concept card: [Images and iscript](concepts/iscript.md)

Once range and cast angle pass, the common spell order routine passes the animation number in [Orders.dat - Animation](reference.md#eud-664d40) to the unit's sprite. In stock, these three units have nothing there, so a spell order makes them freeze or breaks their appearance.
- The Map Revealer's `32`, the Vulture and Infested Terran's `150` and the Dragoon's `177` are entries in each unit's script that run `castspell`, `gotorepeatattk` and `sigorder 2` all the way through. No image or sprite table is changed.
- `castspell` reads the current order's [Orders.dat - Targeting](reference.md#eud-665880) and creates the stock spell bullet. When `sigorder 2` is caught on the next frame, the unit returns on its own to default idle ([Nothing 2 (Normal)](reference.md#dat-orders-23) or [Guard (Normal)](reference.md#dat-orders-2)) or to its Shift-queued move.
- The Dragoon's `177` runs `castspell` in the same tick with no wind-up.

Issuing the order changes only the current order and leaves the queue alone. That is why the Vulture's queued move resumes after casting.

```eps
function dispatchSpellOrder(u, ord, wpn, target, tx, ty) {
    bwrite(0x665880 + ord, wpn);   // Orders.dat - Targeting: this cast's spell weapon
    dwwrite(u + 0x5C, target);     // Order Target Unit (0 for point spells)
    wwrite(u + 0x58, tx);          // Order Target X
    wwrite(u + 0x5A, ty);          // Order Target Y
    bwrite(u + 0x4E, 0);           // Main Order State
    bwrite(u + 0x54, 0);           // Main Order Timer
    bwrite(u + 0x85, 0);           // Order Queue Timer
    bwrite(u + 0x4D, ord);         // Main Order ID: 180 · 181 · 185
    return 1;
}
```

### ② Orders without a weapon targeting check — swap the spell weapon per cast
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Orders like [Use Ability  (Lockdown)](reference.md#dat-orders-115) whose [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) is `1` run the weapon target filter first, which accepts only mechanical units or rejects point spells. [Use Ability (Restoration)](reference.md#dat-orders-180), [Use Ability (Disruption Web)](reference.md#dat-orders-181) and [Use Ability (Optical Flare)](reference.md#dat-orders-185) have this value at `0`; giving them [Orders.dat - Energy Technology](reference.md#eud-664e00) `44` skips both the tech requirement and the weapon target filter.
- They cast point and unit spells freely with no energy. Right before casting, set [Orders.dat - Targeting](reference.md#eud-665880) to Storm (`84`), Yamato (`30`), Stasis (`83`), EMP (`33`), Lockdown (`32`) and so on.
- Yamato and Lockdown write the enemy unit to [Order Target Unit](reference.md#cunit-5c); point spells write `0` there and the position to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a).

### ③ A Map Revealer that cannot turn — open the cast angle and respect range
The Map Revealer has a turn speed of `0` and cannot face its target. The 16 stock spell weapons have [Weapons.dat - Attack Angle](reference.md#eud-656990) `16` (±22.5°), so for targets in the 87.5% of directions outside the front 45°, it never casts and gets stuck.
- Raising the used spell weapons' [Weapons.dat - Attack Angle](reference.md#eud-656990) to `128` (±180°) always passes the facing check, so it casts in every direction.
- If the target is beyond [Weapons.dat - Maximum Range](reference.md#eud-657470), the immobile Map Revealer stays in that order without casting. Before casting, check that the target is inside the range with an 8-pixel margin.

## Caveats
- **The changed tables are shared by the whole map.** Orders 180, 181 and 185 overlap the Medic's Restoration and Optical Flare and the Corsair's Disruption Web. If those spells are needed, move to other unused spell orders or restore the 14 changed bytes. The cast angle also applies to every unit using Yamato, Lockdown, EMP, Stasis and Storm.
- **Use one unit family per order.** Animation numbers `32`, `150` and `177` are only valid in their own unit scripts. Giving the order to anything other than the Map Revealer (`101`), Vulture (`2`), Raynor's Vulture (`19`), Infested Terran (`50`), Dragoon (`66`) or Fenix's Dragoon (`78`) can cause odd behavior or a crash, so always filter by [Unit Type](reference.md#cunit-64).
- **For back-to-back casts, swap the weapon after the previous cast ends.** [Orders.dat - Targeting](reference.md#eud-665880) is a global value read at the moment of `castspell`. For the Map Revealer, confirm the previous cast has returned to [Nothing 2 (Normal)](reference.md#dat-orders-23) before switching to the next weapon.
- **Never skip the Map Revealer's range check.** An out-of-range target keeps the order from returning to [Nothing 2 (Normal)](reference.md#dat-orders-23), so every cast after that stalls. Re-issuing the order with an in-range target frees the Map Revealer and it casts.
