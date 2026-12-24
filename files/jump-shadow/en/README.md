# Jump Shadows That Stay on the Ground

## What the video shows
- [1/3] Two Ultralisk-and-Dragoon pairs jump side by side. On the left, moved with `MoveUnit` alone, the shadows rise into the sky with the bodies. On the right, the bodies rise up to 140 pixels while the shadows stay on the ground and only follow sideways.
- [2/3] An Ultralisk, Dragoon, Reaver and Hydralisk leap over an enemy Supply Depot wall and land on the high ground above. Their shadows snap right under them on the new ground, and they fight the Marines up there at once.
- [3/3] The same four leap diagonally from the high ground down to the low ground at the lower right. The on-screen text is the current height and the Y coordinate of the ground the shadow is pinned to.

## Concepts
```
 ① Lift-off stamp  ── on the jump's first frame, run the building lift-off order for one frame
        │              a "vertical lock" mark is stamped on the shadow image
        ▼ next frame
 ② Back to ground  ── clear the lift-off bits and restore a ground unit with the collision reset order
        │              the shadow's vertical lock is not cleared
        ▼ parabola via MoveUnit
 ③ In the air      ── the body moves up and down, the shadow only follows sideways
        │
        ▼ landing frame
 ④ Landing snap    ── the landing order releases the lock, two MoveUnits align it to the new ground
```

### ① Lift-off stamp — lends a ground unit the building lift-off routine for one frame
→ Concept card: [Current order](concepts/current-order.md) · [Unit status and advanced flags](concepts/unit-flags.md)

The routine that makes a Terran building's body rise while its shadow stays on the ground lives inside the [Lift Off (Building)](reference.md#dat-orders-72) order. It never checks for a real Terran building; it only checks `0x20` (can lift off) in [Units.dat - Advanced Flags](reference.md#eud-664080) and `0x02` (grounded building) in [Status Flags](reference.md#cunit-dc). Then, if the bottom image of the sprite uses the shadow drawing function (`10`), it stamps a vertical-position lock on that image.
- On the jump's first frame, turn on `0x20` in that unit type's advanced flags and `0x02` in that unit's status flags.
- Write `0` to [Main Order State](reference.md#cunit-4e) and `72` to [Main Order ID](reference.md#cunit-4d). Order 72 runs every frame regardless of the queue timer.

### ② Back to ground — the next frame strips only the lift-off state
- Turn `0x20` in the advanced flags back off, and clear `0x02`, `0x04` (in air) and `0x10000` (lifted building) from the status flags.
- Set order state and queue timer to `0` and switch the order to `150` ([Reset Collision (2 Units)](reference.md#dat-orders-150)) to restore ground collision.
- None of this touches the vertical lock stamped on the shadow image. The unit is an ordinary ground unit again, but its shadow stays locked.

```eps
// Jump's first frame (the type's Advanced Flags 0x20 is on only this frame too)
function beginJumpStamp(u) {
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x02);  // Status Flags: grounded building
    bwrite(u + 0x4E, 0);                         // Main Order State
    bwrite(u + 0x85, 0);                         // Order Queue Timer (order 72 runs every frame)
    bwrite(u + 0x4D, 72);                        // Lift Off (Building)
}
// Next frame: strip only the lift-off state, back to ground (shadow lock stays)
function finishJumpStamp(u) {
    dwwrite(u + 0xDC, dwread(u + 0xDC) & (0xFFFFFFFF - (0x02 | 0x04 | 0x10000)));
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, 150);                       // Reset Collision (2 Units)
}
```

### ③ In the air — only the body rises and falls, the shadow follows sideways
While the lock is on, the renderer updates only the shadow's horizontal position to match the body each frame and leaves its vertical position on the ground it left. Moving the body along a parabola with `MoveUnit` lifts only the body while the shadow slides along the ground.
- Only when the unit has to clear a wall, turn on status bits `0x200000` (ignore collision) and `0x04` (counted as air) right after order 150 in ②. Clear both just before the landing order.
- In the air, write `30` to [Ground Weapon Cooldown](reference.md#cunit-55) so the unit does not stall trying to shoot enemies in range. The demo writes `30` every 2 frames during the act 2 flight and restores `0` on the tick the landing correction finishes.

### ④ Landing snap — the landing order releases the shadow lock
In state `2`, the landing order [Land (Drone)](reference.md#dat-orders-70) checks whether the stop position equals the current position, and if so clears the shadow's vertical lock.
- On the landing frame, copy the [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a) values into [Target Pos X](reference.md#cunit-10) and [Target Pos Y](reference.md#cunit-12). The arrival check passes at once.
- Write [Main Order State](reference.md#cunit-4e) `2`, [Order Queue Timer](reference.md#cunit-85) `0` and order `70`. Order 70 runs every 9 frames, so setting the timer to 0 runs it on the next tick, and entering state 2 directly skips waiting for movement and goes straight to the shadow release step.

```eps
function snapLanding(u) {
    dwwrite(u + 0x10, dwread(u + 0x28)); // Position X/Y -> Target Pos X/Y (one 4-byte copy)
    bwrite(u + 0x4E, 2);                 // Main Order State 2: straight to shadow release
    bwrite(u + 0x85, 0);                 // Order Queue Timer
    bwrite(u + 0x4D, 70);                // Land (Drone)
}
```
- Three frames after landing, `MoveUnit` it once to 2 pixels below the landing point and once to the exact point. Every image coordinate realigns under the unit on the new ground with no offset.

## Caveats
- **Advanced flags are shared by all players.** On the frame `0x20` is on, every player's units of that type can lift off. When units of the same type jump one frame apart, fix the order: clear `0x20` at the start of every frame and turn it back on only if a unit starts a jump that frame, or the flags get tangled.
- **The air bit (`0x04`) makes the unit count as an air unit while airborne.** Anti-air weapons hit it and ground melee attacks miss it. For a simple jump that does not need to clear obstacles, it is safer to leave it off.
- **`MoveUnit` picks one unit of the same type from the location at a time.** If units of the same type crowd a small radius, another one may get picked and positions get mixed up.
- **It is only visible on ground units with a shadow image (drawing function `10`) at the bottom of the sprite:** Ultralisk, Dragoon, Hydralisk, Zealot, a Reaver with 0 scarabs and so on. Units with no ground shadow, like the Archon, show no change.
- **Do not use it on fixed buildings, Carriers or Reavers holding scarabs.** Fixed buildings have no walk-to-idle animation, so do not give them the lift-off order. Units whose [Vulture - Spider Mines](reference.md#cunit-c0) cell, shared by add-ons and hangars, is not 0 go through the add-on detach routine ([Transport slots and subunits](concepts/transport-and-subunits.md)).
