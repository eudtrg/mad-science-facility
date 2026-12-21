# An Enemy Faction That Defects When Its King Is Reached

## What the video shows
The red Zealot in the middle is the scout. The teal side on the left is a control group where only the front Marine has the rescuable idle order; the blue side on the right is a base with a king Fenix. The on-screen text counts the units that switched on each side.

- `[J]` sends the Zealot to the left Marine, and only that one Marine switches (1 of 5).
- `[K]` sends the Zealot to the king on the right, and 12 units switch at once: Tank and Goliath (turrets included), the Bunker and the Marines inside, Barracks, Supply Depot, SCV and Marines. Their color also turns red. The king, now allied, walks out again.

## Concepts
```
 ① Rescuable idle order ── every 9 frames, look for a human player's unit in a ±64 px box
        │ found
        ▼
 ② Three conditions     ── completed · grounded building · resource depot
        │                  if any is missing, only the king itself switches
        │                  ③ a non-building king gets the grounded bit and research field set first
        ▼ all three true
 ④ Whole-faction handover ── walk the old owner's unit list in one tick and hand over everything
                             team color stays, so match it separately if needed
```

### ① Rescuable idle order — waiting for an ally
→ Concept card: [Current order](concepts/current-order.md)
Order 161 ([Idle (Rescuable)](reference.md#dat-orders-161)) is the idle order campaign rescuable units use. Every 9 frames it scans for units whose collision box overlaps a ±64 px box around its center (128×128 px), looking for one whose owner's [Player Type](reference.md#player-08) is human (`2`).
- It never checks whether the king's own owner is a rescuable player. So it works on hostile computer (`1`), rescuable (`3`) and neutral (`5`) factions alike.
- The faction goes to the owner of the first human unit found in that scan's results. Who entered the box first is not recorded.
- Setting [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85) to `0` when arming it makes the scan start on the very next frame instead of waiting for the 9-frame cycle.

```eps
bwrite(u + 0x54, 0);   // Main Order Timer: first scan right away
bwrite(u + 0x85, 0);   // Order Queue Timer: run on the next frame
bwrite(u + 0x4D, 161); // Idle (Rescuable)
```

### ② Three conditions — alone or the whole faction
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Once it finds a human unit, the engine checks the king for three conditions.
- **Completed**: `0x01` of [Status Flags](reference.md#cunit-dc). Even with the completed bit off, a Lair, a Hive, and a Hatchery morphing into a higher building pass this check.
- **Grounded building**: `0x02` of [Status Flags](reference.md#cunit-dc).
- **Resource depot**: `0x1000` of the type's [Units.dat - Advanced Flags](reference.md#eud-664080).

If any is missing, only the king itself switches. If all three hold, every unit of the old owner is handed over. Using a building that is already a resource depot as the throne, such as a Command Center (`106`), Nexus (`154`) or Hatchery (`131`–`133`), needs no global data change at all. Other ground buildings just get the resource depot bit added.

### ③ Non-building king — grounded bit and research field
To use a non-building unit such as Fenix as the king, set the grounded building bit `0x02` in its [Status Flags](reference.md#cunit-dc). That alone causes two problems.
- Non-buildings leave their research and upgrade field ([Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) and the byte after it) at `0`. Once grounded, the selection panel and death handling read this as "tech 0 and upgrade 0 in progress" and give a bogus refund. So write the "none" values, tech `44` and upgrade `61` (`0x00003D2C`).
- But EUD writes to this field are ignored if that unit type's building bit (`0x01`) is off. Within one frame, briefly set the building bit in [Units.dat - Advanced Flags](reference.md#eud-664080), write the field and restore it right away, keeping only the resource depot bit `0x1000`.
- Arming and restoring never call a new animation, so no rock (the stock "missing animation" marker) appears.

```eps
if ((status & 0x02) == 0) {                 // non-building king
    dwwrite(datAddr, datFlags | 0x1001);    // briefly set the building bit so the write goes through
    dwwrite(u + 0xC8, 0x00003D2C);          // tech 44 / upgrade 61 = none
    dwwrite(datAddr, datFlags | 0x1000);    // restore the building bit, keep resource depot
    dwwrite(u + 0xDC, status | 0x02);       // grounded building
} else if ((datFlags & 0x1000) == 0) {
    dwwrite(datAddr, datFlags | 0x1000);    // plain ground building: add resource depot only
}
```

### ④ Whole-faction handover — one-tick loop and team color
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
With all three conditions true, the engine walks the old owner's player unit list to the end within one tick. It saves each unit's [Next Player Unit](reference.md#cunit-6c) before passing the unit to the engine's ownership transfer, so the walk does not break as the list changes.
- The transfer handles detaching AI towns and guards, recounting supply and score, clearing combat targets, recalculating pylon power, carrying turret subunits along, reapplying upgrades and switching bunker passengers to [Guard (Bunker)](reference.md#dat-orders-5). Tank and Goliath turrets, troops inside bunkers, add-ons, pylon power grids and enemy bases run by an AI script all come over safely.
- Following the campaign rescue design, stock Order 161 only changes ownership and the selection circle and leaves the sprite's team color ([Player ID](reference.md#csprite-0a)) alone. Units keep their old color right after switching.
- To match the ally's color, right after the switch walk from the new owner's [firstPlayerUnit[0..11]](ref:eud-6283f8) along [Next Player Unit](reference.md#cunit-6c) and write the new owner's number to each sprite's Player ID. Turrets and bases change within one tick.

```eps
function syncFactionColors(player) {
    var u = dwread(0x6283F8 + player * 4);   // that player's first unit
    var sp = 0;
    var guard = 0;
    while (u != 0 && guard < 1700) {
        sp = dwread(u + 0x0C);               // Sprite
        if (sp != 0 && bread(sp + 0x0A) != player) bwrite(sp + 0x0A, player);
        u = dwread(u + 0x6C);                // Next Player Unit
        guard += 1;
    }
}
```

## Caveats
- **The resource depot bit is shared by all players.** Grounded units of a type with this bit become, for every player, a worker drop-off point, a no-build zone within 3 tiles of resources and a main-base candidate for computer AI. Restoring [Units.dat - Advanced Flags](reference.md#eud-664080) and the non-building king's grounded bit with `restoreKingAfterDefection()` right after the switch lifts the global side effects and the king's movement restriction at once.
- **Do not arm units owned by a human player.** The scan box includes the king itself, so a human-owned king triggers on itself immediately. On maps with two or more human players, the owner of the first human unit found in the scan results takes the faction.
- **Choose the king type carefully on multiplayer fog maps.** A unit with the grounded bit runs its `Init` script only on that player's screen when it fades into fog. Prefer non-building kings with no randomness in `Init` and a small placement size (Fenix `77`, Zealot `65`, Zeratul `75`, Dark Templar `74`, flag `215` and so on) or plain ground buildings (Command Center, Nexus, Hatchery, beacons and so on).
- **Do not use non-buildings that share the overlapping field as kings.** When a grounded unit dies with a nonzero [Vulture - Spider Mines](reference.md#cunit-c0) field, the engine mistakes it for an add-on. So `canArmFactionDefection()` rejects workers, Vultures, hangar units like Carriers and Reavers, air units and turret subunits. It also rejects units that are dead, unfinished, burrowed, loaded, or under Lockdown, Stasis or Maelstrom.
- **Enemy building work in progress stops.** Buildings that were constructing, warping, researching or upgrading get overwritten with an idle order when they switch, and the work stops. A building destroyed mid-research or mid-upgrade may refund the new owner.
