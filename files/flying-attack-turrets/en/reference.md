# SCR UMS Reference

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

<a id="dat-orders-18"></a>

## Guard (Building)

orders.dat · 18

- **Does** Guard for defensive buildings. Unless disabled (Disable · Lockdown · Stasis Field · Maelstrom), searches for a target each time the order timer (CUnit+0x54) reaches 0
- **Ends** Goes on to Attack (Building)(19) when it finds a target
- **Runs** every 9 frames

<a id="eud-663a50"></a>

## Units.dat - Attack Move Order

`0x663A50` · 1B × 228 · RW

<a id="dat-orders-14"></a>

## Attack Move

orders.dat · 14

- **Does** Moves to the target position (CUnit+0x58), searching for enemies each time the order timer (CUnit+0x54) reaches 0. Attacks an enemy first when it finds one
- **Ends** Goes on to the next order on reaching the goal. When it finds an enemy, goes on with the units.dat Attack Unit Order inserted in front, and Attack Move stays in the order queue (AI units attack through AI target handling)
- **Runs** every 9 frames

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

<a id="dat-orders-72"></a>

## Lift Off (Building)

orders.dat · 72

- **Does** A building that can lift off starts lifting off. Detaches the attached addon (the addon gets Nothing 2 (Normal)(23))
- **Ends** Changes to Is Lifting Off(74) right away once lift-off starts. Goes on to the next order if the building is not landed or cannot lift off
- **Runs** every frame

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

<a id="dat-orders-74"></a>

## Is Lifting Off

orders.dat · 74

- **Does** A building lifting off. Sets its facing, then rises while playing the lift-off animation
- **Ends** Goes on to the next order once fully lifted off
- **Runs** every 9 frames

<a id="cunit-4e"></a>

## Main Order State

`0x59CCF6` · 1B × 1700 · RW

Holds the detailed progress step inside the current main order (Main Order ID). It is reset to 0 when a new order starts, and each order's state machine updates it according to its step transition conditions.

**Behavior**

- When a queued order becomes the current main order, Main Order State is reset to 0.
- Its meaning depends on the current Main Order ID. Construction, morphing, warp-in, spellcasting, healing and attack orders each branch on their own step numbers (0 reset, entry, waiting, completion, etc.).
- The Terran building construction order (44) advances its step from 1 to 6 by the current-to-max HP thresholds (2/5, 3/5, 4/5). At max HP, the sixth call requests the follow-up order for completion.
- In animation-based appearance effects such as warp-in, the progress state holds until the Order Signal completion signal arrives, and on the next trigger cycle it switches to the return order and state 0.
- The morph order (42) proceeds in state 0 only for Larva · Hydralisk · Mutalisk and checks only supply, and when supply is short it clears the production queue and returns to the default order. Minerals · gas · tech are not checked.
- In state 2 of the morph order (42), when bit 0x04 of the order signal (CUnit+0x4F) is set, the unit turns into the target type at once with no supply · type check.
- A spell order ends at once when energy is short, and when out of range it approaches the target and ends only if the movement fails.
- When a move order arrives in state 2 after a spell is cast, it switches at once if bits 0x1000 · 0x2000 of CUnit+0xDC are both cleared, and waits in the order queue if either one is set.
- Writing order 44 · state 5 to a completed building plays only the construction appearance while it stays completed, and once HP exceeds 4/5 of max it returns to order 23 in the next frame and keeps functioning.
- During the warp-in order (174), a move order switches at once if bits 0x1000 · 0x2000 of CUnit+0xDC are cleared, and takes effect when the warp-in ends if they are set.
- A completed unit moved with MoveUnit has its current order ended and returns to its default order.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Changing the main order directly without resetting Main Order State to 0 leaves the old order's step number, which can enter an unwanted branch or stall the behavior.
- Player ID, Main Order ID, Main Order State and Order Signal sit next to each other in the same 4-byte word, so 4-byte writes use masks and bit shifts.
- Unit Type does not change at once during morphing, so orders can be issued twice unless Main Order State or the build queue is checked too.
- The Move order (6) reads the order position only in state 0 and then goes straight to state 1, so to change the destination while moving, this field must be set back to 0.

**Uses**

- Detecting order steps: detects Medic healing steps, morphing steps, Bunker and transport loading states, nuke launch cinematic steps and the like to run trigger effects only at the right moment.
- Forcing an order restart: resets Main Order State to 0 together when writing Main Order ID, so the order starts from its first step.
- Merging conditions on a shared 4-byte word: checks the adjacent Player ID, Main Order ID and Main Order State with one masked comparison to cut unit traversal cost.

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

