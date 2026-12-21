# Unit collision boxes and building footprints

> The pixel box a unit takes up and the tile size a building takes up. The first is used for movement and hit checks, the second for placement and tile occupancy, and they change separately.

```
Unit Dimensions        pixels from the center ● in four directions (16 bits each)
            Top
       ┌─────────┐
  Left │    ●    │ Right   movement collision · unit search · range · drag select · location conditions
       └─────────┘
          Bottom

Building Dimensions    width × height in pixels
  building created ──▶ snapped to the tile grid ──▶ inside map · free tiles check ──▶ tiles occupied

Staredit Availability Flags 0x0002 ──▶ trigger CreateUnit can make the type
```

### Units.dat - Unit Dimensions
[Units.dat - Unit Dimensions](../reference.md#eud-6617c8) is four 16-bit pixel extents from the unit center to the left, top, right and bottom. Each side is set on its own, so a box can be asymmetric, and it does not turn with the unit's facing.
- Movement collision and unit search check overlap with this box. Weapon range and auto-acquire distance are also measured between box edges.
- Location conditions such as Bring count a unit when its box edge touches, not its center. Drag select also checks only box overlap.
- The area a Disruption Web covers reads the web's box every frame with no upper limit. Widening the box alone makes a barrier that covers far beyond the sprite.

### Units.dat - Building Dimensions
[Units.dat - Building Dimensions](../reference.md#eud-662860) is a pixel size with the width in the low 16 bits and the height in the high 16 bits. Placing a building snaps it to the tile grid, checks that this box is inside the map and the tiles are free, then occupies those tiles.
- A changed value applies from the next placement check. Tile occupancy of buildings already placed is not recalculated.
- For a building spot, CreateUnit checks only map bounds, terrain, tile occupancy, resource distance and unit overlap. It ignores power, creep and gas requirements.

### Opening a type to triggers
A type without `0x0002` in [Units.dat - Staredit Availability Flags](../reference.md#eud-661518) cannot be made by triggers. For types that stock leaves closed, such as Disruption Web or doors, write `0x1CF`, the same value as the Marine.
- A barrier is made in this order: open the flags, create it at stock size, then widen Unit Dimensions.

### Size before and after a morph
A morph keeps the center position and changes only the type. Tile occupancy was stamped with the placement size at placement time, so if the sizes differ, the stamped tiles and the new type's box point at different tiles.
- For a morph from a 4×3 building to a 2×2 building, set both types' Building Dimensions and Unit Dimensions to the same values.

## Caveats
- **Keep each side of the box at 8,192 or less.** Past that, the signed 16-bit value flips and the box lands on the wrong side.
- **A widened box also applies to the creation placement check.** When creating a ground unit inside a barrier, briefly restore the barrier unit's box to stock size and widen it again in the same frame.
- **Do not set the Building Dimensions width or height to `0`.** Units of that type and their subunits are not drawn, and their fog ghost stays even after vision opens.
- **Do not place a building whose top edge sticks out above the map.** A building in such a spot writes its tile occupancy to memory outside the map.
