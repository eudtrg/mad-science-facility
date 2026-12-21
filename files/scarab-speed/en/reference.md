# SCR UMS Reference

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

<a id="cunit-116"></a>

## Ensnare Timer

`0x59CDBE` · 1B × 1700 · RW

A timer holding the remaining duration of the Ensnare slow effect. While nonzero, the movement and attack speed slow applies, and it goes down by 1 on a multi-frame period.

**Behavior**

- When the iscript move opcode runs and Ensnare Timer is not 0, it acts as -1 in the speed correction (when there is no boost), cutting movement speed to 0.5 times the base.
- If Stim Timer (+0x115) or SpeedUpgrade (0x10000000) is on at the same time, the boost and slow corrections cancel out.
- For units whose parent unit and turret are separate CUnits, the parent unit's Ensnare state is not copied to the turret automatically, so it is synced separately.

**Caveats**

- Writing the timer directly does not attach the Ensnare visual decoration automatically; conversely, overwriting the timer with 0 directly can skip the natural expiry cleanup of the existing decoration.
- Matrix Timer (+0x114), Stim Timer (+0x115) and Lockdown Timer (+0x117) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- Writes a nonzero value to enemy units or iscript move-based projectiles such as Scarabs to make a slow effect that halves movement speed (0.5×).
- Separates the status effect timer from the on-screen effect order, and on turret-type units syncs the parent unit's Ensnare and Acid Spore states with the turret.

<a id="cunit-115"></a>

## Stim Timer

`0x59CDBD` · 1B × 1700 · RW

A timer holding the remaining duration of the Stim Packs (Stimpack) effect. While nonzero, the movement and attack speed boost applies, and it goes down by 1 on a multi-frame period.

**Behavior**

- Unlike Remove Timer (+0x110), which goes down every frame, it is a periodic status effect timer reduced by 1 every several frames.
- When the iscript move opcode runs and Stim Timer is not 0, it is added together with SpeedUpgrade (0x10000000) into the speed boost, raising movement speed to 1.5 times the base. Even with both conditions on, the boost multiplier caps at 1.5×.
- If Ensnare Timer (+0x116) is also nonzero, the boost (+1) and slow (-1) corrections cancel out.

**Caveats**

- Its countdown period differs from Remove Timer (+0x110), so setting the same real duration takes a different raw value conversion.
- Matrix Timer (+0x114), Ensnare Timer (+0x116) and Lockdown Timer (+0x117) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- Combines an HP cost, the Stim Packs timer and local voice on infantry units to make a custom Stim Packs skill or per-type auto-Stim rules.
- Writes a nonzero value to iscript move-based units and projectiles (Scarabs, etc.) to speed up movement 1.5 times without upgrades.

<a id="cunit-dc"></a>

## Status Flags

`0x59CD84` · 4B × 1700 · RW

Stores 32 unit states as a bitmask: air, building, cloaked, burrowed, loaded, collision, invincible, upgrade bonuses and more.

**Behavior**

- 32 state bits share one field, so when changing a particular state, preserve the other bits with mask operations.
- Set, clear and toggle in the SetInvincibility trigger action update the Invincible (0x04000000) bit within the same trigger cycle.
- The IsBuilding (0x00020000) and InAir (0x00000004) bits affect registration in the 48px air repulsion grid and the movement state classification (air path at elevation 12 or higher, no-repulsion path below).
- SpeedUpgrade (0x10000000), Stim Timer (+0x115) and Ensnare Timer (+0x116) are all added into the speed correction of the iscript move opcode.
- In nearby cloaking and burrow handling, the RequiresDetection (0x00000100), Cloaked (0x00000200), CloakingForFree (0x00000800) and Burrowed (0x00000010) bits are used in cloak transitions, energy drain and exclusion from drag selection.
- Some unfinished buildings and special state bit combinations affect the sight radius calculation and whether multiple selection is allowed.
- Triggers run after that frame's unit · bullet updates, so invincibility turned on with SetInvincibility blocks combat damage starting from the next frame.
- Weapon cooldown is halved when Stim Timer (+0x115) plus the CooldownUpgrade bit (bit 29) minus Ensnare Timer (+0x116) is positive, and has nothing to do with top speed (+0x34).
- Burrow sets Burrowed (0x10) and CloakingForFree (0x800) together on the animation signal, and unburrow clears both together on the animation signal.
- Cloaking · decloaking of a burrowed unit sets or clears Cloaked · RequiresDetection (0x300) at once, with no gradual transition stage.
- After a cloak order, the image takes 32 frames to become fully cloaked, and decloaking takes 36 frames.
- A unit created with images.dat drawing function 2 · 5 turns on Cloaked · RequiresDetection (0x300) by itself at frame 29 and enters the real cloaked state.
- Normal movement changes the integer position (CUnit+0x28) · the ×256 position (CUnit+0x2C · +0x30) · the sprite position together in the same frame, and target · precise coordinates written by a trigger take effect in the next frame's movement processing.
- When an order with orders.dat Interruptible 0 is active, bit 0x1000 is set, and while 0x1000 or 0x2000 is set, new orders stay in the order queue and apply when the current order ends.
- Drag-box selection looks only at the units.dat unit box size and the sprite position, not at images.dat Clickable.

**Caveats**

- Setting the InBuilding (0x00000020) bit at will without a real building load link makes the firing path read a wrong building reference and crashes the game.
- Turning on only the InAir (0x00000004) bit for a ground obstacle or ground unit does not remove its existing blocking of ground movement automatically; it is removed through a separate path such as shrinking the collision box and reapplying the position.
- Writing the Cloaked (0x00000200) and RequiresDetection (0x00000100) bits directly does not hide every unit's appearance or block clicking, dragging and control group assignment entirely.
- The Invincible (0x04000000) bit alone does not block every map damage and removal path; direct damage calculations handle invincibility, shield absorption and the HP floor separately.
- Some bits such as NoBrkCodeStart (0x00002000) are updated by the engine at any time during iscript and order progress.
- Command · Bring conditions count units in training · construction for At most, and only completed units for At least · Exactly (the same goes for computer players).

**Uses**

- Combines NoCollide (0x00200000) with movement and overlap flags to control clearing temporary jams, easing nearby stalls when creating display units, and knockback position effect conditions.
- Toggles the Invincible (0x04000000) bit to match boss and guardian kill events, temporary protection and per-difficulty unit state adjustments.
- Detects the off transition of NoBrkCodeStart (0x00002000) (on in the previous frame → off now) to detect the end of an attack only once per unit.
- Uses the SpeedUpgrade (0x10000000) and CooldownUpgrade (0x20000000) bits to adjust the movement and attack speed of specific units independently of player upgrades.
- Combines CloakingForFree (0x00000800) and cloaking bits to make cloaking without energy cost or custom energy-draining cloaking.

