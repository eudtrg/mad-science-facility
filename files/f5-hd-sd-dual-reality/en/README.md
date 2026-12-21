# Blue Phantoms Visible Only in SD

## What the video shows
Each press of `F5` switches between HD and SD, and the three phantoms on the same battlefield vanish and reappear together.

- The Protoss Temple at the top left is bare ground in HD and a huge blue temple in SD.
- The three beacons at the bottom left patrol in HD with no picture, shadow, mouse response, drag selection or minimap dot (`[K]`). In SD they move as blue silhouettes.
- On the right, a Zealot on the HD screen slashes at empty air and gets hit by shockwaves. The moment it switches to SD, an Archon and a Dark Archon appear as blue phantom bosses. `[J]` summons more bosses and `[L]` resets.

## Concepts
```
 ① Warp drawing function ── Images.dat - Drawing Function = 12
        │
        ├─▶ SD drawing: lays the warp texture over the sprite's shape and draws a blue silhouette
        └─▶ HD drawing: has no matching warp frame and skips drawing the body → fully transparent
 ② 4-byte group writes  ── this table only takes a write when every value in its 4-byte group is below 18
 ③ Match every image    ── Archon and Dark Archon need body, inner being and swirl all at 12
 ④ Erase the footprint  ── moving phantoms get the subunit flag before creation, leaving mouse and minimap
```

### ① Warp drawing function — HD and SD draw it differently
→ Concept card: [Images and iscript](concepts/iscript.md)

[Images.dat - Drawing Function](reference.md#eud-669e28) `12` (warp texture) is the dedicated mode that lays the blue warp texture (image `210`) over a sprite's shape while a Protoss building warps in.
- SD drawing (`F5` SD) applies the warp texture to ordinary unit sprites as well and draws a sharp blue silhouette.
- HD drawing (`F5` HD) has no matching warp frame, ends body drawing early and leaves it fully transparent.
- Gameplay is identical on both screens. Only the look differs per client, so sync never splits.
- The Protoss Temple (`174`) in the video only has image `207` changed to `12`.

### ② 4-byte group writes — check the three neighbors too
A write to Drawing Function is not applied to the real table if any value in its 4-byte-aligned group is `18` or more.
- Round the image number down to a multiple of 4, look at those 4 fields, and write only after confirming the three neighbors are all below `18`.
- Stock values are always below `18`, but if your map changed neighboring images, check them too.

```eps
const IMAGES_DRAW_FUNC = 0x669E28; // start of the global Images.dat - Drawing Function table (1 byte per image)

function setDualRealityImage(imgId, drawMode) {
    if (imgId >= 999 || drawMode >= 18) return 0;
    const base = imgId & 0xFFFFFFFC;              // start of the 4-byte group
    for (var k = 0; k < 4; k++) {
        const cur = base + k;
        if (cur != imgId && bread(IMAGES_DRAW_FUNC + cur) >= 18) return 0; // a neighbor at 18+ blocks the write
    }
    bwrite(IMAGES_DRAW_FUNC + imgId, drawMode);   // 12 = warp texture
    return 1;
}
```

### ③ Match every image — overlays at 12 too
The Archon (`68`) and Dark Archon (`63`) have no shadow but show an inner being and a swirl overlay along with the body. All three images must be `12` for HD to show no trace.
- Archon: body `134`, inner being `135`, swirl `136`.
- Dark Archon: body `925`, inner being `926`, swirl `927`.
- The beacon (`196`) has two: body `358` and glow overlay `359`.

### ④ Erase the footprint — off the mouse and minimap too
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

For moving phantoms (beacon `196`), set the following before creating even one of that type.
- Set [Images.dat - Clickable](reference.md#eud-66c150) of the body and glow images to `0` to remove them from click checks.
- In [Units.dat - Advanced Flags](reference.md#eud-664080), clear the building bit `0x01` and set `Subunit` (`0x10`), `Flyer` (`0x04`) and `Invincible` (`0x20000000`).
- A unit born with the `Subunit` bit makes the engine skip its spatial lookup and minimap registration. Sweeping the mouse or a drag box over it on the HD screen catches nothing, and `MoveUnit` moves it freely.

```eps
// Call once, before creating even one of that type
function prepareZeroFootprintUnit(uid, imgBody, imgGlow) {
    setDualRealityImage(imgBody, 12);
    setDualRealityImage(imgGlow, 12);
    bwrite(0x66C150 + imgBody, 0);               // global Images.dat - Clickable table: no click check
    bwrite(0x66C150 + imgGlow, 0);
    const flags = dwread(0x664080 + uid * 4);    // global Units.dat - Advanced Flags table
    dwwrite(0x664080 + uid * 4, (flags & 0xFFFFFFFE) | 0x20000014); // building off; Flyer, Subunit, Invincible on
}
```

## Caveats
- **Set the `Subunit` bit only while that type has 0 units on the map.** Setting it after units exist makes the game crash when the mouse sweeps over a unit still in the spatial lookup, as it looks for a parent unit that does not exist.
- **The data used is shared by the whole map.** Drawing Function and Clickable apply to every unit using the same image, and Advanced Flags to the whole type for all players. Reserve dedicated unit types for phantoms.
- **Switching with `F5` can pause briefly.** Going between HD and SD makes the client reload textures, which can freeze for a few frames up to about a second.
- **Clients that cannot use HD assets always see them.** The free classic client, which cannot turn on Remastered HD, always draws in SD, so phantoms are always blue silhouettes. It suits hidden clues or phantom-vision effects based on the HD screen.
