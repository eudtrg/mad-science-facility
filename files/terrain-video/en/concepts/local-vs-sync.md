# Local branches and multiplayer sync

> The rule that keeps every client running the same game in the same order. Per-client values only change what is shown; input that changes the game goes out to everyone in a command packet.

```
Differs per client (local)               Same on every client (shared)
  Local Nation ID  0–7 · observer 128+     units · DAT tables · resources · deaths · RNG
  keys · mouse · shown selection · screen position

Local branch (Local Nation ID = this client)
  ├─▶ change only screen · text · sound · UI        may differ per client
  └─▶ append a command packet after Network Buffer, raise Network Buffer Used
            │  rides the next send
            ▼
      a few frames later, all clients run it on one frame ──▶ shared triggers read it, change shared state
```

### Shared and local state
Multiplayer never exchanges game state. Every client gets the same commands on the same frame, runs the same calculation and trusts the result to match.
- Units, DAT tables, resources, deaths values and RNG are shared state. If one client alone diverges, every later calculation splits and the game desyncs.
- Screen, text, sound, input and selection display are local state. They can differ per client because they never enter the game calculation.

### Branching on Local Nation ID
[Local Nation ID](../reference.md#eud-512684) is this client's player number (P1–P8 are 0–7, observers 128 or more). Anything branched on it runs only in that client.
- Local input: [Virtual Key Array](../reference.md#eud-596a18) is one byte per key; [Mouse Button State](../reference.md#eud-6cddc0) has bits `0x02` left, `0x08` right and `0x20` wheel.
- Local display: [Screen Tile Position](../reference.md#game-e0) is the screen position terrain is drawn from, and [Current Player Selection](../reference.md#eud-6284b8) is the selection shown in this client. Orders really go to the synced selection, [Player 1 Selection Group](../reference.md#eud-6284e8), which changes on the frame the select command packet arrives.

### Sending through command packets
To use local input in the game, append a game command to [Network Buffer](../reference.md#eud-654880) at the [Network Buffer Used](../reference.md#eud-654aa0) offset inside the branch, then raise that value by the packet length.
- Sending runs before triggers, so a command a trigger adds rides the next send, and a few frames later every client runs it on the same frame.
- A command is run on behalf of the player who sent it. With the `0x0E` alliance command, the sender's [Player Alliances](../reference.md#game-e544) row changes on every client at once. A shared trigger copies that row into a deaths value and restores it, and the local input becomes a shared value.
- When carrying a value in the alliance command, use only slots of players with no units. Changing a slot whose units are in combat can clear attack targets.

## Caveats
- **Do not write shared state inside a local branch.** If unit creation, removal or movement, resources, DAT tables or the shared RNG change in only one client, the game desyncs.
- **Restore the current player inside the branch that changed it.** If [Trigger Current Player aka CP Trick](../reference.md#eud-6509b0), changed to show text, stays different in one client, later shared triggers run differently per client.
- **Do not overwrite the start of the buffer.** If the `0x37` command the engine put there first is lost, the sending client's game clock stops and the game desyncs. Append after the current length, and do not pad with `0x05` bytes for alignment.
- **Keep the raised length within [Network Maximum Buffer Size](../reference.md#eud-57f0d8).** A buffer written directly is sent without checking the length again.
