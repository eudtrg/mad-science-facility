# Map-Wide Skillshots for a Manaless Marine

## What the video shows
A Marine with no energy bar has three skill buttons, `[W]`, `[E]` and `[T]`, on its command card.

- `[J]`: With the stock targeting cursor it clicks an Ultralisk, empty ground and the unexplored black fog on the right in turn. The Marine stays put, and each clicked spot bursts and drops nearby enemies.
- `[K]`: While moving, `Shift+W → Shift+E → Shift+T` queues three skills, and after the Marine arrives they go off one by one in the queued order.

## Concepts
```
 ① Button and cursor     ── tech energy 0 + Use Tech button → a 0-energy unit opens the stock targeting cursor
        │  click (unit · empty ground · black fog, Shift queue included)
        ▼
 ② Order table setup     ── fogged buildings treated as ground · requirement passes at once · queueing allowed → sent as a standard command
        │
        ▼ when the unit gets the skill order
 ③ Split-range weapon    ── max range covers the map, so no walking;
        │                   min range can never be met, so no stock spell fires
        ▼ trigger
 ④ Harvest and next      ── read target position and unit, park the order, then pop the next queued order with a signal bit
```

### ① Button and cursor — a 0-energy unit opens the targeting cursor
→ Concept card: [Command card](concepts/button-set.md)
- The stock Use Tech button action (`UseTech`) does not check whether the tech is researched or whether the unit is a caster. It only compares [Techdata.dat - Energy Cost](reference.md#eud-656380) with the unit's energy. Set it to `0` and even a Marine with no energy bar opens the stock targeting cursor.
- Point the Marine's [s_button Offset](reference.md#eud-5187e8) row at a 6-button array (move, stop, attack plus three skills) built in an unused button array slot, then write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the card at once.
- There are 15 tech/order pairs that work the same way: [Use Ability  (Lockdown)](reference.md#dat-orders-115), [Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Use Ability (Parasite)](reference.md#dat-orders-120), [Use Ability (Spawn Broodling)](reference.md#dat-orders-121), [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Plague)](reference.md#dat-orders-144), [Use Ability (Consume)](reference.md#dat-orders-145), [Use Ability (Ensnare)](reference.md#dat-orders-146), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Restoration)](reference.md#dat-orders-180), [Use Ability (Disruption Web)](reference.md#dat-orders-181), [Use Ability (Optical Flare)](reference.md#dat-orders-185), [Use Ability (Maelstrom)](reference.md#dat-orders-186). You pick skills from this list for the card; the demo puts Dark Swarm, EMP and Psionic Storm on `[W]`, `[E]` and `[T]`.

### ② Order table setup — any click goes out as a standard command
→ Concept card: [Requirement table](concepts/unit-reqs.md)

Set seven Orders.dat fields for each order used as a skill.
- [Orders.dat - Obscured Order](reference.md#eud-665400) `0xBD`: sends clicks on a building image left in the fog as ground clicks.
- [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `0`: skips the weapon's target-type limits, so both ground and units are accepted.
- [Orders.dat - Can Be Queued](reference.md#eud-665700) `1`: the order can be queued with `Shift` while moving.
- [Orders.dat - Energy Technology](reference.md#eud-664e00) `0x2C` (no tech): command validation checks the order requirement table instead of a tech requirement. With [Orders.dat - Dat Requirement Offset](reference.md#eud-665580) at `3`, it points at a spot in [Order Req Data](reference.md#eud-514cf8) that is immediately the `0xFFFF` terminator, so every non-hallucinated unit passes with no research or unit-type limit.
- [Orders.dat - Highlight Button](reference.md#eud-664ec0) gets an icon number other than `0xFFFF`. Without it, the queue count [Order Queue Count](reference.md#cunit-84) does not update properly.
- [Orders.dat - Targeting](reference.md#eud-665880) `121`: ties the range check to the split-range weapon in ③.

```eps
function setupSkillOrder(ord, tech, icon) {
    wwrite(TECH_ENERGY + tech * 2, 0);   // tech energy 0
    bwrite(ORD_WEAP_TGT + ord, 0);       // no target-type limits
    bwrite(ORD_QUEUE + ord, 1);          // allow Shift queueing
    bwrite(ORD_WEAPON + ord, 121);       // split-range weapon
    bwrite(ORD_TECH + ord, 0x2C);        // order requirement table instead of tech
    wwrite(ORD_HILITE + ord * 2, icon);  // icon so the queue count updates
    wwrite(ORD_REQ + ord * 2, 3);        // requirement that ends at once
    bwrite(ORD_OBSCURED + ord, 0xBD);    // fogged buildings click as ground
}
```

### ③ Split-range weapon — no walking and no stock spell
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

The unused weapon `121` gets two separate ranges: [Weapons.dat - Maximum Range](reference.md#eud-657470) `0x7FFF` and [Weapons.dat - Minimum Range](reference.md#eud-656a18) `0x7FFFFFFF`. Both are entry 121 of the weapon tables (min range `0x656BFC`, max range `0x657654`).
- All 15 skill orders go through the same spell handler, which checks the linked weapon's range first.
- A click on a visible unit or on ground passes the max range check at once, so the caster stops where it is (0 px moved).
- A click in black fog sets a movement target first. The trigger clears that movement in the same frame in ④ to keep it at 0 px.
- The min range check that follows always fails. That blocks the stock spell launch, the energy deduction and the cast animation (the cause of "rocks" when a missing animation is called).

### ④ Harvest and next — keep the position and chain the Shift combo
→ Concept card: [Current order](concepts/current-order.md)
- The trigger looks for a unit whose [Main Order ID](reference.md#cunit-4d) is one of the 15 skill orders and whose [Main Order State](reference.md#cunit-4e) is not `2`. [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a) hold the clicked position; [Order Target Unit](reference.md#cunit-5c) holds the clicked unit (`0` for empty ground).
- Clean up the movement fields: set [Target Pos X](reference.md#cunit-10)/[Target Pos Y](reference.md#cunit-12) and [Next Movement Waypoint X](reference.md#cunit-18)/[Next Movement Waypoint Y](reference.md#cunit-1a) to the current position ([Position X](reference.md#cunit-28)/[Position Y](reference.md#cunit-2a)), set [Target Unit](reference.md#cunit-14) and [Current Speed 1](reference.md#cunit-38) to `0`, and clear the `0x12` bits of [Movement Flags](reference.md#cunit-20).
- Write state `2`, clear bit `0x02` of [Order Signal](reference.md#cunit-4f) and clear the target unit, and the unit sits in the do-nothing wait branch near the start of the spell handler.
- When your effect is done, set `0x02` in [Order Signal](reference.md#cunit-4f) and the engine itself pops the next queued order from the Shift queue.

```eps
function harvestSkillshot(u) {
    if (bread(u + 0x4E) == 2) { return 0; }        // already parked
    const ord = bread(u + 0x4D);
    if (isCatalogOrder(ord) == 0) { return 0; }
    lastX = wread(u + 0x58);                       // clicked position
    lastY = wread(u + 0x5A);
    lastTargetPtr = dwread(u + 0x5C);              // clicked unit (0 for ground)
    stopMoveFields(u);                             // clear fog-click movement
    bwrite(u + 0x4E, 2);                           // wait state
    bwrite(u + 0x4F, bread(u + 0x4F) & 0xFD);
    dwwrite(u + 0x5C, 0);
    return ord;
}

function popNextOrder(u) {
    bwrite(u + 0x4F, bread(u + 0x4F) | 2);         // pop next queued order
}
```

## Caveats
- **The tables used are shared by the whole map.** Weapon 121's two ranges, the tech energy costs, the seven order fields, the button array and the Marine's button set row apply to every player and to every unit of those techs, orders and unit types. The stock spells of orders and techs turned into skillshots cannot be used anywhere on the map, and the setup must run identically for all players.
- **Restore the order requirement offset to `3` every frame.** When the first move or attack command reaches order requirement handling, lazy initialization can overwrite [Orders.dat - Dat Requirement Offset](reference.md#eud-665580).
- **Read the queue depth only from [Order Queue Count](reference.md#cunit-84).** [Order Queue Head](reference.md#cunit-74) is a field you must not read.
- **For fog clicks, clean up only the movement fields listed above.** Leave the other internal path fields alone.
- **A command card has 9 slots.** The 15 pairs are a list to pick from; one card holds as many skills as fit after move, stop and attack.
