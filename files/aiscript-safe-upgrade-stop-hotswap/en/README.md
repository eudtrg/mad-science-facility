# Crash-Safe Upgrades and Research for Computer Buildings

## What the video shows
- `[J]`: in computer P2's base, the Engineering Bay starts the Infantry Armor upgrade and the Academy starts Stim Pack research. The Academy is blown up mid-research and the game carries on; when a new Academy goes up, it picks the Stim Pack research back up and finishes it.
- `[K]`: an AI thread that was only idling moves to a new branch; P2's minerals go up by 2,000 and the U-238 Shells upgrade completes.
- The text at the top shows upgrade/research order entry, the mid-research kill, completed upgrades and research, and P2's minerals.

## Concepts
```
 AIScript pointer ──▶ [body … | header "PB3F" start position][free tail]
                                      └── points at the tail for 0 frames ──▶ RunAIScriptAt
 tail A: 38 03 | 07 lv id id prio | 08 id id prio | loop: 02 01 00 | patch: 00 lo hi (→ loop)
 tail B: 38 03 | idle: 02 01 00 | patch: 00 lo hi (→ idle)   branch: 52 | 07 … | …

 ① Writing the order directly ── a building missing from the observer tracker hits end processing and the game crashes
 ② Proper path                ── the AI scheduler registers the building, then runs the upgrade or research
 ③ patch 1 byte ← 24 (stop)       ── slot returned on the next pass; every thread in the same loop is collected
 ④ patch 3 bytes ← 00 lo hi (goto) ── switches to branch without a new slot
```

### ① Why writing the order directly crashes — the observer tracker
→ Concept card: [Current order](concepts/current-order.md)
In Remastered, when an upgrade (order `76`, [Is Performing Upgrade](reference.md#dat-orders-76)) or tech research (order `75`, [Is Researching Technology](reference.md#dat-orders-75)) finishes, the observer UI's tracker looks the building up and cleans it out. Writing `75` or `76` straight into [Main Order ID](reference.md#cunit-4d) from a trigger sends the building into end processing without being registered with the tracker, so it reads a null pointer and the game crashes.

### ② Upgrades and research through the proper path — tail bytecode
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)
In the writable tail of the buffer that [AIScript pointer](reference.md#eud-68c104) points at, write `start_campaign` (`0x38`) → `start_town` (`0x03`) → `upgrade` (`0x07`, level, 2-byte upgrade ID, priority) / `tech` (`0x08`, 2-byte tech ID, priority). Point only `"PB3F"`'s start position at the tail for zero frames and launch with `RunAIScriptAt`. Town commands need a location.
- The engine's AI scheduler (order [Script (Computer)](reference.md#dat-orders-156)) then takes the building through the proper registration path. Neither finishing nor having the building destroyed mid-progress crashes the game.
- If the Academy is destroyed mid-research, the town's request stays, so a new Academy restarts the same research and finishes it.
- In a town with no minerals or workers, the engine raises the worker-refill priority to `150` and starves normal upgrade requests. Always put `start_campaign` first and give a priority of `151` or more (the demo uses `200`–`220`).

```eps
var cur = tailBase;
bwrite(aiBase + cur, 0x38); cur += 1;      // start_campaign: blocks the worker-priority takeover
bwrite(aiBase + cur, 0x03); cur += 1;      // start_town
bwrite(aiBase + cur + 0, 0x07);            // upgrade
bwrite(aiBase + cur + 1, 1);               //   level 1
bwrite(aiBase + cur + 2, 0); bwrite(aiBase + cur + 3, 0);  // Infantry Armor (0)
bwrite(aiBase + cur + 4, 210); cur += 5;   //   priority > 150
bwrite(aiBase + cur + 0, 0x08);            // tech
bwrite(aiBase + cur + 1, 0); bwrite(aiBase + cur + 2, 0);  // Stim Packs (0)
bwrite(aiBase + cur + 3, 200); cur += 4;   //   priority > 150
```

### ③ 1-byte stop — getting a running thread's slot back
Lay out a loop of `wait 1` (`02 01 00`) and `patch: goto loop` (`00 lo hi`) in the tail, and a running AI thread passes the patch point every 2 ticks.
- Overwrite just the first patch byte with `0x24` (`stop`) and the thread's slot goes back to the free list on the next pass, 1–2 ticks later.
- There are only 100 AI thread slots, shared by all players. Threads that end with `stop` never pile up, however many times they are launched.
- Threads running the same loop all end with one 1-byte write. Even leaked threads that have filled all 100 slots can be collected this way, and new runs work again right away.

```eps
function patchStopAt(off) {             // first patch byte → stop
    bwrite(aiBase + off, 0x24);
    return 1;
}
function writeGotoAt(off, dstOff) {     // 3 patch bytes → goto dstOff
    if (dstOff >= 0xFFF0) return 0;     // jump target stays within 16 bits
    bwrite(aiBase + off + 0, 0x00);
    bwrite(aiBase + off + 1, dstOff & 0xFF);
    bwrite(aiBase + off + 2, (dstOff / 256) & 0xFF);
    return 1;
}
```

### ④ 3-byte goto — swapping the branch without a new slot
Overwrite the 3 patch bytes with `00 <offset low> <offset high>` and the running thread moves to the new branch right away, without calling `RunAIScript` again. Not a single extra slot is used. The demo's new branch runs `give_money` (`0x52`) and then the U-238 Shells upgrade (`16`).

## Caveats
- **The tail buffer is shared by all players.** Restore `"PB3F"`'s start position to its original 4 bytes in the same tick, right after `RunAIScriptAt`. To stop or swap per player, give each player its own patch points. Thread slots and their results are sync state, so every client calls it in the same frame.
- **In a mineral-less town, Terran Infantry Weapons (`7`) is silently dropped.** The engine's AI request filter ignores the request type and only compares the ID with the race's worker ID (SCV `7`, Drone `41`), so it gets cut by the mineral-less town's worker cap (`0`). Use another upgrade ID (`0`, `16`, etc.) or place minerals within the town's radius.
- **Three things end the game:** using `call` (`0x40`) and `return` (`0x41`) together (they collide over a single global return slot), `GiveUnits` on a building that is upgrading or researching (observer tracker mismatch), and `RunAIScript` for P9–P12 (player number 8 or above, out of array range).
- **The upgrade and research commands only run in computer slots (P1–P8).** They do not run in human slots.
- **Keep jump targets inside the tail within 16 bits (below `0xFFF0`).**
