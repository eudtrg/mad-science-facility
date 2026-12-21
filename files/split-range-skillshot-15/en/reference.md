# SCR UMS Reference

<a id="eud-656380"></a>

## Techdata.dat - Energy Cost

`0x656380` · 2B × 44 · RW

A Techdata.dat array that stores the energy that tech numbers 0–43 use when cast.

**Behavior**

- At map load, from the original TECS (216B) or expansion TECx (396B) section, only entries whose default-use flag is 0 are assigned to this array as is, at their original width. A nonzero default flag in a later duplicate section does not undo an earlier user value.

**Caveats**

- TECS (216B) and TECx (396B) are serialization formats that differ in size and in the range of techs they include (original vs expansion). The loader fails if the length does not match.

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

<a id="dat-orders-115"></a>

## Use Ability  (Lockdown)

orders.dat · 115

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already disabled
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-119"></a>

## Use Ability (Dark Swarm)

orders.dat · 119

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-120"></a>

## Use Ability (Parasite)

orders.dat · 120

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target already has Parasite on it
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-121"></a>

## Use Ability (Spawn Broodling)

orders.dat · 121

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-122"></a>

## Use Ability (EMP Shockwave)

orders.dat · 122

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units cast only when the target's energy or shields are 100 or more
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-142"></a>

## Use Ability (Psionic Storm)

orders.dat · 142

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-143"></a>

## Use Ability (Irradiate)

orders.dat · 143

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already under Irradiate
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-144"></a>

## Use Ability (Plague)

orders.dat · 144

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already under Plague
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-145"></a>

## Use Ability (Consume)

orders.dat · 145

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-146"></a>

## Use Ability (Ensnare)

orders.dat · 146

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already under Ensnare
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-147"></a>

## Use Ability (Stasis Field)

orders.dat · 147

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, spends energy and starts the animation. AI units give up if the target is already disabled
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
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

<a id="eud-665400"></a>

## Orders.dat - Obscured Order

`0x665400` · 1B × 189 · RW

<a id="eud-664b00"></a>

## Orders.dat - Use Weapon Targeting

`0x664B00` · 1B × 189 · RW

<a id="eud-665700"></a>

## Orders.dat - Can Be Queued

`0x665700` · 1B × 189 · RW

<a id="eud-664e00"></a>

## Orders.dat - Energy Technology

`0x664E00` · 1B × 189 · RW

<a id="eud-665580"></a>

## Orders.dat - Dat Requirement Offset

`0x665580` · 2B × 189 · RW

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

<a id="eud-664ec0"></a>

## Orders.dat - Highlight Button

`0x664EC0` · 2B × 189 · RW

<a id="cunit-84"></a>

## Order Queue Count

`0x59CD2C` · 1B × 1700 · RW

<a id="eud-665880"></a>

## Orders.dat - Targeting

`0x665880` · 1B × 189 · RW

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

<a id="eud-656a18"></a>

## Weapons.dat - Minimum Range

`0x656A18` · 4B × 130 · RW

A value that sets the close-range dead zone (minimum range) where the weapon cannot fire.

**Behavior**

- It measures and compares not the center distance but the approximate distance between the edges of the two units' collision boxes (0 if they overlap), and on diagonals it measures shorter than the real distance.
- Range upgrades are not added to the minimum range.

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

<a id="cunit-12"></a>

## Target Pos Y

`0x59CCBA` · 2B × 1700 · RW

The Y coordinate of the unit's current move destination (pixels, 16-bit). With the preceding CUnit+0x10 (X coordinate), it forms the high 16 bits of the 32-bit move destination coordinate pair.

**Behavior**

- Movement states 2 and 8 return at once in the selected-move handling. In states 4 and 5, a branch clears the Accelerating (0x02) bit of Movement Flags when the move destination X and Y become equal to the current coordinates (CUnit+0x28/+0x2A).

**Caveats**

