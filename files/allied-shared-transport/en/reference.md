# SCR UMS Reference

<a id="dat-orders-92"></a>

## Move/Enter Transport

orders.dat · 92

- **Does** Approaches the target transport (CUnit+0x5C) and boards on getting within 1. If the target is a mobile transport, gives it Load Unit (Mobile Transport)(94) so it comes to pick the unit up
- **Ends** Does not change orders after boarding. Goes on to the next order if there is no target, the target is a Hallucination or an Overlord without Ventral Sacs, or there is no room to board
- **Runs** every 9 frames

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

<a id="eud-660988"></a>

## Units.dat - Transport Space Provided

`0x660988` · 1B × 228 · RW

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

<a id="eud-654880"></a>

## Network Buffer

`0x654880` · 512B · RW

The send buffer where the local PC queues, in order, the game command bytes it will send on the next network turn. If a local branch appends a command packet after the current used length (Network Buffer Used) and increases the length, all clients process it in sync on the same frame.

**Behavior**

- Turn sending and command processing run before triggers, so a command a trigger adds to the buffer goes out with the next send and all clients process it together in a later frame.
- The send block passes the current buffer contents and length (Network Buffer Used) to the send wrapper and then resets the length to 0.
- Appending the same command twice after the current length in one frame processes both in order, while overwriting the same offset so only one remains processes only the last value.
- The buffer holds standard game command opcode (0x00–0x5C) packets such as select, move, build, train, alliance (0x0E), save (0x06), load (0x07), minimap ping (0x58, 5 bytes) and chat (0x5C, 82 bytes).
- The most the buffer can hold follows the network provider limit (128–512 bytes) given by Network Maximum Buffer Size.
- The 0x12 cheat command (5 bytes: 0x12 + cheat DWORD) is ignored in multiplayer and can be recorded in the cheat bits only in single player (Multiplayer Mode 0x57F0B4 is 0).
- When the sender byte (+1) of a 0x5C chat command is 8 or more and is not an observer number, only the body is shown, without the name prefix.

**Caveats**

- It is a local-only area, so it is handled only in local branches. Overwriting the start of the buffer (offset 0) and shortening the length drops the 0x37 command the engine put there first, which stops the sender's game clock and causes a desync. Writes are appended after the current length.
- Filling 0x05 bytes after the current length for 4-byte alignment stops the sending PC's game clock, so 0x05 is not used as padding.
- When passing a value in sync with the 0x0E alliance command, changing the bit of a player whose units are fighting can reset their attack targets (CUnit+0x5C), so the value is carried only in the bits of player slots that have no units.
- The 0x5C chat command still shows the sender's name tag even if the body is hidden with the 0x14 control code, and the 0x06 (Save) / 0x07 (Load) commands can fail depending on the name format.
- Writing the buffer and length directly through EUD bypasses QueueGameCommand's capacity check, and sending also passes them on as is without checking the length again.
- The 0x5C chat command goes through chat sound effect handling on every receiving client, and setting the sender byte (+1) to 0xFF does not make it silent.

**Uses**

- To sync local input or screen state across the whole multiplayer game, a local branch appends a 0x0E alliance command to the buffer, and in the next frame a shared trigger copies the changed Player Alliances row to Deaths and restores the original row.
- Appends a 0x5C chat command (82 bytes) to the buffer to send a chat line from triggers.
- Used in an optimization pattern that fills the minimap ping (0x58, 5 bytes) command mostly with single DWORD writes aligned to 4 bytes.
- Injects 0x06 (Save) / 0x07 (Load) command packets to run an in-game save or load.

<a id="eud-512684"></a>

## Local Nation ID

`0x512684` · 4B · RW*

> Only 0–7 take effect (8 or more is stored only in a dummy cache)

A per-client value holding the local player slot number of this game client. By the low 8 bits, Players 1–8 are 0–7 and observers are 128 or more.

**Behavior**

