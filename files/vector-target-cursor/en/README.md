# A Targeting Cursor Opened and Closed by Triggers

## What the video shows
One Marine with no energy goes through three scenes.

- Two-step aim: the targeting cursor opens by itself; clicking a start point plants a flag and a second cursor opens at once. Clicking a direction drops 5 blasts one after another along the line between the two points.
- Force cancel: with the cursor open, the Marine gets hit, and the cursor closes without ESC or a right-click.
- Ground vs unit split: with the attack cursor, clicking empty ground teleports the Marine there; with the cursor that opens next, clicking an Ultralisk strikes that enemy.

## Concepts
```
 ① Open   ── unit's button set row → 1-button array (condition = Use Tech or Attack action)
        │      redrawing the card calls it once, entering targeting mode; the card becomes 229 (cancel targeting)
        ▼ player click
 ② Split  ── a unit order if there is a target, a ground order if not, sent as a normal command
        │      the trigger reads only the resulting order and target fields
        ▼ when needed
 ③ Close  ── targeting card (229) row → 1-button array with the cancel targeting action
```

### ① Opening the cursor — enters targeting mode without a button
→ Concept card: [Command card](concepts/button-set.md)

Put a stock button action in a button's condition slot and have the card redrawn, and card building calls that action once.
- Overwrite an unused button array slot with a 1-button array and put the Use Tech action (`UseTech`, value `12`) or the Attack action (`Attack`) in the condition slot. The on-press action is cancel targeting, so even a press only cancels.
- With [Techdata.dat - Energy Cost](reference.md#eud-656380) of Infestation (tech 12) lowered to `0`, ordinary units with no energy can open the Use Tech cursor.
- On the target player's screen, point the Marine's [s_button Offset](reference.md#eud-5187e8) row at that array and write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c).
- Entering targeting mode, the engine switches the card to `229` (`0xE5`, the cancel targeting card), so the swapped Marine row is not called again next frame. On the next frame, if Current Button Set is not `0xFFFF`, restore the original row and write `0xFFFF` once more to tidy up the card.

```eps
var cur = dwread(CUR_SET) & 0xFFFF;
if (pendUnit == 1 && cur != 0xFFFF) {             // cursor opened: restore the row
    writeButtonRow(savedRow, rowUa, rowUb, rowUc);
    refreshCommandCard();
    pendUnit = 0;
}
if (armSeq != lastSeq) {                          // new open request (synced value)
    lastSeq = armSeq;
    if (armKind == KIND_TECH) {                   // row → trampoline
        writeButtonRow(savedRow, 1, ARR_TECH, 0xFFFF);
        refreshCommandCard();
        pendUnit = 1;
    }
}
```

### ② Ground vs unit split — just read the resulting order
→ Concept card: [Current order](concepts/current-order.md)

When the player clicks the map, the engine splits it into a unit order or a ground order depending on whether there is a target, and sends it as a normal command.
- A ground click with the Use Tech cursor (tech 12) becomes order 6 ([Ignore (Normal)](reference.md#dat-orders-6)).
- With the attack cursor, empty ground becomes [Attack Move](reference.md#dat-orders-14) and a unit becomes [Attack Unit (Normal)](reference.md#dat-orders-10) or [Attack](reference.md#dat-orders-8).
- All players detect the click with the same trigger by reading [Main Order ID](reference.md#cunit-4d), [Order Target X](reference.md#cunit-58)/[Order Target Y](reference.md#cunit-5a) and [Order Target Unit](reference.md#cunit-5c) (`0` for empty ground), instead of the window-local Current Button Set.
- The two-step aim is made by reopening the cursor as soon as the first click is read.

```eps
const ord = bread(hero + 0x4D);
const tx = wread(hero + 0x58); const ty = wread(hero + 0x5A);
const tp = dwread(hero + 0x5C);
if (ord == 6 && (tx != stopX || ty != stopY)) {
    // handle the click (ord, tx, ty, tp), then stop with an in-place Move
}
```

### ③ Force close — closes the cursor without ESC
While aiming, the card on screen is `229`. On the target player's screen, when Current Button Set is `0xE5`, set row 229 in the [s_button Offset](reference.md#eud-5187e8) table (fixed entry `0x5192A4` of that global table) to a 1-button array with the cancel targeting action and redraw the card. The engine closes targeting and returns to the unit's card. Once the card is neither `229` nor `0xFFFF`, restore row 229.

## Caveats
- **Open and close only in the target player's window.** The cursor is local UI, so in multiplayer swap rows only inside the target player's branch. Decide when to open and close from synced values so every window follows the same sequence; the unit orders sent by clicks are synced normally by the engine. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **A unit must be selected.** With nothing selected, card building does not run and the cursor does not open.
- **Overwrite the resulting order as soon as you read it.** The order from a click runs one frame before triggers. Overwrite it right away with an in-place `Move` so the unit does not move or fire.
- **The three borrowed button array slots belong to other units.** If a unit that normally uses one of those arrays appears on your map, use the button array slot of another unused unit.
- **Infestation's zero energy cost applies to the whole map.** Tech energy costs are a global table shared by all players.
