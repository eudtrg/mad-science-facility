# Units Resuming Their Orders After Being Disabled

## What the video shows
`[J]` and `[K]` first show stock behavior, then the result with the technique turned on.

- `[J]`: A Dragoon and a Carrier attacking a Pylon, a patrolling Zealot and a moving Vulture get hit by Lockdown, Stasis and Maelstrom. In stock the Dragoon, Carrier and Vulture stand still after it wears off and the Zealot turns back toward where it started and patrols back and forth; with the technique on, they pick up attacking, launching Interceptors, patrolling and moving right away.
- `[K]`: A Battlecruiser about to fire Yamato Gun, a High Templar about to cast Psionic Storm and a Ghost about to fire Lockdown are disabled right before casting. In stock they lose the energy and freeze; with the technique on, the Battlecruiser and High Templar cast again once free, and the Ghost gets out without freezing.
- `[L]`: An SCV heading to minerals and a Queen heading to infest a Command Center do not mine or infest from afar once released; they actually walk up first.

## Concepts
```
 the moment Lockdown, Stasis or Maelstrom hits
   if Orders.dat - Keep Target When Disabled [current order] is 0 → clear Order Target Unit
        │
 ① Keep-target list of 25 ── set to 1, the target stays and chase, launch and unit-target spells resume on release
                              (infest and harvest 27, 81, 85 are kept at 0)
 every frame, fix only units with any of the three timers running
 ② Restart stalled moves   ── move and patrol state 1 → 0, pathfinding is called again on release
 ③ Unfreeze mid-cast       ── non-Ghosts: refund energy once + state 0 / Ghost family: finish via the signal bit
 ④ Block remote harvest and infest ── reset the risky states to 0
```

### ① Keep-target list of 25 — do not clear the target on entry
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

Every entry path into the three disables looks at a single byte, the current order's entry in [Orders.dat - Keep Target When Disabled](reference.md#eud-6651c0), and clears [Order Target Unit](reference.md#cunit-5c) if it is `0`. The order number, target position and Shift queue are not cleared even in stock. So with only 25 safe orders set to `1`, target chasing, Interceptor launches and unit-target spells continue naturally on release.
- 6 combat and chase orders: `10, 11, 21, 49, 100, 177`
- 9 Carrier, Reaver, transport and shield orders: `53, 56, 57, 59, 61, 62, 66, 92, 94`
- 10 unit-target spell orders: `113, 115, 120, 121, 135, 143, 180, 182, 184, 185`

```eps
function enableOrders9Whitelist() {
    saveOrders9Originals();                // back up stock values
    for (var i = 0; i < WL_COUNT; i++) {
        bwrite(0x6651C0 + WL_ORDERS[i], 1); // open the 25 keep-target orders
    }
    bwrite(0x6651C0 + 27, 0);   // Use Ability (Infest 1)
    bwrite(0x6651C0 + 81, 0);   // Move to Harvest Gas
    bwrite(0x6651C0 + 85, 0);   // Move to Harvest Minerals
}
```

### ② Restart stalled moves — drop the state to 0
→ Concept card: [Current order](concepts/current-order.md)

Every frame, walk from [First Unit Pointer](reference.md#eud-628430) along [Next Unit](reference.md#cunit-04) and fix only units with [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running.
- Movement orders (move [Ignore (Normal)](reference.md#dat-orders-6), [Attack Move](reference.md#dat-orders-14), [Move (Carrier&Reaver)](reference.md#dat-orders-51), [Build (SCV)](reference.md#dat-orders-30), [Recharge Shields (Unit)](reference.md#dat-orders-66)) left in state 1 with movement cut off just stand there after release. After release, [Patrol (Normal)](reference.md#dat-orders-152) turns back toward its starting point from where it was disabled.
- Setting [Main Order State](reference.md#cunit-4e) to `0` while disabled makes them call pathfinding again right after release, so patrolling units continue to their original destination.
- For patrol, only check that [Order Queue Count](reference.md#cunit-84) is below `8` (including 0). Both trigger and player patrols keep their A–B loop.

### ③ Unfreeze mid-cast — refund energy or end safely
If a spell order has taken the energy and entered state 2 (right before casting) when the disable hits, the animation-done signal (bit `2` of [Order Signal](reference.md#cunit-4f)) never arrives and the unit freezes for good.
- For non-Ghost casters, find the tech from the current order's [Orders.dat - Energy Technology](reference.md#eud-664e00), refund [Techdata.dat - Energy Cost](reference.md#eud-656380) to [Energy](reference.md#cunit-a2) once, and set the state back to `0` right away. The state change prevents a double refund, and on release the unit casts once more.
- The 5 Ghost-family units (`1, 16, 99, 100, 104`) get `2` ORed into [Order Signal](reference.md#cunit-4f), which ends the spell safely.
- Covered spell orders are those with a tech number below 44 and an order number of 113 or more, minus `125`–`129`, `132`, `139`, `176` and `183`.

```eps
if (st == 2 && (bread(u + 0x4F) & 2) == 0) {        // stalled right before casting
    const techId = bread(0x664E00 + ord);           // Energy Technology
    if (isSpellCastOrder(ord, techId) != 0) {
        if (isGhostUnit(wread(u + 0x64)) != 0) {
            bwrite(u + 0x4F, bread(u + 0x4F) | 2);  // Ghost: finish via the done signal
        } else {
            var newE = wread(u + 0xA2) + wread(0x656380 + techId * 2) * 256;
            if (newE > 64000) newE = 64000;         // cap at 250 energy
            wwrite(u + 0xA2, newE);                 // refund Energy
            bwrite(u + 0x4E, 0);                    // state 0: cast again on release
        }
    }
}
```

### ④ Block remote harvest and infest — reset the risky states
[Use Ability (Infest 1)](reference.md#dat-orders-27), [Move to Harvest Gas](reference.md#dat-orders-81) and [Move to Harvest Minerals](reference.md#dat-orders-85) stay off the keep-target list. Even so, if a disabled unit is in infest state 1, gas state 3 or mineral state 1 or 3, set [Main Order State](reference.md#cunit-4e) back to `0` so it approaches from the start.

## Caveats
- **The keep-target table is global data.** Opening the 25 orders applies to every player and every unit running those orders.
- **Never open the three infest and harvest orders.** Setting [Orders.dat - Keep Target When Disabled](reference.md#eud-6651c0) to `1` for `27`, `81` and `85` makes units judge themselves as arrived even from far away right after release, causing mining from 10 tiles away, teleporting into Refineries and infesting Command Centers remotely. Keep those three at `0` and keep the risky-state reset as well.
- **The energy refund is only capped at 250.** It is limited by the single `64000` cap that prevents 16-bit overflow, not by each unit's maximum energy.
- **Do not use the actual queue for the patrol check.** Do not read [Order Queue Head](reference.md#cunit-74); only look at [Order Queue Count](reference.md#cunit-84).
