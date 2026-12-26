# Ghost Turrets With Vanished Hulls

## What the video shows
Each scene runs next to a stock control group.

- `[J]`: a ghost Siege Tank, showing only its turret, drives in a square and destroys targets, and a ghost siege turret next to it destroys targets too. Even facing north, no hull shows.
- `[K]`: a ghost Goliath with no hull or shadow destroys ground and air targets at once with just its turret.
- `[L]`: a fully transparent Marine runs, and the three ghost units disappear at once with no rock when killed.

## Concepts
```
 ① Swap at creation   ── only while one unit is created: hull image script to 76, Use Full Iscript to 0
        │                  (briefly swap the sprite's main image too when needed)
        ▼ script 76's Init: playfram 119
 ② Out-of-range frame ── if 119 is at or past the GRP frame count, the hull is 0px from every direction
        │
        ├─▶ ③ Turret and shadow ── the stock Init that makes the shadow never runs; the separate turret subunit keeps turning and firing
        │
 ④ Picking a bracket  ── one of three, by turret and GRP frame count (all 228 stock units)
 ⑤ Physics movement   ── the hull stands still with walking blocked, so switch that one unit to engine physics
```

### ① Swap at creation — borrowing stock script 76
→ Concept card: [Images and iscript](concepts/iscript.md)

