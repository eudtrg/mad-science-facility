# Zealots and Dragoons in Nine Colors

## What the video shows
- `[J]` Nine Zealots march to the right, turn south, and slash the opponents in front of them. From left to right they are stock, hallucination blue, green, 50% translucent, pure white, navy warp, yellow, red, and black.
- `[K]` Nine Dragoons fire in sequence from the top down, then fire a tighter volley. All nine shots cross the screen together, each bursting in its own color.
- `[L]` Drag-selecting the nine Zealots brings up nine wireframes. The formation changes direction with each of four right-clicks on the ground.

## Concepts
```
9 bodies + 5 neutral controllers = 14 slots
  |-- 4 colors  stock / blue / green / translucent  --> color the body directly
  |-- 5 colors  white / navy / yellow / red / black
  |             hidden body --> position, facing, attack timing --> one stored pose
  |
  +-- 9 Dragoons fire real bullets
       |-- 4 colors  bullet 523 --> hit image 427
       +-- 5 colors  hide bullet 523 --> play the burst when the target loses HP

Stored sprites  5 colors x (13 Zealot + 16 Dragoon + 5 flight + 14 impact) = 240
```

### ① Give identical units different colors
→ Concept card: [Images and iscript](concepts/iscript.md)

An image copies its [Images.dat - Drawing Function](reference.md#eud-669e28) when it appears. Change the value just before `CreateUnit` and restore it in the same tick so the next unit gets its own color.
Use `0` for stock, `16` for hallucination blue, `13` with color index 0 for green, and `6` for translucency. The blue unit still deals full damage.

For the other five colors, temporarily set [Sprites.dat - Image](reference.md#eud-666160) to the single-frame [image 290](reference.md#dat-images-290) when creating the body. Enable [Images.dat - Graphics Turns](reference.md#eud-66e860) and use shadow mode `10` to hide its graphic.
Keep the original [Images.dat - Iscript ID](reference.md#eud-66ec48), `163` for a Zealot or `153` for a Dragoon. The body handles selection, movement, and attacks while a sprite above it supplies the color and pose.

### ② Prepare each pose once and return the unit slot
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

For each pose, create temporary hosts for navy, black, red, and yellow at ticks `0, 13, 14, 15` respectively. This lines up the `warpoverlay` values from script `193` on one tick, giving navy `12[16]`, black `13[3]`, red `13[2]`, and yellow `13[1]`.

Set [Orders.dat - Animation](reference.md#eud-664d40) for [Dark Swarm](reference.md#dat-orders-119) to `208` for one tick. All four colors share the frame that `playframtile 0` reads from [Tileset](reference.md#game-ec). Storing each pose separately lets the units choose different poses in combat.

On the tick after killing the host, check that its type and sprite still match, its [death order](reference.md#cunit-4d) is `0`, and its [order state](reference.md#cunit-4e) is `1`. Detaching [Sprite](reference.md#cunit-0c) returns just the unit slot on the next cleanup pass.
Zealot poses need to turn again later. Lend each sprite to a neutral controller for one tick and hold it with animation `115` on [Psionic Storm](reference.md#dat-orders-142). Give the controller its own sprite back and return it to [Nothing 2 (Normal)](reference.md#dat-orders-23).
For each spell, set [Use Weapon Targeting](reference.md#eud-664b00) to `0` and [Energy Technology](reference.md#eud-664e00) to `44` only while using the order.

```eps
function detach(slot) {
    const u = hosts[slot];
    const sp = sprites[slot];
    if (u == 0 || !validSprite(sp) || dwread(u + 0x0C) != sp) return 0;
    if (wread(u + 0x64) != HOST || bread(u + 0x4D) != 0 || bread(u + 0x4E) != 1) return 0;
    dwwrite(u + 0x0C, 0);
    hosts[slot] = 0;
    return 1;
}
```

### ③ Match the body’s stride and strikes
Bit `0x02` of [Movement Flags](reference.md#cunit-20) tracks walking. The stride continues even if the body spends a tick turning in place.
The Zealot advances through eight poses, `85, 102, …, 204`, one per tick. A jump in [Ground Weapon Cooldown](reference.md#cunit-55) starts a two-hit slash. The first attack starts at `17` and a repeat starts at `34`. Both reach `68` and return to `0`.

Convert [Current Direction 1](reference.md#cunit-21) to one of 32 headings and turn the next pose in advance. Place the displayed pose at the body’s current coordinates with `MoveUnit`.
Placing the sprite can set the collision recovery bit `0x40000` in the body’s [Status Flags](reference.md#cunit-dc) and stall the Zealot. Clear the bit only if it changed during that placement.

```eps
    const before = bread(body + 0xDE);
    present(k, queued[k] - 1, wread(body + 0x28), wread(body + 0x2A));
    const after = bread(body + 0xDE);
    if ((before & 4) == 0 && (after & 4) != 0) {
        bwrite(body + 0xDE, after & 0xFB);
        nudges += 1;
    }
```

### ④ Refresh pure white only when the heading changes
After three image updates, the low byte of [draw_parameter](reference.md#cimage-30) increments and drawing function `17` starts to dim. A small change in angle cannot reset the glow if the displayed direction and mirror state stay the same.
Use `playframtile` in script `201` to prepare the white poses, then leave them detached. After moving the sprite, give the controller its own sprite back in the same tick. The next image update leaves the white sprite’s timer untouched.

After setup, only a pose whose stored heading differs from the body’s stays on a controller for a full tick. Changing direction or mirror state also resets the glow to `0x0230`. The body keeps its own facing and movement path.

### ⑤ Color launch and impact separately
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Dragoons use 8 idle poses and 8 firing poses. All nine lanes fire real [Phase Disruptor](reference.md#dat-weapons-66) shots.
For stationary targets, set [Weapons.dat - Behavior](reference.md#eud-656670) to `9`. This straight shot travels 20 pixels beyond the weapon range and skips the random miss roll. At impact, bullet script `234` adds [Phase Disruptor Hit](reference.md#dat-images-427) immediately before dealing damage.

- **Top four lanes** set the drawing function separately when [bullet image 523](reference.md#dat-images-523) appears and when hit image `427` appears. The next shot leaves bullets already in flight unchanged.
- **Bottom five lanes** enable directional frames and use east-facing direction `8` to hide the five-frame bullet. The hit image uses script `248`, which selects only frames `17, 34, 51`, all outside its 14-frame range.
- In place of each hidden bullet, cycle the 5 stored frames at up to 9 pixels per tick. Show explosion frames `0–13` one at a time, starting on the tick the target loses HP. A request to switch acts stops new launches and lets the last burst finish.

```eps
function bracketHit(lane) {
    if (lane < 4) {
        bwrite(DRAW + IMPACT, COLORS[lane]);
        dwwrite(SCRIPT + 4 * IMPACT, hitScript);
    } else {
        bwrite(DRAW + IMPACT, 10);
        dwwrite(SCRIPT + 4 * IMPACT, BLANK_SCRIPT);
    }
    hitOpen = 1;
}
```

## Caveats
- **The 14 slots cover the squad after setup.** Including nine targets and five stage units, the [Unit Pool In-Use Count](reference.md#eud-6283f0) is 28 in combat and peaks at 60 during setup. All acts reuse the same 240 stored sprites. The sprite address check assumes the default limit of 2,500.
- **Other units share these tables.** Restore creation changes immediately and spell, tileset, bullet, and impact changes on the next tick. Restore the Dragoon’s weapon behavior, [range](reference.md#eud-657470), and [projectile speed](reference.md#eud-6c9ef8) when `[K]` ends.
- **Recheck impact timing if the distance changes.** The targets sit 372 pixels away, 20 pixels beyond the 352-pixel range. Damage lands 42 ticks after launch. Moving targets need a different timing calculation.
- **Input travels through shared commands.** P1’s act keys use the [alliance entries](reference.md#game-e544) for P7 and P8, which have no units. The formation spreads destinations only when all nine units in [P1’s selection](reference.md#eud-6284e8) move toward the same point.
