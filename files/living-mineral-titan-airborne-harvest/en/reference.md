# SCR UMS Reference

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

<a id="eud-664080"></a>

## Units.dat - Advanced Flags

`0x664080` · 4B × 228 · RW

Defines the properties of the unit type, such as building, air, worker, invincible, detector, mechanical and organic, as a bit mask.

**Behavior**

- Bits such as building (isBuilding), air (isFlyer) and whether creep or power is needed decide tile grid snapping and placement check rules on creation.
- A unit with a certain combination of special creation traits does not collide even when it overlaps other units, and its automatic target selection behaves differently.
- Registering automatic target candidates in response to being hit depends on whether there is an AI, whether the unit can attack, its range and its combination of unit traits.
- Changing traits such as invincible at the moment of deselection can make the selection circle disappear while the HP and shield display stays, and real damage can keep applying afterward.
- 0x08000000 · 0x10000000 are not read directly during the game; when a unit is created they are carried over to 0x20000 · 0x10000 of CUnit+0xDC.
- A type with the subunit bit (0x10) set is not registered in the search bounds when created, so it cannot be picked by click · drag, and a registered subunit is changed to its parent unit when selected.
- Every selection looks at the Invincible bit (bit 29) and, if it is set, makes only the selection circle without an HP bar, so turning it off before creation and on after creation hides the HP bar while the unit still takes damage.
- CUnit+0xDC bit 17, copied from bit 27, is used for whether to flee (order 6) when hit and unable to fight back and for target priority, and bit 16, copied from bit 28, is used for whether to skip the firing angle check.
- A unit created with the subunit bit (0x10) on is not selected even when dragged together with normal units (only the normal units are), and this is the same in SD and HD.

**Caveats**

- GiveUnits may not apply to units made with a special combination of creation flags.
- These are shared flags per type, so they are kept apart from CUnit Status Flags when controlling the temporary state of individual units (invincible, air, cloaked and so on).
- Even after 0x10 is turned off, the unit returns to the selection candidates only after a re-registration event such as unloading · morph · relocation · Recall · landing/lift-off, and normal movement does not bring it back.
- An HP bar hidden this way stays hidden when the selection changes or the unit moves, but it can come back if a sprite re-creation or burrow switch happens while the unit is selected.
- The trigger unit groups Men · Buildings · Factories filter not by this value but by bits 0x08 · 0x10 · 0x20 of the Units.dat group flags (0x6637A0).

**Uses**

- Combine setting isFlyer and clearing isBuilding with a shrunk collision box for placement on a 4px grid or for running decoration objects.
- Adjust the traits, look and placement size of a building type to use it as a decoration object with no collision.
- Used to control the selection circle or HP bar display in the UI by changing traits at creation or deselection.

<a id="eud-662268"></a>

## Units.dat - Human Init Action

`0x662268` · 1B × 228 · RW

The initial order ID first given to a human-owned unit when its creation is complete.

**Behavior**

- When a unit's creation is complete and its owner is a human player, the order in this field is chosen and run.
- When the initial order ends, the unit goes through the queued orders and returns to the normal return order (Idle Order).
- For some special units, the initial order performs unique initialization such as creating attached objects.

**Caveats**

- Setting as the initial order an order (for example, 45·48) that requests an animation not declared in the main image's iscript (13·14·15 and so on) risks the unit not being drawn or a crash.
- Preplaced units and units made by triggers receive their initial order through the same path, and giving Drone Mutate (26) to an air unit changes the vertical offset of the shadow image to 7.

**Uses**

- Set the initial order and the return order to guard-type orders to control whether units attack first or chase right after creation.
- Initialize default orders per unit kind to keep the behavior of combat units and map markers apart.

<a id="eud-662ea0"></a>

## Units.dat - Computer Init Action

`0x662EA0` · 1B × 228 · RW

The initial order ID first given to a computer-owned unit when its creation is complete.

**Behavior**

- When a unit's creation is complete and its owner is a computer, the order in this field is chosen and run.
- When the initial order ends, the unit goes through the queued orders and AI processing and returns to the normal return order (Idle Order).
- For some special units, the initial order handles unique initialization such as creating attached objects.
- Even with the same initial order, if bit 0x2 of Units.dat - Computer AI Unit Type is set the unit goes to town · worker · building AI instead of GuardAI, and if bit 0x1 is set it is left out of AI attack force formation.

**Caveats**

- Setting as the initial order an order (for example, 45·48) that requests an animation not declared in the main image's iscript (13·14·15 and so on) risks the unit not being drawn or a crash.
- Setting an air unit's initial order to Drone Mutate (26) changes the vertical offset to 7 when the tail image is a shadow, and then Reset Collision runs and the elevation is written again with the Units.dat value.

