# A Party Bar That Stays When You Click an Enemy

## What the video shows
- Stock: select a Marine, Firebat, Ghost and Medic to bring up the bottom party bar, then click the enemy Ultralisk. The party bar disappears and the Ultralisk's status panel takes its place.
- With the technique on: clicking the enemy Ultralisk leaves the 4-slot party bar in place. The Firebat (10/50) turns red and the Ghost (22/45) yellow on the wireframes, and one click on the Ghost icon selects the allied Ghost.
- At the end, restoring the original display function brings back the normal single-unit panel.

## Concepts
```
 ① Status function table ── two fields per unit type: check function and display function
        │ swap only the display function for an allowed no-op function
        ▼
 ② Skipped hide          ── switching to a single selection no longer hides the old party bar widgets
        │
        ▼
 ③ Live cards            ── each card keeps a member pointer and handles HP color and click-to-select
        │ when a member dies
        ▼
 ④ Death flush           ── original display function + per-frame check function + refresh flag hide the dead card
```

### ① Status function table — swap only the display function
[Unit Information](reference.md#eud-5193a0) is a global table with one 12-byte row per unit type (228 types). Each row holds a check function (+4) that decides whether to redraw the status panel and a display function (+8) that draws it.
- The EUD write validator does not tell the two fields apart and checks both against the same allow-list tag. So an allowed check function that takes no arguments and does nothing can go into the display function field. At this call site the caller cleans up the argument stack, so the different argument count does not throw the stack off.
- The stock check function of the 83 normal combat unit types is registered with the wrong allow tag. Once overwritten, writing the original value back is silently skipped and memory does not change. The display functions of all 228 types and the no-op function all have proper tags.
- So normally only the display function is swapped and the check function is left alone. That keeps a full restore possible at any time.

```eps
// Global Unit Information table: 12 bytes per type (+4 check function, +8 display function)
function enableGhostPartyPanel(uid) {
    if (uid >= 228) return 0;
    const addr = 0x5193A0 + uid * 12 + 8;
    const orig = dwread(addr);      // original display function, kept for restoring
    dwwrite(addr, FN_STATUS_NOOP);  // allow-listed no-argument no-op function
    return orig;
}
```

### ② Skipped hide — a single selection cannot clear the old party bar
→ Concept card: [Command card](concepts/button-set.md)
The routine that switches to a single selection leaves hiding the previous widgets to the display function. With a no-op display function, the 12 party card widgets from the multi-selection stay, and so do the member unit pointers each card holds.
- The portrait and the command card are drawn on a different path, so they switch to the newly clicked unit normally.
- Right after a single selection the engine always shows the large wireframe on the left again. The party cards are drawn on top of it.

### ③ Live cards — HP colors and one-click switching
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- Each render frame, a card reads the current [HP](reference.md#cunit-08) through its pointer and paints the wireframe green, yellow or red. Member HP changes show up right away even while an enemy is selected.
- A mouse click hits the card before the large wireframe behind it. The card sends the standard synced selection command for that member.
- The status function table and [Selection Status Refresh Flag](reference.md#eud-59723c) only drive the local status panel UI, and the actual selection changes through a standard synced command, so multiplayer sync does not break.

### ④ Death flush — hide dead cards first
Once a member dies and its [Sprite](reference.md#cunit-0c) is freed, clicking its card follows an empty pointer and crashes. So check every frame that the members are alive, and flush as soon as even one dies.
- Alive means: the unit pointer exists, [Main Order ID](reference.md#cunit-4d) is not `0` ([Die](reference.md#dat-orders-0)), and HP and sprite are not `0`. It is caught on the frame the unit enters the death order.
- The flush writes the original display function back, also writes an allowed check function that redraws every frame for owned units into the check function field, and sets [Selection Status Refresh Flag](reference.md#eud-59723c) to `1`. Even with an ally selected whose HP equals party slot 0, the dead party bar hides on the next frame.

```eps
function isPartyUnitAlive(u) {
    if (u == 0 || bread(u + 0x4D) == 0) return 0;          // missing · death order (Die)
    if (dwread(u + 0x08) == 0 || dwread(u + 0x0C) == 0) return 0; // HP 0 · sprite freed
    return 1;
}
function flushGhostPartyOnDeath(uid, origDisplayFn) {
    dwwrite(0x5193A0 + uid * 12 + 8, origDisplayFn);       // restore display function
    dwwrite(0x5193A0 + uid * 12 + 4, FN_CHECK_OWNED_LIVE); // per-frame check for owned units
    bwrite(0x59723C, 1);                                   // request a status panel refresh
}
```

### Restoring
To end the locked party bar, write only the original display function back and set [Selection Status Refresh Flag](reference.md#eud-59723c) to `1`. On the next refresh the normal single-unit panel with kill count and attack/armor icons returns. Read the original display function at start-up for every ally and enemy type that may be single-selected.

## Caveats
- **Status functions apply to the whole unit type.** When any player's unit of that type is single-selected, the HP numbers, kill count and attack/armor upgrade icons are not shown. The portrait and command card stay normal.
- **Skipping the death watch crashes the game.** If a locked member dies and its sprite is freed, clicking its icon or Shift/Ctrl-clicking inside the panel dereferences an empty pointer. Check every frame that members are alive and flush the moment one dies.
- **The flush changes the check function too.** Normal combat unit types cannot get their original check function back, so after a flush the check function stays as the per-frame one.
- **The back shows through between columns 1 and 2.** The large wireframe that reappears after a single selection peeks through the narrow gap between the first and second party card columns. Columns 3 to 6 do not overlap it.
- **An empty selection means re-selecting the party.** Clicking empty ground leaves no unit selected, and the engine hides every status widget and resets the layout.
