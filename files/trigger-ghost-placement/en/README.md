# A Building Placement Grid Opened by Selecting a Marine

## What the video shows
- `[J]`: Selecting a Marine with 0 minerals and 0 gas opens a placement view with a 2×2 Reaver silhouette, and the tiles under the cursor turn green or red. Clicking a green tile leaves the Marine in place and a Reaver appears at that tile's center.
- `[K]`: A 3×2 Bunker placement view opens, then closes by itself without ESC or a right-click, returning to the Marine's normal command card.

## Concepts
```
 ① Placement trampoline ── Marine's button set row → 1-button array (condition = build action, value = template ID)
        │                  redrawing the card calls it once and opens the placement view (card 230)
        ▼
 ② Template setup       ── placement size · zero cost · available · requirements pass at once
        │                  silhouette and tile grid draw even without the building bit
        ▼ green tile click
 ③ First-tick intercept ── the build command records the tile center and template → clean up the order on frame one
 ④ Force cancel         ── placement card (230) row → 1-button array with the cancel placement action
```

### ① Placement trampoline — opens the placement view without a button
→ Concept card: [Command card](concepts/button-set.md)

Put a stock button action in a button's condition slot and have the card redrawn, and card building calls that action once.
- In the 1-button array, the condition slot gets the stock build button action (`ProtossBuild`) and the value slot gets the template unit ID. The demo uses two arrays: a 2×2 Reaver silhouette (`81`) and a 3×2 Bunker (`125`).
- On the target player's screen, point the Marine's [s_button Offset](reference.md#eud-5187e8) row at that array and write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c).
- If the cost and supply checks pass, the engine turns on its placing state and switches the card to the placement-only cancel card `230` (`0xE6`). Once Current Button Set holds a value other than `0xFFFF` (at most 6 ticks later), the Marine's row is restored.

### ② Template setup — silhouette and grid show even for non-buildings
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md), [Requirement table](concepts/unit-reqs.md)

The placement view only reads the graphic from [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) and the size from [Units.dat - Building Dimensions](reference.md#eud-662860); it does not require the building bit in [Units.dat - Advanced Flags](reference.md#eud-664080). So a non-building unit still gets a translucent silhouette and a live green/red tile grid.
- Write `width + height × 65536` to [Units.dat - Building Dimensions](reference.md#eud-662860) (`64, 64` for 2×2 tiles).
- Set [Units.dat - Mineral Cost](reference.md#eud-663888), [Units.dat - Gas Cost](reference.md#eud-65fd00) and [Units.dat - Supply Used](reference.md#eud-663ce8) to `0` so it opens with zero resources.
- Set that player's template entry in [Player Units available](reference.md#game-18c) to `1` so even unused hero or special IDs pass the unit requirement check.
- Put an empty terminator `0xFFFF` at word 540 of [Unit Reqs data](reference.md#eud-514178) and word 650 of [Order Req Data](reference.md#eud-514cf8), then set the template's [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) to `540` and [Orders.dat - Dat Requirement Offset](reference.md#eud-665580) of build order 30 ([Build (SCV)](reference.md#dat-orders-30)) to `650`, so both requirements pass immediately.

```eps
function configureTemplate(playerId, tplUid, wPx, hPx) {
    dwwrite(PLACE_SIZE + tplUid * 4, wPx + hPx * 65536);   // placement size
    wwrite(COST_MIN + tplUid * 2, 0);
    wwrite(COST_GAS + tplUid * 2, 0);
    bwrite(COST_SUP + tplUid, 0);
    bwrite(UNIT_AVAIL + playerId * 228 + tplUid, 1);       // available
    keepTemplateReqs(tplUid);
}

function keepTemplateReqs(tplUid) {
    wwrite(UNIT_REQ_DAT + 540 * 2, 0xFFFF);                // empty terminator
    wwrite(ORD_REQ_DAT + 650 * 2, 0xFFFF);
    wwrite(UNIT_REQ_OFF + tplUid * 2, 540);
    wwrite(ORD_REQ_OFF + ORD_BUILD * 2, 650);
}
```

### ③ First-tick intercept — no walking and no building
→ Concept card: [Current order](concepts/current-order.md), [Build queue](concepts/build-queue.md)

Left-clicking a green tile makes the client send the standard 8-byte build command (`0x0C`: order 30, tile position, template ID).
- The receiver does not check for a worker on order 30. It checks only the unit and order requirements and terrain collision, then writes the tile center (`tile × 32 + size / 2`) to [Order Target X](reference.md#cunit-58)/[Order Target Y](reference.md#cunit-5a) and the template ID to [Build Queue 1](reference.md#cunit-98).
- On its first frame ([Main Order State](reference.md#cunit-4e) at `0`), order 30 does not create the building; it only prepares to move and returns.
- In that frame, the trigger sets the first queue slot to the empty marker (`0xE4`), [Main Order ID](reference.md#cunit-4d) to [Guard (Player)](reference.md#dat-orders-3) and the state to `0`, and stops the Marine with an in-place `Move`. The Marine moves 0 px and no building appears. Create whatever unit or effect you want at the saved tile center.

```eps
function interceptPlacement(u, expectedTpl) {
    const ord = bread(u + 0x4D);
    const bq0 = wread(u + 0x98);
    if (ord != ORD_BUILD || bq0 != expectedTpl) return 0;
    lastSnapX = wread(u + 0x58);         // tile center
    lastSnapY = wread(u + 0x5A);
    wwrite(u + 0x98, QUEUE_EMPTY);       // clear the queue slot
    bwrite(u + 0x4D, ORD_GUARD);         // break off the build order
    bwrite(u + 0x4E, 0);
    return 1;
}
```

### ④ Force cancel — closes the placement view without ESC
While placing, the card on screen is `230`, not the targeting cursor card `229`. On the target player's screen, set row 230 in the [s_button Offset](reference.md#eud-5187e8) table (fixed entry `0x5192B0` of that global table) to a 1-button array with the cancel placement button action (`CancelPlacement`) and redraw the card. The engine clears its placing state and the silhouette and returns to the unit's card within one frame. When the card returns to a value other than `230`, restore row 230.

## Caveats
- **Use template IDs your map does not otherwise use.** The five Units.dat fields, the order requirement offset, both requirement tables, s_button rows 0 and 230 and the three borrowed button array slots are shared by every player and every unit of those types. Using an unused hero ID for the template (such as `81`, Warbringer) and a normal unit for the actual summon (`83`, Reaver) leaves collision boxes and production costs unaffected. If a unit that normally uses a borrowed button array appears on your map, use another slot.
- **Screen work is for the target player; command handling runs on all players.** Swapping s_button rows, reading and writing Current Button Set, opening the placement view and force-canceling are local UI, so run them only inside the target player's window. The build command from a green tile click and the order intercept are on the synced path, so run template setup, requirement upkeep and the intercept identically on all players. Multiplayer with 2 or more players is not covered by the demo. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **Rewrite the requirement offsets every frame.** If a `0xFFFF` remains in the tables, requirement handling can lazily initialize and overwrite the offset tables, so keep `540` and `650` every frame.
- **Tiles that cannot be walked to are rejected.** A ground non-building caster gets a reachability check for the target tile. To place remotely past cliffs or on islands, use a caster that is airborne or a building (the demo only covers a ground Marine).
- **Templates for buildings with add-ons are not covered.** The case where the main building and add-on silhouettes show together needs separate checking.
