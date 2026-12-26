# Shift-Queued Siege, Burrow and Spells

## What the video shows
- One Siege Tank moves, has Siege Mode Shift-queued and sieges the moment it arrives. The other fires at a Pylon in siege mode, gets an unsiege Shift-queued, returns to tank mode as soon as the Pylon falls, moves forward and sieges again.
- Two Lurkers and four Zerglings are sent to an ambush line and Shift+Burrow is pressed; each burrows as it arrives.
- A Vulture Shift-queues three Spider Mines in a row and then pulls out, and a High Templar casts Psionic Storm twice and then falls back.

## Concepts
```
 Shift + command card button (siege · unsiege · burrow · mine · spell)
        │  the client already puts the Shift state into the command packet
        ▼
 ① Queueable flag   ── 0 overwrites the current order, 1 appends it to the queue
        │
        ▼ frame the previous order finishes
    the engine pops and runs the next queued order

 ② Highlight icon   ── only a value other than 0xFFFF raises the queue count and applies the limit of 8
```

### ① Queueable flag — a one-byte lock on the receiving side
→ Concept card: [Current order](concepts/current-order.md)

Command card button handling reads the Shift state and puts it into the command packet's queue byte even for instant buttons such as siege, unsiege and burrow. Targeted Spider Mines and spells carry it the same way when the ground or a unit is clicked. The block is on the receiving side.
- Even with a queue byte of `1`, the sync command handler overwrites the current order at once if that order's [Orders.dat - Can Be Queued](reference.md#eud-665700) is `0`.
- Set it to `1` and new orders stack up in the standard order queue; in the frame the previous order finishes, the engine pops and runs the next one. Commands travel as standard sync packets, so single player, multiplayer and replays behave the same.
- Targets are [Siege Mode](reference.md#dat-orders-98), [Tank Mode](reference.md#dat-orders-99), [Burrow](reference.md#dat-orders-116), [Place Spider Mine](reference.md#dat-orders-132) and 19 stock spells: [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Defensive Matrix)](reference.md#dat-orders-141), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Plague)](reference.md#dat-orders-144), [Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Use Ability (Ensnare)](reference.md#dat-orders-146), [Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability  (Lockdown)](reference.md#dat-orders-115), [Use Ability (Hallucination)](reference.md#dat-orders-148), [Use Ability (Recall)](reference.md#dat-orders-137), [Use Ability (Restoration)](reference.md#dat-orders-180), [Use Ability (Disruption Web)](reference.md#dat-orders-181), [Use Ability (Mind Control)](reference.md#dat-orders-182), [Dark Archon Meld](reference.md#dat-orders-183), [Use Ability (Feedback)](reference.md#dat-orders-184), [Use Ability (Optical Flare)](reference.md#dat-orders-185), [Use Ability (Maelstrom)](reference.md#dat-orders-186).

### ② Highlight icon — the partner that keeps the limit of 8
The queue registration routine raises the unit's [Order Queue Count](reference.md#cunit-84) by 1 only when [Orders.dat - Highlight Button](reference.md#eud-664ec0) is not `0xFFFF`. The unit stops accepting orders only when this count reaches 8, so an order with an empty highlight icon stacks with no per-unit limit.
- Siege (`245`), unsiege (`246`) and burrow (`259`) have valid IDs in the stock data, so only the queueable flag is needed.
- Spider Mine, Psionic Storm, Irradiate, Stasis Field, Plague, Dark Swarm, Ensnare and Recall — 8 orders — are `0xFFFF` in the stock data. Write a valid ID such as `230` for them as well, and the per-unit limit of 8 works normally.

```eps
function enableOrderShiftQueue(ord, guardIcon) {
    if (ord >= 189 || ord == 111) return 0;   // leave out the unload order (111)
    if (originalsSaved == 0) saveOriginals();
    bwrite(ORDERS_QUEUEABLE + ord, 1);        // Can Be Queued
    if (wread(ORDERS_HIGHLIGHT + ord * 2) == 0xFFFF && guardIcon != 0xFFFF) {
        wwrite(ORDERS_HIGHLIGHT + ord * 2, guardIcon); // Highlight Button: 230
    }
    return 1;
}
```
At map start, back up both values for all 189 orders with `saveOriginals()` and call `enableNativeShiftQueue()` once. No per-frame trigger is needed. To revert, `disableNativeShiftQueue()` restores all 189 to their original values.

### Orders that chain and orders that do not
Some transformations clear the remaining queue when they finish, so the result depends on direction.
- Works: move → Shift+siege, siege target fire → Shift+unsiege (unsieges the moment the target dies), late in the siege transform → Shift+unsiege, move → Shift+burrow, Shift+Spider Mine/spell ↔ Shift+move/attack in every direction.
- Does not work: siege → Shift+move/attack (finishing the siege clears interruptible queued orders after it), burrow → Shift+move (finishing the burrow clears them), Shift+unburrow (the unburrow packet does not read the Shift byte), Shift-queuing while in burrowed idle ([Idle (Burrowed)](reference.md#dat-orders-117)), and Shift+move straight from the Siege Tank state mid-unsiege (it stays an immobile type until just before the unsiege ends).

## Caveats
- **Both tables are shared by the whole map.** [Orders.dat - Can Be Queued](reference.md#eud-665700) and [Orders.dat - Highlight Button](reference.md#eud-664ec0) apply to every player and every unit using that order. When a stage change needs the original rules back, revert with `disableNativeShiftQueue()`.
- **Do not leave the highlight icon empty.** Turning on only the queueable flag for an order whose stock value is `0xFFFF` removes the per-unit limit of 8. Once global order pool usage reaches 90%, the engine stops accepting new orders, and at that point other units stop taking any commands too. Always write a valid icon ID alongside.
- **Leave out the unload order.** Order 111 ([Unload Unit (Transport)](reference.md#dat-orders-111)) is used not only by Bunkers but also by transports unloading after a move ([Move&Unload Unit (Transport)](reference.md#dat-orders-112)), so it is excluded from this unlock.
- **Instant buttons need a Shift+click on the command card.** The client ignores keyboard hotkeys such as `Shift+O`. Shift+left-click the button in slot 7 for siege and unsiege, and slot 9 for burrow.
