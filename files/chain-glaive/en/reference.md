# SCR UMS Reference

<a id="eud-656670"></a>

## Weapons.dat - Behavior

`0x656670` · 1B × 130 · RW

A behavior class value that sets how the weapon's projectile flies, homes in and hits.

<a id="eud-656ca8"></a>

## Weapons.dat - Graphics

`0x656CA8` · 4B × 130 · RW

A Flingy.dat index (0–208) that sets the look and movement of the weapon's projectile.

**Behavior**

- As with unit graphics, the projectile's look goes through Flingy.dat (209) → Sprites.dat (517) → Images.dat (999) in that order.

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

<a id="cunit-117"></a>

## Lockdown Timer

`0x59CDBF` · 1B × 1700 · RW

A timer holding the remaining duration of the Lockdown status effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- If the unit's sprite is re-created, its type changes or it unburrows while the timer is not 0, the engine attaches the Lockdown decoration again through the status decoration reapply path.
- Units with a nonzero timer are excluded from normal multiple selection by the multi-drag selection filter.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.
- Casting it again on a unit already under Lockdown attaches no new overlay, and only the timer changes to the larger of the old and new values.

**Caveats**

- Writing only this timer byte with a nonzero value does not stop a unit that is already moving.
- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Lockdown sphere decoration graphic can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Matrix Timer (+0x114), Stim Timer (+0x115) and Ensnare Timer (+0x116) sit next to it in the same DWORD, so DWORD writes use mask operations.
- Writing only the timer skips main order processing, so an attack order cannot request a new attack animation, but movement already set continues and the subunit is not turned off either.
- Unburrowing a unit under Lockdown through EUD attaches duplicate overlays (in normal play, unburrowing does not proceed during Lockdown).

**Uses**

- Puts a per-type cap on the Lockdown timer to shorten the stun duration of heroes, bosses and the like.
- Reads a specific unit's Lockdown timer to count hit events or schedule follow-up effects.
- Corrects the return of computer units after a status effect ends so they head to the next location on the path they were following.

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

<a id="eud-657998"></a>

## Weapons.dat - Target Flags

`0x657998` · 2B × 130 · RW

A bit mask that sets which targets a weapon or weapon-based spell can attack or cast on.

**Behavior**

- Combines bits for air, ground and terrain with bits such as mechanical, organic and non-building to limit valid targets.
- The bits are 0x01 air, 0x02 ground, 0x04 mechanical, 0x08 organic, 0x10 non-building, 0x20 non-robotic, 0x40 terrain, 0x80 organic or mechanical, 0x100 own, and 0x200 and above are not checked.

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

<a id="eud-656888"></a>

## Weapons.dat - Splash Inner Radius

`0x656888` · 2B × 130 · RW

Inner splash radius (100% damage zone) of an area-attack weapon.

<a id="eud-665880"></a>

## Orders.dat - Targeting

`0x665880` · 1B × 189 · RW

<a id="eud-664b00"></a>

## Orders.dat - Use Weapon Targeting

`0x664B00` · 1B × 189 · RW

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

<a id="eud-657258"></a>

## Weapons.dat - Damage Type

`0x657258` · 1B × 130 · RW

The weapon damage type (normal, explosive, concussive and so on) that sets the damage multiplier by unit size class.

**Behavior**

- The damage type is read on hit, so if it is changed between firing and hit the value at hit time is used, the fraction below 1/256 is dropped after the size multiplier is applied, and the minimum damage is 0.5.

<a id="eud-662180"></a>

## Units.dat - Size Class

`0x662180` · 1B × 228 · RW

The unit size class used to compute the damage multiplier by weapon damage type, such as concussive or explosive.

**Behavior**

- It applies to the whole unit type as a shared value.
- This value of the target's type is read directly every time damage is dealt, so changing it during the game makes existing units also take damage with the new size from the next attack.
