# SCR UMS Reference

<a id="eud-656ca8"></a>

## Weapons.dat - Graphics

`0x656CA8` · 4B × 130 · RW

A Flingy.dat index (0–208) that sets the look and movement of the weapon's projectile.

**Behavior**

- As with unit graphics, the projectile's look goes through Flingy.dat (209) → Sprites.dat (517) → Images.dat (999) in that order.

<a id="eud-656670"></a>

## Weapons.dat - Behavior

`0x656670` · 1B × 130 · RW

A behavior class value that sets how the weapon's projectile flies, homes in and hits.

<a id="eud-657998"></a>

## Weapons.dat - Target Flags

`0x657998` · 2B × 130 · RW

A bit mask that sets which targets a weapon or weapon-based spell can attack or cast on.

**Behavior**

- Combines bits for air, ground and terrain with bits such as mechanical, organic and non-building to limit valid targets.
- The bits are 0x01 air, 0x02 ground, 0x04 mechanical, 0x08 organic, 0x10 non-building, 0x20 non-robotic, 0x40 terrain, 0x80 organic or mechanical, 0x100 own, and 0x200 and above are not checked.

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

<a id="eud-657258"></a>

## Weapons.dat - Damage Type

`0x657258` · 1B × 130 · RW

The weapon damage type (normal, explosive, concussive and so on) that sets the damage multiplier by unit size class.

**Behavior**

- The damage type is read on hit, so if it is changed between firing and hit the value at hit time is used, the fraction below 1/256 is dropped after the size multiplier is applied, and the minimum damage is 0.5.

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

<a id="eud-6636b8"></a>

## Units.dat - Ground Weapon

`0x6636B8` · 1B × 228 · RW

The Weapons.dat index (0–129) the unit type uses to attack ground targets. Value 130 means no weapon.

**Behavior**

- When a unit has a subunit, applying map settings uses the subunit's ground and air weapon entries instead of the parent unit's, and value 130 skips the weapon write.
- The ground · air weapon numbers are read again at every attack check and shot, so after a change existing units also use the new weapon from the next attack.

**Caveats**

- When some secondary orders (for example, area cloaking) are given to another unit, the expected effect may not work if the ground and air weapon numbers do not match.
- When accessing it with a dynamic unit index, read and write with the DWORD offset and byte position kept apart, to fit the 1-byte element width.

**Uses**

- Initialize weapons per unit kind at game start to separate the roles of combat units and non-combat map markers.

<a id="eud-6616e0"></a>

## Units.dat - Air Weapon

`0x6616E0` · 1B × 228 · RW

The Weapons.dat index (0–129) the unit type uses to attack air targets. Value 130 means no weapon.

**Behavior**

- When a unit has a subunit, applying map settings uses the subunit's ground and air weapon entries instead of the parent unit's, and value 130 skips the weapon write.
- A unit created after its graphics and its ground and air weapon numbers are changed is shown with the new body and attacks with the bullets of the new weapons.

**Caveats**

- When some secondary orders are given to a unit, it may not work unless the ground and air weapon number settings are matched too.

**Uses**

- Initialize combat data per unit kind to separate the behavior of combat units and map markers.

<a id="eud-662db8"></a>

## Units.dat - Seek Range

`0x662DB8` · 1B × 228 · RW

The search distance at which an idle or guarding unit automatically spots enemies and starts attacking.

**Behavior**

- It is a separate field from the weapon maximum range and is read for automatic combat target searches.
- At map load, this value is raised to at least the maximum ground · air weapon range ÷ 32, and idle auto-acquisition is checked at (this value + range upgrade tiles) × 32 pixels.
- A cloaked unit's auto-acquisition distance becomes 0 unless it is holding position, and a direct attack order does not look at this value.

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

<a id="dat-orders-107"></a>

## Hold Position (Normal)

orders.dat · 107

- **Does** Stands in place without moving and attacks only targets within range. Searches for a target again each time the order timer (CUnit+0x54) reaches 0
- **Ends** Does not end on its own
- **Runs** every 9 frames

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

<a id="dat-orders-3"></a>

## Guard (Player)

orders.dat · 3

- **Does** Guards in place. Attacks the remembered auto target if it is still an enemy and can be attacked, otherwise searches for nearby targets each time the order timer (CUnit+0x54) reaches 0
- **Ends** Goes on to the units.dat Attack Unit Order when it gets a target (an AI-controlled Siege Tank in Siege Mode goes to Tank Mode(99) in some cases). Stays if there is no target
- **Runs** every 9 frames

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

<a id="game-fc"></a>

## Shared Vision (target-index / trigger-owner bits)

`0x57F1EC` · 4B × 12 · RW

A 48-byte array storing, as a 4-byte bitmask per player, whom each of the 12 players shares vision with. Setting the receiver bit (1 << receiver index) in the 4-byte entry for the vision provider's index (0–11) shares the provider's unit vision with the receiver.

**Behavior**

- It is kept apart from alliance status (Player Alliances), and each player has its own bit (1 << self) set by default.
- Current tile vision is cleared and set again on recalculation rounds, by default about every 100 frames, so right after a shared vision change or after removing a vision unit the old visibility can remain until the next round.
- Also writing 1 to the fog of war update counter (Fog of War Update Counter) pulls the vision recalculation forward to the next frame, so the shared vision change takes effect at once.
- A unit's sight range is decided in this order: blinded (2), some incomplete buildings (4), sight upgrade (replaced with a fixed 11), otherwise the Units.dat sight value. The tile vision writer's valid range is 0–11, and multiple vision sources combine with bitwise OR.
- Even units created for an empty human slot, and their vision, show on the receiver's screen once that slot's shared vision bit is set.
- Running a classic AI script's shared vision opcode for a computer player with no start location may not be enough to set the receiver bit in that computer's entry.
- The 0–11 sight range limit is checked before the ground · air · elevation checks, so the same limit and bitwise OR merging also apply to units that are moving or on high ground.
- A player receiving shared vision can see and select the provider's cloaked units without a detector, and when the sharing is turned off, those units are deselected and hidden unless a detector detects them.
- A cloaked unit detected by a detector is also visible to players who receive shared vision from that detector's owner.

