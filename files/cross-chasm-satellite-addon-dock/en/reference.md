# SCR UMS Reference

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

<a id="eud-6626e0"></a>

## Units.dat - Addon Placement

`0x6626E0` · 4B × 96 · RW

The relative position (X, Y) where an add-on building is placed from its main building.

**Behavior**

- In normal construction, an addon checks the addon position first, and if that passes it checks the parent building again at the position with this value (signed 16-bit X · Y) divided by 32 subtracted.

**Caveats**

- CreateUnit does not read this value, so it does not check the parent building's position when it creates an addon.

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

<a id="dat-orders-36"></a>

## Place Add-On

orders.dat · 36

- **Does** The building lands at the addon spot, then places the addon. Lands first if it is flying, and lifts off to move if it is landed elsewhere
- **Ends** Changes to Land (Building)(71) if flying, or to Lift Off (Building)(72) if on a different spot, and this order is queued. Once placed, the building gets the units.dat Idle Order and the secondary order Build Add-On(37), and the addon gets Building Is Constructed (Terran)(44)
- **Runs** every 9 frames

<a id="dat-orders-37"></a>

## Build Add-On

orders.dat · 37

- **Does** Has no handler. Does nothing as a main order. Used as the building's secondary order while it builds an addon
- **Ends** Does not end on its own
- **Runs** not processed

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

<a id="cunit-c0"></a>

## Vulture - Spider Mines

`0x59CD68` · 1B × 1700 · RW*

The start byte of a union area whose meaning depends on the unit type. It holds the number of Spider Mines left for Vultures, and is used as the internal hangar list head pointer (+0xC0–+0xC3) for Carriers and Reavers and as the first byte of the parent pointer for Interceptors and Scarabs.

**Behavior**

- For Vultures, it stores the number of Spider Mines held as an integer.
- When a hangar unit is added to a Carrier or Reaver, the internal child list head is written to the parent's +0xC0 and the parent pointer to the new child's +0xC0, each as 4 bytes.
- On Carriers · Reavers, a write to these 4 bytes is accepted only if it is 0 or a valid unit start pointer.

**Caveats**

- It is a per-type union field, so writing a mine-count-like value to non-Vulture units (Carriers, Reavers, Interceptors, Scarabs, etc.) corrupts the pointers.
- Editing buttons and requirements alone does not change the actual mine or loading behavior rules automatically.

<a id="dat-orders-72"></a>

## Lift Off (Building)

orders.dat · 72

- **Does** A building that can lift off starts lifting off. Detaches the attached addon (the addon gets Nothing 2 (Normal)(23))
- **Ends** Changes to Is Lifting Off(74) right away once lift-off starts. Goes on to the next order if the building is not landed or cannot lift off
- **Runs** every frame

<a id="dat-orders-71"></a>

## Land (Building)

orders.dat · 71

- **Does** A flying Terran building flies to the target position (CUnit+0x58), checks the spot and lands. Some units overlapping the landing spot get Die(0), and an addon next to it is attached
- **Ends** Goes on to the next order once fully landed (keeps only Place Add-On(36) among the queued orders). Goes on to the next order if the spot is blocked. If already landed, changes to Lift Off (Building)(72) and 71 is queued
- **Runs** every frame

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

<a id="eud-5187e8"></a>

## s_button Offset

`0x5187E8` · 12B × 250 · RW*

> +0x00 (count) and +0x08 (linked unit) take effect directly · for the +0x04 pointer, each button's +0x04/+0x08 functions are validated on commit as 0 or one of the 127 allowed (a nonzero mismatch empties that set, and a read failure restores the whole initial 250×12B)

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

<a id="eud-660a70"></a>

## Units.dat - Dat Requirement Offset

`0x660A70` · 2B × 228 · RW

The start offset in the requirements table (Unit Reqs data) checked when a unit is produced or built.

**Behavior**

- This value is read directly at every production check, so changing it to another valid requirement position makes that requirement apply from the next check, and the check fails if it is 0.
- It starts as 0xFFFF and the first check fills the whole table, so a value written before that is overwritten.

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
