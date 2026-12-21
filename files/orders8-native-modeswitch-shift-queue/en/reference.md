# SCR UMS Reference

<a id="eud-665700"></a>

## Orders.dat - Can Be Queued

`0x665700` · 1B × 189 · RW

<a id="dat-orders-98"></a>

## Siege Mode

orders.dat · 98

- **Does** A Siege Tank (Tank Mode) · Edmund Duke stops, turns its body and turret to a set direction, then changes to the Siege Mode type. The turret gets Nothing 3 (Unused)(24)
- **Ends** Goes on to the next order when the siege animation ends. Goes on to the next order right away if it is not a Tank Mode type
- **Runs** every frame

<a id="dat-orders-99"></a>

## Tank Mode

orders.dat · 99

- **Does** A Siege Tank · Edmund Duke in Siege Mode turns its turret and plays the rising animation, then changes back to the Tank Mode type. The turret gets Nothing 3 (Unused)(24)
- **Ends** Goes on to the next order when the animation ends. Goes on to the next order right away if it is not a Siege Mode type
- **Runs** every frame

<a id="dat-orders-116"></a>

## Burrow

orders.dat · 116

- **Does** Stops in place, turns to a set direction, then plays the burrowing animation. When done, becomes burrowed · cloaked and the secondary order becomes Cloak(109)
- **Ends** Goes on to Idle (Burrowed)(117) when the burrowing animation ends
- **Runs** every 9 frames

<a id="dat-orders-132"></a>

## Place Spider Mine

orders.dat · 132

- **Does** The Vulture goes to the target position (CUnit+0x58) (the target unit's position if there is one), stops on getting within 20 and lays one Spider Mine. Lowers its remaining mine count by 1
- **Ends** Goes on to the next order whether or not it lays the mine. Goes on to the next order right away if it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-142"></a>

## Use Ability (Psionic Storm)

orders.dat · 142

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-141"></a>

## Use Ability (Defensive Matrix)

orders.dat · 141

- **Does** Approaches the target (CUnit+0x5C), spends energy and puts Defensive Matrix (absorbs 250 damage) on it
- **Ends** Goes on to the next order once applied. If there is no target, the target is invalid, or energy is short, shows an error message and goes on to the next order
- **Runs** every 9 frames

<a id="dat-orders-143"></a>

## Use Ability (Irradiate)

orders.dat · 143

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already under Irradiate
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-122"></a>

## Use Ability (EMP Shockwave)

orders.dat · 122

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units cast only when the target's energy or shields are 100 or more
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-147"></a>

## Use Ability (Stasis Field)

orders.dat · 147

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already disabled
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-144"></a>

## Use Ability (Plague)

orders.dat · 144

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already under Plague
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-119"></a>

## Use Ability (Dark Swarm)

orders.dat · 119

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-146"></a>

## Use Ability (Ensnare)

orders.dat · 146

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already under Ensnare
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-113"></a>

## Use Ability (Yamato Gun)

orders.dat · 113

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-115"></a>

## Use Ability  (Lockdown)

orders.dat · 115

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already disabled
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-148"></a>

## Use Ability (Hallucination)

orders.dat · 148

- **Does** Approaches the target (CUnit+0x5C), turns to face it, spends energy and creates two Hallucinations of the target in open spots nearby. The Hallucinations get the secondary order Script (Hallucination)(149) and a set lifetime
- **Ends** Goes on to the next order after creating them. If the target is invalid or energy is short, shows an error message and goes on to the next order
- **Runs** every 9 frames

<a id="dat-orders-137"></a>

## Use Ability (Recall)

orders.dat · 137

- **Does** Spends energy and creates a recall effect at the target position (CUnit+0x58), and after a short delay moves units of the same owner within a radius of 64 of it (excluding buildings · burrowed · invincible · Hallucination · Larva · Egg and so on) to its side
- **Ends** Goes on to the next order once the move is done. If energy is short, shows an error message and goes on to the next order right away
- **Runs** every 9 frames

<a id="dat-orders-180"></a>

## Use Ability (Restoration)

orders.dat · 180

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-181"></a>

## Use Ability (Disruption Web)

orders.dat · 181

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-182"></a>

## Use Ability (Mind Control)

orders.dat · 182

- **Does** Approaches the target (CUnit+0x5C), spends energy and takes the target over for its own owner. The caster's shields drop to 0, and the energy of a Dark Archon that is taken over also drops to 0. If the target is a Hallucination, gives the target Die(0) instead
- **Ends** Goes on to the next order after casting. Goes on to the next order right away if there is no target, the target has the same owner, or energy is short
- **Runs** every 9 frames

<a id="dat-orders-183"></a>

## Dark Archon Meld

orders.dat · 183

- **Does** Two units of the same owner given this order targeting each other move toward each other. On getting within 20, this unit becomes a Dark Archon (50 energy) and the other gets Die(0). Kill counts are combined
- **Ends** Goes on to Completing Archon Summon(106) after merging. If the pair does not match or they cannot get any closer, stops and goes on to the next order
- **Runs** every frame

<a id="dat-orders-184"></a>

## Use Ability (Feedback)

orders.dat · 184

- **Does** Approaches a target with energy (CUnit+0x5C), spends energy, deals damage equal to the target's energy, then sets the target's energy to 0. If the target is a Hallucination, gives the target Die(0) instead
- **Ends** Goes on to the next order after casting. Goes on to the next order right away if there is no target, the target is a unit that cannot have energy, or the target's energy is 0
- **Runs** every 9 frames

<a id="dat-orders-185"></a>

## Use Ability (Optical Flare)

orders.dat · 185

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-186"></a>

## Use Ability (Maelstrom)

orders.dat · 186

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="cunit-84"></a>

## Order Queue Count

`0x59CD2C` · 1B × 1700 · RW

<a id="eud-664ec0"></a>

## Orders.dat - Highlight Button

`0x664EC0` · 2B × 189 · RW

<a id="dat-orders-117"></a>

## Idle (Burrowed)

orders.dat · 117

- **Does** Waits while burrowed. AI units check their surroundings and run AI target handling each time the order timer (CUnit+0x54) reaches 0
- **Ends** A Lurker goes on to the next order right away. A Hydralisk whose queued order is Unit Morph(42) changes to Unburrow(118) and 42 is queued again. Others stay
- **Runs** every 9 frames

<a id="dat-orders-111"></a>

## Unload Unit (Transport)

orders.dat · 111

- **Does** The transport unloads its passengers onto open spots beside it. Mobile transports unload them one at a time at intervals, and landed buildings (Bunker) unload them all at once. Unloaded units get the default idle order
- **Ends** Goes on to the next order when everything is unloaded or there is no spot to unload to (AI transports stay if there is no spot)
- **Runs** every 9 frames

<a id="dat-orders-112"></a>

## Move&Unload Unit (Transport)

orders.dat · 112

- **Does** The transport moves to the target position (CUnit+0x58) (the target unit's position if there is one). AI transports unload before arriving when the conditions are met
- **Ends** Goes on to Unload Unit (Transport)(111) on getting within 16
- **Runs** every 9 frames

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
