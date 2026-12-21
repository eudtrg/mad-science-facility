# SCR UMS Reference

<a id="game-e4c0"></a>

## Player's Force

`0x58D5B0` · 8B · RW

An array storing the force (Force 1–4) number each of Players 1–8 belongs to, 1 byte per player.

**Behavior**

- On map load, the CHK FORC section (up to 20 bytes) is read by first clearing a 20-byte temporary area to 0 and then copying as many bytes as the input length into it. With duplicate FORC sections, each call clears the 20 bytes to 0 again and overwrites them, so the later section's settings take effect.
- Briefing triggers build their common list by checking 27 player and force flags, separately from the in-game player slot list.

**Caveats**

- Standard trigger Force groups depend on the force membership and active state of Players 1–8, so behavior involving P9–P12 or defeated or inactive slots can differ from AllPlayers.
- Force 1–4 targets of standard triggers are chosen by looking at the Force field (+0x0A) of the player struct (0x57EEE0), not this array.

<a id="player-08"></a>

## Player Type

`0x57EEE8` · 1B × 12 · RW

<a id="player-00"></a>

## Human ID

`0x57EEE0` · 4B × 12 · RW

An array of player structs holding the basic info (slot type, race, name and so on) of each of Players 1–12.

**Behavior**

- Whether triggers run depends on the participation state and slot type of Players 1–12. Human and computer slots that are actually playing run triggers, but empty human slots and unused slots do not run triggers.
- Each player takes 36 bytes, laid out as +0x00 Human ID (4B), +0x04 Storm ID (4B), +0x08 type (1B), +0x09 race (1B), +0x0A Force (1B), +0x0B name (25B).
- At game start the P1–P8 type field (+0x08) keeps only 1 · 2 · 3 · 4 · 7 and every other value becomes 0, and on leaving · defeat a computer (1) changes to 11 and a human (2) to 10.

**Caveats**

- P9–P12 slots have different limits from the normal P1–P8 slots; for example, the CreateUnit trigger cannot create units for them.

<a id="player-09"></a>

## Race

`0x57EEE9` · 1B × 12 · RW

<a id="game-3234"></a>

## All Unit Counts Table

`0x582324` · 4B × 2736 · RW

A global table counting, as unsigned 32-bit integers, how many of each unit type each player (12 columns) owns. It includes not only completed units but also units under construction or morphing, and temporary placement failures within the same trigger cycle.

**Behavior**

- Each unit type has 12 player columns of 4-byte counts, and they match the native owned count before and after normal unit creation.
- It is separate from the completed unit count table, which counts only units that finished construction or morphing. The Command condition reads the all-count table or the completed-count table depending on the comparison type.
- A creation that fails placement still advances the next-creation pointer and the unit count for the rest of the same trigger cycle, leaving a type and hit points, and is cleaned up after the triggers. A failed creation for P12 does not change the pointer or the count.
- When a player is defeated and unit ownership passes to neutral (P12), those units drop out of Bring · Order for the old owner, and the counts move accordingly.
- The unit pool is limited to 1,700 slots, and a unit that takes two slots, such as a body plus turret, is not created when fewer than 2 slots are free. A created unit is visible from the next action of the same trigger node, but a freed slot is not reused at once within the same node.
- Bring and Command share a prepared buffer (cache). In a trigger cycle where a Bring on the same location already ran, Create · Give take effect in the next trigger cycle, while RemoveAt · Move invalidate the cache at once (invalidation and the actual recount are separate, and units dying from KillAt are still counted in the first trigger cycle).
- Command · Bring conditions compare the total count with AtMost and the completed count with AtLeast · Exactly.
- Membership in the Men · Buildings · Factories groups is set by the units.dat group flags, not a fixed list, and Hallucinations and subunits are excluded from Command · Bring counts.
- Unit · building transformations such as Siege Mode transitions · Zerg building morphs · Archon merges · egg hatching decrease the old type's count and increase the new type's count in the same frame the type changes.
- In the frame KillUnit · RemoveUnit runs the counts stay the same and the total · completed counts drop in the next frame, while the unit slot comes back 2 frames later for Remove and after the death animation ends for Kill.
- A count raised by a placement failure exists only in the total count table and the completed count table does not go up, and a ground blockage, like an air overlap, lowers the count in the next frame and returns the slot in the frame after that.
- CreateUnit for P9–P11 skips creation, so the next creation pointer and the unit counts do not change.
- The Bring · Command cache is cleared at the start of every trigger cycle, and within one cycle it is shared even between different players' triggers.
- KillUnit · KillUnitAt · RemoveUnit · RemoveUnitAt · MoveLocation · MoveUnit clear this cache even when there are 0 target units, while CreateUnit does not clear it.
- Ranking conditions such as CommandMost · CommandLeast are true for every tied player on a tie, and empty slots · players who left · defeated players are left out of the comparison.

