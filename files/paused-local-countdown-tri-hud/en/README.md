# A Top Timer Showing Different Values per Player

## What the video shows
P1's window is on the left and P2's on the right. In each window, clicking the Firebat, Dragoon, Zealot or Vulture switch picks the value shown on the top timer.

- At the same moment, the top of the left window shows `12:34:56` and the right shows `98:25:07`, and neither counts down.
- When the left clicks the Dragoon, `100:00:00` and then the maximum `1193046:28:15` appear unclipped. The right stays as it was.
- When the left clicks the Zealot, the timer disappears in the left window only, while the right shows its own live counter with the Vulture. At the end, the two windows show different live counters.

## Concepts
```
 once every 16 frames
   elapsed time +1
   remaining time = 0 ? ──yes──▶ hide the widget
        │no
 ① pause field ≠ 0 ? ──yes──▶ draw only, no countdown
        │no
   subtract 1; at 0 seconds, run triggers on the next frame

 ② value written straight to the remaining-time field ── shown unclipped as M:SS / H:MM:SS
 ③ both fields are outside the sync calculation       ── each window may write its own value
```

### ① Pause lock — a display that does not count down
On entering the game, the engine always creates the top-center countdown widget. So even on a map that never uses `SetCountdownTimer`, a value in [Countdown Timer](reference.md#game-e604) shows up right away.
- Every 16 frames the timer adds 1 to [Elapsed Time](reference.md#game-e608) and reads the remaining time. If it is `0`, it hides the widget and stops there.
- Otherwise it checks [Time Pause State](reference.md#game-ff5c). Only when that is `0` does it subtract 1, and on reaching 0 seconds it makes triggers run on the next frame. When it is not `0`, it skips both steps entirely and just turns the current value into text and draws it.
- At game start, every player writes `1` to the pause field once in the same frame. After that, write `hours × 3600 + minutes × 60 + seconds` to the remaining-time field. Write only when the value changes; the engine redraws it every 16 frames.

### ② Unclipped display — past 99 hours
The 99-hour limit comes from the `SetCountdownTimer` action clipping the value to `359999` (`99:59:59`). Direct writes do not go through that action.
- The display path takes the unsigned 32-bit value as is and prints `M:SS` below `3600` and `H:MM:SS` from there up.
- Even the maximum `4294967295` is `1193046:28:15`, 13 characters, which fits in the text buffer (32 bytes) and the copy limit (31 characters).

```eps
function initPausedCountdownHud() {
    dwwrite(COUNTDOWN_PAUSE, 1);        // Time Pause State: once at start, every window
}

function writeLocalTriHud(h, m, s) {
    if (isCountdownPaused() == 0 || isValidTriHud(h, m, s) == 0) return 0;
    dwwrite(COUNTDOWN_VALUE, h * 3600 + m * 60 + s);  // Countdown Timer
    return 1;
}

function hideLocalCountdownHud() {
    if (isCountdownPaused() == 0) return 0;
    dwwrite(COUNTDOWN_VALUE, 0);        // 0 hides the widget
    return 1;
}
```

### ③ Different values per window — two fields outside the sync calculation
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The sync check hashes only units, resources, the shared random number, tiles and vision; the remaining-time and pause fields and the widget are not included. The only stock code that reads the remaining time during play is the timer above, the `SetCountdownTimer` action and the `CountdownTimer` condition. Leave the latter two unused and keep the pause on, and writing different values per window inside a branch on [Local Nation ID](reference.md#eud-512684) gives trigger timing and random numbers no way to diverge.

## Caveats
- **The map gives up the stock countdown feature entirely.** Both fields are single game-wide fields, not per-player ones. Do not use the `SetCountdownTimer`, `PauseTimer` or `UnpauseTimer` actions or the `CountdownTimer` condition anywhere in the map.
- **Every player writes the pause in the same frame and never turns it back off.** Set it back to `0` and each window's different value starts counting down, so the frame that hits 0 seconds and when triggers run differ per window, causing a desync. `UnpauseTimer` also writes `0` to that field. The write functions write nothing and return `0` while the pause is off.
- **Do not read a locally written value back into synced logic.** Keep it out of trigger conditions and unit-creation branches and use it only for that window's display.
- **The screen updates up to 16 frames late.** That goes for changing, hiding and showing again. Changes faster than 16 frames are not visible, so it suits per-second counters and status numbers.
- **`writeLocalTriHud` writes nothing for minutes or seconds of `60` or more, or past `1193046:28:15`.** To write a raw 32-bit value, use `writeLocalRawCountdown`.