**Caveats**

- Alliance (SetAllianceStatus) and shared vision are separate states, so allying alone does not open vision automatically.
- The default vision recalculation interval is about 100 frames, so right after turning off shared vision or removing a vision unit, visibility does not vanish at once and can remain until the next round.
- With a sight range of 12 or more, the tile vision writer silently ignores it, so after the next recalculation round the unit's vision, and even the unit's own graphic, are no longer visible.
- The receiver bit is set in the provider's entry, so swapping the index and bit roles shares vision in the opposite direction.

**Uses**

- Also writes 1 to the fog of war update counter to switch shared vision per team or per scene with only a short delay.
- Turns the screen and minimap visibility of effect objects on and off without an ownership transfer (GiveUnits): the vision-sharing helper player's unit is changed to a unit type with 0 sight and moved to a corner.
- Shares the vision of units owned by a computer with no start location or by an empty human slot with players, to use them as vision or effect objects.

<a id="eud-663238"></a>

## Units.dat - Sight Range

`0x663238` · 1B × 228 · RW

The default vision radius at which the unit type clears the fog of war.

**Behavior**

- With 0, the unit does not even reveal itself. A larger value widens the vision area.
- Moving a unit with 0 vision to an area that shared vision does not reach can turn off its visibility in the main view and on the minimap without changing its owner.
- For a stopped unit, a change to this value first takes effect at the vision update that runs every 100 frames, and a moving unit lights up with the new radius from the frame it crosses the next 32px tile boundary.
- This value is replaced with 2 when blinded, 4 for an incomplete building and 11 with a sight upgrade (not added), and values of 12 or more are ignored in the vision record. The vision of several units is combined.
- The vision update clears tile vision, paints unit vision again and then updates sprite visibility, all within one frame.

**Caveats**

- When a unit's attack order is replaced with a spell order, the cast range can be tied to vision.
- When the radius is reduced, outer tiles that are already lit stay lit until the next vision update.

**Uses**

- Move an effect carrier with 0 vision outside shared vision to switch it between shown and hidden without transferring ownership.
- Used to build temporary vision units that reveal only a specific team or map area.

<a id="dat-units-101"></a>

## Map Revealer

units.dat · 101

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

<a id="eud-51ce98"></a>

## Fog of War Update Counter

`0x51CE98` · 4B · RW

A counter of the frames left until the whole Fog of War is recalculated. It cycles with a default period of about 100 frames (99→0). On the round where the value is 0, the vision tiles are reset and then recalculated.

**Behavior**

- After the counter reaches 0 it wraps to 99. On the round where it is 0, all vision tiles are reset and then turned on again from the current vision sources.
- Even when a vision unit is removed or moves, the area it passed stays visible until the next recalculation round, which then trims it to the current radius.
- Unit vision is repainted on this cycle's round or when the unit crosses a 32px tile boundary, and a changed Units.dat - Sight Range value is read again at that time.
- Multiple vision sources combine into one vision area. For images attached to a parent unit, such as turrets, drawing starts when the parent is visible, and then the fog state at the turret's position also decides its brightness or hiding.
- Lowering the counter to bring the next update round forward cuts the delay before a shared vision or vision radius change shows on screen.
- Vision recalculation runs before the triggers of the same frame, so if a trigger writes 1, it becomes 0 on the next frame, and vision and the screen · minimap fog are brought up to date then.

**Caveats**

- Changing Units.dat - Sight Range of a unit that is standing still does not update the vision display at once. It updates on the next recalculation round or after the counter is brought forward.
- The starting phase of the vision recalculation cycle can differ from game to game. Some positioned graphics created right before a recalculation can briefly go missing, unlike persistent graphics.
- Graphics that were already in vision when created and graphics whose vision opened later can show up at different times. Missing horizontal rows in dense scenes have a different cause from decorations missing because of vision recalculation.

**Uses**

- Updates the counter quickly together with a Shared Vision switch or placing and removing temporary vision units, so vision changes for a given team and area show on screen without the default 100-frame wait.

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

<a id="cunit-e4"></a>

## Visibility Status

`0x59CD8C` · 4B × 1700 · RW

A per-player detection bitmask of the unit. A unit that is not cloaked always reads 0xFFFFFFFF, which cannot be used to judge vision; on a cloaked unit (Status Flags 0x100 · 0x200) the bits of the players that detect it are refreshed every 30 frames.

**Behavior**

- A unit that is not cloaked always reads 0xFFFFFFFF regardless of the unit or the vision conditions, so actual fog of war · vision visibility cannot be determined.

**Caveats**

- Reading this field cannot tell whether a specific player sees the unit, and the vision-related tile flags, fog mask and logical sprite visibility flags also do not return the real vision state through EUD reads.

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

<a id="eud-662180"></a>

## Units.dat - Size Class

`0x662180` · 1B × 228 · RW

The unit size class used to compute the damage multiplier by weapon damage type, such as concussive or explosive.

**Behavior**

- It applies to the whole unit type as a shared value.
- This value of the target's type is read directly every time damage is dealt, so changing it during the game makes existing units also take damage with the new size from the next attack.