**Uses**

- Set the initial order and the return order to guard-type orders to control whether computer units attack first or chase right after creation.
- Combine it with the Guard handling setting to reduce computer units trying to go back to where they were created.
- Initialize default orders per unit kind to separate the behavior of combat units and map markers.

<a id="eud-664898"></a>

## Units.dat - Idle Order

`0x664898` · 1B × 228 · RW

The ID of the return order a unit gets when it finishes an order and goes back. The first order right after creation comes from the Human/Computer Init Action fields, not from this one.

**Behavior**

- When creation is complete, the unit runs its initial order (Human/Computer Init Action), goes through the queued orders and AI processing, and then switches to the return order in this field.
- When an order in progress, such as construction or a visual effect, gets a normal completion signal, it changes to the return order in this field on the next update pass.

**Uses**

- Set it to a guard-type order together with the initial order to control whether the unit normally attacks first or chases.
- Combine it with the computer initial order and the Guard handling setting to reduce units trying to go back to where they were created.
- Initialize default behavior per unit kind to separate the behavior of combat units and map markers.

<a id="dat-orders-2"></a>

## Guard (Normal)

orders.dat · 2

- **Does** Sets the order timer (CUnit+0x54) to a random number in 0–15 and changes to the guard order that fits the player
- **Ends** Goes on to that order on the first run. Guard (Player)(3) for human units, Script (Computer)(156) or Guard (Computer)(160) for computer units
- **Runs** every 9 frames

<a id="eud-663320"></a>

## Units.dat - Attack Unit Order

`0x663320` · 1B × 228 · RW

The order ID run when the unit attacks a specific enemy target.

**Behavior**

- Setting a spell order instead of the normal attack order can make the unit follow that spell's cast and range rules instead of the normal weapon cooldown.

<a id="dat-orders-10"></a>

## Attack Unit (Normal)

orders.dat · 10

- **Does** Attacks the target unit (CUnit+0x5C). Chases it when out of range and starts the attack animation when in range. If the attack was ordered by a human and the target cannot be attacked, moves to the target's position
- **Ends** Goes on to the next order when the target can no longer be attacked or the chase is given up (for a target it cannot attack, Ignore (Normal)(6) is queued first). Computer units may change to Return To Base (Computer)(163)
- **Runs** every 9 frames

<a id="eud-6636b8"></a>

## Units.dat - Ground Weapon

`0x6636B8` · 1B × 228 · RW

The Weapons.dat index (0–129) the unit type uses to attack ground targets. Value 130 means no weapon.

**Behavior**

- When a unit has a subunit, applying map settings uses the subunit's ground and air weapon entries instead of the parent unit's, and value 130 skips the weapon write.
- The ground · air weapon numbers are read again at every attack check and shot, so after a change existing units also use the new weapon from the next attack.

**Caveats**

- When some secondary orders (for example, area cloaking) are given to another unit, the expected effect may not work if the ground and air weapon numbers do not match.
- When accessing it with a dynamic unit index, read and write with the DWORD offset and byte position kept apart, to fit the 1-byte element width.

**Uses**

- Initialize weapons per unit kind at game start to separate the roles of combat units and non-combat map markers.

<a id="eud-662db8"></a>

## Units.dat - Seek Range

`0x662DB8` · 1B × 228 · RW

The search distance at which an idle or guarding unit automatically spots enemies and starts attacking.

**Behavior**

- It is a separate field from the weapon maximum range and is read for automatic combat target searches.
- At map load, this value is raised to at least the maximum ground · air weapon range ÷ 32, and idle auto-acquisition is checked at (this value + range upgrade tiles) × 32 pixels.
- A cloaked unit's auto-acquisition distance becomes 0 unless it is holding position, and a direct attack order does not look at this value.

<a id="cunit-d0"></a>

## Resource - Resource Count

`0x59CD78` · 2B × 1700 · RW*

A union field used for different purposes depending on unit type. For resource units it is the 16-bit remaining resource amount (0–65535); for Pylons it is the aura CSprite pointer (4 bytes), for workers the target resource pointer, and for power-ups the move target coordinates.

**Behavior**

