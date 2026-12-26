# Command Channels That Carry One Window's Values to All

## What the video shows
P1's window is on the left and P2's on the right. In each scene P1's window sends commands for about 4 seconds, and P1's Marine presses the next pad to move through the 8 scenes.

- In scenes 1, 2, 4, 7 and 8 a P2 Shuttle, and in scene 3 a Corsair, moves to new spots in the order the values arrive. In scene 2 the Marine's force-attack target on an allied Supply Depot is released on the first receive.
- Scene 4 compares how long signals sent at TR12 and TR24 take to arrive. In scene 5 no text appears on screen, yet the decode count at the bottom rises.
- In scene 6 the corrected Barracks on the right stays put while the uncorrected one on the left drifts upward. In scene 7 the Zealot stands still and only the Shuttle moves. In scene 8, after a 12-Probe permutation selection, a Firebat unloads from a Bunker and boards again at once while the 6-Marine selection is kept.

## Concepts
```
 one sending window                      every window
 ① Append to buffer ── next turn ──▶  the engine processes the commands on the same turn
    [checksum 7B][existing][new]          │
                                          ▼
                                  ② vision mask, alliance matrix
                                  ③ turn rate, chat lines (local observation only)
                                  ④ order fields, shared selection, boarding
                                          │
                                          ▼
                                  synced triggers read the fields left behind
```