**Caveats**

- The all-unit count table and the completed unit count table count differently for units under construction or morphing and for building groups, so when reading a table directly or changing the Command comparison type, the value depends on which table is used.
- A placement failure within the same trigger cycle raises the count temporarily, and even after RemoveUnit · KillUnit the actual slot reclaim and count decrease can be delayed.
- Repeated Bring on the same location can reuse the earlier cache, and directly reading the normal count table or directly changing location coordinates is not the same as the standard Bring cache invalidation path.
- With a CP outside the normal player range (8 · 12), screen effects do not work, and among the comparison conditions only CommandMostAt is true.
- Neutral (P12) units can be skipped by normal player group removal that does not specify AllPlayers, and the count budget of area removal is shared with its sub-effects.

**Uses**

- Reads the number of held territory buildings and production buildings at intervals to compute per-player mineral and gas income or team rewards.
- Watches the maximum count of production buildings or a unit type with Command or the all-count table, and removes and refunds any excess.
- Combines unit count conditions with a recovery flag to track whether a key hero or home base is alive, and handles a one-time elimination notice and comeback.
- Counts conditions that do not change within a frame, such as location or unit ownership, only once outside the unit loop, or applies binary search to monotonic conditions to cut the number of area queries.
- Checks and consumes the count of production token units to turn them into fusion, shop or recruitment requests.

<a id="game-e544"></a>

## Player Alliances

`0x58D634` · 144B · RW

A table storing one-way alliance status between Players 1–12 as a 12×12 byte matrix. Byte j of row p is player p's alliance status toward player j (0=enemy, 1=ally, 2=allied victory).

**Behavior**

- It is laid out as row (source player 0–11)×12 + column (target player 0–11), with 1 byte of alliance status per slot for 12 slots.
- Setting Allied Victory with the standard SetAllianceStatus trigger, even for a single target, changes every column that was 1 (Ally) in the running player's row to 2 (Allied Victory), and columns that were 0 (Enemy) stay as they are. Setting Enemy changes only the 1 byte of the target column to 0.
- Going through the engine's normal alliance change path rechecks the attack target (CUnit+0x5C) of every unit in that player's unit list and clears to 0 any target that can no longer be attacked because it is now an ally.
- The classic AI shared vision command of a computer slot with no start location gives no vision even while allied.
- Foes picks the active P1–P8 whose value in the CP row is 0, Allies those with 2 and NeutralPlayers those with 1, while NonAlliedVictoryPlayers picks players unless the value is 2 in both directions.
- SetAllianceStatus changes this table as soon as the action runs, so later conditions · actions in the same trigger cycle see the changed value.

**Caveats**

- Writing values directly to the memory table bypasses SetAllianceStatus and the alliance command handler, so follow-up work such as rechecking existing units' attack targets (CUnit+0x5C) or recoloring selection circles does not happen automatically.
- Allied Victory in the standard SetAllianceStatus action changes all ally (1) columns in the row to 2 at once, not a single target, so changing one player alone also changes unintended columns.

**Uses**

- Used to read one-way alliance or enemy status between players directly, or to change only one player pair's relation in the 12×12 matrix.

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

<a id="dat-orders-10"></a>

## Attack Unit (Normal)

orders.dat · 10

- **Does** Attacks the target unit (CUnit+0x5C). Chases it when out of range and starts the attack animation when in range. If the attack was ordered by a human and the target cannot be attacked, moves to the target's position
- **Ends** Goes on to the next order when the target can no longer be attacked or the chase is given up (for a target it cannot attack, Ignore (Normal)(6) is queued first). Computer units may change to Return To Base (Computer)(163)
- **Runs** every 9 frames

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

<a id="eud-655740"></a>

## Upgrades.dat - Mineral Cost Base

`0x655740` · 2B × 61 · RW

An Upgrades.dat array that stores the level 1 base mineral cost of upgrade numbers 0–60.

**Behavior**

- For multi-level upgrades it holds the base mineral cost needed to research level 1. For later levels, the per-level mineral cost (Mineral Cost Factor) is added separately.
- At map load, from the UPGS (598B) section for original maps or the UPGx (794B) section for expansion maps, only entries whose default-use flag is 0 overwrite the six cost and time WORD arrays, including this one.
- The UPGx section stores the 61-byte use flags, then 1 alignment padding byte, then six 61-WORD arrays in order (base/per-level minerals, gas, time).
- With duplicate UPGS·UPGx sections, a nonzero default flag in a later section does not return a user cost overwritten by an earlier section to the original DAT value.