- For resource units such as minerals and gas, the amount is stored as an unsigned 16-bit integer. Giving the standard ModifyUnitResourceAmount action a value above 65535 keeps only the low 16 bits, and the adjacent +0xD2 byte stays the same.
- For Pylons, +0xD0 is 0 right after CreateUnit, and on the first order path of the next frame the aura sprite is created and overwrites it without checking the old value. When a Pylon is removed by KillUnit or RemoveUnit and +0xD0 is not 0, the sprite it points to is reclaimed too.
- When a worker links to a resource, the target resource pointer is written to +0xD0. For power-ups it is used as 4-byte coordinates (x | y<<16) to move the object together with a given order.
- If it holds an object outside the logical sprite pool, such as a Ghost's nuke target marker, the logical pointer can read as 0, so 0 does not necessarily mean there is no helper object.
- The Pylon aura (sprite 321) is visible only when its owner is the local player and is hidden for observers · in replays, and selecting one Pylon turns on the auras of all locally owned Pylons.
- A frame updates units, bullets and standalone effects in that order, and the triggers run last. The aura sprite of a Pylon removed by a trigger is returned in the unit update of the next frame.
- The carry overlays of the harvest orders (minerals 85–87, gas 81–83) are, for a carried amount of 8 or more / below 8, minerals 397/398, Assimilator 399/400, Extractor 401/402 and Refinery 403/404.

**Caveats**

- Its meaning differs by unit type, as a 2-byte integer or a 4-byte pointer or coordinates, so the target unit's type is checked before reading or writing.
- Overwriting +0xD0 with 0 after a Pylon's aura has been created leaks the existing aura sprite instead of returning it.
- When reclaiming an orphan sprite through a Pylon's +0xD0, if the bullet (CBullet) that originally held the sprite is still in state 0, only the sprite returns to the pool and the bullet slot remains (bullets in state 5 are cleaned up too).
- Unlike with normal ground units, the standard MoveUnit action may not apply to repeated movement of power-ups.
- Standard unit actions read the count field on every run, so changing it to 0 during the game is the same as a constant 0 (all units for KillUnitAt · RemoveUnitAt, 1 unit for CreateUnitWithProperties).

**Uses**

- Writes the logical address of an orphan CSprite to a newly created Pylon's +0xD0 and calls RemoveUnit in the same frame, so mass dot sprites or held bullet sprites are safely reclaimed to the pool on the next frame.
- Tracks worker gather/return order transitions together with the target resource pointer to handle gather bonus settlement and resource pile remaining-amount correction.
- Writes target coordinates to a power-up's +0xD0 and refreshes a move order periodically to move power-ups without MoveUnit.

<a id="dat-orders-0"></a>

## Die

orders.dat · 0

- **Does** Kills the unit. Cleans up subunits first, and removes hidden units and Hallucinations on the spot (Hallucinations show a vanishing effect). Others start the death animation
- **Ends** Runs once and ends. A unit that started the death animation is removed from the unit list and its secondary order changes to Nothing 2 (Normal)(23)
- **Runs** once

<a id="cunit-d2"></a>

## Resource - Resource IScript

`0x59CD7A` · 1B × 1700 · RW*

A union field holding the appearance and iscript state of a resource unit such as minerals, by remaining-amount stage.

**Behavior**

- It sits right after Resource Count (+0xD0, 2 bytes), and giving the standard ModifyUnitResourceAmount action a value beyond the 16-bit range does not overflow into and overwrite this byte.
- Animation numbers 20 · 15 · 14 · 13 are stored, with remaining amounts 750 · 500 · 250 as the boundaries.

**Caveats**

- A write does not change the animation at once, and the next mining overwrites it with the value that fits the remaining amount. For units other than resources, the same DWORD (+0xD0–+0xD3) is used as other union fields such as a 4-byte pointer or coordinates.

<a id="dat-orders-79"></a>

## Move to Harvest

orders.dat · 79

- **Does** The worker goes to the target gas building (CUnit+0x5C). At the start, turns on collision ignoring and puts Reset Collision (Harvester&Mine)(151) in the order queue. Gives up if carrying a powerup
- **Ends** On arrival, goes on to Return Gas(84) if carrying gas, otherwise Can Enter Gas Mine(82). Goes on to Move to Harvest Minerals(85) if the target is a Mineral Field, and to the next order if it is not a completed gas building of the same owner
- **Runs** every 9 frames

<a id="dat-orders-85"></a>

## Move to Harvest Minerals

orders.dat · 85

- **Does** The worker goes to the target Mineral Field (CUnit+0x5C). If the target is not a Mineral Field, looks for another Mineral Field within a radius of 384, and if someone is mining it as it gets close, switches to another Mineral Field within a radius of 256
- **Ends** On arrival, goes on to Return Minerals(90) if carrying minerals, otherwise Can Harvest Minerals(86). Goes on to the next order if it cannot find a Mineral Field to mine
- **Runs** every 9 frames

