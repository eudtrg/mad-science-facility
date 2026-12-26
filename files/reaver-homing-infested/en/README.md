# Homing Infested Terrans Fired by a Reaver

## What the video shows
There is one empty Reaver and several enemy Marine squads. The on-screen text shows hangar count, shots fired, explosions and remaining enemy Marines.

- The Reaver's hangar fills with Infested Terrans, and when enemies come into range the Reaver fires them one by one. Each Infested Terran chases a Marine squad and explodes, wiping out the squad in one go.
- `[J]` reloads the same Reaver with two shots and sets up two Marine squads, top and bottom. Two shots go out back to back and take out both squads.
- `[K]` reloads the same Reaver with one shot and puts a squad in the center. A Reaver that has used up its queue reloads and fires again.

## Concepts
```
 ① Hangar training  ── empty Reaver's build queue = Infested Terran (50) · secondary order Training (Subunit)
        │              only checks that the host is in the Carrier/Reaver family, not the type · free with supply 0
        ▼ enemy in range
 ② Homing flight    ── the Reaver pulls one out like a Scarab and fires it with Move&Attack (Scarab)
        │              10 pixels short of the target: animation 13 → 500 splash self-destruct, state 6
        ▼ trigger in the same frame
 ③ Type swap        ── Unit Type = 85 (Scarab) → next frame's death handling clears the Reaver's launch slot
        │
        ▼ when the queue runs out
 ④ Reload           ── reset Secondary Order State from 4 to 0 and refill the queue
```

### ① Hangar training — puts Infested Terrans into the Reaver's queue
→ Concept card: [Build queue](concepts/build-queue.md)

The secondary order [Training (Subunit)](reference.md#dat-orders-63) only checks that the host is in the Carrier/Reaver family (`72`, `81`, `82`, `83`) and builds whatever unit type is written from [Build Queue 1](reference.md#cunit-98) onward into the hangar. It takes no resources and only checks supply.
- With [Units.dat - Supply Used](reference.md#eud-663ce8) [50] at `0`, even a Protoss Reaver trains Infested Terrans regardless of race supply. Shorten [Units.dat - Build Time](reference.md#eud-660428) [50] from the stock `600` to something like `20`.
- While the Reaver is not training anything ([Unit beingBuilt](reference.md#cunit-ec) `0`), write `50` to the first `count` of the five queue slots ([Build Queue 1](reference.md#cunit-98) to [Build Queue 5](reference.md#cunit-a0)) and `228` (empty) to the rest, set [Build Queue Slot](reference.md#cunit-a4) to `0`, then write `63` to [Secondary Order ID](reference.md#cunit-a6).
- The engine writes the trained unit's parent link itself, so triggers never need to touch the shared union field. The hangar count can be read from [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8).

```eps
// Fill an empty Reaver's queue with count (1–5) Infested Terrans and start training
if (dwread(reaver + 0xEC) != 0) return 0;   // Unit beingBuilt: skip while training
for (var i = 0; i < 5; i++) {
    if (i < count) wwrite(reaver + 0x98 + i * 2, 50);  // Build Queue: Infested Terran
    else           wwrite(reaver + 0x98 + i * 2, 228); // empty
}
bwrite(reaver + 0xA4, 0);   // Build Queue Slot
bwrite(reaver + 0xA6, 63);  // Secondary Order ID: Training (Subunit)
```

### ② Homing flight — chases with the Scarab order and self-destructs
→ Concept card: [Current order](concepts/current-order.md)

The Reaver's launch only pulls a child out of the hangar when no child is currently out, and hands it [Move&Attack (Scarab)](reference.md#dat-orders-65) with the target.
- This order sets a 90-frame lifespan and 7 frames of no collision, then chases the target. Once within half of its own ground weapon's inner splash radius (Infested Terran weapon 54 has an inner radius of 20 → 10 pixels), it calls attack animation 13.
- In the Infested Terran's stock script, animation 13 fires a 500 splash attack, spawns the explosion effect and sends the order-done signal all at once with no wait, and sets the order state to `6`. It is a declared animation and has no child overlay, so no rock appears.
- Right after launch, set `0x04000000` (invincible) in [Status Flags](reference.md#cunit-dc). Like a stock Scarab, this keeps it from being shot down in flight. Self-destruct and lifespan removal still finish normally regardless of invincibility.

### ③ Type swap — turns it into a Scarab right before death to clear the launch slot
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

The engine's death handling only clears the parent Reaver's out-child slot and [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9) when the dying unit's type is `73` (Interceptor) or `85` (Scarab). If it dies as an Infested Terran, that slot stays occupied forever and no further shots go out.
- A frame runs unit processing → bullets → triggers. In the trigger of the frame where Move&Attack (Scarab) finishes the self-destruct as type `50` and moves to state `6`, change [Unit Type](reference.md#cunit-64) to `85`. On the next frame's death, the engine sees a Scarab and clears the Reaver's launch slot.
- If it never reaches its target and the lifespan runs out, swap it the same way once [Remove Timer](reference.md#cunit-110) is 2 or less, so nothing gets stuck.

```eps
// Every frame, for each launched Infested Terran u
if (wread(u + 0x64) != 50 || bread(u + 0x4D) != 65) return 0;
dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x04000000); // invincible in flight
const st = bread(u + 0x4E);
const life = wread(u + 0x110);                    // Remove Timer
if (st == 6 || (st >= 2 && life > 0 && life <= 2))
    wwrite(u + 0x64, 85);                         // a Scarab right before death
```

### ④ Reload — gets a spent Reaver going again
When the queue empties, the Reaver's [Secondary Order State](reference.md#cunit-e2) goes up to `4`, and the secondary order stops reading the queue.
- To refill, check that Unit beingBuilt is `0`, then write a 4-byte `0` to [Resource Type](reference.md#cunit-e0) so the Secondary Order State inside it becomes 0 as well.
- This 4-byte write can also overwrite the [Visibility Status](reference.md#cunit-e4) right after it. Read Visibility Status just before the write and restore it right away.
- In SC:R, direct EUD reads of `+0xE2`/`+0xE3` return `+0xE6`/`+0xE7` and writes also overwrite the 4 bytes at `+0xE4`, so do not access it directly.

## Caveats
- **The two changed DAT cells apply to every Infested Terran.** Supply Used [50] and Build Time [50] apply to all players and all Infested Terrans on the map. If the map also uses Infested Terrans as regular troops, change them only while loading and restore the stock values (Supply Used `2`, Build Time `600`) otherwise.
- **Dying in flight jams the Reaver.** If enemy fire kills it during the bullet step, death handling finishes before the trigger can swap the type, and the Reaver's launch slot stays filled for good. Always turn on invincibility right after launch.
- **The self-destruct does not show up in death counts and skews unit counts.** It only orders the unit to die and skips death tallying, so Scarab deaths do not go up. If you need shot or explosion counts, count them with triggers. Supply is 0, so no supply is left behind. Each shot leaves the Infested Terran and Men counts higher by 1, so in maps that use `Command` conditions or the Men count, subtract 1 from each per shot.
- **No dangling references remain if the Reaver itself dies.** If the Reaver is destroyed during hangar loading, training or flight, the engine's cleanup detaches and removes the children and the unit in training by itself.
- **Check launched units every frame.** The frame where state `6` appears must not be missed, so use hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
