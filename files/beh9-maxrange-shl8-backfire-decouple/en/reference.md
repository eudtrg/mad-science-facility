# SCR UMS Reference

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

<a id="eud-657780"></a>

## Weapons.dat - Splash Outer Radius

`0x657780` · 2B × 130 · RW

Outer splash radius (25% damage zone) of an area-attack weapon.

**Behavior**

- The outer radius and damage amount are read on hit · explosion, so values changed after firing also apply to that bullet, and damage in this zone is exactly 1/4, with a minimum damage of 0.5.

<a id="eud-6570c8"></a>

## Weapons.dat - Splash Middle Radius

`0x6570C8` · 2B × 130 · RW

Middle splash radius (50% damage zone) of an area-attack weapon.

**Behavior**

- The medium radius and damage amount are read on hit · explosion, so values changed after firing also apply to that bullet, and damage in this zone is exactly half, with a minimum damage of 0.5.

<a id="eud-656888"></a>

## Weapons.dat - Splash Inner Radius

`0x656888` · 2B × 130 · RW

Inner splash radius (100% damage zone) of an area-attack weapon.

<a id="cunit-119"></a>

## Stasis Timer

`0x59CDC1` · 1B × 1700 · RW

<a id="eud-656eb0"></a>

## Weapons.dat - Damage Amount

`0x656EB0` · 2B × 130 · RW

Base damage of one weapon hit.

**Behavior**

- At map load, only the weapon entries customized in the UNIS/UNIx section are written to the runtime DAT table. Marking an entry as default does not restore values overwritten earlier.
- At map load, unit settings are processed in reverse order from 227. A unit with a subunit uses the subunit's ground and air weapon entries, and the write for weapon number 130 is skipped.
- A projectile carries only the weapon number in flight and reads this value and upgrades on hit, so if the value is changed between firing and hit, the value at hit time is used.
- Damage is computed as (base + bonus × upgrade) × 256, the splash medium · outer zones are exactly 1/2 · 1/4, the fraction is dropped after the damage type multiplier, and the minimum damage is 0.5.
- Irradiate tick damage reads only this value and Cooldown of weapon 34 and is set to (damage × 256) ÷ Cooldown, and upgrades and bonus damage are not read.

**Caveats**

- It applies to every unit that shares the same weapon ID, so a temporary damage change such as a critical hit is restored to the original value afterward.
- It is an array of 2-byte elements, so a DWORD access covers the damage of two adjacent weapons. To change only one weapon, match the word alignment and the mask width.

**Uses**

- Change weapon damage at game start to give existing unit types a new combat role.
- Used for critical hit and skill effects that raise weapon damage only at a specific attack moment and then restore it.

<a id="eud-656ca8"></a>

## Weapons.dat - Graphics

`0x656CA8` · 4B × 130 · RW

A Flingy.dat index (0–208) that sets the look and movement of the weapon's projectile.

**Behavior**

- As with unit graphics, the projectile's look goes through Flingy.dat (209) → Sprites.dat (517) → Images.dat (999) in that order.

<a id="eud-6c9ef8"></a>

## Flingy.dat - Top Speed

`0x6C9EF8` · 4B × 209 · RW

A table that stores, per Flingy number, the default top speed applied under Flingy movement control. It decides the maximum movement speed of units and projectiles that use this movement type.

**Behavior**

- When a unit that uses Flingy control is created, this value is read to initialize CUnit+0x34 (Flingy Top Speed), and together with Acceleration and Halt Distance it decides movement behavior.
- The conditions for a change to apply differ between existing and new objects, so a DAT change alone may not immediately change the speed of units already created.
- Script-driven movers that update their position with the iscript move opcode do not follow this table's cap, because on firing or moving the script overwrites the top speed field or moves the position directly.
- The maximum distance a Flingy-controlled unit moves per frame is CUnit+0x34 ÷ 256 px.
- The adjusted top speed is 1.5 times with a speed upgrade (minimum 0x355, 0x6AB for types 70 · 80 · 88) and half under Ensnare.

**Caveats**

