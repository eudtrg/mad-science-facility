# An HP Bar That Stretches on One Unit Only

## What the video shows
Two Zerglings are selected side by side. The on-screen text is the left HP bar's width and the left Zergling's HP.

- `[J]`: only the left Zergling's HP bar grows and shrinks; the right Zergling keeps its stock 19 pixels.
- `[K]`: as the left Zergling's HP changes, the long bar fills with green, yellow and red in proportion.
- `[L]`: restoring brings both bars back to 19 pixels.

## Concepts
```
 ① Sprite number 0     ── the HP bar width table is read at "number − 130", so it reads a writable cell in front of the table
        │  that cell = low byte of Sprites.dat - Image [455]
        ▼
 ② Box width on select ── the width is read once at selection to set the box (255 → 253 pixels)
        │
        ▼
 ③ Per-frame fill      ── the same cell is read again to change the width live inside the box (0 leaves one 3-pixel cell)
 ④ Two-byte write      ── the write check passes only when both 16-bit values are below 999
```

### ① Sprite number 0 — read a cell outside the width table
→ Concept card: [Images and iscript](concepts/iscript.md)
The HP bar width normally comes from [Sprites.dat - HP Bar Length](reference.md#eud-665e50). That read-only table only covers sprites `130` to `516`, but both the function that builds the HP bar on selection and the lookup that draws it every frame read one byte at the unit sprite's [Sprite ID](reference.md#csprite-08) minus `130`.
- With [Sprite ID](reference.md#csprite-08) at `0`, that position lands exactly on the low byte of cell `455` of [Sprites.dat - Image](reference.md#eud-666160), the writable table placed right before it.
- The sprite is found through the unit's [Sprite](reference.md#cunit-0c) pointer. Only the number changes and the main image is not rebuilt, so the unit looks the same.
- The value written to that cell becomes the HP bar width of units whose number is `0`.

```eps
// Cell 455 of the global Sprites.dat - Image table (read as the HP bar width of number-0 units)
function enableUnitScale(u, initialWidth) {
    const sp = dwread(u + 0x0C);           // the unit's sprite
    const prevId = wread(sp + 0x08);       // original sprite number, kept for restoring
    wwrite(sp + 0x08, 0);                  // Sprite ID = 0
    wwrite(0x666160 + 455 * 2, initialWidth); // write 255 before the unit is selected
    return prevId;
}
```

### ② Box width on select — write 255 first
The moment a unit is selected, the HP bar builder rounds the current width `b` to `max(19, b − (b − 1) % 3)` and fixes the HP bar box width and its centering position once.
- With `255` in the cell, the box is set to the maximum of `253` pixels. So write `255` before selection to be able to grow and shrink freely afterwards.
- The box width stays until the unit is selected again.

### ③ Per-frame fill — the width changes inside the box
The per-frame draw path reads the same cell again to fill the bar. Remaining HP of `66%` or more is green, `33`–`65%` yellow and under `33%` red, and the width is clipped to the box width set at selection.
- So after selection, writing `0`–`255` to the cell every frame changes the width live. Up to `253` pixels show on screen.
- The fill width has a minimum of `3` pixels (one cell), so writing `0` empties only the background bar and one cell at the left end stays.

### ④ Two-byte write — getting past the 999 check
The [Sprites.dat - Image](reference.md#eud-666160) write handler only applies a write to real memory when both 16-bit values of the 4-byte pair (cells `454` and `455`) are below `999`.
- The stock value of cell `455` is `868` (`0x0364`), so writing `231` or more into the low byte alone gives `0x03E7` (999) or more and is refused.
- Writing two bytes clears the high byte to `0`, so the whole `0`–`255` range goes through. The neighbouring cell `454` (`866`) is left untouched.

## Caveats
- **Everyone shares the one width cell.** Cell `455` is a global cell shared by all players and all units, so every unit with number `0` gets the same width. While it is changed, newly created desert doodad sprite `455` (stock image `868`) looks different, so always restore it to `868` afterwards.
- **Use only units whose number can be written back.** Direct writes to [Sprite ID](reference.md#csprite-08) only apply for `0`–`227`. Setting `0` works on every unit, but writing the original number back needs a unit whose stock number is `227` or less, like the Zergling (`159`) or Zealot (`201`). The Marine (`235`) and others cannot be restored directly.
- **The selection circle changes too, and the bar leans left.** Number `0` also reads [Sprites.dat - Selection Circle](reference.md#eud-665ac0) and [Sprites.dat - Selection Vertical Offset](reference.md#eud-665fd8) at `−130`, giving a 32-pixel circle (image `562`, vertical offset `0`). The box's left edge is fixed, so a narrower bar hugs the unit's left side. This circle is cleaned up properly on deselection, death and removal, and after restoring, selecting the unit again brings back the original bar and circle.
- **Avoid re-reading the main image while the number is `0`.** Restore the original number before running a transform or an order that reinitializes the unit.
