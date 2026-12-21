# SCR UMS Reference

<a id="player-08"></a>

## Player Type

`0x57EEE8` · 1B × 12 · RW

<a id="eud-68c104"></a>

## AIScript pointer

`0x68C104` · 4B · RO

> Returns the real mapped address · a write to this 4B pointer field changes only the cache (edit inside the target buffer instead)

A pointer to the loaded original AI script (aiscript.bin) buffer.

**Behavior**

- It points to the base buffer of the AI script data used by the RunAIScript · RunAIScriptAt actions.

**Caveats**

- It is a conditional-access entry: the internal pointer can be read and written only while the object is valid.
- The pointer value can differ depending on the game language setting.

**Uses**

- Copies a custom AI script into the buffer this pointer points to, then runs the new AI during the game with RunAIScriptAt.

<a id="eud-660178"></a>

## Units.dat - Computer AI Unit Type

`0x660178` · 1B × 228 · RW

A 2-bit value that only the computer AI reads. 0x1 leaves the unit out of attack force counts, and 0x2 registers it with the town AI instead of the guard AI.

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

<a id="cunit-80"></a>

## Connected Unit

`0x59CD28` · 4B × 1700 · RW

Holds the CUnit pointer of the other unit this unit belongs to or is connected to. Units loaded in a transport or Bunker point to the carrier, Larvae to their Hatchery, and add-ons to their main building.

**Behavior**

- What it points to depends on the unit's state and role. Units loaded in a transport or Bunker reference the carrier, Larvae the Hatchery, and add-ons the connected main building.
- Both Bunkers and transports are pointed to as the carrier by the Connected Unit of loaded units, but whether units can attack while loaded and their order states behave differently.
- Even if it usually looks empty at 0, the engine uses this field once a unit enters a loaded, add-on or gathering state.

**Caveats**

- Borrowing an engine field that looks empty to store user data conflicts with loading, Larva and add-on links, so extra user data is kept in a separate array.
- It is a raw CUnit pointer, so it is used after checking whether it is 0 and whether the target unit is alive.

**Uses**

- Reverse lookup and position sync of passengers and Larvae: reads Connected Unit to build the passengers per transport or Bunker or the Larvae per Hatchery, and updates the positions of loaded and decoration objects to follow the transport's coordinates.
- Gathering state settlement: checks the worker's order together with its connected resource target to pay bonus income only on the state transition tick.

<a id="dat-orders-34"></a>

## Repair Unit (SCV)

orders.dat · 34

- **Does** The SCV keeps close to the target (CUnit+0x5C) and restores its HP while paying the cost. The target must be a damaged Terran mechanical unit
- **Ends** Goes on to the next order when HP is full, the target no longer meets the conditions, or the cost is short. Goes on to Is Building (SCV)(33) for an unfinished building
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

<a id="cunit-1c"></a>

## Next Target Waypoint X

`0x59CCC4` · 2B × 1700 · RW

The X coordinate of the unit's next target waypoint (pixels, 16-bit). It pairs with the adjacent CUnit+0x1E (Y coordinate).

**Behavior**

- Read in the engine's movement and path-following process together with the final move destination (Target Pos, CUnit+0x10/+0x12) and the next movement waypoint (Next Movement Waypoint, CUnit+0x18/+0x1A).
- In Halt movement or custom movement, setting the current position, destination and waypoint fields together reduces unwanted path correction.
- A value written by a trigger takes effect in the movement step of the next frame, and is used for the turn direction calculation and the arrival alignment check when the next movement waypoint (CUnit+0x18) equals the current position.

**Caveats**

- It is a pixel (×1) coordinate, a different unit from Halt X Coordinate (CUnit+0x2C), which is in 256× fixed point.
- Writing this field alone does not make a stopped unit move at once. It is handled together with the destination, Halt and movement state.
- Buildings and doodad units with a top speed of 0 are left out of movement processing, so a value written to this field is not used for movement.

**Uses**

- Updated together with the position, destination, waypoint and facing direction fields to implement custom movement or position control of air effects.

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

<a id="dat-orders-163"></a>

## Return To Base (Computer)

orders.dat · 163

- **Does** The AI unit returns to the target position (CUnit+0x58). A Medic runs the Idle (Medic)(175) handling first
- **Ends** On arrival, records the current position as the AI guard spot and goes on to Guard (Normal)(2). Goes on to Script (Computer)(156) if its AI record is not a guard record
- **Runs** every 9 frames

