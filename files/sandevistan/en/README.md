# Afterimages Left Behind Running Units

## What the video shows
A single Zealot at the top runs normally for comparison. Below it, a Zealot, an Ultralisk and a Dragoon run left and right side by side.

- Behind the Zealot trails a blue afterimage, behind the Ultralisk a green silhouette, behind the Dragoon a black shadow, each frozen in its pose, with the tail end erasing as they go.
- The on-screen unit count change stays at `+0`. More afterimages, no more units.
- At the end, every afterimage disappears in a single frame.

## Concepts
```
 ① Lock dummy slots      ── set the placement size of trap/door types 203-210 to 0; block their weapon and init orders
        │
        ▼ stamp frame T
 ② One-frame type swap   ── unit type to a dummy slot, the image's drawing function to the afterimage look
        │                  the vision check covers 0 tiles, so it is treated as a building just hidden by fog and its graphic is copied
        ▼ T+1
 ③ Restore and ring       ── restore the type and drawing function, move to the next slot
                             opening only the tail slot to 32×32 erases that slot's afterimages in one frame
```

### ① Lock dummy slots — eight types to hold afterimages
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)
- Set [Units.dat - Building Dimensions](reference.md#eud-662860) of the eight trap/door types `203`-`210` to `0`.
- These slots normally have [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Units.dat - Human Init Action](reference.md#eud-662268) and [Units.dat - Idle Order](reference.md#eud-664898) set to [Idle (Trap)](reference.md#dat-orders-167) (`203`, `209`, `210`) or [Nothing 2 (Normal)](reference.md#dat-orders-23) (`204`-`208`). Set all three to `2` ([Guard (Normal)](reference.md#dat-orders-2)) and [Units.dat - Ground Weapon](reference.md#eud-6636b8) to `130` (no weapon).
- Without this, the unit falls back to idle on the swap frame: `167` cloaks the unit and, on `203` and `209`, also drops its elevation to `0`, and an [Attack (Trap)](reference.md#dat-orders-171) rock (left by calling a missing animation) can appear. On `204`-`208`, `23` does nothing, so the unit only stops moving.

### ② One-frame type swap — making a fog afterimage on purpose
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

Each frame, vision update walks the tiles covered by the Building Dimensions width and height for each unit's [Unit Type](reference.md#cunit-64) to decide what is visible.
- On stamp frame T, set the target image's [Images.dat - Drawing Function](reference.md#eud-669e28) to the afterimage look (`0`-`17`, such as `16` blue, `13` green, `10` shadow), and change the target's Unit Type to this turn's dummy slot.
- With a placement size of 0 the tile check never runs, and the visible bit in the sprite's [Visibility Flags](reference.md#csprite-0c) drops. The engine treats it as a building or trap type (`203`-`213`) that just vanished from local vision and creates a fog afterimage.
- The fog afterimage uses no unit at all; it copies the body sprite's images into the graphic object pools. The drawing function at that moment and the body's direction, frame and horizontal flip are frozen as they are. That is why the running pose stays behind, frozen, in another look.

```eps
// 0x669E28: global Images.dat - Drawing Function table, 1 byte per image
function stampUnit(u, imgId, shader) {                  // frame T
    bwrite(0x669E28 + imgId, shader);                   // afterimage look (0-17)
    wwrite(u + 0x64, 203 + (ringSlot & 7));             // Unit Type: this turn's dummy slot
}
function restoreUnit(u, origUid, imgId, origShader) {   // frame T+1
    bwrite(0x669E28 + imgId, origShader);               // drawing function: always restored
    if (isAliveUnit(u) && wread(u + 0x64) == 203 + (ringSlot & 7)) {
        wwrite(u + 0x64, origUid);
    }
}
```

### ③ Restore and ring — cycle eight slots and erase from the tail
- On T+1, restore the drawing function, and restore the Unit Type only if the target is alive and still has the same dummy slot. The drawing function is restored even if the target died during T.
- Each frame, fog afterimages check the current Building Dimensions of their stored slot (`203`-`210`) again. While the size is 0 they stay even in clear vision; the moment that slot opens to `0x00200020` (32×32 = one tile), that slot's afterimages within vision are released in one frame.
- So cycle through the eight slots and briefly open only the oldest tail slot on each stamp, and a trail six poses long is kept. After stamping, close all slots back to 0.
- Opening all eight slots erases every afterimage within vision in one frame. Close all slots before stamping again.

```eps
// 0x662860: global Units.dat - Building Dimensions table, 4 bytes per type
function prepareRingSlot(keepCount) {                   // frame T, keepCount e.g. 6
    const s = ringSlot & 7;
    const old = (s + 8 - keepCount) & 7;
    dwwrite(0x662860 + (203 + old) * 4, 0x00200020);    // open only the tail slot to 32×32
    dwwrite(0x662860 + (203 + s) * 4, 0);               // lock this turn's slot at 0
}
function finishRingStep() {                             // end of frame T+1
    for (var k = 203; k <= 210; k++) {
        dwwrite(0x662860 + k * 4, 0);                   // close every slot again
    }
    ringSlot = (ringSlot + 1) & 7;
}
```

### ④ Random guard — units with waitrand in Init
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

When creating a fog afterimage, the engine runs tick 0 of the original main image's Init on a temporary image right before copying. This call happens while sync random is active, behind a local vision branch. For the 68 types with `waitrand` in Init tick 0 (Dragoon, Marine, Hydralisk, High Templar, Shuttle and others), only players who can see the spot consume sync random.
- For these units, switch the image's [Images.dat - Iscript ID](reference.md#eud-66ec48) to the random-free script `340` (`playfram 0; wait 125`) during T only, and restore it on T+1.
- The live unit keeps using the script position already attached to its image, so its animation is not interrupted.
- The 160 types without random in Init (Zealot, Ultralisk, Dark Templar, Zergling, Vulture and others) can be stamped without this guard.

## Caveats
- **The tables changed are shared by all players.** Building Dimensions, the three init order cells and Ground Weapon for slots `203`-`210`, plus the image's Drawing Function and Iscript ID, apply to every unit or image of that type. If the map actually places traps or doors, use only unused slots for the ring, and do not create other units using the same image on swap frame T.
- **Always use the random guard for units with `waitrand` in Init.** Afterimages are copied only for players who can see them, so swapping without the guard desyncs multiplayer games where vision differs. Even with the guard, the graphic object pools only shrink on the side that has vision, so keep the afterimage count bounded with the ring to leave pool headroom.
- **The target gets deselected on the stamp frame.** The visible bit drops and local selection is cleared. `MoveUnit` cancels the move order and resets vision, so do not combine them.
- **Turret subunits are not copied.** Siege Tanks and Goliaths leave only the body as an afterimage.
