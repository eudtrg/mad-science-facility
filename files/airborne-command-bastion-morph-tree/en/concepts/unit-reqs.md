# Requirement table

> Short condition lists that decide whether a unit can be built or morphed. Change the conditions and you change what can be made, and from where.

```
Unit type ──▶ Units.dat - Dat Requirement Offset (start position in the table)
                │
                ▼
          Unit Reqs data:  [unit, condition, condition, …, 0xFFFF]
                │  all pass
                ▼
          build / morph allowed
```

### Unit Reqs data
[Unit Reqs data](../reference.md#eud-514178) is a list of 2-byte values. An entry starts with a unit number, then its conditions, and ends with `0xFFFF`.
- Example conditions: `0xFF02 x` current unit is x, `0xFF05` is landed, `0xFF01` or, `0xFF0E` hangar count cap check, `0xFF0B` not an SCV constructing a building (always true for other units).
- Unit requirements have their own handler. Order, research, tech use and upgrade requirements use other tables and another handler.

### Units.dat - Dat Requirement Offset
[Units.dat - Dat Requirement Offset](../reference.md#eud-660a70) is where each unit type's entry starts in the table.
- It is read again on every check. Point it at another entry and the next check uses that entry; `0` makes the check fail.
- It starts filled with `0xFFFF`, and the first check fills in the whole table's positions. Values written before that are overwritten.

### Growing an entry
The table has no spare room. When more conditions make an entry longer, repack it together with neighboring entries and fix the start positions of the moved entries. Units whose entries drop out can no longer be made.

## Caveats
- **Shared by all players.** Changing an entry changes that unit's conditions for every player.
- **Values written on the game's first frame can be overwritten.** Write them from frame 2 on.
- **Units already in production do not re-check conditions when they finish.** They complete anyway.
- **Passing the conditions and the button color are separate.** A blocked unit's button can still look enabled.
