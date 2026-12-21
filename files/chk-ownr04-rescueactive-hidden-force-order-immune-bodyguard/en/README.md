# Hidden Escort Force Missing from the Lobby

## What the video shows
The lobby shows only the human slot in Force 1 and the computer slot in Force 4; hidden P3 to P5 have no rows at all. Acts are picked with `[J]`, `[K]` and `[L]`.

- Act 1: two P1 Marines on top and two hidden P3 Marines below lose hit points together from a `Force1` hit point trigger. On the following `Force1` move trigger, only the P1 Marines walk east and the P3 Marines stay put (`P1 Move 100px`, `P3 Move 0px`).
- Act 2: the top Marine follows an allied hidden P3 Zealot and hugs it (center distance `20px`). The bottom Marine follows a normal computer ally P6 Zealot and stops well short (`84px`).
- Act 3: three hidden P4 Hydralisks and three hidden P5 Zealots fight each other with no orders, and the Hydralisks are wiped out. No one's units get rescued.

## Concepts
```
 Change only slot bytes in the map file (CHK)
   OWNR = 0x04 · SIDE = fixed race · FORC = real force number
        │ game start
        ▼
 ① Hidden slot       ── zero lobby rows, no town hall auto-spawn, force number kept
        │
        ├─▶ ② Force trigger split ── takes Force1 hit point triggers, skipped by Order triggers
        │
        └─▶ ③ allied: follows to within 1 pixel · not allied: fights at once
```

### ① Hidden slot — invisible in the lobby, in a real force in game
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

In a UMS map's CHK (VER `205` or `206`), set the hidden slot's OWNR to `0x04` (RescueActive), SIDE to a fixed race and FORC to a real force number (`0` to `3`). No runtime memory writes or global data changes are involved.
- At map load, `0x04` passes the active-slot check and keeps the force 1 to 4 written in FORC, so [Player's Force](reference.md#game-e4c0) holds the real force number.
- The lobby force list draws only human and computer slots, so this slot shows no row. Room sync passes the 12-byte owner array through unchanged, so [Player Type](reference.md#player-08) in the player table stays `4` once the game starts.
- This type skips the town hall and worker auto-spawn, and the end-of-game check and scoreboard skip the slot too.
- The demo sets P1 and P2 to human (`0x06`), P3 to P5 to `0x04` and P6 to computer (`0x05`). Only P3 shares Force 1 with the humans; P4 to P6 go to Forces 2 to 4.

In game, reading [Player Type](reference.md#player-08), [Race](reference.md#player-09) and [Force](reference.md#player-0a) from the player table and [Player's Force](reference.md#game-e4c0) is enough to confirm the hidden slot is alive.

```eps
function isRescueActiveSlot(p) {
    if (p >= 8) return 0;
    if (readPlayerType(p) != PTYPE_RESCUE_ACTIVE) return 0; // Player Type == 4
    if (readPlayerRace(p) > RACE_PROTOSS) return 0;         // fixed race 0-2
    const f = readForceSlot(p);                              // Player's Force
    if (f < 1 || f > 4) return 0;
    if (readPlayerTeam(p) != f) return 0;                    // matches Force in the player table
    return 1;
}
```

### ② Force trigger split — shares hit point changes, ignores move orders
A trigger aimed at `Force1` walks every slot whose [Player's Force](reference.md#game-e4c0) is 1. So normal triggers like `ModifyUnitHitPoints` apply to both the Force 1 humans and hidden P3.
- The code that runs `Order` triggers, however, skips slots whose owner type is `4`. Even with the same `Force1` target, only human units move; units of the `0x04` slot stay where they are.
- That makes it a fixed outpost or guard force sharing a force with the humans. It receives force-wide effects like hit point changes but never gets dragged away by move orders.

```eps
// Same Force1 target, stock triggers as-is
ModifyUnitHitPoints(All, uid, Force1, arenaLoc, 40); // both P1 and hidden P3 go to 40%
Order(uid, Force1, arenaLoc, Move, dstLoc);          // only P1 moves; P3 stays
```

### ③ Follow and FFA — hugs to 1 pixel when allied, fights at once otherwise
→ Concept card: [Current order](concepts/current-order.md)

Unlike `0x03` (RescuePassive) for manual rescue, `0x04` takes the same initialization path as a human. Allies walking up to it or right-clicking it never transfer ownership.
- It starts out hostile to everyone. In the start trigger, ally only the slots meant as escorts with the humans, both ways, using stock `SetAllianceStatus`. In [Player Alliances](reference.md#game-e544), `0` is enemy and `1` or more is allied.
- Right-clicking an allied hidden unit with a player unit gives the [Follow](reference.md#dat-orders-49) order. Follow handles a target whose owner type is `4` separately: it skips the 96-pixel stop distance check used for normal allies and closes to 1 pixel between collision boxes. The `20px` center distance in the video is that 1-pixel gap between the Marine and Zealot boxes.
- Hidden slots in different forces that are not allied start as enemies, so they fight as soon as they are in range, with no orders needed.

## Caveats
- **Place at least one computer slot as well.** The lobby start check counts only human and computer slots, needs 2 or more, and does not count `0x04`. With only `0x04` slots and no computer (`0x05`) slot, the game cannot be started alone.
- **Write SIDE as a fixed race: Zerg (`0`), Terran (`1`) or Protoss (`2`).** A user-selectable race does not stop the town hall and worker auto-spawn.
- **Follow escort only works for allied slots.** `0x04` starts hostile, so set mutual alliances with stock `SetAllianceStatus` in the start trigger. Leave the FFA slots alone.
- **The slot values must survive to the end of the map build.** Put the OWNR, SIDE and FORC patch in a stage before the main script so no other stage writes the original values back.
