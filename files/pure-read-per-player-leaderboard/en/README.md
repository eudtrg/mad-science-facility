# A Different Leaderboard for Each Player

## What the video shows
P1's window is on the left and P2's on the right. Four neutral buildings (Supply Depot, Bunker, Academy, Armory) are switches, and each player's leaderboard changes with the building they click.

- At first neither window has a leaderboard.
- At the same moment, the left window's top-left shows a mineral ranking (`Minerals`) and the right shows a kill ranking (`Total Kills`).
- Next, the left switches to a custom score (`Custom Score`) and the right to the mineral ranking. Finally only the left hides its leaderboard while the right keeps the mineral ranking.

## Concepts
```
 leaderboard settings (one set for the whole game, written directly by this window)
   type · subtype · goal · title · show computers
        │
        ▼ ranking pass every 16 frames (regardless of triggers)
 ② split by type
   ├─ hide · resources · kills · score · 3 goal types · greed ── read per-player values, sort a display table only
   └─ 4 Control types ── refill the unit-count cache that trigger conditions share   ✗ not used
        │
        ▼ draw every second
 ① type = 0 ? hide : draw the table
```

### ① Automatic refresh — one type field turns it on and off
When a UMS game starts, the engine creates the leaderboard dialog hidden and runs the ranking pass every 16 frames and the table draw on a 1-second UI timer, regardless of triggers. The draw hides the dialog when [Leader Board Type](reference.md#game-e61c) is `0` and otherwise draws the computed table. So changing just the type field makes the table appear or disappear on the next cycle.
- Write the other fields first and the type field last to turn the table on.
- [Leader Board Subtype](reference.md#game-e61e) is what gets ranked: resources `0` (minerals), `1` (gas), `2` (total); units `0..232` (`229` all, `230` men, `231` buildings, `232` factories); score `0..7` (`0` total, `7` custom).
- [Leader Board Goal](reference.md#game-e620) is the reference for goal types and for greed's remaining amount. [Leader Board String Index](reference.md#game-e624) is the title string ID (low 16 bits), and [Leaderboard Has Computer Players](reference.md#game-e618) decides whether computer rows are shown.

```eps
function setLocalLeaderboard(lbType, param, goal, labelStrId, showComputers) {
    if (isSafeLeaderboardType(lbType) == 0) return 0;   // only the 8 types pass
    if (isValidLeaderboardParam(lbType, param) == 0) return 0;
    if (labelStrId > 0xFFFF) return 0;
    if (lbType == LB_HIDE) {
        bwrite(LB_TYPE, 0);
        return 1;
    }
    var show = 0;
    if (showComputers != 0) show = 1;
    dwwrite(LB_SHOW_COMPUTERS, show);
    wwrite(LB_PARAM, param);
    dwwrite(LB_GOAL, goal);
    dwwrite(LB_LABEL_STR, labelStrId);
    bwrite(LB_TYPE, lbType);                            // written last to turn it on
    return 1;
}
```

### ② Eight read-only types — leave out the 4 Control types
The ranking function branches 12 ways on the type value.
- Hide (`0`), resources (`19`), kills (`20`), score (`21`), goal resources (`35`), goal kills (`36`), goal score (`37`) and greed (`40`) read per-player resource, kill and score fields and only sort them into an 8-row display array.
- Control (`17`), Control at Location (`18`), Goal Control (`33`) and Goal Control at Location (`34`) refill the unit-count cache shared by `Bring` and `Command` trigger conditions, and the location variants also run a spatial search. Turned on in one window only, conditions reading that cache can give different results per window.

### ③ A different table per window — outside the sync calculation
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The sync check hashes only units, resources, the shared random number and tile vision; the leaderboard settings and the display sort array are not included. The 8-type ranking path uses neither the shared random number nor game state. So writing inside a branch split by [Local Nation ID](reference.md#eud-512684) or this window's selection ([Current Player Selection](reference.md#eud-6284b8)) changes only that window's leaderboard. The demo judges which switch building is selected in this window from the local selection and picks minerals, kills, custom score or hidden accordingly.

## Caveats
- **Do not mix with the standard leaderboard triggers.** The settings are single game-wide fields, so a standard trigger in the same map overwrites them for every player at once. Different values per window are safe only when no trigger reads these fields as a condition and only the 8 types are used.
- **Do not use the 4 Control types.** Passing `17`, `18`, `33` or `34` makes `setLocalLeaderboard` return `0` without writing any field. Also leave the location field ([Leader Board Condition](reference.md#game-e61d)), which only those 4 types read, untouched.
- **Feed locally chosen values into the leaderboard fields only.** Keep them out of synced variables, units, resources and trigger flow. In the demo, clicking a building only changes the selection and issues no unit order.
- **The change shows up to about 1.7 seconds late.** Direct writes do not schedule an immediate recalculation the way trigger actions do, so they wait for the next 16-frame pass and the 1-second UI timer. Hold each screen for at least 48 frames, or about 96 frames when recording.
- **Write the title and computer rows every time.** A title of `0` or an empty string shows the engine's default title. The engine sets the show-computers field to `1` at game start, so write `0` along with it to rank human players only.
