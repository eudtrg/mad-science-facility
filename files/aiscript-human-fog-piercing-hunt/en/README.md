# A Hidden-Enemy Sensor Observer and an Auto-Hunting Squad

## What the video shows
- Past the Photon Cannon on the left, the right side is black fog. Each `[J]` press makes the next hidden enemy in the fog the target: a cloaked Dark Templar, a burrowed Lurker, an invincible Wraith and a Marine inside a Dropship.
- A Scanner Sweep lands on the position the sensor Observer marked, and a minimap ping appears. For the Marine in the Dropship, the mark lands where the Marine boarded, not on the Dropship that was moved far away.
- On `[K]`, three idle Marines and two Siege Tanks charge the Zealots out of range all at once. The on-screen AI Control stays `None`, and dragging and right-clicking takes manual control back immediately.

## Concepts
```
 Frame T trigger
   ① write 1F 01 24 to the tail, run it under the "PB3F" name ── runs in human and empty slots too
   ⑤ (sensor only) mask the alliance row ── leave only the target enemy player as an enemy
        │
        ▼ ② start of frame T+1 (before unit updates and triggers)
   ③ Attack command ── each unit looks for the nearest living enemy
        ├─ armed units    ── filter invincible, undetected cloaked and burrowed again, then attack
        └─ unarmed sensor ── no filtering, just a move order to that enemy's position
        │
        ▼ frame T+1 trigger
   ④ sensor's Order Target X/Y = enemy position → restore Guard → restore the alliance row
```

