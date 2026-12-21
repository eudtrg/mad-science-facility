# SCR UMS Reference

<a id="eud-664980"></a>

## Units.dat - Infestation Unit

`0x664980` · 2B × 96 · RW

<a id="eud-6610b0"></a>

## Units.dat - Construction Animation

`0x6610B0` · 4B × 228 · RW

The Images.dat index of the construction animation shown while a building is under construction.

**Behavior**

- With 0 there is no construction image and the Sprites.dat image is used. Command Center infestation (order 15) creates the overlay with image 0 even when the value is 0.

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

<a id="eud-662350"></a>

## Units.dat - Max HP

`0x662350` · 4B × 228 · RW

Maximum HP per unit type. It is stored in fixed point (HP8), where 1 displayed HP equals a raw value of 256.

**Behavior**

- It uses the same ×256 fixed-point unit as an individual unit's current HP (CUnit+0x8).
- Raising this value during the game changes the maximum HP shown in the selection panel for units already created, but their current HP keeps its old value.
- The ratio to maximum HP is read in building damage stage and construction progress checks (for example, the 2/5·3/5·4/5 thresholds).
- At map load, only the entries customized in the UNIS/UNIx section are written to the runtime DAT table. The default-value flag does not restore values overwritten earlier.
- When creating with properties, the creation HP setting argument is applied as at least 1.
- The completion handling of creation · training · construction · morph puts this value as is into the current HP and clears the remaining time to 0 if Remaining Build Time (CUnit+0xAC) is not 0, and building construction starts at 1/10 of this value.
- Completing a Zerg building morph adds (new max − old max) to the current HP (minimum 1), a type conversion converts the HP while keeping its ratio, and infestation · Hallucination put in this value of the new type.

**Caveats**

- Multiply the value by 256 before writing to get the wanted displayed HP. Writing 1 gives a tiny value close to 0 displayed HP.
- Changing the maximum HP of a type does not automatically raise the current HP of objects already created.
- Maximum HP is a shared value per type, separate from controlling each object's current HP.
- If the current HP is greater than this value, the on-screen display and damage calculation use that HP as is, and Medic · SCV do not heal that unit.
- A Zerg unit goes through HP change processing on the regeneration tick whenever its HP differs from this value, so HP above this value is cut down to this value at once on the next regeneration tick.

**Uses**

- Set the maximum HP of combat units, bosses and marker objects at game start or per round or difficulty.
- Read the maximum HP as the cap in per-type HP regeneration logic, or convert building HP loss to display units to accumulate damage and then restore it to the base HP.
- Manage large boss HP beyond the fixed-point display range in a separate array, together with a structure that subtracts the real damage first.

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

<a id="cunit-ac"></a>

## Remaining Build Time

`0x59CD54` · 2B × 1700 · RW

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

<a id="dat-orders-15"></a>

## Building Is Being Infested

orders.dat · 15

- **Does** A completed Command Center below half HP changes to the infested type after a short delay and passes to the owner of the target (Queen). Clears all queued orders
- **Ends** After the change, the secondary order becomes Nothing 2 (Normal)(23) and it goes on to the next order. Goes on to the next order right away if there is no target or the conditions are not met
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

<a id="cunit-124"></a>

## Maelstrom Timer

`0x59CDCC` · 1B × 1700 · RW

<a id="cunit-126"></a>

## Acid Spore Count

`0x59CDCE` · 1B × 1700 · RW

Holds the number (0–9) of Devourer Acid Spores stacked on the unit. It affects the attack cooldown increase and the extra damage calculation when hit.

**Behavior**

- The remaining durations of the 9 individual spores are stored in the following Acid Spore 1/9–9/9 (+0x127–+0x12F) bytes, and this field shows the current number of active stacks.
- Attack cooldown and damage adjustments by spore stack count and the expiry of each spore timer are managed in separate fields.
- For units whose parent unit and turret are separate CUnits, the parent unit's Acid Spore state is not shared with the turret automatically.
- The attack cooldown has max(base cooldown ÷ 8, 3) × this value added to it, the individual spore timers (+0x127–+0x12F) are not read, and the timers are used only to lower this value by 1 when they expire.

**Caveats**

- If the spore count (+0x126) and the individual timers (+0x127–+0x12F) are not handled separately, the result can differ from the wanted duration or expiry.
- When building direct damage calculation, the Acid Spore adjustment is handled apart from invincibility, shield absorption and the HP floor.

**Uses**

- Gives Acid Spore counts to enemy units to apply attack speed slow and extra damage debuffs, and on turret-type units syncs the Ensnare and Acid Spore states of the parent unit and turret.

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

<a id="csprite-08"></a>

## Sprite ID

`0x629DA0` · 2B × 2500 · RW*

> Only 0–227 takes effect (228 or more is ignored)

The Sprites.dat number the sprite uses. In Remastered, writing a value below 228 goes through the logical address lookup and write permission check and takes effect on the real native sprite number.

**Behavior**

- A written value is stored to the real sprite number only when it is below 228. Changing the sprite number and then regenerating the look clears the old images and creates a main image for the new sprite type.
- When a unit wears a different sprite, animations such as the attack motion follow the new image's iscript, but the real unit type, attack damage, console name and wireframe stay those of the original unit.
- The selection circle, HP bar length and selection vertical offset depend on Sprites.dat, so changing the sprite number also changes these extra displays to match the new sprite.
- A standalone THG2 decoration is an object separate from a CUnit's sprite reference, with its own state and sprite reference.
- Regenerating the look with the warp-in order (174) frees all existing images and then restores only the new main image · selection circle · HP bar, so not only Defensive Matrix but all status overlays disappear.
- Giving the warp-in order (174) from a trigger creates the new main image in the next frame's unit update, and the display changes from the screen after that.

