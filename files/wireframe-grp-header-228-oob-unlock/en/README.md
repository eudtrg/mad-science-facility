# Multi-Select and Transport Panels That Draw High-ID Units

## What the video shows
Units numbered 131 or higher, such as the Hatchery, Nexus, Pylon, Gateway and Khaydarin Crystal, are shown in the bottom status panel slots. In the stock game these scenes would crash.

- `[J]`: Drag-selecting 12 Hatcheries, Gateways, Pylons and Khaydarin Crystals shows all 12 graphics in the multi-select slots.
- `[K]`: Filling one Shuttle with a Nexus (4 slots), Gateway (2), Pylon (1) and Crystal (1) shows the four graphics at their sizes in the transport slots.
- `[L]`: A mixed selection of Marines, Ghosts, Pylons and Crystals still shows the moved Marine and Ghost graphics. The theme of the high-ID slots switches between Terran buildings and Protoss/Zerg units, and switching between SD and HD with `[F5]` draws the same way.

## Concepts
```
 GrpWire.grp (multi-select, 131 frames) · TranWire.grp (transport, 106 frames) composite buffers
        │  drawing a unit whose ID ≥ frame count in that slot reads outside the buffer
        ▼
 ① Reload              ── writing into a buffer makes the next frame reread the frame count with no cap and decode everything
 ② Header growth       ── 228 frames push the header out to 0x0726, covering the first two graphic blocks
        │                  move blocks → redirect references → fill new slots → frame count 228
        ▼
 ③ Hash-picked graphic ── copy a whole 8-byte stock entry into each new slot → same hash, drawn as the stock graphic
 ④ Transport slot size ── the box size follows the loaded unit's Transport Space Required
 ⑤ Per-window theme    ── the two buffers and hashes are outside the multiplayer sync check
```

