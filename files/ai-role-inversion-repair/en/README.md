# SCVs That Chase and Repair a Flying Battlecruiser

## What the video shows
A Battlecruiser at 40% health flies beside a computer Terran base. The on-screen text is the Battlecruiser's health and how many SCVs are repairing it right now.

- A Battlecruiser handed over normally gets no SCVs at all. The one handed over with its role flipped gets all five SCVs following it, welding the moving ship back to 100%.
- In the `[K]` scene, the SCVs on the left mine minerals while the two guard SCVs on the right do not mine even right next to minerals. Lured away by a High Templar and then left alone, they walk back to their posts.
- When one guard SCV is killed, the Command Center trains a new SCV, and the new SCV walks to the dead one's post.

## Concepts
```
 ① Clean town     ── open a town with no auto-production on the receiving computer first
        │
        ▼ one GiveUnits (tables flipped and restored inside the same trigger)
 ② AI routing     ── Computer AI Unit Type 0x02 on  → town AI (worker list / building list)
        │                                    off → guard AI (remembers its post)
        ├──────────────────────────────┐
        ▼                              ▼
 ③ Battlecruiser as a town building ④ SCV as a guard
    idle SCVs walk the building list    does not mine, walks back to its post,
    and order repair at any distance    and the Command Center retrains it on death
        │                              │
        └──────────────┬───────────────┘
                       ▼
 ⑤ Safe removal   ── briefly set the bits so the unlink path does not misread the AI as a town
```

### ① Clean town — opens only a town on the receiving computer
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

The giving side is a human slot ([Player Type](reference.md#player-08) `2`) and the receiving side is a computer slot (`1`). The receiving computer needs a town for the worker and building lists to exist.
- Write just two bytes, `0x03` (start_town) and `0x24` (stop), into the tail of the buffer [AIScript pointer](reference.md#eud-68c104) points to, borrow the `PB3F` name to run it with `RunAIScriptAt`, and restore the start position right away.
- No stock script runs, so the computer does not train workers or troops on its own.

### ② AI routing — flips the tables for one handover only
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

When `GiveUnits` hands a unit to a computer, the engine detaches its old AI and attaches a new one. While attaching, it checks bit `0x02` of [Units.dat - Computer AI Unit Type](reference.md#eud-660178).
- If set, it goes to the town AI. Units with the worker bit (`0x08`) in [Units.dat - Advanced Flags](reference.md#eud-664080) join the worker list; units with the building bit (`0x01`) join the building list.
- If clear, it joins the guard AI list, which remembers the current position as its post.
- Once attached, the AI stays even after the tables are restored. So flip the bits right before `GiveUnits` and restore them right after.
- The Battlecruiser is handed over with `0x02` and the building bit on; the SCV with `0x02` off.

```eps
// Put a human donor's Battlecruiser into the computer town's building list
const origAi = bread(UNIT_AI_FLAGS + uid);          // Computer AI Unit Type
const origSa = dwread(UNIT_SA_FLAGS + uid * 4);     // Advanced Flags
setUnitBox(loc, u, 16);
bwrite(UNIT_AI_FLAGS + uid, origAi | 0x02);         // route to town AI
dwwrite(UNIT_SA_FLAGS + uid * 4, origSa | 0x01);    // into the building list
GiveUnits(1, uid, donorPl, loc, targetPl);
dwwrite(UNIT_SA_FLAGS + uid * 4, origSa);           // restore on the next line
bwrite(UNIT_AI_FLAGS + uid, origAi);
```

### ③ Repairing a flying Battlecruiser — idle SCVs walk the building list
An idle computer worker walks the town's building list and only checks that [Connected Unit](reference.md#cunit-80) is `0`, that the spot is safe, that the building is complete and that it is damaged. It never rechecks the building bit and orders [Repair Unit (SCV)](reference.md#dat-orders-34) at any distance. So it follows the Battlecruiser to the edge of the map.
- When the target's can-move bit ([Status Flags](reference.md#cunit-dc) `0x20000`) is set, an AI SCV keeps repairing only if the target's order target is that SCV. This bit is always set even on a stationary Battlecruiser, so clear it once. If the unit moves far away or dies with the bit cleared, a value that pushes other flyers away stays at its original spot.
- [Connected Unit](reference.md#cunit-80) is the lock that allows only one repairer. While health is not full, set it to `0` so every idle SCV latches on at once.
- The Battlecruiser flies with [Movement State](reference.md#cunit-97) at `7` (direct air movement) and the target written to [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18) and [Next Target Waypoint X](reference.md#cunit-1c).
- Welding range is 5 pixels, so lower [Flingy Top Speed](reference.md#cunit-34) to around `180` to fly slower than an SCV.

```eps
function keepAirRepairable(u, maxHpFixed) {
    if (isAliveUnit(u) == 0) return;
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFDFFFF); // clear the can-move bit
    if (dwread(u + 0x08) < maxHpFixed) {
        dwwrite(u + 0x80, 0);                         // release the repair lock
    }
}
```

### ④ Guard SCV — does not mine, walks back, gets retrained
→ Concept card: [Build queue](concepts/build-queue.md)

An SCV with a guard AI is not on the worker AI, so it never goes mining even next to minerals. When idle away from its post, it returns with [Return To Base (Computer)](reference.md#dat-orders-163).
- Kill it with the worker bit briefly cleared and the guard slot is marked dead; on the next AI tick the Command Center trains a new SCV.
- If the worker bit is clear on the tick training finishes, the new SCV attaches to the dead guard slot instead of the worker list and walks to the original post. Clear the bit when the Command Center's [Unit beingBuilt](reference.md#cunit-ec) becomes non-zero, and restore it when it returns to `0`.
- To remove a living guard SCV without a retrain, set the hallucination bit ([Status Flags](reference.md#cunit-dc) `0x40000000`) so it is reclaimed on the next AI cycle, then remove it.

### ⑤ Safe removal — the unlink path does not check the AI type
The path that detaches an AI never checks what kind of AI it really is. It looks only at the building and worker bits of [Units.dat - Advanced Flags](reference.md#eud-664080) and reads one field inside the AI as a town address. In a guard AI that field holds the post's Y coordinate.
- Keep the giving side a human slot with no AI. With nothing to detach, nothing is misread.
- To remove the Battlecruiser placed in the building list, briefly set the building bit, call `RemoveUnitAt`, then restore it.
- To kill or remove a guard SCV, briefly clear the worker bit, call `KillUnitAt` or `RemoveUnitAt`, then restore it.

## Caveats
- **Both tables are shared by all players.** [Units.dat - Computer AI Unit Type](reference.md#eud-660178) and [Units.dat - Advanced Flags](reference.md#eud-664080) are restored right after each handover, removal or kill, but while waiting for a replacement SCV to finish training, every player's SCVs have the worker bit (`0x08`) cleared.
- **Never attach a guard AI to a building.** The moment it is hit, the guard AI field is read as a town address and the game crashes.
- **A guard SCV dying with the worker bit set crashes the game.** Being hit is fine, but the moment it dies in combat the unlink path misreads the town. In a real map, reclaim it before it dies, protect it with invincibility, or manage the worker bit.
- **Repair costs resources.** The computer slot needs enough minerals and gas. To keep the demo short, it briefly changes [Units.dat - Build Time](reference.md#eud-660428) for the Battlecruiser and SCV and [Units.dat - Supply Provided](reference.md#eud-6646c8) for the Command Center, and restores them at the end.