- Each client has a different local value, so logic that branches on it runs only in that client's window.
- When sending a right-click order, the order is sent only if the owner of the lead unit of the last sent selection matches this local player and the state conditions are met.
- Local branches can control per window the screen brightness, minimap colors in maps without CRGB, the drawing mode of newly created images and turret sprite looks, the chat target, and text and audio output.
- On the local console the portrait changes at once, but the name, rank and command buttons update only after a new selection or a UI refresh.

**Caveats**

- Changing shared game state inside a branch on the local value, such as creating, removing or moving units, resources, the availability table, shared selection or the shared random number, breaks multiplayer sync and causes a desync.
- In a local branch, changing the current player (CP) for screen output and not restoring CP to its original value affects later shared trigger contexts.
- The lobby seat number and the in-game local player number can differ. In maps that mix human and NPC slots, human slot detection is done separately.
- The chat buffer differs per window because of whispers, ally chat and so on, so the local chat string address is not a shared value.

**Uses**

- Shows and controls status text, skill cooldowns, click info, debug text, screen brightness and music only in the current window.
- Detects observers with a local ID of 128 or more to lock their chat target to all-chat while typing, or to show HUD info based on the observer's vision.
- Combines with the inverse system time to schedule and loop per-player music segments and to refresh local text.
- In maps without CRGB, shows different minimap colors, display-only unit looks or local command cards per window.
- Combined with chat detection, it is used in the host kick technique that runs defeat or leaving only in the target client's local branch.

<a id="eud-654aa0"></a>

## Network Buffer Used

`0x654AA0` · 4B · RW

Stores the number of game command bytes now in the local send buffer (Network Buffer). Read it as the start offset when appending a command packet, and increase it by the bytes added so they go out with the next send.

**Behavior**

- The send block passes Network Buffer and this length to the send wrapper and then resets the length to 0.
- If a local branch appends command bytes after the current length and increases this value by the packet length, the command goes out with the next send and all clients process it in sync on the same frame.
- Appending the same command more than once in one frame and growing the length each time processes them all in order, while overwriting the same spot so only one remains processes only the last command.
- Turn sending runs before triggers, so commands added by a trigger's length increase are processed in the next frame. The maximum length follows Network Maximum Buffer Size (128–512 bytes).
- Sending passes this length on as is without checking it again, so the limit check happens only when going through QueueGameCommand.

**Caveats**

- It is local-only state. Overwriting the start of the buffer (offset 0) and shortening this length drops the 0x37 command the engine put there first, which stops the sender's clock and causes a desync. Writes are appended after the current length and the length is increased.
- Filling 0x05 bytes after the current length and growing the length to reach 4-byte alignment stops the sending PC's game clock, so 0x05 is not used as padding.
- Before a command is appended, the length after the increase is checked so it does not exceed Network Maximum Buffer Size.

**Uses**

- Used in the sync send procedure: a local branch reads the current value to get the append offset in Network Buffer, adds a 0x0E alliance, 0x5C chat (82 bytes), 0x58 minimap ping (5 bytes) or 0x06/0x07 save or load command, and increases the value by the packet length.
- Used in an optimization pattern that fills a short command such as minimap ping (0x58) with one DWORD write to fit the 4-byte aligned buffer and updates the length.

<a id="eud-57f0d8"></a>

## Network Maximum Buffer Size

`0x57F0D8` · 4B · RO

The maximum buffer size (bytes) that the command queue function (QueueGameCommand) checks as the Network Buffer capacity limit. It follows the network provider limit (128–512 bytes), and written values are not stored.

**Behavior**

- It is the maximum limit field that QueueGameCommand compares with the current used length (Network Buffer Used) before loading a new game command into Network Buffer.
- It holds an upper limit in the 128–512 byte range, depending on the network provider setting.
- When a command that would exceed this limit arrives, QueueGameCommand first sends and empties the existing buffer if there is room and then writes the new command at the front, and if there is no room in the pending turns it silently drops that command.

**Caveats**

- In SC:R a write to this address is not stored, so the buffer limit cannot be raised, and commands can be appended only within the limit read here.

**Uses**

- Before appending a command packet to Network Buffer in a local branch, compares this with Network Buffer Used to check how many free bytes remain for sending.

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

<a id="dat-orders-111"></a>

## Unload Unit (Transport)

