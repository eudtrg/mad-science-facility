# Battlefield Ground That Swaps Mid-Fight

## What the video shows
- `[J]`: The ground under fighting ground units changes wholesale from grass → crater → river → stone path. The units keep fighting in the same spots. The on-screen text is the theme currently shown.
- `[K]`: Eight scenes of rippling terrain cycle through an off-map area. It shows up lit even though no Map Revealer was placed.
- `[L]`: The original grass terrain comes back.

## Concepts
```
 At build time (CHK)
 ① Row interleave      ── put the same row of four themes side by side in one row of MTXM; write MASK as 65,536 zero bytes
        │
        ▼ in game (synced across all players)
 ② Widen the map       ── MapSize width 64→256, height 128→32 → four themes line up across one row
        │
        ▼ per window (local)
 ③ Shift the screen tile ── push only Screen Tile Position X by scene number×64 to change just the ground image
        │
 ④ Off-map scenes      ── widen to 512 to show 8 scenes in already-lit cells outside the loaded range
```

### ① Row interleave — load four themes side by side at build time
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

A build plugin reads the four scenes stacked vertically in a 64×256 source map and lays out a new map file.
- The output map size (DIM) is set to 64×128. With a long side of 128, the minimap stays at 1×.
- Rows 16–31 (source rows 43–58) put the four scenes side by side in cells 4,096–8,191, 256 cells (64×4) per row.
- Off-map cells 8,192–16,383 get an 8-scene wave, 512 cells per row. The terrain tiles ([Pointer to "MTXM" map tile data](reference.md#eud-5993c4)) become 32,768 bytes (16,384 cells).
- MASK is written as 65,536 bytes, all `0`.

### ② Widen the map — four themes line up across one row
Terrain drawing, visible tile updates and fog brightness all read the tile array as `screen tile Y × map width + screen tile X`.
- In game, set the low 2 bytes (width) of [MapSize](reference.md#game-e4) to `256` and the high 2 bytes (height) to `32`, and the interleaved four themes line up across a single row. Cutting the height to 32 keeps it within the fog texture buffer.
- Where walking units are blocked by terrain and how they pathfind are set by the original layout at map load (width 64) and stay the same even when the width changes. Where units can stand, where buildings can be placed, ground height and vision follow the tile flags counted at the new width. So rows 16–31 where units stand must have the same walkable terrain in both the original layout and scene 0 at width 256 (cells 4,096–8,191); then ground combat, movement, `CreateUnit` and clicks keep working.
- Pin [Fog of War Update Counter](reference.md#eud-51ce98) to `100000` every frame to stop fog recomputation.

```eps
function enableInmapSwap() {
    SetMemory(0x51CE98, SetTo, 100000);              // stop fog recompute
    dwwrite_epd(EPD(0x57F1D4), 256 + 32 * 65536);    // MapSize: width 256, height 32
}
```

### ③ Shift the screen tile — different ground per window
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

Push only the X of [Screen Tile Position](reference.md#game-e0) to `scroll X / 32 + scene number × 64`, and the ground image changes wholesale while unit and click pixel positions stay where they are. Read the scroll values from [glScrollPixelX](reference.md#eud-62848c) and [glScrollPixelY](reference.md#eud-6284a8).
- Keep the screen tile Y at `scroll Y / 32` as usual. The rows used to collect sprites stay aligned with the terrain rows.
- The multiplayer sync check hashes MapSize's width and height and the tile flag rows. Screen Tile Position is a purely local screen value, and tile flag bit 30, which terrain updates touch locally, is also left out of the hash. So branching only this value on [Local Nation ID](reference.md#eud-512684) shows different ground in each window without a desync.

```eps
function applyLocalSceneOffset(sceneIdx, sceneCount) {
    if (sceneCount == 0 || sceneIdx >= sceneCount) return 0;
    const curW = wread(0x57F1D4);                    // current map width
    if ((sceneIdx + 1) * 64 > curW) return 0;
    const sx = dwread_epd(EPD(0x62848C)) / 32;       // glScrollPixelX
    const sy = dwread_epd(EPD(0x6284A8)) / 32;       // glScrollPixelY
    if (sx >= 64) return 0;
    dwwrite_epd(EPD(0x57F1D0), sx + sceneIdx * 64 + sy * 65536); // Screen Tile Position
    return 1;
}
```

### ④ Off-map scenes — cells lit without a revealer
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

The engine allocates the terrain tile, visible tile and tile flag buffers at a fixed 65,536 cells regardless of map size.
- The MASK loader likewise fills the current-vision and explored bits of up to 65,536 cells with `0` (lit and explored) regardless of DIM. The fog initialization right before the game starts darkens only `DIM width × DIM height` (0–8,191).
- So the off-map cells past 8,192 (rows 16–31 × width 512 = 8,192–16,383) are lit from the start without a single Map Revealer. Pinning the fog counter to `100000` every frame keeps them lit.
- Switch MapSize's width to `512` and these cells come on screen. All clients cycle the 8 scenes in sync with the same scene number.

## Caveats
- **Map size and the fog counter are shared by every player.** Width switches (`64`/`256`/`512`), the height and pinning [Fog of War Update Counter](reference.md#eud-51ce98) must be written in sync on every client in the same frame. Per-player scene branching only works on the four in-map themes (0–8,191), whose visible tiles were filled at load; the off-map wave (8,192–16,383), whose visible tiles are empty, must use the same scene number for everyone.
- **Using the off-map area requires a long side of 128 or less.** On maps with a long side of 192 or 256, the 2× downscaled minimap reads past DIM into empty visible tiles using MapSize's width, and the game crashes the moment off-map tiles wake a minimap update. On 64×128, 64×64, 128×64 and 128×128 maps the minimap only reads the loaded range in order, so even width 512 is safe. Also keep within the minimap fog texture limit `(height − 1) × original width + (width − 1) < original width × original height` (31×64 + 511 = 2,495 < 8,192) and `height × width ≤ 65,536`.
- **Stop ground units during off-map scenes.** In width-256 mode the base rows 16–31 and scene 0 share the same walkable terrain, so ground combat works. In width-512 mode the walkable bits in the tile flags are `0`, so only air units fly normally. Ground unit movement, combat and `CreateUnit` must stop, including [Sub Unit](reference.md#cunit-70)s such as Goliath turrets along with their bodies. Every tile number used in off-map scenes must appear at least once inside the map (0–8,191) to be registered at load.
- **Use SD graphics only.** Widening MapSize works only in SD (`F5`). In HD, screen updates stop right after the switch.
- **It has camera and minimap side effects.** The camera scroll limit is based on the load-time height (128 rows), so it can scroll below row 32. Every frame, clamp the local camera to in-map rows 16–20 (17–20 in off-map mode, leaving out one fog-border row). While swapping, the minimap's white screen box shifts right by the scene number, and with fog recomputation stopped, anywhere once revealed stays lit.
