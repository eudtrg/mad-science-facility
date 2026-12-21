# A Mixed Fleet Commanded Through One Flagship Carrier

## What the video shows
- `[J]`: 24 mixed air units chained to one flagship Carrier all hit the same target right after the flagship is given it once. When the target goes down, fire shifts to the next enemy without another click, taking out three targets in a row.
- `[K]`: with no tech researched, one flagship target order fires the hero Battlecruiser's (Hyperion) Yamato Gun and the hero High Templar's (Tassadar) Psionic Storm together.
- `[L]`: five followers in the middle of the chain are shot down mid-battle and a new order still goes through cleanly; then the flagship explodes and the rest of the fleet stays alive.

## Concepts
```
 Flagship Carrier   in-hangar head = 0 · in count = 0 · out count = 1
   out-hangar head ──▶ follower1 ──▶ follower2 ──▶ … ──▶ follower24 ──▶ 0

 ① Chaining        ── each follower stores the next one, forming one list
        │
        ▼ Carrier attack order on the flagship
 ② Chain relay     ── before any range check, every follower gets its own attack order and the flagship's target
 ③ Auto-chaining   ── when the target dies, relays again to the next enemy within 8 tiles of the flagship
 ④ Hero spells     ── heroes with a spell in their attack order slot cast it without research
 ⑤ Safety guards   ── unlink dead followers · flagship death rescue · detach before giving · ground height
```

### ① Chaining — the Carrier's out-hangar becomes a fleet list
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md) · [Temporary unit type swap](concepts/type-swap.md)