<a id="cunit-38"></a>

## Current Speed 1

`0x59CCE0` · 4B × 1700 · RW

A 32-bit field holding the unit's current movement speed scalar. Its customary English name is Move Acceleration, but unlike CUnit+0x48, the actual acceleration constant, it holds the current speed.

**Behavior**

- The iscript move opcode and the Flingy movement update go through state correction (acceleration and deceleration flags, etc.) and update the current movement speed and the X/Y speed components (CUnit+0x40/+0x44).
- The iscript setflspeed updates only the top speed (CUnit+0x34). Actual steps and the current speed are handled by move and the Flingy movement step.
- iscript move sets the movement speed directly from the script, so it can ignore the Flingy.dat limit, and it is separate from the acceleration and deceleration speed steps of Flingy control.
- Even if raising the speed components during level flight makes movement faster, the engine corrects the arrival position with normal steps once the unit reaches the target's vicinity.
- For a unit that walks with iscript move, this field and Move Speed (CUnit+0x3C) are cleared to 0 after every movement processing.
- Arrival correction ignores the velocity components and moves the unit straight to the waypoint when this field's value is at least the distance to the next waypoint.

**Caveats**

- The field is labeled Move Acceleration, but the acceleration constant is CUnit+0x48 (Flingy Acceleration); this field is the current speed value.
- The speed field the engine uses depends on the unit's movement type (CUnit+0x27), and a one-time write may not last when iscript move or the Flingy update overwrites it every tick.
- A Flingy-movement unit overwrites this field with the Move Speed (CUnit+0x3C) value at the start of movement processing, so changing only this field does not last.
- Values written to the X · Y velocity components (CUnit+0x40/+0x44) are recalculated and overwritten the moment the movement direction (CUnit+0x4A) or this field changes, so they last only through straight · constant-speed stretches.

**Uses**

- Used to convert input direction states into coordinates and speed to control custom movement speed, or to detect the unit's current movement state.

<a id="cunit-40"></a>

## Move Speed On X-Axis

`0x59CCE8` · 4B × 1700 · RW

A signed 32-bit fixed-point field holding the X-axis component of the unit's current movement speed.

**Behavior**

- Updated and used in the unit movement, state and order update step, which runs before trigger evaluation every frame.
- The iscript move opcode goes through state correction (acceleration and deceleration flags, etc.) and updates the movement speed together with the X/Y speed components (setflspeed updates only the top speed).
- Raising this value during level flight makes movement faster, but near the target the engine corrects the arrival position with normal steps.
- In a short Halt move, if the previous frame's X speed component remains, the real position on the next frame can be slightly ahead of the target.
- A value written to this field is recalculated and overwritten in the frame the movement direction (CUnit+0x4A) or current speed (CUnit+0x38) changes, so it lasts only through straight · constant-speed stretches.
- Arrival correction happens in a frame where current speed (CUnit+0x38) is at least the remaining distance, and in that frame the unit moves straight to the waypoint without adding this value.

**Caveats**

- In precise Halt position control, not clearing the previous speed components to 0 leaves residual speed that causes a small error at the target coordinates.
- In turning segments, while following a moving target, and in the arrival correction step, the engine can recompute and overwrite the speed components.

**Uses**

- Reset to 0 during Halt precision movement to remove overshoot error from residual speed, or used to add to or subtract from the X-axis speed of level-flying projectiles and units.

<a id="cunit-44"></a>

## Move Speed On Y-Axis

`0x59CCEC` · 4B × 1700 · RW

A signed 32-bit fixed-point field holding the Y-axis component of the unit's current movement speed.

**Behavior**

- Pairs with Move Speed On X-Axis (CUnit+0x40). Updated and used in the unit movement, state and order update step before trigger evaluation every frame.
- The iscript move opcode goes through state correction and updates the movement speed together with the X/Y speed components.
- In a short Halt move, if the previous frame's Y speed component remains, the real position on the next frame can be slightly ahead of the target.
- A value written to this field is recalculated and overwritten in the frame the movement direction (CUnit+0x4A) or current speed (CUnit+0x38) changes, so it lasts only through straight · constant-speed stretches.
- Arrival correction happens in a frame where current speed (CUnit+0x38) is at least the remaining distance, and in that frame the unit moves straight to the waypoint without adding this value.

**Caveats**

- In precise Halt position control, not clearing the previous speed components to 0 leaves residual speed that causes a small error at the target position.
- In turning segments, while following a moving target, and in arrival correction near the target, the engine can recompute and overwrite the speed components.

**Uses**

- Reset to 0 together with CUnit+0x40 to remove Halt precision movement error, or used to adjust the vertical movement speed of projectiles and units.

<a id="cunit-18"></a>

## Next Movement Waypoint X

`0x59CCC0` · 2B × 1700 · RW

The X coordinate (pixels, 16-bit) of the next waypoint the unit is currently moving toward as a result of pathfinding. It pairs with the adjacent CUnit+0x1A (Y coordinate).

**Behavior**

- A field separate from the final move destination (Target Pos, CUnit+0x10/+0x12). Even in unobstructed straight movement it points to an intermediate point, not the final destination.
- The engine's region pathfinding chooses the regions to pass through by accumulated distance and an estimate to the goal, and it can return a partial path list that does not reach the goal.
- When Halt movement is applied to a ground unit, this waypoint must be set together with the target so that the unit reaches the target point without jumps from path correction.

**Caveats**

- Its value can differ from the final destination (Target Pos) even on a straight segment.
- In Halt movement of a ground unit, if the waypoint is not updated, the engine corrects toward the old waypoint and the coordinates can jump a long way.

**Uses**

- When implementing Halt movement, knockback or custom movement for ground units, it is updated together with the destination and Halt X/Y to prevent position jumps.

<a id="cunit-23"></a>

## Velocity Direction 1

`0x59CCCB` · 1B × 1700 · RW

A 1-byte field holding the heading of the unit's current movement velocity vector as 0–255 (256 directions).

**Behavior**

- Separate from the direction the unit faces (Current Direction 1, CUnit+0x21), it holds the direction of the actual movement vector and pairs with Velocity Direction 2 (CUnit+0x4B).

**Caveats**

- For a turret (subunit) attached to a moving parent unit, the engine overwrites values written to several direction and order fields, including this one, so it cannot keep the wanted direction.

