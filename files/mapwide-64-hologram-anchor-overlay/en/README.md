# Translucent Blueprints Over Units Across the Map

## What the video shows
Selecting the Marine at the bottom left opens the placement screen.

- `[J]`: each of 12 flying air units carries a translucent Battlecruiser blueprint and a green frame that move with it.
- `[K]`: Bunker pads appear on the empty ground to the right of four Comsat Stations. When the tank on pad 1 sieges, only that pad disappears, and it comes back when the tank returns to tank mode.
- `[L]`: of 65 anchors, only 64 get a blueprint and the 65th is skipped. After closing placement, removing 10 and reopening, blueprints appear over the remaining 55. A right-click clears every blueprint at once.

## Concepts
```
 ① Land trampoline        ── Marine button set row → 1-button array (show condition = land action, value = blueprint number)
        │                    redrawing the card opens the land placement screen
        ▼
 ② Neutral addon scan     ── for each neutral (P12) unit with the addon bit and requirement [0xFF02, blueprint],
        │                    a translucent blueprint and green frame from a dedicated 64-slot pool attach to the anchor's sprite
        ▼
 ③ Placement size         ── 31×31 runs the tile check zero times → shows anywhere / 96×64 hides blocked pads
 ④ Anchor number ranges   ── only use numbers whose addon offset cell does not overlap other tables
 ⑤ Land intercept         ── if a land order reaches a unit of the same type, put it back to guard within one tick
```

