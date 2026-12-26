# One Death Sets Off a Long-Range Death Domino

## What the video shows
In `[J]` enemy units stand in a zigzag across the arena; in `[K]` enemy Marines stand in two rows. The first bottom line shows the active scene's survivor counts and death frames; the second line shows the scene buttons.

- `[J]` **Combat-kill cross-species domino**: three allied Marines shoot only the front enemy Marine E0. When E0 falls, Hydralisk → Zealot → Dragoon → Siege Tank → Archon go down across the arena one frame apart (`f0 → f0+5`). No kill action is used at any point. A same-type Zealot and Dragoon parked right next to the linked ones are not linked and survive to the end.
- `[K]` **Control vs domino**: two rows of six Marines; on the same frame only the front unit of each row (C0, M0) is killed with `KillUnitAt`. The unlinked top row keeps `5/6`, while in the linked bottom row M1–M5 die purely to the death cleanup and the row drops `6 → 0` in 5 frames.
- `[L]` **Reset**: rebuilds the current scene from scratch. In `[J]` you can also select the allied Marines yourself and shoot E0; the same cascade follows.

## Concepts
```
 Frame N     E0 dies (combat damage → Main Order ID = 0, Die)
               Trigger: E0.Unit beingBuilt = E1 · E0.Secondary Order ID = 38    ← once, on the death frame
 Frame N+1   E0's Die order → death cleanup
               Unit beingBuilt ≠ 0 and Secondary Order ID is 38 or 63 → kill Unit beingBuilt
               then the secondary order is reset to 23 → Unit beingBuilt = 0 (each link fires once)
             E1 is put into Die immediately → Trigger: link E1 → E2
 Frame N+2   E1 death cleanup → E2 dies → Trigger: link E2 → E3   …
 Frame N+5   E4 death cleanup → E5 dies        six units · five hops · zero kill actions
```

### ① The cancel-production branch in death cleanup — one kill per link
→ Concept card: [Build queue](concepts/build-queue.md)

