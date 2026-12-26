# A Camera That Glides on Virtual Key Input

## What the video shows
Two windows run side by side. The P1 window uses this technique; the P2 window is an unmodified stock client.

- `[J]`: the P1 view glides smoothly to the right and stops in front of a Marine that was off screen. Selecting it and right-clicking twice without Shift places an east → south waypoint chain.
- `[K]`: a hover happens over the command card without the mouse moving. Then a left-click on just one Marine selects all six mixed units, including a Firebat, Ghost, Vulture, Goliath and Siege Tank, and they move together.
- Meanwhile the Marine in the P2 window moves normally, and the two windows stay in sync.

## Concepts
```
 ① Virtual arrow keys   ── turn arrow key bytes in the key state array on and off
        │ scrolling reads them whenever more than 10 ms of real time has passed (up to ~90 times a second)
        ▼
 ② Scroll speed table   ── a 7×7, 49-byte table sets how many pixels each step moves → stop at the target by watching screen coordinates
 ③ Virtual mouse        ── cursor coordinates + event bit 0 → mouse move handled on the next UI tick, then the bit clears itself
 ④ Virtual Shift        ── with the Shift byte held on, a plain right-click queues a waypoint
 ⑤ Hidden groups + Alt  ── fill hidden groups 10–17 with mixed units and hold Alt: one left-click selects them all
```

### ① Virtual arrow keys — write to the key state array
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
[Virtual Key Array](reference.md#eud-596a18) is the input manager's key state array, one byte per virtual key code. The engine's scroll routine reads the arrow key states (`0x25`–`0x28`) from it whenever more than 10 ms of real time has passed (roughly 90 times a second).
- Writing `1` to a byte acts as if that key is held, `0` as if it is released. Shift (`0x10`) and Alt (`0x12`) live in the same array.
- This array is a local value that differs per client. Do every write only inside a `getuserplayerid() == target player` branch.

### ② Scroll speed table — pixel speed and stopping at a target
The scroll routine takes the byte matching the user's scroll setting and acceleration step from the 7×7 table (49 bytes) at [Mouse and Keyboard Scroll Speed](reference.md#eud-513b68), and moves the top-left of the screen by that many pixels.
- Filling all 49 bytes with the pixel speed you want (`1`–`64`) gives the same speed regardless of setting or acceleration.
- Each tick, read [Screen Coordinate X](reference.md#eud-628448) and [Screen Coordinate Y](reference.md#eud-628470): hold the right key while left of the target, the left key once past it, and release both inside the tolerance. It glides to the target coordinates on both HD and SD without any location.
- On arrival, release every virtual key and restore the 49-byte speed table.

```eps
// Call every tick inside the local branch (X axis only; Y works the same with up/down)
function drivePixelCameraX(dstSX, tolPx) {
    const sx = dwread(0x628448);                 // Screen Coordinate X
    if (sx + tolPx < dstSX) {
        bwrite(0x596A18 + 0x27, 1); bwrite(0x596A18 + 0x25, 0); // hold →
    } else if (sx > dstSX + tolPx) {
        bwrite(0x596A18 + 0x25, 1); bwrite(0x596A18 + 0x27, 0); // hold ←
    } else {
        bwrite(0x596A18 + 0x25, 0); bwrite(0x596A18 + 0x27, 0); // arrived: release both
        return 1;
    }
    return 0;
}
```

### ③ Virtual mouse — hover without moving the cursor
Write screen coordinates (`0`–`639`, `0`–`479`) to [Mouse Coordinate X](reference.md#eud-6cddc4) and [Mouse Coordinate Y](reference.md#eud-6cddc8), then turn on bit 0 of [Mouse Button State](reference.md#eud-6cddc0).
- On the next tick the UI dispatcher handles a mouse move event at those coordinates, so a hover happens over the command card or a unit, and then it clears bit 0 back to `0` itself.
- The real mouse does not move.

```eps
function injectSyntheticMouseMove(x, y) {
    if (x >= 640 || y >= 480) return 0;
    dwwrite(0x6CDDC4, x);                        // Mouse Coordinate X
    dwwrite(0x6CDDC8, y);                        // Mouse Coordinate Y
    bwrite(0x6CDDC0, bread(0x6CDDC0) | 1);       // handle a mouse move on the next UI tick
    return 1;
}
```

### ④ Virtual Shift — waypoints from a plain right-click
While the Shift (`0x10`) byte of the key state array is `1`, a plain right-click from the player is treated by the engine as Shift+right-click and queues the second and later move points. Release it to `0` right after.

### ⑤ Hidden groups and virtual Alt — select a mixed squad with one left-click
When a unit is clicked, the Alt+left-click selector loads the most recent group among hidden groups 10–17 in [Hotkeyed Unit](reference.md#game-d70) that contain the clicked unit and have a non-zero timestamp. At game start these timestamps are all `0`.
- First recall one normal group (`0`–`9`) once with a short press (20 ms) so the timestamp becomes non-zero. Holding it makes the camera jump to that group. One recall timestamps only a single hidden group (starting with group 17).
- Then write different units' tags into the slots of all eight hidden groups 10–17. A tag is `(unit slot number + 1) | (Uniqueness Identifier << 11)`. The hotkey table is synced game state, so write the same values at the same time on every client.
- With virtual Alt (`0x12`) held in the local branch, a plain left-click on a single Marine selects all six units of that group at once. Release Alt after the click so it does not interfere with the right-click move that follows.

```eps
// Global Hotkeyed Unit table: 0x360 bytes per player = 18 groups × 12 slots × 4 bytes
function setHiddenGroupSlot(player, groupIdx, slotIdx, u) {
    if (player >= 8 || groupIdx < 10 || groupIdx > 17 || slotIdx >= 12) return 0;
    var tag = 0;
    if (u != 0) tag = ((u - 0x59CCA8) / 336 + 1) | (bread(u + 0xA5) * 2048);
    dwwrite(0x57FE60 + player * 0x360 + groupIdx * 0x30 + slotIdx * 4, tag);
    return 1;
}
```

## Caveats
- **Input manager values are local only.** The key state array, mouse coordinates and event bit, and screen coordinates differ per client. Read and write them only inside the local player branch; branching synced game state on them desyncs at once. If other players need the result, pass it through a separate synced input path.
- **The speed table affects every scroll on that client.** The 49-byte table is used by all keyboard and mouse scrolling, so always restore it after the camera move and release every virtual key.
- **Scrolling only happens with the game window in front.** The scroll routine only runs while the game window is active. When it is behind (Alt-Tab), it is skipped safely without crashing.
- **Number keys `'0'`–`'8'` cannot be written.** The EUD write handler ignores writes to `0x30`–`0x38` of the key state array, so filter that range out beforehand.
- **Hidden group tags use slot numbers under the normal unit limit (1,700).** The slot number is worked out from the unit pointer against the 1,700-entry unit array, so pointers outside that range cannot be turned into a tag.