### ① Land trampoline — open the placement screen without a click
→ Concept card: [Command card](concepts/button-set.md)
Put a stock button action into a button's show-condition field and make the card redraw, and the card builder calls that action once.
- Put the stock Land button action in the show-condition field of a 1-button array, and the blueprint unit number in the value field. The demo uses two arrays, one for the Battlecruiser (`12`) and one for the Bunker (`125`).
- On the target player's screen, swap the Marine's [s_button Offset](reference.md#eud-5187e8) row to that array for one tick and write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c).
- The land action does not check resources or supply; it opens the [Land (Building)](reference.md#dat-orders-71) placement screen straight away, and the card becomes the placement cancel card `230` (`0xE6`). It opens even for a hero with no resources or workers.
- To close it, swap row 230 of the [s_button Offset](reference.md#eud-5187e8) table (the fixed cell `0x5192B0` in the global table) to a 1-button array with the cancel placement button action (`CancelPlacement`) for one tick. A right-click also closes it. Either way, every slot is cleared within one tick.

### ② Neutral addon scan — blueprints on 64 anchors
→ Concept card: [Requirement table](concepts/unit-reqs.md)
If the blueprint is a Terran unit ([Units.dat - Group Flags](reference.md#eud-6637a0) bit 1) with the addon bit off and not a gas building, the engine walks every living unit of the neutral player (P12) the moment the placement screen opens.
- Units with the addon bit (`0x2`) of [Units.dat - Advanced Flags](reference.md#eud-664080) on and a first requirement pair of `[0xFF02, blueprint number]` count as anchors.
- For each anchor it takes a translucent GRP blueprint and a green frame image from a dedicated 64-slot pool and attaches them to the anchor's sprite as child images. So when an anchor moves in the air, they follow every screen frame without triggers, and switching HD/SD with F5 does not break them.
- From the 65th anchor on, the pool is empty and it is skipped silently. When placement closes, every slot is reclaimed at once.
- Link the anchor types to tail entries of [Unit Reqs data](reference.md#eud-514178). The demo writes `[0xFF02, 12]` at word `535` and `[0xFF02, 125]` at word `540`, and sets the anchors' [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) to `535` and `540`. Write them two frames into the game and keep them every frame.

```eps
// Link anchor and blueprint through the global Units.dat tables and tail entries of Unit Reqs data
function configureAnchor(anchorUid, blueprintUid, reqSlot, offX, offY) {
    const tr = dwread(0x664080 + anchorUid * 4);
    dwwrite(0x664080 + anchorUid * 4, tr | 2);           // Advanced Flags addon bit
    dwwrite(addonOffsetAddr(anchorUid), (offX & 0xFFFF) + (offY & 0xFFFF) * 65536);
    wwrite(0x514178 + reqSlot * 2, 0xFF02);              // first requirement pair [0xFF02, blueprint]
    wwrite(0x514178 + (reqSlot + 1) * 2, blueprintUid);
    wwrite(0x660A70 + anchorUid * 2, reqSlot);           // Dat Requirement Offset
    return 1;
}
```

### ③ Placement size — blueprints that always show and pads that hide when blocked
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)
The per-anchor placement check walks terrain and occupancy over as many tiles as the blueprint's [Units.dat - Building Dimensions](reference.md#eud-662860) width and height in pixels divided by 32.
- With `31 × 31` the tile count becomes `0 × 0` and the check never runs. It always shows, even over moving air anchors or on cliffs.
- Keeping `96 × 64` (3×2 tiles) and giving [Units.dat - Addon Placement](reference.md#eud-6626e0) a negative X offset (`−96, 0`) shows the pad on the empty ground to the right of the anchor.
- The occupancy check passes units that can move, assuming they can step aside. If a ground unit that cannot move, like a sieged tank, or a landed building is on the pad, that pad's blueprint is hidden on reopening and shown again once it clears.

### ④ Anchor number ranges — only use cells that may overlap
The addon offset array starts at unit number `106`. Lower numbers read cells of the table in front of it instead.
- `80`–`105` (except `92`) overlap the unused [Units.dat - Building Dimensions](reference.md#eud-662860) cells `[202]`–`[227]`, so they are safe. The demo's air anchor Mojo (`80`) sets that cell to `0`.
- `106`–`201` use the real [Units.dat - Addon Placement](reference.md#eud-6626e0). The demo's ground anchor, the Comsat Station (`107`), uses `(−96, 0)`.
- `0`–`79` would overwrite real building placement sizes and `202`–`227` the collision box table, so do not use them.
- The blueprint image offset is a signed 8-bit value (`−128` to `+127`), so do not write values that leave this range once computed from the offset and the two placement sizes.

### ⑤ Land intercept — undo a stray landing within one tick
Left-clicking the map on the placement screen is refused by the engine itself when the selected unit type differs from the blueprint (Marine `0` versus `12` or `125`). If a land order reaches a lifted unit of the same type, the trigger sets its [Main Order ID](reference.md#cunit-4d) to [Guard (Player)](reference.md#dat-orders-3) and [Main Order State](reference.md#cunit-4e) to `0` on the first tick and points its targets at its current position.

```eps
function interceptLandOrder(u) {
    if (bread(u + 0x4D) != 71) return 0;   // Land (Building)
    bwrite(u + 0x4D, 3);                   // Guard (Player)
    bwrite(u + 0x4E, 0);
    const ux = wread(u + 0x28); const uy = wread(u + 0x2A);
    wwrite(u + 0x10, ux); wwrite(u + 0x12, uy);   // Target Pos
    wwrite(u + 0x58, ux); wwrite(u + 0x5A, uy);   // Order Target
    return 1;
}
```

## Caveats
- **Everything used is global.** [Units.dat - Advanced Flags](reference.md#eud-664080), [Units.dat - Building Dimensions](reference.md#eud-662860), [Units.dat - Addon Placement](reference.md#eud-6626e0), [Units.dat - Dat Requirement Offset](reference.md#eud-660a70), [Unit Reqs data](reference.md#eud-514178), rows 0 and 230 of [s_button Offset](reference.md#eud-5187e8) and the three borrowed button arrays are shared by all players and the whole unit type. Use only tail entries (`535`–`536`, `540`–`541`) inside the 545 words (`0`–`544`) of the requirement table to keep the `0xFFFF` boundaries, and write them after frame 2 so lazy initialization does not overwrite them.
- **Screen work for the target player only, everything else for all players.** Swapping [s_button Offset](reference.md#eud-5187e8) rows and reading or writing [Current Button Set](reference.md#eud-68c14c) is local UI, so run it only inside a `getuserplayerid()` branch. Unit creation, handing units to P12, Units.dat setup, move orders and the land intercept run identically on every client. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **Close placement before removing air anchors.** The path where `RemoveUnit` detaches the pool by itself during placement only runs for building anchors (`106`–`201`) with the ground building bit (`0x2` of [Status Flags](reference.md#cunit-dc)) on. For non-building air anchors (`80`–`105`), close placement with a cancel first, remove them, then reopen if needed. Getting the order wrong corrupts the dedicated pool and can freeze the game.
- **Respect the blueprint and anchor rules.** The blueprint must be a Terran unit without the addon bit, and gas buildings (`110`, `149`, `157`) are not allowed. The anchor and the blueprint must not be the same number.
