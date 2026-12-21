# SCR UMS Reference

<a id="cunit-110"></a>

## Remove Timer

`0x59CDB8` · 2B × 1700 · RW

A lifetime timer in frames that drops by 1 every frame on a completed unit and gives the unit the death order (Die) when it reaches 0. It does nothing while 0, and it does not drop on an unfinished unit.

**Behavior**

- Unlike status effect timers that go down every 8 frames, it is reduced by 1 every frame, so writing N makes it expire after N frames.
- When the timer counts down to 0, it goes through the Kill path like lethal damage and joins the death order (Die).
- Units made with normal CreateUnit and Scanner Sweeps default to 0, while the engine gives an initial lifetime to Dark Swarm (900), Disruption Web (360), Broodlings (1800) and hallucinations (1350) created by spells.
- The engine's internal lifetime setter updates it only when the old value is 0 or the new value is shorter, but a direct write can overwrite it with any frame count.
- During the game this value is used only for the per-frame decrease, setting the lifetime and computing the timer bar ratio in the status panel, and the drawing color and the warp color table (CImage+0x30) are set separately from this value.

**Caveats**

- Its countdown period differs from periodic spell timers (every 8 frames), so setting the same real time takes a different raw value conversion.
- Writing the logical image fields directly does not return the image or sprite; they go back to the pool only through engine cleanup paths such as lifetime expiry.
- Removing overlapping decoration or effect bullets with area conditions can pick another object with lifetime left, so lifetimes are separated with per-object references or Remove Timer.
- During removal by lifetime expiry or lethal damage, the sprite elevation (CSprite+0x0D) does not return to its default value.

**Uses**

- Sets Remove Timer right after creating temporary visual effects, HP bar dots or summons so they vanish automatically after 1 frame or a set time, instead of scanning the whole list every frame to drain HP or find and delete them.
- Reads the remaining lifetime and current order of summons and bullet-pattern objects together to find the cause of early removal or branch death effects.

<a id="eud-628430"></a>

## First Unit Pointer

`0x628430` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A pointer to the logical address of the first CUnit in the doubly linked list of active (visible) units shown on the map.

**Behavior**

- Following each unit's Next Unit link from this pointer visits the set of active units exactly once, and the set matches the result of traversing the per-player unit linked lists.
- Turrets (subunits) have no previous/next links in the normal active list; only their per-player next reference leads to the parent unit.
- Besides the active list, the engine manages units in a hidden list (loaded, in a hangar, in production), a scanner list and a list in death processing, and units move to another list on the next frame based on the movement, order and projectile updates before triggers run.
- A new unit becomes the head only when the list is empty and is otherwise always inserted right after the existing first unit, so creating units does not change this pointer. Movement does not change the list links either.

**Caveats**

- It points only to the visible active list, so units in hidden or special lists, such as those loaded in a transport, in a Carrier or Reaver hangar, in production inside a building, or Scanner Sweeps, are not included.
- The CUnit pool in-use count (Unit Pool In-Use Count) includes hidden objects and objects in death processing besides active ones, so it does not match the number of nodes in this list.
- Linked list traversal costs reading the next pointer and adjusting the current player (CP) for each node, so frame drops grow when several features traverse the whole list separately or the share of non-targets is high.
- The switch to the death order and the sprite release happen at different times, so a filter for living units only also checks the death order (Die) or the generation identifier.
- The head pointers of the dead list and Pylon list do not map directly the same way as the normal unit array.

**Uses**

- Traverses the active list once per frame in a shared routine to track new units appearing, Larva and Egg morphs, Archon merges and hidden/death transitions together.
- Temporarily links a list detached from the unit linked list (for warp-color preservation and the like) after this pointer only at traversal time, then unlinks it after the traversal.
- Registers a few fixed targets such as heroes in a managed set at creation to reduce traversals of the whole active list.

<a id="cunit-00"></a>

## Previous Unit

`0x59CCA8` · 4B × 1700 · RW

A logical pointer to the previous CUnit node in the lifecycle doubly linked list the unit belongs to (active, hidden, scanner, dead, free list, etc.).

**Behavior**

- Together with Next Unit (CUnit+0x04) it forms the engine's lifecycle doubly linked lists. It points to 0 at the first node of a list.
- Subunits (turrets) have no previous/next links in the normal active list and connect to their parent unit only via the per-player list.
- An old slot that has already been removed may still hold leftover values in other fields.

**Caveats**

- When CUnit fields are copied wholesale to another unit slot, overwriting the CUnit+0x00/+0x04 link pointers corrupts the engine's linked lists.
- A CUnit unlinked from its list skips death processing and cleanup of its dependent sprites and images. Calling KillUnit or RemoveUnit while it is unlinked corrupts memory, so it is linked back into a list first.

**Uses**