**Caveats**

- A unit's CUnit+0x0C logical pointer reading 0 does not mean it has no real sprite. Extended sprite objects outside the basic registered pool also read 0 through the logical pointer.
- After a look regeneration (for example, through the warp-in path), existing state overlay images such as Defensive Matrix may not be reapplied automatically.
- Whether a CSprite write takes effect natively differs by offset. Updating this field still leaves the logical image list pointers (Image Head/Tail) reading 0, and logical CImage writes do not show on screen.

**Uses**

- Swapping a unit's look: change only the sprite number while keeping the real unit type, combat stats and console info, to switch the attack motion, look, selection circle and HP bar display.
- Custom objects tied to button sets: set the button set number before selection and match the sprite display and selection circle to build shops or custom unit looks.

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

<a id="cunit-128"></a>

## Acid Spore Timer 2/9

`0x59CDD0` · 1B × 1700 · RW

<a id="cunit-12c"></a>

## Acid Spore Timer 6/9

`0x59CDD4` · 1B × 1700 · RW

<a id="cunit-119"></a>

## Stasis Timer

`0x59CDC1` · 1B × 1700 · RW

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

<a id="cunit-94"></a>

## Button Set

`0x59CD3C` · 2B × 1700 · RW

Holds the button set (Button Set) ID shown on the command card at the bottom when the unit is selected. It decides only the command card, independent of the status panel's name, wireframe and portrait.

**Behavior**

- The default button set ID is set when a unit is created or transformed, and the UI read path reads this field to draw the command card.
- Changing the Button Set of the currently selected unit switches only the command card to the new button set on the next frame, without separately setting the status panel refresh flag.
- If Button Set is written in advance while the unit is not selected, the changed button set shows when that unit is selected later.
- Changing Unit Type does not change Button Set automatically, and conversely, changing only Button Set keeps the status panel's name, rank, wireframe and portrait.
- When the unit type changes, the multi-selection icon changes right in the next frame, but the portrait changes only after the portrait clip now playing ends.

**Caveats**

- After entering a subpage on the command card and using a tech, the engine can revert to the default button set automatically.
- Changing Unit Type alone does not update the command card buttons, so if the new type's command card is needed after a type swap, set Button Set to match as well.

**Uses**

- Per-unit custom command cards: gives each unit a different Button Set ID, even for the same Unit Type, to show dedicated command cards per skill, upgrade or mode.
- Hiding and restricting command buttons: switches the Button Set of decoration and special-mode units to a set without attack or move buttons to block unneeded controls.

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

<a id="cunit-70"></a>

## Sub Unit

`0x59CD18` · 4B × 1700 · RW

Holds the CUnit pointer of the paired subunit for units made of two objects, a parent unit and a turret, such as the Siege Tank and Goliath. The parent unit and subunit reference each other; it is 0 for a standalone unit.

**Behavior**

- When a type with a defined subunit is created, the engine allocates 2 empty CUnit slots in a row to make the parent unit and turret, and writes each other's pointer to both Sub Unit fields.
- In the frame update, the subunit update runs before trigger evaluation, together with the parent unit's movement, state and order updates.
- The parent unit and turret are separate CUnits, so Ensnare, Acid Spores, movement state and the like are managed separately. Hiding the parent unit by shrinking its placement box hides the turret too, but the turret's coordinates keep updating.
- Linking the parent unit and turret to each other by the tank-type linking rules makes the turret move and fire with the parent unit. Controlling the parent unit's precise coordinates (Halt X/Y) and Movement State lets only the turret graphic show at chosen screen coordinates, apart from the parent unit's position.
- Even if the parent unit and shadow of a display-only Siege Tank are hidden, the turret graphic is drawn as long as vision is kept at the parent unit's position. A turret created directly in Siege Mode and one made by the siege order behave differently when shown over unexplored areas.
- The front overlay of Defensive Matrix attaches to the turret sprite and the back overlay to the parent unit sprite, and on siege · unsiege the parent unit · turret sprites are recreated and the overlays are attached again.
- Every type with a subunit, such as Goliath, uses 2 CUnit slots, and a parent unit slot cleaned up after a failed turret creation returns to the free list in the next frame.
- When cloaked, the parent unit and the turret are each hidden or not according to the images.dat Draw If Cloaked value of their own image.

**Caveats**

- Creating a unit that needs a subunit, such as a tank, when only 1 empty CUnit slot is left creates neither the parent unit nor the turret; the free list head pointer advances and that slot can keep a leftover parent Unit Type.
- In effects that attach a turret to a per-window local screen position by manipulating the parent unit's coordinates, the owner is set to neutral P12 (11) and the unit is made invincible to block target acquisition. If the turret acquires an enemy target, the multiplayer game desyncs.
- For a turret linked to a moving parent unit, directly overwriting direction or order fields does not keep the wanted direction because of the engine's update that makes it follow the parent unit.
- When units are transferred, if the owner, color and player list of the parent unit and linked turret do not match, the hull and turret team colors can differ.

**Uses**

- Local HUD and cursor-tracking graphics (turret separation effect): keeps the parent unit of a Siege Tank or Goliath neutral, invincible and hidden, and updates its Halt X/Y and Movement State based on the local camera to show the turret graphic at the wanted position on each client's screen.
- Parent-turret state sync and reverse lookup: follows the Sub Unit pointer to match the parent unit's Ensnare, Acid Spores, color and owner with the turret, or detects the end of the turret's attack.
- Moving-fire turret pairing: builds the mutual link between a parent unit and turret, as on the Goliath, to make move-and-fire effects.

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

<a id="eud-6651c0"></a>

## Orders.dat - Keep Target When Disabled

`0x6651C0` · 1B × 189 · RW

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
