# Units That Move but Cannot Attack or Cast

## What the video shows
- `[J]` A High Templar, a Battlecruiser, a Photon Cannon and a Siege Tank try to attack, cast Psionic Storm and fire the Yamato Gun at enemies, but nothing comes out and no energy is spent. The Photon Cannon stays in place while the other three move back and forth freely.
- `[K]` Twelve Marines pass through a narrow Pylon choke without jittering and fire not a single shot at the enemy Archons right next to them.
- `[L]` Clearing the bit brings back the Photon Cannon, the Siege Tank turret, the Yamato Gun, Psionic Storm and Marine fire all at once.

## Concepts
```
 ① Two firing gates     ── only basic attack firing and the 16-spell firing check pathing-flag bit 1
        │                  when it is set, the order stays and only the shot is skipped
        ▼
 ② Turrets and stop bit ── turrets check the subunit's bit; ground units also clear bit 2
        │
        ▼
 ③ Re-arming            ── movement-state resets and overlap resolution clear bit 1, so write it again
        │
        ▼
 ④ Release              ── clearing bits 1 and 2 lets the unit fire from the next tick
```

### ① Two firing gates — one bit stops attacks and spells
→ Concept card: [Current order](concepts/current-order.md)

The "can this unit attack now" check returns 0 when bit 1 (`0x02`) of [Pathing Flags](reference.md#cunit-105) is set. Two paths go through that check.
- Basic attack firing: [Attack Unit (Normal)](reference.md#dat-orders-10), [Attack In Range](reference.md#dat-orders-11), the interceptor's [Move&Attack (Interceptor)](reference.md#dat-orders-64) and the turret's [Attack (Subunit)](reference.md#dat-orders-22).
- Shared spell firing, for 16 spells: Yamato Gun, Lockdown, Dark Swarm, Parasite, Broodlings, EMP, Psionic Storm, Irradiate, Plague, Consume, Ensnare, Stasis, Restoration, Disruption Web, Optical Flare and Maelstrom.
- Units on Hold Position (except turreted Siege Tanks and Goliaths) and automatic attacks from Photon Cannons, Sunken Colonies, Missile Turrets and Bunkers still fire with this bit set. In the demo, the Photon Cannon is blocked because a trigger gives it the [Attack In Range](reference.md#dat-orders-11) order. Units on Hold Position are blocked by switching their order to `2` (guard).

When the check returns 0, only the shot returns early. The order in [Main Order ID](reference.md#cunit-4d) is not cancelled, and neither the energy cost nor the cast-time movement lock happens. So the unit just walks around after an attack or cast command, and move, kite and retreat commands work as usual. No global table is touched, so other units of the same type are unaffected.

```eps
// Air units, buildings, turreted units: call once after movement state is non-zero
function applyDisarmSilence(u) {
    var v = bread(u + 0x105);
    bwrite(u + 0x105, (v & 0xFB) | 0x02);   // clear bit 2, set bit 1
    var sub = dwread(u + 0x70);              // turret subunit
    if (sub != 0) {
        var sv = bread(sub + 0x105);
        bwrite(sub + 0x105, (sv & 0xFB) | 0x02);
    }
}
```

### ② Turrets and stop bit — write the subunit too, and clear bit 2
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- For Siege Tanks and Goliaths, the turret's firing order checks the pathing flags of the turret that [Sub Unit](reference.md#cunit-70) points to, not the body. Writing only the body leaves the turret firing, so write the same value to both.
- When a ground unit stops with bit 1 set, the engine also sets bit 2 (`0x04`). If bit 2 stays set while a dense group resolves overlaps, its path is forcibly discarded and the unit jitters. Writing `(value & 0xFB) | 0x02` every time clears bit 2 as well, and the group passes cleanly through narrow chokes.

### ③ Re-arming — when bit 1 gets cleared
- Right after spawning, and whenever burrow, unburrow, lift-off, landing, loading, unloading, siege transforms or morphing return [Movement State](reference.md#cunit-97) to `0`, the next tick's movement init clears bit 1.
- Bits 1 and 2 are also cleared together when a ground unit finishes resolving overlaps.
- So air units, buildings and turrets only need one write after [Movement State](reference.md#cunit-97) becomes non-zero, and the bit stays. Ground units and units going through the state changes above get the same value written every frame.

### ④ Release — clearing both bits fires right away
Apply `& 0xF9` to [Pathing Flags](reference.md#cunit-105) on both the body and the turret to clear bits 1 and 2 at once. Basic attacks and spells fire again from the next tick. Leaving bit 2 set causes the path jitter above, so clear both together.

### Carrier interceptors
The bit on the Carrier body does not stop interceptor launches. Attacks are only blocked when each interceptor (unit `73`) keeps bit 1 set. For a Carrier, the [Vulture - Spider Mines](reference.md#cunit-c0) field is the head of the in-hangar interceptor list, the [Building - Addon Building Type](reference.md#cunit-c4) field is the head of the launched interceptor list, and the counts are in [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) and [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9). Walk both lists and write bit 1 every frame; to release, apply `& 0xF9` along the same lists.

## Caveats
- **Abilities that skip these gates are not blocked.** Carrier interceptor launches, Reaver scarabs, Infested Terran suicide attacks, Spider Mine laying and detonation, Medic Heal, Stim Packs, nuke drops and Scanner Sweep still work. Scourge suicide goes through the basic attack gate, so it is blocked.
- **Siege Tanks and Goliaths need the turret written too.** Writing only the body leaves the turret firing.
- **Bit 1 is cleared right after spawning and after state changes.** A value written on the first tick while [Movement State](reference.md#cunit-97) is `0` does not stay. Ground units and units that burrow, transform, lift off or land need it written every frame.
- **One shot can slip out on the frame a unit stops on arrival.** On the frame a collision-handled ground unit stops after moving ([Movement State](reference.md#cunit-97) `0x0B` → `0x0C`), the movement step clears bit 1, which can open a one-shot window in that frame's attack step. If a chasing melee or ground attacker must be blocked without a single-tick gap, handle this window separately.
- **Do not write to dead or freed unit slots.** Check that [Main Order ID](reference.md#cunit-4d), [HP](reference.md#cunit-08) and [Sprite](reference.md#cunit-0c) are non-zero first, and run the same check on the turret pointer.
