# Per-Player Chat Blocking and a Proximity Radio

## What the video shows
P1's window is on the left and P2's on the right.

- `[J]` fully open: chat typed by P1 and P2 appears in both windows.
- `[K]` one-way block: P1's messages still reach P2's window, but `[P2] BLOCKED BY P1!` typed by P2 shows not a single line in P1's window and appears only in P2's.
- `[L]` proximity radio: while the two heroes are far apart they are blocked; once they gather inside the beacon and get close, `[P2] RADIO NEAR (LIVE!)` appears in P1's window right away.

## Concepts
```
 chat packet arrives (sender's Storm ID = s)
        │
        ▼
 ① receive mask (2 bytes) & (1 << s) == 0 ? ──yes──▶ skip its length and drop it
        │no                                          (HD/SD chat and replay log all skipped)
        ▼
    chat shown

 ② the 2 bytes right above = send mask ── set by the engine each time chat is sent
 ③ bit number = Storm ID, not slot number
```

### ① Receive mask — 16 bits that filter chat
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

When a chat packet arrives, the receive handler checks whether the sender's bit is off in the 2-byte mask at [Message Send To Filter](reference.md#game-e8). If it is off, it skips the packet length and returns, skipping the HD/SD chat display and the replay chat log in one go. Since chat is filtered at the receiving step rather than by overwriting or clearing the chat area, the chat display stays clean.
- It is filled with `0xFFFF` at game start and the engine never overwrites it, so it can be changed at any time during play.
- This field is read only by this window's chat receive path, so writing a different value per window in a branch on [Local Nation ID](reference.md#eud-512684) does not split game logic or random numbers.
- The proximity radio measures the distance between the two heroes from [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a), turning the other player's bit on inside the reference radius (256 pixels in the demo) and off outside it.

### ② 2-byte writes — change only the receive mask
The 2 bytes right above it, [Message Player Filter](reference.md#game-ea), are the send mask that decides who receives chat this window sends. Each time chat is sent, the engine sets this field for the chosen scope (all, allies, observers or one player). Writing only the 2-byte receive mask gives one-way chat such as "P1→P2 passes, P2→P1 blocked".

```eps
function blockPlayerChat(p) {
    const bit = getStormBit(p);
    if (bit == 0) return 0;
    const cur = wread(RX_CHAT_MASK);
    wwrite(RX_CHAT_MASK, cur & (0xFFFF ^ bit));  // write 2 bytes only
    return 1;
}
```

### ③ Storm ID bits — may differ from slot numbers
The receive check uses bits of [Storm ID](reference.md#player-04), the network number, not the player slot number. This value is a fixed entry in the global player info table, spaced 36 bytes apart per player.
- If players sit in non-adjacent lobby slots such as P1 and P4, P4's slot number is 3 but its Storm ID is 1. Using `1 << p` touches the wrong bit.
- Empty slots and computers hold `0xFFFFFFFF`, so only values below `8` are accepted.

```eps
function getStormBit(p) {
    if (p >= 8) return 0;
    const sid = dwread(PLAYER_STORM_BASE + p * 36);
    if (sid >= 8) return 0;   // filter empty slots and computers
    return 1 << sid;
}
```

## Caveats
- **Write the receive mask as 2 bytes.** Use only `wwrite` or `SetMemoryX(..., 0xFFFF)`. The 2 bytes right next to it are the send mask.
- **Do not change game state from the mask.** Branching unit creation, movement, HP or triggers on this value causes a desync.
- **Keep your own bit on.** Turning off your own Storm ID bit hides the chat you type from your own screen. Keep this window's player bit on with `keepSelfEcho()`.
- **Observers share bits, and replay logs differ per window.** The bit shift uses only the low 5 bits, so observers (`0x80`–`0x83`) share bits 0–3 with players of Storm ID 0–3. Blocked messages are also missing from that window's replay file, so each window's replay chat log differs.
