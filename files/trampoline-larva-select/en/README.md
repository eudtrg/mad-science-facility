# Trigger-Driven Selection of a Mixed Squad

## What the video shows
- `[J]`: A moment after the SCV on the left is clicked, 6 Marines, Firebats and Tanks are selected at once. A right-click moves all 6 together.
- `[K]`: While the enemy Ultralisk on the right is clicked and viewed, the selection switches to the 6 friendly units. Right-clicking the enemy makes all 6 attack.

## Concepts
```
 ① Command card trampoline ── swap the selected unit's button set row to a 1-button array and redraw the card
        │                     card building calls Select Larva in the condition slot once (before the owner check)
        ▼
 ② Larva mark              ── dress the target units as larvae (35) linked to the lead unit for 1 tick
        │
        ▼
 ③ Proper selection        ── Select Larva gathers up to 12 marked units within ±128 px · selection packet · HUD update
        │
        ▼ next frame
 ④ Restore                 ── put type · link · HP · button set row back and redraw the status panel and card
```

### ① Command card trampoline — calls an action once without pressing a button
→ Concept card: [Command card](concepts/button-set.md)

A button's condition slot can also hold an action, as long as it is a stock button value. When the card is rebuilt, that action is called once as if it were a condition check.
- The card update ignores the owner and calls card building whenever the selected unit's [Button Set](reference.md#cunit-94) differs from [Current Button Set](reference.md#eud-68c14c).
- Card building runs each button's condition function first, and only then compares the lead unit's owner with this window's player to hide enemy buttons. So even with an enemy unit selected, an action placed in that enemy's button set row runs.
- The 1-button array has position 1, the larva icon (35), the Hatchery's larva select button action (`Select Larva`) in the condition slot, and a harmless cancel-targeting action in case the button is ever pressed.
- On the target player's screen only, set the [s_button Offset](reference.md#eud-5187e8) row for the lead unit's Button Set number to `{1, array, 0xFFFF}` and write `0xFFFF` to Current Button Set.

```eps
function initTrampoline() {
    dwwrite(ARR_LARVA + 0x00, 1 + 35 * 65536);    // position 1, larva icon
    dwwrite(ARR_LARVA + 0x04, ACT_SELECT_LARVA);  // condition slot: Select Larva
    dwwrite(ARR_LARVA + 0x08, ACT_CANCEL_SAFE);   // on press: cancel targeting (harmless)
    dwwrite(ARR_LARVA + 0x0C, 0);
    dwwrite(ARR_LARVA + 0x10, 674);
    return 1;
}
```

### ② Larva mark — dress the targets as larvae for 1 tick
→ Concept card: [Temporary unit type swap](concepts/type-swap.md), [Transport slots and subunits](concepts/transport-and-subunits.md)

The lead unit (rep) is the first slot of that player's row in [Player 1 Selection Group](reference.md#eud-6284e8) (48 bytes per player). It may be a single enemy. On all players alike, save each target's original values, then write `35` (larva) to [Unit Type](reference.md#cunit-64) and rep to [Connected Unit](reference.md#cunit-80). Save [HP](reference.md#cunit-08) too.

```eps
for (var j = 0; j < n; j += 1) {
    const u = markPtr[j];
    origType[j] = wread(u + 0x64);
    origConn[j] = dwread(u + 0x80);
    origHp[j] = dwread(u + 0x08);       // guard against the larva HP cap
    wwrite(u + 0x64, LARVA_UID);        // larva for 1 tick
    dwwrite(u + 0x80, rep);             // linked to the lead unit
}
```

### ③ Proper selection — the engine even sends the selection packet
`Select Larva` is the only action in the stock button action allow-list (127 entries) that calls the proper selection routine.
- Within `±128 px` of rep, it gathers up to 12 units whose Unit Type is `35`, whose Connected Unit is rep and that are not hidden ([Draw Flags](reference.md#csprite-0e) `& 0x20` is `0`).
- It does the selection circles, voice, sending the regular selection command packet (`0x63`) and the HUD update in one go.
- The receiving side only checks for nukes (`0x0E`) and skips the owner check for the first slot, so even a selection that started on one enemy is written into the real selection. That is why the mixed Marine/Firebat/Tank squad stays selected after the types are restored next frame.

### ④ Restore next frame — erase the larva traces
- On all players, restore type, link and HP. During the 1 tick at type `35`, Zerg HP regeneration clips current HP to the larva's max HP in [Units.dat - Max HP](reference.md#eud-662350) (`25 × 256`), so restoring HP is required.
- On the target player's screen, restore the button set row and write `1` to [Selection Status Refresh Flag](reference.md#eud-59723c) and `0xFFFF` to Current Button Set to redraw the status wireframes and the card at once.
- When the newly selected group's shown card number (the unit's [Button Set](reference.md#cunit-94) for one type, `244` for the default mixed card) differs from the row the trampoline was armed on (SCV `7`, enemy Ultralisk `39`), the trampoline is not called again during the internal card update.

## Caveats
- **Screen-side writes are for the target player only; unit-side writes run on all players.** The borrowed button array slot and s_button are global tables, while Current Button Set and Selection Status Refresh Flag are local UI. Swap and restore the button set row and write those two values only inside the target player's window, and run the type/link/HP marking and restore identically on all players. If a unit that normally uses the borrowed button array appears on your map, use another unused slot. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **A selection must exist, and only units within 128 pixels are gathered.** With an empty selection (rep is `0`), card building skips the condition functions. Distant squads must pass through for 1 tick with `MoveUnit` to update the spatial index. This long-range path and multiplayer with 2 or more players are not covered by the demo.
- **Block re-entry on the same row.** If the targets and the calling unit share a button set row, the trampoline may fire again. Filter out selecting a single unit of the same row, and selecting 2 or more on the default mixed row (`244`).
- **The type stays across a frame.** Unlike a normal type swap restored within the same trigger, the marked units are processed as larvae for that 1 tick. Restore everything at the very start of the next frame.
- **The portrait lingers once.** The larva's selection voice portrait plays once at the moment of firing. Selection circles, wireframes and the card come back next frame; the portrait returns to the original unit when the voice line ends or a new command is given.
