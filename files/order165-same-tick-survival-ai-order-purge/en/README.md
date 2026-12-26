# Computer Units Cut Loose from Their AI

## What the video shows
- Act 1: in a computer Terran base, the control group on the left keeps following its AI, while the SCV, Barracks, Siege Tank (with turret) and Marine on the right stay in the computer's ownership but come loose from the AI.
- Act 2: five P1 units are drag-selected, assigned to hotkey group 1 and given six Shift right-clicks to queue a route. Within one frame the whole queue is cleared and they stop in place, with the selection and group 1 still intact.
- Act 3: the detached SCV, Marine and tank get fresh move orders, then all four, including the Barracks, are destroyed in combat. Every one of them disappears normally.

## Concepts
```
 frame T      triggers        ── give the target the Scarab self-destruct cleanup order (165)
                │
 frame T+1    order phase     ── ① all queued orders returned + 4 AI links released
                │                main order becomes 0 (Die), no-orders bit set
                │                (the actual removal is deferred to the next frame)
                ▼
 frame T+1    trigger start   ── ② replace order 0 with a restore order and clear the no-orders bit
                │
                ▼
 ③ AI-free computer unit ── owner, selection, hotkeys and turret intact; the AI never takes it back
```

### ① Scarab self-destruct order — cleanup now, removal next frame
→ Concept card: [Current order](concepts/current-order.md)
[Fatal (Scarab)](reference.md#dat-orders-165) (`165`) runs immediately in the first order branch.
- It returns every Shift-queued order node, in order, to the 2,000-entry global pool and sets [Order Queue Count](reference.md#cunit-84) to 0. Those queued nodes are out of reach for EUD, but the engine empties them for you.
- It changes the main order to [Die](reference.md#dat-orders-0) (`0`) and sets the no-orders bit (`0x1000`). Right after that it calls the engine's AI release routine, which clears all four AI structures (military, worker, building and guard) from their pools and lists and zeroes the AI pointer.
- The second order branch has no handler for order 0, though, so the real removal routine does not run until the next frame.

### ② Revive at the start of triggers — the gap inside one frame
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
In that gap, at the very start of the same frame's triggers (before any `MoveUnit`, `KillUnit` or `Bring` trigger), write the restore order to [Main Order ID](reference.md#cunit-4d), `0` to [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85), and clear the no-orders bit in [Status Flags](reference.md#cunit-dc).
- Since removal never ran, the selection array ([Player 1 Selection Group](reference.md#eud-6284e8)) and hotkey array ([Hotkeyed Unit](reference.md#game-d70)) are left untouched.
- The subunit propagation bit is off when switching to order 0, so the Siege Tank turret ([Sub Unit](reference.md#cunit-70)) survives too.
- If no restore order is given, the type's [Units.dat - Human Init Action](reference.md#eud-662268) is used (`2` if it is empty; buildings usually get [Nothing 2 (Normal)](reference.md#dat-orders-23)). To halt a moving squad in place, pass [Stop](reference.md#dat-orders-1) (`1`) and it decelerates and stops right away.

```eps
// Frame T: record the unit in the marking array and give it the Scarab self-destruct cleanup order
function requestOrder165Purge(u, restoreOrd) {
    if (isSafeForOrder165Purge(u) == 0) return 0;
    var ro = restoreOrd;
    if (ro == 0) ro = getHumanIdleOrder(u);              // Units.dat - Human Init Action
    purgePtrs[purgeCount] = u;
    purgeRestoreOrd[purgeCount] = ro;
    purgeCount += 1;
    bwrite(u + 0x4D, 165);                              // Main Order ID: Fatal (Scarab)
    return 1;
}
// Frame T+1, start of triggers: revive only marked units whose order is 0
function rescuePurgedUnits() {
    for (var i = 0; i < purgeCount; i++) {
        var u = purgePtrs[i];
        if (u != 0 && dwread(u + 0x0C) != 0 && bread(u + 0x4D) == 0) {
            bwrite(u + 0x4D, purgeRestoreOrd[i]);       // Main Order ID: restore order
            bwrite(u + 0x4E, 0);                        // Main Order State
            bwrite(u + 0x85, 0);                        // Order Queue Timer
            dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFEFFF); // clear the no-orders bit
        }
        purgePtrs[i] = 0;
    }
    purgeCount = 0;
}
```

### ③ The AI never takes it back — the owner never changes
The computer AI order handler and `Send All Units on Strategic Suicide Missions` (`Suic`) handle only units whose AI pointer is nonzero. A unit whose AI pointer is 0 stays computer-owned and may pass through [Guard (Normal)](reference.md#dat-orders-2) to show the [Script (Computer)](reference.md#dat-orders-156) idle state, and [Guard (Computer)](reference.md#dat-orders-160) or `Suic` never picks it up again. `Send All Units on Random Suicide Missions` (`SuiR`) sends every unit owned by that player, so detached units are sent along too.
- Unlike handing the unit to a spare player with `GiveUnits` and back, the owner never changes, so the original owner and its production and upgrade state stay as they were.
- Detached units can freely take new commands. When they later die in combat, the AI pointer is already 0, so nothing is freed twice and they disappear normally.

### ④ Filter before inserting — units that cannot process orders
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)
Order 165 only works properly on a unit that can process orders. Block these before inserting it:
- Incomplete, disabled (`0x400`), inside a building or transport (`0x20`, `0x40`), already under no-orders (`0x1000`), or already on order 0 or 165.
- Any nonzero [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124).
- In the hidden unit list starting at [Hidden Unit List Head](reference.md#eud-628428).
- Record every unit given order 165 in a separate marking array, and on the next frame revive only units that are in that array and on order 0. That keeps you from reviving some other unit that truly died in combat in between.

## Caveats
- **Run the revive before every other trigger.** If the revive code comes after standard triggers such as `MoveUnit` or `KillUnitAt`, the order-0 state counts as dead for that frame and those actions skip the unit.
- **For half a frame the unit looks like it is dying.** Right after order 165 runs, the engine briefly treats the target as dying, so bullets may miss it and enemies may drop aggro. The area's AI strength value comes back when it is recalculated every 60 frames.
- **Never touch the AI pointer or queued-order head fields directly.** Reading or writing either one directly stops trigger execution. This technique lets the engine clean them up, so neither field is touched and not a single byte of the global data tables changes.
- **Some units must be excluded.** Do not use it on units carrying a powerup or units in the middle of constructing or morphing, nor while the queued-order pool is exhausted.
