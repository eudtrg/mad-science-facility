# A Supply Depot Console That Summons Bosses from the Fog

## What the video shows
- Selecting the western Supply Depot shows, in the panel below, the wireframes and health colors of eight invincible enemy bosses (2 Ultralisks, 2 Reavers, 2 Archons, 1 Dark Archon, 1 Siege Tank) inside the black fog to the east. P1 has never revealed that area.
- Pressing `[U]` teleports all eight around the central Pylon at the same moment. The Siege Tank comes with its turret.
- `[J]` scatters them back into the fog, and `[U]` pulls them in again. It repeats as often as you like.
- Destroying the depot with `[K]` kills all eight invincible bosses on the same frame.

## Concepts
```
 ① Bunker panel on a depot ── capacity 8; copy the Bunker's status panel row and button row onto the depot's
 ② Plant the handles       ── load eight dummy Marines properly, then clear only their loaded bit and remove them
        │                     the depot's eight load slots keep (unit slot index + generation) handles
        ▼ in the same trigger tick
 ③ Bosses into the freed slots ── the free pool hands out the most recently returned slots first, so the bosses take those eight
        │                         undoing the +1 generation from creation makes them match the handles
        ▼
 ④ Building unload path    ── [U]: walks all eight slots in one tick, teleporting each boss around its anchor building
                              depot destroyed: kills the living bosses in the eight slots with no invincibility check
```

### ① Bunker panel on a depot — moves the status panel and unload button over
→ Concept card: [Command card](concepts/button-set.md)