- Used with Next Unit to adjust the forward and back links for custom list management: detaching a unit from the engine list to keep it for warp-color preservation, or linking it temporarily after First Unit Pointer only during a traversal and unlinking it again.

<a id="cunit-04"></a>

## Next Unit

`0x59CCAC` · 4B × 1700 · RW

A logical pointer to the next CUnit node in the lifecycle doubly linked list the unit belongs to (active, hidden, scanner, dead, free list, etc.).

**Behavior**

- Paired with Previous Unit (CUnit+0x00), it forms a doubly linked list. Following this pointer from First Unit Pointer (0x628430) visits every active (visible) unit exactly once.
- A unit belongs to one of the active, hidden, scanner, dead or free lists depending on its state. When the first unit of the dead list is reclaimed, this pointer of that unit becomes the head of the new dead list.
- Subunits (turrets) have empty previous/next links in the normal active list and connect to their parent unit only through the per-player links (CUnit+0x68/+0x6C).
- The active list order is tied to the order of unit updates and firing within a frame and to the order in which the shared random numbers are used.
- An old slot that disappeared and went back to the free list may still hold previous values in other fields.
- A unit newly entering the active list is inserted right after the first unit rather than at the front, so after the first unit the list continues from the most recently added units.

**Caveats**

- Following only this pointer from First Unit Pointer visits only visible active units. Units hidden in a hangar, a transport or production, scanners, and units in death processing are not included.
- When CUnit members are copied wholesale to another slot, overwriting link pointers such as CUnit+0x00/+0x04 corrupts the engine's linked lists.
- A CUnit unlinked from its list skips death processing and sprite and image cleanup. Calling KillUnit or RemoveUnit while it is unlinked corrupts memory, so it is linked back into a list first.

**Uses**

- Following this pointer from First Unit Pointer until it is 0 visits only active units instead of scanning all 1,700 slots, and bundling several condition checks into one loop cuts the traversal cost.
- In warp-color preservation effects, a unit is detached from the engine list to keep its sprite and image, and custom list management links it temporarily after First Unit Pointer only during a traversal, then unlinks it again.

<a id="dat-orders-0"></a>

## Die

orders.dat · 0

- **Does** Kills the unit. Cleans up subunits first, and removes hidden units and Hallucinations on the spot (Hallucinations show a vanishing effect). Others start the death animation
- **Ends** Runs once and ends. A unit that started the death animation is removed from the unit list and its secondary order changes to Nothing 2 (Normal)(23)
- **Runs** once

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

<a id="eud-628434"></a>

## firstRevealer

`0x628434` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

<a id="eud-628428"></a>

## Hidden Unit List Head

`0x628428` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A global pointer to the first CUnit node of the doubly linked list of hidden units not visible on the map, such as units loaded in a transport, placed in a Bunker, in a hangar or in production.

**Behavior**

- The engine manages units in active, hidden, scanner, dead and free lists by lifecycle state, and following each unit's Next Unit (CUnit+0x04) from this pointer traverses the set of hidden units.
- Unit Pool In-Use Count includes units in this hidden list as well as the active list.
- As movement, orders and projectiles are updated before triggers run each frame, units move between the active and hidden lists on the next frame upon loading, unloading, launching, finishing production and the like.
- At the time triggers run, a normal unit made with CreateUnit is not in this list but only in the active list, and Scanner Sweep · Map Revealer are in neither list.

**Caveats**

- Traversing only the visible active unit list (First Unit Pointer) misses units that are loaded, in a hangar or in production, so hidden targets are found by traversing this list separately.
- Objects created directly in the hidden list can be missed by new-unit detection routines that watch only the active and free lists.
- Units created hidden, such as Interceptor · Scarab, show up in this list first and again in the active list when they become visible, so watching the two lists separately counts them twice.

**Uses**

- Records a generation tag on hidden units in production and uses the moment the same tag appears in the active list to distinguish production completion, appearance and hiding transition events.
- Reverse-indexes the Connected Unit (CUnit+0x80) of hidden units to look up transport passengers or Larvae without scanning all slots.

<a id="eud-628438"></a>

## First Empty Unit

`0x628438` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

A global pointer to the logical address of the free CUnit slot that the next unit creation will get (the head of the free unit linked list).

**Behavior**

