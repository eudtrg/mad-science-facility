# Zerg Ambush Squads That Burrow at Chokepoints

## What the video shows
- `[J]` A squad of Zerglings, Hydralisks, Infested Terrans and Lurkers reaches the chokepoint and burrows on its own, while an unregistered Zergling just stands there. When enemies approach, the Zerglings and Hydralisks pop out and pounce, the Infested Terrans burst up and run in to explode, and the Lurkers fire spines while staying hidden. When it is over, the survivors burrow again.
- `[K]` They ambush the second enemy wave the same way, stop chasing enemies that flee, and return to the original chokepoint to hide.
- `[L]` Two Lurkers unburrow, move to a new chokepoint to the east, and burrow again.

## Concepts
```
 ① One-tick disguise bind ── frame T   : turn an unburrowed Zerg into a Dark Templar, queue 26 24 ("PB3F" tail)
        │                    frame T+1 : the AI step attaches a military AI + chokepoint region → trigger restores the type
        ▼
 ② Burrow on arrival      ── burrow check while idle in 156 → 116
        ▼
 ③ Underground strike     ── 360° search in 117 → attack order queued → 118 jumps to the front when popped
        │                     Infested Terran rushes out with 134 and explodes · Lurker stays hidden with 11
        ▼
 ④ Return and reburrow    ── fight over → 156 → back to the chokepoint with 14 → 116 again
```

