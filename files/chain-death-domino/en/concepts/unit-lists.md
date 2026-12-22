# Unit linked lists and free pool

> Lists that thread the 1,700 unit slots by life stage. They tell you the next slot to be created, and moving a node makes the engine run that unit like a member of another list.

```
1,700 unit slots (fixed array) ── each slot threaded into one list by Previous Unit · Next Unit

First Empty Unit      ──▶ [free] ⇄ [free] ⇄ … ⇄ [free]      CreateUnit takes the head
First Unit Pointer    ──▶ [visible unit] ⇄ …                 active
Hidden Unit List Head ──▶ [loaded · hangar · in production] ⇄ …   hidden
firstRevealer         ──▶ [Scanner Sweep · Map Revealer] ⇄ …  revealer

firstPlayerUnit[p] ──▶ per-player list, threaded separately by Previous / Next Player Unit
Unit Pool In-Use Count = number of slots outside the free list
```

### First Empty Unit
[First Empty Unit](../reference.md#eud-628438) is the head of the free list: the slot the next `CreateUnit` will use. It is `0` when all slots are taken.
- Read it right before `CreateUnit` to get the new unit's slot address at once. Creation can fail, so check right after that the value has changed.
- A returned slot is inserted right after the head. The next creation uses the current head; the one after that uses the most recently returned slot.
- Units with a turret use two slots. A removed unit's slot comes back only after death cleanup (two frames later for `RemoveUnit`).

### Life-stage lists
Each slot has [Previous Unit](../reference.md#cunit-00) and [Next Unit](../reference.md#cunit-04), so it sits in one list at a time. The engine runs different processing for each list.
- Active, [First Unit Pointer](../reference.md#eud-628430): visible units. New units are inserted right after the head, so the head rarely changes.
- Hidden, [Hidden Unit List Head](../reference.md#eud-628428): loaded, hangared and in-production units. Interceptors and Scarabs are born here and move to the active list when launched.
- Revealer, [firstRevealer](../reference.md#eud-628434): Scanner Sweeps and Map Revealers.
- Per player, [firstPlayerUnit[0..11]](ref:eud-6283f8): separate from the life-stage lists, it threads one player's units by [Previous Player Unit](../reference.md#cunit-68) and [Next Player Unit](../reference.md#cunit-6c).
- [Unit Pool In-Use Count](../reference.md#eud-6283f0) is the number of slots outside the free list. Hidden, revealer and dying slots count too, so it differs from the visible unit count, and writes to it are ignored.

### Moving a node
The lists are doubly linked. Moving one node means fixing the old neighbors, the new neighbors and the node's own links all at once.
- A broken link left behind makes the engine skip units, visit one twice, or read a wrong slot and crash while walking the list.
- Take a node out from between two nodes and put it between two nodes. The engine fixes a head pointer only when the removed unit is that head, so a unit placed as another list's head leaves the head pointing at a dead slot when it dies. Taking out an end node likewise throws off the end the engine knows.

## Caveats
- **Write only real unit slot addresses into head pointers.** Other values are ignored, and writing `0` can make later reads keep showing `0`. When temporarily pointing First Empty Unit at another free slot, first check that the slot is really free.
- **An address read before creation belongs to another unit if another creation runs in between.** Values written into a free slot beforehand are overwritten on creation.
- **Walking only the active list misses loaded, hangared and in-production units.** Walk the hidden list separately. Interceptors and Scarabs show up in both lists in turn, so counting both counts them twice.
- **Remember where a moved node came from.** Put it back in its original list before `GiveUnits` or moving it again.
