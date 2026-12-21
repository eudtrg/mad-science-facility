# Per-Unit 256-Color Team Colors

## What the video shows
P1's screen and P2's screen side by side. All three groups are P1-owned Siege Tanks and Marines (a Medic on the right). The left group is stock red, the middle uses slot 8 and the right uses slot 9.

- The same units are white (middle) and black (right) on P1's screen, cyan (middle) and gold (right) on P2's screen.
- Sweeping the color index (Live Sweep) switches them to blue, lime, purple, orange and more right away, then back to the starting colors.
- Tanks that switch to siege mode keep the color on both the body and the turret.

## Concepts
```
 ① Slot redirect        ── change only the sprite's player slot to 8-11 (the unit's owner stays)
        │
        ▼ every draw
 ② Palette index read   ── slot 8 or higher skips the extended color table
        │                  and reads the color entry's first byte as a tileset palette index (0-255)
        ▼
 ③ Local split          ── split only the color index by local player and each screen gets its own color
```

### ① Slot redirect — keep the owner, change only the painted slot
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- Write `8`-`11` (the P9-P12 slots) to the [Player ID](reference.md#csprite-0a) of the sprite that the unit's [Sprite](reference.md#cunit-0c) points to. The unit's own [Player ID](reference.md#cunit-4c) is untouched, so control, vision, the minimap dot and the selection circle still follow the original player.
- For units with a separate turret, such as the Siege Tank and Goliath, also change the sprite slot of the [Sub Unit](reference.md#cunit-70). Tell subunits apart by bit `0x10` of [Units.dat - Advanced Flags](reference.md#eud-664080) for that [Unit Type](reference.md#cunit-64).
- Morphs like switching to siege mode back up the old sprite's Player ID and restore it on the new sprite. With both the body and the turret set, the custom color survives the morph.
- To restore the original color, write the unit's Player ID back into the sprite slot.
- Skip units that are dead or dying ([HP](reference.md#cunit-08) `0`, [Main Order ID](reference.md#cunit-4d) `0`, or no sprite).

```eps
function setUnitColorSlot(u, slot) {
    const spr = dwread(u + 0x0C);                       // Sprite
    bwrite(spr + 0x0A, slot);                           // only the sprite Player ID goes to 8-11
    const sub = dwread(u + 0x70);                       // Sub Unit
    if (sub != 0) {
        const subUid = wread(sub + 0x64);
        if ((dwread(0x664080 + subUid * 4) & 0x10) != 0) { // global Advanced Flags table: subunit
            bwrite(dwread(sub + 0x0C) + 0x0A, slot);    // turret sprite too
        }
    }
}
```

### ② Palette index read — slots 8 and up skip the extended colors
Images with a team color mask read the parent sprite's Player ID every frame when drawn and compute the team color from it.
- On maps with extended colors (CRGB) enabled, slots `0`-`7` go through a precomputed extended color table, so editing the color table has no effect on them.
- With slot `8` or higher, that branch is skipped and the first byte of the 8-byte entry at `8 × slot` in [Unit Color Table](reference.md#game-2c86) is read as an index into the current tileset's 256-color palette. The other 7 bytes are not used for drawing.
- HD and SD build the color the same way and it shows on the next frame. No need to recreate the unit; changing one byte is enough.
- Indexes that stay the same color across all 8 tilesets: `255` (white), `0` (black), `128` (cyan), `135` (yellow), `117` (lime), `165` (blue), `156` (orange), `164` (purple).

### ③ Local split — only the color index differs per screen
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
Only the drawing path reads the color table; sync checks and combat logic do not.
- Every player writes the same slot number to the sprite Player ID.
- Split only the color entry's first byte by [Local Nation ID](reference.md#eud-512684), and the same unit is drawn with a different team color on each player's screen without desyncing.

```eps
// Global Unit Color Table (0x581D76): 8 bytes per slot, the first is the palette index
function setSlotPalette(slot, colorIdx) {
    if (slot >= 12) return;
    bwrite(0x581D76 + slot * 8, colorIdx & 0xFF);
}
function setLocalSlotPalette(slot, targetPlayer, colorIfMatch, colorIfOther) {
    if (dwread(0x512684) == targetPlayer) {             // Local Nation ID
        setSlotPalette(slot, colorIfMatch);
    } else {
        setSlotPalette(slot, colorIfOther);
    }
}
```

## Caveats
- **The color table is shared by the whole map.** Changing one slot's index changes every unit using that slot and every team-colored sprite owned by that player (P9-P12). On maps with neutral units, prefer the spare slots `8`, `9` and `10` over P12 (slot `11`). CRGB maps allow up to 4 colors at once (`8`-`11`); maps without CRGB allow up to 12 including unused slots.
- **Never split the sprite Player ID locally.** For P1-P11 units, combat logic does not read it, but for P12 neutral units hostility checks and retaliation orders do. Always write it in sync and split only the color table locally.
- **`GiveUnits` to P1-P8 makes the engine overwrite the sprite slot with the new owner.** Set it again after transferring. Transfers to P9-P12 keep the slot.
- **Some things do not change color.** In `Shift+Tab` ally/enemy color mode, custom colors are hidden behind the alliance colors (green, yellow, red). Effects without a team color mask, minerals and some fixed images do not change. Tileset-specific palette ranges give different RGB per tileset, and HD lighting can look a bit darker than SD.
- **Use only slots `0`-`11`.** Writes to the sprite Player ID field silently ignore 12 and above, while writing 12 or more to the color table overwrites memory past the table. No order or animation is requested, so no rock (left by calling a missing animation) appears. On death the unit's own death animation finishes in the custom color, while separate explosion sprites come out in default player `0` color.
