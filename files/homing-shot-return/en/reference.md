# SCR UMS Reference

<a id="eud-656670"></a>

## Weapons.dat - Behavior

`0x656670` · 1B × 130 · RW

A behavior class value that sets how the weapon's projectile flies, homes in and hits.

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

<a id="cbullet-10"></a>

## moveTargetX

`0x64B2F8` · 2B × 100 · DMY

<a id="cbullet-18"></a>

## nextWaypointX

`0x64B300` · 2B × 100 · DMY

<a id="cbullet-5c"></a>

## target

`0x64B344` · 4B × 100 · DMY

The logical storage field that corresponds to a bullet's (CBullet) target unit pointer (target). Remastered's logical projectile table is a stand-in space (initial value 0) that does not supply real source or target data, so this field cannot tell what a bullet hit.

**Behavior**

- The native target unit pointer field at CBullet+0x5C in the real engine. Remastered has no matching logical EUD address. The engine reads it internally on the target-handling branch of the projectile update.
- A real bullet's remaining lifetime is copied from Weapons.dat - Remove After. Depending on the update state, the bullet goes through plain removal or separate target handling that uses this target pointer.

**Caveats**

- In Remastered the logical CBullet array does not follow the real projectile objects, so a map cannot use it to attribute who was hit.
- It has no matching logical EUD address, so triggers cannot read or change it directly.

<a id="cbullet-58"></a>

## targetX

`0x64B340` · 2B × 100 · DMY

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

<a id="cbullet-64"></a>

## source

`0x64B34C` · 4B × 100 · DMY

The logical storage field that corresponds to a bullet's (CBullet) source unit pointer (source). Remastered's logical projectile table is a stand-in space (initial value 0) that does not supply real source or target data, so this field cannot tell who fired a bullet that hit.

**Behavior**

- The native source unit pointer field (source) at CBullet+0x64 in the real engine. Remastered has no matching logical EUD address.
- A hit reaction to a missed bullet or a reaction of nearby allies can also change the auto-target, so this field alone does not prove a direct hit.

**Caveats**

- In Remastered the logical CBullet array does not follow the real projectile objects, so a map cannot use it to attribute a bullet that hit to the unit that fired it.
- It has no matching logical EUD address, so triggers cannot access it directly.

<a id="cbullet-4d"></a>

## state

`0x64B335` · 1B × 100 · DMY

The logical storage field that corresponds to a bullet's (CBullet) progress stage (state). In Remastered it works as a dedicated storage space with initial value 0, separate from the real engine bullets, so it cannot read or change the real projectile state.

**Behavior**

- In the real engine a normal bullet starts in state 0. Returning it to the pool needs both state 5 and no sprite (the state value alone does not describe every removal stage).
- Instant bullets are returned in the next trigger cycle regardless of the Remove After setting, while flying or lifetime-based bullets stay for several trigger cycles depending on their lifetime setting.
- The native progress state field at CBullet+0x4D in the real engine. Remastered has no matching logical EUD address. On update it branches between plain removal and a separate target-handling path.
- A real bullet's remaining lifetime is copied from Weapons.dat - Remove After. During the update, this state value decides between plain removal and separate target handling.

**Caveats**

- Writing or reading this logical field has no effect on the flight or removal state of the real engine bullets.
- It has no matching logical EUD address, so trigger memory access cannot read or change it directly.

<a id="cbullet-4c"></a>

## player

`0x64B334` · 1B × 100 · DMY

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

<a id="dat-orders-23"></a>

## Nothing 2 (Normal)

orders.dat · 23

- **Does** Does nothing and waits for a queued order. AI-controlled burrowed units insert an in-place Unburrow(118) before the next order
- **Ends** Stays if there is no queued order. If there is one, goes on to that order
- **Runs** every 9 frames

<a id="eud-64debc"></a>

## Bullet Pool In-Use Count

`0x64DEBC` · 4B · RW

The number of slots currently in use in the bullet (CBullet) pool. The Valkyrie's Halo Rockets stop creating new projectiles when this value reaches 80, which is 80% of the default pool (100).

**Behavior**

