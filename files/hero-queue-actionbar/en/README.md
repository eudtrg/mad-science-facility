# A Hero Five-Slot Skill Bar and Gauge in the Status Panel

## What the video shows
While Jim Raynor fights Zerglings, the command card on the right stays as it is, and five icons and a gauge appear in the bottom status panel.

- The gauge rises as he shoots down Zerglings. Clicking slot 2 while the gauge is too low is refused.
- Slot 3 lays three Spider Mines, slot 0 calls a strike and slot 1 sets off a blast around the hero. The linked dummy stays alive even after slot 0 is clicked.
- Turning the skill bar off brings back the original combat panel with kill count and HP.

## Concepts
```
 ① Status function hookup ── put the build queue check and display functions in the hero's row
        │ if queue slot 0 is 105 or less: five icons + gauge
        ▼
 ② Secondary order 63 + finished dummy ── the gauge comes from an off-screen finished dummy's remaining build time
        │
        ▼
 ③ Slot clicks            ── clicking an icon sends a synced cancel command that shifts the queue → detect the changed slot
        │
        ▼
 ④ Restoring              ── restore display function + per-frame check → alternate check one frame later
```

### ① Status function hookup — give the hero a build queue panel
→ Concept card: [Build queue](concepts/build-queue.md)
[Unit Information](reference.md#eud-5193a0) is a global table holding a check function (+4) and a display function (+8) per unit type. Put a production building's queue check function and queue display function into the hero type's row.
- This display function draws the five icons and the gauge only for the owner or a replay, and only when [Build Queue 1](reference.md#cunit-98) is `105` or less. Enemies, allies, and your own units of the same type whose slot 0 holds the default empty value (`0xE4`) fall back to the normal combat panel on their own.
- The queue check function redraws the status panel every frame while the queue is active.
- This display path prints only the name and never calls the Terran rank string, so it does not overlap the progress bar text.
- The icons come from the unit numbers written in the five queue slots. Slot 0 (`0`–`105`) is the top-left main icon, and the four slots from [Build Queue 2](reference.md#cunit-9a) (`0`–`227`) are the four at the bottom. Keep [Build Queue Slot](reference.md#cunit-a4) at `0`.

```eps
// Hook the two build queue functions into the hero type's row of the global Unit Information table
function enableActionBarStatus(uid) {
    const entry = 0x5193A0 + uid * 12;
    const origDisplay = dwread(entry + 8);  // original combat display function, kept for restoring
    dwwrite(entry + 4, FN_CHECK_QUEUE);     // redraw every frame while a queue exists
    dwwrite(entry + 8, FN_DISPLAY_QUEUE);   // five icons + gauge panel
    return origDisplay;
}
```

### ② Secondary order 63 and a finished dummy — drawing the gauge
Set the hero's [Secondary Order ID](reference.md#cunit-a6) to `63` ([Training (Subunit)](reference.md#dat-orders-63)) and [Unit beingBuilt](reference.md#cunit-ec) to the pointer of a finished unit kept in an off-screen corner (the dummy, such as a Terran Civilian with 0 supply).
- The per-tick handler of secondary order 63 returns at its first check unless the unit is one of the four Carrier/Reaver types (`72/81/82/83`). It has no effect on the hero's movement or combat.
- The status panel's gauge lookup only checks that the secondary order is `63` and returns the [Unit beingBuilt](reference.md#cunit-ec) pointer. So the dummy's [Units.dat - Build Time](reference.md#eud-660428) as the denominator and its [Remaining Build Time](reference.md#cunit-ac) as the time left give a live `(total − rem) × 100 / total` progress bar.
- The denominator must be 1 or more, and rewriting only the remaining time each tick moves the gauge.

```eps
function setActionBarProgress(dummy, pct) {
    const total = wread(0x660428 + wread(dummy + 0x64) * 2); // Units.dat - Build Time
    const done = (total * pct) / 100;
    wwrite(dummy + 0xAC, total - done);                      // dummy's remaining build time
}
```

### ③ Slot clicks — detected through a synced cancel command
→ Concept card: [Command card](concepts/button-set.md)
Clicking an icon slot sends the standard synced command (`0x20`) used to cancel training. Its handler does not check for a building; it only checks for a single selection, excludes the seven Zerg morph types, and requires a finished unit and a matching owner, then shifts the slots after the clicked one forward by one. None of the nine command card slots is used.
- Each tick the trigger compares the five slots with the original icon numbers, takes the first changed slot as the clicked one, and refills all five right away.
- Clicking slot 0 passes the cancel on to the linked dummy, but a dummy whose [Status Flags](reference.md#cunit-dc) bit 0 (completed) is `1` returns at the first check, so nothing is destroyed or refunded.
- Slots 1–4 block refunds by setting the icon units' [Units.dat - Mineral Cost](reference.md#eud-663888) and [Units.dat - Gas Cost](reference.md#eud-65fd00) to `0`.
- The status functions only drive the local panel, and the click command and the queue shift run on the standard synced path, so multiplayer sync does not break.

```eps
function pollActionBarClick(hero, i0, i1, i2, i3, i4) {
    var slot = 0xFF;
    if (wread(hero + 0x98) != i0) slot = 0;
    else if (wread(hero + 0x9A) != i1) slot = 1;
    else if (wread(hero + 0x9C) != i2) slot = 2;
    else if (wread(hero + 0x9E) != i3) slot = 3;
    else if (wread(hero + 0xA0) != i4) slot = 4;
    if (slot != 0xFF) setActionBarSlots(hero, i0, i1, i2, i3, i4); // reload all five slots
    return slot;
}
```

### ④ Restoring — back to the combat panel without touching HP
The stock check function of normal combat units is registered in the EUD write allow-list with the wrong tag, so writing it back does not change memory.
- First unlink the dummy (secondary order `23`, [Unit beingBuilt](reference.md#cunit-ec) `0`, slot 0 `0xE4`), then write the original combat display function as the display function and the per-frame refresh function for owned units as the check function. The original combat panel returns on the next frame without changing HP.
- One or more frames later, switch the check function to the alternate combat check function, which has a proper tag, so the panel stops redrawing every frame and only redraws on changes.

## Caveats
- **Icon and dummy data are shared by all players.** The status functions apply to the whole hero type, but your own units with an empty queue, enemies and allies fall back to the combat panel on their own. The dummy's [Units.dat - Build Time](reference.md#eud-660428) and the mineral and gas costs of the five icon types are global data, though, so pick unit numbers that normal production does not use.
- **Unlink the dummy before the hero dies.** Hero death cleanup, outside the building check, removes the linked dummy even if invincible when [Unit beingBuilt](reference.md#cunit-ec) is not `0` and the secondary order is `63`. If that pointer has already been freed, the game can crash. Always cut the link to `0` before killing or removing the hero, and check every tick that both hero and dummy are alive. If the dummy is destroyed first, the engine clears the link on active units to `0`.
- **Some hero types cannot be used.** On the four Carrier/Reaver types (`72/81/82/83`) secondary order 63 actually runs and corrupts the hangar. Larva, Hydralisk and Mutalisk (`35/38/43`) are blocked by the cancel command handler. Also filter out buildings, workers, subunits, Egg/Cocoon types (`36/59/97`), resources and power-ups using [Units.dat - Advanced Flags](reference.md#eud-664080).
- **Keep slot numbers in range and distinct.** Slot 0 takes `0`–`105`, slots 1–4 take `0`–`227`, all different from each other, and the hero must not be its own dummy.
- **Input and display have fixed limits.** It works with a single selection only, and `ESC` is passed on as cancelling the last active slot. A hero that switches secondary orders, such as for cloaking, resets the link to `0` when it does, so heroes without cloak work better. The text above the progress bar is a fixed per-race string (Terran `Building`, Zerg `Morphing`, Protoss `Warping`), and the slot tooltip uses the unit name from the map's `STR`.
