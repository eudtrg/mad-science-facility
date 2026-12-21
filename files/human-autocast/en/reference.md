# SCR UMS Reference

<a id="dat-orders-160"></a>

## Guard (Computer)

orders.dat · 160

- **Does** Guard for AI units. Runs AI target handling each time the order timer (CUnit+0x54) reaches 0, and sends the unit back if it is away from the guard spot the AI set
- **Ends** Goes on to Script (Computer)(156) if it is at the guard spot or its AI record is not a guard record. If away from the spot, queues Return To Base (Computer)(163) and goes on to the next order (a Siege Tank in Siege Mode queues Tank Mode(99) first)
- **Runs** every 9 frames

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

<a id="dat-orders-156"></a>

## Script (Computer)

orders.dat · 156

- **Does** AI idle for computer units. Each time the order timer (CUnit+0x54) reaches 0, picks what to do by the AI record. A damaged Terran mechanical unit uses Follow(49) to go to a unit it found
- **Ends** If it has no AI, goes on to the units.dat Computer Init Action. A Medic goes on to Idle (Medic)(175) in some cases. Otherwise leaves it to AI handling and stays
- **Runs** every 9 frames

<a id="cunit-134"></a>

## AI Data

`0x59CDDC` · 4B × 1700 · N/A

A pointer to the internal AI data struct linked to a computer unit. It affects the unit's guard (Guard) return, transport loading and hit reaction branches.

**Behavior**

- Guard AI records use a shared pool limit, and existing AI records can be reused or relinked when a unit is placed at the same position or changes owner.
- When an AI pool slot is reused, the previous state is not fully reset, and a computer unit that gets no AI pointer because the pool limit was reached can stop AI behavior such as target acquisition.
- The transport load order (94) takes different branches depending on whether the target to board has an AI pointer, and whether there is an AI also affects recording the automatic target candidate (+0x7C) on a hit reaction.

**Caveats**

- It cannot be read or written directly from EUD, so AI state is controlled indirectly with trigger AI scripts, ownership and orders.
- Creating many computer units cumulatively can exhaust the shared guard AI pool so that later computer units' AI does not work, and record reuse from creation at the same position affects when it runs out.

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

<a id="cunit-54"></a>

## Main Order Timer

`0x59CCFC` · 1B × 1700 · RW

A countdown timer that counts the periodic check and wait interval inside the current main order. Each update cycle it goes down by 1 while positive, and at 0 the order's periodic action runs again.

**Behavior**

- While positive, it goes down by 1 whenever the unit update function is called, together with the ground and air weapon cooldowns and the spell cooldown. Units in the hidden list (loaded in a transport, etc.) also count down the same way when they reach that decrement function.
- Periodic orders such as AI patrol evaluate the state of their assigned region on the check where this timer is 0, then refill it with a set value (for example, 15).
- Units inside a transport also go through the per-frame decrement, so this field drops by 1 every frame just as for ordinary units.

**Caveats**

- A field separate from Order Queue Timer (CUnit+0x85), which is for order rechecks and target searches. The ground, air and spell cooldowns follow in the same 4-byte word, so 4-byte writes use a mask.

**Uses**

- Per-unit period and wait updates: updates the period value together with the attack cooldown setting when the unit type or upgrade level changes.

<a id="cunit-85"></a>

## Order Queue Timer

`0x59CD2D` · 1B × 1700 · RW

A countdown timer that controls the target search and condition recheck period of the current order. When it reaches 0, the engine evaluates the attack target, range and direction conditions again.

**Behavior**

- It goes down during the unit movement, state and order processing step of the frame update, and at 0 the target search or the recheck of spell conditions runs.
- When the target goes beyond the weapon attack angle limit, this value becomes 0 and the check runs again on the next frame.
- Writing 0 to this timer can trigger a target search immediately on the next frame and update Order Target Unit.
- Every 150 frames this value is scattered again to 0–7 for all active units, so even units under the same conditions recheck on different frames.
- In the frame a spell is cast, this value is refilled to 8, and a random number from -1 to +2 is added to the spell cooldown (CUnit+0x57).