<a id="cunit-4a"></a>

## Current Direction 2

`0x59CCF2` · 1B × 1700 · RW

A 1-byte, 256-direction field holding the direction the unit moves in. It is used to work out the X · Y components of the speed and when it is copied to Velocity Direction 1 (CUnit+0x23).

**Behavior**

- Updated together with Current Direction 1 (CUnit+0x21) and Velocity Direction 1/2 (CUnit+0x23/+0x4B) during turning and the Flingy movement update.

**Caveats**

- For a turret (subunit) linked to a moving parent unit, the engine overwrites values written to several direction and order fields, including this one, so it cannot keep the wanted direction.
- Applying a weapon Flingy number (141–171, 201–206) to a unit can overflow CUnit+0x22 from 255 to 0 while turning, and the game can crash from a division by 0 when slowing down.
- Calling KillUnit or RemoveUnit while a unit is unlinked from the unit linked list corrupts memory, so the unit is linked back into the list before removal.

<a id="eud-66ec48"></a>

## Images.dat - Iscript ID

`0x66EC48` · 4B × 999 · RW*

> Takes effect only when the u32 value is 0–410 (411 or more is ignored)

A table that sets the iscript header ID (0–410) used by each image number. It is read only when a new image is created or initialized or its look is reinitialized, and it decides the animation flow, sound effects, child image creation and script-driven movement.

**Behavior**

- When a new image is initialized, the Iscript ID is read together with the Images.dat drawing function and Use Full Iscript, and the Init animation runs. Images that already exist keep their current script even if the DAT value is changed or restored.
- With the Use Full Iscript flag off, mainly the base animations (0·1) are handled. With it on, extended animations such as movement (Walking/WalkingToIdle), attack, death and WarpIn are called.
- The image's iscript opcodes drive attack, hit and death sounds, the real firing interval limit set by the attack motion, creation and cleanup of child overlay images, and initial frame selection by tileset.
- For script-driven movers (for example, the Scarab), the move opcode in the walking animation controls movement and overwrites the speed cap, so movement speed changes with the Iscript ID swap rather than the Flingy speed value.
- When an image switches animation, the engine checks only the full script bit (0x10) of CImage+0x0C. It does not check the header's maximum animation count or the end of the file.
- A unit's iscript runs once per game frame after order processing, and an animation requested by an order runs up to the first wait n on that frame and continues n − 1 frames later.
- The slot of a unit killed with KillUnit is returned when the Death iscript reaches end and all images are gone, so the return is delayed by the length of the Death script.
- followmaingraphic copies the main image's frame · direction · flip only once at the moment it runs, so unless it is repeated it does not keep following the parent during movement.
- A unit whose Movement Control is iscript (2) does not use acceleration · top speed, and move n in the walking iscript moves it n pixels (including speed adjustment) on that frame only and then sets the speed back to 0.
- A sprite re-creation (order 41, etc.) frees all images, including shadows · overlays, makes them again from the current DAT values, and restores only the cloak state and the 8 kinds of status overlays.

**Caveats**

- When a unit's image is changed to a nuke target dot, building overlay or similar through Sprites.dat - Image Index, not matching Iscript ID, Graphics Turns and Use Full Iscript crashes the client within 2 frames.
- If an animation number not declared in the image's iscript header is requested (for example, animations 13–15 requested when Units.dat default orders 45·48 finish), a wrong position is read with no range check, which can lead to abnormal behavior or a crash.
- Replacing the original script with a simple effect or static script also removes attack damage checks and a building's attached motions and overlay creation, so keep combat and production objects apart from display-only objects.
- To apply a different script to only some objects or scan effects, change it just before creation and restore the original value right after so the change does not spread to shared images created later.
- A write reaches the real table only when every element value is below 411. Image and script numbers may not match between the classic original (755 entries) and the expansion (999 entries).
- For a unit that uses an image without a shield hit overlay (.los), the client crashes when the unit takes shield damage, and this is unrelated to iscript.

**Uses**

- Briefly change the Iscript ID and image just before creation and restore them right after to apply the wanted single frame or short animation to scan effects, dot letters, static background tiles and warp color effects.
- Change a weapon bullet image's iscript to a wait (hold) structure to keep the bullet sprite as screen decoration, or swap the hit and death image scripts to change per-unit death and hit sounds.
- Hold static tiles and dots with stock scripts that loop a single-frame wait in Init (for example, 345·347), or combine a script that reads the tileset with a temporary change of the global tileset to fix the wanted terrain variant frame.
- Used for UI effects that hide the selection circle by changing the selection circle image's script together with Use Full Iscript and Graphics Turns.

<a id="dat-orders-65"></a>

## Move&Attack (Scarab)

orders.dat · 65

- **Does** The Scarab caps its lifetime at 90, sets off briefly without collision, then chases the target (CUnit+0x5C) or the target position. Starts the explosion animation on getting within half its ground weapon range
- **Ends** Goes on to Die(0) when the explosion animation ends. Goes on to the next order if it gives up the chase because the target is not visible and is beyond 448
- **Runs** every frame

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

<a id="cunit-22"></a>

## Flingy Turn Radius

`0x59CCCA` · 1B × 1700 · RW

A 1-byte field holding an individual unit's turn speed (maximum turn per frame), copied from Flingy.dat - Turn Radius at creation.

**Behavior**

- Sets how far Current Direction 1 (CUnit+0x21) turns toward the target direction in one frame while turning.
- Adjusting the type's (Flingy.dat) and the individual unit's turn radius and acceleration (CUnit+0x48) together can make a unit keep its current direction even when it gets a move order to another destination.
- A Flingy-movement unit (CUnit+0x27 not 2) also turns its movement direction (CUnit+0x4A) by at most half of this value per frame.

**Caveats**

- If this field is 0 while an air unit using an image with GraphicsTurns 1 is moved by Halt every frame, the game crashes within a few seconds (1 or more is safe).
- Giving a unit a weapon Flingy number (141–171, 201–206) can overflow this field from 255 to 0 while turning, and the game can crash from a division by 0 in the deceleration calculation.
- The same turn radius all the time is set at creation or in Flingy.dat - Turn Radius, not written to every unit every tick.

**Uses**

- Set to 1 to minimize direction changes and prevent the crash when moving air effect and dot units with Halt, or adjusted together with acceleration for fixed-direction movement effects.

<a id="eud-6509a0"></a>

## Trigger Execution Timer (Hyper triggers)

`0x6509A0` · 2B · RW