The first time a unit runs the [Die](reference.md#dat-orders-0) order, the engine starts the death animation and moves on to death cleanup. Death cleanup contains a branch that removes the unit a production building was making when that building is destroyed.
- If [Unit beingBuilt](reference.md#cunit-ec) is non-zero and [Secondary Order ID](reference.md#cunit-a6) is `38` ([Train (Normal)](reference.md#dat-orders-38)) or `63` ([Training (Subunit)](reference.md#dat-orders-63)), it kills the unit that Unit beingBuilt points to. It never checks whether the dying unit is a building, so a Marine or a Siege Tank works as long as the two fields match.
- The kill function clears the target's queued orders and sets its [Main Order ID](reference.md#cunit-4d) to `0` immediately, so the trigger pass on that same frame already sees the next unit dying.
- Right after the branch the engine resets the dying unit's secondary order to [Nothing 2 (Normal)](reference.md#dat-orders-23) (`23`) and clears Unit beingBuilt. Each link is used only once, so every hop is written fresh on the next unit's death frame.

```eps
// Death frame: in the Die order while the sprite still exists
function isDeathFrame(u) {
    if (u == 0 || bread(u + 0x4D) != 0 || dwread(u + 0x0C) == 0) return 0;
    return 1;
}
// One link: u's death cleanup kills `next` on the following frame
function linkDeathDomino(u, next) {
    dwwrite(u + 0xEC, next);  // Unit beingBuilt = next victim
    bwrite(u + 0xA6, 38);     // Secondary Order ID 38 (0x26)
}
```

### ② Write only on the death frame — why `38` and not `63`
→ Concept card: [Current order](concepts/current-order.md)

Every frame the engine runs a unit's main order first and its secondary order handler after that. The same two fields behave differently when written on a living unit.
- Write `38` on a living unit and the normal production handler sees that the slot under [Build Queue Slot](reference.md#cunit-a4) is empty (`228`), then resets the secondary order to `23` on the next frame. Unit beingBuilt is cleared with it and the link is gone, and at that moment a rock appears on units without animation 20. Zerg units and units held by Lockdown, Stasis or Maelstrom skip this handler, so their `38` stays.
- The hangar production handler for `63` returns at its first check unless the unit is a [Protoss Carrier](reference.md#dat-units-72), a [Protoss Reaver](reference.md#dat-units-83) or one of their heroes. If the linked target dies first, the engine clears Unit beingBuilt and the link is gone.
- A value written on the death frame ([Main Order ID](reference.md#cunit-4d) `0`) is consumed and cleared by the death cleanup inside the next frame's Die order, before any secondary order handler runs. Death cleanup accepts `38` and `63` alike; `38` is used because it usually clears itself if it ever lands on the wrong unit. A per-unit latch writes it once, and the next target is linked only while its Main Order ID is non-zero and its [Sprite](reference.md#cunit-0c) still exists.

```eps
// Scan units[0] -> units[1] -> … once per frame
function pollDeathDominoChain(units: EUDArray, fired: EUDArray, n) {
    var linked = 0;
    for (var i = 0; i < n; i++) {
        if (fired[i] == 0) {
            const u = units[i];
            if (isDeathFrame(u) == 1) {
                fired[i] = 1;                                 // once per unit
                if (i + 1 < n) {
                    const t = units[i + 1];
                    if (t != 0 && bread(t + 0x4D) != 0 && dwread(t + 0x0C) != 0) {
                        linkDeathDomino(u, t);                // link a living target only
                        linked += 1;
                    }
                }
            } else if (isAlive(u) == 0) {
                fired[i] = 1;                                 // never spawned, or vanished without a death frame
            }
        }
    }
    return linked;
}
```

### ③ One hop per frame — the next link must be a newer unit
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

Every frame the engine walks the active list from [First Unit Pointer](reference.md#eud-628430), and new units are inserted right after the head. The more recently a unit was created, the earlier it is processed.
- When E0's death cleanup kills E1, E1 has already been processed this frame. E1's Die runs on the next frame, and the trigger writes E1 → E2 in between. Each hop takes exactly one frame.
- So the chain is created in link order. If the next target is an older unit, its Die runs later in the same frame and its death cleanup passes before the trigger can write the link.
- The first unit needs no kill action either. Combat damage that drops [HP](reference.md#cunit-08) to 0 enters the same Die order, so an ordinary fight opens the chain, as E0 does in `[J]`.
- For units with a [Sub Unit](reference.md#cunit-70) (turret) such as the Siege Tank, link the body. The turret is cleaned up first, then the body's death cleanup kills the next unit.

## Caveats
- **Never write the fields on a living unit.** `38` is usually cleared on the next frame and the link is lost, and a rock appears on units without animation 20. `38` on Zerg or disabled units and `63` on anything other than a Carrier or Reaver stay in place, so when that unit later dies, the linked unit dies with it.
- **Link only while the next target is alive.** A dead unit's slot is soon handed to another unit. Check that the target's Main Order ID is non-zero and its Sprite still exists. For stricter checks, remember its [Unit Type](reference.md#cunit-64) and compare.
- **Triggers must run every frame.** Every hop needs a fresh write, so set [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) to `0` and scan for deaths each frame. Skip even one frame and a death cleanup passes in between, breaking the chain.
- **`[K]` kills its first unit with `KillUnitAt`.** There is exactly one kill action per row (C0 and M0); M1–M5 die to the death cleanup alone. `[J]` uses no kill action at all and brings E0 down in combat.
- **Units killed by the cascade do not raise Deaths.** The kill called from death cleanup takes the same path as the `KillUnit` action and does not touch [Death Table Start](reference.md#game-b274). Count cascade kills in your own trigger if you need them.
- **This demo links only visible ground units.** Test separately before linking buildings, or hidden units that are loaded or still in production.
- **In multiplayer every player must write the same values on the same frame.** Both fields and the order are synced data. The demo's `[J]`, `[K]` and `[L]` read local key state from [Virtual Key Array](reference.md#eud-596a18), so replace them with a synced input in multiplayer.
