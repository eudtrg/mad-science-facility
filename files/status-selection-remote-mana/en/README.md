# A Status Panel and Portrait Detached from Control

## What the video shows
- `[J]`: With a 0-energy High Templar selected, a remote mana unit is slipped in. The status panel shows only the Templar, yet the Psionic Storm button opens the targeting cursor.
- `[K]`: With 2 Marines selected, the bottom status slots switch to 4 other units. Right-clicking still moves the 2 Marines.
- `[L]`: With 1 Marine selected, the status panel and portrait switch to a Battlecruiser within one frame. The selection circle and control stay with the Marine.

## Concepts
```
 Current Player Selection (selection shown in this window)
        │  copied only when Selection Status Refresh Flag is 1
        ▼
 statusScreenSelection (12 status slots) ── ① written values stay
        │
        ├─▶ ② spell mana check   looks only at the 12 slots' energy       → remote mana
        ├─▶ ③ 12-slot panel      redraws when HP/type caches differ        → remote panel
        └─▶ ④ portrait           with the refresh flag, skips clip wait   → one-frame split

 commands go to Player 1 Selection Group (the real selection) → what you see and what you control split
```

### ① Status selection list — written once, it stays
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The routine that recopies the 12 status slots [statusScreenSelection](reference.md#eud-597208) from [Current Player Selection](reference.md#eud-6284b8) returns on its first line when [Selection Status Refresh Flag](reference.md#eud-59723c) is `0`. As long as the player does not change the selection, written pointers are not overwritten frame to frame.
- All five places this technique uses (the 12 status slots, the two refresh flags, the shown selection and [Displayed HP](reference.md#eud-6ca94c)) are this window's local UI state.
- The selection commands really go to is [Player 1 Selection Group](reference.md#eud-6284e8), and changing the status panel does not touch it.

### ② Remote mana — opens the targeting cursor with another unit's energy
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

The mana check for spell buttons and hotkeys walks the 12 status slots in order and compares only each unit's [Energy](reference.md#cunit-a2) with the cost, without looking at unit type or owner. With a single unit selected, the status panel draws only that one unit.
- So putting a remote battery unit with enough mana in the second slot shows only the 0-mana caster on screen while the spell button opens the targeting cursor ([Current Button Set](reference.md#eud-68c14c) becomes `0xE5`).
- Use only a battery that is alive, has only the completed bit set and the loaded/disabled bits clear in [Status Flags](reference.md#cunit-dc) (`& 0x461` equals `0x001`), and has [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) and [Maelstrom Timer](reference.md#cunit-124) all at `0`.

```eps
function injectRemoteBattery(battery) {
    if (isRemoteBatteryReady(battery) == 0) return 0;
    if (bread(STATUS_REFRESH) != 0) return 0;          // a pending copy would overwrite it
    if (dwread(CLIENT_SEL) == 0 || dwread(CLIENT_SEL + 4) != 0) return 0;  // single selection only
    dwwrite(STATUS_SEL + 4, battery);                  // second status slot
    return 1;
}
```

### ③ Remote 12-slot panel — splits the group you see from the group you control
With 2 or more units selected, the 12-slot panel update compares each status slot's HP with the [Displayed HP](reference.md#eud-6ca94c) cache and its unit type with a separate type cache, and redraws the wireframes of slots that changed right away.
- Write other units into the status slots and the panel shows them, while right-click commands go to the original group in [Player 1 Selection Group](reference.md#eud-6284e8).
- The compare loop skips slots whose value is `0`. When reducing or clearing slots, write `0xFFFFFFFF` to Displayed HP of the first live slot to force a mismatch, so empty slots hide at once.

### ④ Instant portrait split — no waiting for the clip to end
When [Portrait Refresh Flag](reference.md#eud-68ac74) is nonzero and the previous portrait unit differs from the lead status unit, the portrait update switches to the new portrait within one frame instead of waiting for the playing clip to end (up to about 60 frames).
- With a single unit selected, put the target unit in the first slot of [Current Player Selection](reference.md#eud-6284b8), set both refresh flags to `1` and Displayed HP to `0xFFFFFFFF`.
- On the next frame, after the copy is done ([Selection Status Refresh Flag](reference.md#eud-59723c) back to `0`), restore only that first slot to the original unit. The selection circle and control stay on the original unit; only the status panel and portrait show the target.

```eps
function triggerInstantRemoteStatus(target) {
    if (isStatusUnitAlive(target) == 0) return 0;
    if (dwread(CLIENT_SEL) == 0 || dwread(CLIENT_SEL + 4) != 0) return 0;
    dwwrite(CLIENT_SEL, target);           // restored to the original unit next frame
    bwrite(STATUS_REFRESH, 1);
    bwrite(PORTRAIT_REFRESH, 1);
    dwwrite(DISPLAYED_HP, 0xFFFFFFFF);     // force a redraw
    return 1;
}
```

## Caveats
- **This is a local, screen-only technique.** It does not affect other players' screens or the game itself, but feeding values read from these addresses into synced branches such as unit creation or orders desyncs the game.
- **Remote mana does not actually cast the spell.** The targeting cursor, command card button conditions and sending the targeted command all pass. But a normal left-click cast is canceled: right after the server puts the order on the real selected caster, the unit's energy is rechecked in unit processing, which runs before triggers in the same frame. What works is opening the cursor, entering Shift-queued input while moving, and unlocking button conditions remotely.
- **Clear dead remote units every frame.** Remote units placed in the status slots are not in the real selection, so the engine does not empty their slots when they die or are removed. Clicking such an icon after the death animation ends and its [Sprite](reference.md#cunit-0c) is freed crashes on a null reference. At the very start of each frame's trigger run, read all 12 slots (excluding slots read as `0` from the liveness check), replace each dead pointer with the real selection's unit in the same slot if that one is alive or `0` otherwise, then resync with both flags at `1` and Displayed HP at `0xFFFFFFFF`.
- **Writing `0` to a selection slot freezes its reads at `0`.** After writing `0` to a [Current Player Selection](reference.md#eud-6284b8) or [statusScreenSelection](reference.md#eud-597208) slot, EUD reads of that slot return `0` until a valid unit address is written again. Never write `0` to the shown selection, and when cleaning up, overwrite with the matching slot's unit if it is alive.
- **Mind write widths and update conditions.** Both flags are 1-byte fields and the examples use `bwrite` (the engine's write handler applies only the low byte). Status slots take only `0` or an exact unit start address; addresses in the middle of a unit or invalid ones are ignored. The portrait flag only works when the lead unit really changes to a different unit, and to keep right-click control while the panel shows other units, the shown units must include at least one commandable unit owned by the local player.
