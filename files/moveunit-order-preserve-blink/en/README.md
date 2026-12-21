# Teleport Blink That Keeps Unit Orders

## What the video shows
Three acts compare a stock teleport with this blink. The demo only enables Yamato Gun research for P1, and reloads the nuclear silo by shortening the queue's remaining time.

- `[J]` Stock `MoveUnit`: a Battlecruiser approaching to cast Yamato and a Ghost moved while its nuke is still rising both lose what they were doing, and Marines with a three-step Shift queue get waypoints cut.
- `[K]` Blink: the Battlecruiser blinks away from incoming missiles and still lands its Yamato shot. The Ghost blinks behind a pylon wall after the nuke has gone into orbit, and the red dot and the impact carry through. A sieged tank blinks sideways within range, keeps its target and fires right away.
- `[L]` A squad of three Marines with a three-step Shift queue passes through a portal blink without losing a waypoint and reaches the destination. A Goliath blinked into a spot boxed in by supply depots stays where it is and keeps moving as before.

## Concepts
```
 Trigger teleport (MoveUnit, any unit that is not a landed building)
   ├─ clear nearby units' target references · break incoming missiles' tracking
   ├─ find a free spot in 256×256 around the destination, move body and turret · keep selection
   └─ last step: if the completed bit is on ──▶ reset orders
                         ▲
 ① Clear the completed bit for this frame only, set it right after ── only the order reset is skipped
 ② Move orders go back to state 0 to path again from the new spot (patrol only with a queue)
 ③ Ghost nuke aim: blink only after the nuke has hidden
 ④ Siege target: blink only when the destination is within range
```

### ① Briefly clearing the completed bit — skips only the order reset
→ Concept card: [Current order](concepts/current-order.md), [Unit status and advanced flags](concepts/unit-flags.md)

The stock `MoveUnit` action moves a unit that is not a landed building (ground and air units) like this:
- First it clears the target references nearby units hold on this unit and breaks the tracking of incoming missiles.
- It finds a collision-free spot within 256×256 pixels around the destination and moves the unit and its turret subunit together. Selection is not dropped.
- Only at the very end, after all of that, does it look at bit 0 (completed) of [Status Flags](reference.md#cunit-dc) and reset the orders if it is on.

Left stock, an order in an interruptible stretch, such as the Yamato approach (state 1), is cancelled on the spot, and Shift-queued waypoints get cut one by one. Orders marked as non-interruptible, such as the Yamato firing stage (state 2) or nuke aiming, are not replaced immediately.

So clearing bit 0 right before the teleport and always setting it again right after keeps the safe placement, missile dodging and selection, and drops only the final order reset. Clearing and setting finish within the same frame, so no other processing sees the unit as incomplete. No global data is changed at all.

To pick only that one unit, a 2-pixel-radius location is placed on the unit's position, the elevation flags in [Location Table](reference.md#game-eb70) split air from ground, and the owner's `MoveUnit` runs for exactly one unit.

```eps
function blinkPreserveOrderRaw(u, dstX, dstY, srcLoc, dstLoc) {
    if (canBlinkUnit(u) == 0) return 0;
    const origX = wread(u + 0x28);
    const origY = wread(u + 0x2A);
    const owner = bread(u + 0x4C);
    const origFlags = dwread(u + 0xDC);
    const isAir = ((origFlags & FLAG_IN_AIR) != 0) ? 1 : 0;

    dwwrite(u + 0xDC, origFlags & MASK_CLEAR_COMPLETED);   // clear the completed bit
    _execRawMoveUnit(u, owner, isAir, dstX, dstY, srcLoc, dstLoc);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_COMPLETED); // always restore, even if placement failed

    var moved = 0;
    if (wread(u + 0x28) != origX || wread(u + 0x2A) != origY) moved = 1;
    if (moved == 1 && canRepathAfterBlink(u) == 1) bwrite(u + 0x4E, 0);
    return moved;
}
```

### ② Resuming move orders — from the new spot to the original destination
While moving the unit, `MoveUnit` also overwrites the point the unit was heading for with the arrival position. So right after the blink, move orders get `0` written to [Main Order State](reference.md#cunit-4e) to restart from the first state, and the unit finds a new path from the new spot to the original destination.
- Move (order 6, [Ignore (Normal)](reference.md#dat-orders-6)) and [Attack Move](reference.md#dat-orders-14) are always reset. Shift-queued orders stay in the order queue, so no waypoints are lost.
- Patrol ([Patrol (Normal)](reference.md#dat-orders-152)), on entering state 0 without a return waypoint queued yet, writes the current position, which is the blink arrival point, as its patrol anchor. So `0` is written only once the return waypoint is already queued (state 1, [Order Queue Count](reference.md#cunit-84) 1 or more).
- Other orders (Yamato, nuke aiming, siege target and so on) keep their state untouched.

### ③ Ghost nuke aiming — blink only after the nuke has hidden
The target-reference cleanup in `MoveUnit` walks the visible active unit list and clears any [Connected Unit](reference.md#cunit-80) pointing at the unit being moved.
- A nuclear missile is on that list while it rises after launch ([Attack (Nuke)](reference.md#dat-orders-125) states 0–2). Moving the Ghost then cuts the missile's link to the Ghost, and the nuke cancels itself the next frame. That is why the nuke disappears with a stock teleport.
- Once fully risen (state 3 onward), the missile has moved to the hidden unit list and the cleanup no longer reaches it. Moving the Ghost behind a wall then keeps the red dot and the impact explosion going to the end.
- So while a Ghost is in [Nuke Track (Ghost)](reference.md#dat-orders-129), the blink is allowed only if the missile in its [Connected Unit](reference.md#cunit-80) is at [Attack (Nuke)](reference.md#dat-orders-125) state 3 or higher.

### ④ Siege tank target — blink only within range
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

A sieged tank (type 30) holds an explicit target (auto-target bit off) through both the body's [Watch Target](reference.md#dat-orders-100) and the turret subunit's [Attack (Subunit)](reference.md#dat-orders-22). `MoveUnit` moves the turret along with the body, so the aim survives. But if the arrival point is outside the siege cannon's 64–384 pixel range, the next tick's range check drops the target.
- If the body's order is [Watch Target](reference.md#dat-orders-100) or [Attack Unit (Normal)](reference.md#dat-orders-10), look up the target. If the body's [Order Target Unit](reference.md#cunit-5c) is empty, use the [Order Target Unit](reference.md#cunit-5c) of the [Sub Unit](reference.md#cunit-70) turret.
- Blink only if the edge distance between the tank at the destination and the target, using their [Units.dat - Unit Dimensions](reference.md#eud-6617c8) boxes, is within 64–384 pixels.

## Caveats
- **Use it only on completed units that are not landed buildings.** Landed buildings ([Status Flags](reference.md#cunit-dc) bit 1) take a separate building-move path. Filter out incomplete units, units inside a bunker or transport, the nuclear missile itself (type 14) and units not owned by P1–P8.
- **Restore the completed bit in the same frame even if placement fails.** Even when 256×256 pixels around the destination are fully blocked and the unit cannot be moved, restore it; otherwise the unit stays incomplete the next frame. The function returns `0` in that case.
- **Do not blink a Ghost before its nuke has hidden (state 2 or lower).** Bypassing the guard cancels the nuclear missile at once.
- **Do not write state `0` for a patrolling unit without a return waypoint.** The blink arrival point would become its new patrol anchor.
- **Run sieged tanks through the range guard.** If the destination is outside 64–384 pixels from the target, the target lock is released the next tick.
