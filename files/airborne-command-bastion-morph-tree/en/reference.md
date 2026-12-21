# SCR UMS Reference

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

<a id="game-18c"></a>

## Player Units available

`0x57F27C` · 2736B · RW

A 12×228 shared array storing, 1 byte each, whether each of the 228 unit types can be produced by each of Players 1–12.

**Behavior**

- The array is player-major (player number×228 + unit number), and each byte says whether that player may produce that unit.
- On map load the engine reads each player×unit 'use default' flag in the CHK PUNI section (exactly 5700 bytes). If the flag is nonzero it writes the global value to this table, and if 0 it writes the per-player value (with no separate 0/1 normalization).
- Both old maps (VER 59 · 63 · 64) and expansion maps (205 · 206) register PUNI as a required section and load it with the same handler.

**Caveats**

- It is player-major (228-byte stride), so its indexing order differs from the death table, which is unit-major.
- It is a game rule array shared by all clients, so writing different values per client in a local player branch causes a multiplayer desync. Per-window UI display is handled separately through local button display.
- The PUNI section (5700B) also holds the global values and the use-default flags, so its size differs from the runtime table (2736B).

**Uses**

- Changes the player×unit byte to open or lock production of a unit for a player during the game.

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

<a id="dat-orders-43"></a>

## Building Morph

orders.dat · 43

- **Does** A Zerg building pays the cost and starts morphing into another building
- **Ends** Goes on to Zerg Build Self(45) right away once the cost is paid. If it cannot pay, only queues the units.dat Idle Order and remains in this order
- **Runs** every 9 frames

<a id="eud-6610b0"></a>

## Units.dat - Construction Animation

`0x6610B0` · 4B × 228 · RW

The Images.dat index of the construction animation shown while a building is under construction.

**Behavior**

- With 0 there is no construction image and the Sprites.dat image is used. Command Center infestation (order 15) creates the overlay with image 0 even when the value is 0.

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

<a id="eud-662098"></a>

## Units.dat - Right-click Action

`0x662098` · 1B × 228 · RW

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

<a id="eud-661518"></a>

## Units.dat - Staredit Availability Flags

`0x661518` · 2B × 228 · RW

Bit flags that set whether the unit appears in the map editor palette and whether it can be used in briefings and triggers.