An image reads [Images.dat - Iscript ID](reference.md#eud-66ec48), [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) and its sprite's [Sprites.dat - Image](reference.md#eud-666160) only once, at creation.
- Right before one `CreateUnit`, set the hull image's Iscript ID to `76` and Use Full Iscript to `0`, and restore them right after in the same trigger.
- Script `76` (originally the Goliath turret) only runs a `wait` loop after `playfram 119` in its Init. It has no shadow (`imgul`), sound, `waitrand` or direction commands, and its Death is `wait 1` then `end`.
- Why Use Full Iscript `0`: `76`'s Walking calls `playfram 0`, `17` and `34` again and reveals the hull, and undeclared animations become rocks or jump outside the script. With `0`, only Init and Death run.
- Do not borrow just any script. The Archon body script `148` starts its Init with `setfldirect 15`, and its frame `170` exceeds the Goliath `.lol` range, crashing the game right at creation.
- Only Iscript IDs below `411` and image numbers below `999` are written.

```eps
// datIscript: the global Images.dat - Iscript ID table (0x66EC48) viewed as 4-byte fields
function beginOobBracket(imgId, scriptId) {
    if (imgId >= 999 || scriptId >= 411 || savedImg != 0xFFFF) return 0;
    savedImg = imgId;
    savedIscript = datIscript[imgId];
    savedFull = bread(IMAGES_FULL_ISCRIPT + imgId); // global Use Full Iscript table (0x66D4D8)
    datIscript[imgId] = scriptId;                   // 76: playfram 119 in Init
    bwrite(IMAGES_FULL_ISCRIPT + imgId, 0);         // only Init and Death run
    return 1;
}

if (beginOobBracket(250, 76) == 1) {   // Siege Tank hull image 250
    CreateUnit(1, 5, "Spawn", P1);     // wrap exactly one unit
    endOobBracket();                   // restore in the same trigger
}
```

### ② Out-of-range frame — 0px, not cloaking
Every frame, the engine checks whether an image's frame number is smaller than its GRP frame count; if not, it zeroes that image's screen position, width and height.
- SD and HD drawing skip images with zero width or height or an out-of-range frame, and single-click checks treat the image as empty.
- Turning graphics add direction 0 to 16 to the `playfram` value. If the starting frame is at or past the frame count, every direction including north (direction 0) is out of range.
- Even with the default HD turning setting, HD drawing compares the same frame number with the asset's frame count and skips it, while SD skips it in SD drawing via zero width and height.
- It is not cloaking, so detectors and the cloak shader have nothing to do with it.

### ③ Turret and shadow — why only the turret remains
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

- The stock tank and Goliath shadows are made by `imgul` in the hull script's Init. Swap the hull script and no shadow is created.
- The turret is created as a separate unit, sprite and image that follows the body's position, and the weapon lives on the turret. So it keeps its stock look, turning and firing at ground and air. The turret script never had a shadow.
- The six stock units with turret weapons are the Siege Tank, Siege Mode, Goliath, Edmund Duke (tank and siege) and Alan Schezar.
- When killed, the swapped hull script's Death ends at once and the unit disappears with no rock.
- Adding this bracket to other effects that use tank or Goliath turret graphics erases just the hull and shadow without cloaking.

### ④ Picking a bracket — three cases cover all 228 stock units
- **No turret, hull GRP of 119 frames or fewer (174 types, such as the SCV and Vulture)**: just set `76` on the hull image.
- **With turret (6 types)**: for units that get a turret, at creation the engine reads the body image's special overlay (`.lol`) entry at the current frame number (`119` to `135`) with no null or range check. So use tank hull image `250`, whose GRP has 51 frames but whose `.lol` has 170, and `119` to `135` land outside the GRP range (0px) yet inside the `.lol` range (safe).
  - Siege Tank and Duke tank: the hull is already `250`, so set `76` on `250`.
  - Siege Mode (sprite `242`) and Goliath (sprite `232`): briefly swap the sprite's main image to `250` and set `76` on `250`.
  - Using `290`, which has no `.lol`, or the Siege Mode body `253`, whose `.lol` has only 6 frames, can crash the game.
- **No turret, 120 frames or more (48 types, such as the Marine at 229 frames and the Dragoon at 415)**: no `.lol` read happens at creation, so swap the sprite's main image to the one-frame image `290` and set `76` on `290`. `playfram 119` is always out of range, and the stock script that makes the shadow never runs.
- For a standalone siege turret, do not transform a tank; create the Siege Mode unit (`30`, sprite `242`) directly.

### ⑤ Physics movement — making the invisible hull drive
→ Concept card: [Flingy](concepts/flingy.md)

With Use Full Iscript at `0`, the walking animation's `move` does not run either, so tanks, Goliaths and Marines that walk by iscript stand still. Right after creation, switch just that one unit to engine physics movement.
- Write [Flingy Movement Type](reference.md#cunit-27) `0`, [Flingy Top Speed](reference.md#cunit-34) (in 1/256 pixel), [Flingy Acceleration](reference.md#cunit-48) and [Flingy Turn Radius](reference.md#cunit-22). Acceleration is a different field from [Current Speed 1](reference.md#cunit-38).
- Values used in the video (top speed, acceleration, turn): Siege Tank `1024`, `80`, `27`; Goliath `1170`, `80`, `30`; Marine `1024`, `100`, `40`.
- Only that unit's fields are written, so the global Flingy.dat and the movement of other units of the same type stay unchanged.

```eps
// Right after creation, switch just that unit (address u) to engine physics
function enableFlingyPhysics(u, topSpeed, accel, turnRadius) {
    if (u == 0 || turnRadius == 0) return 0; // turn 0 divides by zero
    bwrite(u + 0x27, 0);           // Flingy Movement Type
    dwwrite(u + 0x34, topSpeed);   // Flingy Top Speed
    wwrite(u + 0x48, accel);       // Flingy Acceleration
    bwrite(u + 0x22, turnRadius);  // Flingy Turn Radius
    return 1;
}
```

## Caveats
- **Wrap a single unit in the swapped fields and close within the same trigger.** Iscript ID, Use Full Iscript and the sprite main image are global fields shared by every player, so while they are changed, every unit created with that image or sprite changes regardless of owner. The sprite main image table only takes a write when both values in the same 4 bytes are below `999`, so check the neighbor too if your map changed adjacent sprites. Run it identically in every player's triggers in the same frame; picking scenes by keyboard as in the video only fits single-player maps.
- **Body attacks are blocked too.** Attack animations do not run either. The six turret-weapon units are fine since the turret fires, but units that fire from the body, like the Marine, only drive around unseen and never attack.
- **Sieging a ghost tank turns it into a normal Siege Tank.** Using Siege Mode makes the engine rebuild the hull sprite from the restored stock Images.dat, revealing the hull, while the new hull script (`92`) sends the completion signal so the transform finishes and it can return to Tank Mode afterward. The order stalls instead when a Siege Mode unit (`30`) created with a hidden hull tries to return to Tank Mode (the hull drops the animation `14` request, so no signal arrives). A directly created Siege Mode unit starts firing 54 frames later, once the turret extends its barrel.
- **The turn value must not be `0`.** During engine physics movement, a turn value of `0` divides by zero and crashes the game.
- **Death and selection differ from stock.** Instead of the stock hull explosion, the unit simply disappears; create an explosion at the kill spot if you want one. With the hull at 0px, clicking the hull spot cannot select it, and how selecting by turret click or drag box feels is not guaranteed.
