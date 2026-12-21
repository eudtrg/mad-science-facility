# Yellow, Red and Black Silhouette Units

## What the video shows
- Act 1: next to a stock Zealot on the far left stand yellow, red and black solid silhouette Zealots. Their pose (frame) changes without recreating them, they spin 360 degrees in an attack pose, and the three hold different poses independently.
- Act 2: the yellow and red silhouette Zealots fight alongside a stock Zealot at the top against three Hydralisks on the right, kill them, then turn around and march back. The on-screen text shows both Zealots' current frames and the kill count.

## Concepts
```
 ① Warp silhouette shell ── only at creation, swap image, drawing function 13 and iscript 193, then create an air carrier
        │
        ▼ tick 0, 1 or 2 after creation
 ② Stop the color        ── jump to another animation on that tick and the color index stops at yellow, red or black
        │
        ▼ whenever you want
 ③ Change the frame      ── Dark Swarm order on itself → anim 208 → playframtile 0 shifts the frame by the tileset number
 ④ Lock                  ── next tick, Disruption Web order on itself → anim 115 endless wait
 ⑤ Fighting unit         ── attach the color shell to a body that hides at 0 pixels
```

### ① Warp silhouette shell — tables changed only during the creation tick
→ Concept card: [Images and iscript](concepts/iscript.md)
- Right before `CreateUnit`, change the [Sprites.dat - Image](reference.md#eud-666160) of an unarmed air carrier's sprite (Shuttle `69`, Dropship `11`, Queen `45`) to the image you want to show. Set that image's [Images.dat - Drawing Function](reference.md#eud-669e28) to `13` (warp silhouette), [Images.dat - Iscript ID](reference.md#eud-66ec48) to `193` (Protoss warp) and [Images.dat - Clickable](reference.md#eud-66c150) to `0`.
- For static decorations, add `0x10` to [Units.dat - Advanced Flags](reference.md#eud-664080) to keep them out of selection and targeting.
- Restore everything in the same tick whether or not creation succeeded. Map-wide exposure is zero frames.

```eps
// Creation tick, right before CreateUnit: change global dat cells (endColorSpawn() restores them the same tick)
function beginColorSpawn(carrierUid, carrierSpr, targetImg, noSelect) {
    wwrite(0x666160 + carrierSpr * 2, targetImg);  // Sprites.dat - Image: carrier → shown image
    bwrite(0x669E28 + targetImg, 13);              // Images.dat - Drawing Function: warp silhouette
    dwwrite(0x66EC48 + targetImg * 4, 193);        // Images.dat - Iscript ID: Protoss warp
    bwrite(0x66C150 + targetImg, 0);               // Images.dat - Clickable
    if (noSelect == 1) {                           // static decoration: 0x10 in Advanced Flags
        dwwrite(0x664080 + carrierUid * 4, _bakUFlags | 0x10);
    }
}
```
- Right after creation, set the no-collision bit `0x200000` in [Status Flags](reference.md#cunit-dc), and set [Main Order ID](reference.md#cunit-4d) to `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)) and [Main Order State](reference.md#cunit-4e) to `0`.

### ② Stop the color — tick 0, 1 or 2 after creation
`CreateUnit` runs Script 193's init (`warpoverlay 0`), then advances the sprite script once more within the same call and returns with it at `warpoverlay 1` (yellow). After that, every frame runs unit orders before sprite updates.
- Jump to another animation with ③ on creation tick `0`, `1` or `2`, and the color index ([draw_parameter](reference.md#cimage-30)) stays stopped at `1` (yellow), `2` (red) or `3` (black). Lock it with ④ on the next tick.
- Drawing function `13`'s per-frame update does nothing. Indexes `1` and `2` read the palette inside `tselect.pcx` (24 bytes); index `3` reads the zero upper bytes of a fixed constant right after it, so it is always black (RGB 0, 0, 0) in both SD and HD.
- Index `4` and up reads dynamic memory and changes color between runs, so only the three colors are used.

### ③ Change the frame — Dark Swarm cast on its own spot
→ Concept card: [Current order](concepts/current-order.md)

The ground-targeted spell orders [Use Ability (Dark Swarm)](reference.md#dat-orders-119) and [Use Ability (Disruption Web)](reference.md#dat-orders-181) have no weapon target check.
- At start, set both orders' [Orders.dat - Energy Technology](reference.md#eud-664e00) to `44` to skip the tech check and energy cost. Set [Orders.dat - Animation](reference.md#eud-664d40) to `208` (frame change) for 119 and `115` (endless wait) for 181.
- When issuing the order, write the unit's own position ([Position X](reference.md#cunit-28) and [Y](reference.md#cunit-2a)) to [Target Pos X](reference.md#cunit-10) and [Y](reference.md#cunit-12), [Next Target Waypoint X](reference.md#cunit-1c) and [Y](reference.md#cunit-1e), and [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a). Set [Order Target Unit](reference.md#cunit-5c), Main Order State, [Spell Cooldown](reference.md#cunit-57) and [Order Queue Timer](reference.md#cunit-85) to `0`, and clear the move/cast-in-progress bits of [Movement Flags](reference.md#cunit-20) (`& 0xF5`). The unit then calls the animation number (`0`-`255`) in the Animation cell on the same tick, without turning or moving.
- Calling anim 208 on Script 193 skips an undefined one-byte command and runs `playframtile 0`. This command adds the current [Tileset](reference.md#game-ec) number as a frame offset, does an unsigned range check against the GRP's total frame count (`& 0x7FFF`), then immediately updates the frame set and direction offset. So write the desired frame number to Tileset right before issuing the order.
- For direction, write the same value (`0`-`255`) to [Current Direction 1](reference.md#cunit-21), [Velocity Direction 1](reference.md#cunit-23) and [Current Direction 2](reference.md#cunit-4a) to turn it a full 360 degrees live.

```eps
function _fireSelfSpellAnim(u, orderId) {      // 119 → anim 208, 181 → anim 115
    const pos = dwread(u + 0x28);              // Position X/Y
    dwwrite(u + 0x10, pos);                    // Target Pos X/Y
    dwwrite(u + 0x1C, pos);                    // Next Target Waypoint X/Y
    dwwrite(u + 0x58, pos);                    // Order Target X/Y
    dwwrite(u + 0x5C, 0);                      // Order Target Unit
    bwrite(u + 0x4E, 0);                       // Main Order State
    bwrite(u + 0x57, 0);                       // Spell Cooldown
    bwrite(u + 0x85, 0);                       // Order Queue Timer
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);  // Movement Flags: clear move/cast bits
    bwrite(u + 0x4D, orderId);
}
wwrite(0x57F1DC, frameIdx);                    // frame change: frame number into the global Tileset cell
_fireSelfSpellAnim(u, 119);                    // then Dark Swarm right away
```

### ④ Lock — Disruption Web on the next tick
After `playframtile 0` comes `wait 3`; when that ends, the script moves on to a loop that keeps spawning extra sprites.
- On the next tick, issue 181 the same way to call anim 115 (`wait 125` repeated forever). It stops there, keeping the color index, frame set and live direction rotation.
- On ticks without a frame change, restore Tileset to its original value.

### ⑤ Fighting unit — a color shell on a hidden body
A single shell is enough for static decorations; units that actually walk and fight use two units.
- During the body's creation tick, change [Sprites.dat - Image](reference.md#eud-666160) to the small one-frame image `290` (4×5, drawing function `10`) and stamp the original unit's stock script into `290`'s Iscript ID. Restore them in the same tick.
- While walking and attacking, whenever the frame number is 1 or more the engine treats the display size as 0 pixels, hiding the body completely. The one tick at `playfram 0` is covered by the color shell on top.
- Attach the color shell to the body with `MoveUnit`, and change the shell's frame and direction to match the body's actions and facing.

## Caveats
- **While the two orders are changed, stock Dark Swarm and Disruption Web cannot be cast.** The Energy Technology and Animation of 119 and 181 apply to all players until restored. When done with the technique, restore both orders and Tileset.
- **Tileset is a single map-wide cell.** Every unit whose frame changes on the same tick gets the same frame number. Units needing different frames should be grouped per tick or updated in turns, and Tileset restored on every idle tick. Do not create tileset-dependent neutral doodads on frame-change ticks. Restore the creation tables (Sprites.dat Image, the three image cells, Advanced Flags) in the same tick right after `CreateUnit`.
- **Always lock on the tick after a change.** Unless you change it again on the next tick, lock it to anim 115 with 181, or sprite `351` leaks.
- **Never give move or attack commands to a color shell carrier.** Script 193's move and attack slots (`2`, `3`, `5`, `7`, `11`, `12`) point to undeclared areas. Use only `MoveUnit` repositioning and orders `23`, `119` and `181`.
- **Filter ranges and disabled states.** Use only carrier types below `228`, sprites below `517`, images below `999` and body stock scripts below `411`, and give the hidden body only a stock iscript ID of a real unit. Skip units with the disabled bit in Status Flags (`0x400`), [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running, or waiting on a path ([Pathing Flags](reference.md#cunit-105) `0x02`) ([Status timers and disable checks](concepts/status-timers.md)). Script 193's death animation and child image (`332`) finish within 18 frames and return to the pool, and the scripts involved have no random branches, so there is no sync risk.
