# A Unit That Ignores Orders and Survives at Zero HP

## What the video shows
The acts play in order, and `[J]`, `[K]` and `[L]` replay each act.

- `[J]`: Two Zealots are attacked by three Marines and a Firebat. The stock Zealot on the left dies; the locked Zealot on the right takes no orders and keeps standing and drawing fire even after reaching 0 HP. Once unlocked, it walks away still at 0 HP.
- `[K]`: A Defiler casts Consume on one Zergling twice in a row; the Zergling lives and the Defiler just gains energy. Hit by a Queen's Spawn Broodling, two Broodlings appear but the Zergling is still there.
- `[L]`: A Zergling unlocked first dies normally to `KillUnit`.

## Concepts
```
 Order Queue Count ← 20
        │
        ▼ whenever a new order is inserted
 ① Order insertion gate ── at 8 or more, only asks whether the current order can be interrupted
        │                   normal idle/move/attack orders say "no" → every new order is rejected
        │                   user commands and the engine's death order (Die) pass the same gate
        ▼
 ② Zero-HP undying     ── the death order is blocked, HP stays 0, later damage exits early at HP 0
        ▼
 ③ Undying after unlock ── set the count back to 0: orders get through again, undying stays
```

### ① Order insertion gate — one count blocks every order
→ Concept card: [Current order](concepts/current-order.md)

[Order Queue Count](reference.md#cunit-84) counts Shift-queued orders whose [Orders.dat - Highlight Button](reference.md#eud-664ec0) is not `65535`. When it is `8` or more, the engine's order insertion checks whether the current [Main Order ID](reference.md#cunit-4d) can be interrupted instead of taking the new order. Normal idle, move and attack orders return false there, so while the value is `8` or more, no new order gets in.
- Right-click move, stop, hold and attack-move are all ignored.
- No global data is touched; only one byte of one unit is written. Other units and players are unaffected.

```eps
function lockOrderQueue(u) {
    if (isUnitPresent(u) == 0) return 0;
    bwrite(u + 0x84, 20);   // Order Queue Count: 8 or more rejects new orders
    return 1;
}

function unlockOrderQueue(u) {
    if (u == 0 || dwread(u + 0x0C) == 0) return 0;
    bwrite(u + 0x84, 0);    // accept orders again
    return 1;
}
```

### ② Zero-HP undying — the death order is stopped at the same gate
When the engine kills a unit, it inserts the [Die](reference.md#dat-orders-0) order through the same insertion routine.
- Even when the first lethal hit drops [HP](reference.md#cunit-08) to `0`, the death order is rejected. Later hits take the `HP == 0` early exit at the start of damage handling, so HP never goes negative and the kill score does not rise further.
- The invincible flag stays off, so enemy auto-targeting does not let go. Enemies keep shooting this unit.
- [Use Ability (Consume)](reference.md#dat-orders-145), [Use Ability (Spawn Broodling)](reference.md#dat-orders-121) and lifetime expiry all call the same death routine inside, so the unit survives those too. Consume gives the Defiler `+50` energy whether or not the target dies, so one Zergling can recharge it over and over.

### ③ Undying after unlock — controllable again at 0 HP
Setting [Order Queue Count](reference.md#cunit-84) back to `0` after HP has already reached `0` lets user orders through again. The `HP == 0` early exit in damage handling keeps working, though, so the result is a freely controllable undying unit.

### Unlocking all at once
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

For round cleanup, walk from [First Unit Pointer](reference.md#eud-628430) along [Next Unit](reference.md#cunit-04) and reset every live unit whose [Order Queue Count](reference.md#cunit-84) is `16` or more to `0`.

## Caveats
- **Use a lock value of 16 or more; `20` is recommended.** If the unit already has up to 8 Shift-queued orders, the count drops as they are popped and must still stay at `8` or more.
- **Always unlock before killing or removing.** While the value is `8` or more, calling `KillUnit` rejects the death order and leaves the unit alive and visible, and calling `RemoveUnit` leaves the unit hidden as a ghost. Write `0` right before.
- **Do not use `HP > 0` to check whether a unit exists.** A zero-HP undying unit has [HP](reference.md#cunit-08) `0` and would be judged dead. Check that [Main Order ID](reference.md#cunit-4d) and [Sprite](reference.md#cunit-0c) are both nonzero instead.
- **Change only the count.** Do not read or write the actual queue ([Order Queue Head](reference.md#cunit-74)), [AI Data](reference.md#cunit-134), or the sprite's [Elevation Level](reference.md#csprite-0d) and [Draw Flags](reference.md#csprite-0e).
