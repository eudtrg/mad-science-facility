# Temporary unit type swap

> Changing a unit's type number inside one trigger and changing it right back. It lends the unit actions that stock code only allows for other types.

```
Same frame, inside a trigger
  Unit Type ← borrowed type             e.g. Carrier → Reaver
      │
      ▼
  run stock actions / orders            ModifyUnitHangarCount · issue order · write a link
      │  handled with the borrowed type's Units.dat values and union field meanings
      ▼
  Unit Type ← original type
      │
      ▼ next frame
  unit processing sees only the original type · loads, links and orders stay
```

### Unit Type
[Unit Type](../reference.md#cunit-64) is one unit's type number (0–227). Stock code reads it on the spot and uses that number's Units.dat values and union field meanings.
- Each frame, unit processing runs before triggers. Restored within one trigger, the unit's own order and animation processing never sees the swapped type.
- Writing it directly leaves the raw HP, [Button Set](../reference.md#cunit-94) and unit count table unchanged. The Command condition result does not change either.

### Borrowed actions
- Hangar: turn a Carrier into a Reaver and run `ModifyUnitHangarCount`, and Scarabs get loaded. Actions that walk units one by one and check the type pick targets by the swapped type.
- Orders: orders and `MoveUnit` run during the swap are handled with the borrowed type's size, flags and order permissions, and the result stays after restoring.
- Union fields: fields whose meaning depends on type, like [Carrier/Reaver - In Hangar Count](../reference.md#cunit-c8) or [Resource - Resource Count](../reference.md#cunit-d0), are read and written with the borrowed type's meaning.

### Cleanup on death
Death cleanup reads union fields by the type at that moment. In the [Resource - Resource Count](../reference.md#cunit-d0) spot, a Pylon frees a power sprite, Ghost types see a nuke dot, and a Nuke Silo or Nydus Canal sees an attached nuke or exit partner and kills it too.
- If a value written while borrowing means something else to the original type, the trigger clears it before the unit dies.
- When a unit dies, the engine clears other units' [Order Target Unit](../reference.md#cunit-5c), auto-target, move target, Connected Unit, unit being built, add-on and rally unit fields, workers' harvest targets and projectile targets that point at it. It does not clear Sub Unit (`+0x70`), nuke, Nydus or Pylon links at `+0xD0`, or hangar links, so links borrowed through those must be cut by a trigger when the partner dies.

## Caveats
- **Restore within the same trigger.** If the unit dies or changes owner while swapped, unit counts and supply are taken off the borrowed type and drift; across a frame, unit processing runs as the borrowed type too.
- **Other units of the same type in the location are targets too.** Narrow targets by location and player.
- **Do not borrow between types with and without a turret.** [Sub Unit](../reference.md#cunit-70) stays as it is through the swap, so stock code reads a missing turret or skips an existing one.
- **Never write a number outside 0–227.** The game closes.
