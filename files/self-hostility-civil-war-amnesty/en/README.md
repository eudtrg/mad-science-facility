# A Civil War Among Your Own Units

## What the video shows
- P1's Marines, Siege Tanks and Photon Cannons shoot each other under green selection circles. The on-screen kill score stays at +0.
- Restoring only the alliance cell to 1 leaves the Marines, tank turrets, Cannons and bunkered Marine that already have targets still firing. Turning the civil war back on and calling the amnesty stops them all at once.
- A pre-opened alliance window overwriting the cell to 1 is simulated three times, and each time it is locked back into civil war.

## Concepts
```
 ① Own alliance cell 0  ── writing 0 only to cell p→p of the alliance table makes p's units see same-owner units as enemies
        │                    ownership is unchanged, so green circles, vision, supply and victory conditions stay
        ▼ during the war
 ② Relock every frame   ── even if a pre-opened alliance window overwrites that row's 12 cells, the next frame sets 0 again
        │
        ▼ when ending it
 ③ Restoring the cell alone does not stop it ── units with a target never recheck alliances and keep firing
        │
        ▼
 ④ One-shot amnesty     ── one SetAllianceStatus(CurrentPlayer, Enemy) walks the unit list and clears targets
```

### ① Own alliance cell 0 — makes same-owner units enemies
[Player Alliances](reference.md#game-e544) is a global 12×12 table with 12 one-byte cells per player. The cell where player p looks at itself is the fixed position `0x58D634 + p*12 + p` inside that table.
- The standard `SetAllianceStatus` action skips writing this cell when the target is the current player itself. So normal triggers cannot make a player hostile to itself; you have to write `0` to this byte directly in memory.
- The moment it is written, all of p's units see the owner's other units as enemies. Besides auto-engaging, hovering over your own unit shows the red cursor and right-click attacks it directly.
- [Player ID](reference.md#cunit-4c) is untouched, so green selection circles, vision, supply and victory conditions stay the same.
- Kill scoring ([Score Kill Total](reference.md#game-2e14)) and the under-attack alert run only when attacker and victim have different owners. Killing your own units adds no score and sounds no alert.
- Auto-acquire excludes a candidate in its first step if it is the unit itself (same unit slot). Normal units and sieged Siege Tanks, which have a 64-pixel minimum range, do not shoot themselves.

```eps
const ALLIANCE_MATRIX = 0x58D634; // start of the global Player Alliances table (12×12, 1 byte per cell)
const PLAYER_TYPE     = 0x57EEE8; // slot type field in the global player info table (36-byte stride)

function isHumanSlot(p) {
    if (p >= 8) return 0;
    if (bread(PLAYER_TYPE + p * 36) != 2) return 0; // 2 = human
    return 1;
}

function enableCivilWar(p) {
    if (isHumanSlot(p) == 0) return 0;
    bwrite(ALLIANCE_MATRIX + p * 12 + p, 0); // only the own cell becomes 0
    return 1;
}
```

### ② Relock every frame — blocks the alliance window
The alliance window (the left button above the minimap) sends the 12 cells as they were when it opened. Confirming a window opened before the war restores the own cell to its value at open, so write `0` to the own cell again every frame while the civil war is on. A window opened during the war cannot form new alliances.

### ③ Restoring the cell alone does not stop it — targets already held
→ Concept card: [Current order](concepts/current-order.md)

Setting the own cell back to `1` does not stop the fighting right away. The attack routine for human players' units does not check the alliance table again while a target is already held in [Order Target Unit](reference.md#cunit-5c). So Marines, Siege Tank turrets, Photon Cannons and Marines in bunkers keep shooting the allies they have locked.

### ④ One-shot amnesty — one alliance trigger clears every target
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

After setting the own cell back to `1`, make p the current player with `setcurpl(p)` and call `SetAllianceStatus(CurrentPlayer, Enemy)` once.
- Inside the action, a `CurrentPlayer` target leaves that branch without writing a single byte of the alliance table. Only the player unit list cleanup and the local screen refresh that follow it run.
- The player unit list links not just normal units but also each [Sub Unit](reference.md#cunit-70), such as Siege Tank turrets, and passengers inside bunkers.
- So every unit running a weapon-target order ([Attack Unit (Normal)](reference.md#dat-orders-10), [Attack In Range](reference.md#dat-orders-11), [Attack (Subunit)](reference.md#dat-orders-22), [Attack (Building)](reference.md#dat-orders-19), [Guard (Bunker)](reference.md#dat-orders-5)) has its target cleared to `0` at once, with no trigger loop.

```eps
function endCivilWarWithAmnesty(p) {
    if (isHumanSlot(p) == 0) return 0;
    bwrite(ALLIANCE_MATRIX + p * 12 + p, 1); // restore the own cell
    const cp = getcurpl();
    setcurpl(p);
    SetAllianceStatus(CurrentPlayer, Enemy); // writes no alliance cell, only runs target cleanup
    setcurpl(cp);
    return 1;
}
```

## Caveats
- **It applies to every unit of that player.** It changes one own cell of the global alliance table, so you cannot put only some units at war. No DAT table is touched.
- **Keep the amnesty call's target as `CurrentPlayer`.** With `CurrentPlayer`, no alliance cell is written whether the second argument is `Enemy` or `AlliedVictory`. Passing another player number can change the alliance cell with that player.
- **Use it only on human slots (P1–P8, slot type `2`).** Computer slots do not exclude their own slot when searching for enemies and wrongly pick their own base and territory as attack targets. Check the slot type with [Player Type](reference.md#player-08).
- **Right-clicking your own units turns into an attack during the war.** Loading into transports and bunkers, SCV repair and Medic healing get intercepted by the attack order, so issue them with the hotkeys `L`, `R` and `H`. In `Shift+Tab` team color mode, your own unit dots on the minimap do not change color.
- **Turret units with a minimum range of 0 can shoot their own hull.** In tank-mode Siege Tanks and Goliaths, turret and hull are separate unit slots, so the turret can target its own hull. The amnesty clears this target too. Units on Hold Position, on the other hand, do not count as running a weapon-target order and are skipped by the amnesty cleanup, so use it while units are idle, attacking, or in turret or bunker orders.