### ① Append to buffer — attach commands after the checksum
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
Each turn, after sending [Network Buffer](reference.md#eud-654880), the engine stacks a 7-byte sync checksum command at the front of the buffer. Append command bytes after it with no padding and raise [Network Buffer Used](reference.md#eud-654aa0), and on the next turn every window processes those commands and leaves values in synced fields. No messenger units are needed.
- Pick a single sending window with [Local Nation ID](reference.md#eud-512684).
- At trigger time the buffer length is `7` or more in multiplayer and `0` in single player. Reject anything below `7` so the header is never overwritten, and check against [Network Maximum Buffer Size](reference.md#eud-57f0d8) (at most `512`).
- To bundle several commands in one turn, reserve the whole length once and raise the length only once at the end.

```eps
// Returns the end-of-buffer position only on the sending window (rejects short header, overflow, other windows)
function beginRawAppend(sender, byteLen) {
    if (sender >= 8) return SEND_REJECT;
    if ((dwread(0x512684) & 0xFF) != sender) return SEND_REJECT;  // Local Nation ID
    var used = dwread(0x654AA0);                                  // Network Buffer Used
    var maxB = dwread(0x57F0D8);                                  // Network Maximum Buffer Size
    if (maxB > 512) maxB = 512;
    if (used < 7) return SEND_REJECT;                             // protect the 7-byte checksum
    if (used >= maxB || maxB - used < byteLen) return SEND_REJECT;
    return used;
}
function writeSendByte(pos, v) { bwrite(0x654880 + pos, v & 0xFF); } // Network Buffer
function commitRawAppend(endPos) { dwwrite(0x654AA0, endPos); }
```

### ② Vision and alliance — signals with no units and 0 APM
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
- **Shared vision `0x0D` (3 bytes)**: the receiver replaces the whole low byte of the sender's [Shared Vision (target-index / trigger-owner bits)](reference.md#game-fc) mask and turns on the sender's own bit. Six bits ride on the P3..P8 bits, where no humans sit. Because the byte is replaced whole, the human vision bits (P1, P2) must be read and sent along or they turn off.
- **Alliance `0x0E` (5 bytes)**: the receiver rewrites the sender's 12-field row in [Player Alliances](reference.md#game-e544), 2 bits each. The four P9..P12 fields, which no player uses, carry 8 bits and the sender's own field (`1..3`) about 1.6 bits, for 9.6 bits. The P1..P8 fields are resent with their current values.
- **Combined (8 bytes)**: sending both commands in the same turn carries 15.6 bits at once.
- Both receivers only accept when the game rules allow alliances and tournament mode is off. Every window opens both rule fields together on the first frame.
- On receiving an alliance command, the engine clears the force-attack target on allies ([Order Target Unit](reference.md#cunit-5c)) of the sender's units to `0`.

### ③ Turn rate and invisible chat — two channels for local observation only
- **Turn rate `0x5F` (2 bytes) and latency setting `0x66` (4 bytes)**: `0x5F` stores the value unchecked and only replaces values outside `1..24` with the provider default when recalculating. `0x66` changes the turn rate and latency mode together. Going from TR12 to TR24 cuts the send-to-receive delay from about 6 frames to 3. Use them to reduce latency rather than to carry values. Neither command nor the turn rate field is included in replays or the sync checksum.
- **Invisible chat `0x5C` (82 bytes)**: setting the sender field to `8` drops the name tag. Filling the 79-byte body only with the 27 control bytes that draw at zero width (`0x01..0x08`, `0x0D..0x1F`) leaves a 0-pixel line on screen, and the trailing `0x00` closes the line. It carries 316 to 375 bits at once.
- The receiver parks [Next Display Text Line](reference.md#eud-640b58) on line 4 and decodes from the [Display Text](reference.md#eud-640b60) line buffer. These two are each window's local screen state: they compete with HUD output for the same lines, lines expire after 7 seconds, and each receive plays the chat sound. Use the decoded result only for the receiver's display or local processing, never to change synced state.

### ④ Unit command channels — values left in order fields and selection
→ Concept card: [Current order](concepts/current-order.md)
These channels need the target unit selected before the command, and they add 1 to APM.
- **Lift-off `0x2F` (5 bytes)**: coordinates are read sign-extended, so `0x8000..0xFFFF` pass the range check and stay in [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a). Using negative coordinates only gives 30 bits; adding the 8192 in-map non-negative coordinates per axis gives about 30.6 bits. The handler turns on the movable bit and targets 42 pixels up, so the building only stays put if those are undone on the receiving frame, as shown below.
- **Targeted order `0x15` (11 bytes)**: if the unit type field is not `0xE4`, the engine does not adjust the coordinates to fit a formation, so the values stay in [Main Order ID](reference.md#cunit-4d), the order target position and [Order Unit Type](reference.md#cunit-50). Using the 18 orders that do nothing keeps the unit still. The attached function takes X and Y below 2048 each, for at most about 42.2 bits (46.2 bits in theory with 8192 values for each of X and Y).
- The 18 no-op orders are opened with [Orders.dat - Can Be Interrupted](reference.md#eud-665040) `1`, [Orders.dat - Energy Technology](reference.md#eud-664e00) `44` (no tech) and [Orders.dat - Dat Requirement Offset](reference.md#eud-665580) `2` (an unconditional line). That requirement index table is filled by following [Order Req Data](reference.md#eud-514cf8) the first time the local UI uses it, so the timing differs per window. Every window must pre-fill it in the engine's order on the first frame and clear remaining empty entries (`0xFFFF`) to `0`, or the received results diverge between windows.
- **Selection `0x09` (26 bytes for 12 units)**: units enter the shared selection array ([Player 1 Selection Group](reference.md#eud-6284e8)) in the order received, so the order of the 12 units is itself the value (70.6 to 119.9 bits).
- **Unload `0x29` (3 bytes)**: the only unit command that leaves selection alone. A Bunker takes the building branch and has no passenger cooldown, so clearing the Bunker's [Main Order Timer](reference.md#cunit-54) to `0` and giving the passenger the [Move/Enter Transport](reference.md#dat-orders-92) order boards it again on the frame it got off.

On the frame a lift-off is received, clear `0x31004` (movable `0x20000`, lift-off `0x10000`, no-interrupt lock `0x1000`, air `0x4`) from [Status Flags](reference.md#cunit-dc) and set the grounded-building bit `0x2`. Reset the three movement targets ([Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18), [Next Target Waypoint X](reference.md#cunit-1c)) to the current position, restore [Movement Flags](reference.md#cunit-20), [Movement State](reference.md#cunit-97) and the sprite's [Elevation Level](reference.md#csprite-0d), and leave it on the [Nothing 2 (Normal)](reference.md#dat-orders-23) order.

```eps
// Pin the building back to the ground on the frame the lift-off arrives
function rearmLiftOffFixed(u) {
    dwwrite(u + 0xDC, (dwread(u + 0xDC) | 0x2) & 0xFFFCEFFB); // Status Flags: ~0x31004
    var pos = dwread(u + 0x28);                                // Position X/Y
    dwwrite(u + 0x10, pos);                                    // Target Pos
    dwwrite(u + 0x18, pos);                                    // Next Movement Waypoint
    dwwrite(u + 0x1C, pos);                                    // Next Target Waypoint
    bwrite(u + 0x20, bread(u + 0x20) & 0xDC);                  // Movement Flags
    bwrite(u + 0x97, 0);                                       // Movement State
    var sp = dwread(u + 0x0C);
    if (sp != 0) bwrite(sp + 0x0D, 4);                         // sprite Elevation Level
    bwrite(u + 0x4D, 0x17);                                    // Main Order ID: Nothing 2
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x85, 0);
}
```

### Choosing a channel
| Channel | Command | Length | Payload | APM | Selection | Replay |
|---|---|---|---|---|---|---|
| Shared vision | `0x0D` | 3B | P3..P8 bits, 6 bits | 0 | kept | recorded |
| Alliance | `0x0E` | 5B | P9..P12 fields 8 bits + own field 1.6 bits | 0 | kept | recorded |
| Vision + alliance | `0x0D` + `0x0E` | 8B | 15.6 bits in one turn | 0 | kept | recorded |
| Turn rate | `0x5F`, `0x66` | 2B, 4B | turn rate and latency mode | 0 | kept | excluded |
| Invisible chat | `0x5C` | 82B | 79-byte body, 316 to 375 bits | 0 | kept | recorded |
| Lift-off | `0x2F` | 5B | negative coordinates 30 bits (about 30.6 with non-negatives) | +1 | building must be selected | recorded |
| Targeted order | `0x15` | 11B | position, unit type, no-op order, at most about 42.2 bits | +1 | unit must be selected | recorded |
| Selection and unload | `0x09`, `0x29` | 26B, 3B | 12-unit permutation 70.6 to 119.9 bits, unload signal | +1 | kept for unload only | recorded |

- For per-player signals with no units and 0 APM, use shared vision or alliance; to send both in one turn, use the 8-byte combination.
- For a long value at once, use invisible chat, but only for the receiver's display or local processing.
- To let synced triggers read a value from a unit's order fields, use lift-off or the targeted order, and account for the cost of selecting the target unit first.
- To use the selection order itself as the value, use the 12-unit permutation; for a one-shot signal that leaves selection alone, use the Bunker unload.
- Pause and resume (`0x10`, `0x11`; the whole game stops and replays drop them), right-click (`0x14`; the unit moves), build (`0x0C`; placement check), research and upgrade (`0x30`, `0x32`) and train (`0x1F`; costs resources) can also carry values, but each has side effects.

## Caveats
- **Judge received results only from synced fields.** Use the local player number only to choose whether to send. Whether a send happens differs per window, so never branch synced logic on a send function's return value; judge only from the synced fields the command leaves, such as the vision mask, alliance fields, order fields or shared selection array. Commands are processed on the next turn, so reading on the sending frame gives the previous value.
- **The fields changed are shared by all players.** The send buffer is each window's single command queue, shared with every other command it sends. The vision mask and alliance matrix feed straight into every player's vision and alliance logic, so a computer in P3..P8 receives the sender's vision while a signal bit is on. The three Orders.dat changes apply to every unit and player using the 18 no-op orders, and pre-filling the requirement index writes the same values the engine would later write for all 189 orders.
- **Do not send a turn rate above 24.** The LAN default is `24`, so a value like `154` just sits in the field and speed is unchanged, but the Battle.net default is `12`, where the same value drops the turn rate to `12` for good. Use the turn rate field only for HUD and observation.
- **Do not write `0` to the shared selection array.** Writing `0` to [Player 1 Selection Group](reference.md#eud-6284e8) leaves the value read via EUD in that field stuck on the old value until a valid unit address is written again. Check permutations and kept selections by reading only.
- **Some rooms and commands refuse.** In rooms whose game rules forbid alliances, and for observer senders, vision and alliance commands are rejected. The 12 commands blocked or ignored in multiplayer, such as the cheat command `0x12`, cannot be channels. The alliance command clears force-attack targets on allies, so do not use the alliance channel during scenes where units deliberately attack allies.