orders.dat · 111

- **Does** The transport unloads its passengers onto open spots beside it. Mobile transports unload them one at a time at intervals, and landed buildings (Bunker) unload them all at once. Unloaded units get the default idle order
- **Ends** Goes on to the next order when everything is unloaded or there is no spot to unload to (AI transports stay if there is no spot)
- **Runs** every 9 frames

<a id="dat-orders-23"></a>

## Nothing 2 (Normal)

orders.dat · 23

- **Does** Does nothing and waits for a queued order. AI-controlled burrowed units insert an in-place Unburrow(118) before the next order
- **Ends** Stays if there is no queued order. If there is one, goes on to that order
- **Runs** every 9 frames

<a id="cunit-b0"></a>

## Loaded Unit Index 1

`0x59CD58` · 2B × 1700 · N/A

<a id="eud-664410"></a>

## Units.dat - Transport Space Required

`0x664410` · 1B × 228 · RW

<a id="eud-6607c0"></a>

## Units.dat - Subunit 1

`0x6607C0` · 2B × 228 · RW

The unit ID of the secondary unit attached to the parent unit (for example, the Siege Tank or Goliath turret).

**Behavior**

- It points to another unit entry in Units.dat. When a subunit is set, applying unit settings at map load uses the subunit's ground and air weapon entries instead of the parent unit's.
- The subunit also shows its own look with its own Flingy, sprite and image links.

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

<a id="cunit-cc"></a>

## Scarab/Interceptor - In Hangar

`0x59CD74` · 1B × 1700 · RW*

A union field recording whether an Interceptor or Scarab is inside or outside its parent's hangar.

**Behavior**

- When a launched child returns to the parent's internal hangar list (+0xC0), the parent's outside count goes down and inside count goes up, 0 is written to this field of the child, and the child is hidden.

**Caveats**

- Contrary to the English field name, 0 is written when the child returns into the hangar.
- It belongs to a per-type union area and shares a DWORD with adjacent bytes, so DWORD writes use mask operations.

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

<a id="eud-596a18"></a>

## Virtual Key Array

`0x596A18` · 1B × 255 · RW*

> Writes to +0x30/+0x34/+0x38 are ignored · other bytes take effect normally

A client-local array storing the current pressed state of each Windows virtual key code (VK), 1 byte each. A byte of 0 means released and nonzero means pressed, and each client window has its own values.

**Behavior**

- A nonzero 1-byte value at a virtual key code's offset reads as pressed. While the game window is inactive, physical keyboard input sent to another foreground window does not reach this array.
- Even while the chat input line is open and text is being typed, the virtual key byte reads as 1, so it is not exclusive with the chat input state.
- If only a single press comes in while a key is held, with no repeat input events, there can be times when the pressed state clears even before the release (KEYUP).
- Writes to offsets 0x30–0x38 return success but may not be stored.
- VK codes 0–254 are the byte positions as they are (255 bytes), the Shift (0x10) · Ctrl (0x11) entries are set by either the left · right key, and the Alt (0x12) entry follows the left Alt only.
- F5 is also recorded in this array (+0x74) before the graphics switch handling, so it reads as pressed regardless of purchase status.

**Caveats**

- These are client-local values, so reading this array in multiplayer to branch shared game state directly (unit creation, resources, victory and defeat and so on) makes the clients' states differ and causes a desync.
- Comparing the whole value of a 4-byte DWORD fails when another key in the same DWORD is pressed at the same time, so checks are done per byte or with a bit mask.
- When reading one key's byte from an aligned DWORD with a mask, the address alignment and byte shift must match.
- Keys read as pressed even while chatting, so without a separate check of chat focus, hotkeys can misfire during chat.
- Handling the release of several keys with one shared flag can miss a new press of a second key while the first key is held.
- In the paid version the F5 key already switches between HD/SD graphics in game, and the switch can take a few seconds to show.

**Uses**