<a id="dat-orders-87"></a>

## Harvesting Minerals

orders.dat · 87

- **Does** The worker turns toward the Mineral Field and plays the mining animation, and after 75 frames takes 8 off the Mineral Field (what is left, if less) and carries it. When the Mineral Field runs out, the Mineral Field gets Die
- **Ends** When mining is done, goes on to Return Minerals(90) (Move to Harvest Minerals(85) if it got nothing) and wakes the next waiting worker. Goes on to Move to Harvest Minerals(85) if the target stops being a Mineral Field
- **Runs** every 9 frames

<a id="dat-orders-90"></a>

## Return Minerals

orders.dat · 90

- **Does** The worker takes the resource it carries to its owner's resource depot. On arrival, adds the resource to the owner and empties what it carries. Gives up if carrying nothing or a powerup
- **Ends** After returning, goes back to the last harvest target with Move to Harvest Gas(81) for gas or Move to Harvest Minerals(85) for minerals (Script (Computer)(156) for AI units). Stays if there is no building to return to (156 for AI)
- **Runs** every 9 frames

<a id="eud-662098"></a>

## Units.dat - Right-click Action

`0x662098` · 1B × 228 · RW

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

<a id="eud-5187e8"></a>

## s_button Offset

`0x5187E8` · 12B × 250 · RW*

> +0x00 (count) and +0x08 (linked unit) take effect directly · for the +0x04 pointer, each button's +0x04/+0x08 functions are validated on commit as 0 or one of the 127 allowed (a nonzero mismatch empties that set, and a read failure restores the whole initial 250×12B)

<a id="eud-68c14c"></a>

## Current Button Set

`0x68C14C` · 2B · RW

The ID (16-bit) of the active button set shown on the local command card, which depends on the currently selected unit or the order menu page.

**Behavior**

- The per-unit button set ID (CUnit+0x94) is 16-bit, and the write path on unit creation or transformation is separate from the UI read path.
- The pointer of the chosen button record is copied to a display object and used from there, so the built-in button set array and the copy on screen are separate.
- Changing an object's button set number changes the command card from the next frame on, while the name, rank, portrait and wireframe stay. A number changed before selection also takes effect when the object is selected later.
- After changing requirements and research state, refreshing the display cache makes the command card button color follow the new conditions too. When a tech use condition changes, the actual cast and the button enabling change with it.
- It changes when the selection changes and when the command card is rebuilt (page switches and so on) if the new button set number differs from the current value, and it is never synced with other clients.
- Tech that picks a target returns to the default card after execution · cancel, while buttons that send a command right away without a target keep the current page.

**Caveats**

- It is per-client UI display state that changes with the selected card and menu page, separate from the shared production availability table, and shared state is not changed from per-window input.
- On the local console the portrait can change at once, but the name, rank and buttons take effect only after a new selection or a UI refresh.
- A command card button can look enabled even when blocked by a production restriction (button display and the execution check are separate), and after a tech is used the command card can return from a subpage to the default card on its own.

**Uses**

- Reuse an existing command card as an intermediate option screen or next page, and set up the back button on its own.
- Instead of checking the local button set again in every branch, decide it once when the selection changes to cut branching cost.

<a id="game-5cf4"></a>

## Completed Unit Counts Table

`0x584DE4` · 4B × 2736 · RW

The whole completed unit count table, recording the number of units whose construction · training · morph has finished as 228 unit types × 12 player columns (4 bytes × 2,736 entries).

**Behavior**

- Unlike the all-unit count table, which also counts incomplete units, it counts only completed units. The Command condition reads the all-count table or the completed-count table depending on the comparison type.
- It is a persistent count table, separate from the temporary cache for area queries (Bring).
- For units under construction or morphing and for building groups, the all-count table and the completed-count table can differ.

**Caveats**

- There can be a delay between when a unit's death or removal is scheduled and when the table goes down.
- Bring can reuse the earlier cache for the same location, and reading the normal count table or changing a location directly is not the same as the cache invalidation path.
- Building groups have different owned and completed counts, so changing the Command comparison type can change the count for the same condition.
- Depending on construction, training or transport state, it can differ from the all-unit count table or from counts by Command comparison type.

**Uses**

- An observer HUD reads the completed worker count together with the death, resource and supply tables and shows a summary.
- Checks only completed production buildings and unit types, leaving out ones under construction, for maximum count limits or state branches.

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

<a id="dat-orders-152"></a>

## Patrol (Normal)

orders.dat · 152

