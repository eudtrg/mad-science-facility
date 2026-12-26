# AI script buffer and live execution

> The memory where the game loads `aiscript.bin`, plus the empty tail after it. Write bytecode in the tail and run it under an existing script's name, and AI commands built during the game will run.

```
AIScript pointer ──▶ [body … | header table: name 4B · start 4B …][empty tail ~24KB]
                                │ "PB3F" start                     ▲
                                └──────── briefly to the tail ─────┘
Trigger (within one flow)
  write bytecode in the tail   e.g. 1F 01 24  (attack → stop)
  "PB3F" start → tail
  RunAIScript("PB3F")          the new thread copies the start
  restore "PB3F" start
Next frame ──▶ the new thread runs the tail ──▶ returns its slot at stop(0x24)
```

### AIScript pointer and the tail
[AIScript pointer](../reference.md#eud-68c104) points to the loaded `aiscript.bin`. The pointer field is read-only, but the buffer it points to can be read and written.
- The engine appends a 24,574-byte zero-filled tail (about 24KB after 4-byte alignment) after the 62,050-byte file data. Bytecode goes here without touching the stock script body. Because 2-byte jump offsets (`0x27`, `goto`) top out at 65,535, keep jump targets within the first 3,486 bytes of the tail.
- Each header table entry has a 4-byte start offset right after its 4-byte name. It is not 4-byte aligned, so read and write it 1 or 2 bytes at a time.

### Running under a borrowed name
`RunAIScript` looks up the name in the header table and opens a new thread at its start offset.
- Human slots only accept 21 names, `PB3F` among them. So point `PB3F`'s start at the tail, run it, and restore the original value in the same flow. The start offset and location are copied into the new thread at the moment of the call, so restoring on the very next line still runs the tail.
- The receiving player is the trigger's current player, and the thread first runs on the next frame. Several calls in one frame run starting from the last one.

### Commands written in the tail
Always end the commands with `stop` (`0x24`).
- Live chat: `0x27` (debug), a 2-byte jump offset, the text, `0`. Sends text built during the game as a real chat line, then jumps to the `stop` at the offset.
- Upgrades and research: `0x38` (start_campaign), `0x03` (start_town), then `0x07` (upgrade) or `0x08` (tech). A computer's building upgrades or researches through the engine's normal production path. It needs a town, so call it with `RunAIScriptAt`.
- Attack and detection: `1F 01 24` (send_suicide 1, stop). Each of that player's units picks one enemy player at random and heads for that enemy's nearest unit, and on the next frame [Order Target X](../reference.md#cunit-58) and [Order Target Y](../reference.md#cunit-5a) hold enemy coordinates beyond the fog. With two or more enemies, they may not be the nearest enemy's coordinates.

### Returning slots and restoring
An AI thread takes one of 100 slots shared by all players and gives it back only when it reaches `stop`.
- For a thread looping on `wait` and `goto`, overwriting one byte in the loop with `0x24` ends it on the next tick and returns its slot. Every thread on the same loop ends at once.
- Overwriting that spot with `goto` (`0x00` + a 2-byte offset) switches the running thread's branch without a new slot.

## Caveats
- **Without `stop`, slots leak.** Threads that never end pile up, and once all 100 slots are full, new runs are silently ignored. A `0x27` jump offset that points back to itself loops forever.
- **Some inputs end the game.** Player 8 or higher, text not ending in `0`, an offset outside the buffer, or a town command run without a town ends the game with an error.
- **Do not leave the header changed.** Miss the restore and any `PB3F` run by another trigger or a computer runs the tail too.
- **Every client calls it together.** Thread slots and their results are synced state, so calling inside a local branch desyncs the game. The pointer value differs by game language, so use it only for offset math, never in conditions.