<a id="cunit-ec"></a>

## Unit beingBuilt

`0x59CD94` · 4B × 1700 · RW

Holds the CUnit pointer of the target unit a building or worker is currently producing or constructing. It is 0 when nothing is in progress.

**Behavior**

- Separate from the build queue (+0x98–+0xA0), it keeps a reference to the unit actually being produced or constructed now.
- Even if the queue entries are cleared, if a unit whose production has already started remains in this field, the building is still treated as producing and its buttons can be blocked.

**Caveats**

- When building production cancel or input token cleanup, clearing only Build Queue (+0x98) leaves this pointer, which can block the building's command card, so the in-production state is checked and handled too.
- Borrowing this pointer field to store user state conflicts with the engine's production and construction handling, so user data is kept in a separate array.

**Uses**

- Makes a custom production cancel that checks whether a selected player-owned building is currently producing, then clears both the queue and the production state.
- Excludes buildings with an empty queue and no in-production reference first, to cut the search cost of production watch loops.

<a id="eud-660428"></a>

## Units.dat - Build Time

`0x660428` · 2B × 228 · RW

<a id="eud-6646c8"></a>

## Units.dat - Supply Provided

`0x6646C8` · 1B × 228 · RW

The supply a unit or building provides. It uses a doubled unit where a displayed 0.5 equals a raw value of 1.

**Behavior**

- Per-race supply provided and maximum supply are kept in different runtime arrays, and the factor of 2 between displayed and raw values applies.

**Caveats**

- Editing the supply notice text in the status panel through the TBL to reuse it as a description line does not change the real supply values.

**Uses**

- Adjust it together with the per-race, per-type and per-player supply tables to build map-specific production limit rules.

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

<a id="cunit-a4"></a>

## Build Queue Slot

`0x59CD4C` · 1B × 1700 · RW

Holds the index (0–4) of the slot being processed among the 5 build queue slots (+0x98–+0xA0).

**Behavior**

- Build Queue (+0x98–+0xA0) works as a circular slot structure, and this field points to the active queue slot currently at the front.

**Caveats**

- If a dead slot with 0 HP (+0x08) still holds an old +0xA4 value, key-detection units based on the build queue can stop responding, so it is reset to 0 when needed.
- Uniqueness Identifier (+0xA5), Secondary Order ID (+0xA6) and Building Overlay State (+0xA7) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- In key input systems based on the build queue, resets the leftover +0xA4 value of dead slots with 0 HP to 0 to keep input detection from freezing.

<a id="cunit-64"></a>

## Unit Type

`0x59CD0C` · 2B × 1700 · RW

Stores the type ID (0–227) of the unit instance. It is used as the index into the Units.dat tables and is read directly for the type check of the selection status panel · attacks · abilities · the Bring condition. The Command condition reads the unit count table, not this field.

**Behavior**

- Valid unit types are 0–227. When a new unit is created, the whole CUnit struct is initialized, so values written to an empty slot in advance are overwritten at creation.
- Types with a subunit (turret), such as the Siege Tank, use 2 empty CUnit slots at creation, and the parent unit and turret reference each other. Creation fails if only 1 empty slot is left.
- When the type changes, the name, rank, wireframe and max HP in the single-selection status panel follow the new type's Units.dat, but the raw current HP and Button Set are separate fields and do not change automatically.
- When the type changes while keeping the existing slot, as in Zerg morphing or Archon merging, the original type ID stays for a while during the process, so the order state or build queue is checked as well.
- Unit name and rank string IDs are Units.dat values per Unit Type, not per unit, so showing different names for several units of the same type needs a local display branch on selection change.
- The single-selection status panel is drawn by calling the callback of the per-type record. At map loading, some doodad types and the start location (214) take owner and filter branches different from normal placement.
- When the type changes in the same slot, the multi-selection icon is redrawn in the next frame, but the portrait changes late, waiting until the portrait clip now playing ends.
- A slot where Siege Tank creation failed because only 1 free slot was left goes back to the free list in the next frame with type 5 still in it.

**Caveats**

