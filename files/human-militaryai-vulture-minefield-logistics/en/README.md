# Engineer Vultures That Lay Their Own Minefields

## What the video shows
- `[J]` No mine is laid in a zone with no marker unit. When the beacon in zone A lights up, two engineer Vultures head out without any move order, lay mines, return to the depot to reload when empty and go out again.
- `[K]` When a Zergling pack breaks through and sets off mines, the engineer Vultures find the gaps and lay mines there again.
- `[L]` The minefield moves to zone B and is laid fresh there. A regular, unregistered Vulture next to them does not move, and when one engineer is shot down the game carries on.

## Concepts
```
 ① Tail execution     ── three short routines in the AI script tail · run in a human slot by borrowing "PB3F"
        │
 ② One-tick disguise  ── frame T   : turn the Vulture into a Dark Templar, queue 26 24
        │                frame T+1 : the AI step attaches a military AI + depot region → trigger turns it back
        ▼
 ③ Zone marking       ── frame T   : 2F 5C 2F 24  mark the regions where markers stand
        │                frame T+1 : 2A 24        promote only the target region
        ▼
 ④ Self-running loop  ── 156 idle → lay with 132 → 0 mines: back to depot with 14 → reload → out again
```

### ① Tail execution — runs AI commands from a human slot
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)
Write three routines — `26 24`, `2F 5C 2F 24` and `2A 24` — into the tail of the buffer [AIScript pointer](reference.md#eud-68c104) points to, briefly point the start position of `PB3F` (registered for human slots) at the tail, and call `RunAIScriptAt`. The start position is restored in the same flow.
- `PB3F` passes before the slot type check, so even a slot whose [Player Type](reference.md#player-08) is `2` (human) runs the tail without creating an AI town.
- When the game starts, the engine creates a regional AI table for every player P1–P8. The computer-only periodic update does not run for human slots, so a minefield zone state set once does not decay over time.
- Before using the tail, unlock that player's Spider Mines tech (`3`) in [SC Technologies Available (0-23)](reference.md#game-dd34) and [SC Technologies Researched (0-23)](reference.md#game-de54).

### ② One-tick disguise — gets a military AI by posing as a Dark Templar
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)
`26` (move_dt) attaches a military AI to the running player's Dark Templar and binds it to a given region. `RunAIScriptAt` only queues the thread during the trigger step; the bytecode is interpreted in the AI step at the very start of the next frame (T+1). So unlike the usual swap-and-restore within one frame, the type stays changed for one frame.
- Frame T: make the Vulture invincible ([Status Flags](reference.md#cunit-dc) `0x04000000`), pin [Main Order Timer](reference.md#cunit-54), [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56) at `15`, change [Unit Type](reference.md#cunit-64) to Dark Templar (`61`), and queue `26 24` at the depot location.
- Start of frame T+1: the engine attaches a proper military AI to this "Dark Templar", binds the depot region, and returns the thread with `stop` (`24`).
- Start of the trigger step in frame T+1: change it back to Vulture (`2`), remove invincibility, clear the leftover Dark Templar shield regen with [Shield Points](reference.md#cunit-60) `0`, and fill the [Vulture - Spider Mines](reference.md#cunit-c0) magazine with `3`. During the disguised frame, invincibility and the cooldowns hold it in place, so it neither changes looks nor misfires.

```eps
// Frame T: turn a Vulture (address v) into a Dark Templar for 1 tick and queue 26 24
function beginRegisterEngineerVulture(v, depotLoc) {
    var owner = bread(v + 0x4C);
    if (owner >= 8) return 0;
    if (hasRealDtOrZeratul(owner) != 0) return 0;          // refuse if a real Dark Templar (61/74) exists
    unlockSpiderMines(owner);
    dwwrite(v + 0xDC, dwread(v + 0xDC) | ST_INVINCIBLE);   // invincible
    bwrite(v + 0x54, 15); bwrite(v + 0x55, 15); bwrite(v + 0x56, 15);
    wwrite(v + 0x64, UID_DT);                              // Unit Type: 61
    return launchTailAt(owner, offMoveDt, depotLoc);
}
// Start of the trigger step in frame T+1: back to Vulture, hand out mines
function finishRegisterEngineerVulture(v) {
    wwrite(v + 0x64, UID_VULTURE);                         // Unit Type: 2
    dwwrite(v + 0xDC, dwread(v + 0xDC) & ST_CLEAR_INVINCIBLE);
    dwwrite(v + 0x60, 0);                                  // clear leftover shields
    bwrite(v + 0xC0, 3);                                   // 3 Spider Mines
    bwrite(v + 0x54, 0);
    return 1;
}
```

### ③ Zone marking — stamps the minefield over two frames
The Vulture AI's mine spot search only considers regions whose state is `4` or `5` and where either flag bit `0x01` or `0x40` is on. In UMS maps, `5C` stamps `0x01` only on regions whose state is `0` or `4` and where a friendly unit is standing right now.
- Frame T, `2F 5C 2F 24` (`Anywhere`): the first `2F` drops every existing zone state to `0` so `5C` can stamp again, `5C` stamps the regions where markers stand, and the second `2F` resets every state to `0` again while keeping that mark. At least one friendly marker unit must be standing in the target zone.
- Frame T+1, `2A 24` (target zone location): promotes only the single region at the center of that location to state `5`.
- Running the same two steps on another zone moves the minefield cleanly from zone A to zone B.

### ④ Self-running loop — lay, return, reload, go again
→ Concept card: [Current order](concepts/current-order.md)
A Vulture with a military AI goes into [Script (Computer)](reference.md#dat-orders-156) when idle.
- With the tech unlocked and [Vulture - Spider Mines](reference.md#cunit-c0) left, it keeps issuing [Place Spider Mine](reference.md#dat-orders-132) at walkable spots within ±256 pixels of the field center that are more than ±96 pixels from friendly mines. When enemies blow mines and leave a gap, it fills that spot too.
- When the magazine hits `0`, the military AI orders an [Attack Move](reference.md#dat-orders-14) back to the center of the bound depot region.
- Reloading is done by a trigger. Every frame, if an engineer Vulture with 0 mines is within the depot radius (such as 128 pixels), write `3` to its magazine. Then 156 starts laying again.
- When it dies in combat or is removed, the engine's AI release routine properly returns the military AI slot to the [free list](concepts/unit-lists.md).

## Caveats
- **The tail buffer, the `PB3F` header and the tech tables are shared by all players.** Restore the 4 header bytes right after the call in the same flow, and call every function outside local branches on every client in the same frame. The [AIScript pointer](reference.md#eud-68c104) value can differ between clients, so use it only for offset math and `0` checks.
- **Do not register if the owner has a real Dark Templar.** `26 24` attaches a military AI to all of the owner's regular Dark Templar (`61`) and hero Dark Templar (`74`). Refuse registration if even one exists. Player numbers 8 and up (P9–P12) cause a fatal error in the AI script interpreter, so block them at the entry point.
- **`5C` counts Map Revealers as markers too.** It stamps regions where any unit of the running player stands, revealers included. To keep a zone without markers inactive, put the revealer in a neighboring region so the target region stays empty.
- **An empty magazine inside the depot gets no return order.** If the Vulture is already inside the depot region, it stops in place and sits in an idle order (2, 3, 156 and so on) instead of 14. The reload check must refill any 0-mine Vulture within the radius regardless of its order (except 132 while laying), or it stays stuck.