A 2-byte execution timer that holds the wait left until the next trigger evaluation. Writing 0 at the end of every trigger cycle gives the turbo (hyper trigger) state, where triggers run every logic frame instead of waiting the default 31 frames.

**Behavior**

- The real storage width is 2 bytes. A 4-byte read returns the upper 2 bytes as 0, and a 4-byte write computes and stores only the lower 2 bytes.
- In the default state without turbo, triggers run at 31-frame intervals. Setting this timer to 0 at the end of every trigger cycle makes them run once every logic frame.
- When a Wait action ends or the countdown timer goes from 1 to 0, the engine writes 1 to this shared timer, so the trigger cycle of that same scheduler call is skipped once.
- If a Bring condition on the same location was evaluated earlier during trigger evaluation, CreateUnit · GiveUnits results in the same trigger cycle take effect from the next trigger cycle, while RemoveUnitAt · MoveUnit results take effect at once (with or without turbo).
- Trigger conditions are checked with AND from the front and stop at the first false one. Only triggers with Preserve set are evaluated again in the next trigger cycle.
- Wait(T ms) is released on frame max(1, ⌈T ÷ current speed frame length⌉) after it starts, and triggers skip that frame and run again on the very next frame.
- Wait · Transmission share one wait per player, and while it is in use, other Wait · Transmission actions of the same player stop but other triggers keep running.
- The Bring · Command check cache starts fresh on every trigger cycle, and within the same trigger cycle only KillUnit · KillUnitAt · RemoveUnit · RemoveUnitAt · MoveLocation · MoveUnit clear the cache.
- On the frame a projectile hits, the HP decrease and the resulting Kills · Deaths records are applied before that frame's trigger evaluation.

**Caveats**

- Even with 0 written every trigger cycle, exactly 1 trigger cycle is skipped when a Wait ends or the countdown reaches 0. Adding a write of 0 at the end of another player's triggers does not prevent it.
- A Preserve death counter counts trigger visits, not logic frames, so if the turbo write is missed its time base becomes 31 times longer.
- Classic hyper triggers built from standard Wait groups and EUD turbo that writes 0 to this timer differ in run interval and exceptions, so they do not run on the same cycle.
- When turbo evaluates triggers every frame, unconditionally looping through triggers for every slot or every unselected track ID adds needless frame cost.
- In the trigger cycle where the wait is released, if a Wait · Transmission in a trigger earlier in the list takes the wait first, the resumption of the later trigger is pushed back one more time.

**Uses**

- Writes 0 at the end of every trigger loop so map logic and state updates run every logic frame (about 24 Hz at Fastest).
- Keeps turbo on but spreads heavy scan and calculation routines over intervals with a separate counter, balancing responsiveness and frame cost.
- Even in classic triggers, writes 0 to the turbo timer to get a steady every-frame cycle without Wait hyper triggers.

<a id="cunit-110"></a>

## Remove Timer

`0x59CDB8` · 2B × 1700 · RW

A lifetime timer in frames that drops by 1 every frame on a completed unit and gives the unit the death order (Die) when it reaches 0. It does nothing while 0, and it does not drop on an unfinished unit.

**Behavior**

- Unlike status effect timers that go down every 8 frames, it is reduced by 1 every frame, so writing N makes it expire after N frames.
- When the timer counts down to 0, it goes through the Kill path like lethal damage and joins the death order (Die).
- Units made with normal CreateUnit and Scanner Sweeps default to 0, while the engine gives an initial lifetime to Dark Swarm (900), Disruption Web (360), Broodlings (1800) and hallucinations (1350) created by spells.
- The engine's internal lifetime setter updates it only when the old value is 0 or the new value is shorter, but a direct write can overwrite it with any frame count.
- During the game this value is used only for the per-frame decrease, setting the lifetime and computing the timer bar ratio in the status panel, and the drawing color and the warp color table (CImage+0x30) are set separately from this value.

**Caveats**

- Its countdown period differs from periodic spell timers (every 8 frames), so setting the same real time takes a different raw value conversion.
- Writing the logical image fields directly does not return the image or sprite; they go back to the pool only through engine cleanup paths such as lifetime expiry.
- Removing overlapping decoration or effect bullets with area conditions can pick another object with lifetime left, so lifetimes are separated with per-object references or Remove Timer.
- During removal by lifetime expiry or lethal damage, the sprite elevation (CSprite+0x0D) does not return to its default value.

**Uses**

- Sets Remove Timer right after creating temporary visual effects, HP bar dots or summons so they vanish automatically after 1 frame or a set time, instead of scanning the whole list every frame to drain HP or find and delete them.
- Reads the remaining lifetime and current order of summons and bullet-pattern objects together to find the cause of early removal or branch death effects.

<a id="cunit-117"></a>

## Lockdown Timer

`0x59CDBF` · 1B × 1700 · RW

A timer holding the remaining duration of the Lockdown status effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- If the unit's sprite is re-created, its type changes or it unburrows while the timer is not 0, the engine attaches the Lockdown decoration again through the status decoration reapply path.
- Units with a nonzero timer are excluded from normal multiple selection by the multi-drag selection filter.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.
- Casting it again on a unit already under Lockdown attaches no new overlay, and only the timer changes to the larger of the old and new values.

**Caveats**

- Writing only this timer byte with a nonzero value does not stop a unit that is already moving.
- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Lockdown sphere decoration graphic can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Matrix Timer (+0x114), Stim Timer (+0x115) and Ensnare Timer (+0x116) sit next to it in the same DWORD, so DWORD writes use mask operations.
- Writing only the timer skips main order processing, so an attack order cannot request a new attack animation, but movement already set continues and the subunit is not turned off either.
- Unburrowing a unit under Lockdown through EUD attaches duplicate overlays (in normal play, unburrowing does not proceed during Lockdown).

**Uses**

- Puts a per-type cap on the Lockdown timer to shorten the stun duration of heroes, bosses and the like.
- Reads a specific unit's Lockdown timer to count hit events or schedule follow-up effects.
- Corrects the return of computer units after a status effect ends so they head to the next location on the path they were following.

<a id="cunit-119"></a>

## Stasis Timer

`0x59CDC1` · 1B × 1700 · RW

<a id="cunit-124"></a>

## Maelstrom Timer

`0x59CDCC` · 1B × 1700 · RW

<a id="cunit-118"></a>

## Irradiate Timer

`0x59CDC0` · 1B × 1700 · RW

A timer holding the remaining time of the Irradiate damage-over-time effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and damage is applied once more on the final round when it expires naturally (1→0).
- If sprite re-creation, a type change or unburrowing happens while the timer is not 0, the status decoration reapply path checks the target and attaches the Irradiate decoration again.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.

