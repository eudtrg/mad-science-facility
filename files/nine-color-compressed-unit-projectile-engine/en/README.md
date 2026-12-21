# Zealots and Projectiles in Nine Colors

## What the video shows
- Nine Zealots stand in a row: stock, blue hallucination, green, 50% translucent, navy warp, white glow, yellow, red and black. The yellow, red and black Zealots switch between idle, attack and walk poses every 24 ticks.
- Next to them, a Medic really casts Optical Flare on an enemy Marine, and five Dragoons fire projectiles in five colors: stock, blue, green, translucent and white.
- `[K]`: five sprites in yellow, red, black, navy and white (Yamato charge) fly in formation without any unit slots, crossing the fog boundary from P1's vision into P2's.

## Concepts
```
 Unit colors (3 extra units per set of nine)
   ① Body, 6 colors  ── switch the image's drawing function at creation, then restore    0 · 16 · 13 (green) · 6 · 12 · 17
   ② Shell, 3 colors ── layer one colored shell unit over a real Zealot hidden at 0 px   13 (yellow · red · black)
        │
        ▼ when changing the shell's pose
   ③ One-tick order borrow ── repurpose two spell orders for one tick as "frame swap" and "hold"

 Projectile and skill colors (0 extra units)
   ④ Direct fire, 5 colors ── keep the projectile image's drawing function changed until the bullet exists
   ⑤ Leftover sprite pool  ── return the unit, keep the sprite, move it with a P12 controller, reclaim with a Pylon
```

### ① Body, 6 colors — stamps the color at creation with no extra units
→ Concept card: [Images and iscript](concepts/iscript.md)

