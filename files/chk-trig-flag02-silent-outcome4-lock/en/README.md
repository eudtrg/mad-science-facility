# A Silently Locked Game Result and a Chain Defeat

## What the video shows
The left window is P1, the right window is the opponent. The on-screen text shows both players' game result values.

- When the trigger fires, P1's result becomes `4` and no popup appears in P1's window. The opponent becomes `2` (defeat), their units turn neutral, and shortly after a defeat popup appears in the opponent's window.
- After the lock, P1 keeps moving the Marine and P1's triggers keep running.
- A standard `Defeat` on P1 raises no popup and does not turn P1's units neutral.

## Concepts
```
 CHK TRIG record (2400B)
 [16 conditions 320B][64 actions 2048B][0x940 execution flags 4B][0x944 execution players 27B]
                                              └ bit 0x02
        │ conditions met (not a single victory/defeat action)
        ▼
 ① Trigger executor  ── pending result of the executing player = 4, popup counter = 45
        │
        ▼ end of the same frame
 ② Outcome pass      ── if anyone's pending is 3 or more, every other active player with pending 0 = 2 (defeat)
        │                 losers: slot dropped (10/11), units neutral (P12), defeat popup 46 frames later
        ▼
 ③ Result 4          ── popups only for 2/3/5, trigger skipping only for 1/2 → that player plays on
 ④ Result cell       ── takes a new value only while it is 0 → later Defeat/Victory do nothing
```

### ① Execution flag bit `0x02` — result 4 without any outcome action
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)
A CHK TRIG record (2400 bytes) has 16 conditions (320 bytes) and 64 actions (2048 bytes), followed by 4 bytes of execution flags at position `0x940` and a 27-byte execution player array at position `0x944`. Ordinary map editors use only about two bits of those flags: `0x04` (preserve) and `0x08` (disabled).
- When the conditions of a trigger with bit `0x02` set are met, the engine's trigger executor puts `4` into that executing player's pending result and sets the popup counter to `45`, even if the action list has no `Victory`, `Defeat` or `Draw`.
- Turning on only P1 (cell 0) in the execution player array locks P1 alone; turning on All Players (cell 17) gives every starting participant a pending result of `4` in the same frame.
- Not a single byte of memory is written in game. Only the TRIG record in the map file changes.

### ② The outcome pass at the end of the same frame — everyone else loses
At the end of the same frame, the outcome pass checks for any player with a pending result of `3` or more; if there is one, every other active player whose pending result is `0` becomes `2` (defeat).
- When P1 alone gets `4`, P2, the computers and every other active participant become `2` immediately.
- The losers' [Player Type](reference.md#player-08) changes to a dropped state (`10`/`11`), and their units' [Player ID](reference.md#cunit-4c) moves to neutral (P12). The counter was set to `45` when the trigger fired, so the defeat popup appears 46 frames later.

### ③ The player with result 4 — no popup, no stop
The popup side opens a dialog only for results `2`, `3` and `5`. The side that schedules trigger execution skips only players whose result is `1` or `2`. So a player with `4` gets no popup, and unit control and the trigger loop keep running without a break.

### ④ The result cell only changes while it is 0 — late Defeat/Victory are blocked
The outcome pass copies a new pending result only while that player's cell in the global [Player Victory Status](reference.md#game-e610) table is `0`. Once `4` is in, firing a standard `Defeat` or `Victory` neither overwrites the result cell, nor turns units neutral, nor raises a popup.
- Conversely, putting `0x02` on an All Players trigger gives everyone `4` in the same frame, which turns into a draw (`5`) for all with no outcome action.

## Caveats
- **It happens once per game and cannot be undone.** A map that writes no memory has no way to put the result cell back to `0`. Once locked at `4`, it stays until the game ends.
- **In multiplayer, do not call standard `Defeat` or `Victory` after the lock.** Bit `0x02` itself (pending result `4`) leaves the trigger list intact in multiplayer too. But calling `Defeat` (pending `2`) or `Victory` (pending `3`) afterwards makes the multiplayer outcome pass clear that player's trigger list because the pending result is not `4`, even though the result cell, popup and unit control are unaffected. If triggers must keep running, do not use standard outcome actions.
- **Write `0x0A` for builds that flip bit `0x08` at the first frame.** A map that writes no memory puts `0x02` straight into the execution flags. In a build setup that flips bit `0x08` of every TRIG record at start, write `0x0A` (`0x02 | 0x08`) so it becomes exactly `0x02` at run time.
