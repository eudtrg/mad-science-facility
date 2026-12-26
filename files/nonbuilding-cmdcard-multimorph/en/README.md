# Infantry That Morph from Their Command Card

## What the video shows
The text at the top shows the current type, the morph count and minerals. `[J]` applies status effects, `[K]` refills minerals and `[L]` resets.

- With the Marine selected, pressing button 7 turns it into a Firebat, then without reselecting, button 8 turns it into a Ghost and button 7 back into a Marine, each in one tick.
- Every morph takes 25 minerals (1000 → 975 → 950 → 925).
- Morphing after applying status effects with `[J]` keeps the unit selected, and the effect timers keep counting down without a break.

## Concepts
```
 Setup (once, at frame 2 or later)
   Requirement table: replace Marine, Ghost and Firebat condition words in place with 0xFF0C (no add-on attached)
   Command card: stock train buttons on 7 and 8 · Zerg flag on the three types · construction image 0 · build time 0
        │
        ▼ player clicks 7 or 8
 ① Stock train handling ── check resources and supply → write target type to the queue → deduct minerals and gas
        │                   the train secondary order does nothing for non-buildings, so the queue value stays
        ▼ trigger reads the queue
 ② Inject the morph order's final state ── Unit Morph state 2 + done signal ──▶ becomes the target type next tick
        │                                   same unit object: selection · control group · pointer kept
        ▼
 ③ Completed-count fix ── subtract 1 for the skipped start state
```

### ① Patching the requirement table in place — non-buildings pass the train check
→ Concept card: [Requirement table](concepts/unit-reqs.md)