**Caveats**

- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Irradiate glow decoration can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Stasis Timer (+0x119), Plague Timer (+0x11A) and Storm Timer (+0x11B) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- In a unit traversal, reads the Irradiate timer, owner, coordinates and HP to accumulate custom damage over time or splash damage, then updates HP once.

<a id="cunit-11a"></a>

## Plague Timer

`0x59CDC2` · 1B × 1700 · RW

A timer holding the remaining time of the Plague damage-over-time effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- On the final round when it expires naturally (1→0), damage over time is applied once more, then the effect and decoration are cleaned up.
- The Stasis Field · Stim Pack · Ensnare · Defensive Matrix · Irradiate · Lockdown · Maelstrom · Psionic Storm · Acid Spore timers also go down and expire together in the same 8-frame cycle as Plague.

**Caveats**

- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the decoration graphic can remain (to clean up the decoration too, set it to 1 and let it expire naturally).
- Irradiate Timer (+0x118), Stasis Timer (+0x119) and Storm Timer (+0x11B) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Accumulates damage-over-time ticks from the damage state and target area to update HP in one go, or separates the status effect timer from the on-screen effect order to build custom damage-over-time skills.

<a id="cunit-114"></a>

## Matrix Timer

`0x59CDBC` · 1B × 1700 · RW

A timer holding the remaining duration of Defensive Matrix. The initial value on a normal cast is 168, and it goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- The duration (+0x114), protection amount (+0x112) and front and back decoration images can persist independently of each other, and the protection amount and decorations are cleaned up together only when the timer expires naturally from 1 to 0.
- On casting, the timer and protection amount are always written to the parent unit. The front decoration attaches to the subunit's (+0x70) sprite if there is one, otherwise to the parent unit's sprite, and the back decoration attaches to the parent unit.
- If unit morphing, a siege switch, sprite re-creation or unburrowing happens while the timer is not 0, the matrix decoration is attached again through the status decoration reapply path.
- When overlays are reattached through a morph · siege switch and the like, this timer is cleared to 0 if the changed unit cannot be a Defensive Matrix target.
- The Stasis Field · Stim Pack · Ensnare · Irradiate · Lockdown · Maelstrom · Plague · Psionic Storm · Acid Spore timers also go down by 1 in the same 8-frame cycle, and Blindness (+0x123) and Parasite (+0x121) do not go down.
- The expiry cleanup finds overlays by image number range (front 371–373, back 374–376), not by pointer, and removes only the first match of each.

**Caveats**

- Writing 0 to this timer directly does not run the natural expiry cleanup routine, so the protection amount (+0x112) and matrix decoration graphic remain. To end the effect normally, set the timer to 1 to let it expire naturally, or reset the protection amount to 0 as well.
- Writing only the matrix timer and protection amount as nonzero does not create the decoration automatically; conversely, a state with only the decoration left disappears when the sprite is replaced by unit transformation.
- The warp-in order (174) only changes the graphics and does not reattach status overlays, so status overlays that were there before, such as Defensive Matrix, disappear.
- Unburrowing while under Defensive Matrix attaches duplicate overlays, and since only one of each is removed on expiry, the remaining overlays can stay.

**Uses**

- Sets the timer to 0 and fills only the protection amount (+0x112) to make an invisible shield that absorbs damage without the decoration graphic, or overwrites only the timer with 0 to keep only the decoration graphic.

<a id="cunit-112"></a>

## Matrix Damage Absorption

`0x59CDBA` · 2B × 1700 · RW

Holds the remaining damage absorption of Defensive Matrix in units of 256 times the displayed value. The initial value on a normal cast is 64000 (250×256).

**Behavior**

- The protection amount (+0x112), duration (+0x114) and decoration graphic work independently. Writing a positive value to this field absorbs attack damage without the decoration graphic even if the timer is 0.
- While absorption is active, a hit subtracts only the minimum piercing damage (raw 128, 0.5 HP) from HP, and the rest of the damage is subtracted from this field.
- Even for units with a subunit, the protection amount and timer are always stored on the parent unit.
- The front overlay (images 371–373, by size) attaches to the subunit sprite if there is a subunit and to the parent unit otherwise, and the back overlay (374–376) always attaches to the parent unit's sprite.
- If there is no cast target, the target is not eligible or energy is short, the order ends at once and no protection amount or timer is created, and if the target is out of range the order stays active while approaching.

**Caveats**

- It is in 256× fixed point, so multiply the real damage value by 256 when reading and writing (max 65535, about 256 damage).
- Overwriting this value with 0 does not make the matrix decoration graphic disappear at once; it is cleaned up when the timer (+0x114) expires naturally.

**Uses**

- Writes a value only to +0x112 without casting the matrix to make a temporary damage-absorbing barrier with no visual decoration (an invisible shield).
- Adjusts the protection amount of a cast matrix to control custom barrier values.

<a id="cunit-122"></a>

## Cycle Counter

`0x59CDCA` · 1B × 1700 · RW

A counter that tracks the phase of each unit's periodic state update (8-frame rounds). The decrement timing of status effect timers is set by this counter's rounds.

**Behavior**

- Taking 8 frames (8 trigger cycles) as one round, status effect timers (Matrix, Lockdown, Irradiate, Plague, etc.) go down by 1.
- The number of frames until the first timer decrement depends on the Cycle Counter's starting phase when the status effect is applied.
- On a unit that is completed or not hidden, it goes up by 1 every frame and returns to 0 when it reaches 8, and at that point all status timers, including Stim Pack · Ensnare · Psionic Storm · Maelstrom · Acid Spore, go down together.
- Blindness (+0x123) and Parasite (+0x121) are not timers, so they do not go down at this point.

**Caveats**

- The engine uses this counter directly for status effect timer periods, so overwriting this field to store user state or frame-spreading keys shifts those periods.
- Irradiate Player ID (+0x120), Parasite Flags (+0x121) and Blind State (+0x123) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Refer to the current phase to predict the exact first decrement and expiry frames of status effect timers.

<a id="cunit-123"></a>

## Blind State

`0x59CDCB` · 1B × 1700 · RW

A 1-byte player bitmask storing the Blind state caused by the Medic's Optical Flare. When it is not 0 the unit's sight range becomes 2.

**Behavior**

- The sight range calculation checks for an unfinished building before Blind; otherwise, when blind (+0x123≠0), it returns range 2 regardless of the sight upgrade or the Units.dat sight value.
- A unit's vision repaint runs on periodic fog update rounds or when it crosses a 32px tile boundary, and each time the blind state and sight radius are read again.

