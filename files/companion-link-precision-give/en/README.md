# Handing Over Just One Unit from a Stack

## What the video shows
- `[J]`: out of nine red Marines packed in a 3×3 block, the middle one, a corner one, and then two at once are handed over in turn, and the remaining five follow one by one.
- `[K]`: five Marines and one SCV change hands at once, and pressing again brings the same six back. The three Marines set apart on the right stay put.
- `[L]`: a Dropship carrying eight Marines is handed over whole, then unloads right away.

## Concepts
```
 Dummy in an off-screen corner (different owner from the targets, invincible, no others of its type)
   ground building ── add-on field ───────────────▶ [target]                ② 1 unit
   Nydus Canal     ── exit field (+ add-on field) ─▶ [target] ([target 2])   ② 1–2 units
   Carrier         ── hangar head ──▶ [n1] ─▶ [n2] ─▶ … (next field per node) ③ 255 + 255
   transport       ── 8 load slots ──▶ passengers                            ④ 8 units
        │
        ▼ GiveUnits(1, dummy type, owner, location on the dummy, receiver)
 ① Transfer ── after the dummy, linked units move too, through the proper path with no type filter
        │
        ▼ same tick
   clear the link field → give the dummy back to its owner
```

### ① Shared principle — linked units follow the dummy
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
`GiveUnits` picks targets only by location and unit type, so handing over one unit out of a stack of the same type on one spot is hard. But the ownership transfer, after moving the dummy itself, also moves its linked units — add-on, Nydus exit, hangar units, loaded passengers — through the proper transfer path with no type filter.
- That path handles everything as stock: deselecting and leaving control groups, relinking the player unit list, supply, stats and vision updates, and taking the turret subunit ([Sub Unit](reference.md#cunit-70)) along.
- The hallucination, resource, interceptor and add-on filters apply only to the dummy itself; linked targets go straight down the proper path. Any of P1–P12 can receive.
- The transfer does nothing if the dummy's current owner is the receiver. So to hand units to the dummy's owner, first move the dummy to another slot, then give from that slot.

### ② Method A — building add-on field and Nydus exit field
A ground-building dummy carries the unit in its [Vulture - Spider Mines](reference.md#cunit-c0) field (the add-on field on buildings), and a Nydus Canal carries the unit in its [Resource - Resource Count](reference.md#cunit-d0) field (the paired exit field).
- Values written through EUD are used as real unit pointers in both fields for these types, and the transfer does not clear either field. So hooking, giving, clearing and giving back can repeat any number of times within one tick.
- A Nydus Canal using both the exit field and the add-on field hands over two units at once.

```eps
// Hook, give, clear in the same tick, give the dummy back
var srcHolder = holder;
if (dstPlayer == holder) {               // giving to the owner: move the dummy to bounce first
    dwwrite(bldg + 0xC0, 0);
    GiveUnits(1, bldgUid, holder, loc, bounce);
    srcHolder = bounce;
}
dwwrite(bldg + 0xC0, targetPtr);         // target in the add-on field
GiveUnits(1, bldgUid, srcHolder, loc, dstPlayer);
dwwrite(bldg + 0xC0, 0);                 // cleared in the same tick
if (dstPlayer != holder) GiveUnits(1, bldgUid, dstPlayer, loc, holder);
```

### ③ Method B — up to 510 units through a Carrier hangar chain
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)
Giving a Carrier or Reaver dummy walks the inner count ([Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)) starting from the Vulture - Spider Mines field and the outer count ([Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9)) starting from the [Building - Addon Building Type](reference.md#cunit-c4) field, following each node's Building - Addon Building Type field to the next node. With 255 inside and 255 outside, up to 510 units go in one call.
- Writing a pointer into a node's field requires the node to be an Interceptor or Scarab at that moment. Briefly switch its [Unit Type](reference.md#cunit-64) to `73` (Interceptor), write, then switch back.
- The last node's next field is not followed.
- In the same tick after the transfer, restore each node's next field with the same `73` swap. Buildings and workers hold an original integer there (a worker's harvest target position), so write the backup back bit for bit; Carriers, Interceptors and Scarabs get their original pointer back.

```eps
// Swap to Interceptor (73) only while writing the chain pointer
var origUid = wread(u + 0x64);           // Unit Type
wwrite(u + 0x64, 73);
dwwrite(u + 0xC4, _chainPtr[i + 1]);     // next node
wwrite(u + 0x64, origUid);
```

### ④ Method C — transport load slots
→ Concept card: [Current order](concepts/current-order.md)
Transports and Bunkers carry the valid passengers in the 8 slots starting at [Loaded Unit Index 1](reference.md#cunit-b0). These slots cannot be read or written through EUD, so passengers are loaded only with the stock boarding order ([Move/Enter Transport](reference.md#dat-orders-92)).
- Only types whose [Units.dat - Transport Space Provided](reference.md#eud-660988) is `1` or more can serve as dummies.
- Unloading in place right after the transfer: write the transport's [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a) into [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), clear [Order Target Unit](reference.md#cunit-5c), [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85) to `0`, then write `111` ([Unload Unit (Transport)](reference.md#dat-orders-111)) into [Main Order ID](reference.md#cunit-4d).
- Plugging passengers directly into a non-transport unit is covered separately in "A Relay Unit That Irradiates and Seizes 11 Units at Once".

### What goes along even in stock play
- A ground building that is constructing an add-on hands over the unfinished add-on ([Unit beingBuilt](reference.md#cunit-ec)) with it.
- A completed Refinery, Extractor or Assimilator hands over the worker harvesting gas inside it (that worker's Order Target Unit is the gas building and its order is gas harvesting, `83`).

## Caveats
- **Clear the link field in the same tick, right after `GiveUnits`, and keep the dummy invincible.** If the dummy dies with a pointer still in a link field, a Nydus Canal overwrites both exit fields and kills the linked target with it, and a building runs its add-on detach. If the target dies or its unit slot is reused, the leftover pointer points at the wrong unit. Turn on `0x04000000` (invincible) in the dummy's [Status Flags](reference.md#cunit-dc). → Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
- **Give the dummy a different owner from the targets and park it in a corner with no units of its type.** That way the count-1 condition of `GiveUnits` catches only the dummy. Keep the Carrier dummy without Interceptors. The demo parks its Supply Depot, Nydus Canal and Carrier dummies in off-screen corners, invincible and owned by P8.
- **Do not put the same unit twice in the chain target list.** Restore each node's next field in the same tick, right after the transfer.
- **Fill load slots only with stock orders.** Overlords need the transport upgrade, and hallucinated transports do not hand over passengers.
- **While the dummy goes back and forth, both players' supply and unit stats change briefly within the same tick and then return.** Global dat tables are only read.
