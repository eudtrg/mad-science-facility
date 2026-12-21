# Remote Train and Move Orders That Keep Your Selection

## What the video shows
P1 keeps six Marines box-selected throughout.

- With the wrapper on via `[J]`, a distant Barracks is told to train and a Scourge to move, yet the selection panel at the bottom and the green selection circles stay on the six Marines, and right-clicking moves the Marines.
- With the wrapper off via `[K]`, the same commands move the selection that orders actually go to over to the Barracks. A right-click leaves the Marines standing and only moves the Barracks rally point. Turning the wrapper back on returns right-clicks to the Marines.

## Concepts
```
 inside this window's branch, sent as one QueueGameCommand bundle
   13 00 11      save the shared selection to hidden group 17
   09 01 <tag>   select one remote unit
   1F / 14 / 20  train · right-click move · cancel train
   13 01 11      restore group 17 to the shared selection
        │
        ▼ a few frames later every window processes it in the same frame, uninterrupted
 shared selection: 6 Marines → Barracks → 6 Marines
 screen selection: 6 Marines from start to finish
```

### ① Bundled commands — save, select, command, restore in one go
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md) · [Build queue](concepts/build-queue.md)

Commands are appended to [Network Buffer](reference.md#eud-654880) and sent up to [Network Buffer Used](reference.md#eud-654aa0). Inside a [Local Nation ID](reference.md#eud-512684) branch, the wrapper queues the four commands with a single `QueueGameCommand`. Turn packet processing runs one bundle straight through with no frame in between, so the shared selection from just before processing comes right back after the remote command.
- Restoring with a reselect packet grows with the number of selected units (1–12) and leaves room for the selection to slip between packets. The hidden-group save and restore is always 6 bytes regardless of unit count.
- The remote unit is picked by a 16-bit tag: `(unit slot index + 1) + [Uniqueness Identifier](reference.md#cunit-a5) × 2048`.
- Training lands in the building's [Build Queue 1](reference.md#cunit-98), and a move lands in the target unit's [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), in every window in the same frame.

```eps
function sendTrainSafe(u, unitType, slot) {
    if (isAliveUnit(u) == 0) return 0;
    if (unitType > MAX_TRAIN_UID) return 0;
    if (isValidHiddenSlot(slot) == 0) return 0;   // 10..17 only
    if (getQueueFreeBytes() < 13) return 0;
    bwrite(PKT_TRAIN_SAFE + 2, slot);             // 13 00 <slot>
    bwrite(PKT_TRAIN_SAFE + 12, slot);            // 13 01 <slot>
    wwrite(PKT_TRAIN_SAFE + 5, encodeUnitTag(u)); // 09 01 <tag>
    wwrite(PKT_TRAIN_SAFE + 8, unitType);         // 1F <unit>
    QueueGameCommand(PKT_TRAIN_SAFE, 13);
    return 1;
}
```

### ② Shared selection and screen selection — without the wrapper, the selection is hijacked
The group save, group restore and unit select commands all change only the per-player shared selection ([Player 1 Selection Group](reference.md#eud-6284e8)) and never the screen selection ([Current Player Selection](reference.md#eud-6284b8)).
- Sending only `09 01 <tag>` without the save and restore around it switches the shared selection to the remote building while the screen still shows the original units. The player's next right-click follows the shared selection and goes to the remote building's rally point ([Rally - Rally Coordinates](reference.md#cunit-f8)).
- The client's selection sender compares against the last list it sent and skips identical ones. Even re-dragging the same units sends no packet, so the hijack lasts until a restore.

### ③ Hidden hotkey slots — 17 is the safe upper limit
The hotkey group command (`0x13`) accepts not only the keyboard's `0..9` but also hidden slots `10..18`. But the [Hotkeyed Unit](reference.md#game-d70) table is `0x360` bytes per player (18 slots × `0x30`), so a player's own area is only `0..17`, and the last-used time table for hidden slots also has only 8 entries per player, `10..17`.
- Sending `18` makes a save wipe and overwrite the next player's group 0 (48 bytes), and a restore overwrite 2 bytes of the next player's slot-10 timestamp. So `17` is the highest slot that does not overlap user groups `0..9`, and `isValidHiddenSlot()` rejects everything outside `10..17`.
- When a player selects two or more units at once, the engine auto-saves that selection to the least recently used slot among `10..17`. It scans candidates from 17 down to 10 and switches only when the timestamp is smaller; all 8 timestamps start at `0`, so the first multi-select overwrites 17, then 16, 15 and so on, with 10 overwritten last. The `09 01` inside the bundle selects one unit, so no auto-save runs mid-bundle.

### ④ When the save stops — another player's unit is selected
The group save first clears the target slot's 48 bytes, then copies shared selection slots `0..11` from the front. If it meets a unit whose [Player ID](reference.md#cunit-4c) differs from the sending player, it does not just skip that slot but ends the whole save, dropping that unit and every slot after it. If slot 0 is already an enemy or neutral unit, the hidden slot stays empty, and the restore does nothing on an empty slot, so the `13 01 11` at the end of the bundle has no effect.

```eps
function hasOwnedSelection(playerId) {
    if (playerId >= 8) return 0;
    const base = SHARED_SEL_BASE + playerId * 48;    // Player 1 Selection Group
    if (isAliveUnit(dwread(base)) == 0) return 0;    // empty selection gives 0
    for (var k = 0 ; k < 12 ; k++) {
        const u = dwread(base + k * 4);
        if (u != 0) {
            if (isAliveUnit(u) == 0) return 0;
            if (bread(u + 0x4C) != playerId) return 0; // someone else's unit gives 0
        }
    }
    return 1;
}
```

## Caveats
- **Build packets only inside the owning player's branch.** [Network Buffer](reference.md#eud-654880) and [Network Buffer Used](reference.md#eud-654aa0) are the send buffer where this window stacks turn packets. Call `QueueGameCommand` only inside a [Local Nation ID](reference.md#eud-512684) branch, and change no variable shared by all players inside it.
- **Do not send when another player's unit or nothing is selected.** The hidden slot stays empty and no restore happens. The remote building stays in the shared selection so the hijack never clears, and the enemy or neutral unit the player was looking at drops out of the shared selection. Check that `hasOwnedSelection()` returns `1` before the wrapper; on `0`, skip that frame or defer to the next one.
- **Use slot 10 when the save and restore are split.** One bundle runs uninterrupted in the same turn, so 17 is enough. If `saveSelection()` and `restoreSelection()` run in different frames or turns, a multi-select such as a drag in between overwrites from 17 down and the wrong group comes back. In that case use `SAFE_SPLIT_SLOT` (`10`), restore a non-empty 17 once beforehand to stamp its last-used time, or switch to a single bundle. Slot 10 is only overwritten last, so repeated multi-selects will eventually overwrite it too.
- **Never use slot 18 or above.** It corrupts the next player's group 0 and slot-10 timestamp together. Do not remove the `isValidHiddenSlot()` guard or widen its range.
- **Stay under the send buffer limit.** Past [Network Maximum Buffer Size](reference.md#eud-57f0d8) (128–512 bytes), commands are silently dropped. Do not spam every frame; check the free space with `getQueueFreeBytes()` and send only when something changed.
