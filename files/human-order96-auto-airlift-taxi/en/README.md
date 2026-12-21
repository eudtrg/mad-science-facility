# One-Click Dropship Taxi

## What the video shows
- `[J]` After first issuing a normal move order once, 8 Marines and 1 tank (12 slots) are called together with the airlift button. The transport fills all 8 slots, drops them on the island, comes back and carries the rest.
- `[K]` On a map with three islands, a squad called later to the same zone joins the transport already on its way, while a squad called to a different zone gets a second transport of its own. The two pickup points do not steal transports from each other.
- `[L]` A nearby damaged Dropship at 70% HP is skipped and a healthy one from farther away comes instead. After that you can press the airlift button in slot 9 yourself.

## Concepts
```
 ① Airlift button          ── slot 9 on ground cards · a point click sends a 112 (Move&Unload) command to every client
        │
 ② Order requirements      ── fill all 189 fields on frame 0, then set only 112 to always-allowed (2)
        │
        ▼ every frame
 ③ 112 → 96 conversion     ── only ground units that can board become Load Unit (Unknown)
        │
        ▼
 ④ Engine transport dispatch ── find transport (75% HP filter) → call with 94 → board, fly with 112 → spiral unload with 111
        │                        same-zone rideshare · full: wait on shore → multiple round trips
        ▼
 ⑤ Arrival wait            ── board the passenger of a transport that enters 93 at once · orphan transports go to 3
```