**Caveats**

- When a spell or move order is issued directly while this timer remains, there can be a response delay of up to about 9 frames.
- Even if setting the timer to 0 brings reevaluation forward, firing or casting does not happen at once unless the turning time, range and script conditions are met.

**Uses**

- Shortening order response delay and immediate target search: when giving move, attack or spell orders through EUD, resets Order Queue Timer to 0 together so the unit responds on the next frame.
- Appearance re-creation helper: sets the timer to 0 together with the tileset-based image update order for turrets, Vespene Geysers and the like so reevaluation runs at once.

<a id="cunit-92"></a>

## AI Action Flag

`0x59CD3A` · 1B × 1700 · RW

<a id="cunit-a2"></a>

## Energy

`0x59CD4A` · 2B × 1700 · RW

The raw value of the unit's current energy (mana), stored in units of 256 times the displayed value. The high byte (+0xA3) is the integer part of the energy shown in the status panel.

**Behavior**

- The default status panel update path compares the energy high byte, together with HP and shields, with the previously displayed value to decide whether to refresh the UI.
- Whether energy drains automatically while cloaked depends on the CloakingForFree bit of Status Flags (+0xDC).
- In the standard ModifyUnitEnergy trigger action, a quantity of 0 does not mean 0 units; it is read as the per-function target budget and applies to many units in range.
- When energy is short, the spell is canceled at once without spending energy, and when the checks pass, energy is spent first before the cast animation plays.
- Even when the action's count byte is written to 0 through EUD during the game, it is read on every run, so it applies to all targets in the location just like a 0 placed in the map.

**Caveats**

- Since it is in 256× fixed point, multiply by 256 or handle the high byte separately when calculating in display values, and subtracting directly without checking the floor can underflow below 0.
- It shares a DWORD with the last build queue slot (+0xA0), so DWORD writes need mask operations.
- Energy can be spent first even when a spellcasting order fails to create its projectile.
- If the cast iscript has no projectile creation and no signal 0x02, the unit stops in spell state 2 with only the energy spent, and giving a move order with a trigger Order action frees it.

**Uses**

- In custom skills based on build queue tokens or spell orders, checks remaining mana and cooldown before casting and subtracts the casting cost directly.
- In a cloaked state with no automatic energy drain, subtracts energy periodically and turns cloaking off before it hits bottom.
- Normalizes HP, shields and energy into bar dot counts to build a custom status display.
- Combines a managed set with a periodic check outside the loop instead of traversing all units, to cut the cost of custom mana regeneration.

<a id="dat-orders-142"></a>

## Use Ability (Psionic Storm)

orders.dat · 142

- **Does** Casts with the orders.dat weapon · tech on the target (CUnit+0x5C) or the target position. Moves closer when out of range, and when in range, stops, turns to face it, spends energy and starts the animation in the orders.dat Animation column
- **Ends** Goes on to the next order when the cast animation ends. Goes on to the next order right away if the target is invalid (error message), energy is short, or it cannot get closer
- **Runs** every 9 frames

<a id="dat-orders-113"></a>

## Use Ability (Yamato Gun)

orders.dat · 113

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

<a id="game-dd34"></a>

## SC Technologies Available (0-23)

`0x58CE24` · 288B · RW

A table that stores, one byte each, whether each of the 12 players can research (has available) each original tech (ID 0–23, 24 techs).

**Behavior**

- At map load it is initialized from the classic tech chunk (PTEC, 12×24 entries) or the expansion chunk (PTEx, 12×44 entries): a nonzero flag applies the shared value and 0 applies the per-player value.
- For the same player and tech index, research availability (this table) and research completion (SC Technologies Researched) are kept in separate tables.

**Caveats**

