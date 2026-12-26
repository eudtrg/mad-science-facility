# A Location That Points Different Units to Different Places

## What the video shows
- `[J]` Three Marines and one Supply Depot in the waiting area are moved with `MoveUnit` to the same location. The Marines gather at the arena center, while the Supply Depot is moved to the map's top-left corner.
- `[K]` Creating Marines at the same location makes 0 units, while a Supply Depot gets built in the top-left corner. `CenterView` also sends the screen to the top-left corner, showing the two buildings standing there.
- `[L]` One `MoveLocation` on the unlock location makes Marines spawn normally at the arena center.

## Concepts
```
 MRGN slot in the map file ── copies 32-bit coordinates into the location table as is
   Location 10  bounds [1000..1200] + top byte 0x40   (split slot)
   Location 11  bounds [1000..1200] + top byte 0x20   (unlock slot)
        │
        ▼ center = (left + right) / 2, signed 32-bit
 ① 0x40 slot: the sum overflows into the sign bit, the center goes negative, low 16 bits stay 1100
        │
        ├─ uses only the low 16 bits    non-building MoveUnit · Order · Bring   ──▶ arena center
        ├─ clamps negatives to 0        building MoveUnit · building CreateUnit · CenterView ──▶ top-left (0, 0)
        └─ treats negative as off-map   non-building CreateUnit ──▶ 0 units (fails silently)

 ② 0x20 slot: no overflow → one MoveLocation clears the high word, normal location
```

### ① Coordinates baked into the map — MRGN copies 32 bits as is
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

The map's `MRGN` chunk (5100 bytes, 255 slots × 20 bytes) copies each slot's 32-bit left, top, right and bottom coordinates into [Location Table](reference.md#game-eb70) without clamping or masking. The location table is a fixed global table starting at `0x58DC60`; each slot holds the four bounds at 4 bytes each, a 2-byte name string index and 2-byte elevation flags.
- Adding `0x40` to the top byte of the arena `[1000, 1000, 1200, 1200]` gives the split slot `(0x400003E8, 0x400003E8, 0x400004B0, 0x400004B0)`.
- Adding `0x20` to the same arena gives the unlock slot `(0x200003E8, 0x200003E8, 0x200004B0, 0x200004B0)`.
- Both slots have elevation flags `0`. Nothing is written to runtime memory or global data tables.

### ② Center overflow — low 16 bits intact, negative as 32 bits
Adding `0x400003E8` and `0x400004B0` as 32-bit values gives `0x80000898`, which sets the sign bit. The center after dividing by 2 is `0xC000044C` (`-1073740724`), but its low 16 bits are exactly `1100` (`0x044C`).
- If the high words of two opposite bounds add up to an odd number, dividing pushes 32768 into bit 15 and the low 16 bits go wrong. So keep the high-word sum even, usually by using the same value.
- If the low coordinates add up to an odd number (`L + R`, `T + B`), signed division can introduce a truncation error. Keep the low sums even too.

### ③ Each action reads it differently — one location, four outcomes
- Area searches (`Bring`, `ModifyUnitHitPoints`) compare the low 16 bits of the bounds, `[1000..1200]`, directly. They count units in the arena normally.
- Non-building `MoveUnit` and `Order` truncate the center to its low 16 bits and use the arena center `(1100, 1100)`.
- Non-building `CreateUnit` treats the negative 32-bit center as off-map and silently creates 0 units.
- Building `MoveUnit`, building `CreateUnit` and `CenterView` clamp values below 0 to 0 and snap to the top-left origin corner `(0, 0)`.

### ④ The 0x20 unlock slot — normal after one MoveLocation
`0x200003E8` plus `0x200004B0` is `0x40000898`, which does not overflow the sign, so the center is `0x2000044C`. In this state, non-building creation is blocked as off-map.
- `MoveLocation` takes the anchor unit's position `(ux, uy)` minus the old center `0x2000044C` and adds that offset to all four bounds. That addition cancels the high word `0x2000` exactly, so a single call brings it back to normal coordinates with the same arena size.
- From that moment, unit creation and camera moves work normally.

## Caveats
- **Keep MRGN at exactly 5100 bytes and leave reserved slots alone.** Do not touch `Location 1–4` (indexes `0–3`) or `Anywhere` (index `63`); bake only into empty slots. If your map build process scrambles `MRGN` to hide it, turn that off so the baked bytes stay as is in the final map.
- **Keep the sums even.** An odd high-word sum shifts the low 16-bit center by 32768, and an odd low-coordinate sum can cause truncation error. Keep elevation flags at `0`.
- **Never use MoveLocation on the split slot.** Moving it once clears the high word and removes the split, but because its center has already overflowed negative, the engine clamps the result to `0` at the top-left corner `(0, 0)`. A second `MoveLocation` is needed to reach the anchor unit, whereas only the `0x20` unlock slot moves there in one call.
- **Leave the map's top-left 6×6 tiles as empty buildable flat ground.** Buildings need room to be moved or built at the `(0, 0)` corner. If a building already stands on the `(0, 0)` tile, the next building `CreateUnit` fails placement, so clear the neighboring tiles too.
- **Non-building creation fails silently.** Non-building units created at the split slot, or at the unlock slot before unlocking, come out as 0 units with no error. Triggers that rely on the creation result must account for this.
