# Horizontally Mirrored Buildings

## What the video shows
- Pressing `[J]` flips five buildings at once (Command Center, Barracks, Nexus, Gateway, Pylon); pressing it again restores them. Other buildings of the same types stay as they are.
- `[K]`: the left Photon Cannon, given the commonly used direction 192, turns invisible and cannot be clicked. The right cannon, flipped with 252, fires at Zerglings as a mirror image.
- `[L]`: clicking the flipped Barracks and Gateway trains a Marine and a Zealot. The Barracks work flames play flipped too.

## Concepts
```
 ① Flag on at creation   ── turn on the turning-graphics flag of the body and shadow images only while one building is created
        │
        ▼
 ② The 33rd direction slot ── flagged images draw frame 0 mirrored at directions 252 to 255
        │
        ▼ write the direction
 ③ One-frame commit      ── movement state 5 applies the direction for one frame, then 2 locks it next frame
        │
        ▼
 ④ One flip bit does the rest ── shadow, click area and work animations all flip together
```

### ① Flag on at creation — only that building's two images get the flag
→ Concept card: [Images and iscript](concepts/iscript.md)

When an image is created, bit 0 of [Images.dat - Graphics Turns](reference.md#eud-66e860) is copied into the image's own flag and never read again. A building's Init animation creates its shadow image within the same creation call.
- Right before the building's `CreateUnit`, set Graphics Turns of the body and shadow image numbers to `1`, and set them back to `0` right after in the same trigger. Only that one building's two images carry the flag.
- Stock building images all have `0` here, so changing their direction slot does not change the picture.
- Body and shadow image numbers (GRP frame counts): Command Center `275`/`277` (6), Barracks `266`/`267` (9), Nexus `179`/`182` (1), Gateway `171`/`173` (1), Photon Cannon `183`/`184` (4), Sunken Colony `76`/`77` (34), Pylon `189`/`191` (1).

```eps
// Wrap one creation call with the global Images.dat - Graphics Turns table (1 byte per image ID)
function spawnBracketed(uid, loc, mainImg, shadowImg) {
    bwrite(0x66E860 + mainImg, 1);   // body flag on
    bwrite(0x66E860 + shadowImg, 1); // shadow flag on
    CreateUnit(1, uid, loc, P1);
    bwrite(0x66E860 + mainImg, 0);   // back to stock 0 in the same trigger
    bwrite(0x66E860 + shadowImg, 0);
}
```

### ② The 33rd direction slot — 252 to 255 mirror frame 0
A flagged image splits its direction (0 to 255) into slots 0 to 32 with `(dir + 4) >> 3`. Up to slot 16 the slot number is the frame offset; from slot 17 on, `32 - slot` is the offset and the horizontal flip bit is set.
- 252 to 255 fall in slot 32: offset `0` plus flip. However many frames the GRP has, it stays in range and draws frame 0 mirrored.
- That is why single-frame buildings like the Nexus, Gateway and Pylon flip instead of vanishing. Writing direction `0` restores the original look.

### ③ One-frame commit — move the direction onto the images and lock it
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

- Write `0xFC` (flip) or `0x00` (restore) to the building's [Current Direction 1](reference.md#cunit-21) and set [Movement State](reference.md#cunit-97) to `5`. State `5` applies the unit's direction to every image of its sprite that frame.
- For a building standing still, the target angle stays at the current direction, so the written direction is applied as is regardless of turn speed.
- On the next frame, write movement state `2` (idle, doing nothing) directly. Writing `0` lets the engine put a turnable Photon Cannon back into state `5`.
- Only take landed, stationary buildings: those with a [Sprite](reference.md#cunit-0c), a [Main Order ID](reference.md#cunit-4d) that is not the dying order, the landed-building bit `0x02` on and the in-air bit `0x04` off in [Status Flags](reference.md#cunit-dc), and no moving bit in [Movement Flags](reference.md#cunit-20).

```eps
// This frame: write the direction (0x00 or 0xFC), state 5 applies it to every image
function commitBuildingMirror(u, dir) {
    bwrite(u + 0x21, dir); // Current Direction 1
    bwrite(u + 0x97, 5);   // Movement State: apply direction
}

// Next frame: lock it with idle state 2
function finishBuildingMirror(u) {
    if (bread(u + 0x97) == 5) bwrite(u + 0x97, 2);
}
```

### ④ One flip bit does the rest — the engine computes the mirror
For an image with the flip bit set, the sign of overlay position offsets, the draw rectangle and the click rectangle are all computed mirrored. An animation's `playfram` only changes the base frame and leaves the direction offset and flip bit alone, so the Barracks work flames and the Photon Cannon firing animation play flipped as well. The flipped Barracks and Gateway train units by clicking as usual.

## Caveats
- **Turn the flag on only within the same trigger.** [Images.dat - Graphics Turns](reference.md#eud-66e860) applies to the whole image type, so any building created with that image while it is on gets the flag, whatever the player. Wrap a single `CreateUnit` and turn it off right away. Buildings preplaced on the map must be removed and recreated inside the bracket. Restoring writes `0`, so only use it on building images whose stock value is `0`.
- **Use only directions `0x00` and `0xFC` to `0xFF`.** Values in between can push the frame offset past the GRP frame count. The game does not crash, but the building turns invisible and cannot be selected by clicking (the left cannon in the video: `0xC0` on a 4-frame Photon Cannon).
- **Never skip restoring the movement state next frame.** Left at `5`, the target angle ([Velocity Direction 2](reference.md#cunit-4b)) is recalculated toward the target each time the building attacks. The Photon Cannon, with turn speed `0`, keeps its look, but the Command Center, Barracks, Factory, Starport and Bunker, with turn speed `27`, turn to another direction at the slightest mismatch and go invisible.
- **Use only on the body and shadow of landed buildings.** A flagged Terran building keeps its flag even after lift-off, and while flying the engine applies its heading to every image each frame, so the flip does not hold and directions that push the frame past the GRP frame count can leave it invisible. The Missile Turret's rotating turret overlay rewrites its direction every frame, so the flip does not hold. Overlay images attached later copy their own stock flag at that time, so they do not flip.
- **In multiplayer, every player runs it identically in the same frame.** Direction, movement state and Graphics Turns are synced state that all players hold with the same values. Run the bracket, the direction write and the restore in every player's triggers in the same frame, and never branch on local values. The key input in the video is for single-player testing only.
