# HP Bars That Stay Up Without a Click

## What the video shows
- `[J]`: with nothing clicked, circle-less HP and energy bars appear over an SCV, a Dropship and a Science Vessel. The bars follow as the units move and their HP and energy change, and stay while other units are selected and controlled.
- `[K]`: of three Medics belonging to the same enemy player, one gets a red and one a yellow selection circle and HP bar, and the third stays as it is. The marks stay when other units are selected.
- `[L]`: every mark is cleared safely and the demo starts over.

## Concepts
```
 ① Alliance refresh pass ── for each unit you do not own in the local selection array, attach a circle + live bars
        │ your own units are skipped, so hand them to neutral (P12) for a moment
        ▼
 ② Invincible bit        ── deselecting with the invincible bit on removes only the circle and keeps the bars
        │ handing the unit back to its owner goes down that deselect path
        ▼
 ③ Per-unit enemy colors ── in one frame, switch the selection slot A → B → 0 while changing alliance values to stamp colors
```

### ① Alliance refresh pass — attach bars without a click
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
When `SetAllianceStatus` runs from the viewer's (local player's) point of view, the engine updates the 12-byte alliance color table, then walks the units you do not own in [Current Player Selection](reference.md#eud-6284b8) and attaches fresh selection circle and live HP/energy bar images.
- On the viewer's screen only, put the target unit in the first slot of the local selection array, clear the other 11 slots, and set [Selection Status Refresh Flag](reference.md#eud-59723c) to `1`. Tell the viewer apart with [Local Nation ID](reference.md#eud-512684).
- Units you own are left out of this pass. So in step 0 a friendly unit is handed to P12 for a moment with `GiveUnits` to make it someone else's, and in step 1 the current P12 alliance value in [Player Alliances](reference.md#game-e544) is applied again unchanged.

```eps
// Make the local selection array this one unit, on the viewer's screen only
function setLocalSelectionSingle(viewer, u) {
    if (bread(0x512684) == viewer) {                 // Local Nation ID
        dwwrite(0x6284B8, u);                        // first slot of Current Player Selection
        for (var i = 1; i < 12; i += 1) dwwrite(0x6284B8 + i * 4, 0);
        if (u != 0) bwrite(0x59723C, 1);             // refresh the status panel's selection copy
    }
    return 1;
}
```

### ② Invincible bit — strip only the circle
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
The deselect routine removes both the HP bar and the selection circle when the invincible bit (`0x20000000`) of [Units.dat - Advanced Flags](reference.md#eud-664080) is off. When it is on, it removes only the circle and turns off the sprite's selection bit, leaving the HP/energy bar images alone.
- In step 2, turn on that unit type's invincible bit for one frame, point the local selection at the unit again, and hand it back to its owner with `GiveUnits`. The ownership change goes down the deselect path and only the circle comes off.
- The remaining bar images keep the unit pointer, so they keep following movement and changes in [HP](reference.md#cunit-08) and [Energy](reference.md#cunit-a2).
- In step 3, turn the invincible bit off and clear the local selection. Each unit takes four frames.

```eps
function stepFriendlyRinglessHpBar(step, viewer, u, unitType, owner, workLoc) {
    if (step == 0) {                                 // briefly to neutral
        setLocAroundUnit(workLoc, u, 24);
        GiveUnits(1, unitType, owner, workLoc, P12);
    } else if (step == 1) {                          // attach the bars
        setLocalSelectionSingle(viewer, u);
        refreshAllianceSame(viewer, P12);
    } else if (step == 2) {                          // hand back with the invincible bit on
        SetMemoryXEPD(EPD(0x664080) + unitType, SetTo, 0x20000000, 0x20000000);
        setLocalSelectionSingle(viewer, u);
        setLocAroundUnit(workLoc, u, 24);
        GiveUnits(1, unitType, P12, workLoc, owner);
    } else {                                         // clean up
        SetMemoryXEPD(EPD(0x664080) + unitType, SetTo, 0, 0x20000000);
        clearLocalSelection(viewer);
    }
}
```

### ③ Per-unit enemy colors — stamp them in a row in one frame
Both the alliance refresh and the routine that replaces the selection on a player click only release and update pointers currently in the local selection array. Nothing touches the circles and bars of units that have left the array.
- In the same frame, put unit A in the first slot and set the alliance with that enemy to enemy (red), switch to unit B and set it to ally (yellow), and finally clear the slot to `0` and restore the original enemy alliance.
- Even within the same enemy player, each unit keeps its own colored circle and HP bar, and once stamped nothing needs refreshing every frame.

## Caveats
- **The whole unit type shares the invincible bit.** [Units.dat - Advanced Flags](reference.md#eud-664080) is a global table, so any unit of that type created or morphed during the one frame of step 2 stays invincible. Step 3 sets it back to `0` right away.
- **Split local writes from shared ones.** Do [Player Alliances](reference.md#game-e544) updates, `GiveUnits` and Advanced Flags writes in the section every player runs, and keep only the [Current Player Selection](reference.md#eud-6284b8) and [Selection Status Refresh Flag](reference.md#eud-59723c) writes inside the [Local Nation ID](reference.md#eud-512684) guard. Multiplayer with two or more players is not covered by the demo.
- **Orders and selection change while attaching.** The round trip through P12 resets the target unit's current order to idle, and the player's own selection is overwritten while bars are attached.
- **Clean up color-stamped enemy units before they go away.** On the friendly side, step 2 drops the sprite selection bit to `0`, so normal death or removal is safe. On the enemy side the selection bit stays `1`, and if the unit is removed, dies or changes owner while the local selection array is empty, the length of the selection array shrink-copy underflows and the game crashes at once. Before removing a stamped enemy unit or letting it die in combat, always run the one-frame release first (invincible bit off → local selection → P12 round trip → clear selection), and never skip rewriting the local selection right before the step 2 `GiveUnits`.
- **Writing `0` to the local selection array sticks on reads.** After `0` is written to a slot, the EUD pointer handler keeps returning `0` for reads of that slot. Read real player clicks from the synced selection array [Player 1 Selection Group](reference.md#eud-6284e8), which is never written.