<a id="cunit-10"></a>

## Target Pos X

`0x59CCB8` · 2B × 1700 · RW

The X coordinate of the unit's current move destination (pixels, 16-bit). With the adjacent CUnit+0x12 (Y coordinate), it forms the low 16 bits of the 32-bit move destination coordinate pair.

**Behavior**

- Holds the X coordinate of the final destination the unit heads to while carrying out a move order. Normal movement requests the Walking (11) and WalkingToIdle (12) animations at departure and arrival.
- Movement states 2 and 8 return at once in the selected-move handling. In states 4 and 5, a branch clears the Accelerating (0x02) bit of Movement Flags when the move destination equals the current coordinates (CUnit+0x28/+0x2A).
- AI patrols and critter wandering start walking by updating the target coordinates. Walking does not start toward a target equal to the current position.
- In Halt movement effects, this destination must be set to the target point together with Halt X/Y (CUnit+0x2C/+0x30) for the unit to arrive reliably.
- A move destination written by a trigger takes effect in the unit movement step of the next frame, and buildings and doodad units with a top speed of 0 do not move even when this field and Halt X/Y are written.

**Caveats**

- Its role differs from Order Coordinates (CUnit+0x58), the order's own coordinates, and Next Movement Waypoint (CUnit+0x18), an intermediate point of pathfinding.
- It is in pixels (×1), a different unit from Halt X Coordinate (CUnit+0x2C), which is in 256× fixed point.
- When the current coordinates and the move destination are held fixed, the normal walking path does not work.

**Uses**

- The X and Y coordinates of a right-click or move destination given to an input-detection unit are read to work out where the player clicked.
- Updated together with Halt X/Y, facing direction and waypoints for custom movement or placement of air effects.
- Used in techniques that shorten the gathering route time by combining the move destinations and order steps of resource gathering and return.

<a id="cunit-20"></a>

## Movement Flags

`0x59CCC8` · 1B × 1700 · RW

A 1-byte flag field showing the unit's current movement state, such as turning · moving · accelerating · braking, as a bitmask.

**Behavior**

- Several state bits can be set at once, so test each bit with a mask operation.
- Movement states 2 and 8 return at once in the selected-move handling. In states 4 and 5, a branch clears the Accelerating (0x02) bit when the current coordinates become equal to the move destination.
- Normal walking requests the Walking (11) or WalkingToIdle (12) animation at departure and arrival, and walking does not start when the current position equals the destination.
- When a unit with bits 0x02 · 0x08 cleared has a destination different from its current position, the engine sets bit 0x02 and requests the Walking animation right away in the same movement processing.

**Caveats**

- This is a bit combination field, not a single enumeration, so only the needed bits are tested and changed with a bitmask instead of comparing the whole value.
- Setting this flag alone does not enter the normal walking path unless the position, move destination (CUnit+0x10) and Movement State (CUnit+0x97) match.

**Uses**

- Checks the overlap state together with the movement flags to detect a unit temporarily stuck (blocked path), and clears the correction flag when it returns to normal.
- Used to detect and control the movement state of circular bullet-pattern and decoration units.

<a id="cunit-55"></a>

## Ground Weapon Cooldown

`0x59CCFD` · 1B × 1700 · RW

Stores the remaining cooldown of the ground weapon (in frames). It is filled just before the attack animation starts, with the weapon cooldown plus −1 to +2, and drops by 1 every update; at 0 the next ground attack is possible.

**Behavior**

- While positive, it goes down by 1 whenever the unit update function is called. Units in the hidden list (loaded in a transport, etc.) also count down by 1 together with Main Order Timer, the air weapon cooldown and the spell cooldown when they reach that decrement function.
- The value goes up at the moment of firing, so a transition to a larger value than the previous frame's can be read as a ground attack firing event of that unit.
- Even if the Weapons.dat cooldown or this field is reduced, the length of the unit's attack iscript animation can limit the real minimum firing interval.
- Managed independently of the air weapon cooldown (CUnit+0x56) and spell cooldown (CUnit+0x57) right after it.
- With Acid Spores attached, max(3, floor(base cooldown ÷ 8)) × the spore count is added to the cooldown, and the remaining time of each spore has no effect.
- A Reaver fires its next Scarab only when no Scarab is in flight and Main Order Timer (CUnit+0x54) is 0, and sets that timer to 60 when it fires.

**Caveats**

