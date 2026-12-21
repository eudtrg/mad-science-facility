# Ambush Squads That Pop Up When Enemies Arrive

## What the video shows
Six ambushers (a Photon Cannon, 2 Dragoons, a Siege Tank, a Goliath and a Marine) hide above and below a passage. The on-screen text is the cloaked and popped-up count seen from the ally side, and the number of ambushers visible from the enemy side.

- While an enemy scout passes outside their range, all six stay cloaked and still.
- When 2 Zerglings and 3 Hydralisks walk into the middle of the passage, all six reveal themselves at once and fire, then cloak again after killing them.
- A second wave from the opposite side gets the same treatment: they pop up, kill it and hide again.

## Concepts
```
 Units.dat - Idle Order = Idle (Trap) ── always returns to ambush standby when a job ends
        │
 ① Ambush standby Idle (Trap) ── first pass turns on cloak and no-collision, drops it from minimap and auto-targeting
        │                         + secondary order Cloak → even the sprite disappears on enemy screens
        │ when timer 15 runs out, searches for targets on the next pass (Seek Range × 32 + 64px)
        ▼ enemy found
 ② Three queued orders        ── Attack (Trap) reveal → the unit's attack → Stop (Trap) hide
        │                         normal units have no trap animations, so a transition guard passes the signal for them
        ▼ when the target is gone
    follows Idle Order back to Idle (Trap) and cloaks again

 ③ Cloaked list tail ── one permanently cloaked unit off the map guards the end of the list
```

### ① Ambush standby — hide with the trap order, erase the sprite with Cloak
→ Concept card: [Current order](concepts/current-order.md) · [Unit status and advanced flags](concepts/unit-flags.md)

[Idle (Trap)](reference.md#dat-orders-167), the order used by campaign floor traps, does not check the unit type on its first pass (Main Order State `0`). It sets `0x300` (cloaked, requires detection) and `0x200000` (no collision) in [Status Flags](reference.md#cunit-dc), and clears [Visibility Status](reference.md#cunit-e4), dropping the unit from the minimap and enemy auto-targeting.
- Set [Units.dat - Idle Order](reference.md#eud-664898) to `167` for the unit type that will ambush. To start, set [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54) and [Order Queue Timer](reference.md#cunit-85) to `0` and write `167` to [Main Order ID](reference.md#cunit-4d).
- Floor traps hide their body with their own floor animation, so this order alone does not call the cloak fade that dims a normal unit's sprite.
- Right after entry (state `1`, timer `> 0`), clear the cloak bits `0x300` once and put [Cloak](reference.md#dat-orders-109) into [Secondary Order ID](reference.md#cunit-a6). The unit joins the engine's cloaked list without spending energy. The body, and even a Siege Tank's turret, vanish from enemy screens and appear translucent on allied screens.
- Do not re-cloak while the timer is `0`, so the unit does not flicker in combat. When the order has left `167` but the secondary order is still Cloak, change it to [Nothing 2 (Normal)](reference.md#dat-orders-23) so the unit shows itself right away.

### ② Detection and queued orders — the engine reveals, fires and hides by itself
When Main Order Timer `15` runs out, `167` uses the engine's target search on the next order pass to look for enemies in range.
- The search radius is [Units.dat - Seek Range](reference.md#eud-662db8) × 32 + 64 pixels, plus another 64 pixels if `0x20` (in a bunker) is set in Status Flags. For units with range upgrades, that bonus is added too (Singularity Charge +2 tiles, U-238 Shells +1 tile).
- When it finds an enemy, the engine clears the cloak and no-collision bits itself and queues three steps in order: [Attack (Trap)](reference.md#dat-orders-171) (reveal), the unit's normal attack order, and [Stop (Trap)](reference.md#dat-orders-170) (hide). When the target is gone and Stop (Trap) finishes, the unit returns to the `167` written in Idle Order and hides again.
- A normal unit's iscript lacks the trap animations `SpecialState1` (13) and `SpecialState2` (14), or lacks their end signal (`sigorder 1`). So when `171` or `170` arrives at state `0`, check that the unit is alive, then write state `1`, [Order Signal](reference.md#cunit-4f) `|= 1` and queue timer `0` to skip waiting for the animation.

```eps
// Every frame: pass the trap transition on for a normal unit (with a death guard)
if (u == 0 || bread(u + 0x4D) == 0) return;   // leave dead units alone
const ord = bread(u + 0x4D);
if ((ord == 171 || ord == 170) && bread(u + 0x4E) == 0) {
    bwrite(u + 0x4E, 1);                       // skip the animation wait state
    bwrite(u + 0x4F, bread(u + 0x4F) | 1);     // Order Signal: send the end signal for it
    bwrite(u + 0x85, 0);                       // Order Queue Timer
}
```

### ③ Cloaked list tail — one off-map unit guards the list
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

Place one non-building unit (an SCV in the demo) in an invincible area off the map and pin its Main Order ID to `23` and Secondary Order ID to `109` to keep it permanently cloaked. This unit settles at the tail of the engine's cloaked linked list.
- Only start attaching Cloak to ambushers after this guard unit has actually finished cloaking (Status Flags `0x100`).
- Without the tail, on the frame the last cloaked ambusher pops up, that same frame's secondary order re-inserts the tail node, the list forms a loop pointing at itself, and the screen can freeze.

## Caveats
- **Idle Order and Seek Range apply to the whole unit type.** Every player's units of that type become ambushers. To keep them apart from regular troops, use a hero slot or a unit type set aside for this.
- **Always pair normal units with the death guard and transition guard.** Run `171` and `170` as-is without them and the unit reads a missing animation slot or stalls waiting for an end signal.
- **Do not use it on the five Ghost-type units.** Ghost, Kerrigan, Stukov, Duran and Infested Duran have a hard-coded engine exception that treats their search radius as 0 while cloaked, shrinking detection to about 64 pixels.
- **Lower Seek Range for mobile units with range upgrades.** The upgrade bonus is also added to the detection radius; if it grows past weapon range, the unit chases enemies and leaves formation. The demo uses Dragoon `0` (+2), Marine `1` (+1), Photon Cannon and Siege Tank `3`, Goliath `2`.
- **Enemy detectors expose them.** If the enemy has a detector such as an Observer or Science Vessel, cloaked ambushers are revealed and can be attacked first.
