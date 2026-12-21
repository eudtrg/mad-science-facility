# SCR UMS Reference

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

<a id="eud-661518"></a>

## Units.dat - Staredit Availability Flags

`0x661518` · 2B × 228 · RW

Bit flags that set whether the unit appears in the map editor palette and whether it can be used in briefings and triggers.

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

<a id="eud-662180"></a>

## Units.dat - Size Class

`0x662180` · 1B × 228 · RW

The unit size class used to compute the damage multiplier by weapon damage type, such as concussive or explosive.

**Behavior**

- It applies to the whole unit type as a shared value.
- This value of the target's type is read directly every time damage is dealt, so changing it during the game makes existing units also take damage with the new size from the next attack.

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

<a id="eud-628434"></a>

## firstRevealer

`0x628434` · 4B · RW*

> Only a valid CUnit pointer or 0 takes effect (invalid values are ignored)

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

<a id="eud-657678"></a>

## Weapons.dat - Upgrade Bonus

`0x657678` · 2B × 130 · RW

The bonus damage added each time the attack upgrade linked to this weapon goes up one level.

**Behavior**

- At map load, only the entries customized in the UNIS/UNIx section are written to the runtime DAT table. The default-value flag does not restore values overwritten earlier.
- At map load, unit settings are processed in reverse order from 227. A unit with a subunit uses the subunit's ground and air weapon entries, and weapon number 130 is skipped.
- This value and the attacker's upgrade level are read on hit, so if they are changed between firing and hit, the values at hit time go into the damage.

**Caveats**

- It applies to every unit that shares the same weapon ID, so the original value is restored after a temporary bonus change.
- Irradiate tick damage does not read this value or the upgrade level, so changing them leaves Irradiate damage the same.

**Uses**

- Adjust it at game start together with the weapon's base damage to rework unit roles.
- Used for buff and power-up rules that temporarily change bonus damage and then restore it, with death counts and switches marking when it turns on and off.

<a id="eud-6571d0"></a>

## Weapons.dat - Upgrade

`0x6571D0` · 1B × 130 · RW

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

<a id="cunit-60"></a>

## Shield Points

`0x59CD08` · 4B × 1700 · RW

Holds the unit's current shields as a raw fixed-point value (displayed shields × 256). Used for damage settlement, the status panel display and shield regeneration checks.

**Behavior**

- Like HP, it is stored as a raw value equal to the displayed value times 256. A raw value of 1–255 shows as less than 1 shield, but it is still distinct from a raw 0.
- In damage calculation, the shield path first subtracts from the raw shield value and stores it, then runs the follow-up checks and subtracts the rest from HP.
- The default status panel update compares the current HP, shields and energy and reflects them in the display data.
- The Shield Battery's automatic recharge search (range 128px) does not stop at the first candidate; it requests an approach for every candidate that passes the same-owner and low-shields conditions.
- Whether a unit has shields and its maximum are defined in Units.dat Has Shields and Shield Amount, and the actual current value is updated in this instance field.
- Combat damage is taken from shields only when the raw shield value is 256 or more, and the deduction is capped at the current value, so shields never go negative and raw values 1–255 do not block damage.
- Within one frame, natural shield regeneration (raw value +7), combat damage deduction and trigger execution run in that order, so triggers read and write the value after regeneration and damage are done.

**Caveats**

- Comparisons and arithmetic are done in × 256 units. Using the displayed value as is applies only 1/256 of the wanted amount.
- When implementing custom direct damage, the invincible state (Invincible), Defensive Matrix absorption, shields absorbing first and the HP floor are handled separately.
- Within the same frame, depending on the order of the engine's natural shield regeneration, damage settlement and trigger writes, leftover shields can still be consumed even if shields are overwritten with 0.
- This is synchronized multiplayer state, so changing it differently by local conditions causes a desync.
- For a unit with units.dat Has Shields off, a value written to this field is not used for the status display · damage absorption · natural regeneration.
- The game crashes when a unit whose image has no shield-hit overlay, such as a trap with Has Shields turned on, takes damage while it still has shields.

**Uses**

- Custom shield regeneration and damage systems: adds to or subtracts from the raw shield value directly by Unit Type and player upgrade level to implement upgraded shield regeneration or fixed damage rules.
- Custom HP and shield bars and number displays: normalizes the raw HP and Shield Points values to show tick bars or dot graphic numbers under the unit.
- Combat damage measurement: sums the net decrease of HP and Shield Points before and after firing to compute each shooter's actual hits and damage.

<a id="eud-6647b0"></a>

## Units.dat - Has Shields

`0x6647B0` · 1B × 228 · RW

<a id="dat-upgrades-15"></a>

## Protoss Plasma Shields

upgrades.dat · 15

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

<a id="eud-65fec8"></a>

## Units.dat - Armor

`0x65FEC8` · 1B × 228 · RW

<a id="eud-6635d0"></a>

## Units.dat - Armor Upgrade

`0x6635D0` · 1B × 228 · RW

<a id="eud-515b84"></a>

## Damage type/factor multipliers vs unit size

`0x515B84` · 20B × 5 · RW

<a id="eud-657258"></a>

## Weapons.dat - Damage Type

`0x657258` · 1B × 130 · RW

The weapon damage type (normal, explosive, concussive and so on) that sets the damage multiplier by unit size class.

**Behavior**

- The damage type is read on hit, so if it is changed between firing and hit the value at hit time is used, the fraction below 1/256 is dropped after the size multiplier is applied, and the minimum damage is 0.5.
