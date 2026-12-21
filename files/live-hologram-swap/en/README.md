# Warp Hologram Skins Swapped onto Live Units

## What the video shows
- [1/2] The normal Marine on the left stays as it is, while only the Marine on the right turns into a cyan hologram Zealot. It looks like a Zealot but shoots ground enemies at Marine range.
- The three units at the top show the same Ultralisk hologram frozen at three brightness levels: dark navy, cyan and blue-white. Meanwhile the right-side unit turns into a navy Ultralisk and then a blue-white Hydralisk, killing enemies all the while.
- [2/2] The same unit comes back as an opaque Zealot that walks and fights, and finally returns to an opaque Marine look. The on-screen text is the kill count (rising from 0 to 4) and whether it is still the same unit.

## Concepts
```
 frame T     ① Table detour   ── switch the unit sprite's main image ID to the target skin for one frame
                 │
             ② Rebuild order  ── the Protoss construction order rebuilds the graphics and turns on the warp shader
                 │
 frame T+1   ③ Restore & hold ── restore the table and block the branch at the end of the ramp
                 │                brightness rises one step per frame (0-19)
                 ▼
 frame T+k   ④ Brightness lock ── hand it to the walk animation at the step you want and it freezes there

 opaque      ⑤ Path A: warp-in order   (Protoss skins with a warp-in animation)
 return        Path B: Terran construction order + full-iscript lock (other non-building skins)
```

### ① Table detour — makes it read a different image for one frame
→ Concept card: [Images and iscript](concepts/iscript.md)

On frame T, set the unit sprite's [Sprites.dat - Image](reference.md#eud-666160) to the target skin's image ID (Zealot `151`, Ultralisk `50`, Hydralisk `29` and so on). The rebuild in the next step reads this value.
- On frame T+1, always restore the original image ID, whether the target is alive or dead.
- To swap several units that share the sprite at once, first check that all of them are ready, then fire them back to back on the same frame T.

### ② Rebuild order — the Protoss construction order rebuilds only the graphics
→ Concept card: [Current order](concepts/current-order.md)

