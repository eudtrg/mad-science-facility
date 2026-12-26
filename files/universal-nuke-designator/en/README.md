# Nuke Targeting from Any Unit

## What the video shows
On the left are a Command Center with an attached Nuclear Silo, a cloaked Observer, a Battlecruiser, an Archon and a sieged Siege Tank. There is no Ghost. On the right is an enemy base.

- `[J]`: The Observer, then the Battlecruiser, then the Archon pull the silo's nuke, paint a red dot on the enemy base, and the nuke lands and blows it up. The Observer stays cloaked.
- `[K]`: The Siege Tank and the Archon take turns firing a nuke directly, without the silo.
- `[L]`: While aiming, the nuke in flight and the red dot vanish at once; while idle, the enemy base is rebuilt. No rock appears over any caster.

## Concepts
```
 ① Silo targeting (orders 128/127) ── never asks if it is a Ghost → fires the silo nuke with order 125
 ② Direct launch  (order 125)      ── create a nuclear missile and give it the order; no silo involved
        │
        ▼ either way the caster moves to order 129 (nuke tracking)
 ③ State skip        ── the caster never steps on state 0; it jumps to 6 (or 7)
        │                → avoids the missing-animation rock and the dot leak
        ▼
 ④ Stand-in anchor   ── another unit with sound animations steps on state 0 and makes the dot
                         the anchor is tied to the caster, so the nuke and dot clean up together when it dies
```

### ① Silo targeting — nuke targeting that never asks for a Ghost
→ Concept card: [Current order](concepts/current-order.md)

