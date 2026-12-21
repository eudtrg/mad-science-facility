# Black-and-White Video Played on the Ice Floor

## What the video shows
A black-and-white video drawn in tiles plays across the whole floor of an Ice tileset map. A Dropship and two Wraiths fly over it, with four beacons along the bottom. The on-screen text shows the playback state and the scene number (out of 64).

- `[J]` toggles play and pause. On a paused scene the air units keep flying.
- `[K]` plays in reverse, `[L]` returns to the original ice floor.
- Moving the Dropship onto the beacons at the bottom gives the same controls.

## Concepts
```
 ① Off-map film           ── at build time, turn 64 scenes into tiles and lay them behind the original floor in the terrain section (MTXM)
 ② Pre-explored           ── fill MASK's 65536 bytes with 0, and keep overwriting the fog repaint counter with a high value
        │
        ▼ every frame
 ③ Width and screen tile  ── widen the map width to 1280 and move only the screen tile X by 20 per scene
                             terrain is drawn by tile coordinates, units by pixel scroll, so only the floor changes
```

### ① Off-map film — 64 scenes laid behind the original floor
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

The MTXM section loader reads up to 131072 bytes (65536 tiles) into the terrain buffer regardless of the DIM area.
- At build time, each 80×48 brightness frame, one screen's worth (20×12 tiles), is split into 4×4 blocks, and each block becomes whichever of the Ice tileset's 700 tiles has the smallest error.
- The 64 scenes are laid side by side starting at row 7 as seen with a map width of 1280 (`20 × 64` scenes). They sit behind the original 128×64 floor; with the film, the total is 65280 tiles (130560 bytes).
- Right after load, tile preparation only walks the original map area (128×64). So each of the 344 unique tiles used in the film is placed once on an invisible row inside the map (row 56). Without this, tiles missing from the display table crash the game.

### ② Pre-explored — the film area starts explored
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
- The MASK section loader also writes up to 65536 bytes into the tiles' explored/fog cells regardless of DIM size. Filling all 65536 bytes of MASK with `0` opens everything, including the off-map film, as brightly explored from load time.
- When [Fog of War Update Counter](reference.md#eud-51ce98) reaches 0, the engine repaints fog over all `width × height` tiles and the film goes dark. Overwrite it with `100000` on every pass to stop the repaint.

### ③ Width and screen tile — only the floor flips, units stay
Terrain drawing finds its place in the terrain buffer as `map width × screen tile Y + screen tile X`. Units and sprites get their screen position from the local pixel scroll ([glScrollPixelX](reference.md#eud-62848c), [glScrollPixelY](reference.md#eud-6284a8)).
- With the video on, set [MapSize](reference.md#game-e4) to width `1280` and height `51`. Height 51 is a virtual height that is at least the film start row + 12 while respecting the 65536-tile total and the minimap bounds.
- Write `scene number × 20` to the X of [Screen Tile Position](reference.md#game-e0) and the film start row `7` to its Y. Moving only X by 20 per scene leaves units in place and flips the floor video smoothly. Play, pause and rewind all just change the scene number.
- Keep the screen tile Y at a small fixed value (7). The row range used to collect sprites for drawing runs from `max(0, Y−4)` to `min(map height−1, Y+screen tile height+4)` based on the screen tile Y, so if it moves, on-screen units drop out.
- To return to the original floor, set MapSize back to 128×64 and write the current pixel scroll divided by 32 to the screen tile position.

```eps
// Globals: 0x57F1D4 MapSize, 0x57F1D0 Screen Tile Position (low 2 bytes X, high 2 bytes Y)
function applyVideoFrame() {
    dwwrite(0x51CE98, 100000);                               // Fog of War Update Counter: no repaint
    if (active == 1) {
        dwwrite(0x57F1D4, videoW + videoH * 65536);          // width 1280, height 51
        dwwrite(0x57F1D0, curFrame * 20 + startRow * 65536); // X = scene × 20, Y = 7
    } else {
        dwwrite(0x57F1D4, origW + origH * 65536);            // original 128×64
        const tx = dwread(0x62848C) / 32;                    // glScrollPixelX
        const ty = dwread(0x6284A8) / 32;                    // glScrollPixelY
        dwwrite(0x57F1D0, tx + ty * 65536);
    }
}
```

## Caveats
- **Map size and the fog counter are synced; the screen tile is local.** MapSize and Fog of War Update Counter are state shared by every player's game simulation, so in multiplayer every player must write the same values on the same frame. Screen Tile Position and the pixel scroll read when restoring are per-player local screen state ([Local branches and multiplayer sync](concepts/local-vs-sync.md)).
- **Air units only.** While the video is on, off-map tiles are unwalkable and ground movement reads outside the height table. Do not place or move ground units, and do not create new units. Create air units and beacons at start, in the original 128×64 state, and always keep them above the virtual height 51 (`y < 1632`) so the sprite row lists are not corrupted.
- **SD graphics (`F5`) only.** In HD mode the game freezes the moment the width is widened to 1280.
- **Respect the map size conditions.** To stay within the minimap table, the long side must be `64`, `96` or `128`, and both `(virtual height − 1) × map width + film width − 1 < map width × map height` and `(map height − 13) × film width + map width + 8 ≤ 65536` must hold. A 128×64 map allows up to 64 scenes. During playback, the minimap's white screen rectangle is pushed right by the scene number.
- **Built for a 4:3 screen.** It assumes a 20×12-tile screen and a camera aligned to tile edges, so on a widescreen the neighboring scene can show. Fog repaint is stopped, so anywhere once revealed stays bright.