Right before `CreateUnit`, change the Zealot image's [Images.dat - Drawing Function](reference.md#eud-669e28), then restore it right after in the same tick. The drawing function is copied when the image is created, so only that unit keeps the color.
- `0` stock, `16` blue hallucination, `13` green warp (its color index is 0 at creation, so it is green by itself), `6` 50% translucent.
- `12` navy warp: also switch [Images.dat - Iscript ID](reference.md#eud-66ec48) to warp script `193` at creation and park the unit with [Nothing 2 (Normal)](reference.md#dat-orders-23). After the script runs 16 ticks, stop it with the hold order from ③ to fix it at navy.
- `17` white glow: it self-destructs and crashes after 48 ticks, so every 32 ticks make the unit turn slightly in place to relight it.
- For the ninth color, translucent (`6`) replaces a color that broke at random depending on memory layout, so HD, SD and cartoon graphics all give the same result.

```eps
// 0x669E28: start of the global Images.dat - Drawing Function table (1 byte per image)
function spawnDirectColorUnit(uid, mainImg, drawMode, owner, loc) {
    const u = dwread(0x628438);              // First Empty Unit: address of the unit about to be made
    const origDf = bread(0x669E28 + mainImg);
    bwrite(0x669E28 + mainImg, drawMode);    // 0, 16, 13, 6, 17
    CreateUnit(1, uid, loc, owner);          // the drawing function is copied as the image is made
    bwrite(0x669E28 + mainImg, origDf);      // restore in the same tick
    if (dwread(0x628438) == u) return 0;     // creation failed
    return u;
}
```

### ② Shell, 3 colors — layer a colored shell over a hidden body
Drawing function `13` is green at color index 0 and yellow, red and black at 1, 2 and 3. Getting 1-3 means running warp script `193`, which raises the color index by 1 each frame, for 1, 2 or 3 ticks and then stopping it, so one more unit is needed.
- **Hidden body (the Zealot that actually fights)**: at creation, set the Zealot sprite's [Sprites.dat - Image](reference.md#eud-666160) to `290` (a tiny one-frame graphic), image 290's [Images.dat - Graphics Turns](reference.md#eud-66e860) to `1`, its drawing function to `10` (shadow), its Iscript ID to the Zealot script and the Zealot's [Units.dat - Start Direction](reference.md#eud-6605f0) to `8`, then restore them all. A graphic with only one direction facing a non-zero direction is skipped when drawing, so it stays at 0 px even with shadow stacking on.
- **Shell**: create a Shuttle, Dropship or Queen at the same position as the body. At creation, switch that sprite's main image to the Zealot image, its drawing function to `13` and its Iscript ID to `193`, and block clicking and selection with [Images.dat - Clickable](reference.md#eud-66c150) `0` and the unselectable flag. Restore the tables afterwards, turn on only ignore-collision (`0x200000`) in the shell's [Status Flags](reference.md#cunit-dc), and park it with order 23.
- The body is pinned in place and only the shell's pose changes through ③. The demo cycles frames `85` (idle) → `68` (attack) → `153` (walk) every 24 ticks.

### ③ One-tick order borrow — frame swap and hold
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Two spell orders are repurposed for one tick only. Both get [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `0` and [Orders.dat - Energy Technology](reference.md#eud-664e00) `44` (no tech).
- **Frame swap**: set [Use Ability (Optical Flare)](reference.md#dat-orders-185)'s [Orders.dat - Animation](reference.md#eud-664d40) to `208`. In script 193 this animation is `playframtile 0` followed by `wait 3`, and `playframtile` shows the frame offset by the [Tileset](reference.md#game-ec) value, so writing the wanted frame number into the tileset field that tick swaps the frame at once.
- **Hold**: set [Use Ability (Restoration)](reference.md#dat-orders-180)'s animation to `115`. That entry loops forever around `wait 125`, so the unit stops safely. Apply the hold on the tick after the frame swap.
- On the unit, set the target positions to its own position, the target unit to 0, the order state and [Order Queue Timer](reference.md#cunit-85) to 0, then change [Main Order ID](reference.md#cunit-4d). Restore the three order fields and the tileset at the very start of the next frame.
- If a real Medic is running either order that tick, write `1` to that Medic's Order Queue Timer for one tick to push its cast to the next frame. Even when it casts on the same tick, nothing misfires or freezes, and Optical Flare applies [Blind State](reference.md#cunit-123) normally.

```eps
// Frame swap: repurpose order 185 for one tick and give it to shell u (restored at the start of next frame)
function requestPft185(u, frameIdx) {
    bwrite(0x664B00 + 185, 0);     // entry 185 in the global Orders.dat - Use Weapon Targeting table
    bwrite(0x664E00 + 185, 44);    // Orders.dat - Energy Technology: no tech
    bwrite(0x664D40 + 185, 208);   // Orders.dat - Animation: playframtile 0 -> wait 3
    wwrite(0x57F1DC, frameIdx);    // wanted frame number into the global Tileset field
    const pos = dwread(u + 0x28);  // Position X/Y
    dwwrite(u + 0x10, pos);        // Target Pos X/Y = in place
    dwwrite(u + 0x58, pos);        // Order Target X/Y = in place
    dwwrite(u + 0x5C, 0);          // no Order Target Unit
    bwrite(u + 0x4E, 0);           // Main Order State
    bwrite(u + 0x85, 0);           // Order Queue Timer
    bwrite(u + 0x4D, 185);         // Use Ability (Optical Flare)
}
```

### ④ Direct fire, 5 colors — colors real bullets
Stock, `16`, `13` (green), `6` and `17` are fired as real bullets. Change the projectile image's [Images.dat - Drawing Function](reference.md#eud-669e28) right before firing and restore it after the bullet is created.
- The demo restores Dragoon weapon 66 13 ticks later, after its attack windup (about 9 ticks), and Psionic Storm weapon 84 on the next tick.
- `17` crashes when it expires at 48 ticks, so also shorten [Weapons.dat - Remove After](reference.md#eud-657040) so that Init wait ticks plus removal time stay at 47 or less (normally 46 or less, 42 or less for Psionic Storm). Restore it along with the drawing function.

### ⑤ Leftover sprite pool — keeps graphics up with zero unit slots
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

The remaining yellow, red, black and navy, plus the long-lived white (Yamato charge image `543`, 50 ticks), are made as host units, then only the unit slot is returned and the sprite stays.
- At creation, bake one of 32 directions in with [Units.dat - Start Direction](reference.md#eud-6605f0), along with the sprite image, drawing function and Iscript ID. Use only host types whose [Units.dat - Subunit 1](reference.md#eud-6607c0) is `228` (no turret) and that are not buildings.
- Script 193's Death attaches an explosion with `imgol 332; wait 3; end`. On the kill tick, switch image 332's Iscript ID to `250` (`wait 2; end`) for one tick, kill the host with `KillUnitAt`, and restore it at the start of the next frame. Kill one host at a time.
- On the next frame, confirm the death order (`0`) and state `1` and write `0` to [Sprite](reference.md#cunit-0c); only the unit slot goes back to the free list and [Unit Pool In-Use Count](reference.md#eud-6283f0) ends up unchanged. Before `wait 3; end` runs out, plug the sprite into the controller's sprite field and give a one-tick hold order (animation 115) to keep it alive in the endless wait. The long-lived white is created with endless-wait script `289` from the start.
- **P12 controller**: create it as P3 and hand it to neutral (P12) with `GiveUnits`, set its type's [Units.dat - Unit Dimensions](reference.md#eud-6617c8) to `[1,1,1,1]`, turn on ignore-collision and invincible (`0x04000000`) in its status flags, and park it with order 23. Since one neutral controller moves the sprites, crossing a fog boundary where P1 and P2 see different areas does not desync.
- **Reclaim**: create a dummy Pylon (`156`) on 2x2 flat ground, check that it was created, has the right type, has a sprite and has an empty aura field, then hang the leftover sprite on [Resource - Resource Count](reference.md#cunit-d0) and remove it with `RemoveUnitAt`. Confirm success by the Pylon's order becoming `0`.

## Caveats
- **Every table changed is shared by the whole game.** [Tileset](reference.md#game-ec), the three fields of orders 185 and 180, the image Graphics Turns, Drawing Function and Iscript ID, [Sprites.dat - Image](reference.md#eud-666160), the unit Start Direction and [Weapons.dat - Remove After](reference.md#eud-657040) apply to every unit and projectile while changed. Restore creation changes right after `CreateUnit` in the same tick, and orders 185/180, the tileset and image 332's script at the very start of the next frame. While a projectile color is changed, other units firing the same weapon get the same color.
- **The controller type's collision box is not restored.** It stays at `[1,1,1,1]`, so use a unit type your map does not otherwise use as the controller.
- **Use it only with the default limits (1,700 units, 2,500 sprites, 5,000 images, 500 effects).** In modes with enlarged pools, the address ranges that go into [Sprite](reference.md#cunit-0c) and [Resource - Resource Count](reference.md#cunit-d0) do not match.
- **Drawing functions 17 and 6 have fixed uses.** Do not fire Glave Wurms (weapons 48 and 49), effects that live longer than 48 ticks or the Yamato charge (50 ticks) directly with `17`; route them through the sprite pool in ⑤. With `6`, the engine overwrites the drawing function on units entering an Arbiter's cloaking field or toggling their own cloak, so use it only on non-cloaking units and projectiles.
- **Remove shells with `RemoveUnit`, and set aside flat ground for reclaiming.** Killing one with `KillUnit` makes script 193's Death attach the explosion (`332`). Pylon reclaim needs separate 2x2 flat ground for the dummy Pylon. Do not give the hold order to disabled units or units in stasis, lockdown or a maelstrom.
