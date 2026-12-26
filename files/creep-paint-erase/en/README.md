# Creep Painted and Erased One Tile at a Time

## What the video shows
Everything happens on empty desert. The number of units on screen stays at 0 from start to finish.

- Twelve 1×1 creep tiles in a ring are painted on the left and on the right at once.
- The left ring is kept, and the right ring's 12 tiles are erased one at a time. Each erased tile goes back to plain desert.
- A `+` shape is painted fresh where the right ring used to be.

## Concepts
```
 Paint                                          Erase
 ① Air dummy + creep-paint bit + footprint     ② Non-Zerg ground building + Zerg bit + 1×1 size
    CreateUnit                                    CreateUnit on the creep tile (Zerg bit allows it on creep)
    → creep paint covers only those tiles         → MoveUnit to an empty staging tile
    → restore tables · RemoveUnitAt                  the 1×1 starting tile joins the creep decay queue
                                                  → RemoveUnitAt at 1×1 on the staging tile · restore tables
        │                                               │
        └──────── done in the same trigger tick, 0 units left ────────┘
                                                        ▼
                                          ③ Decay queue ── one tile back to the original terrain every 10 frames
```

### ① Painting with an air dummy — create it with the creep-paint bit on
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md), [Unit collision boxes and building footprints](concepts/collision-box.md)

For a non-building air unit (a type with `0x01` off in [Units.dat - Advanced Flags](reference.md#eud-664080)), `CreateUnit` skips both the building placement check and the tile occupancy bit (`0x08000000`) write. But if the creep-paint bit (`0x20000`) in the same table is on, it calls creep painting right away, before the collision push.
- Creep painting reads the width and height from [Units.dat - Building Dimensions](reference.md#eud-662860), backs up the original terrain tile of exactly the `[tx, tx+tw) × [ty, ty+th)` tiles, writes creep tiles and the tile creep bit (`0x00400000`), then fixes the edges in all 8 directions.
- The unit does not spread on its own, so the extra-spread candidate list is empty and it ends at once with no randomness. The decay-cancel step that follows also clears any pending decay mark (`0x10000000`) on those tiles in the same tick.
- Use the supply-free Kakaru (`94`) or the stock Wraith (`8`) as the dummy. Right after creating it, restore both tables and remove it on the spot with `RemoveUnitAt`.

```eps
const fa = 0x664080 + paintUid * 4;   // Advanced Flags
const ba = 0x662860 + paintUid * 4;   // Building Dimensions
const of = dwread(fa); const ob = dwread(ba);
setloc(loc, cx - 4, cy - 4, cx + 4, cy + 4);
dwwrite(fa, of | 0x20000);            // creep-paint bit
dwwrite(ba, (tw << 5) | (th << 21));  // number of tiles to paint
CreateUnit(1, paintUid, loc, owner);  // creep is laid as it is created
dwwrite(ba, ob); dwwrite(fa, of);     // restore in the same tick
// narrow the location to the created unit's position, then RemoveUnitAt
```

### ② Erasing with a non-Zerg building — place it on creep, then move it off
Turning on the Zerg bit (`0x01`) in [Units.dat - Group Flags](reference.md#eud-6637a0) changes the placement-forbidden mask from `0x28C00000` to `0x28800000`. The building can then be placed both on creep (`0x00400000`) and on bare ground.
- Create a non-Zerg ground building such as an Academy (`112`) on the creep tile to erase, with the Zerg bit and a 1×1 size.
- `MoveUnit` it to an empty staging tile. Right after clearing the starting tile's occupancy bit, the engine adds only one tile of the current footprint (1×1) to the creep decay queue and sets `0x10000000`.
- In the same tick, `RemoveUnitAt` it on the staging tile, still at 1×1. The staging tile's occupancy and the sprite display (`0x20` in [Draw Flags](reference.md#csprite-0e)) are released at once, and both tables are restored. So next frame's [Die](reference.md#dat-orders-0) handling does not wrongly run "remove creep when a Zerg building is destroyed", and no ghost occupancy is left on the staging tile.
- Since creating, moving and removing all finish in one tick and the staging tile is cleared right away, the same single staging tile can be reused again and again.

```eps
dwwrite(ba, (1 << 5) | (1 << 21));    // Building Dimensions = 1×1
bwrite(ga, og | 0x01);                // Group Flags: Zerg bit
CreateUnit(1, eraseUid, locCell, owner);
setloc(locStage, sx - 4, sy - 4, sx + 4, sy + 4);
MoveUnit(1, eraseUid, owner, locCell, locStage); // starting tile joins the decay queue
const fx = wread(u + 0x28); const fy = wread(u + 0x2A);
setloc(locStage, fx - 2, fy - 2, fx + 2, fy + 2);
RemoveUnitAt(1, eraseUid, locStage, owner);      // remove at 1×1 on the staging tile
dwwrite(ba, ob); bwrite(ga, og);                 // restore in the same tick
```

### ③ The decay queue — how fast terrain comes back
Tiles in the queue return one at a time to the backed-up original terrain, starting with those that have fewer creep neighbors.
- With 1 to 256 tiles waiting, one tile is restored every 10 frames; above that it gets faster, and from 897 tiles on one tile is restored every 2 frames. When many tiles are erased at once, a single tile can wait longer than 10 frames.
- The decay queue holds up to 1024 tiles. When full, only new entries stop, safely. Painting creep again on a waiting tile takes it out of the queue at once.

## Caveats
- **All three tables are shared by every player.** [Units.dat - Advanced Flags](reference.md#eud-664080), [Units.dat - Building Dimensions](reference.md#eud-662860) and [Units.dat - Group Flags](reference.md#eud-6637a0) apply to the whole type, so always restore the original values inside the same trigger tick. That keeps fog-of-war ghosts and the placement preview clean.
- **A supply building as dummy shakes supply for one frame.** Erasing with a Supply Depot (`109`) raises max supply by 8 for one frame before cleanup. To avoid even that flicker, use the supply-free Kakaru (`94`), Academy (`112`) or Engineering Bay (`122`).
- **Guard map edges and size signs up front.** The engine's creep painting and terrain checks do not look at the four map edges and read the footprint as signed 16-bit values. Before calling, check the [MapSize](reference.md#game-e4) range and the [Units.dat - Unit Dimensions](reference.md#eud-6617c8) collision box margins, and never use negative sizes. Keep one painted rectangle within 32 tiles on each side.
- **Some tiles will not paint or erase.** Unbuildable terrain and the single row just above cliffs or water are skipped by the terrain check. Erasing fails (`0`) if a building or ground unit stands on the tile, and tiles backed by a living creep building such as a Hatchery or Creep Colony do not decay.
- **Run it on every player in the same tick.** All table edits and restores finish inside a synced trigger tick with no local branches or local reads, so the game does not desync. Use only P1–P8 (`0–7`) as owner.
