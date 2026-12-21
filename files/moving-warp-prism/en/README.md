# A Shuttle That Deploys a Psi Field

## What the video shows
A map with zero friendly Pylons has an unpowered Gateway, a Photon Cannon and a Shuttle. The top line shows the Shuttle's state and both buildings' power.

- When the Shuttle deploys its field next to the Gateway, the Gateway powers up and trains a Zealot. A Probe can also warp in buildings inside the deployed field.
- Undeploying cuts the Gateway's power at once; the Shuttle moves over to the Photon Cannon and deploys again. The powered cannon shoots the incoming enemies.
- Undeploying again turns the cannon off too, and the count of returned field sprites is shown.

## Concepts
```
 ① Deploy order on the Shuttle ── order 164 puts the Shuttle in the Pylon list and creates a field sprite
        │                          power and placement checks only read positions of units in that list
        ▼ 2 frames later
 ② Head anchor                 ── re-create a corner Pylon so the Shuttle does not stay at the list head
        │
        ▼ when moving or undeploying
 ③ Same-tick Pylon swap        ── briefly make it a Pylon to unlink it and detach the sprite pointer
        │
        ▼
 ④ Sacrificial Pylon and power refresh ── hand the sprite to a temporary Pylon and remove it; give away a Forge to recompute power
```

### ① Deploy order on the Shuttle — order 164 does not check the type
→ Concept card: [Current order](concepts/current-order.md)

The [Script (PSI Provider)](reference.md#dat-orders-164) order, Protoss power checks and building placement checks never ask whether the unit is a [Protoss Pylon](reference.md#dat-units-156). They only read the live positions of units linked into the Pylon list.
- Set a [Protoss Shuttle](reference.md#dat-units-69)'s [Main Order ID](reference.md#cunit-4d) to `164` and its [Order Queue Timer](reference.md#cunit-85) to `0`. The order runs next frame, the Shuttle joins the Pylon list and a field sprite appears.
- Buildings in range produce and fire normally, and Probe placement checks treat the spot as powered.

### ② Head anchor — keep the Shuttle off the front of the list
Place one P5 Pylon (the anchor) and one P5 Forge (for the power refresh in ④) in a map corner beforehand.
- Two frames after deploying, remove the corner anchor Pylon and create it again. The new Pylon takes the front of the list, and the Shuttle ends up linked behind it.
- For 1–2 frames right after deploying, the Shuttle's previous node is `0`, meaning it is at the front of the list. If it undeploys or dies then, do not unlink right away. Re-create the anchor first and unlink next frame once a previous node exists. Unlinking the front node directly leaves the list head pointing at a dead slot.

### ③ Same-tick Pylon swap — pull the Shuttle out of the list
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

The field sprite pointer lives in the [Resource - Resource Count](reference.md#cunit-d0) slot, and the Pylon list's previous and next links live in the [Rally - Rally Coordinates](reference.md#cunit-f8) and [Rally - Rally Unit](reference.md#cunit-fc) slots. All three are shared slots whose meaning depends on the type, so they can only be read and written with their Pylon meaning while [Unit Type](reference.md#cunit-64) is temporarily `156` (Pylon) within the same trigger.
- Briefly make the Shuttle a Pylon and read the sprite pointer, previous and next.
- Briefly make the neighbor nodes Pylons the same way and join the previous node's next to the next node's previous.
- Clear the Shuttle's three slots to `0` and restore its type to `69` (Shuttle). Pass the detached sprite pointer on to ④.

```eps
wwrite(u + 0x64, 156);                          // briefly a Pylon
const spr = dwread(u + 0xD0);                   // field sprite (if prv == 0, re-anchor first as in ②)
const prv = dwread(u + 0xF8);                   // previous node
const nxt = dwread(u + 0xFC);                   // next node
const pt = wread(prv + 0x64); wwrite(prv + 0x64, 156);
dwwrite(prv + 0xFC, nxt); wwrite(prv + 0x64, pt);
if (nxt != 0) {
    const nt = wread(nxt + 0x64); wwrite(nxt + 0x64, 156);
    dwwrite(nxt + 0xF8, prv); wwrite(nxt + 0x64, nt);
}
dwwrite(u + 0xF8, 0); dwwrite(u + 0xFC, 0); dwwrite(u + 0xD0, 0);
wwrite(u + 0x64, 69);                           // back to Shuttle
```

### ④ Sacrificial Pylon and power refresh — return the sprite, recompute power
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

- Returning the sprite: create a temporary Pylon in the corner (read [First Empty Unit](reference.md#eud-628438) right before to get its slot address), put the detached pointer in that Pylon's sprite slot, then remove it with `RemoveUnitAt`. The Pylon's death cleanup returns that sprite, so redeploying, undeploying and getting shot down never pile up old sprites.
- Refreshing power: calling `GiveUnits` on a Protoss building sets the engine's global power-recompute mark, and next frame every building's unpowered state ([Status Flags](reference.md#cunit-dc) bit 10, `0x400`) is recomputed. Pass the corner Forge back and forth between P5 and P6.
- While linked in the list, never leave the sprite slot at `0`. The local Probe placement screen creates a field sprite for any list entry whose sprite slot is `0`, separately on each player's machine, and multiplayer desyncs. Keep the sprite order 164 created in sync, and only hand it to a sacrificial Pylon when unlinking. That prevents both the leak and the out-of-sync creation.

## Caveats
- **A dead Shuttle does not leave the list by itself.** Non-Pylon units get no Pylon-list cleanup when they die. Use hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`) to check every frame whether the Shuttle's [Main Order ID](reference.md#cunit-4d) has become `0`, and unlink it right away. If it died at the front of the list right after deploying, re-create the anchor and unlink next frame. Miss it and a pointer to a dead slot crashes the game.
- **Do not use units that already use those slots.** Workers, production buildings, Nuclear Silos, Nydus Canals and others use the sprite and link slots for other things, so the values collide. Pick a unit like the Shuttle that leaves them unused.
- **Do not clear the sprite slot while linked.** The out-of-sync sprite creation in ④ desyncs multiplayer. Clear it only inside the same trigger that unlinks the unit.
- **Place the anchor Pylon and Forge from the start.** Without the anchor the Shuttle stays at the front of the list; without the Forge, nearby buildings do not lose power right away after undeploying.
- **When setting building HP from a trigger, do not exceed max HP.**
