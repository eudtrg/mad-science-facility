# Unclickable Floor Decals

## What the video shows
- Part 1: Rock, lava and crystal decals are laid down one by one mid-game, and units simply walk over them.
- Part 2: A drag box selects only the units and never the decals. An SCV builds a Supply Depot right on top of a lava decal.
- Part 3: The same decal pieces are recalled to an off-screen corner and laid again at new spots.

## Concepts
```
 ① Floor decal type          ── turn the Terran Beacon into a height-0, air, invincible, tiny-box type
        │
        ▼ only while creating
 ② Image swap                ── swap the beacon's image to a floor image, create it in a corner, restore → piece pool
        │
        ▼ when laying
 ③ Move with the subunit bit ── MoveUnit with 0x10 on → not entered in the position search list, so clicks, drags and builds skip it
        │
        ▼ when taking away
 ④ Recall order              ── corner position plus order 155 → the engine moves it and re-registers it in the search list
```

### ① Floor decal type — stick the beacon to the floor
At start, modify the [Terran Beacon](reference.md#dat-units-195) (sprite [Terran Beacon](reference.md#dat-sprites-284)) once.
- Set [Units.dat - Advanced Flags](reference.md#eud-664080) to `0x20000004`. This drops the building flag and makes it air and invincible.
- Set all four directions of [Units.dat - Unit Dimensions](reference.md#eud-6617c8) to `1`. That is 1 pixel each way from the center, a 3×3-pixel box counting both edges.
- Shrink [Units.dat - Building Dimensions](reference.md#eud-662860) to `0x00030003` (3×3 pixels).
- Set [Units.dat - Elevation Level](reference.md#eud-663150) to `0`. Sprites are drawn from the lowest height up, so it is drawn before ground units at height `4` and lies like a floor.

### ② Image swap — change it only at the moment of creation, then restore
→ Concept card: [Images and iscript](concepts/iscript.md)

The image and iscript are copied once when a unit is created. Change them right before creating and restore them right after, and the created piece keeps that look.
- Change cell 284 of [Sprites.dat - Image](reference.md#eud-666160) to the floor image you want (for example [2/28 Ash](reference.md#dat-images-605)).
- For that image, set [Images.dat - Iscript ID](reference.md#eud-66ec48) to `89` (a still, non-turning script), and [Images.dat - Graphics Turns](reference.md#eud-66e860), [Images.dat - Clickable](reference.md#eud-66c150), [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) and [Images.dat - Drawing Function](reference.md#eud-669e28) to `0`.
- Create it for P1 at a corner position, restore the original values, then hand it to P12 with `GiveUnits`, since `CreateUnit` does not create for P12. Pieces made this way form the corner pool.

```eps
const oImg = wread(0x666160 + 284 * 2); const oScr = dwread(0x66EC48 + 605 * 4);
wwrite(0x666160 + 284 * 2, 605);          // Sprites.dat - Image: floor image
dwwrite(0x66EC48 + 605 * 4, 89);          // Iscript ID: still, non-turning
bwrite(0x66E860 + 605, 0); bwrite(0x66C150 + 605, 0);
bwrite(0x66D4D8 + 605, 0); bwrite(0x669E28 + 605, 0);
CreateUnit(1, "Terran Beacon", $L("LocHome"), P1);
wwrite(0x666160 + 284 * 2, oImg); dwwrite(0x66EC48 + 605 * 4, oScr);
GiveUnits(1, "Terran Beacon", P1, $L("LocHome"), P12);
```

### ③ Move with the subunit bit — skip the position search list
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Turn on the subunit bit `0x10` in the beacon's Advanced Flags only for the moment of `MoveUnit`, and the moved piece is not registered in the position search list. It drops out of clicks, drags, building placement and the next `MoveUnit`. Turn the bit off right there.

```eps
DoActions(
    SetMemoryX(0x664080 + 4 * 195, SetTo, 0x10, 0x10),   // subunit bit on
    MoveUnit(1, "Terran Beacon", P12, $L("LocFrom"), $L("LocTo")),
    SetMemoryX(0x664080 + 4 * 195, SetTo, 0, 0x10)       // off right away
);
```

### ④ Recall order — send it back to the corner and re-register it
→ Concept card: [Current order](concepts/current-order.md)

With `0x10` off, write the corner position to the piece's [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), and set [Main Order ID](reference.md#cunit-4d) `155` ([Unknown CTF COP 2](reference.md#dat-orders-155)), [Main Order State](reference.md#cunit-4e) `0` and bit 0 of [Order Signal](reference.md#cunit-4f) together.
- The engine moves the piece to that position and puts it back in the position search list. After that, it can be laid again with `MoveUnit` as in ③.
- Next frame, set the order back to [Nothing 2 (Normal)](reference.md#dat-orders-23). The same pool pieces can be recalled and laid again any number of times.

## Caveats
- **Do not create pieces with `0x10` on.** If a unit created that way is removed with `RemoveUnit`, the owner's unit count underflows below zero. Create the corner pool without `0x10` and reuse it with `MoveUnit` and order 155.
- **Turn the subunit bit on and off within the same action group.** Advanced Flags are shared by every player's beacons, so leaving it on lets any beacon created or moved meanwhile drop out of the list too.
- **Each piece uses one unit, one sprite and one image.** Stay within the limits of 1,700 units, 2,500 sprites and 5,000 images; each piece also leaves a small dot on the minimap.
- **The modified beacon cannot double as a regular beacon.** Its Units.dat values change for the whole map.
- **The recall order is reset next frame.** Use it with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`) so triggers run every frame.
