# SCR UMS Reference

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

<a id="cunit-1c"></a>

## Next Target Waypoint X

`0x59CCC4` · 2B × 1700 · RW

The X coordinate of the unit's next target waypoint (pixels, 16-bit). It pairs with the adjacent CUnit+0x1E (Y coordinate).

**Behavior**

- Read in the engine's movement and path-following process together with the final move destination (Target Pos, CUnit+0x10/+0x12) and the next movement waypoint (Next Movement Waypoint, CUnit+0x18/+0x1A).
- In Halt movement or custom movement, setting the current position, destination and waypoint fields together reduces unwanted path correction.
- A value written by a trigger takes effect in the movement step of the next frame, and is used for the turn direction calculation and the arrival alignment check when the next movement waypoint (CUnit+0x18) equals the current position.

**Caveats**

- It is a pixel (×1) coordinate, a different unit from Halt X Coordinate (CUnit+0x2C), which is in 256× fixed point.
- Writing this field alone does not make a stopped unit move at once. It is handled together with the destination, Halt and movement state.
- Buildings and doodad units with a top speed of 0 are left out of movement processing, so a value written to this field is not used for movement.

**Uses**

- Updated together with the position, destination, waypoint and facing direction fields to implement custom movement or position control of air effects.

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
