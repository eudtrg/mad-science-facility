# Ownerless Drone Sprites in Orbit

## What the video shows
- [1/2] A normal Drone on the left and five Drones in the middle are killed together. The left one explodes and disappears; the middle five leave only their graphics. The units-in-use count on screen drops from 7 to 1 (the controller Overlord).
- One Overlord swings the five leftover Drone sprites around an elliptical orbit. The Overlord itself does not drift a single pixel from its spot.
- [2/2] The sprites are reclaimed one by one every 18 frames, from five down to zero, while the rest keep orbiting asymmetrically. After all are reclaimed, the unit count and table values are clean.

## Concepts
```
 ① Create with a stopped script ── switch the image table to an endless-wait script only at creation, then restore
        │
        ▼ KillUnit
 ② Detach after death           ── the frame after death processing, empty the unit's sprite field to 0
        │                          only the unit slot goes back to the free list; the graphics stay on screen
        ▼
 ③ Move with a controller       ── plug the sprite into one controller's sprite field, MoveUnit, then put its own back
        │
        ▼ when done
 ④ Reclaim with a Pylon         ── hang the sprite on a dummy Pylon's aura field and remove it the same tick
```

### ① Create with a stopped script — only this unit gets endless-wait graphics
→ Concept card: [Images and iscript](concepts/iscript.md)

`CreateUnit` builds the main image before it returns. At that point it copies into the image the script header position found from the script number in [Images.dat - Iscript ID](reference.md#eud-66ec48), and the [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) value.
- Right before creation, set the Drone image's Iscript ID to `289` and Use Full Iscript to `0`, and restore both right after `CreateUnit` in the same trigger tick. Only the unit just created keeps script 289 and the Init/Death-only mark; other units are not affected for even one frame.
- Script 289 is the selection circle script. Both Init and Death loop forever around `wait 125`, with no `end`, no random numbers and no child images.
- Pick a unit type whose [Units.dat - Subunit 1](reference.md#eud-6607c0) is `228` (no turret) and whose building bit (`0x1`) in [Units.dat - Advanced Flags](reference.md#eud-664080) is off. Read [First Empty Unit](reference.md#eud-628438) before creating, check afterwards that it changed and that [Sprite](reference.md#cunit-0c) is valid, then save that sprite address.

### ② Detach after death — return only the unit slot and keep the graphics
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

When `KillUnit` kills the unit, that frame's order processing writes `1` to [Main Order State](reference.md#cunit-4e) in the [Die](reference.md#dat-orders-0) order and plays the Death animation (here, an endless wait). It then detaches only the selection circle and position index without freeing the sprite, and moves the unit to the dead list.
- On the next frame, confirm [Main Order ID](reference.md#cunit-4d) `0` and state `1`, then write `0` to [Sprite](reference.md#cunit-0c).
- The dead-list cleanup sees 0 in that field, skips freeing the sprite, returns only the unit slot to the free list and lowers [Unit Pool In-Use Count](reference.md#eud-6283f0) by 1.
- The detached sprite stays in the tile-row draw list and is drawn as usual. Its script is an endless wait, so it costs almost nothing per frame.

```eps
// Poll every frame, starting the frame after KillUnit
function tryDetachOrphan(u, expectedSprite, expectedUid) {
    if (bread(u + 0x4D) != 0) return 0;               // Main Order ID: Die
    if (bread(u + 0x4E) != 1) return 0;               // Main Order State 1: death handled
    if (wread(u + 0x64) != expectedUid) return 0;     // Unit Type
    if (dwread(u + 0x0C) != expectedSprite) return 0; // Sprite
    dwwrite(u + 0x0C, 0);                             // only the unit slot returns; the graphics stay
    return 1;
}
```

### ③ Move with a controller — briefly swap only the sprite field
`MoveUnit` first takes the unit out of the position index, moves the coordinates and tile-row list of the sprite its [Sprite](reference.md#cunit-0c) field points to, then reinserts the unit into the position index at the new coordinates.
- Use an air unit that the owner has only one of (such as an Overlord) as the controller. Check that it is alive and that its [Player ID](reference.md#cunit-4c) and [Unit Type](reference.md#cunit-64) match, write the leftover sprite's address into the controller's [Sprite](reference.md#cunit-0c), and `MoveUnit` it from `Anywhere` to the destination.
- Repeat once per sprite within the same tick, then write the controller's own sprite address back and `MoveUnit` it home once. The controller's position, position-index box and even the air/ground bits of [Pathing Flags](reference.md#cunit-105) come back without any drift.

```eps
// Plug the leftover sprite into the controller's (ctrl) Sprite field and move it
function moveOrphanStep(ctrl, ctrlUid, owner, anywhereLoc, tmpLoc, orphanSprite, dstX, dstY) {
    dwwrite(ctrl + 0x0C, orphanSprite);
    setloc(tmpLoc, dstX, dstY);
    MoveUnit(1, ctrlUid, owner, anywhereLoc, tmpLoc);
}
// End of the same tick: plug its own sprite back and move it home once
function finishOrphanMove(ctrl, ctrlSprite, ctrlUid, owner, anywhereLoc, tmpLoc, homeX, homeY) {
    dwwrite(ctrl + 0x0C, ctrlSprite);
    setloc(tmpLoc, homeX, homeY);
    MoveUnit(1, ctrlUid, owner, anywhereLoc, tmpLoc);
}
```

### ④ Reclaim with a Pylon — ride another unit's removal path
A dummy Protoss Pylon (`156`) has its [Resource - Resource Count](reference.md#cunit-d0) field (the aura graphics field on a Pylon) at `0` right after creation, and its real aura is made that frame by the [Script (PSI Provider)](reference.md#dat-orders-164) order.
- Create a Pylon on empty flat ground with room for a 2x2 Pylon, and in the same tick write the leftover sprite's address into that field.
- Remove only ±16 pixels around the new Pylon's actual position with `RemoveUnitAt`. Order 164 is immediately overwritten by a hidden death ([Die](reference.md#dat-orders-0)), so it never makes its own aura.
- The Pylon's removal unlinks the sprite in that field and the images under it from the tile rows and returns them, then cleans up the Pylon's own sprite and unit slot. Nothing leaks.

## Caveats
- **Both image table fields are shared by all players.** They apply to every player's units of the same type that use that image, so restore them right after `CreateUnit` in the same tick, and also on any early-exit path such as a failed creation.
- **Detaching too early crashes the game.** Writing 0 to [Sprite](reference.md#cunit-0c) while the unit is alive, or in the same tick as `KillUnit` (state `0`), makes the hide check or removal path read an empty sprite and crash. Detach only on the next frame, after confirming order `0` and state `1` together.
- **Always stamp Use Full Iscript `0` as well.** Script 289 has only Init (0) and Death (1); animation 2 leads to the rock-spawning path and 11 and 12 jump to out-of-range positions. Stamping `0` at creation keeps the unit out of missing animations even if it moves or stops before being killed.
- **Keep just one controller and give it back its own sprite after every move batch.** Skip the restore and the controller walks around wearing someone else's graphics. If the controller is dead, do not start a move.
- **Clear the held sprite address as soon as a reclaim succeeds.** Keeping it means freeing the same sprite twice. If it fails because a blocked tile stopped the Pylon from being created, keep the address and try again. Reclaiming needs one sprite slot for the Pylon for a moment, so always leave spare room in the 2,500-slot sprite pool.
