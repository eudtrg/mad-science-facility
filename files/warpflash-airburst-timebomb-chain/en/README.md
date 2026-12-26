# Vulture Torpedoes That Explode Twice

## What the video shows
- Top left (`[J]`): a Vulture fires at three nearby Marines. After the first blast a crater flashes white and fades until only faint smoke remains, and 48 frames later a second blast with an EMP shockwave look hits the Marines again. The Jim Raynor Vulture (stock weapon) on the top right only hits its main target.
- Bottom (`[K]`): a torpedo aimed at a distant Zealot bursts in mid-air on the way, hitting the Zerglings in between, then turns into a smoking second-stage torpedo that chases down the fleeing Zealot.
- `[L]`: the arena resets and replays.

## Concepts
```
 Vulture weapon 4 ──▶ flingy 158 ──▶ image 541 (stage-1 torpedo, Warp Flash fuse)
        │  slow homing flight (2.5 pixels/frame)
        │
        ├─ hits within 48 frames ──▶ first damage + leaves a crater (image 544)
        │                            bullet waits to be removed · crater fades 48 frames ──▶ second damage + EMP look
        │
        └─ flies past 48 frames ──▶ first blast in mid-air + becomes a smoking torpedo (image 544), still homing
                                     on hit or when the 90-frame lifetime ends ──▶ second damage + EMP look

 ① Warp Flash fuse   ② Turn suppression and slow homing   ③ Lifetime cap
```

### ① Warp Flash on a bullet — a 48-frame self-fuse
→ Concept card: [Images and iscript](concepts/iscript.md)