- **Does** Moves back and forth between the target position (CUnit+0x58) and the starting spot. When it gets an auto target or finds an enemy as the order timer (CUnit+0x54) reaches 0, leaves the patrol in the order queue and attacks. A Medic finds units to heal and heals them
- **Ends** Does not end on its own. On reaching one end, puts 152 back in the order queue with the current position and goes on to the next 152. For enemies, goes on with the units.dat Attack Unit Order inserted in front, and for Medic healing, with Use Ability (Heal)(176) inserted in front
- **Runs** every 9 frames

<a id="eud-514cf8"></a>

## Order Req Data

`0x514CF8` · 1316B · RW

A data array that holds the requirements to run unit orders as a WORD bytecode sequence.

**Behavior**

- Unlike unit production requirements, which use a dedicated interpreter, it calls the common requirement interpreter family, as do research, tech use and upgrades.
- The valid part, excluding alignment bytes, is used to evaluate order requirements.
- Each order's start offset (Orders.dat - Dat Reqs Offset) is set at initialization to its real position in the built-in sequence. The start value of an unassigned order can be 0.

**Caveats**

- It uses the common interpreter, so its bytecode behavior can differ from the dedicated predicates of unit production requirements.

<a id="cunit-98"></a>

## Build Queue 1

`0x59CD40` · 2B × 1700 · RW

The first queue slot for building production and unit morphing, holding a unit type number (0–227, 228 for an empty slot). It is the first of 5 consecutive WORD slots (+0x98–+0xA0).

**Behavior**

- Five consecutive 2-byte slots (+0x98–+0xA0) form the production and morph queue, and Build Queue Slot (+0xA4) points to the front slot being processed.
- While a unit is morphing, Unit Type (+0x64) keeps the original type for a while, and the morph target type is identified from this queue and the current order.
- Whether production requirements (tech, research, etc.) pass is separate from button display, and only requests that pass enter the queue.
- Even after the queue is cleared, a unit whose production has already started can remain separately in the Unit beingBuilt (+0xEC) reference.
- Queued production counts are also added when calculating the hangar unit limit for Carriers, Reavers and the like.
- When a morph starts, the unit type (CUnit+0x64) and sprite change to the egg, and when it is canceled for lack of supply this field is cleared to 228 and the unit returns to the default order, so the two cases can be told apart.

**Caveats**

- Using a unit type number of 228 or higher in a morph write crashes the game within a short time, so only 0–227 is used.
- Clearing the queue alone does not fully release production already started, so if Unit beingBuilt (+0xEC) remains, the building's buttons can stay blocked.
- Checking only the currently selected unit or managed buildings cuts search cost compared with checking the queues of all 1700 slots every frame.
- Even if a separate morph button added to a button set shows a cost, the engine may not actually morph that unit.
- A unit already in the queue is still produced even if research · tech requirements change later, and only supply is checked again when the next queue slot starts.

**Uses**

- Reads the specific unit ID that comes in when a dedicated production button is pressed as an input token, consumes it for skill casting, upgrades or combining, opening help, booster or squad selection requests and the like, and clears the queue without real production.
- Checks the build queue and the in-production state (+0xEC) of a selected player-owned building together to implement custom production cancel or status bar display.
- Checks the current order and the target type in the queue together so orders are not issued twice during morphing.
- Groups two adjacent slots per DWORD to quickly check whether all 5 queue slots are empty.

<a id="cunit-a0"></a>

## Build Queue 5

`0x59CD48` · 2B × 1700 · RW

<a id="cunit-c0"></a>

## Vulture - Spider Mines

`0x59CD68` · 1B × 1700 · RW*

The start byte of a union area whose meaning depends on the unit type. It holds the number of Spider Mines left for Vultures, and is used as the internal hangar list head pointer (+0xC0–+0xC3) for Carriers and Reavers and as the first byte of the parent pointer for Interceptors and Scarabs.

**Behavior**

- For Vultures, it stores the number of Spider Mines held as an integer.
- When a hangar unit is added to a Carrier or Reaver, the internal child list head is written to the parent's +0xC0 and the parent pointer to the new child's +0xC0, each as 4 bytes.
- On Carriers · Reavers, a write to these 4 bytes is accepted only if it is 0 or a valid unit start pointer.

**Caveats**

- It is a per-type union field, so writing a mine-count-like value to non-Vulture units (Carriers, Reavers, Interceptors, Scarabs, etc.) corrupts the pointers.
- Editing buttons and requirements alone does not change the actual mine or loading behavior rules automatically.

<a id="cunit-c8"></a>

## Carrier/Reaver - In Hangar Count