- Availability of the Brood War expansion techs (ID 24–43) is stored in a separate table, so handle both tables when working with all 44 techs.
- The layout of the original chunks in the map file (PTEC 912B, PTEx 1,672B) is separate from the runtime table.

<a id="game-de54"></a>

## SC Technologies Researched (0-23)

`0x58CF44` · 288B · RW

A table that stores, one byte each, whether each of the 12 players has finished researching each original tech (ID 0–23, 24 techs).

**Behavior**

- At map load the availability table and the completion table are each initialized from the classic tech chunk (PTEC, 12×24 entries) or the expansion chunk (PTEx, 12×44 entries): a nonzero flag applies the shared value and 0 applies the per-player value.
- In unit requirements processing, the linked unit type and tech state are evaluated by dedicated predicates that differ from the common interpreter.

**Caveats**

- When working with all 44 techs, also read and write the BW Technologies Researched table, which holds expansion techs 24–43.
- The layout of the original chunks in the map file (PTEC 912B, PTEx 1,672B) is separate from the runtime table.

**Uses**

- Read it together with the expansion tech array (24–43) to save and restore a per-player snapshot of tech state.
- Detect players who have just finished a research, consume the flag and send one notice per target.

<a id="game-ff60"></a>

## BW Technologies Available (24-43)

`0x58F050` · 240B · RW

A table that stores, one byte each, whether each of the 12 players can research (has available) each Brood War expansion tech (ID 24–43, 20 techs).

**Behavior**

- At map load it is initialized from the expansion tech chunk (PTEx, 12×44 entries) with either the shared value or the per-player value.
- For expansion techs 24–43, the availability table and the research completion table are written under different conditions at initialization.
- Map setting values are not normalized to 0 · 1 but stored as raw 1-byte values (0–255), and this availability table is always written whether or not the map is for the expansion.

**Caveats**

- Availability of the original techs (ID 0–23) is stored in a separate table, so handle both tables when working with all 44 techs.
- The tech availability and completion data in the expansion PTEx chunk (1,672B) is input separate from the tech cost settings chunk.

<a id="game-10050"></a>

## BW Technologies Researched (24-43)

`0x58F140` · 240B · RW

A table that stores, one byte each, whether each of the 12 players has finished researching each Brood War expansion tech (ID 24–43, 20 techs).

**Behavior**

- At map load it is initialized from the expansion tech chunk (PTEx, 12×44 entries) with either the shared value or the per-player value.
- For expansion techs 24–43, the availability table and the completion table have different write conditions at initialization. The completion table is written when the expansion mode condition is met.
- Unit production requirements and tech use checks read this research completion value. After changing the research value and requirements, refreshing the display cache makes the button color follow the new state too.

**Caveats**

- When reading all 44 techs or saving and restoring them as a snapshot, handle both the classic tech array (0–23) and this expansion array (24–43).
- If the display cache is not refreshed after changing a research value, the command card button color may not change at once. Whether production actually passes is separate from the button color.
- The research-complete value is checked only when a production command is received, so a unit already in the build queue is still produced even if the value is changed to 0.

**Uses**

- Read it together with the classic tech array (0–23) to save and restore a per-player snapshot of tech state.
- Makes unit production rules or custom button conditions follow whether an expansion tech has been researched.
- Detect players who have just finished a research, consume the flag and send one notice per target.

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

<a id="dat-orders-130"></a>

## Script (Cloak Nearby Units)

orders.dat · 130

- **Does** Sets the secondary order to Cloak Nearby Units (Freezes the casting unit)(131) to cloak nearby units. Does not set it for a Hallucination
- **Ends** Goes on to the next order right away
- **Runs** every frame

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

<a id="dat-orders-175"></a>

## Idle (Medic)

orders.dat · 175

- **Does** Idle for Medics. Goes to a unit to heal when it finds one
- **Ends** Goes on to Use Ability (Heal)(176) when it finds a unit to heal. AI units go on to Script (Computer)(156) or Return To Base (Computer)(163) in some cases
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