These are all global tables written once at map start.
- Set the Supply Depot's (`109`) [Units.dat - Transport Space Provided](reference.md#eud-660988) to `8`.
- Copying the Bunker's (`125`) 12-byte [Unit Information](reference.md#eud-5193a0) row (status panel check and draw) onto the depot's row shows an 8-slot transport wireframe panel under the depot.
- Copying the Bunker's [s_button Offset](reference.md#eud-5187e8) row onto the depot's row adds the `[U]` unload-all button to its command card. Write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the current card right away.
- Lower [Units.dat - Transport Space Required](reference.md#eud-664410) for the boss types to link (Ultralisk `39`, Reaver `83`, Archon `68`, Dark Archon `63`, Siege Tank `5`) from the stock `4` to `1`, so that the eight slots never add up to more than 8.

```eps
bwrite(0x660988 + 109, 8);               // Transport Space Provided: 8 slots on the depot
bwrite(0x664410 + 39, 1);                // Transport Space Required: Ultralisk takes 1 (same for other bosses)
const uiDst = 0x5193A0 + 109 * 12;       // depot row in the global Unit Information table
const uiSrc = 0x5193A0 + 125 * 12;       // Bunker row
dwwrite(uiDst, dwread(uiSrc)); dwwrite(uiDst + 4, dwread(uiSrc + 4)); dwwrite(uiDst + 8, dwread(uiSrc + 8));
const btDst = 0x5187E8 + 109 * 12;       // depot row in the global s_button Offset table
const btSrc = 0x5187E8 + 125 * 12;       // Bunker row
dwwrite(btDst, dwread(btSrc)); dwwrite(btDst + 4, dwread(btSrc + 4)); dwwrite(btDst + 8, dwread(btSrc + 8));
SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF); // Current Button Set: redraw the card
```

### ② Plant the handles — fill the load slots by real loading and leave them behind
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

EUD cannot read or write the load slots starting at [Loaded Unit Index 1](reference.md#cunit-b0) directly. So let the engine fill them.
- Put the depot in [Order Target Unit](reference.md#cunit-5c) of eight dummy Marines, write `0` to [Main Order State](reference.md#cunit-4e), and set [Main Order ID](reference.md#cunit-4d) to [Move/Enter Transport](reference.md#dat-orders-92). Since this is the real loading path, the depot's eight load slots fill with handles (unit slot index + 5-bit generation).
- Once all eight have `0x40` (in transport) set in [Status Flags](reference.md#cunit-dc), clear only that bit and remove them with `RemoveUnit`.
- The unload cleanup during removal checks this bit and returns early, so the eight handles on the depot's side stay.

```eps
function detachDummyKeepHandle(dummy) {
    const st = dwread(dummy + 0xDC);       // Status Flags
    if ((st & 0x40) == 0) return 0;        // not loaded yet, wait
    dwwrite(dummy + 0xDC, st & 0xFFFFFFBF); // clear only the loaded bit
    return 1;                              // RemoveUnit next
}
```

### ③ Bosses into the freed slots — same slot, same generation
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

The eight slots of the removed dummies go back to the [First Empty Unit](reference.md#eud-628438) free pool. After confirming all eight are empty ([Sprite](reference.md#cunit-0c) is `0`), do the following in one trigger tick.
- First create one throwaway unit to take the current head slot. Then create the eight bosses in a row; since the free pool hands out the most recently returned slots first, they land exactly in the eight slots just freed.
- The engine raises [Uniqueness Identifier](reference.md#cunit-a5) by `+1 (mod 32)` at creation. Setting it back by `−1 (mod 32)` in the same tick makes the depot's eight handles match the eight living bosses.
- Write the anchor building that will be the teleport destination (a Pylon `156` on open ground) to each boss's [Connected Unit](reference.md#cunit-80). The anchor must be a ground building with `0x02` set in [Status Flags](reference.md#cunit-dc). To make the bosses invincible, set `0x04000000` as well.

```eps
function bindBossToConsoleSlot(boss, anchor, makeInvincible) {
    if (anchor != 0 && (dwread(anchor + 0xDC) & 0x2) == 0) return 0; // ground building anchors only
    const curSerial = bread(boss + 0xA5);
    bwrite(boss + 0xA5, (curSerial + 31) & 0x1F); // Uniqueness Identifier −1 (mod 32)
    dwwrite(boss + 0x80, anchor);                  // Connected Unit: teleport destination
    if (makeInvincible != 0) dwwrite(boss + 0xDC, dwread(boss + 0xDC) | 0x04000000);
    return 1;
}
```

### ④ Building unload path — pulls them in one tick, and they die with it
The Supply Depot is a building that is not a Bunker ([Unit Type](reference.md#cunit-64) ≠ `125`). So when `[U]` gives it [Unload Unit (Transport)](reference.md#dat-orders-111), it takes the building path that walks slots `0–7` in one tick, not the transport path that drops one unit at a time.
- This path computes positions around each boss's [Connected Unit](reference.md#cunit-80) anchor building, not around the transport, and teleports the body and its turret subunit together.
- With `0x40` clear on the bosses, the handles are not erased after unloading. The depot returns to [Nothing 2 (Normal)](reference.md#dat-orders-23) and pulls them in again on the next `[U]`.
- When ordering the unload by trigger, write `0` to the depot's [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85) before writing the order number.
- When the depot dies, the death cleanup for non-Bunker buildings directly calls an instant-kill routine that ignores invincibility on the living units in slots `0–7`. All eight invincible bosses die in one tick.
- If a boss dies first, unload and death cleanup check for the dead state first and skip that handle. If another unit reuses that slot, its generation changes and no longer matches the handle.

## Caveats
- **Keep the total transport space at 8 or less.** If 1-space units are mixed in and the [Units.dat - Transport Space Required](reference.md#eud-664410) total exceeds 8, the 8-slot panel overwrites other screen slots. Set every linked type to `1`.
- **Put units with turrets in the last slot.** A Siege Tank (`5`) uses two free slots including its turret (`6`), so create it last (`7`) of the eight for all eight slots to line up and for the turret to teleport too.
- **Do the generation fix in the same trigger tick as `CreateUnit`.** Past that tick, other creations can slip in and misalign slots and generations.
- **Most air units show a blank panel picture.** Battlecruisers and Carriers with space set to 1 teleport and die just the same, but in the stock transport wireframe file the only air units with their own pictures are the Valkyrie (`58`) and Devourer (`62`), and the rest show as `"BLANK"`. On the ground side, turrets, eggs, Scarabs, sieged Edmund Duke (`25`) and Aldaris (`87`) are `"BLANK"` as well. For a clean panel, use ground units with pictures, or Valkyries and Devourers.
- **The tables changed are shared by all players.** Transport space, the status panel row and the button row apply to every player's depots and boss types. Load slots, generations and link fields are shared game state, but the [Current Button Set](reference.md#eud-68c14c) redraw is a local screen field, so check it separately before using this in multiplayer.
