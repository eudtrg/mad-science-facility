# SCR UMS Reference

<a id="eud-656ca8"></a>

## Weapons.dat - Graphics

`0x656CA8` · 4B × 130 · RW

A Flingy.dat index (0–208) that sets the look and movement of the weapon's projectile.

**Behavior**

- As with unit graphics, the projectile's look goes through Flingy.dat (209) → Sprites.dat (517) → Images.dat (999) in that order.

<a id="eud-656670"></a>

## Weapons.dat - Behavior

`0x656670` · 1B × 130 · RW

A behavior class value that sets how the weapon's projectile flies, homes in and hits.

<a id="eud-657040"></a>

## Weapons.dat - Remove After

`0x657040` · 1B × 130 · RW

The base lifetime (removal time) a weapon projectile (CBullet) lasts before it disappears.

**Behavior**

- When the projectile is created, this value is copied to the CBullet remaining-lifetime field (CBullet+0x61). Depending on the update state, the projectile is simply removed or goes through separate target handling.
- For projectiles that hit at once or disappear early, raising this value a lot does not make them live proportionally longer.

**Uses**

- A reference for timing designs that leave the moments just before a projectile disappears out of the filtered targets, when handling projectiles with a lifetime such as the Scarab.

<a id="eud-6566f8"></a>

## Weapons.dat - Effect

`0x6566F8` · 1B × 130 · RW

A value that sets the explosion type or special status effect applied when the weapon hits.

**Behavior**

- A special weapon effect leaves a caster reference on the hit unit on impact. When another shooter hits it again, the reference changes to the new shooter.

**Caveats**

- The handled values are 0–18 and 21 · 22 · 24. When a bullet of a weapon set to 19 · 20 · 23 or to 25 or more hits, the game ends.

**Uses**

- Used for a technique that reads the caster reference left on impact by a special weapon effect to track the shooter that last hit the unit.

<a id="cbullet-61"></a>

## timeRemaining

`0x64B349` · 1B × 100 · DMY

The logical storage field that corresponds to a bullet's (CBullet) remaining lifetime (timeRemaining). Remastered's logical projectile table is a stand-in space (initial value 0) that does not supply real projectile data, so it cannot read or change a real bullet's lifetime.

**Behavior**

- The native remaining lifetime field at CBullet+0x61 in the real engine. Remastered has no matching logical EUD address. The Weapons.dat - Remove After value is copied in when the projectile is created.
- On creation the initial lifetime is copied from Weapons.dat - Remove After. Depending on the update state, it leads to plain removal or separate target handling.

**Caveats**

- In Remastered the logical CBullet array does not provide real source, target or lifetime data, so it cannot be used to track projectiles or control their lifetime.
- It has no matching logical EUD address, so triggers cannot read or change it directly. The lifetime is set with Weapons.dat - Remove After before the bullet is fired.

<a id="eud-657470"></a>

## Weapons.dat - Maximum Range

`0x657470` · 4B × 130 · RW

The maximum range (in pixels) at which a weapon attack or weapon-based spell can trigger.

**Behavior**

- Even in techniques that use a target unit reference as a spell target, the cast succeeds only when the weapon's maximum range condition is met.
- Range is measured not by center distance but by the approximate distance between collision box edges, and on diagonals the distance is measured about 7.5% shorter, so attacks actually reach farther than head-on.
- A moving attacker gets extra range equal to its stopping distance, and range upgrades add +32 for Marine · Hydralisk, +64 for Dragoon, +96 for Goliath air, and +64 for Bunker.
- Spell casting range uses this value of the weapon that the order's orders.dat weapon (0x665880) points to, plus upgrades, and the minimum range · attack angle are also read from the same weapon.

**Uses**

- Used for helper UI that reads the aim direction and the weapon's maximum range to show range guide dots on screen.

<a id="eud-656fb8"></a>

## Weapons.dat - Cooldown

`0x656FB8` · 1B × 130 · RW

The base cooldown (in frames) the weapon waits after firing before the next attack.

**Behavior**

- Even if the weapon DAT cooldown is made small, the length of the unit's attack iscript animation can limit the real firing interval.
- A unit's ground · air cooldown (CUnit+0x55 · +0x56) is refilled not on the attackwith frame but right before the attack animation is requested, with the adjusted cooldown plus a random value from -1 to +2.
- For both ground and air attacks, the refilled value is put into both cooldown fields.
- The actual cooldown is this value plus Acid Spore count × max(this value ÷ 8, 3), adjusted for speed and then clamped to 5–250, and the individual spore timers are not read.

**Caveats**

- When a unit's attack order is replaced with a spell order, that spell's rules apply instead of the normal weapon cooldown.

**Uses**

- Used for shot detection and dynamic attack speed: set a distinctive special cooldown value in the weapon DAT, and when an individual unit's cooldown shows that value at the moment of firing, reset it to the wanted wait time.

<a id="cbullet-64"></a>

## source

`0x64B34C` · 4B × 100 · DMY

The logical storage field that corresponds to a bullet's (CBullet) source unit pointer (source). Remastered's logical projectile table is a stand-in space (initial value 0) that does not supply real source or target data, so this field cannot tell who fired a bullet that hit.

**Behavior**