- Writing a small value such as 1 to suppress attacks can fail, since it drops to 0 on the next update, so a value with some margin is used.
- The offset is not on a 4-byte boundary, so 4-byte writes need matching masks and bit shifts to avoid corrupting the adjacent Main Order Timer and air weapon cooldown.
- When a cooldown rise is used for attack detection, take a new baseline when the target unit or selected object changes, to avoid false detections.
- The firing frame and the frame of actual damage (HP or shield loss) can differ by several frames because of first-shot aiming or projectile travel.
- Units that use a hangar, such as the Reaver, use the Main Order Timer (CUnit+0x54) instead of this field.
- Death processing does not change this field, so a cooldown change cannot tell a combat death · self-destruction · trigger removal apart.

**Uses**

- Per-unit attack speed: right after firing, resets the ground weapon cooldown to a lower or higher value to give different attack speeds per unit or upgrade level, even for the same Unit Type.
- Firing detection and consecutive attack and skill triggers: counts cooldown rises versus the previous frame to implement consecutive attack displays, special skills or helper unit spawns every set number of hits, knockback, and per-frame firing color separation.
- Conditional attack suppression: keeps the cooldown up to block firing when the target's owner or the map rules require attacks to be stopped.

<a id="cunit-56"></a>

## Air Weapon Cooldown

`0x59CCFE` · 1B × 1700 · RW

Stores the remaining cooldown of the air weapon (in frames). It is filled just before the attack animation starts, with the weapon cooldown plus −1 to +2, and drops by 1 every update; at 0 it can fire again.

**Behavior**

- While positive, it goes down by 1 together with the ground weapon cooldown (CUnit+0x55), spell cooldown (CUnit+0x57) and Main Order Timer (CUnit+0x54) whenever the unit update function is called. Units in the hidden list (loaded in a transport, etc.) count down the same way when they reach that decrement function.
- Even if the Weapons.dat cooldown or this field is reduced, the length of the attack iscript animation can limit the real minimum firing interval.
- For units with separate ground and air weapons, it is managed independently of the ground weapon cooldown.
- With Acid Spores attached, max(3, floor(base cooldown ÷ 8)) × the spore count is added to the cooldown, and the remaining time of each spore has no effect.

**Caveats**

- It is sometimes labeled with the same name as the ground weapon cooldown (CUnit+0x55), but this field is for the air weapon only.
- Writing a small value such as 1 to suppress attacks can fail, since it becomes 0 on the next update, so a value with some margin is used.
- 4-byte writes need matching masks and bit shifts so the adjacent ground weapon cooldown and spell cooldown are not overwritten.

**Uses**

- Per-unit anti-air attack speed: overwrites the air weapon cooldown right after firing to tune the anti-air fire rate per unit type and upgrade level.
- Per-target anti-air fire suppression: keeps the air weapon cooldown up to block firing when aiming at air targets of certain owners or conditions.

<a id="dat-orders-19"></a>

## Attack (Building)

orders.dat · 19

- **Does** A defensive building attacks the target. If not disabled and the attack was carried out, turns to face the target position (CUnit+0x58)
- **Ends** Goes on to the next order when disabled (Disable · Lockdown · Stasis Field · Maelstrom) or when it cannot continue the attack
- **Runs** every 9 frames

<a id="cunit-58"></a>

## Order Target X

`0x59CD00` · 2B × 1700 · RW

Holds the X coordinate (pixels) of the target point of the current main order. Paired with CUnit+0x5A (target Y coordinate) right after it, it gives the point for movement, attacks, building placement and spells.

**Behavior**

- Holds the X pixel coordinate of the final order target for orders such as move, attack to a point, spellcasting, building placement and landing a flying building.
- It is separate from the intermediate waypoint the unit currently heads to during pathfinding (Next Movement Waypoint), and even in unobstructed straight movement the intermediate waypoint can differ from the final destination.
- Corrections for large tiles and unit width around the target, and dynamic obstacle checks, are handled separately in the pathfinding step.
- The critter wander order computes and corrects the target X/Y coordinates from a random direction and distance, then hands off to the common walking handler, which requests the departure and arrival animations.
- The Move order (6) reads this field only when Main Order State is 0, so to change the target while moving, CUnit+0x4E must be written to 0, and the change takes effect up to 9 frames later.

**Caveats**

- Writing the target coordinates and a move order directly may not remove the response delay of the order already in progress at once. When needed, Main Order State or Order Queue Timer is reset as well.
- When running position-based orders such as landing a flying building directly, set the target X/Y coordinates and Main Order ID together.
- Even when given coordinates or a target unit are used as a spell target, the spell fires only if the real range condition is met.

