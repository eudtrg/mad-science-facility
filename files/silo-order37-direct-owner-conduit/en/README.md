# Units Handed Over While Still Selected

## What the video shows
P1 starts with 2 Marines and 1 Siege Tank selected and bound to control group 1.

- `[J]`: Handing them over with stock `GiveUnits` drops the selection and group 1, switches the team color to the new owner's, and raises the production score.
- `[K]`: With this technique, one Marine is handed to P2 and all three stay selected; only the handed-over Marine's selection circle turns from green to red. Its team color stays the original. A right-click move is followed only by the remaining Marine, and the Siege Tank handed over next goes along with its turret. The score does not change.
- `[L]`: When the units that went to P2 come back to P1, group 1 recalls all three again. An unpowered P1 Photon Cannon next to a P2 Pylon is handed to P2, powers on at once and fires at a P1 SCV.

## Concepts
```
 Off-screen conduit pair (owned by the receiving player, invincible)
   Nuclear Silo ── main order pinned to Nothing 2
   Factory      ── dummy target for the add-on completion step

 Frame T      silo nuke slot   ← unit to hand over      silo build target ← dummy Factory
              dummy remaining build time ← 1            silo secondary order ← Build Add-On
              invincible bit on the unit to hand over
        │
        ▼ engine's secondary order processing
 ① Add-on completion path ── sees the caller is a silo and calls the low-level ownership transfer on the nuke slot unit
        │                     dropping selection · overwriting team color · copying tech · production score are all skipped
        ▼
 Frame T+1 first   clear the silo's three pointers to 0 · restore the invincible bit     ◀ ② Safety guards
```

### ① The add-on completion path — calls the ownership transfer directly
→ Concept card: [Current order](concepts/current-order.md) · [Transport slots and subunits](concepts/transport-and-subunits.md)
A unit whose [Secondary Order ID](reference.md#cunit-a6) is [Build Add-On](reference.md#dat-orders-37) (`37`) counts down the [Remaining Build Time](reference.md#cunit-ac) of the add-on hooked to [Unit beingBuilt](reference.md#cunit-ec). With the dummy Factory's time at `1`, it skips the step that adds completion stats, drops to `0` and passes straight to completion.
- In the add-on linking step that follows, the engine checks whether the calling body, rather than the add-on, is a Nuclear Silo, and calls the low-level ownership transfer directly on the unit in the silo's nuke slot (the [Resource - Resource Count](reference.md#cunit-d0) cell) with the production score flag at `0`.
- This path skips everything `GiveUnits` does to drop selection, overwrite team color, copy tech and upgrades, and add production score. It still recolors the selection circle in place, recalculates power for Protoss buildings and carries subunits such as turrets ([Sub Unit](reference.md#cunit-70)) along.
- So the original owner's selection ([Player 1 Selection Group](reference.md#eud-6284e8)) and control groups ([Hotkeyed Unit](reference.md#game-d70)) remain, and a unit that turns hostile only has its selection circle change from green to red. The sprite's [Player ID](reference.md#csprite-0a) is unchanged, so the team color stays the original owner's. [Unit Count for Score](reference.md#game-2d54) and the dummy Factory cell of [Completed Unit Counts Table](reference.md#game-5cf4) do not increase.

```eps
// Frame T: arm the conduit (silo and fac are the registered silo and dummy Factory)
    bwrite(silo + 0x4D, 23);                     // Main Order ID: Nothing 2
    dwwrite(target + 0xDC, origFl | 0x04000000); // invincible unit to hand over (T..T+1)
    wwrite(fac + 0xAC, 1);                       // dummy Remaining Build Time = 1
    dwwrite(silo + 0xD0, target);                // nuke slot = unit to hand over
    dwwrite(silo + 0xEC, fac);                   // Unit beingBuilt = dummy Factory
    bwrite(silo + 0xA6, 37);                     // Secondary Order ID: Build Add-On
```

### ② Two safety guards — pinned silo main order and T..T+1 invincibility
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
- The Nuclear Silo's default main order, [Idle (Nuclear Silo)](reference.md#dat-orders-124), handles nuke production. The main order runs before the secondary order and overwrites the build target with the nuke slot value, so pin the silo's [Main Order ID](reference.md#cunit-4d) to [Nothing 2 (Normal)](reference.md#dat-orders-23) (`23`) and its [Main Order State](reference.md#cunit-4e) to `0`.
- If the unit being handed over dies in combat at T+1, death cleanup clears only the matching cell on workers pointing at it, not the silo's nuke slot. The secondary order right after then relinks a freed slot and the game crashes.
- So at frame T, turn on the invincible bit (`0x04000000`) in the unit's [Status Flags](reference.md#cunit-dc). At the very start of T+1's triggers, clear the silo's nuke slot, its [Vulture - Spider Mines](reference.md#cunit-c0) cell (the add-on link) and its build target to `0`, then turn the invincible bit off only for units that were not invincible to begin with.

### Setting up a conduit
- Place an invincible, landed Nuclear Silo (`108`) and an invincible, completed Factory (`113`) off-screen, owned by the receiving player. For silos owned by P1–P8, create the silo first, then create a Command Center (`106`) at `(-96, -16)` from the silo so it docks automatically and secures ownership. A neutral P12 conduit uses a silo created on its own as is.
- Register one conduit pair per receiving player, and never hand over a unit the player already owns. When several requests hit the same conduit, queue them and handle one per frame.

## Caveats
- **Never drop the T..T+1 invincibility or the cleanup at the start of T+1.** Without either, a same-tick combat death crashes the game.
- **Filter out units that cannot be handed over.** Refuse buildings doing research, upgrades or production, transports and Bunkers, and Carriers and Reavers with Interceptors or Scarabs docked or launched. Empty Carriers and Reavers are fine. Transports and Bunkers are detected through the read-only [Units.dat - Transport Space Provided](reference.md#eud-660988) without touching the load slots ([Loaded Unit Index 1](reference.md#cunit-b0) and so on), and buildings through [Units.dat - Advanced Flags](reference.md#eud-664080).
- **A control group drops the unit if the original owner presses that number key while the unit is away.** It survives only if it comes back without the key being pressed. Right-clicking someone else's production building that is still selected may change its rally point.
- **A human receiver hears the add-on complete voice and gets a minimap ping.** Do not fire it every frame; use it for occasional events. A conduit whose silo is owned by neutral P12 makes no sound.
- **Keep the dummy add-on fixed to a Factory, which has a safe idle loop, and never use a Starport.** The technique writes not a single byte of global DAT.
