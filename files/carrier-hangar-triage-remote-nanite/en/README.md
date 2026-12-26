# Carriers That Heal Allies and Put Out Fires From Afar

## What the video shows
- `[J]` With 0 minerals, 0 gas and no SCVs, a distant Carrier formation repairs two burning Supply Depots and a Bunker. As their HP rises, the flames die down to smoke, and then the smoke goes out too.
- `[K]` Of six Dragoons, only the two badly hurt ones are healed first, up to 50 HP, while the rest wait. Raising the threshold to 100 heals all of them fully.
- `[L]` Three Carriers vanish from the map. One visible Carrier explodes and another is handed to a different player, yet the Dragoons and Bunker on the chain are unharmed. With no visible Carrier left, the two Dragoons heal fully and the burning Bunker is put out.

## Concepts
```
 Repair Carrier   in/out hangar counts 0 · all five build queue slots empty (0xE4) · secondary order 63
     │ chain head ──▶ Dragoon ──next──▶ Supply Depot ──next──▶ Bunker ──▶ 0
     ▼ every tick
 ① Chain repair       ── +0.5 HP to the first unit on the chain below the threshold
 ② Chain linking      ── relink every frame, only through units whose next field is safe to use
 ③ Threshold dial     ── Interceptor max HP = how far to heal; raised, it also puts out Terran building fires
 ④ Triple lock        ── hangar counts 0 → launch, chain destruction and ownership transfer all stop
 ⑤ Hidden list        ── repairs continue after the Carrier enters another Carrier's hangar and vanishes
```

### ① Chain repair — a Carrier with an empty queue heals the first wounded unit on its chain
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md), [Build queue](concepts/build-queue.md)