`0x59CD70` · 1B × 1700 · RW*

Holds the number of Interceptors or Scarabs stored inside a Carrier's or Reaver's hangar. It is tied to the number of elements in the internal hangar linked list (+0xC0).

**Behavior**

- When the standard ModifyUnitHangarCount action creates a new hangar unit, it links the child and parent, hides the child, adds it to the head of the internal list (+0xC0) and raises this value by 1.
- When a child launches, this value goes down by 1 and Out Hangar Count (+0xC9) goes up by 1. On return, Out Hangar Count goes down and this value goes up, then the child is hidden.
- A hangar count initialized from unit properties is limited to the smaller of the given value and the allowed maximum.
- In the standard hangar refill action, the action's target budget can drop by 1 even if adding to a suitable target fails.
- The Carrier limit for ModifyUnitHangarCount is 4 before the Carrier Capacity upgrade and 8 after it, and hero Carriers always have 8.
- When a child dies, this value drops by 1 if CUnit+0xCC is 0 (in the hangar), and Out Hangar Count (+0xC9) drops by 1 if it is 1 (out of the hangar).
- A ModifyUnitHangarCount run that fails because of the limit or a lack of unit slots does not touch this value, Out Hangar Count, or the hangar linked list.

**Caveats**

- Raising only this byte does not create or launch real Interceptors or Scarabs, so real ones are put in the hangar with the standard ModifyUnitHangarCount action.
- In standard actions, a quantity of 0 does not mean 0 units; it is read as the per-function target budget, and the traversal rules differ per action.
- Hangar maximum checks count not only the inside count (+0xC8) but also the launched count (+0xC9) and the build queue count.
- Even with the same hangar · in-flight counts, a Reaver's next firing interval varies with its cooldown (CUnit+0x54, 60 on firing), its turning, and when the Scarab in flight disappears.

**Uses**

- Each time a Reaver's +0xC8 reaches 0, refills 1 with the standard ModifyUnitHangarCount action to build a continuous Scarab firing loop that costs no minerals.
- Adds a Carrier's inside count (+0xC8), outside count (+0xC9) and build queue count to allow production only within the hangar limit of hero Carriers and the like.

<a id="cunit-c9"></a>

## Carrier/Reaver - Out Hangar Count

`0x59CD71` · 1B × 1700 · RW*

Holds the number of Interceptors or Scarabs launched outside a Carrier's or Reaver's hangar. It is tied to the number of elements in the external hangar linked list (+0xC4).

**Behavior**

- When a child launches, In Hangar Count (+0xC8) goes down by 1 and this value goes up by 1, and the child moves to the parent's coordinates and is shown.
- When a child returns, this value goes down by 1 and In Hangar Count (+0xC8) goes up by 1; 0 is written to the child's +0xCC, then the child is hidden.
- The Carrier/Reaver attack path sets the draw elevation of each child in the outside list to 1 below the parent's, and requests an attack order on the parent's target (+0x5C).
- On a stop order, the Reaver requests order 165 for outside children and 58 for the parent, and the Carrier requests 69 for outside children and 50 for the parent.
- A Scarab does not return and leaves the parent's +0xC4 list when it explodes · dies, and this value drops by 1.

**Caveats**

- It goes up and down only on launch · return · removal and is never recounted, so a written value stays.
- The outside count counter is a field separate from the actual outside child linked list (+0xC4), so it is treated as a read for state checks.
- Writing a value larger than the number of children actually outside ends the game the moment that Carrier dies.
- Even with the same hangar · in-flight counts, a Reaver's next firing interval varies with its cooldown (CUnit+0x54, 60 on firing), its turning, and when the Scarab in flight disappears.

**Uses**

- Adds In Hangar Count (+0xC8), Out Hangar Count (+0xC9) and the build queue count to allow production only within the total hangar limit of Carriers and the like.

<a id="cunit-08"></a>

## HP

`0x59CCB0` · 4B × 1700 · RW

A 32-bit integer field holding the unit's current hit points in 1/256 fixed point (displayed HP × 256).

**Behavior**