- When the 1,700-slot CUnit pool is full, this pointer becomes 0 and further creation fails.
- When CreateUnit runs, it initializes and assigns the slot pointed to, and updates the next free pointer, the in-use slot count (Unit Pool In-Use Count), the per-owner lists, the generation identifier (Uniqueness Identifier) and the sprite pool together.
- Units that come with a subunit such as a turret (Siege Tank, etc.) use two free CUnit slots and link them to each other; if only 1 slot is free, they are not created.
- A created unit is visible right from the next action of the same trigger node, but a slot removed in the same frame returns to the free list only after death and sprite cleanup finish, so it is not reassigned at once.
- Even when placement fails, the pointer and used count advance within the same execution frame and the type and HP are written temporarily, but Sprite (CUnit+0x0C) can stay 0 (a creation attempt for P12 leaves the pointer and count unchanged).
- CHK start location entries (unit ID 214) are stored only in the start coordinate array and do not use a CUnit slot.
- A returned slot is always inserted right after the head when the free list is not empty, so the next creation uses the current head slot and the creation after that uses the most recently returned slot.
- A failed building placement uses no slot, while the slot returns to the free list two frames later for a failed ground unit placement, as with RemoveUnit, and on the next frame for a failure from a lack of subunit slots.
- Giving P9–P11 directly to CreateUnit skips the creation, so this pointer and the use count do not change.
- At map load, the unit doodads in THG2 use empty slots before the units in the UNIT section, and a Carrier · Reaver with a set hangar count uses Interceptor · Scarab slots right after the parent unit.
- Preplaced units owned by an empty slot · inactive player are not created at all and use no slot.
- Every unit creation takes the free list head once, so counting by following the changes of this pointer counts Scanner Sweep and units created hidden exactly once each, without missing any.

**Caveats**

- The candidate pointer read right before CreateUnit does not by itself decide whether creation succeeds. Right after creation, the check is whether this pointer actually changed or whether that slot's Sprite (CUnit+0x0C) and Uniqueness Identifier (CUnit+0xA5) were updated.
- If another creation action cuts in between reading the candidate pointer and the actual creation, the old candidate address becomes another unit's slot, and values written to the free slot in advance are overwritten by CreateUnit's initialization.
- In the technique of briefly changing this pointer to a specific free slot address to create at a fixed index and then restoring it, the target slot is first checked to be a free slot (Sprite==0, etc.). The game crashes if the target slot is in use, in death processing, or the restore address overlaps.
- Trying to insert free unit slots into another internal list such as the scan list fails because of the offset difference.
- CreateUnit changes synchronized multiplayer game state, so running it inside a local condition branch causes a desync.
- After a failed ground unit placement, Sprite (CUnit+0x0C) is not yet 0 within the same trigger cycle and becomes 0 on the next frame, so within that cycle the failure cannot be told apart from Sprite alone.

**Uses**

- Reads this pointer right before CreateUnit to get the CUnit reference of hero, cursor, bullet-pattern, menu and decoration units at once, and immediately sets HP, Remove Timer, sprite color, control groups and the like.
- Right before creation, briefly changes this pointer to a free slot near the end (for example, slot 1699) to make a fixed-index anchor unit or a fixed slot group, then restores the original pointer.
- Tracks the candidate slot's generation identifier or before/after list changes to catch only newly created units as events, reducing full scans of all 1,700 slots.

<a id="eud-62842c"></a>

## lastDyingUnit

`0x62842C` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

<a id="cunit-14"></a>

## Target Unit

`0x59CCBC` · 4B × 1700 · RW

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

<a id="cunit-7c"></a>

## Auto-Target Unit

`0x59CD24` · 4B × 1700 · RW

Holds the CUnit pointer of the target unit chosen automatically by returning fire when attacked or by reacting to nearby events. It is a field separate from the real attack target the main order aims at (Order Target Unit).

**Behavior**

- When hit by another owner's attack, the hit reaction routine records the attacker (or the Connected Unit of an attacker inside a building) as the Auto-Target Unit candidate, depending on whether there is an AI, building and worker properties, whether it can attack, and weapon range conditions.
- When there is already an attackable target, it is updated only if the new candidate meets the replacement conditions, such as passing the weapon range check.
- Even when Order Target Unit is filled by normal automatic targeting of nearby enemies, Auto-Target Unit can stay 0.
- This field can also be updated by the hit reaction to a bullet that missed, or by the reaction of same-owner allies near the hit unit (±96 pixels).

**Caveats**

- The value also changes from missed bullets or the hit reactions of nearby allies, and when several shooters hit in the same frame only one pointer remains. Auto-Target Unit alone does not show a direct hit or multiple shooters.
- Units with no attack ability (for example, Civilians) do not record the shooter's address even when hit.

**Uses**

- Estimating the shooter of a single hit: uses Auto-Target Unit of a building or combat unit that survived a hit from a single shooter as a secondary signal to find the recent combat opponent.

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

<a id="cunit-11c"></a>

## Irradiated By

`0x59CDC4` · 4B × 1700 · RW

Holds the CUnit pointer of the caster or attacker unit that applied Irradiate (or Weapons.dat Effect 9).

**Behavior**

