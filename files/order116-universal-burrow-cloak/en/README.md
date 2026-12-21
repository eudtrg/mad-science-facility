# Burrowing Marines and a Battlecruiser Cloaking Field

## What the video shows
- The Marine, Zealot and Dragoon on the left are fighting when `[J]` burrows them instantly. They keep their look and only lose their shadows; the enemies stop attacking and the enemy Zealot walks right over them.
- `[K]` brings them back to the surface without a rock, and they fight again.
- `[L]` turns on a cloaking field on the Battlecruiser on the right. Even at 0 energy, the Battlecruiser itself and the nearby Marines, Tank (turret included) and Zealots are cloaked. Pressing it again turns the field off.

## Concepts
```
 Burrow       ① Order 116 at its last state ── straight to burrowed idle (117), no burrow animation
                │
 Unburrow     ② tick 1: secondary order 23 ── drop the burrow cloak first
                tick 2: Order 118 state 1   ── restore the normal look, no unburrow animation
                tick 3: Order 150           ── elevation and collision back to stock
                │
              ③ Burrow history cleanup      ── clear a leftover decloak bit every tick

 Cloak field  ④ Secondary order 131         ── cloak allies within air weapon range; non-Arbiters cloak themselves too
```

### ① Instant burrow — enter Order 116 at its last state
→ Concept card: [Current order](concepts/current-order.md)
Entering Order 116 ([Burrow](reference.md#dat-orders-116)) with [Main Order State](reference.md#cunit-4e) `3` and [Order Signal](reference.md#cunit-4f) bit `4` skips both the movement stop and the burrow animation (animation 25). Setting [Order Queue Timer](reference.md#cunit-85) to `0` makes the slow order 116 run on the very next pass.
- The handler hides the shadow and buff overlays, applies collision ignore, path release, the burrowed and free-cloak flags, the small burrowed selection circle and health bar, elevation `1` and the secondary order [Cloak](reference.md#dat-orders-109), queues [Idle (Burrowed)](reference.md#dat-orders-117) and ends.
- It does not change the main image. So non-Zerg units keep their own look instead of a dirt mound, lose only their shadow, and are fully cloaked to enemies without detection.
- The handler closes the current order right after queuing 117. If the uninterruptible bit (`0x1000`) of [Status Flags](reference.md#cunit-dc) is off on entry, the queued 117 is consumed early and overwritten in the same frame by the default idle order [Guard (Normal)](reference.md#dat-orders-2). If the attack-lock bit (`0x2000`) is on, the switch is delayed. Set both together so it lands exactly on 117.

```eps
function burrowUnit(u) {
    if (canBurrow(u) == 0) return 0;
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFFFDFFF) | 0x1000); // clear attack lock, set uninterruptible
    bwrite(u + 0x4E, 3);                     // state 3: skip the burrow animation
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);   // signal 4: go straight to burrow done
    bwrite(u + 0x85, 0);                     // run the slow order right away
    bwrite(u + 0x4D, 116);                   // Burrow
    return 1;
}
```

### ② Three-tick safe unburrow — skip the unburrow animation
In the stock scripts only the seven Zerg burrowers and the Spider Mine have burrow and unburrow animations (25 and 26). Running Order 118 ([Unburrow](reference.md#dat-orders-118)) from state `0` on a non-Zerg unit reads the missing animation 26: a rock (the stock "missing animation" marker) appears, the sprite can vanish for good, memory is read out of range, or the unit waits forever. So the return is split across three ticks.
- **Tick 1**: while burrowed, put `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)) in [Secondary Order ID](reference.md#cunit-a6) so the burrow-only decloak finishes first, in sync. Set [Main Order State](reference.md#cunit-4e) to `2` to wait at least one tick.
- **Tick 2**: enter Order 118 with state `1` and signal bit `4`. It skips animation 26, clears the burrowed flag and restores the normal selection circle, health bar, buff overlays, shadow and facing.
- **Tick 3**: when 118 reaches state `3`, issue Order 150 ([Reset Collision (2 Units)](reference.md#dat-orders-150)). It restores the sprite's [Elevation Level](reference.md#csprite-0d), which EUD cannot edit directly, to the stock value, lifts collision ignore and pushes overlapping units apart.

`unburrowUnit()` does tick 1, and `pollUnburrow()`, run every frame, reads the state and carries out ticks 2 and 3.

### ③ Burrow history cleanup — the leftover decloak bit
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
A non-Zerg unit that returns this way keeps the sprite's burrow bit ([Draw Flags](reference.md#csprite-0e) `0x40`). If a unit that has burrowed before later enters and leaves a cloaking field unburrowed, the decloak bit (`0x200`) of [Status Flags](reference.md#cunit-dc) can stay set on the owner's side only.
- `pollUnburrow()` clears `0x200` every tick on units where `(flags & 0x310) == 0x200`. Every player clears it together in triggers, so sync holds.

### ④ Area cloaking field — a non-Arbiter caster
Writing `131` ([Cloak Nearby Units (Freezes the casting unit)](reference.md#dat-orders-131)) to [Secondary Order ID](reference.md#cunit-a6) cloaks nearby allies every frame, using the max range of the caster's air weapon ([Units.dat - Air Weapon](reference.md#eud-6616e0)), upgrade bonus included, as the radius.
- Example radii: Ghost, Photon Cannon, Missile Turret, Spore Colony 224 px (7 tiles); Battlecruiser, Valkyrie, Devourer 192 px (6 tiles); Goliath turret ([Sub Unit](reference.md#cunit-70)) 160 px (256 px, 8 tiles, with Charon Boosters); Marine, Dragoon, Hydralisk 128 px (160–192 px with range upgrades). Fields wider than the Arbiter's (160 px) are possible.
- The target filter excludes the caster itself only for the Arbiter and Danimoth. A non-Arbiter caster is therefore included and cloaks itself at 0 energy. Ground units with no air weapon get a radius of 0 and cloak only themselves.
- Buildings are never cloaked. Cast on a Photon Cannon or turret, though, it becomes a fixed cloaking tower that stays visible while hiding allies within 224 px. Cast on a burrowed unit, it becomes an underground cloaking beacon.
- To turn it off, set `109` ([Cloak](reference.md#dat-orders-109)) if the unit is burrowed, to keep its own burrow cloak, or `23` otherwise.

```eps
function setCloakField(u, enable) {
    if (canGrantCloakField(u) == 0) return 0;
    if (enable != 0)                         bwrite(u + 0xA6, 131); // cloak nearby units
    else if ((dwread(u + 0xDC) & 0x10) != 0) bwrite(u + 0xA6, 109); // burrowed: keep own cloak
    else                                     bwrite(u + 0xA6, 23);  // off
    return 1;
}
```

## Caveats
- **Do not stack more than 255 cloaking fields on one unit.** The cloak overlap count ([Is Cloaked](reference.md#cunit-96)) is 8-bit: it wraps to 0 at the 256th, and if the list's tail unit is re-inserted at the 257th, the cloaked unit linked list can form a loop and the game can freeze. Keep secondary order 131 casters and Arbiters at 255 or fewer on one spot.
- **Do not burrow units with turrets or air units.** This burrow does not take the subunit along, so Tank and Goliath turrets stay exposed, and air units get their ground collision bit corrupted by Order 150 on the way back. `canBurrow()` filters out turret bodies, air units, buildings, subunits, powerups, hallucinations, loaded units, units under Lockdown, Stasis or Maelstrom, and units mid cloak transition.
- **Units that have burrowed before may look opaque on the owner's screen.** If such a unit later enters a secondary order 131 or Arbiter field again, it can be drawn opaque instead of translucent. Cloaking, detection and combat on the enemy side are unchanged, and calling `pollUnburrow()` continuously keeps `0x200` from lingering.
- **Do not put a cloaking field on units using another secondary order.** `setCloakField()` only changes the secondary order when it is `23`, `109`, `110` or `131`, so it never overwrites unit training (`38`), hangar production (`63`), Shield Battery recharging (`68`), larva spawning (`78`), creep spreading (`102`) or the hallucination lifetime (`149`). Upgrades and research are main orders and do not use this field.
- **Only units of the caster's own player are cloaked.** Allied units of other players are not. No global data is changed, so nothing spills over to other units or players.
