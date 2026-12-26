# Friendly Casters That Cast on Their Own

## What the video shows
One screen split into five zones: High Templar top left, Battlecruiser top right, Science Vessel in the middle, Arbiter bottom left, Defiler bottom right. The on-screen text shows the click count and how many times each spell was cast.

- In the first scene (`Vanilla OFF`), with 0 clicks, none of the five casters casts anything.
- With the technique on (`AutoCast ON`), still at 0 clicks, Psionic Storm, Yamato Gun (on a Missile Turret and an Ultralisk), Defensive Matrix (on a wounded Zealot), Irradiate (on an Overlord and a Drone), Stasis Field and Plague go off one after another in each zone.
- A newly created Arbiter casts Stasis with its cloaking field still on (`Cloak:ON`).

## Concepts
```
 ① Three default orders ── set Human Init · Idle Order · Computer Init to 160 (Guard (Computer))
        │
        ▼ every 9 frames
 ② Computer guard order ── calls the built-in AI spell logic without asking the player type
        │                   no spell to cast → 156 (Script (Computer)) → back to 160
        ▼
 ③ Spell conditions     ── energy · tech tables · target rules met → caster's own spell order
        │                   units with no AI leave no global cast cooldown, so casts chain
        ▼
 ④ Arbiter exception    ── leave Human Init at 130 to keep the cloaking field
```

### ① Three default orders — binds the caster to the computer guard order
→ Concept card: [Current order](concepts/current-order.md)
For each caster type, set three default order fields to `160` ([Guard (Computer)](reference.md#dat-orders-160)).
- [Units.dat - Human Init Action](reference.md#eud-662268): the order a newly spawned human unit gets. It enters 160 the moment it spawns.
- [Units.dat - Idle Order](reference.md#eud-664898): the order a unit returns to after a spell or move. It comes back to 160 after each cast.
- [Units.dat - Computer Init Action](reference.md#eud-662ea0): when there is nothing to cast, [Script (Computer)](reference.md#dat-orders-156) sends a human unit with no AI data ([AI Data](reference.md#cunit-134) `0`) back to this order. With 160 here, the unit cycles between 160 and 156 without a break.
- For casters already on the map, write `160` to [Main Order ID](reference.md#cunit-4d) once. Also zeroing [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85) makes it check for a cast on the very next tick.

```eps
// Set the caster type's (uid) three fields in the global Units.dat table to Guard (Computer)
function enableHumanAutocast(uid) {
    bwrite(0x662EA0 + uid, 160);                // Computer Init Action
    bwrite(0x664898 + uid, 160);                // Idle Order
    if (uid != 71) bwrite(0x662268 + uid, 160); // Human Init Action (Arbiter keeps 130)
}
// Put a caster already on the map (address u) into it right away
function activateUnitAutocast(u) {
    bwrite(u + 0x4E, 0); bwrite(u + 0x54, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, 160);                      // Main Order ID
}
```

### ② Computer guard order — does not ask the player type
Unit orders run their slow processing on a 9-frame cycle: each time [Order Queue Timer](reference.md#cunit-85) reaches `0` it is refilled with `8`. At that point the mark that keeps targets from overlapping ([AI Action Flag](reference.md#cunit-92)) is also cleared.
- [Guard (Computer)](reference.md#dat-orders-160) checks neither the player type nor [AI Data](reference.md#cunit-134), and calls the built-in AI spell logic directly.
- With nothing to cast it moves on to [Script (Computer)](reference.md#dat-orders-156), and 156 sends the unit back to the Computer Init Action from ①. With all three fields at 160, human units never drop out of this cycle.

### ③ Spell conditions — energy, tech, target
The spell logic issues the caster's own spell order when [Energy](reference.md#cunit-a2), the tech tables and the target rules line up: [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability (Defensive Matrix)](reference.md#dat-orders-141), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Plague)](reference.md#dat-orders-144).
- Tech is checked in two tables, available and researched. Original techs (`0`–`23`) use [SC Technologies Available (0-23)](reference.md#game-dd34) and [SC Technologies Researched (0-23)](reference.md#game-de54); expansion techs (`24`–`43`) use [BW Technologies Available (24-43)](reference.md#game-ff60) and [BW Technologies Researched (24-43)](reference.md#game-10050). Set both to `1` for each tech to cast.
- The shared spell execution routine sets the global AI cast cooldown for any unit with [AI Data](reference.md#cunit-134); only units without AI skip it and cast back to back. If a caster with AI that belongs to the same human player casts even once, all autocasting for that player stops from then on, because that cooldown counts down only for a computer player with an open AI town.
- Defensive Matrix: an uncloaked ally in combat ([Order Target Unit](reference.md#cunit-5c) not `0`) with max HP `100` or more and current HP `75` or less.
- Yamato Gun: picks the nearest enemy among attackable defensive buildings, bunkers with units inside, and non-hero units whose HP plus shields is `200`–`450`. While idle it searches visible enemies across the whole map, and when hit it searches within 512 pixels.
- Storm, Stasis and Plague: need an enemy score of `250` or more within 96 pixels plus a friendly-damage ratio check. Stasis also needs a non-building enemy fighting an ally.
- Irradiate: on UMS maps the engine turns on the AI tactics flag for every player, so it only reacts to organic workers (Drone, SCV), Overlords and Medics.

### ④ Arbiter exception — keeps the cloaking field alive
A stock Arbiter (`71`) has `130` in Computer Init Action and Human Init Action, and `2` in Idle Order. [Script (Cloak Nearby Units)](reference.md#dat-orders-130) sets the secondary order `131` (cloaking field) and then moves to the Idle Order.
- So leave Human Init Action at `130` and change only the other two fields to `160`. A new Arbiter turns its cloaking field on with 130, then follows the Idle Order into 160 and keeps both the field and autocast.
- Do not overwrite the current order with 160 while 130 runs right after spawning. That turns the cloaking field ([Secondary Order ID](reference.md#cunit-a6) `131`) off.

## Caveats
- **The three default order fields are shared by all players.** The changed caster types apply to humans and computers alike. Save the original three bytes on first change and restore them later; units already sitting in 160 must be sent back to a normal idle order separately.
- **Limit the supported types and players.** Use only these nine — Ghost (`1`), Science Vessel (`9`), Battlecruiser (`12`), Queen (`45`), Defiler (`46`), Corsair (`60`), Dark Archon (`63`), High Templar (`67`), Arbiter (`71`) — and only P1–P8. P9 and up risk reaching past the 8-player AI array, Larvae (`35`) can be force-ended in a special branch of 156, and Medics (`34`) drop into [Idle (Medic)](reference.md#dat-orders-175), breaking the cycle.
- **Casters with weapons do not auto-fire their normal attack.** Battlecruisers, Arbiters, Ghosts and Corsairs skip auto-engage in the no-AI-data branch while waiting in 160. Out of energy or without a target, they just stand there. A manual attack, attack-move or hold, or restoring the fields, makes them fire normally.
- **To block a spell, write `0` to both tables.** The default-unlocked Defensive Matrix (`6`) and Dark Swarm (`14`) check only the available table, not the researched one. Turning off competing spells you do not want (such as the Defiler's Dark Swarm) leaves only the spell you want.
- **Keep weaponless casters out of enemy range.** High Templar, Defilers and Science Vessels run away on their own when hit inside enemy range.
