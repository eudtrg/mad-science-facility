# Reserved Unit Slots Past the Unit Cap

## What the video shows
The map starts with 16 slots detached and the rest filled up to 1,700 with off-screen P8 Map Revealers. The on-screen text is the used slot count and the free reserved slot count.

- `[J]`: On the left, a normal Marine creation fails with "Cannot create more units". On the right, a Siege Tank (hull and turret) appears in two reserved slots.
- `[K]`: Two Battlecruisers in reserved slots are killed together. One returns its slot only after playing its full death animation; the other leaves just a hallucination death puff and returns its slot in 2 frames. An Archon appears right away in that returned slot.
- `[L]`: On the right, a Battlecruiser, an Archon and a Dragoon keep replacing each other in the same slot.

## Concepts
```
 Free unit list (shared by all players)
   First Empty Unit ──▶ [free] ⇄ [free] ⇄ … ⇄ [free] ◀── Free Unit List Tail

 ① Detach at start  ── take N free slots out of the list and keep them aside
        │               normal creation stops at 1700 - N when the head becomes 0
        ▼ when needed
 ② Plug at head     ── plug a detached slot in at the head, CreateUnit in the same trigger
        │               two-slot units are plugged as k0 → k1 → old head
        ▼ when that unit dies
 ③ Fast reclaim     ── with the hallucination bit on, the death animation is skipped and the slot returns in 2 frames
        │
        ▼ on the frame it actually enters the free list
 ④ Reuse the slot   ── promote it to the head to recreate in the same slot, or detach it back into the pool
```

### ① Detach at start — slots normal creation cannot use
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
Unit creation passes two gates. It fails if [Unit Pool In-Use Count](reference.md#eud-6283f0) is 1,700, and it fails if [First Empty Unit](reference.md#eud-628438) is `0`. On success it adds 1 to the used count and takes the head slot out of the list.
- At game start, before other units fill the slots, detach N slots from the free list. Clear their [Previous Unit](reference.md#cunit-00) and [Next Unit](reference.md#cunit-04) to `0` and keep them aside.
- Detached slots are not counted as used. So normal creation and production stop at a used count of `1700 - N`, when the head becomes `0`, while a reserved slot plugged in later passes both gates.
- When detaching, fix the neighbours, the head and the [Free Unit List Tail](reference.md#eud-62843c) correctly for each of the four cases: head, middle, tail and lone node. A single mismatch breaks the list and crashes the game.

### ② Plug at head — the next creation uses that slot
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
Plug a detached slot in at the head and call `CreateUnit` in the same trigger, and the new unit goes exactly into that slot. A slot whose [Sprite](reference.md#cunit-0c) is not `0` is in use, so it is never plugged.

```eps
// Plug an out-of-list (detached) empty slot k in at the head. The next creation uses k.
function plugFreeHead(k) {
    if (isCUnitPtr(k) == 0 || dwread(k + 0x0C) != 0) return 0;
    var head = dwread(0x628438);
    if (head == k) return 1;
    dwwrite(k + 0x00, 0);       // Previous Unit
    dwwrite(k + 0x04, head);    // Next Unit = old head
    if (isCUnitPtr(head) == 1) dwwrite(head + 0x00, k);
    else dwwrite(0x62843C, k);  // list was empty, so k is also the tail
    dwwrite(0x628438, k);       // head = k
    return 1;
}
```
- Units with a subunit, like the Siege Tank, put the hull in the head slot and the turret in the next one. Plug two slots as `k0 → k1 → old head` and the hull goes into `k0`, the turret into `k1`, and the hull's [Sub Unit](reference.md#cunit-70) points to `k1`.
- Slot addresses run from `0x59CCA8` to `0x628298` in 336-byte steps. Values outside that range are never plugged.

### ③ Fast reclaim — the hallucination bit skips the death animation
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
When a unit is removed, the engine subtracts 1 from the used count, clears its [Sprite](reference.md#cunit-0c) to `0`, and inserts the slot right after the free list head (second place). If the list was empty, it becomes both head and tail.
- A normal death plays the `Death` animation to the end before removal, so a Battlecruiser takes about 20 frames.
- The death order ([Die](reference.md#dat-orders-0)) skips the `Death` animation when [Status Flags](reference.md#cunit-dc) bit 30 (hallucination) is on and bit 31 (self-destructing) is off. It shows only the hallucination death puff and removes the unit at once, so the slot comes back in 2 frames.
- Right after `KillUnitAt`, check that [Main Order ID](reference.md#cunit-4d) is `0` (death order) and set the bit before the death order runs for the first time.

```eps
// Unit u in its death order: turn bit 30 (hallucination) on and bit 31 (self-destructing) off
function markFastReclaim(u) {
    if (isCUnitPtr(u) == 0 || dwread(u + 0x0C) == 0 || bread(u + 0x4D) != 0) return 0;
    SetMemoryXEPD(EPD(u) + 0xDC / 4, SetTo, 0x40000000, 0xC0000000);
    return 1;
}
```

### ④ Reuse the slot — promote the returned slot to the head
A returned slot goes in right after the head, so creating again simply uses the current head slot. Detach the returned slot and plug it back in at the head, and the new unit lands in the same slot without creating filler units first. Map data tied to a slot address or slot index keeps working after the unit is recreated.
- For 1 frame after [Sprite](reference.md#cunit-0c) becomes `0`, the node sits in the dying list (with [lastDyingUnit](reference.md#eud-62842c) as its tail), not in the free list. So only detach or promote after confirming the head, the tail or the chain of previous links reaches [First Empty Unit](reference.md#eud-628438).
- When a unit born in a reserved slot dies, the engine puts that slot back in the free list. Detach it back into the pool on the frame it actually enters the free list, or normal creation will take it.

## Caveats
- **The free list is sync state shared by all players.** Detaching and plugging the head, the tail and the slots' links must run identically for all players on the same frame, never behind a local value such as `getuserplayerid()`. The demo map picks scenes by keyboard, so it is only correct for single-player maps; in multiplayer maps, request plugging and promotion through sync conditions such as unit orders or positions.
- **N detached slots lower the normal creation limit to `1700 - N`.** With 16 detached, normal creation stops at 1,684 slots. Plugging is only for out-of-list (detached) slots; slots inside the list go through the promotion path, which detaches first. If a reserved unit's slot is not detached again after it dies, normal creation will use it.
- **Writing `0` to the head and tail makes it stick.** If detaching the last slot leaves both at `0`, they keep reading `0` even after the engine returns slots, until a non-zero slot address is written again. For slots waiting to be reclaimed, rebuild the head and tail every frame from the ends of that slot's link chain, then check free list membership. While the head reads `0`, draw on-screen text with `printAt` instead of `eprintf`, which creates a unit.
- **For 1 frame after removal the slot is in the dying list.** Right after `RemoveUnit` or a fast reclaim, the node is not yet in the free list even though its [Sprite](reference.md#cunit-0c) is `0`. Detaching it then corrupts the dying list, so reclaim or promote only after confirming it has entered the free list.
- **Fast reclaim shows a hallucination death puff instead of the death animation.** Set the hallucination bit right after `KillUnitAt`, before the death order first runs. Whether a unit whose death animation has already started is removed at once is not guaranteed.