### ① Airlift button — puts a point-targeted unload on ground cards
→ Concept card: [Command card](concepts/button-set.md)
Write six buttons (move, stop, attack, patrol, hold and the airlift in slot 9) into a global spare buffer ([prev](reference.md#cimage-00), `0x52F568`), and point the [s_button Offset](reference.md#eud-5187e8) rows of seven Terran ground units (Marine, Ghost, Vulture, Goliath, Siege Tank in tank mode, Firebat, Medic) at this array. Then write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) so the card for the current selection is rebuilt too.
- The airlift button's visibility condition and click action use values found in stock buttons. It is always enabled when a non-building ground unit is selected, and clicking it enters point targeting for [Move&Unload Unit (Transport)](reference.md#dat-orders-112).
- The clicked destination travels in the official point-target command packet (`0x15`), so every client gets the same coordinates.

### ② Order requirements — opens 112 to ground units
→ Concept card: [Requirement table](concepts/unit-reqs.md)
Orders have requirements too. [Orders.dat - Dat Requirement Offset](reference.md#eud-665580) is a 2-byte start position per order. It starts out filled with `0xFFFF`; when the first field checked is `0xFFFF`, the engine walks the [Order Req Data](reference.md#eud-514cf8) table and fills every listed order's value at once.
- If you write `2` only into field 112 first, it gets overwritten with the stock position the first time another order, such as a normal move, is checked.
- So on frame 0 fill all 189 fields in the same order as the engine, then open 112 with `2` (always allowed). This also removes the per-client mismatch from each client filling the table when it first uses the UI. Reassert that field 112 is `2` every frame.
- Set field 112 of [Orders.dat - Can Be Queued](reference.md#eud-665700) to `0` to block Shift-queuing. A 112 that goes into the queue cannot be seen by ③.

### ③ 112 to 96 — converts only ground units that can board
→ Concept card: [Current order](concepts/current-order.md)
Every frame, walk the active unit list from [First Unit Pointer](reference.md#eud-628430) and turn units whose [Main Order ID](reference.md#cunit-4d) is 112 into [Load Unit (Unknown)](reference.md#dat-orders-96), but only if they are ground units that can board.
- Ground units that can board: provide no transport space ([Units.dat - Transport Space Provided](reference.md#eud-660988) `0`), take `1`–`8` slots ([Units.dat - Transport Space Required](reference.md#eud-664410)), and have [Status Flags](reference.md#cunit-dc) showing completed and not a building, airborne, burrowed or loaded (`& 0x77` equals `0x01`).
- On conversion, zero [Order Target Unit](reference.md#cunit-5c) and [Main Order State](reference.md#cunit-4e) so the transport search starts from scratch, and zero [Order Queue Timer](reference.md#cunit-85) so it does not wait for the 9-frame cycle.

```eps
function canConvertToAirlift(u) {
    const uid = wread(u + 0x64);
    if (bread(0x660988 + uid) != 0) return 0;          // global Units.dat: exclude transports themselves
    const spReq = bread(0x664410 + uid);
    if (spReq == 0 || spReq > 8) return 0;             // units that cannot board have 255
    if ((dwread(u + 0xDC) & 0x77) != 0x01) return 0;   // completed, not building/air/burrowed/loaded
    return 1;
}
// while walking the active unit list
if (bread(u + 0x4D) == 112 && canConvertToAirlift(u) == 1) {
    dwwrite(u + 0x5C, 0);   // Order Target Unit
    bwrite(u + 0x4E, 0);    // Main Order State: start from the transport search
    bwrite(u + 0x85, 0);    // Order Queue Timer: run right away
    bwrite(u + 0x4D, 96);   // Load Unit (Unknown)
}
```

### ④ Engine transport dispatch — open to human units too
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
When the unit's AI data ([AI Data](reference.md#cunit-134)) is `0`, order 96 skips the AI combat reaction check and calls the friendly transport search directly.
- If the transport is more than 1 pixel away, it issues [Load Unit (Mobile Transport)](reference.md#dat-orders-94) to the transport to call it; once within 1 pixel, it boards the passenger and immediately gives the transport a 112 to the target position the passenger was carrying. A human transport skips the AI early-unload branch, flies straight to the target island, finishes a spiral unload at 15-tick intervals with [Unload Unit (Transport)](reference.md#dat-orders-111), and returns to idle.
- 75% HP filter: the transport search skips transports whose rounded-up HP is under 3/4 of max. For a Dropship (150), 111 is skipped and 112 or more gets called. Shuttles with full shields are the exception.
- Multiple round trips: if there is even one usable transport, a "found" flag is set before free space is checked. So even after the transport leaves with all 8 slots full, the remaining troops do not cancel 96; they wait on the shore and call again the moment the transport is empty.
- Rideshare and separate dispatch: a transport already flying with 112 turns back to pick up more if it has room and the destination AI region matches. If the region differs, another idle transport is sent separately.

### ⑤ Arrival wait — keeps the transport from being stolen
Within 1 pixel of the passenger, a human transport moves to [Idle (Transport)](reference.md#dat-orders-93) instead of the AI wait. The transport search excludes only 94 and 111, not 93. So while up to 9 ticks remain in the passenger's 96 cycle, a call from another pickup point can steal the transport and send it back and forth.
- When a transport enters 93, drop the target passenger's ([Order Target Unit](reference.md#cunit-5c)) [Order Queue Timer](reference.md#cunit-85) to `0` so it boards at once.
- Send a 93 transport whose target is gone back to [Guard (Player)](reference.md#dat-orders-3).
- Triggers do not step in while the transport flies and unloads on the island.

## Caveats
- **The tables used are shared by all players.** Order requirements, queue permission, button rows, the spare buffer and the current card field apply to every player and to every listed ground unit type. Units.dat is not changed by a single byte; the two transport space values are only read for filtering.
- **Convert only ground units that can board.** In the stock data, units that cannot board (Siege Tank in siege mode `30`, air units, buildings, turret subunits and so on) have `255`, not `0`, in [Units.dat - Transport Space Required](reference.md#eud-664410). Without all three checks, a transport's own normal unload (112) or a sieged tank gets wrongly turned into 96.
- **Fill the whole requirement table on frame 0.** Writing only field 112 first gets it overwritten the first time another order is checked, and since each client checks first at a different moment, values drift apart between clients in multiplayer.
- **Click the destination on flat ground more than 2 tiles in from the shore.** Calling several units to one point makes the engine spread the formation a little. Clicking near the shore splits some of them into a different AI region.