**Caveats**

- Classic UPGS (598B, for 46 upgrades) and expansion UPGx (794B, for 61 upgrades) differ in CHK section size and entry count, and the loader fails if the length does not match exactly.
- Map settings and EUD writes accept 0–65535 as is, but the actual cost adds base cost + current level × level cost in 16 bits, so at 65536 or more it wraps around to 0.

<a id="game-df98"></a>

## SC Upgrades Available (0-45)

`0x58D088` · 552B · RW

A 12×46 array that stores the maximum allowed level of the original upgrades (numbers 0–45) for players 1–12.

**Behavior**

- For each of players 0–11, it holds the maximum researchable level of upgrade numbers 0–45 in one byte each (row length 46 bytes).
- At map load, from the original UPGR (1748B) or expansion PUPx (2318B) section, a nonzero default-use flag for a player × upgrade supplies the shared allowed level to this array, and 0 supplies the per-player allowed level.
- At map load, the relative values between the current completed level array and the maximum allowed level array are not checked or clamped.
- The allowed level from the map settings is stored as the raw 1-byte value (0–255) with no range limit.

**Caveats**

- The row length is 46 bytes (not a multiple of 4) and each entry is 1 byte wide, so a DWORD write uses a masked write or a byte offset adjustment to protect adjacent entries.
- The maximum allowed level of the expansion upgrades (46–60) is stored in a separate expansion array (Game+0x10188), not in this array.

<a id="game-e1c0"></a>

## SC Upgrades Researched (0-45)

`0x58D2B0` · 552B · RW

A 12×46 array that stores the current researched level of the original upgrades (numbers 0–45) for players 1–12. Reading and writing it controls upgrade levels directly, which standard triggers cannot do.

**Behavior**

- For each of players 0–11, it holds the current completed level of upgrade numbers 0–45 in one byte each. The row length per player is 46 bytes.
- At map load, original maps fill it with the starting levels from the UPGR (1748B) section and expansion maps from the PUPx (2318B) section. A nonzero default-use flag in an entry applies the shared initial value and 0 applies the per-player initial value. The current level is not compared against the allowed maximum.
- Old maps (VER 59·63·64) read the classic section (UPGR) first and then apply the expansion section (PUPx). Expansion-only versions (205·206) treat PUPx as a required section.
- Upgrade numbers 46–60, added in the expansion, are not part of this array. They are stored separately in the expansion upgrade completion array (Game+0x1023C).
- The starting level from the map settings is stored as the raw 1-byte value (0–255) with no range limit.

**Caveats**

- The row length is 46 bytes (not a multiple of 4), so with DWORD access the byte position of the same upgrade number inside the DWORD depends on whether the player number is even or odd.
- Each entry is 1 byte wide, so a DWORD write overwrites neighboring upgrade entries unless it uses a masked write or a per-byte adjustment.
- The original upgrades (0–45) and the Brood War expansion upgrades (46–60) differ in start address and index base (subtract 46), so choose the target array by upgrade number.
- Irradiate damage over time does not use this upgrade level or the weapons.dat upgrade bonus, and reflects only the base damage and cooldown of the Irradiate weapon.

**Uses**

- Set attack, armor and special ability upgrade levels per player directly, which standard triggers cannot control, according to a difficulty switch or a progress cycle.
- The upgrade completion value is per-player state, not per-unit, so compare it with the previously checked value and update shield regeneration, mining bonus, cooldown or stats only when the level has gone up.
- Read the original array (0–45) and the expansion array (46–60) together to save and restore a snapshot of a player's upgrade state.

<a id="game-1023c"></a>

## BW Upgrades Researched (46-60)

`0x58F32C` · 180B · RW

A 12×15 array that stores the current researched level of the Brood War expansion upgrades (numbers 46–60) for players 1–12.

**Behavior**

- For each of players 0–11, it holds the current completed level of expansion upgrade numbers 46–60 (offsets 0–14 in the array) in one byte each. The row length per player is 15 bytes.
- At map load the expansion PUPx section (2318B) supplies the starting levels of numbers 46–60 out of the 61 upgrades. The value depends on the shared/per-player initial value flag.
- When the expansion flag (Is Expansion, Game+0x10350) is 0, storing the initial values of one of the two tables (completed level or allowed level) for upgrades 46–60 at map load can be skipped depending on the mode.
- Old maps (VER 59·63·64) apply the expansion section after the classic section, and versions 205·206 treat PUPx as a required section.

**Caveats**

