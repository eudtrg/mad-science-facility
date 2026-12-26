# Computer Escort Formation That Paces a Slow Boss

## What the video shows
A Blue computer boss Archon, six Vultures and a Science Vessel advance on the Red base to the right. The triggers give no unit a move order.

- With the boss slowed to `420`, Vultures that ran ahead turn back toward the Archon and wait for it (the `Tether` count). The Science Vessel follows the formation even though there are no cloaked enemies (`Detector: ESCORT`).
- Four Siege Tanks stand at the rally line on the left without launching (`Gate: SEALED`).
- Opening the gate with `[K]` (`Gate: OPEN`) sends the tanks out at once, and they hit the Red base together with the Archon, now sped up to `1800` and leading the charge.

## Concepts
```
 ① Open the AI attack force ── open the computer slot and the 10-second threshold, build the attack force from the AI tail buffer
        │                       start_town · start_campaign · attack_add · attack_prepare · stop
        ▼ units join an attack region
 ② Flagship and pace tether ── the slowest ground unit becomes the flagship; escorts more than 128 px ahead wait for it
 ③ Detector auto-escort      ── a detector whose idle order is Patrol (Computer) attaches to the formation right after attack prepare
 ④ One-byte launch gate      ── types with AI type bit 0x01 stop at the rally line; clearing it launches them on the next AI tick
```

### ① Open the AI attack force — wake the computer AI engine
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

The computer AI main loop only runs when that player's [Player Type](reference.md#player-08) is `1` (computer) and the flag set by `start_town` (`0x03`) is on. The step that drafts attack forces only runs once [Elapsed Time](reference.md#game-e608) is 10 seconds or more.
- [Player Type](reference.md#player-08) is a field in the player table, 36 bytes apart per player. Write `1` for the target player (P1–P8), and if elapsed time is below the threshold, jump it straight past, for example to `12`.
- Write bytecode into the tail of the buffer that [AIScript pointer](reference.md#eud-68c104) points to, briefly borrow the start offset of `PB3F` to run it with `RunAIScriptAt`, and restore the original offset in the same flow.
- `start_campaign` (`0x38`) opens the campaign-style flagship selection path, and `attack_prepare` (`0x0D`) opens the detector auto-escort path. The flagship and escorts are added with `attack_add` (`0x0C`, count, 2-byte unit type).

```eps
function launchFormationWave1(player, bossUid, escortUid, escortCnt, x, y) {
    pc = tailBase + 0x00;
    emitB(OP_START_TOWN);                // 0x03
    emitB(OP_START_CAMPAIGN);            // 0x38: flagship selection path
    emitB(OP_ATTACK_CLEAR);              // 0x0B
    emitAttackAdd(1, bossUid);           // 0x0C: one boss
    emitAttackAdd(escortCnt, escortUid); // 0x0C: N escorts
    emitB(OP_ATTACK_PREPARE);            // 0x0D: detector escort path
    emitB(OP_STOP);                      // 0x24
    return runTailScriptAt(player, 0x00, x, y);
}
```

### ② Flagship and pace tether — fast escorts wait for a slow boss
→ Concept card: [Flingy](concepts/flingy.md)

When military units join an attack region, the engine reads every member's [Flingy Top Speed](reference.md#cunit-34) and picks the slowest ground unit as the region's flagship.
- During the advance order [Move (Harass)](reference.md#dat-orders-158), every 18 frames, an escort that is not the flagship and meets all of the conditions below has its movement target [Target Unit](reference.md#cunit-14) switched to the flagship and turns back toward it.
  - The boss's region is open ground (60 tiles or more).
  - It is more than 128 pixels from the boss.
  - It is more than 384 pixels from the center of the target region.
- In the demo the Archon is stock `1280` and the Vultures `1707`. Dropping the Archon to `420` right after the advance starts keeps the Vultures waiting for it.
- Raising the boss above the escorts during the advance (`1800` in the demo) lets the boss lead while staying the flagship. The boss stops to wait when an escort is 256–384 pixels away. The value can be changed at any time during the game.

### ③ Detector auto-escort — one idle order makes it follow the formation
→ Concept card: [Current order](concepts/current-order.md)

Observers and Overlords come stock with [Units.dat - Computer Init Action](reference.md#eud-662ea0) `159` ([Patrol (Computer)](reference.md#dat-orders-159)) and [Units.dat - Computer AI Unit Type](reference.md#eud-660178) `3`. Setting another detector such as the Science Vessel (`9`) to these two values gives it the same escort behavior.
- Even with no cloaked enemies, it locks onto the first active attack region right after attack prepare, and its [Main Order State](reference.md#cunit-4e) becomes `1`.
- It follows within a 352-pixel radius of that region, and when the formation moves on to the next region the engine hands over what it follows.

```eps
function enableAutoEscortDetector(uid) {
    bwrite(UNITS_COMP_IDLE + uid, 159); // Computer Init Action: Patrol (Computer)
    bwrite(UNITS_AI_TYPE + uid, 3);     // Computer AI Unit Type: detector
    return 1;
}
```

### ④ One-byte launch gate — hold an elite wave at the rally line, then release it
Unit types with bit `0x01` set in [Units.dat - Computer AI Unit Type](reference.md#eud-660178) are not counted among the gathered force even after reaching the rally point (state 8), so the force always stays short. It never meets the launch condition and stops at the rally line, and while the bit is set, if more of that type are in other regions or on guard, or a production building exists, the computer pulls in or trains more than the listed count.
- Clearing just that bit switches it to a full attack on the next AI tick, with no new script or order.
- The demo sets the bit on Siege Tanks (`5`) from the start, and after the first wave advances, adds four tanks to an attack force the same way.

```eps
function setWaveGate(uid, sealed) {
    const cur = bread(UNITS_AI_TYPE + uid);
    if (sealed != 0) bwrite(UNITS_AI_TYPE + uid, cur | 0x01); // seal
    else bwrite(UNITS_AI_TYPE + uid, cur & 0xFE);             // release (0x02 untouched)
    return 1;
}
```

## Caveats
- **The tables used are shared by the whole map.** [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Units.dat - Computer AI Unit Type](reference.md#eud-660178), [Elapsed Time](reference.md#game-e608) and the AI tail buffer are shared by every player. A type whose AI type is changed affects the attack tallies of every computer player on the map, so keep a dedicated elite unit type for the gate, or time the release accordingly.
- **Never touch bit `0x02` of the AI type.** Buildings and workers have it set in stock data, so they get no guard AI. Clearing it attaches guard AI without a town, and the game crashes when they die or take hits. The gate only sets and clears bit `0x01`.
- **Units moved by iscript can steal the flagship slot.** For the Archon (stock `1280`) and Vulture (stock `1707`), [Flingy Top Speed](reference.md#cunit-34) sets both their real movement speed and their flagship rank. Units moved by iscript, such as Siege Tanks and Marines, have `1` in Flingy.dat, but at spawn this field is filled with the average speed of their walking animation (`1024`), so mixed into the same region they become the flagship ahead of the Archon. To keep the Archon as flagship, set those units' value to `1707` or more. Their actual movement speed does not change.
- **The formation needs a waypoint region between start and target to set out.** If the computer has no buildings, every region holding its units becomes a start region. There must be at least one empty waypoint region between start and target for the rally region to open.
- **Use the computer AI and `RunAIScriptAt` only for P1–P8.** Filter out player numbers 8 and above before calling. A force held at the rally line can still launch on its own after 180 seconds, the campaign timeout.