- The default native bullet pool has 100 slots (400 with the high pool setting). When it is full, allocation returns failure.
- Only Halo Rockets (weapon 103) stop creating new bullets when the count in use reaches 80% of the default 100 (80 bullets). Other weapons ignore this 80% threshold and keep firing at 80 or more.
- A normal bullet starts in state 0. Returning it to the pool needs both state 5 and no sprite. When the free list is not empty, a returned bullet goes right after the current first entry and is reused from the second allocation on.
- The Halo Rockets threshold is 80% of the bullet pool limit, so it is 320 with the high pool setting (400 slots).

**Caveats**

- When a bullet is returned depends heavily on the weapon type (instant weapons return it in the next trigger cycle, while flying or lifetime-based bullets hold a slot for several trigger cycles).

<a id="eud-657470"></a>

## Weapons.dat - Maximum Range

`0x657470` · 4B × 130 · RW

The maximum range (in pixels) at which a weapon attack or weapon-based spell can trigger.

**Behavior**

- Even in techniques that use a target unit reference as a spell target, the cast succeeds only when the weapon's maximum range condition is met.
- Range is measured not by center distance but by the approximate distance between collision box edges, and on diagonals the distance is measured about 7.5% shorter, so attacks actually reach farther than head-on.
- A moving attacker gets extra range equal to its stopping distance, and range upgrades add +32 for Marine · Hydralisk, +64 for Dragoon, +96 for Goliath air, and +64 for Bunker.
- Spell casting range uses this value of the weapon that the order's orders.dat weapon (0x665880) points to, plus upgrades, and the minimum range · attack angle are also read from the same weapon.

**Uses**

- Used for helper UI that reads the aim direction and the weapon's maximum range to show range guide dots on screen.

<a id="eud-6566f8"></a>

## Weapons.dat - Effect

`0x6566F8` · 1B × 130 · RW

A value that sets the explosion type or special status effect applied when the weapon hits.

**Behavior**

- A special weapon effect leaves a caster reference on the hit unit on impact. When another shooter hits it again, the reference changes to the new shooter.

**Caveats**

- The handled values are 0–18 and 21 · 22 · 24. When a bullet of a weapon set to 19 · 20 · 23 or to 25 or more hits, the game ends.

**Uses**

- Used for a technique that reads the caster reference left on impact by a special weapon effect to track the shooter that last hit the unit.

<a id="eud-656888"></a>

## Weapons.dat - Splash Inner Radius

`0x656888` · 2B × 130 · RW

Inner splash radius (100% damage zone) of an area-attack weapon.

<a id="eud-6570c8"></a>

## Weapons.dat - Splash Middle Radius

`0x6570C8` · 2B × 130 · RW

Middle splash radius (50% damage zone) of an area-attack weapon.

**Behavior**

- The medium radius and damage amount are read on hit · explosion, so values changed after firing also apply to that bullet, and damage in this zone is exactly half, with a minimum damage of 0.5.

<a id="eud-657780"></a>

## Weapons.dat - Splash Outer Radius

`0x657780` · 2B × 130 · RW

Outer splash radius (25% damage zone) of an area-attack weapon.

**Behavior**

- The outer radius and damage amount are read on hit · explosion, so values changed after firing also apply to that bullet, and damage in this zone is exactly 1/4, with a minimum damage of 0.5.

<a id="eud-656fb8"></a>

## Weapons.dat - Cooldown

`0x656FB8` · 1B × 130 · RW

The base cooldown (in frames) the weapon waits after firing before the next attack.

**Behavior**

- Even if the weapon DAT cooldown is made small, the length of the unit's attack iscript animation can limit the real firing interval.
- A unit's ground · air cooldown (CUnit+0x55 · +0x56) is refilled not on the attackwith frame but right before the attack animation is requested, with the adjusted cooldown plus a random value from -1 to +2.
- For both ground and air attacks, the refilled value is put into both cooldown fields.
- The actual cooldown is this value plus Acid Spore count × max(this value ÷ 8, 3), adjusted for speed and then clamped to 5–250, and the individual spore timers are not read.

**Caveats**

- When a unit's attack order is replaced with a spell order, that spell's rules apply instead of the normal weapon cooldown.

**Uses**

- Used for shot detection and dynamic attack speed: set a distinctive special cooldown value in the weapon DAT, and when an individual unit's cooldown shows that value at the moment of firing, reset it to the wanted wait time.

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

<a id="eud-657040"></a>