- The original upgrades (0–45) are in a separate array (Game+0xE1C0). This array uses number 46 as offset 0, so index it with the full upgrade number minus 46.
- The row length is 15 bytes (not a multiple of 4) and each entry is 1 byte wide, so a DWORD write uses a masked write or a byte adjustment to keep adjacent entries from being corrupted.
- Irradiate damage over time does not use this upgrade level or the weapons.dat upgrade bonus, and reflects only the base damage and cooldown of the Irradiate weapon.

**Uses**

- Set Brood War expansion upgrades per player, which standard triggers cannot set directly, according to difficulty, a progress cycle or building destruction events.
- Detect only the moment an upgrade value changes and handle mining bonus and snapshot save/restore logic per player.

<a id="eud-5993c4"></a>

## Pointer to "MTXM" map tile data

`0x5993C4` · 4B · RO

> Returns the real mapped address · a write to this 4B pointer field changes only the cache (edit inside the target buffer instead)

A pointer field for the map's MTXM tile code array. The field holds an address, but the 131,072 bytes at that address are a compatibility buffer that always reads 0, so terrain cannot be read or changed by following the pointer.

**Behavior**

- On a normal map load, MTXM reads tile codes at 2 bytes per tile (width × height × 2 bytes, up to 131,072 bytes). Boundary handling and derived tile flag computation run in a separate step.
- Each 2-byte MTXM code refers to a tileset CV5 group (52 bytes, 16 u16 megatile numbers from +20) to map SD (32px), HD2 (64px) and HD (128px) graphics. The lowest bit of a VX4 or VX4EX minitile reference means a horizontal flip.
- When creep spreads, the engine backs up the original tile of that cell before overwriting the current tile and restores it when the creep is removed, so the map's original MTXM data and the runtime tile state can differ.
- The map reveal cheat flags (Cheat Flags) open both tile vision and exploration state with bit 0, and with bit 0x4000 reveal only the current vision while keeping the exploration record.
- A value written to the field reads back as written but is not linked to the map terrain. Writes to the buffer are ignored.
- When MTXM is read, the whole bottom row and the left · right 5 tiles of the row above it are marked unbuildable and their walkable bit is cleared.
- If there are several MTXM sections, each overwrites the tile buffer from the front for its own length, in file order.
- A tile whose creep changes during the game is redrawn right away if it is in vision, and if it is out of vision its display is brought up to date when vision opens up there.
- Build checks and pathfinding region partitioning use the derived tile flags built at load (Tile Flags Pointer, 0x6D1260), while ranged hit chance on cliffs reads the elevation of the single VF4 minitile at the coordinate directly.
- The game itself does not read the CHK ISOM · TILE sections and builds the terrain from MTXM alone, so the contents of those two sections do not affect the in-game terrain.

**Caveats**

- In SC:R this pointer cannot be dereferenced to read or overwrite the runtime terrain tiles directly. Static terrain checks use a separate table extracted from MTXM at build time.
- Whether a building placement is rejected at the map edge, or whether a trigger can build on an unwalkable tile, is not decided by the raw MTXM tile code alone; a separate boundary check and the derived tile flags are also involved.
- Some terrain can show black in both SD and HD even inside vision, so a pixel anomaly on screen does not by itself mean an effect on game rules. The representative heights of CV5 and VF4 cannot replace each other either.
- On Space Platform (1), space groups with a graphics reference of 0 are also normal tiles.

**Uses**

- Instead of dereferencing the runtime pointer, read the 2-byte MTXM tile codes from the CHK at map build time to make a terrain tag table for grass, hills, water and so on, and check terrain at runtime with a simple coordinate index lookup.
- Used in a map build pipeline to compare the 2-byte MTXM tile codes against rules in order and replace terrain in bulk by the first matching rule.

<a id="eud-657aa0"></a>

## Fog of War Masks

`0x657AA0` · 1B × 4096 · VAR

A 4,096-byte storage area standing in for the fog of war (Fog of War) masks. The initial value is 0 and written values stay, but it is not linked to the real vision · exploration state.

**Behavior**

- On map load, each CHK MASK section value fills both of the low 2 bytes of the derived tile state (the Tile Flags Pointer array) with the same value, and the high 2 bytes are kept. Duplicate MASK sections each update the low 2 bytes at the front of the array.
- Runtime vision tiles are reset and turned on again on a default cycle of about 100 frames (Fog of War Update Counter), so earlier visibility stays until the next update even after the vision source is gone.
- The render collection range is wider than the visible screen and can include from 4 tile rows above the camera down to the map below. Effect images that lose vision fade dark after some time.
- The minimap fog brightness is also brought up to date in the same frame as the vision recalculation, and when a trigger removes a vision unit, that frame's recalculation has already passed, so it is cleared at the next recalculation.
- The remembered look of a building that disappeared out of vision is erased the moment any one tile of that building's spot comes into current vision, and it stays until then.
- Cliff vision blocking for ground units is decided not by the CV5 elevation bits but by the elevation (0 · 1 · 2) of the VF4 minitile the viewing unit stands on, and air units are not subject to elevation blocking.

