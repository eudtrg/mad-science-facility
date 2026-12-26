# Squads Scattering From Attacks They Cannot Answer

## What the video shows
- In the upper left, three Zealots and two Firebats on hold are hit by two Mutalisks. With `[J]` (stock) they just stand and take it; with `[K]` (unlocked) they drop hold and scatter away from the attackers. When the Mutalisks chase, they scatter again.
- In the upper right, two Marines hit by a Mutalisk do not run and keep firing.
- Below, three Marines and two Dragoons hit by invisible Dark Templar scatter left and right. `[L]` resets the squads to their positions on hold while keeping the current mode.

## Concepts
```
 hit ──▶ hit reaction ── can it fight back? (anti-air weapon, cloak detection)
                │ no
                ▼
 ① Flee flag of the current order ── only orders with Orders.dat - Can Flee When Attacked = 1 flee
                │                     stock: only 13 idle/patrol orders are 1; the 6 combat orders are 0
                ▼ if 1
 ② Picking where to run           ── away from the attacker at 192 → 128 → 64 → 32 → 16px, move to the first passable spot
                │
 ③ Tail-end propagation           ── writes the attacker into the auto-target of allies within ±96px
                                     under hold and move orders it sticks and blocks the next flee → clear it
```

### ① Flee flag — open the 6 combat orders
→ Concept card: [Current order](concepts/current-order.md)

The engine reads [Orders.dat - Can Flee When Attacked](reference.md#eud-664c80) in exactly one place, the hit reaction routine. If the unit cannot fight back and its current order has this value set to `1`, it issues a move order ([Ignore (Normal)](reference.md#dat-orders-6)) away from the attacker.
- In stock, 13 idle, patrol and AI idle orders (`2, 3, 4, 7, 50, 52, 93, 95, 152, 156, 160, 162, 166`) are already `1`. That is why units standing still run from attacks they cannot answer.
- The 6 combat orders [Stop](reference.md#dat-orders-1) (`1`), move ([Ignore (Normal)](reference.md#dat-orders-6), `6`), [Attack Unit (Normal)](reference.md#dat-orders-10) (`10`), [Attack In Range](reference.md#dat-orders-11) (`11`), [Attack Move](reference.md#dat-orders-14) (`14`) and [Hold Position (Normal)](reference.md#dat-orders-107) (`107`) are `0`. While fighting, marching or holding, units just stand there and take attacks they cannot answer.
- With these 6 set to `1`, movable non-building units flee only when they cannot fight back: no anti-air weapon, or a cloaked attacker they cannot detect.

```eps
function enableCombatReactiveFlee() {
    // (backup of stock values omitted)
    bwrite(0x664C80 + 1, 1);    // Stop
    bwrite(0x664C80 + 6, 1);    // move
    bwrite(0x664C80 + 10, 1);   // Attack Unit (Normal)
    bwrite(0x664C80 + 11, 1);   // Attack In Range
    bwrite(0x664C80 + 14, 1);   // Attack Move
    bwrite(0x664C80 + 107, 1);  // Hold Position (Normal)
}
```

### ② Picking where to run — five shrinking steps
The flee position routine takes candidates away from the attacker at 192, 128, 64, 32 and 16 pixels in that order and clamps them inside the map. For ground units it also checks for the same connected region and actual reachability, and picks the first spot that passes. If all five are blocked, it returns the unit's own position, so nothing freezes.
- The engine automatically leaves out buildings, immobile units such as sieged Tanks, eggs and cocoons, burrowed Lurkers, units under Dark Swarm, and units fighting a visible ground enemy.
- When fleeing from hold, the engine clears the hold bit. During an uninterruptible attack animation or right before a lethal hit, the flee is queued or death is handled first.
- It only uses the normal move order, so no rock from calling a missing animation ever appears.

### ③ Tail-end propagation — unstick fleeing in tight squads
The end of the hit reaction routine, regardless of the flee flag, also writes the attacker into the [Auto-Target Unit](reference.md#cunit-7c) of allied combat units within ±96 pixels horizontally and vertically of the victim.
- [Hold Position (Normal)](reference.md#dat-orders-107) and the move order ([Ignore (Normal)](reference.md#dat-orders-6)) do not clear that unanswerable attacker when there is no [Order Target Unit](reference.md#cunit-5c).
- Hit again by the same attacker in that state, the unit drops out at the "same attacker" check at the start of the hit reaction, and further fleeing stays blocked.
- When switching from stock to the unlocked mode, and for units in a tight squad whose [Order Target Unit](reference.md#cunit-5c) is 0, writing `0` to [Auto-Target Unit](reference.md#cunit-7c) releases this lock.

```eps
function clearReactiveFleeLock(u) {
    if (u == 0 || bread(u + 0x4D) == 0 || dwread(u + 0x08) == 0 || dwread(u + 0x0C) == 0) return 0;
    dwwrite(u + 0x7C, 0);   // clear Auto-Target Unit
    return 1;
}
```

## Caveats
- **It is global data, so it applies to every player.** Allied and enemy units without AI attached all get the changed orders. Computer AI units always flee when hit by attacks they cannot answer. Units that can shoot air, such as Marines, Dragoons and Hydralisks, fight back against visible air enemies and only flee when hit by undetected cloaked enemies. Restoring the stock values brings back stock behavior from the next hit.
- **Opening the move order also bends manual moves.** You gain flee-on-ambush while marching and repeated scattering under chase, but units the player right-clicked somewhere also veer toward the flee direction when hit by an unanswerable attack. To keep manual moves first, leave only the move order (`6`) at `0`. Hold is released when fleeing, and after the flee the unit returns to [Guard (Player)](reference.md#dat-orders-3).
- **Do not open uninterruptible orders.** Orders whose [Orders.dat - Can Be Interrupted](reference.md#eud-665040) is `0`, such as [Die](reference.md#dat-orders-0), [Idle (Burrowed)](reference.md#dat-orders-117) and [Enter/Exit Gas Mine](reference.md#dat-orders-83), and numbers 189 and above are rejected by the setter.
- **Leave harvesting-related orders (`79`–`91`) alone.** Workers are always treated as unable to fight back regardless of weapons, so opening these makes harvesting workers scatter.
- **Do not clear auto-target at random times.** It also breaks the target of units fighting back against ground enemies, so call it once when switching modes or only on units whose [Order Target Unit](reference.md#cunit-5c) is 0.
