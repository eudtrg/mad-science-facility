# Units Frozen Mid-Stride

## What the video shows
Two hallucinated Zealots, top and bottom, get the same lifetime and walk right. The text at the bottom shows each Zealot's X position and remaining lifetime (Timer).

- At about 2 seconds, only the top Zealot stops in its walking pose, and its X and Timer numbers stop too. The bottom Zealot keeps walking and its lifetime keeps dropping.
- The bottom Zealot runs out of lifetime and vanishes first, while the top one stays frozen.
- When the top Zealot is reinserted, it walks on from where it stopped with the lifetime it had left, then vanishes.

## Concepts
```
 Active list ── every frame the engine walks only this list for movement, orders, timers and animation
 First Unit Pointer ─▶ [A] ⇄ [target] ⇄ [B] ⇄ … ⇄ [anchor (tail)]
                                │
 ① Detach                       ▼ link the neighbours to each other, zero the target's links
 First Unit Pointer ─▶ [A] ⇄ [B] ⇄ … ⇄ [anchor]      [target] sprite stays, frozen at 0 ticks
                                                        │
 ③ Dies or is removed while frozen ── the engine waits until it is reinserted
 ④ Target cleanup    ── clear fields that point at units that are gone
                                                        ▼
 ② Insert before the head
 First Unit Pointer ─▶ [target] ⇄ [A] ⇄ [B] ⇄ … ⇄ [anchor]   moves on from where it stopped
```

### ① Detach from the list — keep the sprite, stop the simulation
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
A unit's movement physics, weapon cooldown, status effects, hallucination lifetime ([Remove Timer](reference.md#cunit-110)), main and secondary orders and sprite animation ticks all run only inside the loop that walks the active list from [First Unit Pointer](reference.md#eud-628430). Drawing walks separate sprite lists, one per tile row. So taking just the unit out of the active list leaves its last frame on screen while all simulation and timers stop at 0 ticks.
- Link the target's previous and next units to each other through [Previous Unit](reference.md#cunit-00) and [Next Unit](reference.md#cunit-04). If the target is the head, move First Unit Pointer to the next unit. Finally zero both of the target's own links.
- Do not detach dying units (order [Die](reference.md#dat-orders-0)), units inside a Bunker or units in the hidden list.
- Subunits ([Units.dat - Advanced Flags](reference.md#eud-664080) `0x10`), Scanner Sweeps (`33`) and Map Revealers (`101`) are never in the active list, so they are excluded. Scanner Sweeps and Map Revealers live in the separate [firstRevealer](reference.md#eud-628434) list.

```eps
function freezeUnit(u) {
    const next = dwread(u + 0x04);          // Next Unit
    if (next == 0) return 0;                // the tail cannot be detached
    const prev = dwread(u + 0x00);          // Previous Unit
    if (prev == 0) {                        // head: move the global active-list head on
        dwwrite(FIRST_ACTIVE_UNIT, next); dwwrite(next + 0x00, 0);
    } else {                                // middle: link the neighbours together
        dwwrite(prev + 0x04, next); dwwrite(next + 0x00, prev);
    }
    dwwrite(u + 0x00, 0); dwwrite(u + 0x04, 0);
    return 1;
}
```

### ② Insert before the head — the end of the list is never touched
The active list's head can be read and written through First Unit Pointer, but the global that points at the end of the list is out of reach for EUD. So a tail unit with no next unit (`Next Unit == 0`) is never detached, and reinsertion puts the unit in front of the live head. That way head and middle units can be detached and reinserted any number of times without touching the tail.
- New units are inserted right after the head, so with two or more units alive, the second unit created stays at the tail. Make that unit an invulnerable anchor off-screen and every other unit can be detached.
- A unit counts as frozen when both links are `0` and it is not the head of the active list, [Hidden Unit List Head](reference.md#eud-628428), firstRevealer or [First Empty Unit](reference.md#eud-628438), nor [lastDyingUnit](reference.md#eud-62842c). It must be in none of those five lists. This check blocks double insertion and inserting a unit that has already been removed.

```eps
// End of unfreezeUnit: after target cleanup, insert before the global active-list head
const head = dwread(FIRST_ACTIVE_UNIT);
dwwrite(u + 0x00, 0);       // Previous Unit: new head
dwwrite(u + 0x04, head);    // Next Unit: old head
dwwrite(head + 0x00, u);
dwwrite(FIRST_ACTIVE_UNIT, u);
```

### ③ Dying or removed while frozen — the engine waits until reinsertion
- Because both links were zeroed on detach, a `RemoveUnit` call during the freeze makes the engine's active-list removal do nothing, and the unit moves to the hidden list normally. After that it is no longer a frozen unit, so reinsertion is blocked. Units with transport space (Shuttle, Dropship, Bunker and Overlord with the transport upgrade, excluding hallucinations) do not move to the hidden list; they stay in place and are removed after reinsertion.
- A lethal hit or `KillUnit` during the freeze only sets the order to [Die](reference.md#dat-orders-0) and does not move the unit between lists. The unit waits frozen; the frame after it is reinserted, death processing runs, and the slot is reclaimed after that.

### ④ Target cleanup — clear fields pointing at units that are gone
When another unit dies or is hidden during the freeze, the engine's pass that clears pointers to it walks only the active and hidden lists. So the frozen unit can keep targets that point at units that no longer exist. Before reinsertion, check six fields — [Target Unit](reference.md#cunit-14), [Order Target Unit](reference.md#cunit-5c), [Auto-Target Unit](reference.md#cunit-7c), [Connected Unit](reference.md#cunit-80), [Unit beingBuilt](reference.md#cunit-ec) and [Irradiated By](reference.md#cunit-11c) — and zero any whose unit has a [Sprite](reference.md#cunit-0c) of `0`, has the Die order, or is in the hidden list. If there is a [Sub Unit](reference.md#cunit-70), clean the same six fields on that subunit too.

```eps
function clearStaleRef(u, off) {
    const t = dwread(u + off);
    if (t == 0) return;
    if (dwread(t + 0x0C) == 0        // no Sprite: slot reclaimed
        || bread(t + 0x4D) == 0      // Main Order ID 0: dying
        || isInHiddenList(t) != 0)   // moved to the hidden list
        dwwrite(u + off, 0);
}
```

### What a frozen unit still does
- Subunits are updated through their parent's Sub Unit, not the active list. Freezing the parent freezes its turret too, and a subunit cannot be frozen on its own.
- A frozen unit stays in the per-player lists ([Previous Player Unit](reference.md#cunit-68), [Next Player Unit](reference.md#cunit-6c)) and in spatial search. Selection, taking hits and trigger detection all still work.

## Caveats
- **In multiplayer, every player calls it in the same frame.** No dat table changes, and the only global write is the active-list head, but the active list's order is sync state shared by all players. Never call it inside a local-player branch. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **The last unit in the list cannot be frozen.** Keep an invulnerable anchor unit off-screen to hold the tail. If no live active unit sits after the target, detaching fails.
- **Do not leave a unit frozen for long with a unit target in its Shift-queued orders.** The queued orders behind [Order Queue Head](reference.md#cunit-74) are out of reach for EUD and cannot be cleaned.
- **A frozen unit is left out of vision updates.** Without other allied vision, fog can close in around it.
