# Images That Follow Each Player's Mouse

## What the video shows
P1's screen and P2's screen side by side. On each screen a dotted circle, a circle and a red crosshair sit at that player's mouse cursor.

- In step 1 only P1 moves the mouse, in step 2 only P2. The images follow the cursor only on the moving player's screen; on the other screen they stay at that player's cursor. The on-screen APM stays at 0.
- In step 3, during combat, three Khaydarin crystals are pinned near the top of the screen as a lives display and stay in place as the screen scrolls. When the Marines thin out, one crystal goes away.

## Concepts
```
 ① Swap the turret graphic ── one frame before creation, change the Siege Tank turret sprite's image and 5 properties of that image
        │
        ▼ next frame
 ② Create and hide the body ── create as P1, give to P12, make invincible. Park the body in a corner; restore the tables 3 frames later
        │
        ▼ every frame (hyper triggers)
 ③ Write local coordinates  ── write your own screen/mouse coordinates to the body's halt position, and only the turret graphic moves there
```

### ① Swap the turret graphic — put the image in the turret's place
→ Concept card: [Images and iscript](concepts/iscript.md)

One frame before creating the body, save the original values below and change them.
- Write the image to show to the [Sprites.dat - Image](reference.md#eud-666160) cell of the siege-mode tank turret sprite (`243`, originally `254`). For a Goliath, change turret sprite `233` (originally `235`) and create `"Terran Goliath"`; the rest is the same.
- Five properties of the image to show: [Images.dat - Iscript ID](reference.md#eud-66ec48) `89` (a still, non-turning script), [Images.dat - Graphics Turns](reference.md#eud-66e860) `0` (no per-direction frames), [Images.dat - Clickable](reference.md#eud-66c150) `0` (no click hit-test), [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0` (no extra animations), [Images.dat - Drawing Function](reference.md#eud-669e28) `0` (normal drawing; `13` for high-contrast selection circles).
- The demo attaches a hollow dotted circle (`574`) and a hollow circle (`563`) with drawing function `13` and a red crosshair (`233`) with function `14` to the cursor, and uses three Khaydarin crystals (`396`, function `0`) as a screen-fixed display.

```eps
// One frame before creation: 6 fixed cells in global dat tables (save the originals separately)
function prepareTurretImage(imageId, drawFunc) {
    dwwrite(0x66EC48 + imageId * 4, 89);  // Images.dat - Iscript ID: still script
    bwrite(0x66E860 + imageId, 0);        // Images.dat - Graphics Turns
    bwrite(0x66D4D8 + imageId, 0);        // Images.dat - Use Full Iscript
    bwrite(0x669E28 + imageId, drawFunc); // Images.dat - Drawing Function
    bwrite(0x66C150 + imageId, 0);        // Images.dat - Clickable
    wwrite(0x666346, imageId);            // turret sprite (243) cell of the Sprites.dat - Image table
}
```

### ② Create and hide the body — a P12 invincible tank showing only its turret
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- Read [First Empty Unit](reference.md#eud-628438) right before `CreateUnit` to get the body's address.
- Creating directly for P12 is skipped, so create it for P1, give only that one unit in the location to P12 with `GiveUnits`, then make it invincible.
- Park the body in a corner the camera never reaches. It must still be within every player's vision for the turret graphic to be drawn.
- Three frames after creation, when turret initialization has finished, restore the 6 cells changed in ①. Other ordinary tanks and the same image on the map are then unaffected. When creating several, create them one at a time, 4 frames apart.
- To also make the body unclickable or hide the hull and shadow graphics, add that handling separately.

### ③ Write local coordinates — the turret only looks at the body's halt position
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

A Siege Tank turret reads the body's [Halt X Coordinate](reference.md#cunit-2c) and [Halt Y Coordinate](reference.md#cunit-30) every frame and only moves its own graphic there. The siege-mode body is stationary, so these values are not used for its movement or collision, and the body stays put in its corner.
- Set [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) to `0` and read [Screen Coordinate X](reference.md#eud-628448), [Screen Coordinate Y](reference.md#eud-628470), [Mouse Coordinate X](reference.md#eud-6cddc4) and [Mouse Coordinate Y](reference.md#eud-6cddc8) every frame.
- Multiply the target position (screen coordinate + mouse coordinate + offset) by 256 and write it to Halt X and Y, and pin [Movement State](reference.md#cunit-97) to `0x24` so the turret keeps following the coordinates. That is 3 writes per image per frame.
- Left as is, it trails by one frame, so add the screen and mouse movement since the previous frame once more to lead it.
- For screen-fixed displays, add a fixed on-screen offset instead of the mouse term.
- Tune the offset to the image's center. In the demo the two circles use (+9, +14) and the red crosshair (0, 0), right on the arrow tip.

```eps
function setTurretPos(body, tx, ty) {
    if (isSafeLocalTurret(body) == 0) return 0;      // only a live, invincible P12 body
    dwwrite(body + 0x2C, tx * 256);                  // Halt X Coordinate
    dwwrite(body + 0x30, ty * 256);                  // Halt Y Coordinate
    bwrite(body + 0x97, 0x24);                       // Movement State: turret follows coordinates
    return 1;
}
// sx/sy = screen, mx/my = mouse (local values read each frame); the p- versions are last frame's
function followCursor(body, ox, oy, lead) {
    var tx = sx + (sx - psx) + mx + ox;              // lead by the screen movement
    var ty = sy + (sy - psy) + my + oy;
    if (lead == 1) { tx += mx - pmx; ty += my - pmy; } // and by the mouse movement
    return setTurretPos(body, tx, ty);
}
```
- Screen and mouse coordinates are local values that differ per player, so each screen draws images that follow its own cursor. The turret is not in the active unit update list, and the P12 invincible body never targets enemies. So differing turret positions across players do not desync, and since no command packets are sent, APM is not used.

## Caveats
- **Always give the body to P12 and make it invincible.** If it stays owned by P1 and an enemy comes close enough for the turret to acquire a target, a two-player game desyncs immediately.
- **The 6 changed cells apply map-wide from just before creation for 3 frames.** The turret sprite image and the 5 image properties are shared by all players, so always restore them after 3 frames.
- **Give the turret image a valid iscript (such as `89`) together with Use Full Iscript `0`.** This prevents errors from ending a missing script or calling an undeclared animation.
- **Nothing is drawn outside vision.** If the body is outside that player's vision, or the spot is still unexplored black fog, the image does not show; in gray fog it looks dim.
- **It is a display only.** To use cursor coordinates for gameplay such as skill targeting, sync them separately.