- A displayed HP of 1 equals a raw value of 256. The console UI rounds up when the low 8 bits are not 0 (1 more than division by 256, which rounds down).
- After a normal non-negative damage subtraction, HP either stays positive or is stored as 0 on the other branch. While Defensive Matrix protection remains, the protection absorbs damage first and HP loses only a fixed minimum damage.
- Changing max HP in Units.dat during the game changes the max shown in the selection panel for units that already exist, but their current HP stays the same.
- When a unit is created with unit properties, the HP argument is at least 1. Modify Unit Hit Points set to 0% leaves a raw value of 1, not 0.
- Building damage overlay states and some orders (max HP thresholds of 2/5, 3/5, 4/5, etc.) switch based on the ratio of current HP to max HP.
- When the owning player is defeated and the unit passes to P12 (neutral), its current HP and movement state stay the same. A slot that failed placement (Sprite=0) can also hold a temporary type and HP within the same tick.
- A unit killed by combat damage ends at exactly 0 HP and never goes negative, while a unit that dies by self-destruction or by a trigger Kill · Remove goes through death processing with HP above 0.
- A unit dying by self-destruction has bit 31 (the top bit) of CUnit+0xDC set, while a unit dying by a trigger Kill · Remove does not.
- When the unit type changes, current HP is converted by the ratio between the old max HP and the new max HP.
- For a unit killed by a bullet hit, HP 0 · the Kills count · Deaths are already reflected in that frame's triggers, and the unit count drops in the next frame.
- Weapon damage · upgrades and the target unit's size are read again on hit, not on firing, and applied to HP.
- Ground splash damage is split into full in the inner radius · 1/2 in the middle radius · 1/4 in the outer radius with fractions dropped, and the final damage is raised to at least 0.5 (raw value 128).
- When the slot of a failed placement is reclaimed in the next frame, only the link pointers · CUnit+0x0C · the order field are read, so writing ordinary fields such as HP in the same frame does not interfere with reclaiming.

**Caveats**

- Compare, add and subtract using the raw ×256 fixed-point value, not display units. To match the console display, account for the round-up of the low 8 bits.
- A unit that entered the death process through KillUnit or the like may keep its HP for some frames instead of dropping to 0 at once. Check survival with Main Order ID (CUnit+0x4D), Sprite (CUnit+0x0C) and Uniqueness Identifier (CUnit+0xA5) together, not HP alone.
- When a map trigger subtracts HP directly, the Invincible state, absorption by Shield Points (CUnit+0x60) and underflow to 0 or below are handled separately.
- If a slot that died at 0 HP keeps a leftover Build Queue Slot (CUnit+0xA4) value, input-detection units can stop responding, so a cleanup pattern resets it to 0.
- Very large HP beyond the 32-bit fixed-point display range is not stored in this field directly. It is kept in a separate user array, and only actual damage is subtracted and restored.
- When a value above max HP is written, Zerg units with HP regeneration are cut down to max HP in the next frame, while units without regeneration keep the excess HP until healed · repaired.
- Writing 0 to HP through EUD does not kill the unit, and damage processing also skips units with 0 HP, so the unit stays. Deaths does not go up in this case either.
- When a unit is hit several times in one frame, the last attacking player (CUnit+0x90) is overwritten on each hit, so triggers at the end of the frame cannot identify the earlier attackers.

**Uses**

- The difference between the previous frame's HP and the current HP is used for damage number dot displays, virtual HP subtraction for very large bosses, and restoring the base HP after accumulating building damage (target dummy measurement).
- Builds per-type HP regeneration, healing tied to kill count, Stim Packs HP cost, and custom damage exchange rules based on comparing HP with the attack target.
- Normalizes current HP and shields to draw a custom HP bar or tick marks under the unit with dots, or prints them as HUD text.

<a id="cunit-0c"></a>

## Sprite

`0x59CCB4` · 4B × 1700 · RW

A logical pointer to the unit's CSprite object, which handles its appearance, team color, selection circle and HP bar.

**Behavior**

- The unit is drawn on screen by the CSprite this pointer points to and its child CImage list. When all child images are released by iscript ending or engine cleanup, the sprite is released too.
- In normal death cleanup, after Main Order ID (CUnit+0x4D) changes to Die (0), the hidden sprite and dependent sprites are freed and this pointer becomes 0. Then the CUnit slot returns to the free list.
- Writing 0 to this field of a unit whose Main Order ID is 0 (Die) after KillUnit makes the CUnit slot get reclaimed on the next frame, and only the detached sprite stays on screen.
- A CUnit unlinked from the engine's unit linked list skips death processing and cleanup of its dependent sprites and images, so its appearance is preserved.
- In the branch where Transmission finds a valid target, it writes 45 to the target sprite's selection circle timer (CSprite+0x0F).
- A slot where CreateUnit failed placement can keep this pointer at 0. THG2 standalone decoration objects have their own sprite reference, separate from CUnit.
- The front overlay of Defensive Matrix attaches to the subunit sprite when there is a subunit (Siege Tank · Goliath) and to the parent unit sprite otherwise, while the back overlay always attaches to the parent unit sprite.
- A siege transition and a Lurker morph discard both the old sprite and the extra overlays and create a new sprite in the same frame, reattaching only the status overlays whose timers have time left.
- Sprite drawing order is decided by values such as elevation (CSprite+0x0D) · Y coordinate, not by the CSprite address.
- When CreateUnit fails because there is no slot left for a subunit such as a turret, this value in the main unit's slot becomes 0 before the action finishes. When a non-building unit fails because there is no room to place it, the value is not 0 within the same cycle and becomes 0 on the next frame, so within that cycle it cannot be told apart from a success by this value.
- Even when MoveUnit or ModifyHangarCount fails for lack of placement space, the unit's sprite stays as it is.

