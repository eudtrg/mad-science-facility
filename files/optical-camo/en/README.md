# Optical Camo Units That Warp the Background

## What the video shows
P1's window is on the left and P2's on the right.

- A Battlecruiser, Ultralisk, Siege Tank (turret included) and Zealot patrol back and forth over a grid of Pylons. In P1's window the Pylons and terrain where the units are warp like glass; in P2's window the same units show up as bright solid green silhouettes.
- On the left, three normal units created after the table was restored keep their normal colors in both windows and hold their spot.
- While the squad circles and fires at a Nexus, the refraction and green silhouettes never wear off. The on-screen text is the hit count and whether the table was restored.

## Concepts
```
 ① Stamp at creation   ── change the drawing function right before CreateUnit and restore it → only that unit keeps it
        │
        ▼
 ② A mode that sticks  ── neither per-frame updates nor cloak/detection switches touch 8 or 13
        │
        ▼ when drawing
 ③ Two shaders         ── 8: twists the background into refraction    13: solid green silhouette
        │
        ▼
 ④ Per-window value    ── split 8 and 13 by Local Nation ID → screens differ, the game stays the same
```

### ① Stamp at creation — only that unit's graphics keep the mode
→ Concept card: [Images and iscript](concepts/iscript.md)

`CreateUnit` builds the sprite and main image partway through. While setting up the image it clears [draw_parameter](reference.md#cimage-30) to `0`, copies the [Images.dat - Drawing Function](reference.md#eud-669e28) value into that image's [draw_mode](reference.md#cimage-0a), then runs Init.
- Drawing Function is read again only when an image is created and when a building is copied into a fog-of-war snapshot.
- So if you set it to `8` or `13` right before `CreateUnit` and restore it right after in the same trigger tick, the unit just created keeps its draw_mode. Units of the same type created later are drawn normally.

### ② A mode that sticks — moving and fighting do not overwrite it
- In the per-frame image update, modes `0`, `8` and `13` all do nothing, so they never change over time.
- Cloak, detection and hallucination switches only handle `0`, `2`-`7` and `16`, so `8` and `13` are not overwritten while moving, attacking or fighting.
- Destroying and returning the image on death does not look at draw_mode either.

### ③ Two shaders — refraction and a green silhouette
- **`8` refraction**: in stock data, only the EMP shockwave image (`555`) uses it. Instead of the body color, it reads background pixels shifted by the sprite's brightness, so the background in that spot warps like glass.
- **`13` thermal**: stock selection circles (`561`-`580`) use it. It takes the zeroed [draw_parameter](reference.md#cimage-30) as a color index, reads selection palette entry 0 (bright green), and paints every opaque pixel in that one color.

### ④ Per-window value — only the screens split, the game stays the same
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

[Images.dat - Drawing Function](reference.md#eud-669e28) and [draw_mode](reference.md#cimage-0a) are drawing-only values that combat, damage, collision, movement, orders, selection, targeting and the shared random generator never read.
- Right before creation, write `13` if [Local Nation ID](reference.md#eud-512684) is the player who should see thermal, otherwise `8`, and have every window restore the original value right after creation.
- Each window draws different graphics while the game state stays identical, so the game does not desync.

```eps
const IMAGES_DRAW_FUNC = 0x669E28; // start of the global Images.dat - Drawing Function table (1 byte per image)

function pickLocalShader(visorPlayer, camoShader, thermalShader) {
    if (dwread(0x512684) == visorPlayer) return thermalShader; // global Local Nation ID: differs per window
    return camoShader;
}

function spawnCamoUnit(uid, imgId, loc, owner) {
    const orig = bread(IMAGES_DRAW_FUNC + imgId);
    bwrite(IMAGES_DRAW_FUNC + imgId, pickLocalShader(1, 8, 13)); // 13 in P2's window, 8 elsewhere
    CreateUnit(1, uid, loc, owner);
    bwrite(IMAGES_DRAW_FUNC + imgId, orig);  // same tick: every window restores the original
}
```

### Attached graphics — wrap shadows and turrets separately
Child images attached right inside `CreateUnit` read their own Drawing Function too. Wrap `CreateUnit` with nested change/restore pairs for the child image IDs.
- For the Siege Tank, set both the body (`250`) and the turret subunit (`251`) to `8`/`13`.
- Set shadows (`51`, `219`, `252`, `152`) to `3` (cloaked) to hide them, and restore their original value (`10`) after creation.
- Unwind the restores in the reverse order of the changes.

## Caveats
- **The table is shared by every player and every unit type using that image.** Change it right before `CreateUnit` and restore it right after in the same frame, so the window where it stays changed is zero frames long. Do not create other units using the same image in between.
- **Do not use `11` or anything `18` and above.** Writes to this table only take effect when all four fields in the 4-byte group are `0`-`17`; if even one is `18` or more, the whole group including three neighboring images is silently blocked. `11` (HP bar only) is in range, but on a normal unit it reads the zero [draw_parameter](reference.md#cimage-30) as a unit address and crashes at once.
- **Overlays attached later are not affected.** Children attached with `imgol` or `imgul` do not inherit the parent's `8` or `13`; they read their own value. Shadows and turrets attached on the creation tick can be wrapped as above, but the Archon (`134`) overlays attached 18 frames after Init (`135`, `136`) and the Battlecruiser's engine glow while moving (`220`) are drawn with the restored default mode.
- **Only the look changes.** It does not give real cloaking, unselectability or protection from enemy auto-attacks.
- **Use the local branch only on moving units.** A landed building reads the table again when its fog-of-war snapshot is made, and that copy skips mode `13`.
