# White Glowing Shadow Auras and Flashing Phantoms

## What the video shows
A Guardian, a High Templar and an Ultralisk stand stock on the left and with a shadow aura in the middle, while two Zealots wander on the right as phantoms.

- The middle three units' shadows glow pure white from start to finish. Even the High Templar and Ultralisk standing still never fade.
- The Zealots on the right flash white every time they turn while walking; when they stop they fade translucent, then light up white again just before vanishing. The on-screen text counts flashes while moving and re-ignitions while idle.

## Concepts
```
 Warp flash (17) ── brightness counter 48 → +1 every 3 frames → transparent at 63 → Death forced at frame 48
        │             (if a live unit has only that one image, its list empties and the game crashes)
        │  when the script sets the image frame again, or the direction sector changes, the counter goes back to 48
        ▼
 ① Zero-frame creation window ── change the drawing function (and script) only around CreateUnit, restore in the same frame
 ② Shadow aura                ── reset every time the shadow script redraws to follow the body frame (script 370 for idle units)
 ③ Flash phantom              ── reset every time the body's direction sector changes; if it faces one way too long, turn it on purpose
```

### ① Zero-frame creation window — tables changed only at creation
→ Concept card: [Images and iscript](concepts/iscript.md)

An image born with drawing function 17 starts with a brightness counter of `48`. Every 3 frames the engine raises it by 1 up to `63`, and both SD and HD lower the white shader's opacity from 100% to 0% based on it. At frame 45 it hits `63` and goes transparent; at frame 48 the engine forces that image's `Death` animation. A shadow just disappears, but if a live unit's main body image ends, the body vanishes, and if that unit has no other image (such as a shadow or overlay), its image list empties, its sprite is cleared, and the game crashes.
- Right before `CreateUnit`, set the target image's [Images.dat - Drawing Function](reference.md#eud-669e28) to `17` (and [Images.dat - Iscript ID](reference.md#eud-66ec48) if needed), and restore them in the same frame right after `CreateUnit`. Existing units and units produced later are unaffected.

### ② Shadow aura — back to full brightness on every redraw
Right after the engine processes the counter each frame, if the script sets the image frame again, the engine resets the brightness counter to the initial pure white state (`48`) whenever the drawing function is 17. The shadow image is made to keep triggering this reset on its own.
- The stock shadow script `275` redraws to follow the body frame whenever it changes. For units whose body frame moves every 1-2 frames while idle, moving and attacking, such as the Guardian, Mutalisk and Dragoon, changing only the shadow's drawing function to `17` is enough.
- An Ultralisk's body frame freezes when standing still, and an Arbiter stays on one frame both when idle and when flying straight. A High Templar still cycles every 2-3 frames while standing idle, but freezes when stopped in its post-attack or post-cast pose, so `275` alone lets the shadow go out after 48 frames on all three. Also stamp the stock script `370` (alternating `engframe 0` and `17` one frame each) into the shadow's Iscript ID; it resets the counter to `48` every frame with no change check, so the glow stays even when idle or disabled.
- After creation, triggers have nothing to do for this aura.

```eps
// Right before CreateUnit: the shadow image's cells in global Images.dat tables (endAuraSpawn() restores them right after)
function beginAuraSpawn(shadowImg, forceEngframe) {
    if (bread(0x66D4D8 + shadowImg) != 0) return 0;  // only shadows with Use Full Iscript 0
    bwrite(0x669E28 + shadowImg, 17);                 // Drawing Function: warp flash
    if (forceEngframe != 0) {                         // units whose body frame can freeze
        dwwrite(0x66EC48 + shadowImg * 4, 370);       // Iscript ID: engframe 0 / 17 loop
    }
    return 1;
}
```

### ③ Flash phantom — flashes again whenever the direction changes
→ Concept card: [Flingy](concepts/flingy.md)

For units with per-direction frames ([Images.dat - Graphics Turns](reference.md#eud-66e860)), the engine resets the brightness counter to `48` whenever the 33-step direction sector `(direction + 4) / 8` changes. With 17 on the body's main image, it flashes white on its own while turning and moving. The problem is standing still facing one way, or walking in a straight line, for more than 48 frames. Watch the sector every frame, and if it has not changed for 36 frames, re-ignite as below.
- Idle units: idle air units still run the direction update from [Current Direction 1](reference.md#cunit-21) every frame, but on an idle ground unit editing that field directly does not make the engine call the sprite direction update, so it does not reset. Instead, set [Next Movement Waypoint X](reference.md#cunit-18) and [Y](reference.md#cunit-1a) to the unit's own position ([Position X](reference.md#cunit-28) and [Y](reference.md#cunit-2a)), and write a point 16 pixels east or west to [Next Target Waypoint X](reference.md#cunit-1c) and [Y](reference.md#cunit-1e). If that direction falls in the current sector, nudge Y by ±8 pixels. Ground and air units alike turn in place while moving 0 pixels (the turn angle depends on the current heading), go through the engine's direction update path and light up white again.

```eps
// Idle branch of pulsePhantomFlash(u) (curX/curY = own position, mapW/mapH = map size in pixels)
var tx = curX + 16;                                   // 16 pixels east
var baseSec = 8;
if (tx >= mapW) { tx = curX - 16; baseSec = 24; }     // west at the map edge
var ty = curY;
if (getDirSector(u) == baseSec) {                     // already in that sector: nudge Y by ±8
    if (curY + 8 < mapH) ty = curY + 8; else ty = curY - 8;
}
wwrite(u + 0x18, curX);                               // Next Movement Waypoint X/Y = own position
wwrite(u + 0x1A, curY);
wwrite(u + 0x1C, tx);                                 // Next Target Waypoint X/Y
wwrite(u + 0x1E, ty);
```

- Units walking straight: turn off the turn bit of [Movement Flags](reference.md#cunit-20) for one frame (`& 0xFE`) and twist Current Direction 1 by one sector (`+8`) to trigger a direction update. The actual movement direction is unchanged, so the unit stays on its path. Turning the bit back on next frame (`| 0x01`) realigns it to its original heading and flashes once more.

## Caveats
- **The tables changed are shared by every unit using the same image.** Drawing Function and Iscript ID are map-wide tables. Wrapping `CreateUnit` with save and restore in the same frame leaves other units unaffected, but another unit using the same image created inside that window gets the same change.
- **Never use it on standalone sprites that do not belong to a unit or bullet.** If drawing function 17 expires after 48 frames on a standalone sprite with no unit being processed, such as map doodads or effects, the game crashes immediately. (Fog afterimages are not updated every frame, so they do not crash through this path.) Attach it only to the shadow or body of mobile units through the zero-frame creation window.
- **Use the shadow aura only on shadows with full iscript off.** Only shadows with [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0` ignore move and attack animation calls, so no rock (left by calling a missing animation) appears. On death, both `275` and `370` clean up in one frame, so the image pool does not leak. Use script `370` only on units whose shadow graphic has 34 frames or more (Ultralisk, High Templar, Arbiter, Overlord and others) so it does not flicker every other frame.
- **Flash phantoms only work on mobile units with per-direction frames.** Do not use them on Archons or buildings. If Lockdown, Stasis, Maelstrom or a power outage holds the unit for more than 48 frames, the turn path is blocked and the body self-destructs ([Status timers and disable checks](concepts/status-timers.md)). Release it within 45 frames, or use the shadow aura on units likely to be disabled.
