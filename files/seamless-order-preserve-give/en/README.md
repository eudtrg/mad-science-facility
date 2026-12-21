# Units That Keep Going When Ownership Changes

## What the video shows
With a beacon in the middle of the screen as the divider, the left side uses plain `GiveUnits` and the right side uses this technique to hand units from red (P1) to blue (P2) on the same tick.

- `[J]`: A marching Marine and an SCV mining minerals are handed over. On the left they stop on the spot; on the right they keep walking to the same destination and keep mining the same mineral patch.
- `[K]`: Two Barracks training Marines are handed over at about 40% progress. On the left production is cancelled; on the right it continues with the same time left and a blue Marine comes out. For easier viewing, Marine build time is cut to about 4 seconds during this scene only.
- `[L]`: Out of 5 red Marines marching together, the middle one is handed over, and one more on each press. Neither the handed-over Marines nor the rest break stride.

## Concepts
```
 GiveUnits ownership transfer
   ├─ grounded-building bit on → clear build queue · destroy unit in progress · cancel research/upgrade   ◀ ② turn the bit off briefly
   ├─ drop selection/groups · relink player list · unit counts/supply · color · carry the turret along
   └─ at the very end: completed + in-transport bit off → reset orders to default idle                   ◀ ① turn the bit on briefly

 ③ Hidden first-slot unit ── stays with the old owner, so hand it over once more the same way
 ④ One chosen unit        ── hook the target to a dummy ground building's add-on slot and hand over just that one
```

### ① The order reset gate — turn the in-transport bit on for one tick
→ Concept card: [Current order](concepts/current-order.md) · [Unit status and advanced flags](concepts/unit-flags.md)
The ownership transfer finishes dropping selection and groups, relinking the player unit list, counting units and supply, sprite color and carrying subunits like the Siege Tank turret, and only at the very end resets orders to default idle.
- The reset happens only for completed units whose [Status Flags](reference.md#cunit-dc) in-transport bit (`0x40`) is off. Across the whole transfer path, this is the only place that checks the bit.
- Hand the unit over with the bit on and only the reset is skipped; the rest of the cleanup finishes as stock. [Main Order ID](reference.md#cunit-4d), [Main Order State](reference.md#cunit-4e), [Order Target X](reference.md#cunit-58)/[Y](reference.md#cunit-5a) and [Order Target Unit](reference.md#cunit-5c) stay, so next frame's order processing continues at the same step.
- So a moving unit keeps heading to the same destination, a worker continues its [Move to Harvest Minerals](reference.md#dat-orders-85) / [Harvesting Minerals](reference.md#dat-orders-87) step, and an attacking unit keeps running [Attack Unit (Normal)](reference.md#dat-orders-10).

```eps
// Turn the in-transport bit on only for completed units; return the original flags (0 = nothing changed)
function beginPreserveOrder(u) {
    const orig = dwread(u + 0xDC);
    if ((orig & 0x01) == 0) return 0;  // completed bit
    dwwrite(u + 0xDC, orig | 0x40);    // in-transport bit
    return orig;
}
// Same tick: set the bit → hand over → restore only the in-transport bit
    const saved = beginPreserveOrder(target);
    _giveLinked(dummyBldg, target, dstPlayer, locId);
    endPreserveOrder(target, saved);
```

### ② The production cancel block — turn the grounded-building bit off briefly
→ Concept card: [Build queue](concepts/build-queue.md)
Handing over a building with the grounded-building bit (`0x02`) on clears its build queue, destroys the unit in progress and cancels research and upgrades just before the transfer. With the bit briefly off, that whole block is skipped and the working animation does not break. Unit and supply counting does not check this bit, so the counts stay consistent.
- For a training building, turn `0x02` off and `0x40` on in [Status Flags](reference.md#cunit-dc), hand it over, then restore only those two bits on the same tick.
- Whether it is training a unit is checked by [Secondary Order ID](reference.md#cunit-a6) being [Train (Normal)](reference.md#dat-orders-38) (`38`).
- It is refused if the [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) cell, which buildings use for the research type, is not `44` (none), if the [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9) cell, used for the upgrade type, is not `61` (none), or if the secondary order is [Build Add-On](reference.md#dat-orders-37).

### ③ The hidden first-slot unit — hand it over once more the same way
On the first frame of production the engine creates a hidden, unfinished unit owned by the building's owner at that time, hooks it to [Unit beingBuilt](reference.md#cunit-ec), and counts the time down on that unit's [Remaining Build Time](reference.md#cunit-ac), not the building's. When it finishes, it comes out as that unit's owner, so handing over only the building leaves the first Marine with the old owner.
- Hand the hidden unit over once more the same way and the total unit count and supply move to the new owner. It is unfinished, so completed counts and orders are untouched.
- Later slots are created for the new owner from the start.

### ④ One chosen unit — hook it to a dummy building's add-on slot
A location `GiveUnits(1, …)` hands over just one matching unit, but when units of the same type overlap in the box, there is no choosing which one goes. So to hand over one specific unit from a squad walking in a tight group, hook the target to a dummy ground building's add-on slot (the [Vulture - Spider Mines](reference.md#cunit-c0) cell) for one tick and hand over the dummy.
- The unit in the add-on slot goes straight into the real transfer with no type check, so the bit toggles on the target take effect as is. Neighbouring units are not caught by the box, so their orders and owner stay the same.
- Give the dummy invincibility (`0x04000000`) in [Status Flags](reference.md#cunit-dc) so the target is never dragged into the dummy's death cleanup. Right after the transfer, clear the add-on slot to `0` and return the dummy to its owner.
- If the receiver is the dummy's owner, first move the dummy to P7 (P8 if the dummy is P7), then hand it over.

## Caveats
- **Build queues for units only.** A building doing research or an upgrade could end up with its progress record and the building owned by different players if the cancel is skipped, so it is refused. Buildings constructing an add-on and unfinished buildings are refused too. Carrier and Reaver hangar queues are always cleared on transfer regardless of the bit, so leave them out.
- **Some processing is skipped while the grounded-building bit is off.** Protoss buildings skip the power grid recalculation on transfer, and add-ons attached to the target building do not follow. When handing over with the dummy, leave the dummy's grounded-building bit alone and change only the target's.
- **Targets that become friendly are released.** For orders that attack a target with a weapon, if the new owner and the target are allied or the same side after the transfer, the engine releases the target normally. Only hostile targets are kept.
- **Restore the bits in pairs within the same tick.** A leftover bit opens paths that treat the unit as loaded in a transport or as not a building. When restoring, put back only the bits you changed and let the other status bits follow the transfer's result.
- **Place the dummy, owned by a different player than the target, in a corner with no units of the same type.** No global DAT is written. While the dummy moves between the receiver and its owner, both players' supply and unit counts change briefly within the same tick and then return.