**Caveats**

- In SC:R the fog cannot be controlled by reading or writing the vision masks at this address directly, so fog control uses Shared Vision, placing a Map Revealer, or adjusting the Fog of War Update Counter.
- Some positioned graphics created right before a vision recalculation round can briefly go missing, unlike persistent graphics. Graphics that were already in vision when created and graphics whose vision opened later can show up at different times.
- CUnit+0xE4 is the detection mask of cloaked · burrowed units and always holds a fixed value on units that are not cloaked · burrowed, so it cannot be used to read whether a unit is visible in the fog.

**Uses**

- Instead of writing to this address, when the whole map must be lit without shared vision, place Map Revealers on a regular grid to keep global vision while hiding their own unit display.

<a id="game-eb70"></a>

## Location Table

`0x58DC60` · 20B × 255 · RW

The start of the whole location table (255 × 20 bytes) and the left pixel coordinate (signed 32-bit integer) of location 1. Together with the body that runs from the next top coordinate to the end of location 255, it forms one continuous array.

**Behavior**

- The record start of public location number id (1–255) is this base address plus 20 × (id − 1) (internal slots 0–254).
- Each 20-byte record has four signed 32-bit coordinates left (+0x00) · top (+0x04) · right (+0x08) · bottom (+0x0C), a string ID (+0x10, 2 bytes) and an elevation exclusion flag (+0x12, 2 bytes).
- On map load, the MRGN section, 1,280 bytes for the old version (VER 59) or 5,100 bytes for the expansion (VER 63 · 64 · 205 · 206), is written from here, and duplicate MRGN sections overwrite rather than append.
- Trigger actions read this table directly at run time. CreateUnit · MoveLocation read the coordinates as 32 bits, and GiveUnits · KillUnitAt · RemoveUnitAt · MoveUnit · Order read the low 16 bits.
- A direct coordinate change shows at once in new Bring conditions within the same trigger cycle, but if a Bring on the same location was already evaluated earlier in the same tick, the Bring cache keeps the old result.
- The body of the location table, holding the rectangle bounds, name and elevation filter of the map's 255 locations (public numbers 1–255, internal slots 0–254) at 20 bytes per record. It runs from the top coordinate right after location 1's left coordinate to the end of location 255.
- Each 20-byte record has four signed 32-bit pixel coordinates left (+0x00), top (+0x04), right (+0x08), bottom (+0x0C), a map string ID (+0x10, 2 bytes) and an elevation exclusion flag (+0x12, 2 bytes). Public number 64 is the default Anywhere slot.
- Bring and location actions judge by the overlap of the unit collision box and the location rectangle, not by the unit center. A unit that only touches the left · top side always counts, and a unit that only touches the right · bottom side counts only when the location width (height) is smaller than the largest unit width (height).
- Trigger actions read the location table directly at run time. CreateUnit · CreateUnitWithProperties · MoveLocation read the coordinates as 32-bit integers to compute the center ((left+right)/2, (top+bottom)/2) and so on, while GiveUnits · KillUnitAt · RemoveUnitAt · MoveUnit · Order read the low 16 bits (WORD) and the +0x12 elevation flag.
- The low 6 bits of the +0x12 elevation flag act as a mask: each elevation whose bit is 1 is left out of the test (0x01 · 0x02 · 0x04 low · mid · high ground, 0x08 · 0x10 · 0x20 low · mid · high air). The filter applies to all three Bring comparisons (AtLeast · AtMost · Exactly) but not to Command.
- A direct change to location coordinates shows at once in new Bring conditions within the same trigger cycle, but if a Bring on the same location was already evaluated earlier in the same tick, the last Bring query cache remains and returns the old result. A Bring on another location, Command, or MoveLocation · MoveUnit · Kill/Remove actions clear the cache, but CreateUnit · GiveUnits · Order · MinimapPing · DisplayText and direct writes to the location table do not.
- On map load the MRGN section, 64 locations (1,280 bytes) for the old version (VER 59) or 255 (5,100 bytes) for the expansion (VER 63 · 64 · 205 · 206), overwrites the start of the runtime location table. The location table is shared synced state that must match on every client.
- When no unit matches, MoveLocation moves the location to the integer center of the search location, clamps it to the map bounds, rewrites all four coordinates, and then continues with the next action.
- CenterView uses ((left+right)/2, (top+bottom)/2) as the center, so a location with only two edges changed shows the same spot as one with all four edges changed as long as the center is the same.
- The name string ID at record +0x10 is copied only at map load, and neither the engine nor the default UI reads it during the game.
- The Bring cache is cleared only at the start of a trigger cycle, so the Bring result from an earlier player's triggers stays for later players' triggers in the same frame.
- CenterView rounds the target coordinates down to a multiple of 8 pixels and then moves the screen gradually on a real-time timer, moving the Y axis first and the X axis after.
- When a Zerg building · unit morph starts, the intermediate type is caught by AtMost in the same frame, and by AtLeast · Exactly in the frame the morph finishes.
- The CenterView camera moves every 10 ms by a step from the acceleration table (0 · 8 · 24 · 32 · 40 · 56 · 64 pixels) divided by the screen scale.