- For script-driven movers (for example, the Scarab), changing this table or the object's top speed does not change the real movement speed or hit timing.
- To change the speed of units that already exist too, edit the top speed field of each CUnit.

**Uses**

- To give every unit of a type the same flying or movement speed, set it once in this table instead of walking through CUnits every frame to overwrite it, which cuts processing load.
- Set up the movement speed of small display-only decoration units together with Flingy.dat - Sprite Index.

<a id="eud-656990"></a>

## Weapons.dat - Attack Angle

`0x656990` · 1B × 130 · RW

The maximum angle deviation within which a unit can fire its weapon or cast a spell toward a target.

**Behavior**

- The angle limit of spell casting also uses this value of the weapon that the order's orders.dat weapon (0x665880) points to, and if the facing difference exceeds this value, the spell is not cast on that frame.

<a id="eud-6616e0"></a>

## Units.dat - Air Weapon

`0x6616E0` · 1B × 228 · RW

The Weapons.dat index (0–129) the unit type uses to attack air targets. Value 130 means no weapon.

**Behavior**

- When a unit has a subunit, applying map settings uses the subunit's ground and air weapon entries instead of the parent unit's, and value 130 skips the weapon write.
- A unit created after its graphics and its ground and air weapon numbers are changed is shown with the new body and attacks with the bullets of the new weapons.

**Caveats**

- When some secondary orders are given to a unit, it may not work unless the ground and air weapon number settings are matched too.

**Uses**

- Initialize combat data per unit kind to separate the behavior of combat units and map markers.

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

<a id="eud-6644f8"></a>

## Units.dat - Graphics (Flingy ID)

`0x6644F8` · 1B × 228 · RW*

> Takes effect only when all 4B (u8×4) are 0–208 (209 or more is ignored)

The Flingy.dat index (0–208) that links the unit type to its look and basic movement traits.

**Behavior**

- This value selects a Flingy.dat entry (209 entries in total), and the Flingy in turn points to Sprites.dat (517) and Images.dat (999). This chain decides the unit's look.
- A write reaches the real Flingy table only when every element value is below 209.
- This value is read when a unit is created and becomes the new unit's look, and the ground · air weapon numbers are read separately at every attack.

**Caveats**

- Setting a weapon projectile Flingy number (141–171, 201–206) for a unit can make the turn radius field (CUnit+0x22) overflow from 255 to 0 while turning, and the game can crash from a division by zero during deceleration.
- Out-of-range Flingy numbers of 209 or more do not take effect as valid entries.

**Uses**

- At game start, link a different Flingy to an existing unit type to build the look of new unit kinds, city markers, decoration units and guide dots.
- Set it together with the collision size, elevation and movement speed DAT values to make decoration objects or preview units.

<a id="eud-6ca318"></a>

## Flingy.dat - Sprite

`0x6CA318` · 2B × 209 · RW

A table that sets the Sprites.dat sprite number (0–516) linked to each Flingy number. It is the middle link table that connects Flingy and sprites in the unit and weapon graphics chain.

**Behavior**

- The graphics reference chain goes Units.dat (or Weapons.dat) → Flingy.dat - Sprite Index → Sprites.dat - Image Index → Images.dat.
- Changing the linked sprite number changes not only the main image tied to that sprite but also the selection circle number, HP bar length and vertical offset settings, all following the new sprite.

**Caveats**

- The valid sprite index range is 0–516. Changing a selectable unit to a sprite in the 0–129 range, which has no selection circle entry, can affect the selection UI display.

**Uses**

- Set up the movement speed (Top Speed·Acceleration) and the sprite of small decoration units or custom units together in Flingy.dat.
- Where writes to the Sprites.dat HP bar length and selection circle tables are not stored, swap to a different sprite number to change the selection circle size and HP bar length indirectly.

<a id="eud-6c9c78"></a>

## Flingy.dat - Acceleration

`0x6C9C78` · 2B × 209 · RW

A table that stores, per Flingy number, the default acceleration applied under Flingy movement control. It decides the rate of acceleration up to the top speed.

**Behavior**