The order loop runs `48` ([Building Is Constructed (Protoss)](reference.md#dat-orders-48)) and `174` ([Warp In (Unused)](reference.md#dat-orders-174)) first, right away, every frame.
- Write `48` to [Main Order ID](reference.md#cunit-4d), `1` to [Main Order State](reference.md#cunit-4e), and turn on the lowest bit of [Order Signal](reference.md#cunit-4f).
- When state 1 sees that signal bit, it reads a new main image ID from [Sprites.dat - Image](reference.md#eud-666160) and replaces the current sprite's images wholesale. It restores the selection circle and HP bar marks and does not touch HP or build time.
- So the unit itself (its address, HP, kills, selection circle, HP bar and status-panel portrait) stays the same, and it fights with the original unit's range and weapon.

```eps
// Frame T: ① table redirect + ② rebuild order
function beginHoloSwap(u, spriteId, targetImg) {
    if ((dwread(u + 0xDC) & 0x2000) != 0) return 0; // in an uninterruptible attack: retry next frame
    wwrite(0x666160 + spriteId * 2, targetImg);     // that sprite's field in the global Sprites.dat - Image table
    bwrite(u + 0x4D, 48);                           // Building Is Constructed (Protoss)
    bwrite(u + 0x4E, 1);                            // Main Order State 1
    bwrite(u + 0x4F, bread(u + 0x4F) | 1);          // lowest bit of Order Signal
    return 1;
}
```

### ③ Warp shader and hold — brightness rises, the end-of-ramp branch is blocked
The key is the warp texture setup called after the rebuild.
- It puts only the main image's [iscript_pc](reference.md#cimage-12) on the Protoss warp texture script (`193`). That script's `warpoverlay 0..19` raises [draw_parameter](reference.md#cimage-30) by 1 each frame.
- It then immediately points [iscript_header](reference.md#cimage-10) back to the target skin's own iscript and writes `12` (warp texture) to [draw_mode](reference.md#cimage-0a). Drawing function 12's per-frame update does nothing, so the shader never wears off on its own.
- On frame T+1, while restoring the table, set the target's order to `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)) with state `0` and clear the signal bit. Other units of the same type are not affected for even one tick, and the branch where order 48 calls a warp-in animation the skin does not have when brightness reaches 19 is blocked ahead of time.

```eps
// Frame T+1
function stepHoloAfterRedirect(u, spriteId, origImg) {
    wwrite(0x666160 + spriteId * 2, origImg);  // always restore the table, even if the target died
    if (dwread(u + 0x0C) == 0) return;          // no sprite (dead): stop here
    bwrite(u + 0x4D, 23);                       // Nothing 2 (Normal): blocks the end-of-ramp branch
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4F, bread(u + 0x4F) & 0xFE);   // signal bit off; brightness keeps rising
}
```

### ④ Brightness lock — hand it to the walk animation at the step you want
At T+k, set the order to `3` ([Guard (Player)](reference.md#dat-orders-3)) with state `0`, clear the signal bit, then give one normal `Move` command.
- It jumps to the walk animation from the [iscript_header](reference.md#cimage-10) that already points at the target skin, and [draw_mode](reference.md#cimage-0a) `12` and the [draw_parameter](reference.md#cimage-30) brightness at that moment freeze in place.
- The demo uses k = `2` for dark navy, k = `9` for bright cyan and k = `18` for blue-white.

### ⑤ Opaque return — two paths depending on the skin
- **Path A**: order `174` ([Warp In (Unused)](reference.md#dat-orders-174)), state `0`, signal bit on. It rebuilds the image from [Sprites.dat - Image](reference.md#eud-666160) and plays the warp-in animation (21). Protoss skins with animation 21 (such as the Zealot) run the full iscript normally, walking and attacking included. On T+1, restore the table and give order 3 and `Move`.
- **Path B**: order `44` ([Building Is Constructed (Terran)](reference.md#dat-orders-44)), state `5`. This path calls AlmostBuilt (animation 15) right after rebuilding, so for non-building skins (such as the Marine) block it by setting the target image's [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` during frame T. The new image is stamped with that value, so after the return only Init (0) and Death (1) run. On T+1, restore the table and that value and give order 3.

### Waiting before the swap — avoiding the uninterruptible attack window
If the image is destroyed while `0x2000` (attack cannot be interrupted) in [Status Flags](reference.md#cunit-dc) is on, a lock mark stays in the sprite and every non-forced animation afterwards is blocked. Editing [Draw Flags](reference.md#csprite-0e) directly does not clear it.
- If the bit is on, hold off the swap and write order `1` ([Stop](reference.md#dat-orders-1)) together with [Order Queue Timer](reference.md#cunit-85) `0` to clear it that frame without the 9-frame wait, then try again the next frame.
- Count only the frame where the swap order actually went in as T, and move on to the T+1 restore from there.

## Caveats
- **Both tables are shared by all players.** For the one tick of frame T, [Sprites.dat - Image](reference.md#eud-666160) and [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) apply to every player's units of the same type that use that sprite or image. Do not create units of that type on frame T, and always restore both values on T+1 even if the target died on frame T.
- **Stay in range.** [Sprites.dat - Image](reference.md#eud-666160) only takes effect when both fields in its 4-byte pair are below `999`, so keep sprite IDs below `517` and image IDs below `999`.
- **Use skins without air attack animations for ground fights only.** An empty animation slot spawns a rock 124 pixels above the unit. The Zealot (`151`), Ultralisk (`50`), Zergling (`54`) and Dark Templar (`933`) have no air attack animations (3, 6, 9), so on a unit with an anti-air weapon like the Marine, either let it fight only ground enemies or use these skins only on ground-only units. For anti-air fights, use the Hydralisk (`29`), Ghost (`228`) or Marine (`239`).
- **Skins with overlays that use the full iscript need a separate check.** The shadow and flash images of the five skins in the demo all have [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0`. Skins with overlays where it is `1`, like the Archon (`134`) or Battlecruiser (`218`), need checking when animations change.
- **Turn the warp shader on only through order 48 state 1.** Drawing function 12 reads [draw_parameter](reference.md#cimage-30) as a position in the warp graphic (0-19) with no range check. Path B is skipped under stasis, lockdown, maelstrom or disabled ([Status Flags](reference.md#cunit-dc) `0x0400`), so filter those states first; the returned look only shows a still opaque image and handles death, and never switches to walk or attack animations.
