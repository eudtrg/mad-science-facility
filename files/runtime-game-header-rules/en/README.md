# Bases That Explode All at Once on Defeat

## What the video shows
P2 on the left and P3 on the right have identical outposts (Command Center, Barracks, Siege Tank and 4 Marines, 7 units each). The on-screen text is the number of units left on each side and the current rule state.

- The left side is defeated under the default UMS rule. Its 7 units do not explode; they stay as neutral.
- The right side is defeated after the victory rule is changed to Sudden Death. An elimination notice appears and all 7 units explode at once.
- Next, alliances, cheats and saving are locked (`Allies: OFF  Cheats: OFF  Save: LOCKED`), opened again while switching to the Capture the Flag rule, and finally restored to the original rules.

## Concepts
```
 gGameHeader (global, shared by all players)
   Victory rule   0x59686D ── 0 UMS · 4 Capture the Flag · 5 Sudden Death …
   Allies allowed 0x596874 ── 0 locks alliance and shared-vision changes
   Cheats allowed 0x596876 ── 0 rejects single-player cheat input
   Tournament     0x596877 ── 1 locks saving + alliance changes
        │
        ▼ only the places that read it each time change at once (auto win/lose triggers are built once at map start)
 ① Defeat handling  ── after Defeat(), the cleanup loop checks the victory rule: neutralize / wipe out
 ② Alliance, vision ── the dialog, ally chat and command handler check both bytes through one test
 ③ Saving, cheats   ── the save menu, save command and cheat parser check every time
```

### ① Defeat handling — leave units neutral, or blow them all up
The victory rule cell (`0x59686D`), a fixed field inside the [gGameHeader](reference.md#eud-5967f8) structure, holds a value from `0` to `7`. Auto win/lose triggers such as Melee or Sudden Death are built only once at map start, so changing this value mid-game does not suddenly end the game. Only the path that handles defeat every frame reads the new value right away.
- The engine's UMS test is true only when the victory rule is `0` and both starting units and tournament lock are `0`. Once it is false, the elimination notice that defeat normally skips is shown.
- The defeated-unit cleanup loop hands units to neutral (P12) unless the victory rule is `4` (Capture the Flag) or `5` (Sudden Death). With `4` or `5`, it skips subunits and units already dying, and gives every other unit and building the death order so they explode.
- `4` also turns on flag pickup, return and capture notices. Values `0` to `7` show up immediately in the mission objectives text.

```eps
// Victory rule cell inside the global gGameHeader (allowed 0..7)
function setVictoryRule(mode) {
    if (mode > 7) return 0;
    bwrite(0x59686D, mode); // 4 Capture the Flag, 5 Sudden Death: wipe out after Defeat()
    return 1;
}
```

### ② Alliance and vision lock — one test checks both bytes every time
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
The alliance dialog, ally chat and the command handler all go through the same test for alliances and shared vision. Each time, it checks that the allies-allowed cell (`0x596874`) is `1` and the tournament lock cell (`0x596877`) is `0`.
- The moment allies-allowed is set to `0`, the alliance and shared-vision dialog, ally chat and change commands are all blocked. Setting it back to `1` opens them again.
- Setting the tournament lock to `1` also makes the test false, so alliance changes are locked as well.

### ③ Save and cheat lock — the menu and the command itself are both blocked
- When the tournament lock (`0x596877`) is not `0`, the menu's save button is disabled, and the save dialog and the save command itself return immediately, so saving is blocked.
- For single-player cheats, the chat parser and the cheat command handler check live that the cheats-allowed cell (`0x596876`) is `1`. The moment it is `0`, every cheat input is rejected.
- Record the original values of the four cells at game start and the original rules can be restored at any time.

## Caveats
- **The header is global, so it applies to every player on the map.** With the victory rule at `4` or `5`, the units of every player defeated afterwards explode, and the elimination notice and mission objectives text change too. Defeat processing runs after all triggers of that frame finish, so to wipe out only one player, set it back to `0` on the frame after calling `Defeat()`.
- **Tournament lock changes three things at once.** At `1`, saving is blocked, alliance and shared-vision changes are locked, and the UMS test becomes false so the defeat elimination notice turns on.
- **Cheat blocking is single-player only.** Multiplayer already blocks cheats. Even in single player it does not turn off toggle cheats that are already on, so to prevent cheating, lock it to `0` right after the game starts.
- **Leave the header's other cells alone.** The first 4 bytes (session ID) are a local value that differs per client, so never read or write them. The team count cell right after allies-allowed hits an exception path if written outside its allowed values (`0`, `2`, `3`, `4`).
