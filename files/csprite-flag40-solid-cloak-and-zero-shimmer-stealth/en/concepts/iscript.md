# Images and iscript

> Short scripts that animate a unit's graphics. Every image has a script number, and when an order calls an animation number such as walk or attack, the image jumps to that entry of its script.

```
Unit Type ──▶ Units.dat - Graphics (Flingy ID)
                 ▼
              Flingy.dat - Sprite
                 ▼
              Sprites.dat - Image ──▶ one image
                                       ├─ Iscript ID         script to run
                                       ├─ Use Full Iscript   0: Init and Death only · 1: every animation
                                       └─ Drawing Function   how it is drawn

Order calls animation n ──▶ jump to entry n in the script header
                            entry empty ──▶ rock (the "dolmen")
```

### How the graphics chain links
A unit type picks a flingy with [Units.dat - Graphics (Flingy ID)](../reference.md#eud-6644f8), the flingy picks a sprite with [Flingy.dat - Sprite](../reference.md#eud-6ca318), and the sprite picks its primary image with [Sprites.dat - Image](../reference.md#eud-666160).
- These values and the image values are read only when an image is created. Existing images stay as they are even if the tables change or are restored.
- To change only some units, change the values right before creating them and restore right after.

### Image values
- [Images.dat - Iscript ID](../reference.md#eud-66ec48): the script number to run (0–410). The script handles sounds, overlays and even the actual attack shot.
- [Images.dat - Use Full Iscript](../reference.md#eud-66d4d8): with `0`, only the Init and Death animations are accepted and other requests are ignored. With `1`, every animation is accepted: walk, attack, cast and the rest.
- [Images.dat - Drawing Function](../reference.md#eud-669e28): the drawing mode (0–17). Usually `0`, shadows `10`, cloak transitions `2`–`7`.
- When giving a unit a primary image not made for units, also match that image's Iscript ID, Use Full Iscript and [Images.dat - Graphics Turns](../reference.md#eud-66e860). Otherwise the game closes within 2 frames.

### Missing animations and the rock
The script header has a start entry per animation, and animations the script lacks have entry `0`. The engine checks only Use Full Iscript, not this `0` or the header size.
- Jumping to entry `0` reads the script file from its very start as commands, and reaches bytes that decode as "create sprite 0 124 pixels above". That sprite is the doodad rock (the "dolmen").
- Calling a number past the header reads the wrong place, causing odd behavior or a crash.
- To avoid it, give an order only to units that have its animation. Scripts of units that use the order in the stock game are safe. Display-only units that never attack can have Use Full Iscript set to `0`.

## Caveats
- **The rock never goes away.** Giving a cast order to a unit with no cast animation, or a Scarab attack to an Interceptor, creates one that stays on the map.
- **Images.dat values are shared by every unit and effect using that image.** Left changed, every later instance of that image changes.
- **Drawing Function `11` closes the game at once, and `17` (WarpFlash) closes it 48 frames later if used on a standalone graphic outside a unit or bullet (doodads and effects).** It does not close the game on fog remnants.
- **The Death animation must reach `end`.** Otherwise the dead unit's unit, sprite and image slots are never returned and pile up.