**Uses**

- Detecting building placement and spell point input: reads the target X/Y coordinates recorded when a player places a building or uses a point-targeted ability, and triggers custom skills, tile selection or summon effects at that position.
- Unit replacement and arrival checks: carries the old move target over to the new unit when changing a unit to another type, or compares it with the current position (Position Coordinates) to set off explosion or decoration effects on arrival.
- Custom directional movement and projectile firing: converts direction input or custom path nodes into target coordinates and applies them to move orders and decoration firing paths.

<a id="cunit-5a"></a>

## Order Target Y

`0x59CD02` · 2B × 1700 · RW

Holds the Y coordinate (pixels) of the target point of the current main order. Paired with CUnit+0x58 (target X coordinate) right before it, it forms the target point for movement, attacks, spells and landing.

**Behavior**

- Forms a 4-byte coordinate pair with the target X coordinate (CUnit+0x58) and serves as the Y target of position-based orders such as move, wander, spell points and building placement.
- In the critter wander order, it is computed and corrected together with the X coordinate from a random direction and distance, then handed to the common walking handler.
- The Move order (6) reads this field only when Main Order State is 0, so to change the target while moving, CUnit+0x4E must be written to 0, and the change takes effect up to 9 frames later.

**Caveats**

- It is sometimes labeled with the same name as the target X coordinate (CUnit+0x58), but this field is the target Y coordinate. It takes the high 16 bits of the same 4-byte word, so use a high mask for 4-byte writes to avoid overwriting the X coordinate.

**Uses**

- Point input and move target control: reads it together with the target X coordinate (CUnit+0x58) to detect spell and placement coordinates, or sets new move destination coordinates.

<a id="dat-orders-6"></a>

## Ignore (Normal)

orders.dat · 6

- **Does** Moves to the target unit (CUnit+0x5C) if there is one, otherwise to the target position (CUnit+0x58). Does not attack on the way
- **Ends** Goes on to the next order on reaching the goal. AI units also clear their auto target at this point
- **Runs** every 9 frames

<a id="dat-orders-71"></a>

## Land (Building)

orders.dat · 71

- **Does** A flying Terran building flies to the target position (CUnit+0x58), checks the spot and lands. Some units overlapping the landing spot get Die(0), and an addon next to it is attached
- **Ends** Goes on to the next order once fully landed (keeps only Place Add-On(36) among the queued orders). Goes on to the next order if the spot is blocked. If already landed, changes to Lift Off (Building)(72) and 71 is queued
- **Runs** every frame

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

<a id="cunit-3c"></a>

## Move Speed

`0x59CCE4` · 4B × 1700 · RW

A 32-bit field holding the unit's movement speed (adjacent to CUnit+0x38 and involved in iscript move and the Flingy movement update).

**Behavior**

- The iscript move opcode goes through state correction and updates the movement speed field and the X/Y speed components (setflspeed updates only the top speed, CUnit+0x34).
- In Halt movement of a ground unit, correcting the waypoint and movement speed fields together reduces coordinate jumps.
- A Flingy-movement unit copies this value to current speed (CUnit+0x38) every frame, applies acceleration and top speed, and then stores the result back in this field.
- For a unit that walks with iscript move, this value decides the distance moved in that frame and is cleared to 0 after the move.

**Caveats**

- The speed field the engine actually uses can differ between normal walking (iscript movement) and Flingy movement.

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

<a id="cunit-97"></a>

## Movement State

`0x59CD3F` · 1B × 1700 · RW

Holds the movement state number (0–0x23) read by the unit movement function. It controls whether air repulsion (repulse) applies, ground and air movement branches, and stop and skip-movement states.

**Behavior**

- The movement function uses the Movement State value as an index into a state table (0–0x23) to branch. States 2 and 8 return at once without movement handling.
- In states 4 and 5, a branch clears the acceleration bit (0x02) of Movement Flags when the move target coordinates equal the current coordinates.
- Air unit repulsion (based on a 48px grid, pushing apart when 2 or more units share a cell) and grid cell count updates run only in movement state 7.
- On unit creation, unlocking, relocation, recall, landing, liftoff, unburrowing and the like, it is reset to 0 so the ground or air path is chosen again in the next movement classification.
- Keeping the parent unit's Movement State at a non-running value outside the movement table range (for example, 0x24) while updating the parent unit's precise coordinates (Halt X/Y) lets only the linked turret graphic be controlled separately at chosen coordinates, while the parent unit's position stays fixed.
- A unit with bit 17 of CUnit+0xDC set goes to state 7 (air repulsion applied) during movement classification if its sprite elevation (CSprite+0x0D) is 12 or more, and to state 9 if it is below 12.

