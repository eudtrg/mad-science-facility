# Pixel-Exact Unit Formations in One Tick

## What the video shows
The formation spot is the middle of the screen. Of the two bottom lines, the upper one shows the location count (0), P1's slot type, the number of tail programs run so far, and the unit count, byte size and frame span of the last run. The four Map Revealers that open up vision are made the same way, so this map has no `CreateUnit` at all.

- `[J]`: 12 Marines appear at once on a circle of radius 104 pixels (`12 units (85 B) in 1 tick`). 18 frames later a program freshly written into the next tail slot places 6 Zealots on a 52-pixel circle and 1 Archon in the center, completing concentric rings (`7 units (50 B)`).
- `[K]`: one run places 5 Dragoon tips, 5 Firebat arms, 5 Hydralisk valleys and 1 Dragoon core in a star shape, all in the same frame (`16 units (113 B) in 1 tick`).
- `[L]`: removes every formation unit. Pressing `[J]` or `[K]` again writes into a new slot and builds the same shape. The new units can be selected and commanded as usual.

## Concepts
```
 AIScript pointer ──▶ [aiscript.bin body | header table … "PB3F" start offset][empty tail 24,574B]
                                                  │                 ▲ 256B slots × 8
 ① Assemble in a slot   6C <unit 2B> <x 2B> <y 2B> × N  +  24(stop) ┘
 ② Borrow a name        "PB3F" start → slot → RunAIScript(P1) → restore at once
        │
        ▼ next frame, one pass of the thread
 ③ 0x6C × N             create a unit at each coordinate → next command without waiting → stop
 ④ Recompile            write a new list into the next slot and run the same name again
```

### ① Assemble in a tail slot — 7 bytes per unit
→ Concept card: [AI script buffer and live execution](concepts/aiscript-buf.md)

The buffer behind [AIScript pointer](reference.md#eud-68c104) ends in a zero-filled tail. This technique cycles through eight 256-byte slots starting at the 4-byte boundary past the header table's end marker (`0xF270` in the stock file).
- `create_unit` (`0x6C`) takes a unit ID, x and y, each as an unsigned 2-byte value. One slot holds up to 36 units, followed by `stop` (`0x24`).
- Coordinates are plain map pixels. Nothing goes through the location table, so there is no need to move a location around to create units one by one.
- A unit ID of 228 or higher makes the interpreter end the game with an error. `emitCreateUnit()` rejects such IDs and slot overflow.

```eps
// One create_unit line in the slot: 6C <unit> <x> <y>, all unsigned 2-byte values
function emitCreateUnit(uid, x, y) {
    if (ready == 0 || progStart == 0) return 0;
    if (uid >= UNIT_LIMIT) return 0;                   // 228 and above end the game
    if (pc + 8 > progStart + SLOT_SIZE) return 0;      // keep one byte for stop
    emitByte(OP_CREATE);
    emitWord(uid);
    emitWord(x);
    emitWord(y);
    progUnits += 1;
    return 1;
}
```

### ② Borrow a name to run — P1 stays a human slot
`RunAIScript` lets 21 names, `PB3F` among them, through before it looks at the player's type. So the script is registered as-is for P1, whose [Player Type](reference.md#player-08) is `2` (human). There is no need to switch the slot to a computer and back.
- In the stock `aiscript.bin`, the `PB3F` entry has a start offset of `0`, so it normally falls through to the same name in `bwscript.bin`. Change those 4 bytes to the slot's offset and the tail is read straight from the `aiscript.bin` buffer.
- The header table starts at an offset that is not on a 4-byte boundary (`0xE00E` in the stock file). Names are found by reading 2 bytes at a time, and the offset is written 1 byte at a time.
- The start offset is copied into the new thread at the moment of registration, so it is restored on the very next line. The thread goes to the trigger's current player, which is set to P1 right before the call.

```eps
emitByte(OP_STOP);                                 // always end with stop
var entry = aiBase + pb3fOff + 4;                  // "PB3F" start offset, 4 bytes
bwrite(entry + 0, progStart & 0xFF);
bwrite(entry + 1, (progStart / 256) & 0xFF);
bwrite(entry + 2, (progStart / 65536) & 0xFF);
bwrite(entry + 3, 0);
var prevCp = getcurpl();
setcurpl(player);
RunAIScript("PB3F");                               // the start offset is copied into the thread here
setcurpl(prevCp);
bwrite(entry + 0, saved0);                         // straight back to the stock value
bwrite(entry + 1, saved1);
bwrite(entry + 2, saved2);
bwrite(entry + 3, saved3);
```

### ③ `0x6C` back to back — every unit in a slot in the same frame
The thread first runs on the frame after registration. The `create_unit` handler creates the unit and reads the next byte right away, without waiting. So every unit written into one slot is created within a single pass, until `stop` is reached.
- Creation uses the same function as the `CreateUnit` trigger, and the owner is the thread's player. A line that fails to create a unit is skipped and the next line runs.
- Because P1 is a human slot, new units start with [Units.dat - Human Init Action](reference.md#eud-662268). They can be selected and commanded the moment they appear.
- After every run the demo map watches 8 frames, counts the frames in which the formation unit count changed, and compares each unit's [Unit Type](reference.md#cunit-64) and [Position X](reference.md#cunit-28)/Y with the table to measure the pixel offset.

### ④ Recompile — same name, next slot
`[J]` runs the Marine slot, then 18 frames later writes the Zealot and Archon list into the next slot and calls the same `PB3F` again. `[K]` writes the 16-unit list into one slot and calls it once. With eight slots in rotation, the bytes of a thread still waiting for its first frame are never overwritten.
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)

- The coordinates keep collision boxes at least 6 pixels apart. Coordinates whose boxes overlap make a unit dodge the ones already standing and get pushed nearby, which breaks the shape.
- Different races can share one list. Dragoons, Firebats and Hydralisks stand together for Terran P1 in a single frame.

## Caveats
- **Some inputs end the game.** A unit ID of 228 or higher, a player of 8 or higher (P9 to P12), or an offset outside the buffer makes the interpreter end the game with an `Invalid AI script` error. `emitCreateUnit()` and `execProgram()` filter IDs and players first.
- **Always end with `stop`.** Slots are reused, so a short program is followed by bytes left over from an earlier program in that slot. Without `stop` those leftovers are read as commands.
- **A blocked spot is not exact.** Since the creation function is the same, the placement search is also the same as `CreateUnit`. A box overlapping another unit or unwalkable terrain pushes the unit nearby, and with no free spot the unit is not created.
- **Every client calls it in the same frame.** AI threads and the new units are synced state. The demo map is a single-player showcase and reads keys from [Virtual Key Array](reference.md#eud-596a18), whose value differs per client. A multiplayer map should decide when to run from synced conditions. → [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **Use the pointer value for address math only.** The buffer address differs by game language, so keep it out of conditions and death values. The header lookup also runs in the start trigger that every client runs together.
- **Restore the `PB3F` header on the very next line.** If you forget, a `PB3F` run by another trigger or a computer also executes the tail.
- **Thread slots are 100 shared by all players.** Each run returns its slot at `stop` in the same pass. If too many calls in one frame fill all 100, the extra runs are silently ignored.
- **The location is for the camera only.** The single location in this map only frames the screen on the formation. Every formation unit and Map Revealer comes from a tail program.