- It applies to the movement acceleration of units that use Flingy control and forms their movement traits together with Top Speed, Halt Distance and Turn Radius.
- The conditions for a DAT change to apply differ between existing objects and newly created ones, so to change the acceleration of a unit that already exists, adjust its CUnit+0x48 field as well.
- For script-driven movers that move with the iscript move opcode (for example, the Scarab), changes to Flingy.dat acceleration and top speed do not affect the real movement speed or hit timing.
- For a Flingy-controlled unit, the speed goes up or down by CUnit+0x48 ÷ 256 px/frame every frame, and the braking distance is computed as speed² ÷ (2 × acceleration).

**Caveats**

- For units and projectiles whose Movement Control is not Flingy control, changing this table does not change movement speed.
- For units already created, a DAT change alone may not update the acceleration field inside the object, so existing and new objects are handled separately.

**Uses**

- Adjust the starting acceleration feel of ground and air units or small display-only decoration units, or adjust it together with the turn radius to make movement that keeps its current direction even under a move order.

<a id="eud-6c9930"></a>

## Flingy.dat - Halt Distance

`0x6C9930` · 4B × 209 · RW

A table that stores, per Flingy number, the default halt distance (Halt Distance) at which a unit starts to slow down and brake as it nears its destination.

**Behavior**

- It applies to the deceleration and stopping behavior of units that use Flingy control, together with Top Speed and Acceleration. The conditions for a DAT change to apply differ between existing objects and newly created ones.

**Caveats**

- For units that do not use Flingy control, changing this table does not change the braking distance.

**Uses**

- Adjust it together with the top speed and acceleration of ground and air units that use Flingy control to tune how far they slide when stopping (braking distance).

<a id="eud-6c9e20"></a>

## Flingy.dat - Turn Radius

`0x6C9E20` · 1B × 209 · RW

A table that sets, per Flingy number, the default turn speed (Turn Radius) used when moving and turning. It is copied as the initial value of CUnit+0x22 when a unit is created.

**Behavior**

- A larger value turns faster and a smaller value makes a wider turning circle. Together with Top Speed and Acceleration, it decides how the unit turns.
- To apply the same turn speed to every unit of a type, this table can set the initial value instead of writing to each object every tick.

**Caveats**

- Using a weapon projectile Flingy number (141–171, 201–206) for a unit can make the turn radius (CUnit+0x22) of a turning object overflow from 255 to 0, and the client can crash from a division by zero in the deceleration calculation.
- On an air unit with Graphics Turns 1, a turn radius of 0 can crash the game while it moves, so it is kept from becoming 0.

**Uses**

- Set the default turn speed of all flying or ground units of a type at once, at creation or through the DAT, to remove the cost of walking through objects every frame.
- Adjust the turn and acceleration values of both the type and the individual unit to build special movement that keeps its current direction even when given a move order.

<a id="eud-6c9858"></a>

## Flingy.dat - Movement Control

`0x6C9858` · 1B × 209 · RW

A table that sets the movement physics control type per Flingy number (Flingy physics control, partial movement, iscript-based movement). It decides whether the Flingy.dat speed, acceleration and halt distance apply to the real movement.

**Behavior**

- Units that use Flingy control move according to the Flingy.dat Top Speed, Acceleration and Halt Distance settings, and the conditions for a change to apply differ between existing and new objects.
- For units that use iscript control, the position is updated by move opcodes in the image's iscript instead of the Flingy physics values.

**Caveats**

- For units whose movement type is not Flingy control, changing the Flingy.dat speed, acceleration or halt distance does not change their movement.
- When choosing special-purpose units such as input relay units, their default movement type and whether they can be given to another player are checked together.

**Uses**

- Switch a ground unit's movement type to Flingy control to tune its acceleration, deceleration and movement speed with Top Speed, Acceleration and Halt Distance.

<a id="cunit-24"></a>

## Flingy ID

`0x59CCCC` · 2B × 1700 · RW

The Flingy.dat entry number an individual unit uses (16-bit, copied from Units.dat - Graphics at creation).

**Behavior**