**Caveats**

- Even if the vision conditions of a unit standing still change, the existing lit area does not shrink at once until the next fog update round or tile boundary crossing.
- Irradiate Player ID (+0x120), Parasite Flags (+0x121) and Cycle Counter (+0x122) sit next to it in the same DWORD, so DWORD writes need mask operations.

<a id="cunit-121"></a>

## Parasite Flags

`0x59CDC9` · 1B × 1700 · RW

A bitmask recording, as one bit per player, which players have put a Queen's Parasite on the unit. It can represent the Parasite state of several players at once.

**Behavior**

- It uses an independent bit per player, so Parasite marks from several players can coexist on one unit.

**Caveats**

- Irradiate Player ID (+0x120), Cycle Counter (+0x122) and Blind State (+0x123) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Sets and clears per-player bits so several players share the target unit's vision and state at once, or controls display per player.

<a id="cunit-4d"></a>

## Main Order ID

`0x59CCF5` · 1B × 1700 · RW

Holds the Order ID (0–188) of the main order the unit is currently carrying out. A value of 0 means the death (Die) state. It is used as a basis for controlling unit behavior, switching animations and checking survival.

**Behavior**

- When unit creation completes, the unit gets its initial order from Units.dat (Human Init Action or Computer Init Action) depending on whether the owner is a human or a computer. After that order ends, it returns to the default idle order (Idle Order) through the order queue and AI decisions.
- When a queued order becomes the current main order, Main Order State is reset to 0 and the previous animation's end handling follows.
- On death, Main Order ID first changes to 0 (Die). After the death animation and cleanup, the Sprite pointer later becomes 0 and the slot is reclaimed to the free list. Entry into death and actual slot reclamation happen at different times.
- Right-click input branches by unit type and target into stop cleanup, replacement with an attack order, storing a building rally point, or queuing a normal order.
- Some secondary orders and attached unit orders read the main order of Order Target Unit or the parent unit, not their own, to decide whether to continue.
- Unit movement, state and main order updates run before trigger evaluation every frame, so the value a trigger reads is the state after that frame's update.
- A worker's resource-carry overlay (images 397–404) is attached in harvest orders 81–83 · 85–87, using the base image when the carried amount is 8 or more and the next-numbered image when it is below 8.
- The warp-in order (174) removes all existing images and creates only a new main image when it starts, so the status overlays that were attached disappear.
- Order 150 writes the units.dat elevation value straight back to the sprite elevation (CSprite+0x0D).
- Making a unit whose units.dat Computer AI Idle is order 26 computer-owned sends it down the failure branch because its order position is (0,0), so the air shadow Y offset changes to 7 (ground height) and order 150 runs.
- A spell order rechecks every 9 frames, but while the facing is outside the allowed angle it rechecks every frame until the turn is done.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Trying to transform into an out-of-range Unit Type of 228 or higher with a transform order crashes the game. The range is 0–227.
- When only the local selection array is forcibly changed to show a selection circle and status panel, player input such as right-click or stop does not reach that unit's Main Order ID.
- Death order 0 (Die) can last several frames, so use Uniqueness Identifier or removal from a managed set as well to prevent duplicate handling. Death can be canceled only on some paths before the unit moves to the dying list; melee attacks, Remove Timer expiry, burning buildings, RemoveUnit and the like cannot be undone.
- Right after a normal removal, the unit slot is not reused within the same frame. Cutting the Sprite pointer to 0 in the death (0) state makes only the unit slot get reclaimed at once on the next frame, while the sprite remains.
- During Zerg morphing, Unit Type keeps its old value for a while, so orders can be issued twice unless the main order, state and build queue are checked together.
- The Move order (6) reads the order position (CUnit+0x58) only when the order state (CUnit+0x4E) is 0, so to change the destination while moving, CUnit+0x4E must also be written to 0. It takes effect up to 9 frames later.
- Killing a unit by writing 0 (Die) to this field directly puts it through death processing with HP remaining, and Deaths does not go up.

**Uses**

- Survival/death checks and one-time death events: checks Main Order ID 0 together with Uniqueness Identifier or a managed set to run kill rewards, hero revival and reference cleanup only once per unit.
- Custom skills and input detection: combines specific spell order IDs with Order Coordinates and Order Target Unit to implement custom skill casting, gather/return bonus settlement, heal target checks and building placement coordinate input.
- Slot reuse for mass dot and sprite effects: after KillUnit, at the moment the main order is 0, cuts the Sprite pointer to 0 so the unit slot is reclaimed at once while only the sprite stays on screen.
- Appearance reset and cinematic effects: gives specific orders such as warp-in, construction, landing and nuke launch to control sprite re-creation, tileset-dependent frame updates and the progress of effect stages.
- Order-based behavior separation: uses initial and idle order settings or the split between order entry and holding states to control decoration unit creation and movement, defensive behavior and computer burrow orders.

<a id="eud-6651c0"></a>

## Orders.dat - Keep Target When Disabled

`0x6651C0` · 1B × 189 · RW

<a id="cunit-5c"></a>

## Order Target Unit

`0x59CD04` · 4B × 1700 · RW

Holds the CUnit pointer of the target unit the current main order is aiming at. Used as the target reference for attacks, gathering, healing, transport, following and spellcasting; 0 when there is no target.

**Behavior**

- When the order timer update settles the real attack target, Order Target Unit is filled with the target pointer. It is managed separately from Auto-Target Unit, which is for returning fire.
- If a building has a rally unit (Rally Unit) set, newly produced units get a follow order with that unit as Order Target Unit.
- External child units of Carriers and Reavers take over the parent's target pointer on an attack request. Secondary orders and transport orders check the target pointer's validity and the other unit's main order, then keep their state or clear the target pointer.
- When alliance settings change, the engine rechecks whether Order Target Unit of every unit in that player's unit list is still a valid attack target, and clears it to 0 if not.
- An alliance packet that changes only bits of empty player slots with no units does not reset target pointers aimed at other players in combat.
- The engine reads this field both when it requests the attack animation and in the frame it actually fires, so if it changes in between, the bullet goes to the target of the firing frame.
- Secondary order 68 keeps the yellow glow while the target in this field is running order 66 (shield recharge), and otherwise shows the glow for 2 frames, clears this field to 0 and returns to the original graphic.
- Automatic target search while idle looks out to the units.dat target acquisition range × 32 pixels (for AI units, the larger of that and the sight range), and the actual firing distance is judged separately by the weapons.dat max range.

**Caveats**