**Caveats**

- Public location numbers (1–255) and internal slot numbers (0–254) differ by 1, so every offset calculation applies the id − 1 adjustment.
- Directly changing coordinates in this table after a Bring was evaluated earlier in the same tick does not clear the Bring cache. Command and Bring share a prepared buffer, and the cache is cleared by a mode or location change or by MoveLocation · MoveUnit · Kill/Remove actions.
- With negative coordinates or values above 65535, actions that read 32 bits and actions that read the low 16 bits see different bounds.
- Public location numbers are 1–255 but runtime array slots are 0–254 (public number − 1). This area starts right after location 1's left (at top), so slot offsets should be computed as 20 × (public number − 1) from the table's start address.
- Directly changing the bounds of a location already evaluated in the same tick does not clear the Bring cache, so later Bring conditions in the same trigger cycle return the old value. To recount with the new bounds in the same trigger cycle, put a cache-clearing action in between, such as MoveLocation or a RemoveUnitAt with no targets, or evaluate in the next trigger cycle.
- When coordinates are negative or above 65535, actions that read 32 bits (CreateUnit · MoveLocation) and actions that read only the low 16 bits (GiveUnits · KillUnitAt · RemoveUnitAt · MoveUnit · Order) see different areas.
- Bring counts a different set of units depending on the comparison (AtLeast · Exactly count units being transported and leave out units under construction or morphing; AtMost does the opposite, leaving out transported units and counting units under construction or morphing; hallucinations count as 0 in all cases). Negating a condition by simply flipping the comparison (AtLeast n ↔ AtMost n−1) gives wrong results.
- The location table is shared synced state, so writing per-client values such as local screen or mouse coordinates and then branching through shared conditions or actions causes a multiplayer desync.
- When MoveUnit fails to find a placement at the destination, it restores the original coordinates but still takes 1 off the remaining count. Creating buildings or many units at one point in a row leads to inward adjustment or failed creation because of terrain and placement space limits.
- A unit whose units.dat group flags are only Independent, such as Floor Gun Trap, is counted by a Bring for that specific type but left out of Men · Buildings · Factories · Any unit group Brings.
- The entire bottom row of the map and the 5×2 tiles in the bottom-left · bottom-right corners are marked as unbuildable at map load, so buildings cannot be placed there.
- KillUnit · KillUnitAt clear the cache, but the units disappear only in the next frame, so a later Bring in the same trigger cycle still counts the dying units.

**Uses**

- Used as the base address for computing the four bounds and the elevation flag address of any location number as base + 20 × (id − 1).
- Accessed directly when location 1 is kept as a working location (point spawning, moving, camera alignment) and updated in sequence from its left coordinate.
- Writes the same X to left and right and the same Y to top and bottom to make a 1×1 point location on the fly, then places CreateUnit, scanner sprites, decorative bullet patterns, shapes or dot-text effects at the wanted coordinates.
- Computes the record addresses of per-player locations allocated in a row and reuses them for tracking hero and bullet pattern positions, working out firing points and collision checks based on direct coordinate comparison.
- When drawing a precomputed sequence of points, adds or subtracts only the difference from the previous point to the bounds instead of absolute coordinates, or combines an inverted location (left > right · top > bottom) with Bring to detect units inside a bunker.
- Moves a dummy unit to the target coordinate location with MoveUnit, then reads the resulting coordinates to infer how far it can move on each axis given terrain and collision.

<a id="game-c4"></a>

## Player Slot Types

`0x57F1B4` · 12B · RW

An array holding, 1 byte per player, the slot types of players 1–8 (unused · rescuable · computer · human · neutral and so on) copied from the game start settings. The entries of players 9–12 are 0. Per-slot trigger execution and unit placement read the type field of the Player struct (+0x08), not this copy.

**Behavior**

