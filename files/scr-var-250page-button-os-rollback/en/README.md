# A Multi-Page Command Card Only One Player Sees

## What the video shows
P1's window, using the custom command card, is on the left; P2's window, using the stock card, is on the right. Both select a Marine.

- The left Marine card is a 9-button first page; the right is the stock 6-button Marine card.
- On the left, slot 7 opens page 240 and targeting Patrol makes the Marine patrol while the on-screen text shows `Page #0` and the card returns to the first page. Pressing slot 8 on the first page then opens `Page #248`, where Hold is pressed.
- After pressing Back and then `[J]`, the stock Marine card returns without reselecting, and the stock Stop button works. Pressing `[J]` again brings the 9-button custom card straight back, and slot 9 opens page 241. Meanwhile P2 on the right uses Hold from the stock card.

## Concepts
```
 s_button Offset (250 rows, each with button count · array address)
   rows 0, 230–248 ──▶ button arrays in the image object table area (320 KB spare space)
   row 249 = sentinel ── array address 1 (read fails) / 0 (normal empty row)
        │
        ▼ the card commit step walks all 250 rows
   any read fails ──▶ restore the whole table from the stock cards saved at boot (custom arrays stay)
   all OK         ──▶ copy and use the custom arrays

 ② Page flip ── stock change-card action, no packet, instant buttons keep the page · targeting buttons return to the default card
 ③ Current Button Set = 0xFFFF on every tick that changes the table
```

### ① Button storage — 320 KB in the image object table area
→ Concept card: [Command card](concepts/button-set.md)

The stock image object table area (first entry [prev](reference.md#cimage-00), 64 bytes × 5000 from `0x52F568`) is 320 KB that can be read and written but is not used for actually drawing sprites or images. Put button arrays here and point rows of [s_button Offset](reference.md#eud-5187e8) at them.
- The card commit step reads a row's button count (1–9) and array address, then reads `count × 20` bytes 4 bytes at a time and copies them into engine-side memory. So with 9 buttons (180 bytes) laid out back to back, the 4th button crossing a 64-byte boundary and the 7th crossing a 128-byte boundary still come through intact.
- Put only values found in stock buttons into a button's condition and action. For empty buttons, use the do-nothing action of the stock Cancel button instead of `0` so tooltips and clicks do not crash. Use ordinary command strings for text IDs to avoid tooltip out-of-range on pages above 228.
- Of the 250 rows in total, rows 0–248 (249 rows) are for custom use. The demo links 4 button arrays to 20 rows: 0 and 230–248.

```eps
function writeVarButton(addr, pos, icon, reqFn, actFn, reqVar, actVar, enaStr, disStr) {
    if (addr < 0x52F568 || addr + 20 > 0x57D768) return 0;  // inside the 320 KB only
    if (actFn == 0 || reqVar > 255) return 0;
    dwwrite(addr + 0,  pos + icon * 65536);
    dwwrite(addr + 4,  reqFn);
    dwwrite(addr + 8,  actFn);
    dwwrite(addr + 12, reqVar + actVar * 65536);
    dwwrite(addr + 16, enaStr + disStr * 65536);
    return 1;
}
```

### ② Page flip — in this window only, with no packet
The change-card action used by the stock build menu (Basic Buildings) and Cancel buttons, given an action value below `250`, writes that value to an internal temporary page number and switches the card at once without sending a network packet.
- Pressing an instant button such as Hold keeps the current page. Targeting buttons such as Patrol return to the unit's default card (the first page in the demo) when you click a target or cancel. So slot 8 on the first page also has a button that goes to page 248.
- With an action value of `250` or more, the temporary page number returns to its default (`228`) and the card goes back to the selected unit's default card. Putting `250` on the Back button (slot 7) avoids getting stuck on an empty high page right after switching back to stock.

### ③ Sentinel row 249 — 4 bytes switch between stock and custom
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The card commit step walks rows 0–249 of [s_button Offset](reference.md#eud-5187e8), and if reading the array address of even one row fails, it restores the entire engine-side table from the stock card snapshot saved at boot. The custom arrays the map wrote are not erased by even a byte.
- Reserve the last row, 249 (the fixed row `0x519394` in the table), with a button count of `1`, and toggle only its 4-byte array address between `1` (an unreadable address) and `0` (a normal empty row). All 249 custom rows go back to stock in one frame, or spread out again from the custom arrays still in place.
- The old engine-side button arrays are freed right before a commit, so on every tick that changes [s_button Offset](reference.md#eud-5187e8), also write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) so the card is rebuilt from the new arrays at once. That way nothing reads freed memory and crashes.
- These tables are used only by this window's UI path. Change them inside a [Local Nation ID](reference.md#eud-512684) branch and P1 can use the custom card while P2 uses the stock card with no desync.

```eps
function flushCommandCard() {
    SetMemoryX(CUR_BUTTON_SET, SetTo, 0xFFFF, 0xFFFF);  // Current Button Set
}

function setSentinelVanillaRollback(enableVanilla) {
    if (enableVanilla != 0) dwwrite(SENTINEL_ADDR + 4, 1);  // row 249 array address: back to stock
    else                    dwwrite(SENTINEL_ADDR + 4, 0);  // spread the custom cards again
    flushCommandCard();  // rebuild the card in the same tick
}
```

## Caveats
- **Change it only inside this window's branch.** For a different card per player, write only inside a [Local Nation ID](reference.md#eud-512684) branch, and never feed values read from [Current Button Set](reference.md#eud-68c14c) into synced trigger conditions or death-value branches. Doing so desyncs at once.
- **Return to the default page before switching back to stock from a high page.** Switching to stock while on pages 228–248 leaves the temporary page number as is, so an empty page can show. Use action value `250` on the Back button, or reselect the unit right after switching.
- **Use only safe button values.** Never put `0` as the action — use the empty action — keep condition values at `255` or less, and use ordinary command strings for text IDs.
- **Commands that can be sent are stock actions only.** Even with a custom page open, the command packets actually sent are only those produced by stock button actions.
