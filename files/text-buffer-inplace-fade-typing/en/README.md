# Steady Aligned Typing and In-Place Color Waves

## What the video shows
- Top comparison: a center-aligned line reprinted as each letter is added, the stock way, jitters left and right. Below it, a center-aligned line and a right-aligned line with Korean text stay fixed in their final position from the start and reveal one character at a time.
- Bottom comparison: a rainbow color wave line and a blue-to-white fade line flow color letter by letter without ever being printed again.

## Concepts
```
 Display Text (13 lines × 218 bytes) ──▶ the renderer reparses it from the start every frame
        │
 ① Line slot          ── set Next Display Text Line (0–10) before printing to place the line in a chosen slot
 ② Color byte         ── changing the 1-byte color code before a letter shows on the next frame
 ③ Hide code 0x14     ── width measurement skips 0x14 as zero width and adds the letters after it
        │               drawing stops at 0x14 → same width, only the front part is drawn
        ▼
 ④ Per-character push ── move 0x14 back one UTF-8 character at a time
```

### ① Text buffer and line slots — lines reread every frame
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

[Display Text](reference.md#eud-640b60) is 13 lines × 218 bytes. Lines `0..10` are the normal 11-line ring, `11` is the right-side line and `12` is the bottom error line; the last byte of each line (`[217]`) is NUL. The renderer rereads the buffer from the start every frame with no cache, so editing buffer bytes without calling `DisplayText` again shows up on the next frame.
- [Next Display Text Line](reference.md#eud-640b58) is the ring position the next print goes to and the slot drawn as the top line.
- To place a line in a fixed slot, write the slot here right before `DisplayText`, and set it back to `0` right after printing.

### ② Color bytes — color fades without reprinting
Plant a color byte before every letter of the string and print it once. From then on, overwriting only the color bytes each frame changes each letter's color. No line shifts and no flicker.

```eps
function setLineColorByte(line, offset, color) {
    if (line >= 13 || offset >= 217) return 0;
    const base = 0x640B60 + line * 218;
    if (bread(base) == 0) return 0;                  // leave expired empty lines alone
    if (color < 0x02 || color > 0x1F || color == 0x05) return 0;
    if (color >= 0x09 && color <= 0x0D) return 0;    // non-color control codes
    if (color >= 0x12 && color <= 0x14) return 0;
    if (color == 0x1A) return 0;
    bwrite(base + offset, color);
    return 1;
}
```

### ③ Hide code 0x14 — same width, only the front is drawn
Center alignment (`0x13`) and right alignment (`0x12`) first measure the full pixel width up to the line end (NUL) to choose the start X.
- Width measurement treats `0x14` as zero width and adds every letter after it.
- Actual drawing looks `0x14` up as a glyph, finds it below the font's first character code (`0x20`), and stops right there.
- So while the letters after `0x14` remain in the buffer, the total width does not change by a single pixel, and only what is in front of `0x14` is drawn. `0x0B` cannot be used instead, because width measurement adds a glyph width for it.

Print the sentence once with `\x14` placed right after the alignment code (`\x13` or `\x12`).

### ④ Per-character push — one character at a time, never broken
Drawing looks at the first UTF-8 byte and advances 1 to 4 bytes at once. Overwriting the middle of a 3-byte Korean character with `0x14` makes it skip all 3 bytes, breaking the character and undoing the hide. So instead of overwriting a character, pull the next character forward by 1 byte and move `0x14` to the spot right after it. The original width and characters stay intact.

```eps
const lead = bread(base + cur + 1);       // first byte of the next character
var step = 1;
if (lead >= 0xF0 && lead < 0xF5) step = 4;
else if (lead >= 0xE0 && lead < 0xF0) step = 3;
else if (lead >= 0xC2 && lead < 0xE0) step = 2;
var i = 0;
while (i < step) {                         // pull one character forward by 1 byte
    bwrite(base + cur + i, bread(base + cur + 1 + i));
    i += 1;
}
cur += step;
bwrite(base + cur, 0x14);                  // hide code goes after that character
```

### Line lifetime
`DisplayText` records an expiry time on this window's clock, `max(50 × bytes, 4000)` ms after printing, based on the whole string's byte length (color codes, alignment codes and UTF-8 included). Padding to 216 bytes gives 10.8 seconds; 217 bytes gives 10.85 seconds. On expiry, the engine clears only the line's first byte to `0` to hide it.

## Caveats
- **Use only `0..10` for [Next Display Text Line](reference.md#eud-640b58).** The renderer uses this value directly as a line index, so `11` and `12` draw text from another line on the top row, and `13` or more reads outside the array.
- **Keep `0x05` and non-color control codes out of the palette.** `0x05` locks the color to the end of the line, so every later color code is ignored. `0x00`, `0x01`, `0x09..0x0D`, `0x12..0x14` and `0x1A` break or hide the line, so do not use them either.
- **Do not write to expired lines.** The expiry time cannot be changed by EUD, and an expired line only has its first byte zeroed. Writing to such a line makes it show for one frame and vanish because its expiry time has already passed, so check the first byte before writing. To keep a line longer than 4 seconds, pad the tail with zero-width color codes (`\x02`) (216 bytes give 10.8 s, 217 bytes 10.85 s), or before it expires, pin the slot and reprint in the same frame, then restore the current colors right away.
- **The sentence must fit on one line.** The `0x14` hide does not carry over to an auto-wrapped next line, so keep the sentence within one line's width and 216 bytes, and put `0x14` after the alignment code. When a normal chat message arrives, the ring position advances by one and the screen lines shift up one row.
- **It is a per-window local buffer.** Both addresses are client-side render buffers, so chat and expiry times can differ per player. Use values read here, or the push function's return value, only to update this window's text; never feed them into units, resources or shared branches.
