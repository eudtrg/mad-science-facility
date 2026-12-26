# An AI Copilot That Keeps Manual Control

## What the video shows
Units that react are placed in the four corners and enemies attack them all at once. The on-screen text shows whether the copilot is on and counts scans, Storms, cloaks, burrows and unloads.

- Off (`Vanilla Human OFF`), the units in the four corners do nothing when hit.
- On (`[J]`), the Ghost cloaks, a Lurker without Burrow research burrows, and the High Templar casts Storm the moment Hydralisks hit it. A Comsat Station scans next to Marines being hit by a cloaked Dark Templar, and a Dropship hit by a Wraith drops its 4 Marines.
- Even while on, the Marine in the middle can be clicked and moved with a right-click.

## Concepts
```
 ① Player Type  2 (human) ──▶ 1 (computer)   one value · on and off within 1 tick
        │
        ├─ Unchanged ──── mouse selection · right-click · hotkeys · vision   do not read Player Type
        │                 strategic AI loop                                   skipped without an AI town
        │
        ├─ ② Existing ─── hit reactions check only Player Type
        │    units        cloak · burrow · instant caster spells · no return to post
        │
        └─ ③ New units ── non-building units spawned or handed over get a guard AI
                          Comsat auto-scan · emergency unload · auto-siege · ammo production · return to post
```

### ① One slot type — control stays, reactions turn on
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
[Player Type](reference.md#player-08) is one byte per player: `1` is computer, `2` is human. Units.dat is not touched.
- Mouse selection, right-click commands, hotkeys and normal vision updates do not read this value, so direct control keeps working after switching to `1`.
- The per-frame computer strategic AI loop first checks the mark that is set when `RunAIScript` opens an AI town, and skips straight past. Town-level building, production and attack-wave decisions never step in.
- Writing `2` back turns it off within 1 tick. It is sync state shared by all players, so do not write it inside a local branch.

```eps
// Player Type cell in the global player table (from 0x57EEE8, 36 bytes per player)
function enableCyborgCopilot(p) {
    if (p >= 8) return 0;            // P9-P12 are outside the 8-player AI array
    bwrite(0x57EEE8 + p * 36, 1);    // computer: defensive reactions on
    return 1;
}
function disableCyborgCopilot(p) {
    if (p >= 8) return 0;
    bwrite(0x57EEE8 + p * 36, 2);    // human: back to normal within 1 tick
    return 1;
}
```

### ② Existing units — react the moment they are hit
Units that existed before switching have empty AI data ([AI Data](reference.md#cunit-134)). Even so, the hit reaction routine only checks that [Player Type](reference.md#player-08) is `1` and the player number is below 8.
- Ghosts and Wraiths: use [Cloak](reference.md#dat-orders-109) when hit if cloaking is researched and they have energy; hero units cloak without the research.
- Lurkers: [Burrow](reference.md#dat-orders-116) as soon as they are hit, even without Burrow research.
- Ten casters (High Templar, Science Vessel, Battlecruiser, Medic, Queen, Defiler, Corsair, Dark Archon, Ghost, Arbiter): skip the global AI cast cooldown and cast immediately when hit. The High Templar even bypasses the 250 enemy-score threshold, so a hit from a single enemy is enough for [Use Ability (Psionic Storm)](reference.md#dat-orders-142) as long as no allies are nearby.
- With no AI data, they are not dragged back to their post after moving. They can be controlled freely. While this is on, non-hero units that finish a command and go idle again do not fire on approaching enemies on their own and must be ordered to attack.

### ③ New units — a guard AI gets attached
While [Player Type](reference.md#player-08) is `1`, the engine attaches a guard AI to stock non-building combat and transport units that are created, trained or handed over with `GiveUnits`. Only types with bit `0x02` of [Units.dat - Computer AI Unit Type](reference.md#eud-660178) off qualify. In the stock data, buildings, workers, Larvae, Eggs and Overlords have this bit on, so they never get one.
- When such a unit is hit by an undetected cloaked enemy, a completed Comsat Station anywhere on the map fires [Use Ability (Scanner Sweep)](reference.md#dat-orders-139) without a click, and idle detectors move out. The Comsat itself has no guard AI, as in stock.
- Dropships and Shuttles unload every passenger with [Unload Unit (Transport)](reference.md#dat-orders-111) the moment they are hit.
- Idle Siege Tanks auto-[Siege Mode](reference.md#dat-orders-98), Carriers and Reavers produce ammo automatically (spending resources), and Arbiters follow allies. Even with the strategic AI off, guard-AI units do these resource-spending jobs on their own.
- Every reaction uses only each unit's stock orders, so no "rock" (the boulder that appears over a unit when a missing animation is called) shows up.
- They obey manual orders, but once they arrive and go idle they [Return To Base (Computer)](reference.md#dat-orders-163) to where they spawned.

## Caveats
- **Never touch bit `0x02` of [Units.dat - Computer AI Unit Type](reference.md#eud-660178).** If you clear it to attach a guard AI to buildings or workers (to summon Shield Batteries anywhere, say), death and removal (`RemoveUnit`, `KillUnit`, `GiveUnits`) and hit handling misread the spawn position stored in the guard AI as an AI town pointer and crash at once. Remote Shield Battery summoning is impossible without an open AI town.
- **Four trigger actions are skipped while on.** `CenterView`, `Transmission`, `PauseGame` and `UnpauseGame`. Turn it off for 1 tick right before such cutscenes, then back on. The slot also counts as non-human for default leaderboards (when `LeaderboardComputerPlayers` is not set) and in the F10 and diplomacy screens, and it can place buildings on unexplored black fog.
- **New units return to their post.** Create main units that must roam freely while [Player Type](reference.md#player-08) is `2` and keep them as in ②; create only the non-building units meant to protect the Comsat or do emergency unloads while it is `1`, splitting the roles. A `GiveUnits` round trip while it is `2` safely detaches the guard AI.
- **Guard AI slots are not reclaimed on their own.** Without an AI town, the 1,000-slot guard AI list is never cleaned up. When it runs out there is no crash; new units simply stay as in ②.
- **Use P1–P8 only, and have every client write it.** P9–P12 are outside the 8-player AI array and are blocked. [Player Type](reference.md#player-08) is sync state shared by all players.