- It is a pixel (×1) coordinate, a different unit from Halt Y Coordinate (CUnit+0x30), which is in 256× fixed point.
- When the destination pair is read or written as a 32-bit DWORD at CUnit+0x10, the high 16 bits are the Y coordinate.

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

<a id="cunit-1a"></a>

## Next Movement Waypoint Y

`0x59CCC2` · 2B × 1700 · RW

<a id="cunit-28"></a>

## Position X

`0x59CCD0` · 2B × 1700 · RW

The current map X coordinate of the unit's center (pixels, unsigned 16-bit). It is the low 16 bits of the 32-bit position pair formed with the adjacent CUnit+0x2A (Y coordinate).

**Behavior**

- This is the unit's real game position and the reference point for screen display. Writing directly to the CSprite logical position does not move it on screen; the position takes effect through the engine movement path tied to the CUnit coordinates.
- Collision and area searches (Bring, etc.) are computed from this center point and the Units.dat collision box (LTRB), and the collision box does not rotate with the unit's direction.
- When MoveUnit fails to find space for placement, it restores the previous coordinates (the remaining count to process goes down by 1). Running CreateUnit at the same position in the same frame as RemoveUnit or KillUnit can push the new unit aside because the old collision remains; it is placed normally on the next frame.
- Moving a parent unit such as a Bunker or transport with MoveUnit leaves the coordinates and firing origin of the units loaded inside at the starting point. Hangar children move to the parent's coordinates when they launch.
- Subunits (turrets) follow their linked parent unit, but whether they are drawn depends on both the parent unit's visibility and the fog of war state at the turret's position.
- Normal walking requests the Walking (11) and WalkingToIdle (12) animations at departure and arrival. In movement states 4 and 5, a branch clears the Accelerating (0x02) bit of Movement Flags when the current coordinates become equal to the destination.
- Vision is repainted only in the frame a unit crosses a 32-pixel tile boundary or on a vision update, so moving within the same tile or only writing the units.dat sight range does not take effect right away.
- Extending the target's collision box by Δ on one side also increases the center distance of the first head-on attack by exactly Δ.
- When moving a building with MoveUnit fails the tile check or the unit overlap check, the coordinates · sprite · addon · Nydus Canal link are not touched at all.

**Caveats**

- Overwriting this field with pixel coordinates alone does not update the sprite position, the area search cache (Unit Finder) or collision placement. Moving a unit uses an engine movement path such as MoveUnit or Halt X/Y (CUnit+0x2C/+0x30).
- When reading X and Y at once as a 32-bit position pair, split the low 16 bits (X) from the high 16 bits (Y), and treat movement deltas as signed differences.
- Bring and area searches test whether the edge of the collision box touches the boundary, not the center point, so the result at a boundary can differ from comparing center coordinates directly. Units with an asymmetric collision box trigger at different rates depending on direction.
- Right after a unit is created or removed, the area cache (Unit Finder) and the total count table can be updated at different times.
- When several units overlap at the same spot, RemoveUnitAt · KillUnitAt remove units in the location regardless of their lifetime, so to remove only a specific unit, change that CUnit's order (CUnit+0x4D) to Die (0).
- When the location width is at least the largest unit width, the case where a unit's left edge touches the location's right edge is left out of Bring, and when the location height is at least the largest unit height, the case where the top edge touches the bottom edge is left out.
- A changed units.dat collision box is used at once for unit-to-unit collision · placement · range checks, but area search (Bring · drag selection) keeps using the old size until the unit is registered in the search lists again.

**Uses**

- Compares a unit's X and Y coordinates directly with the four edges of a location for cheap area tests instead of Bring, or picks the nearest target by squared distance after a per-axis absolute-value filter.
- Copies a unit's coordinates to a 1×1 point location (left/right = X, top/bottom = Y) to use as the reference point for CreateUnit, scans, HP bar dots, damage number displays and spectator camera tracking.
- Computes distances and target points from two units' coordinates or a mouse or angle vector to implement bullet patterns, range guides, splitting projectiles and custom platform movement.
- Moves a dummy unit with MoveUnit, then reads the resulting coordinates to work back the movement allowed by terrain collision on each of the X and Y axes.
- For consecutive region calculations on the same unit within the same frame, reads the coordinates once and reuses them, and compares with the previous frame's coordinates to judge movement and arrival.

