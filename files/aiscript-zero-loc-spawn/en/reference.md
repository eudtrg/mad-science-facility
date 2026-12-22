# SCR UMS Reference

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

<a id="player-08"></a>

## Player Type

`0x57EEE8` · 1B × 12 · RW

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

<a id="eud-6617c8"></a>

## Units.dat - Unit Dimensions

`0x6617C8` · 8B × 228 · RW

Four 16-bit pixel collision extents from the unit center to the left, top, right and bottom (Left·Top·Right·Bottom). They are used for movement collision, spatial index searches and area boundary checks such as Bring.

**Behavior**

- The four values Left·Top·Right·Bottom are set independently, so a unit can have an asymmetric collision box with different lengths per direction.
- Position-based conditions such as Bring and spatial index searches check whether the edge of the collision box touches the boundary, not the unit's center point.
- Shrinking the collision box and applying the position again opens a passage that was blocked, and restoring it and repositioning blocks it again.
- When a building is created, the collision dimensions are applied first, then the position is snapped to the tile grid and the placement box is checked to be inside the map.
- Shrinking the collision box and placement size allows placement in narrow areas, but creating many units in a row at the same point does not bring the placement spread fully to 0.
- In the placement collision check, which candidates are excluded (such as the unit itself) depends on the call mode, and the first candidate hit affects the result.
- Drag selection ignores images.dat Clickable and gathers candidates only by overlap with this collision box, and for both click · drag a subunit is changed to its parent unit.
- Weapon range and auto-acquisition distance are measured as the approximate distance between the edges of this box, and the unit's direction (CUnit+0x21) does not rotate the box.
- When placing a building, CreateUnit checks only map bounds · terrain and occupancy · resource distance · unit overlap, and does not check reachability · gas · power · creep requirement · unexplored vision.

**Caveats**

- For units whose top/bottom or left/right dimensions are asymmetric, the same location boundary check based on the center point can trigger at different rates depending on the direction.
- Creating a unit again at the same position in the same frame it was removed can push it off position. Creating it in the next frame places it normally.
- It is a separate field from Building Dimensions (placement size XY), which defines the placement size, so the two values are adjusted separately when handling building occupancy or decoration placement.
- If the location width (height) is at least the largest unit width (height), a unit whose left edge exactly touches the location's right boundary (whose top edge touches the bottom boundary) is not counted by Bring.
- A unit loaded in a transport is counted by Bring At least · Exactly but not by At most, and it is counted by Command (global count) even while loaded.

**Uses**

- Used to shrink the collision box temporarily to open a passage, or to pack units tightly in a narrow area or on a 4px grid.
- Combine inverted locations no larger than the Bunker's collision box to classify loaded units with the Bring condition.
- Read the unit's center position and the bottom (Bottom) edge of its collision box to compute a marker location that fits the object's size.
- Adjust the collision extent, elevation and look together to build guide dots or decoration buildings that do not cover other objects.
- Use a dummy unit's movement result as a collision check to compute the allowed X-axis and Y-axis movement separately.

<a id="eud-662860"></a>

## Units.dat - Building Dimensions

`0x662860` · 4B × 228 · RW

The placement box size in pixels used for building placement and tile occupancy checks. The low 16 bits (WORD) are the width (X) and the high 16 bits (WORD) are the height (Y).

**Behavior**

- When a building is created, the collision dimensions are applied first, then the position is snapped to the tile grid and this placement box is checked to be inside the map.
- If a building is created with a small placement box and then removed, its tiles are not blocked, so units can move there and build there again afterward.
- If the pre-placement check rejects it, creating that building fails. The completed state of the trigger action alone does not tell how many objects were actually created.
- The overall result of the placement check, the per-tile diagnostic values and the collision exclusion candidates per call mode are handled at different levels.
- A fog-of-war appearance reads this value again every frame and is removed on that frame if any of the tiles it covers comes into vision.
- The bottom row of the map and the 5×2 tiles in the lower left and right corners get an unbuildable mark at map load, so both normal construction and CreateUnit are refused there.

**Caveats**

- It is separate from Unit Dimensions (collision box LTRB), used for unit collision and area checks, so movement collision and building tile occupancy are different things.
- Making the placement box very small can hide some existing units on screen. Even then, internal position updates such as turrets keep running.
- A placement box change applies to placement lookups made after it. It does not recompute the tile occupancy of buildings already built.
- If the width or height of this value is set to 0, that building's fog-of-war appearance is not removed and stays even when vision opens.
- If a building is placed where its top edge goes past the top of the map (center y < 32 for a building of height 64, etc.), its tile occupancy record is written to memory outside the map.
- With the width or height set to 0, the parent unit and its subunit are not drawn. Once restored, they show again on the next frame.

**Uses**

- Adjust the placement box apart from the collision size and look to use building types as decoration objects that do not block terrain, or for placement in narrow areas.
- At map start, adjust building placement dimensions to fit the control style and grid rules.

<a id="eud-661518"></a>

## Units.dat - Staredit Availability Flags

`0x661518` · 2B × 228 · RW

Bit flags that set whether the unit appears in the map editor palette and whether it can be used in briefings and triggers.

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

## Trigger Current Player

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
