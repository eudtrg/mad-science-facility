# Units You Cannot Click but Can Command by Hotkey

## What the video shows
- On the left, stock Marines and a wall of six Zealots; on the right, Marines and a Zealot wall made with this technique. The left Marines are blocked by the wall and go around; the right Marines walk straight through theirs. The drag box catches only the left units.
- Not one of the three right-side Marines is caught by a mouse drag, but pressing `1` selects all three and they walk where they are ordered.
- Four Zealots are created mixed in the same frame. Only the left two (stock) are caught by a drag; the right two are not.

## Concepts
```
 ① Subunit bit at creation ── set the type's advanced flag 0x10 right before CreateUnit and restore it at once
        │                      the engine treats it like a turret and leaves it out of the position search list
        ▼ from then on
 ② Unit outside the list ── clicks, drags, unit collision and location triggers only search this list, so they miss it
        │
        ▼ to control it
 ③ Hotkey group tag     ── a tag written into a hotkey slot is selected by the number key without the list
 ④ Count compensation   ── counts and supply not added at creation are subtracted at death, so add them up front
```

### ① Subunit bit at creation — keeps the unit out of the position search list
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

While creating a unit and putting it on screen, the engine sees the subunit bit `0x10` in that type's [Units.dat - Advanced Flags](reference.md#eud-664080), treats the unit as a part attached to a parent like a tank turret, and skips registering it in the position search list.
- Even with `0x10` restored in the same tick, later movement updates and removal first check whether the registration index is valid and return early. The unit stays outside the list for good.
- Because the bit is already restored, units of the same type created afterwards register, get selected and collide as usual.
- Read [First Empty Unit](reference.md#eud-628438) right before `CreateUnit` to get the new unit's address; if the value is unchanged afterwards, creation failed.

```eps
function spawnUnselectableNoCollide(uid, owner, loc) {
    if (owner >= 8 || isSafeSpawnTarget(uid) == 0) return 0; // reject stock turrets/buildings
    const addr = 0x664080 + uid * 4;  // that type's entry in the global Units.dat Advanced Flags table
    const prev = dwread(addr);
    const u = dwread(0x628438);       // First Empty Unit: the new unit's address
    dwwrite(addr, prev | 0x10);       // set the subunit bit
    CreateUnit(1, uid, loc, owner);
    dwwrite(addr, prev);              // back to the original 4 bytes in the same tick
    if (dwread(0x628438) == u) return 0;
    return u;
}
```

### ② Unit outside the list — left out of clicks, drags and collision
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

Mouse clicks, drag-box selection, and ground unit collision and push-apart all look only for units in the position search list.
- So this unit is never caught by clicks or drags, and it does not block the path of other units (stock or made the same way). It is not cloaked or invisible; it shows on screen as usual.
- The terrain walkability check still applies, so it cannot cross cliffs or water.
- Collision drops out one way only. When this unit walks into a wall of stock units that are in the list, collision from the stock units' side is still checked.

### ③ Hotkey group tag — recall and command it with a number key
Recalling a hotkey group does not go through the position search list. It decodes the tag in the hotkey slot straight into a unit address, checks only owner, hidden state and whether the unit can be multi-selected, and loads it into the selection array ([Player 1 Selection Group](reference.md#eud-6284e8)).
- The tag is `(unit slot index + 1) + generation × 0x800`. The generation is that slot's [Uniqueness Identifier](reference.md#cunit-a5).
- P1's group 1 is 12 four-byte slots starting at the fixed cell `0x57FE90` inside the global [Hotkeyed Unit](reference.md#game-d70) table.
- The hotkey table is a synced area every player keeps identical. Every machine selects the same unit, and right-click move and attack orders run as usual. It behaves the same in single player, multiplayer and replays.

```eps
function assignToHotkeyGroup1(slotIdx, u) {
    if (slotIdx >= 12 || u < CUNIT_BASE || u >= CUNIT_END) return 0;
    if (bread(u + 0x4D) == 0 || dwread(u + 0x08) == 0 || bread(u + 0x4C) != 0) return 0;
    const idx = (u - CUNIT_BASE) / CUNIT_STRIDE;     // unit slot index
    const tag = (idx + 1) + bread(u + 0xA5) * 0x800; // Uniqueness Identifier in the high bits
    dwwrite(0x57FE90 + slotIdx * 4, tag);            // P1 group 1 cell of the global Hotkeyed Unit table
    return tag;
}
```

### ④ Count compensation — add up front what death will subtract
A unit created with `0x10` set is not added to unit counts or supply at creation. But once the bit is restored, dying or being removed subtracts it as usual.
- Per type, [All Unit Counts Table](reference.md#game-3234) and [Completed Unit Counts Table](reference.md#game-5cf4), and per player, [Current Unit Count (Incl. Incomplete)](reference.md#game-2cf4) and [Current Unit Count (Completed)](reference.md#game-2d24), drop by `1` per unit.
- Supply used drops by that type's [Units.dat - Supply Used](reference.md#eud-663ce8) value from its race's field ([Zerg Control Used](reference.md#game-3084), [Terran Supply Used](reference.md#game-3114), [Protoss Psi Used](reference.md#game-31a4)). Removing two Firebats lowers the unit counts by `2` and the supply field by `4`.
- Adding the same amounts right after creation brings them back to exactly 0 at death. The per-player totals are adjusted only when the type's [Units.dat - Group Flags](reference.md#eud-6637a0) has `0x08`, and supply goes to the field matching the race bit in the group flags (`0x01` Zerg, `0x02` Terran, `0x04` Protoss).

## Caveats
- **Advanced flags are shared by that type for every player.** Restore the original 4 bytes in the same tick, right after `CreateUnit`. Exclude turrets that have `0x10` from the start and buildings, which occupy tiles and cannot be multi-selected.
- **Without compensation, unit counts go below 0.** When two such units die, the per-type total and per-player total underflow, and the completed count eats into the share of existing stock units. On maps that use `Command` conditions or supply, compensate right after creation.
- **Location triggers and enemy auto-targeting miss it too.** Triggers that search by location, such as `Bring`, `Order`, `KillUnitAt` and `RemoveUnitAt`, cannot see the unit. To remove or command it, use location-free `KillUnit` and `RemoveUnit` or control it directly by address.
- **Only multi-selectable units can be recalled by hotkey.** The recall checks owner, hidden state and multi-selectability again, so another player's unit or a hidden unit is not selected even if its tag is written.