- Writing a code unit number of 228 or higher, by transformation or similar, crashes the game. CreateUnit does not support 228 or higher either, so only 0–227 is used.
- Even when creation fails from lack of placement space or subunit slots, the free list pointer advances in the same frame, and that slot can be left with Unit Type and HP set and Sprite at 0. The type value alone does not show whether creation succeeded.
- When the selection is cleared, the selection array pointer becomes 0, so the selected unit's Unit Type is read after checking the pointer.
- When CUnit fields are copied wholesale to another unit, overwriting the engine linked list pointers too (Previous Unit, Next Unit, etc.) corrupts the lists.
- Temporarily changing Unit Type and changing it back to pick only certain units as targets of a standard action has side effects on count tables, the UI and processing that cuts in between, so coordinate comparison or handle-based checks are used.
- A unit that uses an effect image as a still decoration can lead to a crash if it is not removed before the effect animation ends.
- Writing to this field directly does not change the unit count table, so the result of the Command condition stays the same. The unit count table is updated only on creation · morph · transfer · removal.
- MoveUnit · Order run while the unit is switched to a temporary type are processed with that temporary type's units.dat size · flags · order permission rules, so their results remain even after the type is switched back.
- Creating a Map Revealer (type 101) at a spot where it cannot be placed makes the failure cleanup try to unlink it from a different list, so when it was the head · tail of the hidden list, the list is corrupted and a duplicate death occurs.

**Uses**

- Per-type rule branching and managed set registration: registers only the needed types in a managed set at creation to handle HP regeneration, shield regeneration, cooldowns, Stim, cloaking, Lockdown limits and the like per type.
- Detecting morph and merge transitions: tracks units whose type changes without new creation, such as Larvae, Eggs and Archons, with a dedicated pool or queue to handle morph completion events.
- Local info and input for the selected unit: reads the Unit Type and owner of the locally selected unit to implement status panel text, per-unit nicknames, diagnostic info and tile/piece selection input.
- Units.dat-linked calculations: looks up collision bounds, elevation, max HP, kill score and the like by Unit Type for marker location placement and combat calculations.

<a id="eud-663888"></a>

## Units.dat - Mineral Cost

`0x663888` · 2B × 228 · RW

The mineral cost spent to produce a unit or build a building.

**Caveats**

- Changing the DAT mineral cost does not change TBL text written as a fixed value, such as button tooltips, unless that text is edited separately.

<a id="eud-65fd00"></a>

## Units.dat - Gas Cost

`0x65FD00` · 2B × 228 · RW

<a id="eud-663ce8"></a>

## Units.dat - Supply Used

`0x663CE8` · 1B × 228 · RW

The supply one unit takes up. It uses a doubled unit where a displayed 0.5 equals a raw value of 1.

**Caveats**

- Editing the supply notice text in the status panel through the TBL does not change the real supply used.

**Uses**

- Adjust it together with the per-race, per-type and per-player supply tables to build map-specific production limit rules.

<a id="eud-660a70"></a>

## Units.dat - Dat Requirement Offset

`0x660A70` · 2B × 228 · RW

The start offset in the requirements table (Unit Reqs data) checked when a unit is produced or built.

**Behavior**

- This value is read directly at every production check, so changing it to another valid requirement position makes that requirement apply from the next check, and the check fails if it is 0.
- It starts as 0xFFFF and the first check fills the whole table, so a value written before that is overwritten.

<a id="eud-6637a0"></a>

## Units.dat - Group Flags

`0x6637A0` · 1B × 228 · RW

Bit flags that set the unit type's race and whether it belongs to the standard trigger unit groups (Men·Buildings·Factories).

**Behavior**

- It holds the bits that decide the Men·Buildings·Factories group conditions and action targets of standard triggers.

**Caveats**

- Changing the group flags can change the Men·Buildings·Factories group counts and action targets of existing triggers too.
- For the building group, the owned count and the completed count differ, so changing the compared type can change the count even under the same condition.

**Uses**

- Give a specific group bit to a map-specific set of units to control them all at once with standard trigger group actions.

<a id="cunit-a5"></a>

## Uniqueness Identifier

`0x59CD4D` · 1B × 1700 · RW

A cyclic generation identifier updated each time the same CUnit slot is reassigned to a new unit. Combined with the slot number, it is used for handle checks that tell the old unit from a new unit reusing the slot, and for control group tags.

**Behavior**

