# Buildings and Shuttles That Blink on Their Own

## What the video shows
- `[J]`: next to stock buildings and a stock Shuttle, buildings and a Shuttle of the same types blink like a glitching hologram. The Shuttle keeps flying while it blinks.
- `[K]`: three alarm beacons turn on and off on exactly the same beat. Pressing it again compares them with the 43-tick glitch side by side.
- `[L]`: a unit is selected by click and by drag box at the moment it is gone from the screen, and when killed it disappears at once with no rock.

## Concepts
```
 ① Swap at creation ── only while one unit is created: Iscript ID to a work-light blink script, Use Full Iscript to 0
        │
        ▼ restore right after creation
 ② Blink loop       ── the script turns the image's hide bit on and off at fixed intervals
        │
        ├─▶ ③ Hide vs click ── drawing checks hide, single click checks clickable, drag checks unit collision box
        │
        └─▶ ④ Init and Death only ── other animation requests are blocked, so moving and dying stay clean
```

### ① Swap at creation — only that one unit gets the blink script
→ Concept card: [Images and iscript](concepts/iscript.md)

When an image is created, the engine sets its script start from [Images.dat - Iscript ID](reference.md#eud-66ec48) and moves the [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) value into image flag `0x10`. It never reads the table again.
- Change both fields for the unit's main image number, call one `CreateUnit` in the same trigger, and restore the stock values right away. The image already created keeps running the swapped script.
- Choosing a script: `103` is a 43-tick glitch; `109`, `115`, `127` and `130` are a 10-tick cycle (5 ticks on, 5 ticks off).
- Only Iscript IDs below `411` and image numbers below `999` are actually written.

```eps
// Wrap one creation call with two fields of the global Images.dat table (per image ID)
function spawnBlinking(uid, loc, imgId, scriptId) {
    const oldScript = dwread(0x66EC48 + imgId * 4); // Iscript ID
    const oldFull = bread(0x66D4D8 + imgId);        // Use Full Iscript
    dwwrite(0x66EC48 + imgId * 4, scriptId);        // work-light blink script (103, 109 …)
    bwrite(0x66D4D8 + imgId, 0);                    // Init and Death only
    CreateUnit(1, uid, loc, P1);
    dwwrite(0x66EC48 + imgId * 4, oldScript);       // restore in the same trigger
    bwrite(0x66D4D8 + imgId, oldFull);
}
```

### ② Blink loop — borrowing stock Terran building work-light scripts
The light overlay scripts attached while Terran buildings are working (Command Center `103`, Control Tower `109`, Covert Ops `115`, Science Facility `127`, Nuclear Silo `130`) repeat `tmprmgraphicstart` (sets the image hide bit `0x40`) and `tmprmgraphicend` (clears `0x40`, sets redraw `0x01`) with fixed `wait`s.
- `109`, `115`, `127` and `130` hide for 5 ticks out of every 10. `103` shows for 31 of its 43 ticks and inserts a 1-tick hide 12 times.
- There is no `waitrand`, so units created in the same frame always blink on the same beat. With `109`, the ticks elapsed since creation alone tell whether this is a hidden tick.

### ③ Hide vs click — selectable even when not drawn
Both HD and SD drawing skip images whose [flags](reference.md#cimage-0c) have `0x40` set. Single-click checks, however, only look at the clickable bit `0x20` and ignore `0x40`, while drag-box checks do not inspect images at all and only use the unit collision-box table. So the unit is selected by click and drag even on ticks when it is completely gone from the screen.

### ④ Init and Death only — why moving and dying stay clean
An image with flag `0x10` cleared only accepts its Init and Death animations.
- These light scripts' walking, landing, lift-off, work-end and disabled animations are either `wait 1` then `end` or empty. Receiving one would end the image while the unit is still alive, so they must be blocked.
- Death is `wait 1` then `end`, so a killed unit releases even its unit slot cleanly.
- Units the engine moves directly, such as the Shuttle and Observer, fly without animations and so keep moving while they blink.
- For turning-graphics images ([Images.dat - Graphics Turns](reference.md#eud-66e860) is `1`), directions 0 to 16 are added to the blink script's `playfram 0`. The GRP needs at least 17 frames; the Shuttle (17 frames) works.

## Caveats
- **Wrap a single unit in the two fields and close within the same trigger.** Both are global fields shared by every player, so while they are changed, every unit created with that image number gets the blink script regardless of owner. Existing units and units of the same type created outside are not affected. Run it identically in every player's triggers in the same frame and the result is the same on every client.
- **Always set Use Full Iscript to `0` as well.** Changing only the Iscript ID ends the image on moving, landing, lift-off or disable: the game crashes next frame (`103`, `127`) or a rock appears 124px above the unit (`109`, `115`, `130`).
- **Walking and attacking are blocked too.** Infantry that walk by iscript (Marine, Zealot, Dragoon) stand still when ordered to move and never attack. Use it only on non-attacking buildings, beacons, holograms or skill dummies, or on units the engine moves directly such as the Shuttle and Observer.
- **Turning-graphics images need a GRP of at least 17 frames.** With fewer, some directions push the frame past the GRP range.
- **Blinking does not prevent selection.** Clicks and drag boxes go through on hidden ticks, so block selection separately if you need an unselectable effect. The video picks scenes by keyboard for single-player testing; in multiplayer maps, trigger creation from synced conditions such as unit orders or positions.
