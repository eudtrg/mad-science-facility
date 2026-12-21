# SCR UMS Reference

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

<a id="cunit-d4"></a>

## Silo - Ready

`0x59CD7C` · 1B × 1700 · RW*

<a id="dat-orders-72"></a>

## Lift Off (Building)

orders.dat · 72

- **Does** A building that can lift off starts lifting off. Detaches the attached addon (the addon gets Nothing 2 (Normal)(23))
- **Ends** Changes to Is Lifting Off(74) right away once lift-off starts. Goes on to the next order if the building is not landed or cannot lift off
- **Runs** every frame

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

<a id="dat-orders-38"></a>

## Train (Normal)

orders.dat · 38

- **Does** Has no handler. Does nothing as a main order. Used as the secondary order of buildings that train units
- **Ends** Does not end on its own
- **Runs** not processed

<a id="dat-orders-124"></a>

## Idle (Nuclear Silo)

orders.dat · 124

- **Does** The Nuclear Silo keeps the Nuclear Missile it is building linked to itself and marks itself ready to fire when the missile is completed
- **Ends** When the missile is completed, AI units go on to Script (Computer)(156). Others stay
- **Runs** every frame

<a id="cunit-ac"></a>

## Remaining Build Time

`0x59CD54` · 2B × 1700 · RW

<a id="cunit-a8"></a>

## HP Gain

`0x59CD50` · 2B × 1700 · RW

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
