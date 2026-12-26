# Multiple Computer Factions Hidden from the Lobby

## What the video shows
- `[J]`: six computer factions that were invisible in the lobby each run a small base at the same time, each with its own color and race. No town halls or workers appear on their own.
- `[K]`: a trigger ordering Force 1 moves only the human units, and the hidden factions do not react. A trigger ordering Foes moves every hidden faction at once.
- `[L]`: switching team colors with `Shift+Tab` changes the hidden factions' colors without trouble.

## Concepts
```
 Map file (CHK)              Loader at game start                 In game
 OWNR[c] = 05 (computer) ──▶ passes the active-slot check
 SIDE[c] = 0/1/2 (fixed) ──▶ no automatic town hall or workers
 FORC[c] = FF            ──▶ FF + 1 = 00 (8-bit wrap) ──▶ Player's Force 0, team 0
                                                              │
 ② Lobby    ── draws only Force 1–4 rows → force 0 shows no row at all ◀──┤
 ③ Triggers ── Force1–4 targets skip it; Foes, AllPlayers and P2–P8 catch it ◀──┤
 ④ Team color ── players use alliances (foe/ally), observers/replays get color 7 ◀─┘
```

### ① 8-bit wrap — FORC `0xFF` becomes force 0
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)
The CHK FORC loader copies the force numbers in the first 8 bytes with no range check and adds 1 to each byte to build the internal 1-based force number ([Player's Force](reference.md#game-e4c0)). In that 8-bit addition, `0xFF` wraps to `0x00`.
- For each computer slot `c` to hide, write `OWNR = 0x05` (computer), a fixed race in `SIDE` (`0` Zerg, `1` Terran, `2` Protoss) and `FORC = 0xFF`.
- `OWNR = 0x05` passes the active-slot check, so the team number in the player table ([Force](reference.md#player-0a)) also gets `0`.
- There are no in-game memory writes and no global data changes. Only bytes in the map file change.

### ② Why they vanish from the lobby — only Force 1–4 rows are drawn
The lobby screen draws rows only for slots in Forces 1–4 (team 1–4). A computer slot with team 0 never appears on screen.
- Hiding slots with `OWNR = 0x01` underflowed the lobby's player count with two or more, so only one could be used. This uses normal computer slots (`0x05`) and only folds the force number to 0, so that problem does not arise.
- The UMS start check only requires at least one human and at least two active slots in total. Both solo rooms and multi-player rooms open as usual. It scales to 2 humans + 6 hidden AIs, or 1 human + 7 hidden AIs.

### ③ Alliances and trigger targets — Force 1 misses them, Foes catches them
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
Standard UMS alliance setup first binds computer slots to each other as allied victory (`2`) and leaves them enemies (`0`) of humans. The Force 1–4 pass that follows skips force 0. So the CHK force checkboxes (shared vision and the rest) do not apply to hidden AIs. To make hidden AIs fight each other (FFA) or ally with humans, call the standard `SetAllianceStatus` at start. The result shows in [Player Alliances](reference.md#game-e544).
- At game start, find hidden slots by [Player Type](reference.md#player-08) `1` (computer) and Player's Force `0`. The same code runs for 2 humans + 6 AIs and 1 human + 7 AIs.
- A trigger's `Force1`–`Force4` targets pick only slots whose Player's Force matches 1–4, so hidden AIs are never caught. `Foes` walks every active slot that is an enemy of the current player, so it handles all hidden AIs at once. `AllPlayers` and individual slots (`P2`–`P8`) work too.

```eps
// Only reads the global Player table (36B × 12) and the global Player's Force table (1B × 8)
function isShadowAiSlot(p) {
    if (p >= 8) return 0;
    if (bread(0x57EEE0 + p * 36 + 8) != 1) return 0;   // Player Type: computer
    if (bread(0x58D5B0 + p) != 0) return 0;            // Player's Force: 0
    if (bread(0x57EEE0 + p * 36 + 10) != 0) return 0;  // Force (team number): 0
    if (bread(0x57EEE0 + p * 36 + 9) > 2) return 0;    // Race: fixed race
    return 1;
}
// From P1: Force1 moves only humans, Foes moves every hidden AI
setcurpl(P1);
Order("(any unit)", Force1, "Anywhere", Move, dstLoc);
Order("(any unit)", Foes, "Anywhere", Move, dstLoc);
```

### ④ Team color, observers and scoreboard — force 0 reads safely too
On a player's screen, `Shift+Tab` colors follow alliances using three colors for self, ally and foe, so hidden AIs show in the foe color (or the ally color when allied). In observer and replay views, the team color lookup subtracts 1 from the team number and, if the result is negative, falls back to the last slot `7` of the 8-entry color table. Team 0 gives `0 − 1 = −1` and safely gets color 7. The observer view (`Tab`) and the UMS scoreboard also handle team 0 without reading out of range.

## Caveats
- **Open the room in UMS mode only.** In Team Melee, team 0 reads out of range in the 1-based team-name string array and the game crashes. In Top vs Bottom, computers with team 0 are left out of the team count and the game refuses to start.
- **Use only `0xFF` as the FORC of a hidden slot.** Do not use `4`–`254`. Of those, `8`–`254` read outside the 8-entry team color table.
- **Fix the race.** Hidden AIs use SIDE `0`–`2` only, and human slots must not be `5` (user select) either. `5` automatically creates one town hall and four workers even in UMS.
- **Keep at least one human slot (`OWNR = 0x06`) in Forces 1–4 (FORC `0`–`3`).** That keeps the lobby and start conditions normal.
- **On Brood War UMS versions (VER `205`/`206`), use only `OWNR = 0x05` and do not mix in `0x01`.**