## Weapons.dat - Remove After

`0x657040` · 1B × 130 · RW

The base lifetime (removal time) a weapon projectile (CBullet) lasts before it disappears.

**Behavior**

- When the projectile is created, this value is copied to the CBullet remaining-lifetime field (CBullet+0x61). Depending on the update state, the projectile is simply removed or goes through separate target handling.
- For projectiles that hit at once or disappear early, raising this value a lot does not make them live proportionally longer.

**Uses**

- A reference for timing designs that leave the moments just before a projectile disappears out of the filtered targets, when handling projectiles with a lifetime such as the Scarab.

<a id="eud-656ca8"></a>

## Weapons.dat - Graphics

`0x656CA8` · 4B × 130 · RW

A Flingy.dat index (0–208) that sets the look and movement of the weapon's projectile.

**Behavior**

- As with unit graphics, the projectile's look goes through Flingy.dat (209) → Sprites.dat (517) → Images.dat (999) in that order.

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

<a id="cbullet-22"></a>

## turnRadius

`0x64B30A` · 1B × 100 · DMY

<a id="cunit-55"></a>

## Ground Weapon Cooldown

`0x59CCFD` · 1B × 1700 · RW

Stores the remaining cooldown of the ground weapon (in frames). It is filled just before the attack animation starts, with the weapon cooldown plus −1 to +2, and drops by 1 every update; at 0 the next ground attack is possible.

**Behavior**

- While positive, it goes down by 1 whenever the unit update function is called. Units in the hidden list (loaded in a transport, etc.) also count down by 1 together with Main Order Timer, the air weapon cooldown and the spell cooldown when they reach that decrement function.
- The value goes up at the moment of firing, so a transition to a larger value than the previous frame's can be read as a ground attack firing event of that unit.
- Even if the Weapons.dat cooldown or this field is reduced, the length of the unit's attack iscript animation can limit the real minimum firing interval.
- Managed independently of the air weapon cooldown (CUnit+0x56) and spell cooldown (CUnit+0x57) right after it.
- With Acid Spores attached, max(3, floor(base cooldown ÷ 8)) × the spore count is added to the cooldown, and the remaining time of each spore has no effect.
- A Reaver fires its next Scarab only when no Scarab is in flight and Main Order Timer (CUnit+0x54) is 0, and sets that timer to 60 when it fires.

**Caveats**

- Writing a small value such as 1 to suppress attacks can fail, since it drops to 0 on the next update, so a value with some margin is used.
- The offset is not on a 4-byte boundary, so 4-byte writes need matching masks and bit shifts to avoid corrupting the adjacent Main Order Timer and air weapon cooldown.
- When a cooldown rise is used for attack detection, take a new baseline when the target unit or selected object changes, to avoid false detections.
- The firing frame and the frame of actual damage (HP or shield loss) can differ by several frames because of first-shot aiming or projectile travel.
- Units that use a hangar, such as the Reaver, use the Main Order Timer (CUnit+0x54) instead of this field.
- Death processing does not change this field, so a cooldown change cannot tell a combat death · self-destruction · trigger removal apart.

**Uses**

- Per-unit attack speed: right after firing, resets the ground weapon cooldown to a lower or higher value to give different attack speeds per unit or upgrade level, even for the same Unit Type.
- Firing detection and consecutive attack and skill triggers: counts cooldown rises versus the previous frame to implement consecutive attack displays, special skills or helper unit spawns every set number of hits, knockback, and per-frame firing color separation.
- Conditional attack suppression: keeps the cooldown up to block firing when the target's owner or the map rules require attacks to be stopped.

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

<a id="eud-6509a0"></a>

## Trigger Execution Timer (Hyper triggers)

`0x6509A0` · 2B · RW

A 2-byte execution timer that holds the wait left until the next trigger evaluation. Writing 0 at the end of every trigger cycle gives the turbo (hyper trigger) state, where triggers run every logic frame instead of waiting the default 31 frames.

**Behavior**

