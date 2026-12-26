# Squads That Queue Past Eight Shift Orders

## What the video shows
- A stock Vulture keeps getting Shift waypoints but visits only 9 and stops. A registered Vulture visits all 20 waypoints of the same circuit in order.
- Three registered Marines kill 14 Probes placed in a left-right zigzag in the order they were clicked, then go to the rally point queued last at the top.
- A Vulture holding one move plus 24 Shift orders drops them all with a single normal right-click and turns to the new destination. After a Vulture with a full queue is killed, a newly created Vulture also finishes a 14-waypoint queue normally.

## Concepts
```
 Shift queue input
        │
        ▼
 ① Limit check      ── rejected when the queue count is 8 or more (stock limit 8)
        │               registered units are reset to 0 each time they reach 7
        ▼
 ② Real order list  ── orders are attached to the unit's linked list separately from the count,
        │               then popped in turn
        ▼
 ③ Cancel / death   ── ignores the count, walks the whole list and releases everything
                        drops all new commands and orders once the global order pool is 90% full
```

### ① Limit check — reset a single count byte
→ Concept card: [Current order](concepts/current-order.md)

The routine that accepts a human player's Shift-queued orders rejects a new order with "queue full" only when [Order Queue Count](reference.md#cunit-84) is `8` or more. When a registered unit's count reaches `7` or more, reset it to `0` so it passes just this check.
- Clearing [Orders.dat - Highlight Button](reference.md#eud-664ec0) to `0xFFFF` to stop the count from rising also works, but it breaks button highlighting and applies to every player. This method changes no global table and unlocks only the chosen units.
- It does not write `0` unconditionally every frame; it resets only at `7` or more, leaving the normal count of idle units or units with 6 or fewer queued orders alone.

```eps
function unlockUnitQueueOnce(u) {
    if (isAliveUnit(u) == 0) return 0;
    if (bread(u + OFF_QUEUE_COUNT) >= QUEUE_RESET_THRESHOLD) { // 7 or more
        bwrite(u + OFF_QUEUE_COUNT, 0);
        return 1;
    }
    return 0;
}
```
`tickManagedQueues()` calls this every frame for each registered unit (up to 12 by default) and clears slots of dead units on its own. The alive check only reads [Main Order ID](reference.md#cunit-4d), [HP](reference.md#cunit-08) and [Sprite](reference.md#cunit-0c).

### ② Real order list — queued orders survive the reset
When the engine takes an order, it attaches a real order node to the end of the unit's doubly linked list separately from the count, and pops the head node each time an order finishes. Even after the count goes from `7` back to `0`, the 20-plus waypoints, chained target fire and final rally already queued all run in order.

### ③ Cancel and death — walk the whole list and release
A normal right-click cancel and unit death both ignore the count, walk the entire real list and release every node. If subtracting would take the count below `0`, it is clamped to `0`, so it never wraps to `0xFF`.
- Once the global 2,000-slot order pool reaches 90% (1,800), the engine stops accepting new orders. The pool never runs dry and crashes, and in the meantime Shift-queued orders and immediate commands like move and attack are dropped for every unit.

## Caveats
- **Register only heroes or small squads.** Once the global order pool reaches 90%, other units stop taking any commands too. Do not apply it to every unit.
- **It only works for orders the stock game lets you Shift-queue.** [Orders.dat - Can Be Queued](reference.md#eud-665700) is not changed, so it applies to orders that already queue: move, targeted attack, attack-move, hold, repair, heal, transport unload and so on.
- **Clear the count before removing unregistered units.** When round cleanup removes a unit that hit the stock limit of 8 with `RemoveUnit`, reset its count to `0` with `clearQueueCount(u)` first.
- **Do not touch the internal order list pointers.** The only field written is the 1-byte [Order Queue Count](reference.md#cunit-84); everything else is alive-check reads.