The stock requirements for Marine, Ghost and Firebat include building-side checks such as "current unit is a Barracks" (`0xFF02`, `0x006F`) and "is landed" (`0xFF05`). An infantry unit pressing the button is stopped there.
- In [Unit Reqs data](reference.md#eud-514178), overwrite every condition word of the Marine entry (4 words), the Ghost entry (6 words) and the Firebat entry (5 words) with `0xFF0C` (no add-on attached). This checks only that the add-on field is `0`, so Marines, Firebats and Ghosts pass while the resource, supply and availability checks stay alive. Non-buildings that use that field for something else, such as Vultures with mines left, Carriers or Reavers holding units, Interceptors with a parent, and workers carrying an item, lose the button while it is non-zero.
- Leave each entry's length and its `0xFFFF` terminator untouched. On the first requirement lookup the engine reads this table to fill the [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) index, so changing only the words keeps the index aligned.
- This technique's setup function is gated to run only at frame 2 or later.

```eps
function unlockMorphUnitReqs() {
    dwwrite(0x51417C + 0, 0xFF0CFF0C);
    dwwrite(0x51417C + 4, 0xFF0CFF0C); // Marine(0): 4 words
    dwwrite(0x514188 + 0, 0xFF0CFF0C);
    dwwrite(0x514188 + 4, 0xFF0CFF0C);
    dwwrite(0x514188 + 8, 0xFF0CFF0C); // Ghost(1): 6 words
    wwrite(0x51420E + 0, 0xFF0C);
    dwwrite(0x51420E + 2, 0xFF0CFF0C);
    dwwrite(0x51420E + 6, 0xFF0CFF0C); // Firebat(32): 5 words
    return 3;
}
```

### ② Buttons 7 and 8 — stock train buttons on an infantry card
→ Concept card: [Command card](concepts/button-set.md)

Each of the three types gets a seven-button card. Buttons 1–5 are move, stop, attack, patrol and hold, and buttons 7 and 8 use the same condition (requirement table check) and action (train) as the Barracks unit train buttons.
- Marine: 7 Firebat, 8 Ghost. Firebat: 7 Marine, 8 Ghost. Ghost: 7 Marine, 8 Firebat.
- To leave the stock button arrays alone, the three cards sit 256 bytes apart in the image object table area (`0x52F568`, [prev](reference.md#cimage-00)), and the Marine, Firebat and Ghost rows of [s_button Offset](reference.md#eud-5187e8) get a button count of `7` and that address.
- Writing `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) redraws the card at once.

### ③ Handing the train queue to the morph order — the type changes in one tick
→ Concept card: [Build queue](concepts/build-queue.md), [Current order](concepts/current-order.md)

Pressing 7 or 8 makes the stock train handler check resources and supply, write the target type into the unit's queue starting at [Build Queue 1](reference.md#cunit-98) (the slot [Build Queue Slot](reference.md#cunit-a4) points to), and then deduct minerals and gas. It also sets [Secondary Order ID](reference.md#cunit-a6) to [Train (Normal)](reference.md#dat-orders-38). For a non-building unit that secondary order does nothing, so the queue value stays. The click arrives as a stock command packet, so in multiplayer every player receives it the same way.

Each tick the trigger checks that slot, and if it is not empty (not `228`) and differs from the current type, it puts the morph order at its final state.
- Clear [Secondary Order ID](reference.md#cunit-a6) to [Nothing 2 (Normal)](reference.md#dat-orders-23), set [Main Order State](reference.md#cunit-4e) to `2`, turn on the done signal `4` in [Order Signal](reference.md#cunit-4f), then write [Unit Morph](reference.md#dat-orders-42) to [Main Order ID](reference.md#cunit-4d).
- The three types have the Zerg bit (bit 0) of [Units.dat - Group Flags](reference.md#eud-6637a0) turned on in advance, and [Units.dat - Construction Animation](reference.md#eud-6610b0) and [Units.dat - Build Time](reference.md#eud-660428) set to `0`. With Construction Animation at `0`, the unit becomes the target type on the next tick with no egg stage, and the Zerg bit keeps a missing animation from being called when the queue empties.
- The morph cost is [Units.dat - Mineral Cost](reference.md#eud-663888) `25`, [Units.dat - Gas Cost](reference.md#eud-65fd00) `0`, [Units.dat - Supply Used](reference.md#eud-663ce8) `2`. The button tooltip shows these values too.
- The same unit object changes type, so selection, control groups and the unit pointer are kept. Status timer fields are not cleared either, so effects such as Ensnare continue after the morph.

```eps
function pollMorphQueue(u) {
    const slot = bread(u + 0xA4);
    if (slot >= 5) return 0;
    const qAddr = u + 0x98 + slot * 2;
    const targetUid = wread(qAddr);
    if (targetUid == 228 || targetUid == wread(u + 0x64)) {
        if (targetUid != 228) wwrite(qAddr, 228);
        return 0;
    }
    if (canSafeMultiMorph(u, targetUid) == 0) { wwrite(qAddr, 228); return 0; }
    bwrite(u + 0xA6, 23);                   // clear the train secondary order
    bwrite(u + 0x4E, 2);                    // Unit Morph final state
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);  // done signal
    bwrite(u + 0x4D, 42);                   // Unit Morph
    return 1;
}
```

### ④ Fixing the completed unit count — subtract the skipped start state
Finishing [Unit Morph](reference.md#dat-orders-42) straight at state 2 without state 0 runs only the +1 to [Completed Unit Counts Table](reference.md#game-5cf4) at the end and skips the −1 at the start. [All Unit Counts Table](reference.md#game-3234) and supply ([Terran Supply Used](reference.md#game-3114), [Zerg Control Used](reference.md#game-3084)) stay correct.
- So right after detecting the type change (current type ≠ last type), subtract 1 from the completed count of the new type and owner, and every tally matches.

```eps
function compensateMorphCompletedCount(u) {
    const uid = wread(u + 0x64);
    const owner = bread(u + 0x4C);
    const addr = 0x584DE4 + (uid * 12 + owner) * 4;
    const cur = dwread(addr);
    if (cur > 1) { dwwrite(addr, cur - 1); return 1; }
    return 0;
}
```

## Caveats
- **Run setup once, at frame 2 or later.** `initMultiMorphTree()` only runs when `frame >= 2`. Clear the hero's [Build Queue 1](reference.md#cunit-98) to `228` right after creating it, and start polling the queue only after setup finishes, or a leftover queue value makes it morph on its own.
- **Morph targets must be non-building, turretless units numbered 0–105.** Numbers 106 and up go past the ready sound table, and units with a turret ([Units.dat - Subunit 1](reference.md#eud-6607c0) not `228`, or [Sub Unit](reference.md#cunit-70) not `0`) can crash from a mismatched turret pointer. Also filter out buildings and subunits ([Units.dat - Advanced Flags](reference.md#eud-664080) `0x11`), dying or upgrading units, and incomplete, burrowed, loaded or disabled units.
- **The changed values are shared by the whole map.** The three types' requirements, costs, construction image and time, and Zerg flag apply to every player and every unit of those types.
- **Types with the Zerg flag can interact with Zerg supply.** Keep spare supply for that player or set [Units.dat - Supply Used](reference.md#eud-663ce8) to `0`.
- **Do not mix up the Defensive Matrix fields.** Matrix hit points are [Matrix Damage Absorption](reference.md#cunit-112) (2 bytes), its timer is [Matrix Timer](reference.md#cunit-114) (1 byte), and Stim Pack is [Stim Timer](reference.md#cunit-115). [Pathing Collision Interval](reference.md#cunit-104) is the pathing collision interval field.