- It is a raw memory pointer, so the target unit's fields are read after checking whether it is 0 and whether the unit is active and alive, converting it to EPD when needed.
- Even when Order Target Unit is set directly as a spell target, the spell runs only if the real range and casting conditions are met.
- Moving only a Bunker with MoveUnit leaves the coordinates and firing range of the infantry inside at the starting point, so their fire at targets goes wrong.
- For units with special creation flags, automatic target selection changes too, not just collision.

**Uses**

- Looking up combat, healing and gathering targets: reads Order Target Unit at attack cooldown or heal/gather order transitions to implement knockback, damage exchange by comparing both sides' HP, heal target HP lookups, and resource pile remaining amount and bonus settlement.
- Target-based attack patterns: reads the coordinates of the aimed target to implement directional bullet patterns, Lurker attack target assignment and focused targeting for formations.
- Friendly fire prevention: checks the target unit's owner and, if it may not be attacked, gives a cooldown to suppress firing.

<a id="cunit-11b"></a>

## Storm Timer

`0x59CDC3` · 1B × 1700 · RW

A timer that keeps a unit hit by Psionic Storm from taking duplicate damage.

**Behavior**

- It works as a per-unit duplicate damage suppression timer and is separate from the lifetime of Psionic Storm field effects remaining on the map.
- For a unit hit by Psionic Storm, this value becomes 1 when it is 0, and it returns to 0 at that unit's next 8-frame cycle (1–8 frames later).
- The Psionic Storm bullet deals damage on every frame where its remaining time is a multiple of 7, the frame where the remaining time reaches 0 deals the last damage, and the bullet disappears on the next frame.

**Caveats**

- It is not the field that controls the duration of the storm field itself. Irradiate (+0x118), Stasis (+0x119) and Plague (+0x11A) timers sit next to it in the same DWORD, so DWORD writes need mask operations.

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

<a id="eud-666160"></a>

## Sprites.dat - Image

`0x666160` · 2B × 517 · RW*

> Takes effect only when both u16s (u16×2) are 0–998 (999 or more is ignored)

A table that sets the default main image number (0–998) of each sprite number. It decides the final image that unit and weapon graphics reach through Flingy, and it is read when a sprite is created.

**Behavior**

- The graphics reference chain goes Units.dat (or Weapons.dat) → Flingy.dat → Sprites.dat - Image Index → Images.dat.
- A write reaches the real table only when every element value is below 999. Newly created units, turrets, scan effects and standalone sprites read the value at creation time to create their main image.
- A sprite that already exists keeps the image chosen at creation and its per-window local appearance, even if the DAT value is later restored.
- Creating a standalone decoration (THG2) splits by flag into a standalone sprite that uses no CUnit slot or a unit creation. Units with a body and turret, such as tanks and Goliaths, use separate image numbers.
- A sprite re-creation (order 41, etc.) reads this value again to make the new main image and its Init overlays, and restores only the selection circle · HP bar · cloak state · the 8 kinds of status overlays whose timers remain.

**Caveats**

- Changing a unit's Sprites.dat - Image Index to an incompatible image, such as a nuke target dot or a building overlay, without matching the target image's Iscript ID, Graphics Turns and Use Full Iscript, and then creating the unit crashes the client within 2 frames.
- Two adjacent entries sit in the same 4-byte word, so a 4-byte write must keep the adjacent entry according to whether the index is even or odd.
- Even with compatible settings, some replacement images do not show in the main view, or show different dot sizes, glow and tileset variants in HD and SD.
- When you change the image number temporarily to create effects or dots, restore the original value right after creation so the change does not spread to normal units and effects created later.
- A unit type used to carry dots or effects can fail to place or get scattered depending on collision, flying and placement conditions, so pick it together with its collision size and movement traits.
- A stopped unit carrying one dot uses 1 image, and for status overlays, Defensive Matrix uses 2 more and Irradiate · Lockdown · Stasis Field · Maelstrom · Ensnare · Plague · Acid Spore use 1 more each.

**Uses**

- Replace the image number of a scan (Scanner Sweep) or a display-only unit with dot, circle, building overlay or explosion images to draw position-based letters, damage and HP numbers, shapes (circles, polygons, stars), attack warning lines, motion titles and composite image scenes.
- Briefly swap the image number and script just before creation to create promotion, death, reward or scan decoration effects, then restore the DAT right after.
- Set the image of a building or beacon type together with its placement and collision size to use it as a guide dot or a static decoration object that does not cover other objects.
- Change the image number locally at the moment a tank or Goliath turret is created to build per-window appearance effects.

<a id="eud-66d4d8"></a>

## Images.dat - Use Full Iscript

`0x66D4D8` · 1B × 999 · RW

A table that sets whether an image uses the full iscript animation table (1) or handles only the base animations (0·1) (0). It is read when a new image is initialized.

**Behavior**

- When a new image is created or initialized, it is read together with the Images.dat drawing function and Iscript ID and stored in the CImage flags. For images that already exist, changing or restoring the DAT value afterward does not change the result.
- With 0, an animation request takes the path that handles only base animations 0·1, so turn it on (1) for images that need higher animations such as movement, attack or spell casting, and for tileset-based image updates.
- In simple scripts that hold a single frame in Init, 0 and 1 often show no difference.

**Caveats**

- When a unit's image is swapped through Sprites.dat - Image Index, not matching Use Full Iscript with the target image's Iscript ID and Graphics Turns crashes the client within 2 frames.
- If a building's frame is fixed by changing to a decoration or static script and changing Use Full Iscript, the building's other motions and attached images may not show.
- If an animation number not declared in the iscript header of an image with Use Full Iscript on is called, a wrong offset can be read with no range check.

**Uses**

- Set it together with Iscript ID and Graphics Turns when swapping a unit image to another asset or playing spell and warp overlays (for example, script 193) and per-tileset Vespene Geyser and turret variants.
- Used to meet script compatibility conditions when building static background tiles (for example, stock 345) or hiding the selection circle.

<a id="eud-669e28"></a>

## Images.dat - Drawing Function

`0x669E28` · 1B × 999 · RW*

> Takes effect only when all 4B (u8×4) are 0–17 (18 or more is ignored)

A table that sets the default drawing function (Drawing Function, 0–17) per image number. Its English name is swapped with the remapping table's, but it is the real drawing function field, and it applies to images that are newly created or reinitialized.

**Behavior**

