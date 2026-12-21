# Grass Covered in Invisible Creep

## What the video shows
The left side is the stock tile, the right side is the same tile with only the bit turned on. Neither side shows any creep graphics.

- `[J]` Larvae on grass: the three Larvae on the left die at once, while the four on the right survive, wander only inside the area and morph into Zerglings.
- `[K]` Terran building and landing: on the left grass a Supply Depot can be built and a Barracks can land, but on the right grass both are refused with "You can't build there" even though the placement looks green.
- `[L]` Unbuildable rock: everything is refused on the left, while on the right the Zerg AI completes a Spawning Pool, Evolution Chamber and Hydralisk Den without creep.

## Concepts
```
 MTXM tile word in the map file (16 bits)   0x0080 grass  →  0x8080
        │ bake with bit 15 on                 0x00C0 rock   →  0x80C0
        ▼ map load
 ① Runtime tile flags
      internal creep bit 0x00400000 = 1   ← what game checks read
      visible creep bit  0x40000000 = 0   ← what the screen and preview read
      graphics drawn from the low 15 bits, so plain grass and rock stay as is
        │
        ├─ ② Larva idle order        reads only the internal bit → survives and never leaves the area
        ├─ ③ Terran/Protoss placement preview reads the visible bit (green) · actual placement reads the internal bit (refused)
        └─ ④ Creep-requiring Zerg buildings  creep-only check → ignores the unbuildable bit → AI builds on rock
```

### ① One bit 15 — only invisible creep is turned on at map load
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

When the map loads, if the top bit of an `MTXM` word (bit 15, `0x8000`) is on, the tile loader adds only the internal creep bit (`0x00400000`) to the runtime tile flags that [Tile Flags Pointer](reference.md#eud-6d1260) points to, and leaves the visible creep bit (`0x40000000`) at 0.
- The terrain and minimap draw the original tile from the low 15 bits (`0x7FFF`). The HD creep check only recognizes the stock creep tile group (`0x0010`), and the creep edge drawing sees an edge table that starts at 0 and stops right away. So no creep is drawn anywhere: HD, SD, the minimap or the lobby.
- On Badlands, grass `0x0080`–`0x0083` is walkable and buildable, and rock `0x00C0`–`0x00C3` is walkable but unbuildable. Add `0x8000` and bake them as `0x8080` and `0x80C0`.
- Only the map file changes, so no memory-writing triggers are needed.

```eps
// Tile check before baking: walkable, not empty or stock creep, outside the bottom edge
function encodeInvisibleCreepTile(baseTile, walkable, tx, ty, mapW, mapH) {
    const raw = baseTile & 0x7FFF;
    if (walkable == 0 || raw == 0) return 0;
    if ((raw & 0x7FF0) == 0x0010) return 0;                    // stock creep tile group
    if (ty == mapH - 1) return 0;                              // bottom row
    if (ty == mapH - 2 && (tx < 5 || tx >= mapW - 5)) return 0; // 5 tiles at each end of the row above
    return raw | 0x8000;
}
```

### ② Larvae living on bare grass — an invisible fence
The Larva's default order [Idle (Larva)](reference.md#dat-orders-77) checks only the internal creep bit, both when deciding whether it survives and when picking the next tile to wander to.
- Inside a `0x8080` area surrounded by normal terrain, Larvae keep surviving.
- Tiles outside the area drop out of the move candidates on their own, so the Larvae stay trapped inside an invisible fence. [Unit Morph](reference.md#dat-orders-42) works normally.

### ③ A green mirage for Terran and Protoss — the preview and the real check disagree
Placement checks for non-Zerg buildings read the visible creep bit during the on-screen preview, so the spot looks green even on `0x8080`.
- The actual placement command, SCV construction [Build (SCV)](reference.md#dat-orders-30) and Terran landing [Land (Building)](reference.md#dat-orders-71) read the internal creep bit and refuse with an error at once.

### ④ The Zerg AI building on unbuildable rock — the creep-only check ignores the unbuildable bit
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Zerg buildings with the requires-creep bit (`0x00020000`) in [Units.dat - Advanced Flags](reference.md#eud-664080) go through a creep-only check instead of the normal building check. That path and the occupancy check after it never look at the unbuildable bit (`0x00800000`).
- The Zerg AI and the Drone build orders [Drone Start Mutate](reference.md#dat-orders-25) → [Land (Drone)](reference.md#dat-orders-70) → [Drone Mutate](reference.md#dat-orders-26) read only the internal creep bit and start building right on `0x80C0` rock.
- The buildings that take this path are creep-requiring ones such as the Spawning Pool, Evolution Chamber, Hydralisk Den, Creep Colony, Spire and Nydus Canal. The Hatchery (`131`) uses the normal check and the Extractor (`149`) uses the gas-building check, so they are left out.
- Whether a building is Zerg is read from `0x01` in [Units.dat - Group Flags](reference.md#eud-6637a0).

## Caveats
- **Bake only walkable, non-creep tiles.** Unwalkable tiles like water (`0x0060`) or cliffs fail the check that the Drone can reach the tile. Leave out the stock creep tile group (`0x0010`) and the empty tile (`0x0000`) too.
- **Keep it off the map's bottom edge.** Right after filling the tile flags, the loader clears the internal creep bit on the entire bottom row and on the 5 tiles at each end of the row above it.
- **If real creep covers it and then recedes, it is gone for good.** If a Creep Colony or Hatchery spreads creep over the area and then dies so the creep recedes, the recede step ignores bit 15 and overwrites the base terrain flags, and the internal creep bit never comes back. Keep this area well away from creep-spreading buildings.
- **Human Zerg players cannot build on it directly.** The preview finds no visible creep and blocks it with a red placement. Direct construction on rock only opens for the Zerg AI and the Drone build-order path.
- **To stay invisible after completion, pick buildings that do not spread creep.** Creep Colonies, Sunken Colonies and Spore Colonies spread real creep once complete, which reveals the area.