- Compares with the previous frame's key state to detect released→pressed and pressed→released edges as one-time events, so holding a key does not repeat the action.
- Used for per-window display and audio control, such as turning local music on or off or changing tracks, skipping the opening (ESC) and navigating local UI or debug menus.
- Passes input through a shared input sync module as multiplayer-wide input, such as WASD movement, key-combo skills and difficulty or quiz menu choices.
- Checks whether several keys are all released, then uses the complement to tell whether any key was pressed.

<a id="eud-6cddc0"></a>

## Mouse Button State

`0x6CDDC0` · 2B · RW

> Takes effect right after a write · the engine overwrites it every frame

A client-local field storing the mouse buttons pressed in the current game window as a bitmask. The left button (0x02), right button (0x08) and wheel button (0x20) bits tell whether each is pressed. Moving the mouse sets bit 0x01, so the value may not be 0 even with every button released.

**Behavior**

- Each client window has its own local value, and a click in one window does not affect this field on other clients.
- The left, right and wheel buttons are separate bits, so checking each button with a bit mask is accurate, unlike comparing the whole value.
- A click on the game screen updates this field and is also handled as normal game input at that spot, such as unit selection or orders.

**Caveats**

- It is a client-local value, so using it directly as a condition to change shared game state in multiplayer makes clients branch differently and causes a desync.
- A full 4-byte value comparison (Exactly) can fail because of simultaneous clicks or differences in the upper bytes or between versions, so individual button bit masks are used for the check.
- Even when used to detect clicks on screen buttons, pressing a UI area still triggers the engine's normal unit select and move click behavior.

**Uses**

- Combines with the local mouse X · Y coordinates to detect clicks on a given UI box or menu button area on screen, separately for each client.
- Passes multiplayer mouse clicks and on-screen menu input through a shared input sync module as per-player shared state values.

<a id="game-e0"></a>

## Screen Tile Position

`0x57F1D0` · 4B · RW

A field that holds the screen position in tiles. Terrain is drawn from this field and units · sprites from the pixel scroll values, so changing only this field changes only the terrain display.

**Behavior**

- A field for screen coordinates in tiles. Unlike the screen edge coordinate fields, which do not store writes, it can be written directly.
- SD and HD use the same world drawing path, where terrain reads this field and units · sprites read glScrollPixelX · Y (0x62848C · 0x6284A8).

**Caveats**

- It is a value for local effects such as camera movement, so handling it together with the shared game state causes multiplayer sync errors.
- Adjusting the local screen tile coordinates can change only the displayed terrain and leave the unit display as it was.
- Raising Y can cut off units at the top, and moving the screen makes the game write the value again.

<a id="eud-6284b8"></a>

## Current Player Selection

`0x6284B8` · 4B × 12 · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A per-client (local) selection array that stores, in order, the CUnit pointers of the units currently selected on the local client's screen. It drives the selection circles, HP bars and bottom status panel, and is separate from the per-player synced selection arrays that are the real order targets.

**Behavior**

- Local data that differs per client. Each client stores the CUnit pointers of its currently selected units in order from the first entry, and empty entries are 0.
- When the selection state refreshes, the local selection list and count are recomputed and the status panel refresh flag is consumed to 0. For a single selection, the entries after the first are cleared to 0.
- The engine paths that attach new selection circles, HP bars and the CSprite selection bit (0x08) run only on limited paths such as user input (clicks, group recall), cleanup of dropped selections, and egg hatching.
- The on-screen selection display and the real order sending are separate. A right-click order is sent only when the owner of the internal last-sent selection leader unit matches the local player and the state conditions are met.
- During normal play, when vision of a selected unit is lost, it is removed from the local selection display. Selection and acknowledgment sounds play only on the client that gave the input (when game voice is on).
- A normal selection candidate is stored after its unit identifier, duplicates and current state are checked. Changing a unit name string leaves the selection console cache in place until a reselection or status panel refresh.
- A normal click changes this array and the button set in the same frame, while the per-player synced selection array (0x6284E8) changes in the frame the selection command packet arrives.
- When a selected unit dies or changes owner, it is removed from the synced selection array in the same frame, and if its selection display bit is on, it is also removed from this array and the button set is cleaned up.
- A unit that could not be selected because it was dropped from the unit search list becomes selectable again on unhide · unload · morph · MoveUnit · Nydus Canal · Recall · landing/lift-off, but not through normal movement · owner change · burrow.

