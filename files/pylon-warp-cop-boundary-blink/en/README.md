# Zealots Blinking Into Pylon Power Fields

## What the video shows
The lower bank has a Pylon and a Zealot outside its power field, the middle is a river, and the upper bank has a Pylon, two enemy flags and a Probe.

- The Zealot walks around outside the power field without shutting down. Pressing the new button lights up friendly Pylon power fields in blue, marks the river and unpowered ground red, and marks tiles inside the upper Pylon's field green.
- Clicking a green tile moves the Zealot across the river at once; a flag drops on that spot and the two enemy flags vanish. The Zealot walks off the flag it just dropped without getting stuck.
- Switching to pure blink mode with `[J]` brings it back to the lower Pylon without dropping a flag. After another `[J]` switches to lockdown mode, pressing the button opens the placement view with the power field lit for a moment before it closes, and the Zealot stays in place.

## Concepts
```
 ① Command card button ── give the Zealot card a button with a stock placement action
        │ pressed
        ▼
 ② Placement ghost     ── put the Zealot into order 155's requirement, 1×1 tile footprint,
        │                  RequiresPsi allows only inside Pylon power fields
        ▼ green tile clicked
    the Zealot moves to the target tile at once → order 153
        │
 ③ Elapsed-time boundary ── placement passes at 600 or less, the flag drop at 600 or more
        │                    500: blink only · 600: blink + flag + enemy flag removal · 601: lockdown
        ▼ at 600
 ④ Flag and order 154  ── the dropped flag has ground collision off,
                          and an order-154 Zealot removes enemy flags it touches
```

### ① Command card button — gives the Zealot a placement action
→ Concept card: [Command card](concepts/button-set.md)

Point the Zealot row of [s_button Offset](reference.md#eud-5187e8) at a 6-button array built in an empty buffer area. The original 5 buttons (move, stop, attack, patrol, hold) are copied over and a Pylon-icon button is added in slot 7.
- The new button uses the stock single-selection visibility condition and the flag beacon placement (`PlaceCOP`) action. When the Zealot presses it, this action opens the placement ghost of Order 155 ([Unknown CTF COP 2](reference.md#dat-orders-155)).
- After installing and after each blink, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the card.

### ② Placement ghost — 1×1 tiles inside Pylon power
→ Concept card: [Requirement table](concepts/unit-reqs.md) · [Unit collision boxes and building footprints](concepts/collision-box.md)

- **Requirement**: the order 155 entry in [Order Req Data](reference.md#eud-514cf8) passes when the current unit is the Zerg, Terran or Protoss flag beacon (`197`, `198` or `199`). Of those, change `197` to the Zealot (`65`). `findPlaceCopReqWord()` scans the table to find its position. Without this, the placement view still opens, and the placement command on tile click is rejected.
- **Footprint**: set the Zealot's [Units.dat - Building Dimensions](reference.md#eud-662860) to `32 × 32`. The stock value `[23, 27]` divided by 32 pixels is 0×0 tiles, so no green/red grid is drawn and the cliff, water and building collision checks are all skipped.
- **Power requirement**: add RequiresPsi (`0x00080000`) to the Zealot's [Units.dat - Advanced Flags](reference.md#eud-664080). The Zealot is in the Protoss group, so the ghost lights up friendly Pylon fields in blue and blocks unpowered ground in red. Meanwhile, the building power-down update skips units without the grounded-building bit, so the Zealot keeps working outside power fields.
- A placement click sends order 155 as a sync build packet with no resource check, moves the Zealot to the target tile at once and hands it to order 153 ([CTF COP (Initialize)](reference.md#dat-orders-153)).

### ③ Elapsed-time boundary — the conditions overlap only at 600
Build validation for the tile-click placement command passes when [Elapsed Time](reference.md#game-e608) is `600` or less. Order 153 creates a flag (`215`) and moves on to order 154 ([Idle (CTF COP)](reference.md#dat-orders-154)) when it is `600` or more. The only integer where both hold is `600`.
- Below `600` (demo value `500`): blink only. Order 153 skips the flag creation and the switch to order 154, and the blinked unit stays waiting in order 153.
- `600`: blink, flag drop and enemy flag removal happen in one go.
- `601` or more: the placement view opens, and build validation blocks the blink when a tile is clicked.
- The engine raises the elapsed time every 16 frames, so `tickClockGate()` resets it to the mode value every frame.

```eps
function tickClockGate() {
    const cur = dwread(ELAPSED_TIME);
    if (clockMode == CLOCK_ANCHOR_PURGE && cur != 600) dwwrite(ELAPSED_TIME, 600);
    else if (clockMode == CLOCK_PURE_BLINK && (cur >= 590 || cur < 450)) dwwrite(ELAPSED_TIME, 500);
    else if (clockMode == CLOCK_LOCKDOWN && cur < 601) dwwrite(ELAPSED_TIME, 601);
}
```

### ④ Flag and order 154 — a flag you do not get stuck on, enemy flags that vanish
- Raising the flag (`215`) [Units.dat - Elevation Level](reference.md#eud-663150) from the stock `4` to `12` turns its ground collision bit off when it is created. The Zealot walks off the flag it just dropped without getting stuck. The air flag stays `0`, so flags do not drop stacked on the same tile.
- A Zealot in order 154 scans around it every 16 frames unless its timer is reset. It removes, at once and without a weapon attack, enemy flags directly touching its collision box and enemy flags carried by friendly workers. Workers carry flags with the stock order 97 ([Idle (Power-Up)](reference.md#dat-orders-97)).

## Caveats
- **Every field changed is shared by the whole map.** The Zealot command card row, the order 155 requirement, the Zealot footprint and flags, the flag elevation and the elapsed time apply to every player and every unit of those types. Since the elapsed time is pinned, count map timers with a frame counter or death values instead of the `ElapsedTime` condition.
- **Restore the command card after every blink.** Orders 155 and 153 clear the Zealot's [Button Set](reference.md#cunit-94) to the empty card (`0xE4`) right after running. For repeated blinks, watch for that value as `restoreBlinkCard()` does, set it back to `65`, then write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c).
- **End order 153 before switching from pure blink to lockdown.** Units that blinked below `600` remain waiting in order 153. Raising the clock straight to `601` lets order 153's "600 or more" check pass late, dropping a flag. Give a normal order such as a walk once before switching so they leave it.
- **Crossing a river needs the same terrain region.** The ground unit placement check compares static terrain connectivity regions. The demo joins both banks into one region with an off-screen connecting strip and a neutral mineral wall.
- **A stationary enemy flag occupies its own 1×1 tile.** So enemy flag removal is triggered by a friendly worker's carry contact or by collision box overlap.
