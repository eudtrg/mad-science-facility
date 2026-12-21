# An Opening Camera Studio Just for Observers

## What the video shows
The left side is P1's window and the right side is an observer window of the same game. The on-screen text is each window's current camera position and opening position.

- When the game starts, P1 opens at the base with the Command Center and Barracks, and the observer opens at a studio set up at the map's top-left `(0, 0)`.
- In both windows, clicking the minimap to go elsewhere and then pressing `F2` to `F4` takes P1 back to the base and the observer back to the studio.

## Concepts
```
 scenario.chk: … [UNIT #1: units · Start Location …] … [UNIT length 0]   ← last 8 bytes of the file
                        │                                    │
 ② UNIT #1 ─ local player's Start Location → Screen Tile Position (base)
             temporary start table → Start Locations
 ③ UNIT #2 ─ 0 units → only copies the zero-filled temporary table to Start Locations (all 8 = (0, 0))
        │
        ▼ after units are placed
 ④ Opening camera ─┬ player (not replay)   → Screen Tile Position × 32 = base
                   └ observer · replay     → first human slot's Start Locations = (0, 0)
                   → that position is copied to Saved Screen Positions F2–F4
```

### ① Sections with the same name run twice — append an empty UNIT at the end
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

When the game starts, the engine scans `scenario.chk` from the front, stacks the sections in order, and stops when the next section's position runs past the end of the file. It then calls a handler per name; if a name appears twice, its handler runs twice.
- What you append is `"UNIT"` plus length `0`, 8 bytes in all. The normal `UNIT` (`UNIT #1` below) is handled first and the empty `UNIT` at the end of the file (`UNIT #2`) after it.
- The map code never moves the camera, and there are no EUD writes.

```python
EMPTY_UNIT_CHUNK = b"UNIT\x00\x00\x00\x00"

def append_empty_unit_to_chk(raw: bytes) -> bytes:
    chunks, _ = _scan_chunks(raw)          # stops before a section that runs past the end
    parts, unit_count = [], 0
    for off, name, length in chunks:
        if name == b"UNIT":
            if length == 0:
                continue                   # drop any empty UNIT already appended
            unit_count += 1
        parts.append(raw[off : off + 8 + length])
    if unit_count == 0:
        raise ValueError("no UNIT chunk with units")
    parts.append(EMPTY_UNIT_CHUNK)         # append exactly one at the very end
    return b"".join(parts)
```

### ② UNIT #1 — sets the base opening view
The `UNIT` handler builds a zero-filled 32-byte temporary start location table, then reads units one by one.
- On a Start Location, it writes the position into the owner's entry of the temporary table. If this is not a replay and the owner is the local player, it writes the base's opening screen tile position to [Screen Tile Position](reference.md#game-e0).
- At the end of the handler, it copies the whole temporary table to [Start Locations](reference.md#game-e630).

### ③ UNIT #2 — only clears the start location table
Length `0` passes the 36-byte unit size check (`0 % 36 == 0`), and a 0-byte buffer request is rounded up to a 1-byte allocation, so it goes through without errors.
- With 0 units, the unit loop is skipped entirely. The opening screen tile and the units already placed stay as they are.
- Only the final copy runs, and the zero-filled temporary table overwrites [Start Locations](reference.md#game-e630), so all 8 start locations become `(0, 0)`.

### ④ Opening camera — splits two ways
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

After units are placed, the opening camera routine runs. It branches on this window's [Local Human ID](reference.md#eud-512688) (players `0` to `7`, observers `0x80` to `0x83`).
- If it is not an observer and not a replay, it moves the screen to the [Screen Tile Position](reference.md#game-e0) tile times 32 in pixels, which is the base.
- Observers and replay viewers read the first human slot's entry in [Start Locations](reference.md#game-e630). The table is all `(0, 0)`, so they land at the map's top-left.
- The routine then copies the screen position at that moment into the three `F2` to `F4` entries of [Saved Screen Positions](reference.md#game-180). So pressing `F2` to `F4` later takes each back to where they started.

### The lobby preview stays the same
The lobby minimap uses a preview-only `UNIT` parser, separate from the in-game one, to gather start locations and mineral/gas markers. It collects markers from `UNIT #1`, and on the empty `UNIT #2` there is nothing to read, so it returns success without clearing the list. The lobby still shows the original start location markers.

## Caveats
- **Fix the race of active slots to Zerg, Terran or Protoss.** If a human or computer slot's `SIDE` is `5` (User Selectable), the engine creates a main building and 4 workers for that slot at its start location even in UMS. The table is `(0, 0)`, so a stray base appears in the top-left studio. Set every active slot to `0` (Zerg), `1` (Terran) or `2` (Protoss).
- **Strip fake sections that run past the end of the file first.** Some map protection appends a fake `ISOM` section larger than the file to the end of `scenario.chk`. If you append the empty `UNIT` after it, the engine stops reading at the fake section and never reaches the empty `UNIT`. Remove out-of-range trailing sections first, then append the 8 bytes at the very end.
- **The start location table stays `(0, 0)` all game.** [Start Locations](reference.md#game-e630) is shared by all players, so triggers or AI scripts that read start locations during the game point at the map's top-left. Use locations when you need a reference point.
- **Print observer-window text with `DisplayText`.** Observers have a local slot number of `0x80` to `0x83`, so `eprintf`, which prints on the error line, does not show on their screen. Output that uses `DisplayText`, such as `printAt`, does.
- **Keep player bases and chokepoints out of the studio area.** The observer's opening view is one screen at the map's top-left. Put a broadcast stage or guide units there; observers can leave freely via the minimap and come back with `F2` to `F4`.