Drawing function `17` (Warp Flash) is brightest white the moment it attaches, fades one step every 3 frames, and forces `Anim 1` (the destroy animation) at exactly frame 48. Set [Images.dat - Drawing Function](reference.md#eud-669e28) to `17` for both the stage-1 torpedo image 541 and the stage-2 image 544.
- Bullet updates run images with the current bullet's address filled in. So a Warp Flash firing on a bullet does not hit a null-pointer crash.
- **Short-range hit**: image 541 deals the first damage and disappears, leaving image 544 attached. The bullet stays in its waiting-for-removal state (state 5); 544 flashes white and fades to smoke over 48 frames, then its own Warp Flash deals the second damage, shows the EMP shockwave image (556, 7 frames) and returns the bullet slot cleanly.
- Change image 544's [Images.dat - Iscript ID](reference.md#eud-66ec48) to `249`. It loops smoke forever and, on `Anim 1`, produces the EMP-look image and the damage. The stock script `315` is a 28-frame smoke that ends before frame 48, so the second blast would be lost.
- **The EMP is only a look.** The damage goes through [Weapons.dat - Effect](reference.md#eud-6566f8) `3` (enemy splash); there is no EMP effect removing shields or energy.
- All three images (541 with 68 frames, 544 with 14, 556 with 7) only call animations within their frame range, so no rock appears.

### ② Turn suppression and slow homing — bursts in mid-air and transforms
→ Concept card: [Flingy](concepts/flingy.md)

Stock Warp Flash resets its 48-frame counter every time an image with graphic turns enabled changes direction.
- Turn off [Images.dat - Graphics Turns](reference.md#eud-66e860) for image 541 with `0` so the counter keeps running through homing turns.
- Lower flingy 158's [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) to `640` (2.5 pixels/frame). At the stock `8533` (33.3 pixels/frame) it crosses the Vulture's range in 5 frames and never reaches frame 48. At this speed, a bullet flying farther than about 120 pixels passes frame 48 in mid-air.
- Set [Weapons.dat - Behavior](reference.md#eud-656670) to `1` (homing). Both stages turn and chase a fleeing target.
- As a result the long-range torpedo bursts in mid-air at exactly frame 48 even while turning, and the bullet stays in homing flight (state 2) while it becomes the smoking torpedo (image 544) and keeps chasing.
- The blasts deal area damage through [Weapons.dat - Effect](reference.md#eud-6566f8) `3` and [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) `96`. A splash type still deals damage with an empty target pointer, so the second blast lands even if the first one killed the main target.

### ③ 90-frame lifetime cap — no crash from endless kiting
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

If the stage-2 torpedo chases a target that keeps dodging until frame 96 (48 + 48), the second Warp Flash fires and the images run out through 544 → 556 (7 frames) → `end`. But the bullet is still in homing flight (state 2), so 7 frames later, when the last image 556 ends, the flying bullet's sprite becomes empty and the game crashes.
- Cap weapon 4's [Weapons.dat - Remove After](reference.md#eud-657040) at `90` (below 96). At frame 90 the engine itself moves the bullet to waiting-for-removal (state 5) and produces the second blast and EMP look, so endless kiting causes neither a crash nor a bullet slot leak.
- With the stock lifetime of `255` frames this crash cannot be avoided.

### If any one of the ten fields is missing
```eps
dwwrite(0x656CA8 + 4 * 4, 158);     // Weapons.dat - Graphics: flingy 158
bwrite(0x656670 + 4, 1);            // Behavior: homing
bwrite(0x657040 + 4, 90);           // Remove After: below 96
bwrite(0x6566F8 + 4, 3);            // Effect: enemy splash
wwrite(0x657780 + 4 * 2, 96);       // Splash Outer Radius
dwwrite(0x6C9EF8 + 158 * 4, 640);   // Flingy.dat - Top Speed
bwrite(0x66E860 + 541, 0);          // Images.dat - Graphics Turns (541)
bwrite(0x669E28 + 541, 17);         // Drawing Function (541): Warp Flash
bwrite(0x669E28 + 544, 17);         // Drawing Function (544): Warp Flash
dwwrite(0x66EC48 + 544 * 4, 249);   // Iscript ID (544): smoke → EMP look + damage
```
- [Weapons.dat - Graphics](reference.md#eud-656ca8): the stock fragmentation grenade (flingy 145) is fired and the two-stage chain never happens.
- [Weapons.dat - Behavior](reference.md#eud-656670): the bullet flies straight to a fixed point (state 1) and cannot chase a fleeing target.
- [Weapons.dat - Remove After](reference.md#eud-657040): with the stock 255 frames, endless kiting triggers the crash above.
- [Weapons.dat - Effect](reference.md#eud-6566f8): with single hit (`1`) the mid-air burst deals no area damage, and if the first hit kills the main target the second ends with zero damage.
- [Weapons.dat - Splash Outer Radius](reference.md#eud-657780): a radius of 0 leaves the search box empty, so neither blast deals area damage.
- [Flingy.dat - Top Speed](reference.md#eud-6c9ef8): too fast to reach the 48-frame mid-air window.
- Image 541's [Images.dat - Graphics Turns](reference.md#eud-66e860): every turn resets the counter, so the burst and transformation keep getting delayed.
- Image 541's [Images.dat - Drawing Function](reference.md#eud-669e28): the stage-1 torpedo has no fuse, so there is no mid-air burst or transformation.
- Image 544's [Images.dat - Drawing Function](reference.md#eud-669e28): 544 never leaves its endless smoke loop, the second blast misfires and bullet slots keep leaking.
- Image 544's [Images.dat - Iscript ID](reference.md#eud-66ec48): the stock 28-frame smoke ends before frame 48 and the second blast is lost.

## Caveats
- **Keep the lifetime below 96 frames.** `90` is recommended. At 96 or more, a stage-2 torpedo chasing an endlessly dodging target flies on without a sprite and crashes the game.
- **Change the crater script and drawing function as a pair.** Setting image 544's iscript to `249` without drawing function `17` traps 544 in its smoke loop forever and keeps leaking bullet slots. `setCraterScript()` rejects unpaired changes.
- **The Battlecruiser's Yamato Gun changes too.** All ten fields are global tables shared by every player, and flingy 158 and images 541/544 are shared with the Yamato Gun (weapon 30), so Yamato in the same map also becomes a two-stage time bomb. The Jim Raynor Vulture (weapon 5) uses a separate slot and stays stock. `restoreAll()` restores all ten fields.
- **Every byte in a drawing function's aligned 4-byte group must stay below 18.** Images 540–543 become `[9, 17, 0, 9]` and 544–547 become `[17, 0, 0, 0]`. When writing 4 bytes at once, preserve the neighboring images' values.
- **Change speed and radius only within the allowed range.** The setters accept top speed `128`–`4096` and outer radius `16`–`256`. Too fast and the torpedo never reaches the mid-air window.
