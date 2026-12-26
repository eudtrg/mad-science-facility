# A Defense Beacon That Sends Allied Computer Squads

## What the video shows
Human P1 moves no units and only lights beacons. Allied computer P2's Marine squad waits at its base.

- Act 1: with a beacon lit over the western outpost but no enemies, the squad waits at base and the Barracks trains no extra Marines. When Zerglings enter the beacon area, the squad sorties on its own and drives them off.
- Act 2 (`[K]`): the western area is cleared and a beacon is lit in the east on the next frame; the squad still standing in the west crosses straight east and stops the Zerglings.
- Act 3 (`[L]`): each press moves the beacon between west and east, and the squad heads that way each time.

## Concepts
```
 AI script tail routines (run under the borrowed PB3F name)
   Ally init     38 22 00 03 1B 13 01 00 00 17 06 00 00 24   ← once, as the allied computer
   Beacon        2A 6E 24                                     ← as the human
   Reset         2F 24                                        ← as both ally and human
        │
        ▼
 ① Borrowed-name run ── human slots pass for PB3F · start position restored at once
 ② Lighting a beacon ── value_area: region on for the human → help_iftrouble: spread to allied computers
 ③ Sortie            ── enemy in an allied region → defense state (priority 100) → guards sent on attack-move
 ④ Minimum defense 0 ── keeps the Barracks from training for an empty beacon
 ⑤ Moving the beacon ── reset on frame T · new beacon on T+1
```

### ① Borrowed-name run — human slots run AI scripts too
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

Five routines (ally init, beacon, beacon refresh, reset, minimum defense) sit in the tail of the buffer [AIScript pointer](reference.md#eud-68c104) points to, and `RunAIScriptAt` is called with the `PB3F` start position briefly pointed at the tail.
- `RunAIScriptAt` lets whitelisted names, including `PB3F`, through before checking whether the slot is a computer. A human slot runs the script without changing its slot type or creating an AI town.
- Ally init runs once as the allied computer. In order it sets campaign mode (`start_campaign`), minimum defense 0, a town centered on the base location (`start_town`), and a Marine defense setup (build 1, use 6).

### ② Lighting a beacon — turns on the human's region and hands it to allies
- `value_area` (`0x2A`) turns on the region containing the location's center in the running player's region defense table.
- `help_iftrouble` (`0x6E`) then scans every region and, wherever the running player's side is on and a mutually allied computer's side is off, switches it to that computer's allied defense state.
- Region defense tables are allocated at game start for all of P1–P8, human slots included. So running it in a human's name still spreads.

```eps
function writeBeacon() {                 // value_area + help_iftrouble + stop
    bwrite(aiBase + offBeacon + 0, 0x2A);
    bwrite(aiBase + offBeacon + 1, 0x6E);
    bwrite(aiBase + offBeacon + 2, 0x24);
}

function deployBeacon(humanPlayer, loc) {
    if (humanPlayer >= 8) return 0;
    if (ready == 0 && initBeaconRuntime() == 0) return 0;
    writeBeacon();
    return launchTailAt(humanPlayer, offBeacon, loc);  // point PB3F at the tail, run, restore
}
```

### ③ Sortie — when enemies enter an allied region
The allied computer counts enemy units per region about every 60 frames. When a hostile target shows up in an allied defense region, that region rises to defense state (priority 100).
- Guards matching the defense use list (`defenseuse_gg`) and troops held by lower-priority regions are pulled out and sent on attack-move.
- Pulling guards is allowed only in campaign mode, which is why ally init includes `start_campaign`.
- The region defense update only runs while [Elapsed Time](reference.md#game-e608) is 10 or more, so init raises elapsed time to 10.

### ④ Minimum defense 0 — no production for an empty beacon
At map start every player's minimum defense is 100. In campaign mode, when a region goes from off to on, the minimum defense goes into that region's required defense. Large allied defense regions (16 tiles or more) skip pulling troops and go straight to defense production (`defensebuild_gg`).
- So with minimum defense 100, the Barracks trains Marines even for an empty beacon with no enemies.
- `start_town` also writes the minimum defense to the main town, so place `22 00` (minimum defense 0) before town creation.
- To have the ally pre-build troops at an empty beacon, run the `22 value 24` routine as the ally and light the beacon on the next frame.

### ⑤ Moving the beacon — reset and new beacon on separate frames
`clear_combatdata` (`0x2F`) turns off the defense state of regions whose centers lie inside the location rectangle. `help_iftrouble` re-spreads every region still on for the running player, so clear the old area on both the ally's and the human's side.
- New AI threads are inserted at the front of the wait list, so the last one requested runs first. Requesting the reset and the new beacon in the same frame reverses their order, so reset on frame T and light the new beacon on T+1.
- In campaign mode, once every enemy is dead in a region with no allied buildings or workers, that region drops to priority 10 and the ally's beacon turns off, and the squad does not go home but waits there as an idle reserve. A region that turned off will not return to defense state just because enemies enter again, so rerun `6E 24` (refresh) as the human to stop the next attack on the same spot. When enemies enter another beacon, the priority-100 region pulls that reserve right away, so the squad that fought in the west crosses 544 pixels straight to the east.
- Even mid-defense, if the troops that have arrived in the region fall short of the required strength, the ally's beacon can turn off or switch to a gather phase. Keep allied base buildings in a region not adjacent to the outpost, or periodically rerun the `6E 24` (refresh) routine as the human to reconnect only the allied sides that dropped.

```eps
function clearBeacon(allyPlayer, humanPlayer, loc) {
    if (allyPlayer >= 8 || humanPlayer >= 8) return 0;
    if (ready == 0 && initBeaconRuntime() == 0) return 0;
    writeClear();                                 // clear_combatdata + stop
    launchTailAt(allyPlayer, offClear, loc);      // clear the ally's side
    launchTailAt(humanPlayer, offClear, loc);     // clear the human's side
    return 1;                                     // light the new beacon next frame
}
```

## Caveats
- **Use only player numbers below 8.** The AI script interpreter ends the game with a fatal error for P9–P12. Run ally init only on computer slots ([Player Type](reference.md#player-08) `1`); running `start_town` on a human slot gives that player an AI town.
- **Global values are shared.** The tail routines, the 4-byte `PB3F` header and [Elapsed Time](reference.md#game-e608) are shared by all players. The header is restored right after each call, the stock script body is never touched, and the engine reloads the whole buffer when the map ends. Raising elapsed time to 10 means triggers using elapsed-time conditions right after the start also see that advanced value. Routine bodies are read at the very start of the next frame, so calling minimum defense twice with different values in one frame applies only the last.
- **Players must be mutual allies, and beacons work per region.** One-sided alliances are ignored, and if several computers are mutual allies, all of them receive the same beacon. A beacon lights the one region containing the location's center. Flat ground is usually a grid of about 9 × 8 tiles, but shapes vary with terrain, so size reset rectangles to contain only the centers of the regions to clear.
- **Allies replace dead guards by producing more.** The sortie force is set by the unit types and counts in `defenseuse_gg`. The demo sets the ally's minerals to 0 when Act 1 combat starts, and when it replenishes Marines it creates them at the original spawn point so they attach to the existing guard slots.
- **Every client calls these on the same frame.** They touch the shared AI thread slots and region defense tables, so call them outside branches that check the local human player. The pointer value can differ per client, so use it only for address math and zero checks. → [Local branches and multiplayer sync](concepts/local-vs-sync.md)