### ① One-tick disguise bind — binds to a chokepoint by posing as a Dark Templar
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md) · [Temporary unit type swap](concepts/type-swap.md)
Write `26 24` (move_dt + stop) into the tail of the [AIScript pointer](reference.md#eud-68c104) buffer, briefly point the `PB3F` start position at the tail, call `RunAIScriptAt`, and restore it in the same tick. Even in a human slot whose [Player Type](reference.md#player-08) is `2`, it runs in the next frame's AI step without a town. `26` only attaches a military AI to Dark Templar, so the type stays changed for one frame.
- Frame T: make an unburrowed Zerg (Zergling `37`, Hydralisk `38`, Infested Terran `50`, Lurker `103`) invincible, pin [Main Order Timer](reference.md#cunit-54), [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56) at `15`, change [Unit Type](reference.md#cunit-64) to Dark Templar (`61`), and queue `26 24` at the ambush chokepoint location. Also unlock the Burrow tech (`11`) in [SC Technologies Available (0-23)](reference.md#game-dd34) and [SC Technologies Researched (0-23)](reference.md#game-de54).
- AI step at the start of frame T+1: the engine attaches a military AI, binds the chokepoint region, and issues [Attack Move (Computer)](reference.md#dat-orders-157).
- Start of the trigger step in frame T+1: restore the original type, remove invincibility, and clear [Shield Points](reference.md#cunit-60) to `0`. From then on the engine handles burrowing, striking and reburrowing, so the trigger has nothing to do each frame.

```eps
// Frame T: turn an unburrowed Zerg (address u) into a Dark Templar for 1 tick and queue 26 24 at the chokepoint
function beginBindAmbushUnit(u, ambushLoc) {
    if (isAmbushZergUid(wread(u + 0x64)) == 0) return 0;   // only 37, 38, 50, 103
    if (isGroundUnburrowed(u) == 0) return 0;              // refuse if burrowed
    var owner = bread(u + 0x4C);
    if (owner >= 8 || hasRealDtOrZeratul(owner) != 0) return 0;
    unlockBurrowTech(owner);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | ST_INVINCIBLE);
    bwrite(u + 0x54, 15); bwrite(u + 0x55, 15); bwrite(u + 0x56, 15);
    wwrite(u + 0x64, UID_DT);                              // Unit Type: 61
    return launchMoveDtAt(owner, ambushLoc);
}
// Start of the trigger step in frame T+1: back to the original type
function finishBindAmbushUnit(u, origUid) {
    wwrite(u + 0x64, origUid);
    dwwrite(u + 0xDC, dwread(u + 0xDC) & ST_CLEAR_INVINCIBLE);
    dwwrite(u + 0x60, 0);                                  // clear leftover shields
    bwrite(u + 0x54, 0);
    return 1;
}
```

### ② Burrow on arrival — an idle check that does not ask the player type
On reaching the chokepoint region the unit enters [Script (Computer)](reference.md#dat-orders-156). The idle burrow check does not look at [Player Type](reference.md#player-08), only at the Burrow tech, so [Burrow](reference.md#dat-orders-116) goes out automatically.

### ③ Underground strike — the queue pop inserts the unburrow
→ Concept card: [Current order](concepts/current-order.md)
Once burrowed, Zerglings, Hydralisks and Infested Terrans sit in [Idle (Burrowed)](reference.md#dat-orders-117) and periodically search 360° for enemies from underground.
- When an enemy comes into sight, the engine queues each unit's attack order: [Attack Unit (Normal)](reference.md#dat-orders-10) for Zerglings and Hydralisks, [Attack Unit (Infested Terran)](reference.md#dat-orders-134) for Infested Terrans.
- The routine that pops queued orders sees the burrowed state and inserts [Unburrow](reference.md#dat-orders-118) at the front. So they attack the moment they surface, and Infested Terrans pop out like buried mines and run in to explode.
- Lurkers move to 156 after burrowing while keeping the burrowed bit (`0x10`). Against enemies within weapon range (6 tiles, 192 pixels) they get [Attack In Range](reference.md#dat-orders-11) and fire spines without unburrowing.

### ④ Return and reburrow — back to the chokepoint to hide again
- When every enemy is dead or has fled and the attack order ends, the unit returns to 156, and the military AI issues an [Attack Move](reference.md#dat-orders-14) back to the center of the bound region. On arrival, ② burrows it again.
- If you turn an already burrowed unit into a Dark Templar and run `26 24`, the engine pops 118 in the next frame's AI step before the type is restored, which can corrupt the sprite and selection circle.
- So to move the chokepoint, first unburrow with a normal move command; in the frame you confirm it is above ground, tidy a move order ([Ignore (Normal)](reference.md#dat-orders-6)) into [Guard (Normal)](reference.md#dat-orders-2), then redo ① with the new location. The old military AI is released safely and the unit binds to the new region, moves there and burrows again.

## Caveats
- **The tail buffer, the `PB3F` header and the Burrow tech tables are shared by all players.** Restore the header in the same tick right after the call, and call every function outside local branches on every client in the same frame. Use the [AIScript pointer](reference.md#eud-68c104) value only for offset math and `0` checks.
- **Leave out Drones and Defilers, and block when real Dark Templar exist.** Drones (`41`) are filtered out by the engine's idle burrow check and their military AI death path is risky. Defilers (`46`) have no weapon and do not fit the strike loop. If the owner has even one regular Dark Templar (`61`) or hero Dark Templar (`74`), it gets bound too, so refuse registration; reject P9–P12 at the entry point.
- **Do not disguise burrowed units.** Reject units with `0x10` on in [Status Flags](reference.md#cunit-dc) or with order 116, 117 or 118. Infested Terran explosions also hurt allies within 60 pixels, so keep them more than 60 pixels from friendly squads.
- **Lurkers unburrow in the sight-edge band.** A Lurker with a military AI searches out to its sight range (8 tiles, 256 pixels). If an enemy stops outside weapon range (6 tiles) but inside the sight edge, 11 turns into 14 and the Lurker unburrows. Within weapon range (6 tiles or less) or beyond the sight edge (9 tiles or more), it stays burrowed.
- **A target vanishing before the unit fully surfaces can knock it out of the loop.** If the target dies instantly or is removed during 118, before the unit is fully above ground, and the queue empties, the engine can send it to [Guard (Player)](reference.md#dat-orders-3). The unit only rejoins the reburrow loop if it fully surfaces before the enemy leaves.