- The real storage width is 2 bytes. A 4-byte read returns the upper 2 bytes as 0, and a 4-byte write computes and stores only the lower 2 bytes.
- In the default state without turbo, triggers run at 31-frame intervals. Setting this timer to 0 at the end of every trigger cycle makes them run once every logic frame.
- When a Wait action ends or the countdown timer goes from 1 to 0, the engine writes 1 to this shared timer, so the trigger cycle of that same scheduler call is skipped once.
- If a Bring condition on the same location was evaluated earlier during trigger evaluation, CreateUnit · GiveUnits results in the same trigger cycle take effect from the next trigger cycle, while RemoveUnitAt · MoveUnit results take effect at once (with or without turbo).
- Trigger conditions are checked with AND from the front and stop at the first false one. Only triggers with Preserve set are evaluated again in the next trigger cycle.
- Wait(T ms) is released on frame max(1, ⌈T ÷ current speed frame length⌉) after it starts, and triggers skip that frame and run again on the very next frame.
- Wait · Transmission share one wait per player, and while it is in use, other Wait · Transmission actions of the same player stop but other triggers keep running.
- The Bring · Command check cache starts fresh on every trigger cycle, and within the same trigger cycle only KillUnit · KillUnitAt · RemoveUnit · RemoveUnitAt · MoveLocation · MoveUnit clear the cache.
- On the frame a projectile hits, the HP decrease and the resulting Kills · Deaths records are applied before that frame's trigger evaluation.

**Caveats**

- Even with 0 written every trigger cycle, exactly 1 trigger cycle is skipped when a Wait ends or the countdown reaches 0. Adding a write of 0 at the end of another player's triggers does not prevent it.
- A Preserve death counter counts trigger visits, not logic frames, so if the turbo write is missed its time base becomes 31 times longer.
- Classic hyper triggers built from standard Wait groups and EUD turbo that writes 0 to this timer differ in run interval and exceptions, so they do not run on the same cycle.
- When turbo evaluates triggers every frame, unconditionally looping through triggers for every slot or every unselected track ID adds needless frame cost.
- In the trigger cycle where the wait is released, if a Wait · Transmission in a trigger earlier in the list takes the wait first, the resumption of the later trigger is pushed back one more time.

**Uses**

- Writes 0 at the end of every trigger loop so map logic and state updates run every logic frame (about 24 Hz at Fastest).
- Keeps turbo on but spreads heavy scan and calculation routines over intervals with a separate counter, balancing responsiveness and frame cost.
- Even in classic triggers, writes 0 to the turbo timer to get a steady every-frame cycle without Wait hyper triggers.

<a id="eud-665880"></a>

## Orders.dat - Targeting

`0x665880` · 1B × 189 · RW

<a id="eud-664b00"></a>

## Orders.dat - Use Weapon Targeting

`0x664B00` · 1B × 189 · RW

<a id="eud-657998"></a>

## Weapons.dat - Target Flags

`0x657998` · 2B × 130 · RW

A bit mask that sets which targets a weapon or weapon-based spell can attack or cast on.

**Behavior**

- Combines bits for air, ground and terrain with bits such as mechanical, organic and non-building to limit valid targets.
- The bits are 0x01 air, 0x02 ground, 0x04 mechanical, 0x08 organic, 0x10 non-building, 0x20 non-robotic, 0x40 terrain, 0x80 organic or mechanical, 0x100 own, and 0x200 and above are not checked.

<a id="eud-664e00"></a>

## Orders.dat - Energy Technology

`0x664E00` · 1B × 189 · RW

<a id="eud-663320"></a>

## Units.dat - Attack Unit Order

`0x663320` · 1B × 228 · RW

The order ID run when the unit attacks a specific enemy target.

**Behavior**

- Setting a spell order instead of the normal attack order can make the unit follow that spell's cast and range rules instead of the normal weapon cooldown.

<a id="eud-664d40"></a>

## Orders.dat - Animation

`0x664D40` · 1B × 189 · RW

The iscript animation number that the common spell-casting order requests from all of the caster's images. Other orders do not read this field.

**Behavior**

- In the stop branch, the matching end animation depends on the main image's current animation number (for example, 2·5 give 8 and 3·6 give 9).
- Even if an order only returns immediately on the slow path (for example, 12·13), the slow path is separate from the normal update, so it does not mean there is no screen change at all.

**Caveats**

- Playing a death animation on a living unit is a visual effect that is separate from the unit's real death state. Forcing an animation that the target image's iscript does not declare risks a crash.

**Uses**

- Used to play only a specific iscript animation, such as death, on a living object.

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
