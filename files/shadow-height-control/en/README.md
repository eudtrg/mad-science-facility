# Changing Shadow Height on Ground and Air Units in Real Time

## What the video shows
The left column gives three stock heights. From top to bottom they’re a Zealot (0 pixels), a Vulture (7) and a Wraith (42). On the right, a Battlecruiser, Wraith and Arbiter line up above a Marine, Vulture, Ultralisk and Zealot.

- All seven start at `[K]` 7 pixels. The Battlecruiser and Wraith get their low shadows as they spawn.
- Press `[L]` and the shadows drop 42 pixels, matching the Wraith on the left. Press `[J]` and even the aircraft have their shadows directly underneath them.
- Press `[H]` to patrol and attack the Pylon on the right at the current height. The cloak count rises as the squad enters the Arbiter’s field.
- Press `[L]` again to return to formation at 42 pixels, then `[K]` to finish at 7.

## Concepts
```
 ① The gap between a unit and its shadow
        │
        ├─▶ ② 42 px   Lift-off state 3 → completion signal → 42
        ├─▶ ③  7 px   Drone Mutate → target mismatch → 7 → reset collision
        └─▶ ④  0 px   Start mutate → landing state 2 → 0 → intercept queued mutate

 ⑤ Start at 7 px   Set both init actions to 26 → create unit → restore immediately
```

### ① The gap between a unit and its shadow
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

When the last image on a sprite is a shadow ([draw_mode](reference.md#cimage-0a) `10`), its [y_offset](reference.md#cimage-0f) sets how far below the unit it’s drawn. At 0 the two line up. At 42 the shadow sits 42 pixels below the unit.

Through all three settings, the [elevation levels](reference.md#csprite-0d) of the Battlecruiser, Wraith and Arbiter stayed at `16, 18, 16` respectively. All four ground units stayed at `4`. Map triggers can’t read the live shadow field, so the display reports the height once the four ground units and three aircraft finish their orders.

### ② 42 pixels — use only the last step of lift-off
→ Concept card: [Current order](concepts/current-order.md)

Lift-off and landing both wait for arrival. First copy the unit’s [current position](reference.md#cunit-28) to its [movement target](reference.md#cunit-10), [next movement waypoint](reference.md#cunit-18) and [next target waypoint](reference.md#cunit-1c), then zero its speed. Use [movement state](reference.md#cunit-97) `9` to stop walking units only.

`setShadow42(u)` starts [Is Lifting Off](reference.md#dat-orders-74) in [order state](reference.md#cunit-4e) `3` with the [completion signal](reference.md#cunit-4f) already set. This skips the climb and sets the shadow offset to 42. It also brings aircraft back to 42 from either 0 or 7.

```eps
prepareStaticStop(u);
bwrite(u + 0x4E, 3);
bwrite(u + 0x4F, bread(u + 0x4F) | 0x10);
bwrite(u + 0x85, 0);
bwrite(u + 0x4D, 74);
```

### ③ 7 pixels — borrow the cleanup step of Drone Mutate
Write `0xFFFF` to [Order Target X](reference.md#cunit-58) and switch the [current order](reference.md#cunit-4d) to [Drone Mutate](reference.md#dat-orders-26). The target X reads as `-1`, so it can’t match the unit’s position. The order skips construction and sets the shadow to 7 during cleanup. [Reset Collision](reference.md#dat-orders-150) restores the [stock elevation](reference.md#eud-663150) and leaves the gap alone.

```eps
wwrite(u + 0x58, 0xFFFF);
bwrite(u + 0x85, 0);
bwrite(u + 0x4D, 26);
```

### ④ 0 pixels — intercept the order that would write 7 after landing
- `requestShadow0(u)` stops the unit and issues [Drone Start Mutate](reference.md#dat-orders-25) at its current position. The order switches to [Land (Drone)](reference.md#dat-orders-70) and queues order 26.
- Call `stepShadow0(u)` every frame. When order 70 appears, stop the unit again and enter state 2. This step sets the shadow to 0 and hands control to the queued order 26.
- Replace that order with the [idle order](reference.md#eud-664898) before it runs. Its target X still holds a map coordinate, which distinguishes it from the `0xFFFF` in ③.

### ⑤ Start at 7 pixels — change the orders just for the spawn
Set [Human Init Action](reference.md#eud-662268) and [Computer Init Action](reference.md#eud-662ea0) to 26 so the new unit enters the cleanup step in ③. All players share these fields. Restore both immediately after creation in the same frame.

```eps
if (beginLowShadow(8)) {
    CreateUnit(1, 8, $L("Location 1"), P1);
    endLowShadow();
}
```

Arbiters and Danimoth need to finish [initializing the cloaking field](reference.md#dat-orders-130) to start the [secondary cloak order](reference.md#dat-orders-131). Let them spawn normally, then call `setShadow7(u)`.

## Caveats
- **Check the 0-pixel chain every frame.** Set the [trigger execution timer](reference.md#eud-6509a0) to 0. After a successful request, keep calling `stepShadow0` while it returns `1`. Stop on completion (`2`) or interruption (`0`). Miss the interception and the shadow ends up at 7 pixels.
- **The current order changes.** Reissue movement or attack orders after changing the height. Applying 42 pixels also recalculates [top speed](reference.md#cunit-34).
- **Skip buildings and workers.** Order 150 drops a lifted Terran building to ground elevation. On a unit with the [worker flag](reference.md#eud-664080), lift-off writes 7 instead of 42.
- **Only use units that can take orders.** Skip dying units. Check [status flags](reference.md#cunit-dc) for burrowed or loaded units and uninterruptible actions. Skip units under Lockdown, Stasis or Maelstrom ([Status timers and disable checks](concepts/status-timers.md)).