- When an Irradiate effect (Weapons.dat Effect 9) hits, the attacker unit's CUnit address is written to this field of the hit unit, and if another attacker hits next, it is overwritten with the new attacker's address.

**Caveats**

- It keeps only one pointer, so when several attackers hit in the same frame, only the reference to the last attacker to land can remain.

**Uses**

- Sets a weapon's Weapons.dat Effect to 9, reads +0x11C of the hit unit to trace back the attacker CUnit and then resets it to 0, to build custom hit detection, aggro and special hit effects.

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

<a id="cunit-68"></a>

## Previous Player Unit

`0x59CD10` · 4B × 1700 · RW

A CUnit pointer to the previous unit in the doubly linked list of units owned by the same player. It is 0 for the first unit in that player's list.

**Behavior**

- Updated as a pair with Next Player Unit (CUnit+0x6C) during CreateUnit, GiveUnits and removal to maintain the per-player doubly linked list.
- For living units, the forward and back links match each slot's owner, type, coordinates and reverse links. In the old slot of a removed unit they are cleared to 0.

**Caveats**

- It is a linked list pointer the engine manages, so overwriting it directly can corrupt the list during per-player unit traversal or removal.

<a id="cunit-6c"></a>

## Next Player Unit

`0x59CD14` · 4B × 1700 · RW

A CUnit pointer to the next unit in the doubly linked list of units owned by the same player. It is 0 for the last unit in the list.

**Behavior**

- Starting from the per-player unit list head pointer and following Next Player Unit visits every unit that player owns exactly once.
- Updated as a pair with Previous Player Unit during CreateUnit, GiveUnits, removal and defeat handling.
- KillUnit and RemoveUnit actions without a location, and target rechecks on alliance changes, traverse this per-player list.
- Subunits such as the Siege Tank turret are not linked into the normal active unit list (Previous/Next Unit), but their Next Player Unit points to the parent unit.

**Caveats**

- The old slot of a removed unit keeps some leftover values or has its links cleared to 0, so traversal starts from a valid per-player list head.
- Overwriting engine linked list pointers at will can make per-player traversal, alliance checks and unit removal malfunction or crash.

**Uses**

- Fast traversal of a player's active units: instead of scanning every unit slot, follows Next Player Unit from that player's list head to apply Stim, order step changes and skills only to that player's units.

<a id="cunit-74"></a>

## Order Queue Head

`0x59CD1C` · 4B × 1700 · N/A

An internal pointer to the first node of the linked list of orders (COrder) queued for the unit. EUD access to it is blocked, so it cannot be read or written directly.

**Behavior**

- Used inside the engine to manage the queue of follow-up orders such as Shift queuing, and tied to the check of the global COrder pool's usage threshold of about 90% (1,800 of the default 2,000 entries, 3,600 of the extended 4,000).
- When COrder pool usage goes above about 90%, every queued order except order 0 (Die) · 151 is rejected, and players' Shift-queued orders are all blocked with an error message.

**Caveats**

- The access handler returns failure, so triggers cannot read or write it. If the number of queued orders is needed, see Order Queue Count (CUnit+0x84).

<a id="eud-6283f0"></a>

## Unit Pool In-Use Count

`0x6283F0` · 4B · RO

A global counter of the total number of slots currently allocated and in use in the CUnit pool.

**Behavior**

- It goes up when CreateUnit assigns a slot and goes down when a unit fully finishes death and removal and returns to the free list.
- It counts every object that occupies a CUnit slot: not only active units visible on screen but also hidden units (loaded, in a hangar, in production), scanners and objects in death processing.
- The default native pool limits are 1,700 unit slots (2,500 sprites, 5,000 images, 100 projectiles), and further allocation fails when the pool is full.
- Right after a removal request (RemoveUnit, KillUnit), the switch to the Die (0) order and the moment this counter actually goes down are separate, so there is a delay.
- Even when a unit creation substep fails and returns, not all cleanup and slot returns complete at the same moment.
- For a unit removed with the RemoveUnit trigger this value goes down two frames later, and for a unit killed with KillUnit it goes down on the frame when the Death animation ends and all its images are gone (two frames later for hidden units · Hallucinations).

**Caveats**

- It is a counter the engine manages, so a direct write is not stored and does not take effect.
- It does not equal the number of living units or of objects visible on screen (slots in death processing, hidden units and subunit turrets also take slots, while corpse sprites and standalone decorations use the separate sprite and image pools).
- Values obtained indirectly, such as by creating map revealers, depend on the initial placement count, so they are not the general limit.
- Corpses use the standalone effect pool (500 slots by default), not unit slots, so when many corpses pile up, new corpses are dropped regardless of this value.

**Uses**

- Used as a pool management baseline that watches whether the CUnit pool is near full (close to the 1,700-slot limit) to limit bullet-pattern and decoration creation or reuse existing effect units.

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
