# Victory Screens That Appear Per Player

## What the video shows
P1's window is on the left and P2's on the right. A runner (Vulture) steps on the three pads at the bottom in turn.

- Stepping on pad 1 puts P2 into a brief soft defeat. The Marines and the slot stay while the triggers pause, then they run again.
- Stepping on pad 2 shows a victory screen in P1's window only. P2 does not lose and keeps moving its Marines.
- P2's runner steps on pad 3 and P2 wins too. Instead of turning into a draw, both windows show a victory screen.

## Concepts
```
 ① Direct result write  ── write the per-player result byte instead of using standard actions
        │                   the pending array stays empty, so all 4 standard post-processing steps are skipped
        ▼ every 46 frames
 ② Own-field screens    ── each screen reads only its own result field to show a victory or defeat screen
        │
        ▼ every frame's trigger pass
 ③ Trigger filter       ── players with result field 2 are skipped in triggers and group targets → soft defeat and revive
```

### ① Direct result write — skips the standard post-processing
The standard Victory, Defeat and Draw actions do not write the result right away; they put it in a pending array. After the player trigger pass ends, post-processing reads that array and runs four steps at once.
1. If anyone won or drew, every other active player without a pending value becomes defeated.
2. If every starting participant won, all of them become a draw.
3. The results are copied into the result fields, then the losers' slot types change and their units are given to neutral or removed.
4. In multiplayer, the trigger lists of players whose outcome is decided are freed from memory.

The result field is [Player Victory Status](reference.md#game-e610). It is a fixed table inside the global game structure, one byte per player in player-number order, 8 fields in all (`0x58D700` + player number). Writing there directly leaves the pending array empty, so none of the four steps happen. Use only the values `0` running, `2` defeat and `3` victory.

```eps
// Write directly into the global Player Victory Status table (0x58D700, 1 byte x 8 in player order)
function setPlayerOutcome(player, val) {
    if (player >= 8) return 0;   // unsigned compare also rejects negatives; the leaderboard field follows
    if (val != 0 && val != 2 && val != 3) return 0;
    bwrite(0x58D700 + player, val);
    return 1;
}
function setSoloVictory(player)      { return setPlayerOutcome(player, 3); }
function setSoftDefeat(player)       { return setPlayerOutcome(player, 2); }
function revivePlayerOutcome(player) { return setPlayerOutcome(player, 0); }
```

### ② Own-field screens — the victory screen appears only for its player
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
Once every 46 frames, the engine reads only the local player's own result field. On `2` it shows the defeat screen; on `3` or `5` it shows the victory screen with a Continue button. The write happens identically on every screen, but each screen looks only at its own field, so the victory screen appears only on the target player's screen.
- Writing `3` for P1 leaves P2's field at `0`, so P2 does not lose and keeps playing.
- Writing `3` for P2 afterwards shows victory screens on both, since there is no step that turns it into a draw.
- The victory screen does not end the game. Choosing Continue lets the player keep moving units and playing.

### ③ Trigger filter — a defeat value pauses triggers and excludes the player from group targets
The player trigger pass checks the result field first for each human or computer slot ([Player Type](reference.md#player-08)) and skips that player's triggers on `2`. Slot type changes, unit cleanup and trigger freeing exist only in the standard post-processing from ①, so a directly written `2` stops trigger execution. While the value is `2`, that player is also left out of group targets such as `All Players`, `Force 1–4`, `Foes` and `Allies`, as well as ranking conditions like `CommandMost`; conditions and actions targeting `P1–P8` individually still apply.
- Units and the slot stay as they are. When another player whose triggers are running writes `0` back, execution resumes from that player's turn in the same frame's pass.
- A soft defeat meant to be revived must start and end between two 46-frame checks. The demo writes `2` when [Game Frame Counter](reference.md#game-14c) modulo 46 is `7`, and restores `0` 30 frames later (remainder `37`), leaving 10 frames before the next check.

## Caveats
- **Write only in synced branches.** The result field is a global field shared by all players, read by both trigger execution and the end-of-game result calculation. Writing it in a branch split by per-screen values, such as the local player number or local selection, makes trigger execution differ per screen and desyncs at once. Even when written in a synced branch, the victory screen appears only on the target's screen.
- **Players `0..7` only, values `0`, `2` and `3` only.** The leaderboard computer-inclusion field follows right after the result fields, so numbers `8` and up (including negatives) are rejected. `1` and `4` are internal engine states and `5` is the draw value.
- **Each outcome screen shows only once per game.** Once the defeat screen appears, the player is dropped from the game 20 seconds later, and closing it or pressing Continue never brings a victory screen back in that game. A closed victory screen does not reappear either. Leaving `2` in place past a check leads to a real defeat screen and the 20-second drop.
- **Do not pause the player running the main code.** In plugin-built maps the whole main code runs inside the first active player's (usually P1) triggers. Writing `2` for that player also stops the code that would revive it, so use soft defeat only on other players. The victory value `3` does not stop triggers.
- **Do not mix with the standard actions.** Standard post-processing decides cascade defeats and draws from the pending array only, not from the result fields. Mixing standard Victory, Defeat or Draw with direct writes in one map can clear the trigger list in multiplayer even for a player who already has a victory value, so use one method only.