**Caveats**

- It is a local value per client, so branching on this array to write shared game state in multiplayer causes a desync. Use it only for per-client effects such as local UI, names and text display.
- With an empty or cleared selection the pointer is 0, so check for 0 before converting it to a CUnit offset or slot number.
- Even if writing only the local selection array, synced selection array and status panel refresh flag changes the display, right-click and stop (S) orders do not reach the target unit unless the internal last-sent selection state is updated.
- If a unit placed in the local selection array without the CSprite selection bit dies before the next selection re-apply and leaves a dead pointer, the game crashes at the re-apply. If a death or removal can happen before the re-apply, clear the entry to 0 first.
- In multiplayer with 2 or more players, a write to the local selection array affects other clients' screen selection or console unless it is done inside a local player condition.
- images.dat Clickable=0 blocks only direct click selection and does not block drag selection. Shrinking the unit size · placement box does not block click selection.
- When the owner of a unit with the selection display bit on is changed, the game crashes if that unit is not in this array at its own selection slot number (CSprite+0x0B). It also crashes if the number of nonzero pointers at the front of the array is less than or equal to that number.

**Uses**

- Detects local selection changes, computes the type, owner and slot number of the selected unit, and updates per-client UI such as per-object names, ranks, buffs and status panel text.
- Combines writes to the local selection array with the status panel refresh flag and an ownership round trip (GiveUnits), vision loss, SetAllianceStatus or the synced selection array to force a unit selection or switch the order target without a click.
- Putting an off-screen dummy unit in a control group entry as a selection handle and switching the local display and synced selection stages forced selection and order delivery without stray selection circles on screen.
- Reads the local selection array once per frame and caches it, and updates per-object display and tracking state such as name, button set and cooldown base only when the selection changes, which cuts the per-tick check cost.

<a id="eud-6284e8"></a>

## Player 1 Selection Group

`0x6284E8` · 4B × 12 · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A shared selection array holding the CUnit pointers of player 1's synced selected units. Players 1–8 follow at a 48-byte (12 DWORD) stride. All clients keep the same values, and it is the real target of game orders such as right-click and stop.

**Behavior**

- Each player has 12 DWORDs (48 bytes) in a row. It is synced to all clients, separately from the local screen selection array.
- While a player has their own units actually selected, overwriting that player's shared selection array with a different unit list sends later right-click moves and stop (S) orders to the units in the shared selection array, regardless of the screen display array or the console.
- Changing only the shared selection array does not change the selection circles or status panel on screen. To match the display too, update the local selection array and the status panel refresh flag (or an ownership round trip or vision loss path) together.
- In multiplayer, when every client writes the same pointer list to the shared selection array of the same player slot, each player works independently without a desync.
- A normal selection candidate is stored after its unit identifier, duplicates and current state are checked. When the selection is empty, the pointer is 0.
- Selecting with a normal click changes the local selection array and the button set first, and this array is updated in the frame the selection command packet arrives.
- When a selected unit dies or changes owner, that unit is removed from this array for every player in the same frame.

**Caveats**

- It is a synced state shared by all clients, so writing this array inside a local player condition causes a multiplayer desync. Run shared selection writes the same way on every client.
- With no own unit actually selected (or right after a selection change, when the internal last-sent selection is empty), writing a target to the shared selection array does not send a right-click order packet at all.
- Use the local selection array for per-client name changes or local HUD display. Reading only player 1's shared selection array can miss other players' input or add network delay.
- When the selection is cleared the pointer becomes 0, so check for 0 and the valid range before converting to a CUnit slot number or EPD or reading struct fields.
- Checking only the shared selection array to detect a skill cast or command input can overlap with objects other players have selected, so also check the real caster's owner, type, order and target position.
- If 0 is written to an entry of this array through EUD, an EUD read can return 0 instead of the pointer even after the engine puts a real unit into that entry again.

**Uses**