- Holds the Flingy number linked to the unit's movement physics (top speed, acceleration, turn radius, movement type) and its base sprite definition.
- Adjusting the type's (Flingy.dat) and the individual unit's turn and acceleration values together can change movement behavior, such as keeping the current direction even after a move order.

**Caveats**

- Giving a unit a weapon Flingy number (141–171, 201–206) can overflow Flingy Turn Radius (CUnit+0x22) from 255 to 0 during turning, causing a crash from a division by 0 when slowing down.

<a id="cunit-27"></a>

## Flingy Movement Type

`0x59CCCF` · 1B × 1700 · RW

A 1-byte field holding an individual unit's movement control method (Flingy physics control, iscript control, etc.), initialized from Flingy.dat - Movement Control at creation.

**Behavior**

- Depending on the movement control method, the engine either computes top speed, acceleration and braking distance with Flingy physics or handles movement with the iscript move opcode.
- For iscript-movement units, the initial top speed (CUnit+0x34) is the average of the move amounts in the walking animation, and the per-tick move does not update CUnit+0x34.
- For ground units with Flingy control, changes to top speed, acceleration and braking take effect on actual movement, and the conditions for applying them differ between existing units and newly created ones.

**Caveats**

- Changing Flingy.dat - Movement Control does not change this field for units that already exist, so it is written directly for existing units.
- A dummy unit for input detection is chosen with both its default movement type and its compatibility with ownership transfer in mind.

**Uses**

- Sets and keeps a ground unit's movement control on Flingy mode while adjusting top speed, acceleration and braking to implement custom handling such as inertial movement.

<a id="cunit-34"></a>

## Flingy Top Speed

`0x59CCDC` · 4B × 1700 · RW

A 32-bit field holding an individual unit's Flingy top movement speed, initialized at creation from Flingy.dat - Top Speed and the like.

**Behavior**

- Used as the maximum speed a unit can accelerate to in Flingy-controlled movement.
- The iscript setflspeed opcode updates only this field, while the move opcode goes through state correction and updates the current movement speed and the X/Y speed components.
- For iscript-movement units, the initial top speed is the average of the move amounts in the walking animation, and the move run every tick does not update this field.
- Units that call setflspeed repeatedly in their iscript (for example, the Scarab) overwrite this field again at each movement step.
- Weapon cooldown does not read this field. Stim Pack and the attack speed upgrade (CUnit+0xDC bit 29) add +1 and Ensnare adds -1, and if the sum is positive the cooldown is halved (minimum 5).

**Caveats**

- For normal walking units driven by iscript, changing this field does not change the movement coordinates of the same frame, and units that run setflspeed repeatedly get this field overwritten again after firing.
- For the same flight speed all the time, setting it at creation or in Flingy.dat - Top Speed is more efficient than writing it to every unit every tick.
- A unit that walks with iscript move (CUnit+0x27=2) does not read this field in movement processing, so changing it has no effect on its coordinates in later frames.
- At a current speed of 46341 (about 181 pixels/frame) or more, the braking distance calculation overflows and forced deceleration occurs.

**Uses**

- Used to adjust per-unit speed limits of air and flying units with Flingy-controlled movement.

<a id="cunit-48"></a>

## Flingy Acceleration

`0x59CCF0` · 2B × 1700 · RW

A 16-bit field holding an individual unit's Flingy movement acceleration (copied from Flingy.dat - Acceleration at creation).

**Behavior**

- In Flingy movement control, used as the acceleration rate for reaching the top speed (CUnit+0x34) from a standstill or for slowing down.
- Adjusting the type's and the individual unit's turn radius (CUnit+0x22) and acceleration together can change maneuvering, such as keeping the current direction even after a move order.

**Caveats**

- In Halt precision movement of air units, setting the acceleration too high can cause a large error from the target coordinates.
- The current speed scalar is CUnit+0x38 (customary name Move Acceleration), not this field.
- When acceleration is greater than current speed, deceleration drops the speed to 0 at once and the coordinate update is skipped, while acceleration raises the speed straight to top speed, so precise Halt movement goes far off.

**Uses**

- Used to tune the acceleration and deceleration response of air and flying units individually, or adjusted with the turn radius for fixed-direction movement effects.
