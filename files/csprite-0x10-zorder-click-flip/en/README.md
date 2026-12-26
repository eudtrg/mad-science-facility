# Front-Back Swap for Overlapping Air Units

## What the video shows
There is one pair of a Battlecruiser and a Carrier overlapping at the same elevation on the left and another on the right. At first, the Battlecruiser is drawn in front in both. The on-screen text shows which unit is in front and which unit a click on the overlap selected.

- Pressing `[J]` sends the left pair's Battlecruiser behind the Carrier, and clicking the overlap now selects the Carrier. The right pair stays as it was.
- `[K]` flips the right pair the same way, and `[L]` resets the layout.
- The Battlecruiser sent behind is still selected by clicking its exposed part outside the front unit's image, and its selection circle and HP bar still show.

## Concepts
```
 ① Write one field   ── writing the front unit's sprite Index zeroes Index, Width and Height (4 bytes) whatever the value
        │
        ▼
 ② Draw order        ── for air units at the same elevation, Index decides front and back → 0 means rearmost
        │
        ▼
 ③ Click order       ── clicking the overlap compares the same sort key first → the new front unit is picked
```

### ① Write one field — anything written becomes 0
→ Concept card: [Current order](concepts/current-order.md)

Sprite field writes send [Elevation Level](reference.md#csprite-0d) and [Draw Flags](reference.md#csprite-0e) to a separate copy so they never reach actual drawing. [Index](reference.md#csprite-10) alone is written straight into the real sprite.
- Whatever the value, operation (`SetTo`, `Add`, `Subtract`) or mask, all 4 bytes of [Index](reference.md#csprite-10) (2 bytes), [Width](reference.md#csprite-12) (1 byte) and [Height](reference.md#csprite-13) (1 byte) become `0`.
- No global data is touched, so only the chosen unit changes.
- The target must be alive: [HP](reference.md#cunit-08) and [Main Order ID](reference.md#cunit-4d) not `0`, and its [Sprite](reference.md#cunit-0c) pointing inside the sprite slot range on a 4-byte boundary.

```eps
function demoteZOrder(u) {
    if (u == 0 || dwread(u + 0x08) == 0 || bread(u + 0x4D) == 0) return 0; // HP, Main Order ID
    const sp = dwread(u + 0x0C);                                            // Sprite
    if (sp < 0x629D98 || sp > 0x63FD04 || (sp & 3) != 0) return 0;          // within the 2,500 base sprite slots
    dwwrite(sp + 0x10, 0); // Index write: any value zeroes Index, Width and Height (4 bytes)
    return 1;
}
```

### ② Draw order — Index decides for air units at the same elevation
When drawing sprites, the engine builds a sort key `(elevation << 27) | (ground Y << 14) | ((flags & 0x10) << 9) | Index`.
- Air units with elevation above `4` (`16`, `18` and so on) leave Y out of the key. So for air units overlapping at the same elevation, Index alone decides front and back.
- Sprites with smaller keys are drawn first and larger ones drawn over them last. Once the front unit's Index becomes `0`, it drops behind any other unit with Index above `0` immediately.
- Screen clipping and drawing only look at the width and height of the GRP frame the image points to. A live unit with Width and Height at `0` does not get culled early at screen edges or flicker.

### ③ Click order — clicking the overlap picks the new front unit
A single click compares sort keys first when two candidates overlap, and if the opaque GRP pixel of the larger-key unit is hit, that unit is picked right away. So clicking an opaque point in the overlap picks the new front unit.
- A candidate whose opaque pixels are not hit falls back to an area comparison: its area computed from [Units.dat - Building Dimensions](reference.md#eud-662860) is compared with a stored baseline.
- The baseline starts from this placement-size table, and when the front candidate is replaced by a pixel hit, that sprite's area (Width × Height) is stored as the baseline.
- The unit sent behind is picked by clicking its exposed part only outside the front unit's image rectangle; clicking an empty pixel of the front image inside that rectangle ignores the rear unit's pixels and picks the unit with the smaller placement-size area. Its selection circle and HP bar are unchanged.

## Caveats
- **It cannot be undone.** There is no write path that restores Index to its old number. Even after the unit dies and its sprite slot is reused, only Width and Height return to match the new GRP; Index stays `0` until the game ends.
- **Index alone decides front and back only in narrow cases.** Ground units (elevation `4` or less) have Y in the sort key, so Index only breaks ties when Y is exactly equal. Zeroing both overlapping units causes no flicker while both stand still. When two units share a sort key, sprites appearing or moving nearby can flip which is in front. It does not flip when no other sprite shares that key and none drawn in front of them exist on screen or in the 4 tile rows above and below. Drag selection of 12 or fewer stays the same; only drags over 12 let larger-key units push out units with Index `0`.
- **Do not use it on buildings under construction or decorative sprites.** A Terran building under construction gets Width and Height `0`, so the building SCV sticks to its center instead of circling it. Effect (standalone) sprites used for decorations are skipped by the vision pass and vanish from the screen, whereas bullet sprites check vision on their own tile and do not vanish, and neither is clickable to begin with (click checks use Width and Height only for building remnants left in fog).
- **In multiplayer, never branch on the Index value.** The write itself applies identically to the same unit for every player, but local fog remnants and Pylon power displays use the same sprite free list, so the Index value can differ per player. Do not drive synced actions such as unit creation or orders from the value read.
- **Extended sprite slots are out of reach.** Sprite slots beyond 2,500 lie outside the writable range, so always check that the [Sprite](reference.md#cunit-0c) value is within the base sprite slots.