- Converts the CUnit pointer of a player's selected unit to a slot number or EPD to read its owner, type, build queue, order and target position, and uses it as an input device for production button input, custom combining, cancelling, board tile selection and so on.
- Instead of looping over all units every frame, updates the queue, struct and reverse index caches of the selected units only when a player's shared selection array changes, which lowers trigger load.
- Keeps an own unit as a selection handle and combines the shared selection array with the local selection display to switch the controlled hero or unit, the console and the button set without a click.
- Reads each player's selected units at player number × 48 bytes from the start address, for use in diagnostic viewers or shared multiplayer state checks.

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

<a id="eud-6509b0"></a>

## Trigger Current Player aka CP Trick

`0x6509B0` · 4B · RW

A global variable holding the base player number (P1=0 to P8=7) of the trigger being evaluated. Conditions and actions aimed at CurrentPlayer and actions with an implicit player context read it. The CP trick also writes an arbitrary offset here to read and write memory relative to the death table.

**Behavior**

- Outside trigger evaluation it keeps the default value 8. On entering a trigger it is updated to the trigger owner's slot number (0–7).
- It is a separate field from the local player number. Screen and camera actions such as DisplayText · CenterView · MinimapPing compare the current player (CP) value with each client's local player number to decide which window receives them.
- Deaths conditions and SetDeaths actions aimed at CurrentPlayer use the CP value as the player index and read and write memory at a position relative to the death table.
- The CommandMost · CommandMostAt · CommandLeast · CommandLeastAt conditions compare the slot CP points to, and victory and defeat actions such as Victory · Defeat also apply to CP.
- With a CP value outside the normal player range (0–7), CenterView · MinimapPing · TalkingPortrait have no effect on screen and the game does not end.
- Even if Defeat runs for a player within the same trigger cycle, later AllPlayers · Force player groups in that trigger cycle still include the slot. It is left out from the next trigger cycle.
- Conditions · actions that name P1–P8 directly do not read CP, so their target stays the same even while CP has been changed.
- An observer window has a Local Nation ID (0x512684) of 128–131, so it does not receive DisplayText · MinimapPing · TalkingPortrait from standard triggers whose CP is 0–7.
- Ranking conditions such as CommandMost · CommandLeast are true on a tie, and empty slots · players who left · defeated players are excluded from the comparison while players who won stay in it.
- PlayWAV · DisplayText · CenterView · MinimapPing · TalkingPortrait · MuteUnitSpeech · UnmuteUnitSpeech change only the local screen · sound, and PauseGame · UnpauseGame have no effect in multiplayer.
- Victory · Defeat · Draw targeting CP are committed to the win/loss state within the same frame when the trigger cycle in which they were requested ends.

**Caveats**

- If CP is changed temporarily and not restored, the following standard trigger conditions and actions target a different player than the original one.
- Running CP actions that change shared state, such as Victory · Defeat · Draw (unlike local UI actions such as DisplayText · CenterView), in a branch on the local player value can break multiplayer sync.
- The lobby slot position and the in-game local player number can be different values in CP-based output or input branches.
- When CP is outside the normal player range (8 or more), ranking conditions do not all come out false; CommandMostAt and others can evaluate as true.
- Sections that switch CP for local display or camera control are kept apart from trigger contexts that change shared game state.
- The CP actions that desync when run inside a local branch are Victory · Defeat · Draw · Wait · Transmission · SetMissionObjectives · RunAIScript · RunAIScriptAt · SetAllianceStatus.

**Uses**

- Writes an offset relative to the start of the death table (EPD) to CP and runs Deaths · SetDeaths aimed at CurrentPlayer to read and write arbitrary memory and walk structs.
- When accessing neighboring fields of the same struct, such as one CUnit, in a row, adds or subtracts only the relative difference to CP to cut the cost of resetting the pointer.
- Sets CP to the local player number to print HUD, combat numbers, chat alerts and debug text only on the current client's window.
- Switches the CP context in a loop over participating slots to share per-player resource income, sequential location selection, death counter input handling, and alliance and win/loss handling.
- Sets the local selection array and the selection refresh flag, then calls SetAllianceStatus in the CP context to show another player's unit selection circle and status panel without a click.