### ① When the buffer is reread — writes register on the next frame
[GrpWire.grp Pointer](reference.md#eud-68c1fc) and [TranWire.grp pointer](reference.md#eud-68c1f4) hold the start addresses of the composite graphic buffers for the multi-select and transport slots. Only read these two fields; write inside the buffers they point to.
- A buffer is a 6-byte header (the first 2 bytes are the frame count), then an 8-byte entry per frame (x, y, width, height, 4-byte data offset), then the RLE graphic blocks.
- Writing any byte in a buffer makes the engine mark it changed, and on the next frame it reads the frame count with no upper-bound check. It rebuilds the frame table to that size, decodes every frame using each entry's width, height and data offset, and stores a CRC32 hash.

### ② Header growth and block moves — the write order is fixed
Raising the frame count to 228 pushes the header end out to `0x0726`, over the first two RLE blocks (the Marine and Ghost graphics). So the four steps run in this order, all within one trigger run.
1. Copy the blocks that will be covered to other places in the buffer (offsets from the buffer start). On the multi-select side, the Marine block `0x041E` (623 bytes) goes to `0x3A2F` and the Ghost block `0x068D` (497 bytes) to `0x2FD8`; on the transport side, both blocks (`0x0356`, `0x05C5`) are packed back to back into one spot at `0x2A60` (1,380 bytes).
2. Redirect the original owners of those spots to other entries with the same graphic. On the multi-select side, entry 21 (Tom Kazansky) becomes the Wraith entry and entry 33 (Scanner Sweep) becomes the moved Marine entry, and frames that used the Marine or Ghost graphic get only their data offset changed. On the transport side, entries 17 and 21 share the same 1,380-byte block, so redirecting both to the Goliath entry frees that whole block.
3. Copy a full 8-byte stock unit entry into every new slot (multi-select `131..227`, transport `106..227`).
4. Write the frame count `228` last.

An RLE block stores its row offsets relative to the block start, so moving it whole decodes the same. The Marine and Ghost frames with only their data offset changed keep the same hash.

```eps
// 1. copy the leading blocks the header will cover to their new spots
evacSumGrp0 = copyBytes(gw + GRP_EVAC0, gw + GRP_HEAD0, BLOCK0_SIZE);
evacSumGrp1 = copyBytes(gw + GRP_EVAC1, gw + GRP_HEAD1, BLOCK1_SIZE);
evacSumTran0 = copyBytes(tw + TRAN_EVAC0, tw + TRAN_HEAD0, BLOCK0_SIZE);
evacSumTran1 = copyBytes(tw + TRAN_EVAC1, tw + TRAN_HEAD1, BLOCK1_SIZE);
// 2. redirect the spots' original owners and frames using the leading blocks
redirectGrpWire(gw);
redirectTranWire(tw);
// 3. fill every new slot with a stock entry
writeGrpHighEntries(gw, 0);
writeTranHighEntries(tw, 0);
// 4. frame count goes last
writeU16LE(gw, FRAMES_FULL);
writeU16LE(tw, FRAMES_FULL);
```

### ③ Hash-picked graphics — new slots copy a whole entry
When the status panel picks a unit graphic, it compares the unit ID with the frame count, then finds the stock frame with the same hash and draws it under that number (multi-select `0..130`, transport `0..105`).
- So each new slot's entry must be an exact 8-byte copy of a stock unit entry. Only an identical hash makes both HD and SD switch to a graphic inside the stock range. Changing only the data offset leaves a mismatched size and breaks decoding.
- With a frame count of 228, IDs up to 227 pass the comparison, so high-ID units are drawn within range.

### ④ Transport slot size — the loaded unit sets the box
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

The transport slot box is sized separately from its graphic, by the loaded unit's [Units.dat - Transport Space Required](reference.md#eud-664410). `1` is 32×32, `2` is 32×64, `4` is 64×64, and units with any other value are not drawn in the transport slots. If the linked stock graphic does not match the box size, it sits off the slot, so pick a stock unit graphic of the same size. The demo map sets Nexus 4, Gateway 2, Pylon 1 and Crystal 1 to fill all 8 Shuttle slots.

### ⑤ Per-window theme — buffers outside the sync check
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The two buffers and the hash table are not part of the multiplayer sync check, which only hashes units, resources, shared random numbers, tiles and vision. So the 228 expansion and theme switches can differ per window without desyncing the game. To change the theme in one window only, single out that window with the low byte of [Local Nation ID](reference.md#eud-512684) and copy the new slot entries again.

## Caveats
- **32-bit only.** Running it in SD graphics on 64-bit StarCraft: Remastered crashes the game, so use it only on 32-bit builds.
- **[Units.dat - Transport Space Required](reference.md#eud-664410) is a global field.** A changed size applies to that unit type for every player, and transports count their capacity with it, so every window must write the same value on the same frame. To drag-select high-ID buildings and load them into a Shuttle, the demo map also clears the building and air bits of the Hatchery, Nexus, Pylon and Gateway, the Gateway's requires-psi bit and the Crystal's single-entity bit in [Units.dat - Advanced Flags](reference.md#eud-664080). That is global too, and not needed for the technique itself.
- **Never write to the buffer address fields, and write data offsets one byte at a time.** Read the two address fields and write only inside the buffers. Data offset fields sit at a multiple of 4 plus 2, so do not write them with a single 4-byte write.
- **Do not change the order of the four steps.** Writing new slots before moving the blocks overwrites the Marine and Ghost graphics. If the raised frame count gets registered on the next frame before all new slots are filled, the unfinished entries get decoded too.
- **If the layout is not stock, nothing is written.** When either buffer differs from the measured stock layout (frame counts 131 and 106, leading block and destination positions), the function writes nothing and returns `0`. If it is already 228, it does not move anything again.
- **Switch themes only once, on the frame the key is pressed.** Each switch rewrites 219 entries (1,752 bytes) one byte at a time. Never branch synced trigger conditions or unit creation on the theme or frame count you read; use them only for that window's screen.
