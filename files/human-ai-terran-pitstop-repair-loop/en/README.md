# An Open-Ground SCV Pit Stop for Terran Mechs

## What the video shows
- `[J]`: a Battlecruiser, a Goliath and a Dropship carrying four Marines take damage at the front. The Dropship drops its Marines at the front first, then the damaged units fly or walk to the SCV pit stop on open ground. The SCV welds them to full HP, spending minerals and gas, and the units go back to the front.
- `[K]`: the main SCV falls mid-repair, and the reserve SCV waiting beside it takes over welding at once. A mech shot down during repair does not upset the loop.
- `[L]`: a second pit stop opens in the east, and damaged units in the west and east split up, each going to its nearest pit stop.

## Concepts
```
 AI script tail   [04 24] start_areatown · stop      [26 24] move_dt · stop
        │ point the "PB3F" start briefly at the tail → RunAIScriptAt → restore in the same tick
        ▼
 ① Open-ground pit stop ── town worker AI for SCVs in a building-free location, order 156 the next frame
 ② One-tick disguise    ── frame T  : turn the mech into a Dark Templar and queue move_dt
                           frame T+1: the AI step binds military AI and the front → back to its own type
        │
        ▼ the engine runs it from here with no triggers
 ③ Repair loop          ── damage → (Dropship unloads) → follow the nearest repair SCV → weld → back to the front
```

### ① Open-ground pit stop — town worker AI with no buildings
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

Write two 2-byte routines in the tail of the buffer [AIScript pointer](reference.md#eud-68c104) points at: `04 24` (`start_areatown`, `stop`) and `26 24` (`move_dt`, `stop`). Each run points the `PB3F` start position at the tail and restores it in the same tick, so it works on a Terran slot whose [Player Type](reference.md#player-08) stays human (`2`).
- Pick a location on open ground more than 4 tiles (128 pixels) from shore, water and cliffs, with no buildings and no Command Center, and place SCVs there (reserve SCVs included). Running `04 24` on this location with `RunAIScriptAt` gives the SCVs inside proper worker AI.
- In the very next frame, at the start of trigger execution, set each SCV's [Main Order ID](reference.md#cunit-4d) to [Script (Computer)](reference.md#dat-orders-156) once. The first SCV takes the town's single repair slot and repairs damaged mechs that come looking for it within a 2048-pixel radius.
- A reserve SCV in the same town has no base buildings to mine for, so it stays and waits, then takes over when the main SCV dies and the slot opens. Activating the reserve about 10 frames later makes the main slot order certain.
- For several pit stops, run `04 24` separately on each location so that each gets its own repair slot.

```eps
function activateRepairScv(scv) {
    if (isAliveUnit(scv) == 0) return 0;
    if (wread(scv + 0x64) != UID_SCV) return 0;
    bwrite(scv + 0x4D, ORDER_COMPUTER_AI);   // 156
    bwrite(scv + 0x4E, 0);
    bwrite(scv + 0x54, 0);
    bwrite(scv + 0x85, 0);
    return 1;
}
```

### ② One-tick disguise — posing as a Dark Templar to get military AI
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

`move_dt` gives military AI to that player's Dark Templar. `RunAIScriptAt` reads the bytecode in the next frame's AI step, not in the tick it is called, so the type has to stay swapped for one frame.
- Targets are Terran ([Units.dat - Group Flags](reference.md#eud-6637a0) `0x02`), mechanical ([Units.dat - Advanced Flags](reference.md#eud-664080) `0x40000000`) and not buildings, add-ons or workers: Battlecruisers, Goliaths, Dropships and so on.
- **Frame T**: turn on invincible `0x04000000` in [Status Flags](reference.md#cunit-dc), hold [Main Order Timer](reference.md#cunit-54), [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56) at `15` so no stray melee attack fires during the disguise, switch [Unit Type](reference.md#cunit-64) to Dark Templar (`61`), and queue `26 24` with the front location.
- **Frame T+1**: the AI step at the very start of the frame binds military AI and the front region. Then, at the start of trigger execution, restore the original type, turn off invincibility, and clear to `0` the [Shield Points](reference.md#cunit-60) built up while it was a Dark Templar.
- Swapping and restoring within the same frame fails, because the AI step sees the original type. It only attaches correctly across one frame.

```eps
function beginAttachMilitaryAi(u, frontLoc) {      // frame T
    var owner = bread(u + 0x4C);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | ST_INVINCIBLE);
    bwrite(u + 0x54, 15);
    bwrite(u + 0x55, 15);
    bwrite(u + 0x56, 15);
    wwrite(u + 0x64, UID_DT);                       // 61
    return launchTailAt(owner, offMoveDt, frontLoc);
}

function finishAttachMilitaryAi(u, origUid) {      // start of frame T+1
    wwrite(u + 0x64, origUid);
    dwwrite(u + 0xDC, dwread(u + 0xDC) & ST_CLEAR_INVINCIBLE);
    dwwrite(u + 0x60, 0);                           // clear leftover shields
    bwrite(u + 0x54, 0);
    return 1;
}
```

### ③ Repair loop — unload, return, weld, go back
→ Concept card: [Current order](concepts/current-order.md)

From here it runs on the engine loop alone, with no triggers ordering movement or repair.
- A mech with military AI that is damaged while not fighting finds the nearest town repair SCV from [Script (Computer)](reference.md#dat-orders-156) and goes to it with [Follow](reference.md#dat-orders-49).
- A Dropship carrying passengers first unloads them all at the front with [Unload Unit (Transport)](reference.md#dat-orders-111), then flies there empty.
- The repair SCV welds with [Repair Unit (SCV)](reference.md#dat-orders-34) only when the unit's [Order Target Unit](reference.md#cunit-5c) is itself and both are in the same walkable region. Each targets the other, and real minerals and gas are spent.
- When HP is full (displayed HP rounded up, `(hp + 255) / 256`, equals the maximum), both return to [Script (Computer)](reference.md#dat-orders-156), and military AI sends the unit back to the front with [Attack Move](reference.md#dat-orders-14). An unarmed Dropship returns with [Attack Move](reference.md#dat-orders-14) or [Ignore (Normal)](reference.md#dat-orders-6).

## Caveats
- **The tail buffer and the `PB3F` header are shared by all players.** Restore the header in the same tick right after the call, and call every function outside local branches, in the same frame on every client. Use the pointer value only for address math and the `0` check.
- **Keep pit stops more than 4 tiles from water, cliffs and space void.** [Follow](reference.md#dat-orders-49) parks air units within 96 pixels of the SCV's edge. If the SCV is within 2 tiles of water or a cliff, Battlecruisers and Dropships park over the water, the walkable regions no longer match, and repair never happens. Keep no buildings at all in a pit stop, map revealers included.
- **Do not let minerals and gas run dry.** At 0, repair stops every 15 frames, and it resumes on its own once resources come back.
- **Do not use it for a player who has real Dark Templar.** `26 24` gives military AI to all of that player's regular Dark Templar (`61`) and hero Dark Templar (`74`). If even one exists, the disguise attach is refused, and P9 to P12 (player number 8 and up) are refused at every tail call entry.
- **A reserve SCV takes up to 18 frames to take over.** It checks the repair slot once every 18 frames, so right after the main SCV dies, the repair slot sits empty for that long.
- **No global unit tables change.** The disguise changes one unit's fields for one frame, and the human slot stays human. It stayed in sync in two-window multiplayer.
