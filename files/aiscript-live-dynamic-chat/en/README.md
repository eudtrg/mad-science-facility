# Player Chat Messages Assembled In-Game

## What the video shows
Representative units of P1 to P4 stand near the top of the screen, and chat lines pile up below them. The status text shows the number of lines sent, the next sender and the number of map string slots used (0).

- Pressing `[J]` shows a green-body chat line in P1's (your own) name, filled with live numbers such as a line counter, the current frame, a Marine's hit points and minerals.
- Each `[K]` press switches the sender P2 → P3 → P4 → P1, with that player's unit coordinates and count in the text. Each name has its team color; the body is sky blue from others and green from yourself.
- Pressing `[L]` prints three lines sent in the same frame, in order. One line mixes several color codes, Korean text and the literal characters `100% %s%d%n`.

## Concepts
```
 AIScript pointer ──▶ [aiscript.bin body | header table … "PB3F" start offset][empty tail 24,574B]
                                                     │                         ▲
 ① Assemble a line in the tail   0x27 · 2B jump offset · UTF-8 text · 0  ───────┘
 ② Borrow a name to run          "PB3F" start → tail slot → RunAIScript → restore at once
        │
        ▼ next frame
 ③ 0x27 runs                     real chat (team color · name · body color · send sound) → jump to stop (0x24)
 ④ Several lines in one frame ── the line called last prints first
```

### ① Assemble a line in the tail — uses the empty space after the stock body
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

The buffer behind [AIScript pointer](reference.md#eud-68c104) is allocated as `0x15260` bytes: the file size `0xF262` plus `0x6000`, rounded down to a 4-byte boundary. The zero-filled tail left after the file contents is `0x5FFE` (24,574) bytes.
- This technique leaves the stock body alone and uses only the first 8KB of the tail as a ring of 32 slots × 256 bytes.
- One line is `0x27` (debug), a 2-byte jump offset, the text and a closing `0`. Text is appended up to 250 bytes per slot and cut beyond that.
- The text can mix ASCII, color codes (`0x02` to `0x1F`), UTF-8 Korean bytes and live numbers turned into decimal digits.

```eps
// Write the 0x27 head (opcode + 2-byte stop offset) into a new ring slot
function beginChat() {
    if (ready == 0 && initDynamicChat() == 0) return 0;
    activeSlot = stopOff + 4 + ringIdx * SLOT_STRIDE;
    ringIdx = (ringIdx + 1) & (SLOT_COUNT - 1);   // 32-slot ring
    curLen = 0;
    const dst = aiBase + activeSlot;
    bwrite(dst, 0x27);                            // debug
    bwrite(dst + 1, stopOff & 0xFF);              // where to jump after printing
    bwrite(dst + 2, (stopOff / 256) & 0xFF);
    bwrite(dst + 3, 0);                           // empty text for now
    return 1;
}
```

### ② Borrow a name to run — points the `PB3F` start offset at the tail for a moment
`RunAIScript` lets 21 names, `PB3F` among them, through before checking whether the owner is a computer. So it runs whether sent to a human, computer or empty slot.
- At the moment of the call the engine copies `PB3F`'s start offset into the new AI thread. Restoring the 4 header bytes on the very next line still leaves the tail to run next frame.
- The stock header is not aligned to 4 bytes, so read and write it 1 or 2 bytes at a time.
- The chat sender is the trigger's current player. Switch to the target player right before the call and switch back right after.

```eps
function sendChat(player) {
    if (ready == 0 || activeSlot == 0 || player >= 8) return 0;
    bwrite(aiBase + stopOff, 0x24);                 // rewrite the stop anchor every time
    bwrite(aiBase + activeSlot + 3 + curLen, 0);    // rewrite the closing 0 every time
    const patchAddr = aiBase + pb3fEntry + 4;       // 4-byte "PB3F" start offset
    bwrite(patchAddr + 0, activeSlot & 0xFF);
    bwrite(patchAddr + 1, (activeSlot / 256) & 0xFF);
    bwrite(patchAddr + 2, (activeSlot / 65536) & 0xFF);
    bwrite(patchAddr + 3, 0);
    var prevCp = getcurpl();
    setcurpl(player);
    RunAIScript("PB3F");
    setcurpl(prevCp);
    // In the same flow, restore the 4 bytes at patchAddr from the saved originals
    return 1;
}
```

### ③ `0x27` runs — a debug opcode calls real chat
Even in the retail build, `0x27` (debug) calls the real chat receive function with no debug or cheat check. Its text base is always the `aiscript.bin` buffer, so it has to run from the tail.
- The chat formatter reads the sender's name from the 96-byte UTF-8 name table and prints it with the official team color, body color (`\x07` green for yourself, `\x02` sky blue for others) and send sound.
- The body is passed as a `%s` argument, so format characters such as `%s`, `%d` and `%n` print as plain text without crashing. It also skips the control-character filter, so inline color codes and Korean text stay intact.
- Right after printing, `0x27` jumps to the unsigned 16-bit offset written in the bytecode. Put a single `0x24` (stop) byte in the tail before `0xFFF0` and jump there, and the thread that printed the chat ends at once and returns its slot. If the jump offset points at the `0x27` itself, it repeats the same line forever.

### ④ Several lines in one frame — the line called last prints first
`RunAIScript` inserts the new thread at the front of the active list, and next frame the list runs front to back. Calling several lines in the same frame prints the last one first.
- To show a one-frame batch top to bottom, call the lines in reverse, last line first.

## Caveats
- **Some inputs end the game.** The AI script interpreter crashes at once on player number 8 or above (P9 to P12), text with no closing `0`, or an offset past the buffer. `sendChat()` blocks `player >= 8` and rewrites the stop anchor and closing `0` on every call.
- **Every client calls it in the same frame.** AI threads come from a 100-slot pool shared by all players. Calling it inside an `IsUserCP()` or `getuserplayerid()` branch desyncs the game. When all 100 slots are taken, new lines are silently dropped without a crash and the slots come back next frame.
- **The pointer value differs per client.** `aiscript.bin` is loaded after `stat_txt.tbl`, whose size differs by language pack, so the number in [AIScript pointer](reference.md#eud-68c104) differs per window. Use it only for offset math and zero checks, never in death counts or synced conditions.
- **Restore the `PB3F` header on the line right after the call.** If you forget, other triggers or computer players running `PB3F` will run the tail too. The ring has 32 slots, so sending more than 32 lines in one frame overwrites earlier slots that have not printed yet.
- **The name comes from the 96-byte name table.** Editing the old 36-byte [Player Name](reference.md#player-0b) does not change the chat name. Sending as an empty slot prints the line with no name, as `: message`.