**Caveats**

- Even when this pointer reads as 0, a real sprite can exist. Objects allocated outside the default logical sprite pool (2,500 slots), such as under extended limits, can also read as 0.
- CSprite members (display color, etc.) are accessed after checking that this pointer is a valid nonzero address.
- Calling KillUnit or RemoveUnit while a unit is unlinked from the unit linked list to preserve its sprite corrupts memory, so it is linked back into the list before removal.
- Cutting this field to 0 to reclaim only the unit slot leaves the sprite occupying the pool. Its address is stored separately and freed by a cleanup path.
- The moment Main Order ID becomes 0 (Die) differs from the moment this pointer empties to 0 when freeing completes.
- For some CSprite fields, such as the logical position, elevation and image list pointer, writes to logical space do not take effect on the real screen.
- The logical CImage space is an isolated buffer for EUD only, so it does not reflect the actual image lists even after a supported sprite update.
- A 0 in this field does not mean an empty slot. Slots in the dead list waiting to be reclaimed are also 0, so an empty slot has to be identified by whether it is actually linked into the free list.

**Uses**

- Right after creation or during a unit traversal, this pointer is followed to change CSprite+0x0A (Player ID), which changes the display color and warp color without changing ownership.
- Changing CSprite+0x08 (Sprite ID) switches display properties from Sprites.dat, such as selection circle size and HP bar length.
- After KillUnit, at the Die (0) moment, this field is cut to 0 to reuse the unit slot while leaving many dot and decoration sprites. The stored sprite addresses are put in a Pylon's CUnit+0xD0 and deleted all at once with RemoveUnit.
- Only valid objects with a nonzero pointer are selected for HP change tracking and dot number displays.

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

<a id="eud-514178"></a>

## Unit Reqs data

`0x514178` · 1090B · RW

A data array that holds unit production and construction requirements as a WORD bytecode sequence. The valid part, excluding alignment bytes, is evaluated by the interpreter dedicated to unit production.

**Behavior**

- Unit production requirements are handled by a dedicated interpreter, separate from the common interpreter family used by order, research, tech use and upgrade requirements.
- In unit requirement processing, the linked unit type and tech state are evaluated by separate predicates, so it does not behave the same as the common interpreter's default path.
- Each unit's start offset (Units.dat - Dat Requirement Offset) is set at initialization to its real position in the built-in sequence. The start value of an unassigned unit can be 0.
- After changing requirements and research state, refreshing the display cache makes the command card button color follow the new conditions too.
- Units.dat - Dat Requirement Offset (0x660A70) is first filled with 0xFFFF, and the whole array is filled in when the first requirement evaluation meets 0xFFFF, so values written before that are overwritten.
- Production checks and prerequisite building lookups read Units.dat - Dat Requirement Offset again every time, so if that value is changed during the game to another entry's position, that condition is used from the next check on.
- A unit already in progress in the build queue does not check requirements or research state again on completion, so it still finishes even if the conditions are changed.

**Caveats**

- A value written to a requirement WORD in the first trigger cycle of the game (frame 1) can be overwritten and lost during initialization, so write it from frame 2 on for it to stay.
- Passing the production requirements and the command card button's enabled display are separate, so a restricted unit's button can still look enabled.
- Completing a Set Deaths action is separate from actually consuming the registered entry, and some entries can be restored from a copy during cleanup.

**Uses**

- Tie a specific tech research state or condition to unit production rules so that only requests that pass the condition enter the build queue.

<a id="eud-660a70"></a>

## Units.dat - Dat Requirement Offset

`0x660A70` · 2B × 228 · RW

The start offset in the requirements table (Unit Reqs data) checked when a unit is produced or built.

**Behavior**

- This value is read directly at every production check, so changing it to another valid requirement position makes that requirement apply from the next check, and the check fails if it is 0.
- It starts as 0xFFFF and the first check fills the whole table, so a value written before that is overwritten.
