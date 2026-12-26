# A Ghost Borrowing an Ally's Nuclear Silo

## What the video shows
On the left are P2's Command Center and Nuclear Silo, in the middle a P1 Ghost with no silo, and on the right a P3 target base. The on-screen text is the link state, P1's silo count (`0`) and the number of targets left.

- While not linked, P1 has 0 silos, so the nuke launch is blocked (`Launch: BLOCKED`).
- `[J]` links the P2 silo into P1's list and `[K]` orders the launch: a nuke rises from the blue P2 silo and lands on the P3 base the P1 Ghost is painting.
- `[L]` returns the silo to its original P2 list and rebuilds the stage.

## Concepts
```
 firstPlayerUnit[P1] ──▶ [P1 sentinel (immortal)] ⇄ [P2 silo] ⇄ [P1 Ghost] ⇄ …
                                                     ▲ owner (Player ID) stays P2
 firstPlayerUnit[P2] ──▶ … (P2 list with the silo temporarily removed)

 ① Silo search      ── walks the Ghost owner's list checking only type 108 + armed, never the silo's owner
        │              the nuke order · [N] button · AI nuke check all use the same search
 ② Trigger launch    ── set the Ghost's current order to Attack Ground (Nuke)
        ▼ launch confirmed
 ③ Launch and detach ── clears the silo's cells and links warhead and Ghost; the silo no longer matters
 ④ Splice after a sentinel ── insert behind an immortal unit, not at the list head, so a dying silo is safe
```

### ① Silo search — checks only for an armed silo, never the owner
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
The engine's armed-silo search takes that player's list head from [firstPlayerUnit[0..11]](ref:eud-6283f8) using the Ghost's [Player ID](reference.md#cunit-4c) and walks it through [Next Player Unit](reference.md#cunit-6c). For each unit it checks only that [Unit Type](reference.md#cunit-64) is `108` (Nuclear Silo) and that [Silo - Ready](reference.md#cunit-d4) is not `0`.
- It never checks whether the candidate silo's owner matches the Ghost. So a P2 silo spliced into P1's list is picked as is.
- The Ghost's [Attack Ground (Nuke)](reference.md#dat-orders-128) order, the command card's `[N]` nuke button condition and the AI's nuke decision all call this search. Before linking, the result is 0 and the order is cancelled to idle at once; right after linking, both a trigger launch and a manual `[N]` click work.

### ② Trigger launch — switch the Ghost's current order to a nuke strike
→ Concept card: [Current order](concepts/current-order.md)
To fire from a trigger, change the Ghost's current order straight to the nuke strike. The impact point must be within the Ghost's sight.

```eps
// Order the Ghost to nuke point (x, y)
function orderNukeStrike(ghost, x, y) {
    wwrite(ghost + 0x58, x);    // Order Target X
    wwrite(ghost + 0x5A, y);    // Order Target Y
    dwwrite(ghost + 0x5C, 0);   // Order Target Unit: point target
    bwrite(ghost + 0x4E, 0);    // Main Order State: first step
    bwrite(ghost + 0x85, 0);    // Order Queue Timer: don't wait for the 9-frame cycle
    bwrite(ghost + 0x4D, 128);  // Main Order ID: Attack Ground (Nuke)
    return 1;
}
```
With [Order Queue Timer](reference.md#cunit-85) at `0`, the order runs right away instead of waiting for the 9-frame cycle.

### ③ Launch and detach — owner-agnostic, cut from the silo at launch
Once the launch is confirmed, the engine immediately clears the silo's [Resource - Resource Count](reference.md#cunit-d0) cell (the loaded warhead) and [Silo - Ready](reference.md#cunit-d4) to `0`, gives the warhead [Attack (Nuke)](reference.md#dat-orders-125) and the Ghost [Nuke Track (Ghost)](reference.md#dat-orders-129), and links the two through their [Connected Unit](reference.md#cunit-80).
- Neither order requires the warhead and the Ghost to have the same owner.
- The link to the silo is cut at the moment of launch. So even if the silo is returned to its original P2 list mid-flight, the nuke is not cancelled and lands normally.

### ④ Splice after a sentinel — never at the list head
When a unit dies, list cleanup joins the neighbours if [Previous Player Unit](reference.md#cunit-68) is not `0`. But it fixes the list head only when `firstPlayerUnit[that unit's owner]` is that unit.
- Put the P2 silo at the front of P1's list (previous `0`) and, when the silo dies, only P2's list head is compared, so P1's list head is left pointing at a freed slot and the game crashes.
- Insert it right after an off-screen immortal sentinel of the target player (silo's previous = sentinel) and, even if the armed silo is destroyed, removing its warhead and unlinking it both finish safely.

```eps
// Remove the silo from its original list, then insert it right after the target player's sentinel
    unlinkPlayerUnit(silo);
    const oldNext = dwread(sentinel + 0x6C);
    dwwrite(silo + 0x68, sentinel);   // Previous Player Unit = sentinel (non-zero)
    dwwrite(silo + 0x6C, oldNext);    // Next Player Unit
    if (oldNext != 0) dwwrite(oldNext + 0x68, silo);
    dwwrite(sentinel + 0x6C, silo);
```
- To restore, unlink the silo and plug it back in at the head of its real owner's ([Player ID](reference.md#cunit-4c)) list. As the head of its own owner's list, the engine fixes the head correctly even if it dies.
- Before inserting, check that the silo and sentinel are alive, that the silo's owner differs from the target player, and that the sentinel really is in the target player's list.

## Caveats
- **Per-player lists are sync state shared by all players.** [firstPlayerUnit[0..11]](ref:eud-6283f8) is a simulation list shared by every player, so link and restore with the same sync trigger on every client.
- **While linked, the silo is treated as if it were in the target player's list.** Its minimap dot shows P1's color, and global `KillUnit` / `RemoveUnit(..., P2)` triggers without a location skip it. Location-based triggers such as `KillUnitAt` and `RemoveUnitAt` still find it through the spatial index. Restoring brings the minimap color and global trigger detection back at once.
- **Always restore before changing ownership or resetting.** A silo at the front of another player's list stays in that list even after being handed over and crashes the game when destroyed. Put the silo back in its original owner's list first before handing it over or calling a global `RemoveUnit` in a map reset.
- **The technique itself touches no global DAT.** Only the demo stage cuts P2's warhead build time and cost and empties the Ghost's rifle, to make repeated viewing easier.