On a Carrier, the [Building - Addon Building Type](reference.md#cunit-c4) field is the head of the chain of launched hangar units. It points at the first follower, each follower's same field points at the next, and the last one ends with `0`.
- Empty the flagship's inner hangar. Set its inner head, [Vulture - Spider Mines](reference.md#cunit-c0) on a Carrier, and [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) to `0`, and clear the five slots from [Build Queue 1](reference.md#cunit-98) to `228`. This blocks the Interceptor launch, build and hangar repair paths.
- Keep [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9) at `1` while the chain is not empty.
- To write a follower's field, switch its [Unit Type](reference.md#cunit-64) to Interceptor (`73`) inside the same trigger, write, and switch it right back.
- Units that use that field for their own purpose are refused: workers, buildings, Carrier/Gantrithor, Reaver/Warbringer, Interceptors, Scarabs, Pylons, nukes, Larvae, Eggs, Cocoons and Lurker Eggs.
- The engine's chain walk has no count limit; the script chains up to 64 units per flagship. The demo uses 24.

```eps
// Write follower u's next field: switch to Interceptor and back within the same tick
function writeChainNext(u, nextPtr) {
    if (isAliveUnit(u) == 0) return 0;
    var origUid = wread(u + 0x64);
    wwrite(u + 0x64, UID_INTERCEPTOR);
    dwwrite(u + 0xC4, nextPtr);
    wwrite(u + 0x64, origUid);
    return 1;
}
```

### ② Chain relay — one order on the flagship reaches everyone
→ Concept card: [Current order](concepts/current-order.md)

Put the target in the flagship's [Order Target Unit](reference.md#cunit-5c) and its position in [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a), zero [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85), then put [Attack (Carrier)](reference.md#dat-orders-53) in [Main Order ID](reference.md#cunit-4d).
- This order only checks that the target is valid, and calls the out-hangar relay once before any range check.
- The relay walks the chain from head to end with no count or distance limit and gives each follower its type's [Units.dat - Attack Unit Order](reference.md#eud-663320) along with the flagship's target. A Wraith gets a normal attack; a hero gets whatever spell order sits in that slot.
- After that, the flagship switches to [Attack Unit (Carrier)](reference.md#dat-orders-56). Players just right-click or attack-move with the flagship Carrier as usual.

```eps
function issueArmadaAttack(target, autoChain) {
    var st = dwread(flagship + 0xDC);
    if (autoChain != 0) dwwrite(flagship + 0xDC, st | ST_AUTO_TARGET);
    else dwwrite(flagship + 0xDC, st & ST_CLEAR_AUTO);
    dwwrite(flagship + 0x5C, target);                // target
    wwrite(flagship + 0x58, wread(target + 0x28));
    wwrite(flagship + 0x5A, wread(target + 0x2A));
    bwrite(flagship + 0x4E, 0);
    bwrite(flagship + 0x54, 0);
    bwrite(flagship + 0x85, 0);
    bwrite(flagship + 0x4D, ORDER_CARRIER_ATTACK);   // 53
    return 1;
}
```

### ③ Auto-chaining — on to the next enemy when the target dies
[Attack Unit (Carrier)](reference.md#dat-orders-56) persists while the inner and outer hangar counts add up to non-zero. That is why the out count is kept at `1`.
- If the auto-target bit `0x08000000` is on in the flagship's [Status Flags](reference.md#cunit-dc) when the target dies, the engine looks for the next enemy within the flagship's search radius (outer distance 256 pixels, 8 tiles, for a human-owned Carrier) and calls the relay again.
- With the bit at `0`, as with a plain right-click, the relay is not repeated when the target dies. The script sets or clears this bit explicitly when it issues an order.

### ④ Hero spells — cast together without research
Spell order handling does not look at the [SC Technologies Researched (0-23)](reference.md#game-de54) table; it only checks [Energy](reference.md#cunit-a2), range, cooldown and target conditions.
- Set a hero type's [Units.dat - Attack Unit Order](reference.md#eud-663320) to [Use Ability (Yamato Gun)](reference.md#dat-orders-113) or [Use Ability (Psionic Storm)](reference.md#dat-orders-142), and it receives that spell through the flagship relay and casts it without research.
- Only types with the hero bit `0x40` in [Units.dat - Advanced Flags](reference.md#eud-664080) may be changed. Changing a normal type makes even computer units cast spells freely. When done, restore the original value (normal attack, [Attack Unit (Normal)](reference.md#dat-orders-10)).

### ⑤ Safety guards — shoot-downs, flagship death, transfers, ground units
- **Unlink dead followers**: ordinary units do not drop out of a hangar chain on death. Each frame, at the start of trigger execution, remove dead followers and relink the chain; otherwise the relay reads an empty sprite and the game crashes.
- **Flagship death rescue**: when a Carrier dies, its launched hangar units get a self-destruct timer. With the out count at `1`, no more than the real number of followers, the timer only lands on the lead follower, and clearing that follower's [Remove Timer](reference.md#cunit-110) to `0` in the frame the flagship dies saves it.
- **Detach before giving**: right before handing the flagship over with `GiveUnits`, break the chain first. Otherwise the lead follower's ownership goes along.
- **Ground unit height**: a flagship spawned at the stock height 16 raises a relayed ground unit's sprite height to 15, and after a movement reset such as `MoveUnit` its [Movement State](reference.md#cunit-97) becomes air movement (`7`), so it flies over water and cliffs. Spawn flagships for ground armies only in a tick where the Carrier's [Units.dat - Elevation Level](reference.md#eud-663150) is `5` (child height 4), and restore 16 in the same tick.

## Caveats
- **Both tables changed are shared by all players.** The Carrier height and the attack order table apply to the whole type. Change the height only in the tick the flagship is created, and change attack orders only for hero types, restoring everything afterwards.
- **Run the chain cleanup every frame before other triggers.** If a dead follower stays in the chain for even one frame, the relay reads it and the game crashes.
- **Never set the out-hangar count above the real number of followers.** Drop it to `0` as soon as the chain is empty. Leaving it too high crashes the game when the flagship dies.
- **Do not chain units that use that field themselves.** Chaining anything on the refusal list breaks that unit's own link.
- **In multiplayer, run it from triggers that execute for every player.** It ran without desync in a two-window multiplayer test, and SD and HD behave the same.