### ① 3-byte attack command — written to the tail, run under the "PB3F" name
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)
Write `1F 01 24` (send_suicide 1, stop) to the tail of the buffer that [AIScript pointer](reference.md#eud-68c104) points at, briefly point the `"PB3F"` entry's start position at the tail, and call `RunAIScript`.
- `RunAIScript` lets allow-listed names, `"PB3F"` among them, through before it checks whether the slot is a computer. So it runs in human, computer and empty slots alike.
- The start position is copied into the new AI thread at the moment of the call, so restoring the 4 header bytes on the very next line does not affect the run.
- The stock header is not 4-byte aligned, so it is read and written 1 or 2 bytes at a time.

```eps
const patchAddr = aiBase + pb3fEntry + 4;   // "PB3F" start position, 4 bytes
bwrite(patchAddr + 0, huntOff & 0xFF);       // briefly point it at the tail (1F 01 24)
bwrite(patchAddr + 1, (huntOff / 256) & 0xFF);
bwrite(patchAddr + 2, (huntOff / 65536) & 0xFF);
bwrite(patchAddr + 3, 0);
setcurpl(player);
RunAIScript("PB3F");                          // start position is copied here
bwrite(patchAddr + 0, pb3fOrig0);             // restore right away, same flow
bwrite(patchAddr + 1, pb3fOrig1);
bwrite(patchAddr + 2, pb3fOrig2);
bwrite(patchAddr + 3, pb3fOrig3);
```

### ② Timing — request in frame T, collect in the T+1 trigger
An AI script requested from a trigger runs at the very start of the next frame, before unit updates and triggers. Mask the alliance row and request in frame T, and by the T+1 trigger the orders have already been issued. Collecting the position, restoring Guard and restoring the alliance row can all finish in that same T+1 trigger.

### ③ Which enemy the attack command picks — it only checks for life
`1F 01` walks the given player's units, skipping buildings, nukes, larvae, hidden allies and units already fighting a valid enemy, and each finds its nearest enemy. The only shared filter on enemy candidates is "is it alive". Fog, cloaking, burrowing, invincibility and riding in a transport are not checked.
- **Armed units**: filter out invincible and undetected cloaked or burrowed enemies once more, then get an attack order ([Attack Unit (Normal)](reference.md#dat-orders-10)). Siege Tanks pass the same target to their turret subunit, and enemies in the fog are targeted as they are.
- **Unarmed units** (Observer, Shuttle, Dropship, Overlord): skip that filter entirely and only get a move order (order `6`, [Ignore (Normal)](reference.md#dat-orders-6)) to the nearest enemy's pixel position. That move target is the detection result.
- **A Marine in a Dropship**: loaded units are hidden but stay in the player's unit list, and their position stays fixed at the boarding point until unloaded. Move only the Dropship far away after boarding, and the sensor marks where the Marine boarded, not the Dropship.

### ④ Collecting the sensor result — the move target is the enemy position
→ Concept card: [Current order](concepts/current-order.md)
Before the request, clear the sensor's [Order Target Unit](reference.md#cunit-5c) to `0`. A leftover hostile target sends it down a shortcut that skips the enemy-player search. In the T+1 trigger, read [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), then set [Main Order ID](reference.md#cunit-4d) back to `2` ([Guard (Normal)](reference.md#dat-orders-2)).

```eps
function finishSensorScan(sensorUnit) {
    lastScanX = wread(sensorUnit + 0x58);   // Order Target X: nearest enemy X
    lastScanY = wread(sensorUnit + 0x5A);   // Order Target Y
    bwrite(sensorUnit + 0x4D, 0x02);        // Main Order ID: back to Guard
    bwrite(sensorUnit + 0x4E, 0);           // Main Order State
    dwwrite(sensorUnit + 0x5C, 0);          // Order Target Unit
    restoreAllyMask();                      // restore the sensor's alliance row
    return 1;
}
```

### ⑤ Two or more enemy players — leave one target through the alliance row
With two or more candidate enemy players, a synced random roll picks one player first, and only that player's nearest unit is considered. A far-away enemy player can be picked even when a closer enemy exists.
- So in the sensor player's row (8 cells) inside the global [Player Alliances](reference.md#game-e544) table, leave only the target as an enemy (`0`) and mask the rest as allies (`1`). The mask lasts only from the request frame to the next frame's trigger, then the backup is restored.
- This comparison reads only the sensor's side of the row, so other players' rows are left alone.

### Human squad auto-hunt
Run the same 3 bytes under a human player and that player's units charge their nearest enemies. Buildings, hidden units and units already fighting a valid enemy, among others, stay out.
- After issuing the orders, the engine clears each unit's AI link to `0`, so human units never get attached to the AI.
- AI auto-siege is an AI-only branch, so it is skipped too. The player's move commands take effect immediately, without a single frame of resistance.

## Caveats
- **Pass only player numbers 0–7.** The AI script interpreter ends the game with a fatal error for player 8 or above (P9–P12). The attack and scan functions filter players of 8 or above, missing or dead sensors and target numbers of 8 or above at the entrance and return `0`. Human and empty slots are safe because AI region tables are set up for all of P1–P8 at game start.
- **Keep only one unarmed sensor in the sensor slot, and put it back after each scan.** `1F 01` orders every unit of that player, so any armed unit in the slot charges too, and an armed sensor filters invincible and undetected enemies and changes the result. The demo puts one Observer in the empty P4 slot and has the enemies set P4 as an ally so the sensor is not attacked. The sensor takes a move order for one frame before returning to Guard, but some movement may carry over, so the demo moves it back home with `MoveUnit` after each scan to keep the next scan's distance reference fixed.
- **Scan at most once per frame per sensor slot.** There is only one alliance-row backup, and a request from another slot restores the earlier row first. Make the next request after collecting; to measure several targets, collect the earlier scan and request the next target's alliance mask in the following frame.
- **Every client calls it in the same frame.** The 3 tail bytes, the 4 `"PB3F"` header bytes and the alliance table are global data shared by all players, and AI thread slots are sync state. Call outside any `getuserplayerid()` branch. The AIScript pointer value is local and can differ between clients, so use it only for offset math and `0` checks. The stock body is never touched, the header is restored right after the call, and the engine restores the whole buffer when the map ends. While the alliance row is masked, only the sensor slot's units judge hostility differently. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **The result only reflects distance.** A unit inside a transport gives its boarding position, and if the target player has no units, the move target is not updated. The demo clears that field before each request so a missing result reads as `(0, 0)`.