- Each time a unit is newly allocated, it goes up by 1 from the previous value and wraps with a 31 (0x1F) mask (it returns to the same value every 32 allocations).
- When CreateUnit runs, this value is updated along with the free list head, the used count, the per-owner lists and the sprite and image pools, and the new unit struct is initialized.
- The unit tag of a normal control group combines the slot number plus 1 with the unique identifier bits to tell apart different generations of units in the same slot.
- The switch to the death order (Die) happens at a different time from sprite release and reclamation to the free list, and a normally removed slot is not reused within the same frame.
- A control group tag is slot index + 1 ORed with CUnit+0xA5 shifted left by 11 bits (13 bits when the unit limit is over 1700), so when the slot is reused the upper bits change along with this value.
- Zerg morphs (including building morphs), the leading unit of an Archon · Dark Archon merge, Siege Mode transitions and burrow · unburrow keep the existing slot and this value as they are.
- The second Zergling · Scourge of a pair gets a new slot and a new value, the merge partner and the Drone that built an Extractor are removed, and the Extractor takes over the slot and value of the Vespene Geyser.
- A unit removed by a trigger RemoveUnit gets CUnit+0x4D set to 0 (Die) in that frame, the unit count drops in the next frame, and the empty slot is reused as early as two frames later.
- A new unit is inserted right after the head of the active list, so when there is at least 1 existing unit, the new unit sits after the existing first entry.

**Caveats**

- Changing this field at will makes control groups and selection references fall out of step with the current unit, which can break control group recall and selection persistence.
- Even if a free slot candidate is read right before creation, the slot can change or stay unused if creation fails or another creation intervenes, so the real unit's validity and generation identifier are checked after creation.
- When running per-slot user data arrays, failing to reset and clean them up at creation and death transitions leaves the old state on the next-generation unit reassigned to the same slot.
- The value wraps every 32 allocations, so for slots that are reused often, it is checked together with other survival indicators such as the death order (Die) or sprite validity.
- When counting new units by walking the lists, CreateUnit units show up only in the active list, produced units show up once each in the hidden list and the active list, and Scanner Sweep · Map Revealer are in neither.
- RemoveUnitAt removes the given number of matching units in the location in spatial search order, so among overlapping units of the same type an unintended newer one can be removed first.

**Uses**

- Uses a handle combining the slot number and generation identifier to tell the survival of heroes, skill targets and summons apart from slot reuse, and to handle death events only once per unit.
- Manages a cache keyed on selection changes and the generation identifier to look up per-unit extra state without linearly scanning the whole selection array or board every frame.
- Restores control groups broken by ownership round-trips and the like from per-player hotkey state, or assigns just-created menu or vehicle units to a control group hotkey at once.
- Bundles birth, morph, merge and death transitions into a shared tracking routine to register and clean up only the needed unit types in separate managed sets.

<a id="cunit-a6"></a>

## Secondary Order ID

`0x59CD4E` · 1B × 1700 · RW

The ID of the secondary order that runs alongside the main order (Main Order ID). It controls independent background behaviors such as cloaking, nearby cloaking fields, building work effects and production helpers.

**Behavior**

- The secondary order handler runs every frame separately from the main order; its progress step is managed by Secondary Order State (+0xE2) and its timer by Secondary Order Timer (+0x91).
- The nearby cloaking secondary order (131) raises the cloak source count (+0x96) of candidates that meet the same-owner and distance conditions and passes them to the common cloak transition path.
- The cloaking state controlled by the secondary order, the image's actual draw mode and whether energy drains are managed in separate fields.
- Secondary order 68 checks the main order (66) of the target unit (+0x5C), not its own main order, as the condition to continue; when the condition breaks, it clears the target reference and moves to the next state.
- On entering cloak, regardless of unit type, only the images with images.dat Draw If Cloaked 0 in the parent unit and turret subunit sprites are hidden, and the other overlays stay.
- Burrow additionally hides the resource-carry overlays (images 392–404) and power-ups (images 958–959) regardless of their Draw If Cloaked value.
- Secondary order 68 requests iscript animation 19 on the first pass when there is a target, and if the target's main order is not 66, it clears the target reference on the next pass and returns to the original graphic with animation 20 on the third pass.

**Caveats**

- Some secondary orders do not work, or cause side effects such as unintended instant death, when preconditions such as the target unit's weapon settings or target pointer are not met.
- Even with the cloaking secondary order, whether clicking, dragging and control group assignment are blocked depends on the image draw settings and shared vision.
- Even if a tech button shows in a button set, the current engine may not actually cast that order for the unit.
- Sharing vision with the owner of a cloaked unit allows selecting that unit by click · drag without a detector, and turning the sharing off (with no detection · Parasite) blocks both.

**Uses**

- Combines the cloaking secondary order with energy-subtracting triggers to give custom cloaked units or Arbiter-style area cloaking effects.
- Uses a building secondary order together with Secondary Order State (+0xE2) to set off a specific work effect.