Order 127 ([Attack Unit (Nuke)](reference.md#dat-orders-127)), order 128 ([Attack Ground (Nuke)](reference.md#dat-orders-128)) and the search for an armed silo never check whether the caster is a Ghost.
- Any unit that can move and turn walks to within [Units.dat - Sight Range](reference.md#eud-663238) × 32 pixels and faces the target. It then launches a nuclear missile (14) from its owner's armed Nuclear Silo (108) with order 125 and moves itself on to order 129 ([Nuke Track (Ghost)](reference.md#dat-orders-129)).
- Nothing along this path decloaks the caster. Observers and Dark Templar aim while staying cloaked.
- How to issue it: write the target position to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), `0` to [Order Target Unit](reference.md#cunit-5c), [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85), then `128` to [Main Order ID](reference.md#cunit-4d). A zero queue timer makes the slow orders (125, 127, 128) run on the very next frame. To target a unit, put it in the target unit field and use `127`.

### ② Direct launch — order 125 never looks at a silo
For units that cannot turn, like the sieged Siege Tank (30), or where there is no silo, create a nuclear missile (14) first and give it order 125 ([Attack (Nuke)](reference.md#dat-orders-125)) directly.
- Order 125 never references a silo. The missile climbs, orbits hidden (250 frames), reappears, descends and explodes within 10 pixels of the target.
- Damage is the same as a stock nuke: the larger of 500 and two-thirds (rounded down) of the target's max hit points plus max shields.
- Put the caster in the missile's [Connected Unit](reference.md#cunit-80) and the missile in the caster's [Connected Unit](reference.md#cunit-80), set the target position on both, then send the caster to order 129.
- → Concept card: [Command card](concepts/button-set.md) — a caster going to state 6 gets [Button Set](reference.md#cunit-94) `237` to show the nuke cancel button. Its own card comes back when tracking ends.

### ③ State skip — the caster never steps on state 0 of order 129
→ Concept card: [Images and iscript](concepts/iscript.md)

Order 129 calls the caster's `Anim 13` in state 0 to create the red dot, and calls `Anim 12` when it finishes in state 6. A non-Ghost unit taking that path as-is breaks two things.
- **Rock**: 82 stock units, including the Battlecruiser, Observer, Marine and Siege Tank, have no `Anim 13` in their main image, and the Archon and Dark Archon lack it in a child overlay. Walk in as-is and a rock appears over their heads; a Vulture loses its body image.
- **Dot leak**: state 0 records the dot pointer in the [Resource - Resource Count](reference.md#cunit-d0) slot. If a non-Ghost dies holding it, the engine never frees it, so the dot pool leaks, and units that use that slot for something else (workers, silos, pylons) crash.

So right before state 0 the caster's [Main Order State](reference.md#cunit-4e) is set to `6`, skipping `Anim 13` and the dot record entirely. The six types that also lack `Anim 12` (sieged Siege Tanks 25/30, Zerg eggs 36/59/97, Map Revealer 101) and everything from the building range (106 and up) jump to `7` instead. State 7 calls no closing animation, but it also never ends by itself, so once the nuke explodes or disappears the per-frame check sends the caster back to its default order ([Units.dat - Human Init Action](reference.md#eud-662268)).

```eps
// tickDesignator: skip ahead as soon as the caster enters state 0 of order 129
if (st == 0) {
    var nuke = dwread(u + 0x80);                   // Connected Unit = nuclear missile
    if (hasBadAnim12(wread(u + 0x64)) != 0) bwrite(u + 0x4E, 7);
    else                                    bwrite(u + 0x4E, 6);
    if (nuke != 0 && dwread(nuke + 0x0C) != 0 && wread(nuke + 0x64) == 14) {
        wwrite(u + 0x58, wread(nuke + 0x58));      // aim position = impact position
        wwrite(u + 0x5A, wread(nuke + 0x5A));
        if (canDotAnchor(dotAnchor) != 0 && bread(dotAnchor + 0x4D) != 129) {
            dwwrite(dotAnchor + 0x80, u);          // tie the anchor to the caster
            bwrite(dotAnchor + 0x4E, 0);
            bwrite(dotAnchor + 0x4D, 129);         // the anchor steps on state 0 and makes the dot
        }
    }
}
```

### ④ Stand-in anchor — another unit makes the dot
Give order 129 state 0 to another unit whose `Anim 12` and `Anim 13` are sound (the dot anchor), so it creates and removes only the red dot on the caster's behalf. The anchor's [Connected Unit](reference.md#cunit-80) holds the caster.
- Units that work as anchors: Scanner Sweep (33), Medic (34), landed Terran ground buildings (106, 111, 113, 114, 116, 122), invincible power-ups (128, 129, 215–227) and Ghost-type units (1, 16, 99, 100, 104).
- **Why tie it to the caster, not the missile**: after climbing, the nuclear missile enters its hidden stage (order 125 state 2), clears every link pointing at it and restores only the caster. An anchor tied to the missile loses its dot right after launch. Tied to the caster, the dot stays until just before impact, hidden missile or not.
- **When the caster dies**: the engine's cleanup zeroes the [Connected Unit](reference.md#cunit-80) of both the missile and the anchor. Cancelling the nuke in flight and removing the dot happen in one go. The engine does not zero the Connected Unit of a Scanner Sweep (33) anchor, so the per-frame check sees the dead caster and writes `0` to that field.
- **Scanner Sweep anchor**: when order 129 ends it returns to its default order 140 ([Idle (Scanner Sweep)](reference.md#dat-orders-140)) and a self-destruct signal can be left behind. Each frame, clear bit `0x04` of [Order Signal](reference.md#cunit-4f) and switch it to order 23 ([Nothing 2 (Normal)](reference.md#dat-orders-23)).

## Caveats
- **Clean up disables, deaths and cancels yourself every frame.** The engine's nuke cancel command and its automatic cancel on Lockdown, Stasis and Maelstrom only recognize Ghost-type units. Call `tickDesignator(u, dotAnchor)` in `beforeTriggerExec()` every frame; it checks [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119), [Maelstrom Timer](reference.md#cunit-124) and the disabled bit `0x400` in [Status Flags](reference.md#cunit-dc), and removes the nuke and dot. Use `cancelDesignator(u, dotAnchor)` to cancel by hand. → Concept card: [Status timers and disable checks](concepts/status-timers.md)
- **Units that cannot move or turn should not use silo targeting.** Units like the sieged Siege Tank (30) cannot face the target under order 128 and get stuck. `canOrderNuke()` rejects them along with buildings, subunits, and incomplete, burrowed, hidden or disabled units; fire those with `launchDirectNuke()`. Subunits such as turrets are not given the direct launch either.
- **Use P1–P8 only.** Extended players P9 and up crash when firing a nuke. Only casters, missiles and anchors with [Player ID](reference.md#cunit-4c) below 8 are accepted.
- **Direct launch takes 8 supply for a while.** The created nuclear missile (14) occupies 8 of its owner's supply until it explodes or is cancelled.