- The value for the image number is read when a new image is created or initialized, or when its look is reinitialized. Changing the table does not affect images that already exist.
- A write reaches the real table when the element value is in the range 0–17, and it affects new images of every unit and effect type that shares the same image number.
- In SC:R both SD and HD render through GPU shaders and color and effect buffers. Function 9 (UseRemapping) shares the drawing path with default function 0, so it does not use a separate remapping table.
- Function 10 (Shadow) blends by multiplying the background RGB by 0.5, so stacking more copies makes it darker. Functions 5·6 (detected cloak) mix the source image and the background at about 50%.
- Functions 2·3·8 add no new color and show the background pixels distorted horizontally. The cloak transition (functions 2·5) lays down the finished effect first and switches source pixels step by step by a brightness threshold.
- Function 13 (SelectionCircle) paints every nonzero-alpha pixel, including the outline, as a solid-color silhouette. The normal color table has 3 steps: 0 (green)·1 (yellow)·2 (red). When a normal selection circle is created, its color is copied from the per-owner selection circle color table.
- The function 17 flash is updated once per game frame, becomes fully transparent at the 45th update, and runs its Death animation at the 48th update.
- A normal image given function 13 through images.dat is created with color value 0 (green) and does not read the selection circle color table (0x581D6A), and its color is looked up in the current tileset palette at draw time.
- The cloak transition (functions 2 · 5 · 4 · 7) advances one step every 4 frames before the iscript, so it does not stop even when the iscript is stopped.
- A unit made with function 2 · 5 gets Cloaked · RequiresDetection (CUnit+0xDC 0x300) set on the 29th frame and becomes actually cloaked.
- Function 8 has no path where the engine assigns it at run time, so only images set to 8 in images.dat use it, and the background displacement of functions 3 · 8 stays the same over time for the same graphic frame.
- Function 16 makes RGB = (0.75, 1.125, 2.65) × b (clamped at 255) from the luminance b = (77R + 151G + 28B) ÷ 255, and HD · SD are the same.
- This value is read anew when status overlays are reattached too, and images with function 11 · 13 are skipped when a fog of war appearance is made.

**Caveats**

- Setting function 11 (HpBar) and then creating a unit that uses the image crashes the client at once, before it shows on screen, in both HD and SD.
- If a unit made with function 17 (WarpFlash) stays for about 2 seconds or more, the client crashes after a white flash. Remove or kill it within 16 frames, or restore the function to 0 before creating again a unit that will stay long (removing and creating it again while keeping 17 still crashes after about 4 seconds).
- The normal color table of function 13 (SelectionCircle) has only 3 steps, age 0·1·2. Age 3 or more refers to memory outside the color table.
- Function 12 (WarpTexture), 1×1 and thin dot assets, cloak distortion and similar cases look very different in shape and transparency between the HD and SD renderers.
- To apply a function to only some objects, change it just before creation and restore the original value right after so the setting does not spread to shared images. A setting changed per window (local) also applies only to new images, and it works apart from the unit's cloak and selectable state.
- Creating and killing function 17 effects in large numbers at a short interval can pile up corpses and explosion effects and drop the screen FPS sharply.
- A function 17 image runs its Death animation on the 48th update, and if no image is left on the sprite after that, the living unit's CUnit+0x0C becomes 0, which leads to a crash.
- For an image that leaves a child image such as a shadow (for example, Supply Depot 278), CUnit+0x0C does not become 0 even when the main image disappears.
- Writing only the current direction (CUnit+0x21) of a stopped unit directly does not update the image frame, so the direction frame and the flash do not change with it.
- In HD, function 12 applies a white tint with alpha proportional to the CImage+0x30 value, so it is invisible when the value is 0, but in SD it is drawn opaque regardless of that value.
- Function 14 is drawn through the same path as function 0, so giving it to a shadow image shows the asset pixels opaque instead of the shadow blend.

**Uses**

- Change the drawing function just before creation and restore it right after to give per-object coloring (blue hallucination, green silhouette, shadow, warp color and so on) to units, dots and projectiles that share the same image number.
- Stack images at the same position on different elevations and apply function 6 (translucent cloak) or function 10 (shadow) on the top one to blend purple or multi-step shading.
- Create dot images while applying several drawing modes in sequence to make title letters with moving colors, water surface textures and scan-based decoration effects.
- Combine function 17 with removal within 16 frames for a one-shot white flash effect.
- Split the firing frames of two firing groups and switch the drawing function per frame to show effects in different colors with one image type.

<a id="eud-66e860"></a>

## Images.dat - Graphics Turns

`0x66E860` · 1B × 999 · RW

A table that sets whether an image uses a 17-direction frame set and horizontal flipping by direction (0: not used, 1: used). It controls per-direction graphics rotation and frame selection rules.

**Behavior**

- Only when the value is 1, the direction is rounded in steps of 8 to compute the frame offset and whether to flip horizontally (for example, direction 0→0, 4→1, 16→2).
- In the normal range, if the starting direction d is 16 or less the frame is used as is, and if it is 17–31, frame 32−d is used with a horizontal flip.
- Even an image with no per-direction drawings can show different frames by direction value when Graphics Turns is set to 1. The other way around, a short effect without enough frames for each direction may not show when it rotates.
- For units that support directions (for example, the Marine and the Goliath turret), iscript playfram base values are multiples of 17, forming 17-frame units per pose.
- The usable direction slots are 0 ≤ d < min(17, GRP frame count − base frame), and other frames get a draw rectangle of 0 and are not drawn.
- In iscript, playfram changes only the base frame and leaves the direction slot and horizontal flip as they are.

**Caveats**

- When an image is swapped through Sprites.dat - Image Index, not matching Graphics Turns with the target image's frame structure, Iscript ID and Use Full Iscript crashes the client within 2 frames.
- While an air unit whose image has Graphics Turns 1 is moved every frame with Halt, leaving the turn radius (CUnit+0x22) at 0 crashes the client within a few seconds (with 1 or more it does not crash).
- Turning on Graphics Turns for a short effect image with no frames for some directions can make the graphics disappear when it rotates while casting or moving.
- Design direction changes of display-only frames apart from the real combat direction. When changing the script to hide a selection circle, the result also depends on the direction and rotation settings.
- Writing only the current direction (CUnit+0x21) of a stopped unit directly does not change the image frame, and the frame follows only after movement · turning processing (turn radius CUnit+0x22 of 1 or more).

**Uses**

- Turn on Graphics Turns for effect or dot images that had no per-direction drawings and change the starting direction to pick and hold different frames of the same asset.
- Adjust the direction and horizontal flip of display-only units to control frame selection and visibility effects.
- When swapping a unit image to a nuke target dot, building overlay or similar, match 0/1 together with Iscript ID and Use Full Iscript to show the replacement look without a crash.
