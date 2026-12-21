# Current order

> The number of what a unit is doing right now. Writing another number here gives any unit a stock order.

```
Unit created ──▶ order from Human / Computer Init Action
                │  when it finishes
                ▼
          queued order → otherwise Idle Order

Trigger writes Main Order ID ──▶ the unit runs that order
                                 step: Main Order State
                                 target: Order Target fields
```

### Main Order ID
[Main Order ID](../reference.md#cunit-4d) is an order number from 0 to 188. `0` is Die (dying).
- A new unit gets the order in [Units.dat - Human Init Action](../reference.md#eud-662268) if its owner is human, or [Units.dat - Computer Init Action](../reference.md#eud-662ea0) if computer.
- When that order ends, it goes through queued orders and AI decisions, then back to [Units.dat - Idle Order](../reference.md#eud-664898).
- Each frame, unit orders run before triggers. What a trigger reads is the value after that frame's processing.

### Main Order State
[Main Order State](../reference.md#cunit-4e) is the step within an order. Writing `0` here along with the order number starts the order from its first step.

### Targets an order reads
Many orders read [Order Target X](../reference.md#cunit-58) and [Order Target Y](../reference.md#cunit-5a), or [Order Target Unit](../reference.md#cunit-5c). Writing these along with the order number gives the order its target too.

### From birth
Right before `CreateUnit`, set that type's two Init Action fields to the wanted order and restore them in the same frame. The new unit is born with that order.

## Caveats
- **Writing `0` directly kills the unit with health left.** Deaths does not go up.
- **[Player ID](../reference.md#cunit-4c), Main Order ID, Main Order State and [Order Signal](../reference.md#cunit-4f) share one 4-byte word.** Mask the other fields when writing 4 bytes.
- **The two Init Action fields are shared by all players.** If not restored in the same frame, every unit of that type is born with the same order.
- **A dying unit can keep order 0 for several frames.** Guard one-time handling with another marker.