- Each slot's controller type is written from the map settings (OWNR). For participating human (6), computer (5), rescuable (3) and neutral (7) slots, the triggers owned by that slot run every trigger cycle. Empty human slots (6) that nobody joined and unused slots (0) do not run triggers.
- A computer (5) slot runs the triggers it owns even with no start location or units.
- Even for an empty human slot, calling CreateUnit from another active player's trigger creates units owned by that slot, and shared vision shows them on screen.
- The CreateUnit trigger cannot create units for P9–P12 slots, but P12 units preplaced in the map exist from game start. When the map's UNIT section loads, the owner slot is checked for validity first.
- Actions · conditions targeting AllPlayers always add P9–P12 after the active P1–P8, so SetDeaths in a map with EUD triggers also reaches P9–P12, but Force targets skip P9–P12.
- SetDeaths that names a single player of P1–P8 always takes effect whether the slot is empty · left · defeated, while AllPlayers · Force · ranking conditions leave out empty · left · defeated slots and include victorious slots.
- Preplaced units belonging to P1–P8 slots that are not in the game, such as empty human slots, are not created at map load.
- In UMS maps, the units of a player who is defeated · leaves during the game do not die and pass to P12 (neutral) ownership.

**Caveats**

- Empty human slots run no triggers at all, so if the shared triggers that drive the map are placed only in one human slot, the map logic stops when that seat is empty.
- CreateUnit for P9–P12 fails, so neutral or background units are preplaced and used, or created for P1–P8 and then handed over with GiveUnits.

**Uses**

- Picks the owner slot for shared driver triggers based on rescuable (3), neutral (7) and computer (5) slots always running, or creates units for an empty human slot to use it as a helper owner.

<a id="game-e630"></a>

## Start Locations

`0x58D720` · 32B · RW

An array storing the start location (Start Location) X · Y coordinates (2 bytes each) of Players 1–8. It is filled on map load from the start location entries (unit number 214) in the CHK UNIT section and uses no CUnit slots.

**Behavior**

- While walking the CHK UNIT section, entries with unit number 214 skip the normal CUnit creation path. When the owner is 0–7 (Players 1–8), the coordinates go to a temporary buffer and are copied to this area after the walk ends.
- If one owner has several start location entries, the last one in the section wins, and no CUnit is allocated even for owners 8 and up.
- A computer player slot with no start location still runs its triggers every trigger cycle, but the classic AI shared vision command may not work.

**Caveats**

- Running a classic AI script's shared vision command for a computer player with no start location placed gives no vision.
- Start location entries (unit number 214) take nothing from the CUnit free list, so leave them out when working out the CUnit slot order of the map's preplaced units.
- At map start, doodad (THG2) entries placed as units receive CUnit slots before the units in the UNIT section.
- A UNIT entry with a subunit uses 2 consecutive slots, and a unit with a specified hangar count receives its Interceptor · Scarab slots right after it, before the next entry.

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

<a id="game-fc"></a>

## Shared Vision (target-index / trigger-owner bits)

`0x57F1EC` · 4B × 12 · RW

A 48-byte array storing, as a 4-byte bitmask per player, whom each of the 12 players shares vision with. Setting the receiver bit (1 << receiver index) in the 4-byte entry for the vision provider's index (0–11) shares the provider's unit vision with the receiver.

**Behavior**

- It is kept apart from alliance status (Player Alliances), and each player has its own bit (1 << self) set by default.
- Current tile vision is cleared and set again on recalculation rounds, by default about every 100 frames, so right after a shared vision change or after removing a vision unit the old visibility can remain until the next round.
- Also writing 1 to the fog of war update counter (Fog of War Update Counter) pulls the vision recalculation forward to the next frame, so the shared vision change takes effect at once.
- A unit's sight range is decided in this order: blinded (2), some incomplete buildings (4), sight upgrade (replaced with a fixed 11), otherwise the Units.dat sight value. The tile vision writer's valid range is 0–11, and multiple vision sources combine with bitwise OR.
- Even units created for an empty human slot, and their vision, show on the receiver's screen once that slot's shared vision bit is set.
- Running a classic AI script's shared vision opcode for a computer player with no start location may not be enough to set the receiver bit in that computer's entry.
- The 0–11 sight range limit is checked before the ground · air · elevation checks, so the same limit and bitwise OR merging also apply to units that are moving or on high ground.
- A player receiving shared vision can see and select the provider's cloaked units without a detector, and when the sharing is turned off, those units are deselected and hidden unless a detector detects them.
- A cloaked unit detected by a detector is also visible to players who receive shared vision from that detector's owner.

**Caveats**