- The native source unit pointer field (source) at CBullet+0x64 in the real engine. Remastered has no matching logical EUD address.
- A hit reaction to a missed bullet or a reaction of nearby allies can also change the auto-target, so this field alone does not prove a direct hit.

**Caveats**

- In Remastered the logical CBullet array does not follow the real projectile objects, so a map cannot use it to attribute a bullet that hit to the unit that fired it.
- It has no matching logical EUD address, so triggers cannot access it directly.

<a id="cbullet-5c"></a>

## target

`0x64B344` · 4B × 100 · DMY

The logical storage field that corresponds to a bullet's (CBullet) target unit pointer (target). Remastered's logical projectile table is a stand-in space (initial value 0) that does not supply real source or target data, so this field cannot tell what a bullet hit.

**Behavior**

- The native target unit pointer field at CBullet+0x5C in the real engine. Remastered has no matching logical EUD address. The engine reads it internally on the target-handling branch of the projectile update.
- A real bullet's remaining lifetime is copied from Weapons.dat - Remove After. Depending on the update state, the bullet goes through plain removal or separate target handling that uses this target pointer.

**Caveats**

- In Remastered the logical CBullet array does not follow the real projectile objects, so a map cannot use it to attribute who was hit.
- It has no matching logical EUD address, so triggers cannot read or change it directly.

<a id="cbullet-58"></a>

## targetX

`0x64B340` · 2B × 100 · DMY

<a id="cbullet-5a"></a>

## targetY

`0x64B342` · 2B × 100 · DMY

<a id="eud-656888"></a>

## Weapons.dat - Splash Inner Radius

`0x656888` · 2B × 130 · RW

Inner splash radius (100% damage zone) of an area-attack weapon.

<a id="eud-665880"></a>

## Orders.dat - Targeting

`0x665880` · 1B × 189 · RW

<a id="eud-664b00"></a>

## Orders.dat - Use Weapon Targeting

`0x664B00` · 1B × 189 · RW

<a id="eud-657998"></a>

## Weapons.dat - Target Flags

`0x657998` · 2B × 130 · RW

A bit mask that sets which targets a weapon or weapon-based spell can attack or cast on.

**Behavior**

- Combines bits for air, ground and terrain with bits such as mechanical, organic and non-building to limit valid targets.
- The bits are 0x01 air, 0x02 ground, 0x04 mechanical, 0x08 organic, 0x10 non-building, 0x20 non-robotic, 0x40 terrain, 0x80 organic or mechanical, 0x100 own, and 0x200 and above are not checked.

<a id="eud-664e00"></a>

## Orders.dat - Energy Technology

`0x664E00` · 1B × 189 · RW

<a id="eud-663320"></a>

## Units.dat - Attack Unit Order

`0x663320` · 1B × 228 · RW

The order ID run when the unit attacks a specific enemy target.

**Behavior**

- Setting a spell order instead of the normal attack order can make the unit follow that spell's cast and range rules instead of the normal weapon cooldown.

<a id="eud-664d40"></a>

## Orders.dat - Animation

`0x664D40` · 1B × 189 · RW

The iscript animation number that the common spell-casting order requests from all of the caster's images. Other orders do not read this field.

**Behavior**

- In the stop branch, the matching end animation depends on the main image's current animation number (for example, 2·5 give 8 and 3·6 give 9).
- Even if an order only returns immediately on the slow path (for example, 12·13), the slow path is separate from the normal update, so it does not mean there is no screen change at all.

**Caveats**

- Playing a death animation on a living unit is a visual effect that is separate from the unit's real death state. Forcing an animation that the target image's iscript does not declare risks a crash.

**Uses**

- Used to play only a specific iscript animation, such as death, on a living object.

<a id="cunit-4f"></a>

## Order Signal

`0x59CCF7` · 1B × 1700 · RW

A bit flag field that passes completion and transition signals between the iscript animation and the main order state machine. It is used to advance an order to its next step or end it when the animation reaches a certain point.

**Behavior**

- When the iscript sigorder opcode sets a given bit, the main order handler detects that bit and switches to the next step or the return order.
- Bit 0x01 is consumed as the completion signal for warp-in, appearance re-creation and the like, and bits such as 0x02 and 0x04 are condition flags for certain transformation, special order and animation paths.
- In appearance re-creation effects for turrets, Vespene Geysers and the like that pick frames by tileset, the order, state and signal combination drives the animation rerun, and the chosen graphic stays even after the global tileset or script setting is restored.
- The morph order (42) turns into the target type at once on receiving bit 0x04 in state 2, and a spell order that uses a projectile ends only after receiving bit 0x02 after the cast.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Giving a warp-in-type order to a unit with no WarpIn animation, or with an iscript header that does not set the end signal bit (0x01), means no completion signal arrives, and the order state can keep waiting.
- On paths that need the full script setting (Use Full Iscript), such as updating the Vespene Geyser image by tileset, the graphic changes only when that setting is applied too.
- Giving the warp-in order to an image without a WarpIn animation makes the engine run the start of iscript.bin or data outside the header as script without checking that entry.

**Uses**

- Controlling appearance re-creation and completion return: updates tileset-based frames with an order ID, state and signal combination, or writes the completion signal bit (0x01) directly to a waiting warp-in effect to return it to its default order.
- Controlling morphing and cinematic progress: changes the order state and signal bits together in morphing, infestation, nuke launch cinematics and the like to advance effect stages.