<a id="cunit-2a"></a>

## Position Y

`0x59CCD2` · 2B × 1700 · RW

The current map Y coordinate of the unit's center (pixels, unsigned 16-bit). It is the high 16 bits of the 32-bit position pair formed with the preceding CUnit+0x28 (X coordinate).

**Behavior**

- With CUnit+0x28 (X coordinate), it forms the pixel coordinates of the unit's center. The top of the map is 0, and values grow downward.
- In multiplayer, unit coordinates are synchronized game state that every participant must keep identical.

**Caveats**

- Overwriting the value directly does not update the sprite position, area search cache or collision placement automatically. Moving a unit uses MoveUnit or the Halt X/Y path.
- When the position pair is read as a 32-bit DWORD at CUnit+0x28, the high 16 bits are the Y coordinate.
- A building that straddles the top edge of the map because its center Y is smaller than half its height reads one row outside the tile array in the fog afterimage update.

<a id="cunit-14"></a>

## Target Unit

`0x59CCBC` · 4B × 1700 · RW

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

<a id="cunit-74"></a>

## Order Queue Head

`0x59CD1C` · 4B × 1700 · N/A

An internal pointer to the first node of the linked list of orders (COrder) queued for the unit. EUD access to it is blocked, so it cannot be read or written directly.

**Behavior**

- Used inside the engine to manage the queue of follow-up orders such as Shift queuing, and tied to the check of the global COrder pool's usage threshold of about 90% (1,800 of the default 2,000 entries, 3,600 of the extended 4,000).
- When COrder pool usage goes above about 90%, every queued order except order 0 (Die) · 151 is rejected, and players' Shift-queued orders are all blocked with an error message.

**Caveats**

- The access handler returns failure, so triggers cannot read or write it. If the number of queued orders is needed, see Order Queue Count (CUnit+0x84).

<a id="buttons-sets-summary"></a>

## Button Set Records (98 sets)

`0x515BE8` · 20B × 554 · RW*

> Only the 127 allowed button functions can be assigned (+0x04/+0x08 · an unregistered value empties the button set)

An array of 20-byte command card button records referenced by the built-in button sets (250 rows, 12-byte header per row). One record groups the position, icon, condition, action and tooltip fields.

**Behavior**

- The 250 built-in button set headers reference 554 unique button records at a 20-byte stride, 896 times in total.
- Command card display slot numbers start at 1, but button record array indexes count from 0, skipping empty slots.
- The button validity callback checks the low byte of the button argument and context such as the local player. If it returns 0, the next candidate record is tried.
- The pointer of the chosen button record is copied to a display object and the UI uses that displayed copy, so the original record array and the copy currently on screen are different things.
- [Position +0x00] A 2-byte field inside the 20-byte button record that sets the display slot position on the command card (3×3 grid).
- Command card display slots use 1-based numbers starting at 1, but button record array indexes count from 0, skipping empty slots.
- When the button validity callback checks the low byte of the button argument and context such as the local player and returns 0, the next candidate record is tried, so several candidates can sit in the same slot.
- The first field of the 20-byte button record referenced by the built-in button sets (250 rows × 12B).
- [Icon +0x02] A 2-byte field inside the 20-byte button record that sets the icon frame number drawn on the command card.
- It sits right after the position field in the 20-byte button record array referenced by the built-in button sets (250 rows × 12B).
- Display slots are 1-based, but button record indexes count from 0, skipping empty slots.
- Changing the icon frame changes only what the command card shows. It is separate from the real production, order and energy logic.
- [Tooltip +0x10] A 2-byte field inside the 20-byte button record that sets the tooltip text (a stat_txt.tbl string index) of a command card button.
- It is part of each entry of the 20-byte button record array referenced by the built-in button sets (250 rows × 12B).
- The command card's tooltip text, DAT costs (Units.dat and others) and internal action functions are managed through separate paths.
- stat_txt.tbl text and map strings (STR/STRx) differ in display path, reserved length and encoding.
- [Tooltip Aux +0x12] A 2-byte auxiliary argument field inside the 20-byte button record that is passed to the condition check callback and the tooltip display.
- The button validity callback uses the low byte of this button argument and context such as the local player. If it returns 0, the next candidate record is tried.
- Some display candidate branches change a 2-byte (WORD) field in the record, but it is not a fixed state value of every normal button.
- Tech buttons that pick a target return to the default card after execution · cancel, while buttons that send a command right away without a target, such as upgrades, keep the current page.
- Tooltip text is read from the built-in string resource by the button record's string number when the command card refreshes or on mouse hover, and overwriting stat_txt.tbl Pointer Alias (0x6D5A30) does not carry over to it.