- Alliance (SetAllianceStatus) and shared vision are separate states, so allying alone does not open vision automatically.
- The default vision recalculation interval is about 100 frames, so right after turning off shared vision or removing a vision unit, visibility does not vanish at once and can remain until the next round.
- With a sight range of 12 or more, the tile vision writer silently ignores it, so after the next recalculation round the unit's vision, and even the unit's own graphic, are no longer visible.
- The receiver bit is set in the provider's entry, so swapping the index and bit roles shares vision in the opposite direction.

**Uses**

- Also writes 1 to the fog of war update counter to switch shared vision per team or per scene with only a short delay.
- Turns the screen and minimap visibility of effect objects on and off without an ownership transfer (GiveUnits): the vision-sharing helper player's unit is changed to a unit type with 0 sight and moved to a corner.
- Shares the vision of units owned by a computer with no start location or by an empty human slot with players, to use them as vision or effect objects.

<a id="eud-663238"></a>

## Units.dat - Sight Range

`0x663238` · 1B × 228 · RW

The default vision radius at which the unit type clears the fog of war.

**Behavior**

- With 0, the unit does not even reveal itself. A larger value widens the vision area.
- Moving a unit with 0 vision to an area that shared vision does not reach can turn off its visibility in the main view and on the minimap without changing its owner.
- For a stopped unit, a change to this value first takes effect at the vision update that runs every 100 frames, and a moving unit lights up with the new radius from the frame it crosses the next 32px tile boundary.
- This value is replaced with 2 when blinded, 4 for an incomplete building and 11 with a sight upgrade (not added), and values of 12 or more are ignored in the vision record. The vision of several units is combined.
- The vision update clears tile vision, paints unit vision again and then updates sprite visibility, all within one frame.

**Caveats**

- When a unit's attack order is replaced with a spell order, the cast range can be tied to vision.
- When the radius is reduced, outer tiles that are already lit stay lit until the next vision update.

**Uses**

- Move an effect carrier with 0 vision outside shared vision to switch it between shown and hidden without transferring ownership.
- Used to build temporary vision units that reveal only a specific team or map area.

<a id="dat-units-101"></a>

## Map Revealer

units.dat · 101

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

<a id="eud-51ce98"></a>

## Fog of War Update Counter

`0x51CE98` · 4B · RW

A counter of the frames left until the whole Fog of War is recalculated. It cycles with a default period of about 100 frames (99→0). On the round where the value is 0, the vision tiles are reset and then recalculated.

**Behavior**

- After the counter reaches 0 it wraps to 99. On the round where it is 0, all vision tiles are reset and then turned on again from the current vision sources.
- Even when a vision unit is removed or moves, the area it passed stays visible until the next recalculation round, which then trims it to the current radius.
- Unit vision is repainted on this cycle's round or when the unit crosses a 32px tile boundary, and a changed Units.dat - Sight Range value is read again at that time.
- Multiple vision sources combine into one vision area. For images attached to a parent unit, such as turrets, drawing starts when the parent is visible, and then the fog state at the turret's position also decides its brightness or hiding.
- Lowering the counter to bring the next update round forward cuts the delay before a shared vision or vision radius change shows on screen.
- Vision recalculation runs before the triggers of the same frame, so if a trigger writes 1, it becomes 0 on the next frame, and vision and the screen · minimap fog are brought up to date then.

**Caveats**

- Changing Units.dat - Sight Range of a unit that is standing still does not update the vision display at once. It updates on the next recalculation round or after the counter is brought forward.
- The starting phase of the vision recalculation cycle can differ from game to game. Some positioned graphics created right before a recalculation can briefly go missing, unlike persistent graphics.
- Graphics that were already in vision when created and graphics whose vision opened later can show up at different times. Missing horizontal rows in dense scenes have a different cause from decorations missing because of vision recalculation.

**Uses**

- Updates the counter quickly together with a Shared Vision switch or placing and removing temporary vision units, so vision changes for a given team and area show on screen without the default 100-frame wait.

<a id="cunit-e4"></a>

## Visibility Status

`0x59CD8C` · 4B × 1700 · RW

A per-player detection bitmask of the unit. A unit that is not cloaked always reads 0xFFFFFFFF, which cannot be used to judge vision; on a cloaked unit (Status Flags 0x100 · 0x200) the bits of the players that detect it are refreshed every 30 frames.

**Behavior**

- A unit that is not cloaked always reads 0xFFFFFFFF regardless of the unit or the vision conditions, so actual fog of war · vision visibility cannot be determined.

**Caveats**

- Reading this field cannot tell whether a specific player sees the unit, and the vision-related tile flags, fog mask and logical sprite visibility flags also do not return the real vision state through EUD reads.