**Caveats**

- If the stored cell info of a unit registered in the air repulsion grid is lost, the count of that grid cell remains even after the unit is removed and can affect the repulsion of nearby units.
- Overwriting Movement State with arbitrary values can stop normal movement, pathfinding and stop transitions, so the engine's transitions are kept except for wanted movement blocking or turret separation effects.

**Uses**

- Suppressing air repulsion: holds a non-repulsion movement state so overlapping air units or dot units stay fixed and do not shake from the 48px repulsion grid.
- Local turret separation effect: sets the Movement State of a Siege Tank or Goliath parent unit to 0x24 and updates its Halt X/Y from the camera every frame, so the parent unit stays in place while only the turret tracks a screen position.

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

<a id="cunit-4c"></a>

## Player ID

`0x59CCF4` · 1B × 1700 · RW

Holds the number of the player who owns the unit (0–11; 0=P1, 11=neutral P12). It is the basis for order permission, alliance and vision checks, per-player unit lists and the selection circle color.

**Behavior**

- The standard GiveUnits action keeps the existing CUnit slot and updates Player ID and the per-player unit linked list, and a guard AI record at the same position can be linked again.
- When a player is defeated (Defeat), their units are not removed but switch to neutral P12 (11). They keep their HP and any move order in progress, and drop out of Bring and Order targets for the previous player.
- A right-click order is sent only when the owner of the selection's lead unit matches the local player and the conditions for issuing an order pass.
- The real owner (Player ID) and the screen team color slot (CSprite+0x0A) are separate, so changing only the sprite color slot keeps the real ownership. The selection circle color is copied from the per-owner color table.
- The standard trigger CreateUnit can create units for an empty human slot (P1–P8) as that owner, but cannot create them for P9–P12. P12 units preplaced in the map exist from the start, and existing units can be given to P9–P12 with GiveUnits.
- GiveUnits does not apply to some units with special creation flags, and neutral P12 units fall under different target filters: for example, they are included in AllPlayers group removal instead of Force selectors.
- Units given to P9–P11 with GiveUnits are also removed from the old owner's list and linked into the new owner's per-player unit list.
- At map load, preplaced units of P1–P8 whose player type value is 0 · 5 · 6 are not created, while preplaced units of P9–P12 are always created.
- Giving units to P1–P8 with GiveUnits also changes the team color (CSprite+0x0A) to the new owner, but giving them to P9–P12 leaves the old owner's team color in place.
- An update that only rebuilds the appearance does not change the team color, and the team color is refilled with the current owner only when the sprite is newly created, as in a transformation.

**Caveats**

- Changing only Player ID directly can put the per-player doubly linked list (Previous/Next Player Unit), the unit count table and the linked turret's owner and color out of step. A transfer uses GiveUnits, and a direct change also brings the subunit turret and the lists into line.
- In display-only tank effects where the turret position differs per local camera, setting the owner to neutral P12 (11) and making the unit invincible blocks target acquisition. If a player that can fight owns it and the turret acquires a target, the multiplayer game desyncs.
- Switching ownership back and forth can break the control groups (hotkeys) the player has set.
- Temporarily changing the owner to apply a general location action and then changing it back has side effects on control groups, lists and alliances, so coordinate comparison or handle-based processing is used.
- Units placed for P9–P12 may not show on the minimap even though they exist on the map.
- Using RemoveUnit · KillUnit after changing this field directly does the cleanup for the new owner, so the old owner's unit list keeps pointing at the reclaimed slot, and writing 12 or more overwrites game data outside the list table.
- When changing the owner of a unit whose selection display bit is set, the game crashes if that unit is not in the local selection array (0x6284B8) at its own selection slot number (CSprite+0x0B).
- A returned empty slot still holds the old owner value, so this field cannot identify empty slots.

**Uses**

- Unit traversal and local selection filtering: reads the Player ID of a selected unit or the unit being traversed to branch per-owner skills, upgrades, healing rules and status panel info.
- Point capture, turn handover and player assignment: checks area conditions and owners, gives ownership of territory, answers and shared control points with GiveUnits, and updates the minimap color and capture counters.
- Neutral isolation of display turrets and decorations: sets the owner of screen-tracking turrets and decoration objects to neutral (11) to block automatic target acquisition and multiplayer desync.
- Ally detection and attack suppression: checks the target's owner to prevent friendly fire or apply per-player special effects.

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