**Caveats**

- Even if swapping button records shows a button and cost on the command card, the unit may not be able to actually carry out that order, tech or morph.
- What button set and requirement edits can control is separate from engine-internal execution logic such as loading, shields and special orders.
- Reusing an existing command card as a submenu page can make it return to the default card on its own after a tech is cast.
- The serialized record bytes alone do not tell what each internal field means. Editing display fields is different from changing internal action function pointers.
- Even if placing a button position shows an icon and cost on the card, the unit may not be able to actually carry out that order or morph.
- The local command card's row layout and icons can differ per client and are separate from shared order behavior.
- The local command card's icons and row layout can differ per client and are separate from shared order execution rules.
- stat_txt.tbl text and map strings are stored and used along different paths, so each has its own reserved length and encoding.
- The local command card's icons, tooltips and row layout can differ per client. Changing only the tooltip does not change shared order behavior or the real resource or energy spending.
- The meaning of this auxiliary argument (unit, tech, upgrade or order number and so on) depends on the callback linked to each button.

**Uses**

- Swap the position, icon and tooltip display fields of standard button records to build map-specific command panels, skill selection panels and intermediate option pages.
- Place dedicated production buttons and read the build queue record or order bytes as map input instead of real production (tell apart the differences on cancel and multi-selection).
- Disable the normal buttons of display-only objects (for example, mounts), or store per player only a few command card object references to cut down full scans.
- Place back buttons and tech buttons in the wanted command card slots on map-specific command panels or intermediate option screens.
- Swap the icons and tooltips of standard button slots to match tech choices and stat combinations, building map-specific command panels and skill cards.
- Show selection candidates with the icons of existing production buttons, and do the real handling by reading the build queue record and turning it into the wanted building or effect.
- Swap the icons and tooltips of standard button slots to match tech choices or stat combinations, showing a map-specific command panel and tech descriptions (mana, cooldown and so on).
- On a selection change, assemble the buff and armor display text only once, or write only active buffs to the status panel string.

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

<a id="eud-656670"></a>

## Weapons.dat - Behavior

`0x656670` · 1B × 130 · RW

A behavior class value that sets how the weapon's projectile flies, homes in and hits.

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

<a id="eud-656888"></a>

## Weapons.dat - Splash Inner Radius

`0x656888` · 2B × 130 · RW

Inner splash radius (100% damage zone) of an area-attack weapon.

<a id="eud-657998"></a>

## Weapons.dat - Target Flags

`0x657998` · 2B × 130 · RW

A bit mask that sets which targets a weapon or weapon-based spell can attack or cast on.

**Behavior**

- Combines bits for air, ground and terrain with bits such as mechanical, organic and non-building to limit valid targets.
- The bits are 0x01 air, 0x02 ground, 0x04 mechanical, 0x08 organic, 0x10 non-building, 0x20 non-robotic, 0x40 terrain, 0x80 organic or mechanical, 0x100 own, and 0x200 and above are not checked.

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
