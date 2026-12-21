# Airship Turrets That Fire in Every Direction While Flying

## What the video shows
- `[J]`: A Battlecruiser carrying a Siege Tank turret flies around a square while the turret keeps firing at the Marine in the middle. When the gunner, P2, right-clicks a Zealot, the ship keeps flying and only the turret switches to the Zealot.
- `[K]`: The moment a Dragoon shoots the Zergling in front of it, an invincible Ultralisk across the map dies and the Dragoon is unharmed. Next it shoots a Marine inside Dark Swarm three times and hits every time. Last, it shoots a Zergling and a distant Defiler gains 50 energy.

## Concepts
```
 Stock     Host U ◀── Sub Unit ──▶ Turret T                         point at each other
 Changed   Host U ─── Sub Unit ──▶ Turret T ─── Sub Unit ──▶ Stationary dummy D
             position: T rides on U      firing: checks whether D is moving
                                         range: measured from D's box

 ① Cut the link        ── change only the turret's Sub Unit to D
 ② Moving shot         ── the host flies, but D stands still, so the turret keeps firing
 ③ Split the gunner    ── put the host in P2's selection slot and P2's right-click only retargets the turret
 ④ Swap bullet owner   ── a shooter with the subunit flag on fires bullets owned by its Sub Unit
```

### ① Cut the link — only the turret's Sub Unit goes to a stationary dummy
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- Air hosts have no turret. Right before `CreateUnit`, set that type's [Units.dat - Subunit 1](reference.md#eud-6607c0) to a turret type (`4` Goliath turret, `6` Siege Tank turret) and restore it in the same tick. You get a host and turret pair pointing at each other through [Sub Unit](reference.md#cunit-70).
- Then change only the turret's Sub Unit to a dummy D placed in the middle of the combat area. The host → turret link is untouched, so the turret still rides on the host.
- D is an Overlord made invincible and parked with [Hold Position (Normal)](reference.md#dat-orders-107). Several ships can share one D.

```eps
const origSub = wread(UNITS_SUBUNIT1 + hostUid * 2);
wwrite(UNITS_SUBUNIT1 + hostUid * 2, turUid);   // briefly give the air host a turret type
CreateUnit(1, hostUid, loc, owner);
wwrite(UNITS_SUBUNIT1 + hostUid * 2, origSub);  // restore in the same tick

const tPtr = dwread(u + 0x70);                  // host → turret
if (tPtr == 0 || wread(tPtr + 0x64) != turUid) return 0;
dwwrite(tPtr + 0x70, dummyD);                   // turret → stationary dummy D
```

### ② Moving shot — position follows the host, firing looks at D
- Turret positioning follows the host's Sub Unit and places the turret on top of the host. That part is stock.
- The turret's firing order [Attack (Subunit)](reference.md#dat-orders-22) checks whether a unit is moving in the [Movement Flags](reference.md#cunit-20) of the unit its own Sub Unit points to, not the host. That unit is D, so the turret never stops and fires 360 degrees while the host flies. No trigger line touches the attack; the host only gets move orders.
- The turret's range is also measured from D's box, not from the turret itself. So D must be airborne, invincible and stationary in the middle of the combat area for targets to stay in range wherever the ship flies.

### ③ Split the gunner — put the host in P2's selection slot
- Per-player selections live in the global table [Player 1 Selection Group](reference.md#eud-6284e8), 48 bytes (12 slots) per player. Fill P2's fixed slot in that table (`0x628518`) with `[U, 0, 0, …]`.
- When P2 then right-clicks an enemy, the host U's move order (order 6, [Ignore (Normal)](reference.md#dat-orders-6)) stays untouched and only the linked turret's [Order Target Unit](reference.md#cunit-5c) switches to the new enemy. P1 keeps flying, P2 only aims the turret.
- In the video, the moment P2 selects its own dummy unit, the selection slot is replaced with `[U, 0]`.

### ④ Swap bullet owner — a shooter with the subunit flag briefly on
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md) · [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- When a bullet is created and the shooter type's [Units.dat - Advanced Flags](reference.md#eud-664080) has `0x10` (subunit) on, the bullet's [source](reference.md#cbullet-64) gets the shooter's Sub Unit instead of the shooter. This is the stock rule that credits turret bullets to the host.
- The obstacle is the range check. It also follows Sub Unit when that bit is on, without checking for null. Turn the bit on for a standalone unit and its Sub Unit is 0, so the game crashes.
- So the shooter is a Dragoon, which fires 7 ticks after starting its attack animation. On tick F, with the bit off, it passes the range check with [Attack Unit (Normal)](reference.md#dat-orders-10) and enters the attack animation. On tick F+1, set [Main Order ID](reference.md#cunit-4d) to [Nothing 2 (Normal)](reference.md#dat-orders-23) so the range check is never called, then turn the bit on and write the intended owner into the shooter's Sub Unit. On tick F+7 the animation creates the bullet with that owner; restore everything as soon as the animation ends.

```eps
function enterHijackWindow(shooterS, uid, origFlags, srcPtr) {
    if ((bread(shooterS + 0x20) & 8) == 0) return 0; // reject unless the attack animation is running
    bwrite(shooterS + 0x4E, 0);
    bwrite(shooterS + 0x4D, 23);                     // Nothing 2: the range check is not called
    dwwrite(UNITS_FLAGS + uid * 4, origFlags | 0x10); // subunit flag
    dwwrite(shooterS + 0x70, srcPtr);                // unit to own the bullet (0 = no owner)
    return 1;
}
```

The shooter's ground weapon is set through [Units.dat - Ground Weapon](reference.md#eud-6636b8) to the instant weapon `2` (C-10 Canister Rifle). The owner you pick and how you change the weapon give three results.
- **Remote kill**: owner = an invincible hero across the map, [Weapons.dat - Behavior](reference.md#eud-656670) `6` (suicide after attack). The unit that self-destructs becomes the bullet owner, so the shooter lives and the invincible hero dies.
- **Ownerless bullet**: owner = `0`, Behavior `6`. With no owner to self-destruct, the shooter survives and keeps firing. Targets inside Dark Swarm skip the miss check and are always hit, and the victim's [Last Attacking Player](reference.md#cunit-90) stays `8` (none), so it does not look for someone to retaliate against.
- **Remote Consume**: owner = a distant friendly Defiler, [Weapons.dat - Effect](reference.md#eud-6566f8) `14` (Consume). When the shooter hits a Zergling, Consume's +50 energy goes to the Defiler that owns the bullet, at any distance.

## Caveats
- **Use only the supported host and turret combinations.** Air hosts must be the Battlecruiser (`12`), Wraith (`8`) or Science Vessel (`9`), which have overlay position data for mounting a turret; the Carrier (`72`) and others do not work. Turrets must be the Goliath turret (`4`) or Siege Tank turret (`6`), which have a walking animation; never use the siege-mode turret (`31`).
- **Never leave Sub Unit empty on a unit with the subunit flag on.** With the flag on and Sub Unit 0, the range check in attack and acquire orders crashes the game. Always link turrets to a living, non-subunit dummy D, and use ownerless bullets only inside the attack-animation window guarded by [Nothing 2 (Normal)](reference.md#dat-orders-23).
- **The tables you change are shared by the whole map.** Subunit 1, Ground Weapon, Advanced Flags, Behavior and Effect apply to every player's units and weapons of that type. Restore Subunit 1 in the same tick the host is created, and restore the subunit flag and weapon values as soon as the window and the effect are done.
- **Keep dummy D airborne, invincible and stationary in the middle of the combat area.** It is the reference point for the turret's range. D survives when a ship dies, so other ships can keep sharing it.