A Carrier's secondary order [Training (Subunit)](reference.md#dat-orders-63) enters its repair step (state 3) on its own when the current slot (pointed to by `CUnit+0xA4`) among [Build Queue 1](reference.md#cunit-98) to [Build Queue 5](reference.md#cunit-a0) is empty (`0xE4`). Normally this step repairs the Interceptors inside the hangar.
- The repair step does not check the in-hangar count ([Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)); it starts at the hangar chain head and follows the next links.
- It adds `+0.5 HP` (`0x80`) per tick to the first unit on the chain whose current [HP](reference.md#cunit-08) is below the Interceptor's [Units.dat - Max HP](reference.md#eud-662350) `[73]`, and clamps it to that unit's own type max HP.
- Hang Dragoons or buildings on the chain instead of Interceptors and those units get repaired, with no range limit and no resources or workers.
- When several Carriers point at the same chain head, the heal rate scales with the number of Carriers.

### ② Chain linking — only units whose next field is free can link
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

The chain head lives in the Carrier's [Vulture - Spider Mines](reference.md#cunit-c0) slot, and each node's next link lives in its [Building - Addon Building Type](reference.md#cunit-c4) slot. Both are shared slots whose meaning depends on the unit type: for a Carrier the first is the hangar head, for an Interceptor the second is the next hangar unit.
- To write a next link, the node's [Unit Type](reference.md#cunit-64) is set to Interceptor (`73`), the link is written, and the original type is restored in the same tick.
- Every frame the node list is scanned again, dropping dead nodes ([Main Order ID](reference.md#cunit-4d) `0` or [Sprite](reference.md#cunit-0c) `0`), buildings that are researching, upgrading or building an add-on, and (if enabled) fully healed nodes, then the remaining nodes are relinked. The last node's next link is `0`.
- Only units that do not otherwise use the next field can link to another node. Among buildings, only five kinds qualify: Supply Depot, Refinery, Barracks, Missile Turret and Bunker. Buildings that research, such as the Engineering Bay, go alone in the tail position whose next link is `0`.

```eps
function setNodeNextLink(u, nextPtr) {
    if (isSafeMultiChainNode(u) == 0) return 0; // only nodes that don't otherwise use the next field
    var origUid = wread(u + 0x64);
    wwrite(u + 0x64, UID_INTERCEPTOR);          // Unit Type: Interceptor (73)
    dwwrite(u + 0xC4, nextPtr);                 // next link
    wwrite(u + 0x64, origUid);                  // back to the original type in the same tick
    return 1;
}
```

### ③ Threshold dial — decide how far to heal, and put out Terran building fires
The value the repair step compares against is not the node's own max HP but the single Interceptor max HP entry. Changing it to `HP × 256` changes the heal threshold.
- With the threshold at 50 HP, only units below 50 are healed up to 50 and the rest are skipped. Raising it to 100 heals everyone fully. This gives triage that saves the worst-hurt units first.
- The stock value `40 HP` (`10240`) is below the line where Terran buildings burn. To repair buildings, raise it to at least the building's target HP.
- A completed Terran building at 33% displayed HP or less burns `20/256 HP` every frame. One Carrier heals `128/256 HP`, so the net gain is `108/256 HP`.
- The engine's HP-increase routine also refreshes a completed building's damage overlay, so [Building Overlay State](reference.md#cunit-a7) climbs step by step and the building goes from flames → smoke → clean.

### ④ Triple lock — pin the hangar counts at 0
Interceptor launches, chain destruction of hangar units when the Carrier dies, and hangar units following a `GiveUnits` transfer are all loops that run as many times as [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) and [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9) say. Locking both at `0` blocks all three side effects at once. So when a chained Carrier explodes or is handed to another player, the linked allies are neither harmed nor transferred.

```eps
function initRepairCarrier(carrier) {
    clearBuildQueue(carrier);            // Build Queue 1-5 = 0xE4: no Interceptor production, enters repair step
    dwwrite(carrier + 0xC0, 0);          // chain head
    dwwrite(carrier + 0xC4, 0);
    bwrite(carrier + 0xC8, 0);           // In Hangar Count
    bwrite(carrier + 0xC9, 0);           // Out Hangar Count
    bwrite(carrier + 0xCA, 0);
    bwrite(carrier + 0xA6, ORDER_TRAIN_FIGHTER); // Secondary Order ID: 63
    return 1;
}
```

Every frame the five queue slots, both hangar counts and [Secondary Order ID](reference.md#cunit-a6) `63` are checked again and restored if anything slipped. Initialization also clears the [Building - Larva Spawn Timer](reference.md#cunit-ca) slot to `0`.

### ⑤ Hidden list — a Carrier that left the map keeps repairing
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

Carriers cannot board transports, but they can return into another Carrier's hangar the way an Interceptor does. Create a temporary host Carrier at the same spot as the Carrier to hide, and link them like this.
- Host: [Main Order ID](reference.md#cunit-4d) [Nothing 2 (Normal)](reference.md#dat-orders-23), next link = the Carrier to hide, out-hangar count `1`.
- Carrier to hide: chain head = host, [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85) `0`, main order [Return To Parent (Interceptor)](reference.md#dat-orders-69). Both get invincible (`0x04000000`) set in [Status Flags](reference.md#cunit-dc).
- The Carrier flies into the host and moves to the hidden list at [Hidden Unit List Head](reference.md#eud-628428) with no sound or animation. The host gets pushed away by collision, so the Carrier has to catch up; it takes about 35–45 frames per Carrier.
- Once it is confirmed in the hidden list, clear the host's chain fields and hangar counts and remove the host around its [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a). The hidden Carrier's main order is set back to [Nothing 2 (Normal)](reference.md#dat-orders-23).

Units in the hidden list still run their secondary order every frame, so the hidden Carrier keeps up chain repair while invisible and invulnerable.

```eps
function beginHideCarrier(carrier, hostCarrier) {
    bwrite(hostCarrier + 0x4D, ORDER_NOTHING);   // host: Main Order ID 23
    dwwrite(hostCarrier + 0xC4, carrier);        // hang the Carrier to hide in the host's hangar
    bwrite(hostCarrier + 0xC9, 1);               // host Out Hangar Count = 1
    dwwrite(carrier + 0xC0, hostCarrier);        // parent to return to = host
    bwrite(carrier + 0x4E, 0);
    bwrite(carrier + 0x54, 0);
    bwrite(carrier + 0x85, 0);
    bwrite(carrier + 0x4D, ORDER_RETURN_PARENT); // Main Order ID 69
    return 1;
}
```

## Caveats
- **The threshold is the max HP of every Interceptor on the map.** The Interceptor's [Units.dat - Max HP](reference.md#eud-662350) `[73]` is a fixed entry in a global table shared by all players, so while the threshold is raised, real Interceptors' max HP changes too. Do not mix with real Interceptors, or restore the stock `10240` (`40 HP`) when done.
- **Do not put a unit whose max HP is below the threshold at the front of the chain.** It is always "below the threshold", so it gets healed and clamped every frame forever and the nodes behind it never get a turn. Build chains from units with the same max HP, or enable automatic removal of fully healed nodes.
- **Do not use research, upgrade or add-on buildings as middle nodes.** While working, these buildings write an integer into the next-link slot, and following the chain would read it as a pointer and crash. Put them alone in the tail position, and detach them from the chain right before research, an upgrade or an add-on starts.
- **Some units are never chained.** Workers, Carriers, Reavers, Interceptors, Scarabs, Pylons, Nuclear Silos, Nydus Canals and Vultures are not accepted as nodes. Keep the repair Carrier's queue empty so it cannot build Interceptors.
- **Hide one Carrier at a time, and remove the host only after the hidden-list entry is confirmed.** It takes about 35–45 frames each, so removing the host on the next tick is too early. Every write here is game state, so run it outside any local branch on every client.
