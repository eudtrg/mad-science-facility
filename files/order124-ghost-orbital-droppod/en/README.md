# Ghost-Painted Orbital Drop Pods

## What the video shows
A Command Center with a Nuclear Silo and a Ghost sit in the middle, with an enemy squad on the right.

- Selecting the Ghost and painting a red dot with `[N]` triggers the "Nuclear launch detected" alert. A friendly Ultralisk shoots straight up and vanishes, then drops vertically above the red dot and lands alive.
- `[J]` switches the payload: an invincible enemy Archon is dragged up the same way and dropped into the middle.
- Another `[J]` loads a Spider Mine, which goes up, comes down over the enemy squad and sets off a nuclear explosion that wipes out the squad.

## Concepts
```
 ① Silo loading      ── write any unit into the silo's build slot and give it order 124: armed as a "nuke" in 2 ticks
        │
        ▼ Ghost targets with [N]
 ② Nuke launch order  ── the payload gets order 125: alert → lift-off → hidden → drops from 320px above
        │                ordinary units need one signal injected to move on to the drop
        ▼
 ③ Landing split      ── switch to idle within 36px of the target to land alive / a Spider Mine nukes as is
        │
        ▼
 ④ Broken link        ── if the Ghost dies before re-entry, the payload dies in orbit, invincible or not
```

### ① Silo loading — any unit becomes a nuke
→ Concept card: [Build queue](concepts/build-queue.md), [Current order](concepts/current-order.md)
The Nuclear Silo ([Terran Nuclear Silo](reference.md#dat-units-108)) order 124 ([Idle (Nuclear Silo)](reference.md#dat-orders-124)) checks neither the type nor the owner of the unit written in [Unit beingBuilt](reference.md#cunit-ec).
- On tick 1 it links that unit to the silo's payload slot ([Resource - Resource Count](reference.md#cunit-d0)) and to the payload's [Connected Unit](reference.md#cunit-80).
- On tick 2 it checks only the completed state and sets [Silo - Ready](reference.md#cunit-d4) to `1`.
- Before loading, clear `0x1000` (no-break) in the payload's [Status Flags](reference.md#cunit-dc). If its current order cannot be interrupted ([Orders.dat - Can Be Interrupted](reference.md#eud-665040) is `0`), switch it to the interruptible order 107 ([Hold Position (Normal)](reference.md#dat-orders-107)). The Spider Mine's default order 20 ([Script (Spider Mine)](reference.md#dat-orders-20)) and order 23 ([Nothing 2 (Normal)](reference.md#dat-orders-23)) cannot be interrupted, so left as is they keep the launch order from starting.

```eps
// Load any unit payload into silo as a nuke
dwwrite(payload + 0xDC, dwread(payload + 0xDC) & 0xFFFFEFFF); // clear no-break
if (bread(0x665040 + bread(payload + 0x4D)) == 0) {           // uninterruptible order?
    bwrite(payload + 0x4E, 0);
    bwrite(payload + 0x4D, 107);                              // Hold Position
}
dwwrite(silo + 0xEC, payload);  // Unit beingBuilt = payload
bwrite(silo + 0x4E, 0);
bwrite(silo + 0x4D, 124);       // Idle (Nuclear Silo): 2-tick load
```

### ② Nuke launch order — lift-off, hiding, vertical drop
When the Ghost aims with order 128 ([Attack Ground (Nuke)](reference.md#dat-orders-128)), the engine finds an armed silo and gives its payload order 125 ([Attack (Nuke)](reference.md#dat-orders-125)) as is. The Ghost holds the red dot with order 129 ([Nuke Track (Ghost)](reference.md#dat-orders-129)).
- States 0–2: sounds the alert, lifts off northward, then hides the payload in the hidden list.
- State 3: plays the warp-in animation.
- State 4: waits for `0x02` in [Order Signal](reference.md#cunit-4f), then teleports 320px above the target.
- State 5: drops vertically southward.
- For ordinary units, the warp-in animation never sends that signal. Catch [Main Order State](reference.md#cunit-4e) at `3` or `4`, write `4` and add `0x02` to Order Signal, and the unit goes straight into the drop with no wait and no rock.
- To let ground units pass over buildings and terrain, turn on `0x04` (in air) in Status Flags temporarily during lift-off (states 0–2) and the drop (state 5).

```eps
// Every frame: catch order 125 states 3/4 and inject the drop signal
const st = bread(payload + 0x4E);
if (st <= 2 || st == 5) dwwrite(payload + 0xDC, dwread(payload + 0xDC) | 0x04); // pass over terrain
if (st == 3 || st == 4) {
    bwrite(payload + 0x4E, 4);
    bwrite(payload + 0x4F, bread(payload + 0x4F) | 2); // sigorder 2
}
```

### ③ Landing split — land alive, or go nuclear
- **Surviving landing**: when the payload comes within 36px of the target during the drop (state 5), clear the air bit if it was a ground unit, clear the Connected Unit of both the Ghost and the payload to `0`, and switch it to order 2 ([Guard (Normal)](reference.md#dat-orders-2)). It skips animation 13 and the self-destruct; the Ghost's red dot vanishes at once and its `[N]` button comes back.
- **Nuclear Spider Mine**: the Spider Mine ([Spider Mine](reference.md#dat-units-13)) stock iscript has both movement and animation 13 (`castspell` → `sigorder 1`). It passes straight from state 5 to 6, fires order 125's weapon [Nuclear Missile](reference.md#dat-weapons-31) and cleanly destroys itself. No flingy is touched.
- The nuke's base damage at the center is the larger of `500` and two-thirds of the target's (max HP + max shields), rounded down. In the demo, all 5 enemy units died.
- **Enemy kidnapping**: while carrying an enemy unit, set order 125's Can Be Interrupted to `0` so the enemy player cannot cancel it with commands, and restore it to `1` after landing. During the flight, the Ghost's `[Cancel Nuke]` has no effect either.

### ④ Broken link — an orbital kill that ignores invincibility
If the Ghost dies before the payload re-enters, the orbital link breaks and the payload dies in orbit, regardless of the invincible flag. Lift an invincible boss, execute the Ghost, and the boss is killed.

## Caveats
- **Empty the silo as soon as loading finishes.** Order 124 leaves a human-owned silo on order 124 even after arming. The moment Silo - Ready becomes `1`, set the silo's Unit beingBuilt to `0` and its order to 23. Otherwise it reloads on tick 3 and overwrites the payload's Ghost link after launch.
- **Clear the no-break bit and uninterruptible orders before loading.** With `0x1000` on or an uninterruptible order, order 125 does not start right away.
- **Dock the silo to a Command Center to own it.** A silo created alone is neutral (P12). Create the silo first, then the Command Center ([Terran Command Center](reference.md#dat-units-106)); the engine docks it and hands ownership to P1.
- **Clear the silo slots yourself if the payload dies while loading.** The engine only cleans up for a real nuke, so keep a per-frame guard that clears the silo's Resource Count and Silo - Ready to `0`.
- **The one byte changed for kidnapping applies to every nuke launch.** While it is set, every player's nuke launches become uncancellable, so restore it to `1` right after landing. No other global tables are changed.
