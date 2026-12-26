# Smooth Game Speed Changes in Multiplayer

## What the video shows
Select the P1 Marine and right-click one of the three beacons at the bottom to change the speed. Two Vultures circling the track at the top show the speed and any stutter; the on-screen text is the current frame length, turn weight and turn rate.

- Protoss beacon (Turbo `10`ms): the Vultures speed up to 100 fps without stuttering. The screen briefly shows `W: 8333 TR: 12`, then switches to `W: 4167 TR: 24` and stays there.
- Zerg beacon (Slow `120`ms): a smooth slow motion at about 8 fps.
- Terran beacon (Normal `42`ms): back to the original speed. All three beacons send turn rate `12`.

## Concepts
```
 Every window, same frame                    Only the one designated sender window
   Fastest frame length ← 10 / 42 / 120ms    append [0x5F, N] (2 bytes) to Network Buffer
        │                                    Network Buffer Used += 2
        │                                         │ next turn, to everyone in the room
        ▼                                         ▼
 ① Stutter cause ── with an old turn weight W,  ② Recalculation ── even for the same N, all 7 speeds' W are recalculated
                   each frame waits for a turn                    W = round(1000 / (L × N) × 1000), minimum 1000

 ③ Appending to the buffer ── keep the leading 7-byte sync command, add only at the end
```

### ① Turn weights and the stutter — changing only the frame length stutters
The Fastest cell of the [Game Speed Refresh Rate](reference.md#eud-5124d8) table (the fixed entry `0x5124F0` inside that global table, default `42`ms) can be written with EUD. The [Turn Weights by Game Speed](reference.md#eud-51ce70) table (7 speeds × 4 bytes, `0x51CE70`..`0x51CE8B`), however, ignores writes.
- Every frame the engine subtracts `1000` from the [Turn Accumulator](reference.md#eud-51cea0); when it drops to `0` or below, it checks whether the next turn has arrived and adds the current speed's turn weight `W`. With `W` at `1000` it consumes one turn every frame; at `1984`, about every 2 frames.
- Cut the frame length from `42` to `10`ms with `W` unchanged and it demands 50–100 turns per second. The network sends only `12`–`24` turns per second, so it waits for the next turn every 1–2 frames and stutters.

### ② The turn rate command's recalculation — resending the same value works
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
On receiving the turn rate command `[0x5F, N]`, the engine changes the current turn rate only if it differs from `N`, but it recalculates all 7 turn weights every time, even for the same value.
- In multiplayer it reads each speed's frame length `L`, computes `W = round(1000 / (L × N) × 1000)`, and raises anything below `1000` to `1000`. In single player all 7 are fixed at `1000`.
- So just change the frame length first and resend the same `N`, and every window gets the `W` that matches the new speed.
- Every window changes the frame length on the same frame with the same value, and only the one window whose [Local Nation ID](reference.md#eud-512684) matches the sender sends the command. The command reaches everyone in the room on the next turn and is recalculated on the same turn.
- Make every window get the same return value whether it sent or not, and branching on the return value never splits between windows.

| Frame length | Turn rate | Recalculated `W` |
|---|---|---|
| `42`ms (default, about 24 fps) | `12` | `1984` |
| `42`ms | `24` | `1000` (computed `992`) |
| `10`ms (100 fps) | `12` | `8333` |
| `10`ms | `24` | `4167` |
| `120`ms (about 8 fps) | `12` | `1000` (computed `694`) |

In a room opened with automatic turn rate, the engine raises the turn rate back up on its own, and the weights are recalculated then too so the game does not stutter.

### ③ Appending to the send buffer — protect the first 7 bytes
Each turn the engine sends the [Network Buffer](reference.md#eud-654880), resets [Network Buffer Used](reference.md#eud-654aa0) to `0`, and, for a multiplayer participant, immediately puts a 7-byte sync checksum command at the front of the buffer. So when triggers run, the length is `7` or more in multiplayer and `0` in single player.
- If the length is below `7`, nothing is written, so the leading command is never overwritten, and single player writes nothing automatically.
- Two byte writes append only `0x5F` and `N` to the end of the buffer and add `2` to the length. Earlier commands and neighbouring bytes are untouched.
- The engine does not recheck the length when sending, so check yourself that it stays within [Network Maximum Buffer Size](reference.md#eud-57f0d8) (at most `512`).

```eps
function sendTurnRatePacket(sender, turnRate) {
    if (turnRate < 1 || turnRate > 24) return 0;
    if ((dwread(0x512684) & 0xFF) != sender) return 0; // sender window only
    var used = dwread(0x654AA0);
    var maxB = dwread(0x57F0D8);
    if (maxB > 512) maxB = 512;
    if (used < 7) return 0;                           // single player or before the sync command
    if (used >= maxB || maxB - used < 2) return 0;    // overflow guard
    bwrite(0x654880 + used, 0x5F);                    // turn rate command
    bwrite(0x654880 + used + 1, turnRate);
    dwwrite(0x654AA0, used + 2);
    return 1;
}
```

## Caveats
- **Game speed is global state for the whole room.** The Fastest frame length and the recalculated turn weights apply to every player in the room and to the speed of the whole game. Every window must call it on the same frame with the same values, never inside a branch that differs per window, such as local selection or key input. It only takes effect when the room speed is Fastest, and other speed cells are left alone.
- **Keep the turn rate within `1`–`24` and the frame length within `1`–`126`ms.** The engine writes the received `N` into the turn rate cell unchecked, and only during recalculation substitutes the provider default (Battle.net `12`, LAN `24`) for out-of-range values. So sending `0` or `25`+ drops the turn rate to `12` on Battle.net and leaves an out-of-range value in the cell. A frame length of `0` makes the game loop race with 0 ms frames. The engine resets its frame clock to the current time and runs the next frame immediately when the gap between the scheduled and current time exceeds `126`ms, three times the default period, so `127`ms or more gives a runaway speed-up with frame waiting turned off instead of slow motion. Out-of-range values write nothing.
- **Turn weights change only after the command arrives.** The frame length changes on the frame it is called, but the turn weights change only after the command is delivered on the next turn and processed. Switching from a slow speed to a fast one may leave the old weights for those few turns and stutter briefly.
- **It is not recorded in replays.** The turn rate command is not written to replays, and neither the turn weight table (`0x51CE70`..`0x51CE8B`) nor the turn rate value is part of the sync checksum. In replays these values drift from the real game, so never use them as conditions for sync game logic such as timers, spawns, death counts or branches; use them only for on-screen display.
- **Pick a single sender.** The engine does not check which player sent the command, so a non-host player sending it triggers the recalculation too. If several send in the same turn, the lowest-numbered player's value ends up last. To avoid duplicates and races, fix the sender to P1, and if P1 has left, hand the role to one remaining player.
