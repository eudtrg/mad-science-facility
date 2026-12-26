# Allies That Target the Boss Over Nearby Mobs

## What the video shows
- Act 1 (`[J]`): five enemy Marines in the front row close in and shoot, yet all 10 allied Photon Cannons, Dragoons and Marines focus fire only on the boss Dragoon (Fenix) at the back.
- Act 2 (`[K]`): the boss also enters at low priority, so the allies shoot the closer front Marines. Taunting the one boss mid-fight makes all 10 allies switch to it right away.
- Act 3 (`[L]`): the top two Dragoons are right-clicked onto a front Marine and keep that focus, while the Photon Cannons stay on the boss. A sandbox follows where `[K]` toggles the taunt.

## Concepts
```
 Enemy unit status bit 0 (completed) ── cleared to 0
        │
        ├─▶ ① movement, orders and firing work (re-chasing a fleeing target stops)
        ├─▶ ② auto-targeting: an incomplete target drops one threat tier (Tier 1)
        │         picks the closest within the highest tier → the completed boss (Tier 0) first
        ├─▶ ③ re-acquire mid-fight: if the current target is Tier 1, search again
        │         → set only the boss back to 1 and every ally moves to it
        └─▶ ④ set back to 1 before death or removal (so the completed count does not leak)
```

### ① Clearing the completed bit — movement and firing stay intact
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Only bit 0 (completed, `0x1`) of the target enemy's [Status Flags](reference.md#cunit-dc) is cleared. No global data table is touched.
- The movement update runs movement and pathfinding before it checks the completed bit; the bit only makes it skip syncing subunit turrets.
- Order processing and weapon fire are not blocked by the completed bit either. So enemies that are neither buildings nor turreted walk in and fight as usual. Against a fleeing target, they chase only to where it was when they first locked on, then stop, and do not chase again until they get a new order.
- Filter out: allies, units with a [Sub Unit](reference.md#cunit-70) (Siege Tank, Goliath), and units with building (`0x1`) or two-units-in-one-egg (`0x400`, Zergling, Scourge) in [Units.dat - Advanced Flags](reference.md#eud-664080).

```eps
const MASK_REJECT_UNIT_DAT = 0x00000401; // building | two units in one egg

function setLowAggro(u) {          // Tier 0 -> Tier 1
    if (u == 0) return;
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFFFFE);
}
function setHighAggroTaunt(u) {    // Tier 1 -> Tier 0, taunt
    if (u == 0) return;
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 1);
}
```

### ② Two threat tiers — an incomplete target drops one step
Auto-targeting for human players' units gives each candidate a threat tier and picks the closest target **within the highest tier**. A target whose completed bit is 0 drops one tier (`+1`).
- Armed mobs fall from Tier 0 to Tier 1, and only the completed boss stays at Tier 0.
- So even when the mobs are closer and shooting at your units, the boss is picked first if it is in range.

### ③ Taunt mid-fight — change one boss and everyone moves
→ Concept card: [Current order](concepts/current-order.md)

Fighting units whose auto-target bit (`0x08000000`) in [Status Flags](reference.md#cunit-dc) is set, such as those in [Attack Move](reference.md#dat-orders-14), [Hold Position (Normal)](reference.md#dat-orders-107) or [Attack (Building)](reference.md#dat-orders-19), re-check the current target's threat tier when their order process timer runs out and they search again.
- If the current target is Tier 1, they search the area again. If the boss has become Tier 0 by then, [Order Target Unit](reference.md#cunit-5c) switches to the boss.
- So one line that sets the bit on the boss moves every ally onto it, with no loop over your units.
- [Attack Unit (Normal)](reference.md#dat-orders-10) issued by a player's right-click has the auto-target bit off and skips this search. Manual focus fire stays as is.

### ④ Restore before death — protecting the completed count
When the engine finally removes a unit, it decrements that unit type and player's cell in [Completed Unit Counts Table](reference.md#game-5cf4) only if the completed bit is 1. If a unit dies or is removed with `RemoveUnit` while the bit is 0, the count keeps an extra 1 for good.
- For deaths from ranged bullets, watch for [Main Order ID](reference.md#cunit-4d) and [Main Order State](reference.md#cunit-4e) becoming 0 (dying) and set the bit before the next frame's death processing. That is in time.
- For instant melee hits, if the victim was created before the attacker, the unit loop finishes removal in the same frame. Watching only the death order leaks 1. So set the bit early once HP falls to the largest single hit or below.
- When removing by trigger, set the bit right before `RemoveUnit`.

```eps
function guardDeathRestoreMelee(u, hpThresholdRaw) {
    if (u == 0) return 0;
    if (dwread(u + 0x0C) == 0) return 0;          // no sprite means already removed
    var fl = dwread(u + 0xDC);
    if ((fl & 1) == 0) {
        if ((bread(u + 0x4D) == 0 && bread(u + 0x4E) == 0)
            || dwread(u + 0x08) <= hpThresholdRaw) {
            dwwrite(u + 0xDC, fl | 1);
            return 1;
        }
    }
    return 0;
}
```

## Caveats
- **Always restore the completed bit before a unit dies or is removed.** Miss it and the completed unit count keeps growing, throwing off count conditions and supply. Watching the death order is enough on ranged-only maps, but add the HP threshold guard when melee units are involved, and always set it before `RemoveUnit`.
- **Exclude turreted units, buildings and two-in-one-egg units.** The Siege Tank's and Goliath's turrets come loose from the body, and buildings, Zerglings and Scourge throw off the supply count.
- **Being "incomplete" has side effects.** Zerg HP regeneration, energy regeneration and hallucination time stop, and the unit is skipped by SCV repair and by the automatic healing of computer AI Medics. Healing by player-controlled Medics and transport loading work as usual.
- **The `Bring` condition counts these units only with `AtMost`.** `AtLeast` and `Exactly` miss them, so check counts with `Deaths` or the negation of `AtMost`.
