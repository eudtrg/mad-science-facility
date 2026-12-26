# A Glave Wurm That Bounces 256 Times Between Three Targets

## What the video shows
One Kukulza (Mutalisk) attacks three Vultures standing in a triangle. The Vultures are targets with max HP raised to 20,000 and held in place.

- `[J]`: Stock behavior: the shot bounces three times and ends.
- `[K]`: The shot charges in place briefly, then darts between the three Vultures 256 times, dealing the same damage every hit.
- `[L]`: The same 256 bounces, but the damage quickly drops to almost nothing and then spikes back up four times at regular intervals. Afterwards you can move the shooter and attack again yourself.

## Concepts
```
 Fire (Behavior 1)    ── ① created with 0 bounces left (only 7 fills in 3)
        │ next frame, set Behavior to 7
        ▼
 Charge 63 frames     ── ② bullet image 511 → charge 94 → ignition 60 sends sigorder 1
        │                 the engine rereads Behavior here → 7 enters the bounce state
        ▼
 Bounce               ── ③ subtract 1 per hit, stop at 0 → 0 wraps to 255, 256 hits
        │
        ▼ every hit
 Decay                ── ④ effect 15: same damage every time / effect 1: divided by powers of 3, recovers every 64 hits
```

### ① Bounce count at creation — only behavior 7 fills in 3
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- When creating a bullet, the engine clears [remainingBounces](reference.md#cbullet-63) to 0 and fills in 3 only if [Weapons.dat - Behavior](reference.md#eud-656670) is `7` (bounce). Fire with `1` (fly and follow) and it stays at 0.
- So load Kukulza's weapon `49` with `1`, fire, and switch it to `7` on the first frame the larger of the shooter's [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56) rises from 0, which is the frame after firing. When the 256 hits are done, load `1` again.

```eps
// make the next shot start with 0 bounces left
function armUnderflowShot(w) {
    bwrite(WPN_BEH + w, 1);
}

// keep it at 7 from the frame after firing until the chain ends
function switchToBounceBehavior(w) {
    bwrite(WPN_BEH + w, 7);
}
```

### ② Delayed ignition — behavior is reread when charging ends
→ Concept card: [Images and iscript](concepts/iscript.md)
- The bullet stays frozen in place until it gets an order signal. Bullet image 511 lays charge image 94 underneath, and 94 waits 63 frames before spawning ignition image 60. When 60 sends `sigorder 1`, the engine rereads Behavior at that moment and, if it is `7`, enters the bounce state with 0 bounces left. Switching to 7 on the frame after firing gets caught by this reread.
- Build the chain with [Images.dat - Iscript ID](reference.md#eud-66ec48): 511 gets `56`, 94 gets `53`, 60 gets `264`. Set [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `1` for 60 only, and `0` for 94 and 511.
- So that sprite 185, shown when the bullet ends, does not run the ignition script, first change sprite 185's [Sprites.dat - Image](reference.md#eud-666160) to `510`.
- Fix the weapon's [Weapons.dat - Graphics](reference.md#eud-656ca8) to `165` (the Glave Wurm bullet), and use [Weapons.dat - Minimum Range](reference.md#eud-656a18) `96` with [Weapons.dat - Maximum Range](reference.md#eud-657470) `256` so the charge spot sits outside the target group.

```eps
// change sprite 185 to 510 first so the bullet-end graphic does not spawn the ignition script
function enableUnderflowAssets() {
    wwrite(SP_IMG + 2 * 185, 510);
    bwrite(IMG_FULL + 94, 0);
    bwrite(IMG_FULL + 511, 0);
    bwrite(IMG_FULL + 60, 1);
    dwwrite(IMG_ISCRIPT + 4 * 60, 264);   // ignition: sends the signal, damages on every bounce
    dwwrite(IMG_ISCRIPT + 4 * 94, 53);    // charge: spawns the ignition image after 63 frames
    dwwrite(IMG_ISCRIPT + 4 * 511, 56);   // bullet: lays the charge image underneath and waits
    dwwrite(FLINGY_SPEED + 4 * GLAVE_FLINGY, BOUNCE_SPEED);
}
```

### ③ Underflow — 0 minus 1 is 255
- The bounce state subtracts 1 from the remaining count on each hit and stops at 0. Starting from 0, the first hit makes it 255 so it does not stop; it bounces 255 times from 255 down to 1, and with the final hit that makes 256 hits.
- The next target is one enemy within 96 pixels, excluding the current and the previous target. Three units in a triangle with sides of 96 pixels or less get cycled A, B, C forever.
- While charging the bullet is frozen, so speed does not matter there, but bullet speed sets how long the 256 hits take. With the Glave Wurm bullet's [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) at `16384` (64 pixels per frame) and sides of about 56 pixels, each bounce takes about 1 frame, so one shot including charge and approach ends in about 335 frames (about 14 seconds). At `2048` the 256 hits alone take about 85 seconds.
- Set [Weapons.dat - Remove After](reference.md#eud-657040) to `255`. The lifetime does not decrease while bouncing, so all 256 hits finish.

### ④ Decay — effect 1 divides by powers of 3
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)
- [Weapons.dat - Effect](reference.md#eud-6566f8) `1` (Normal Hit) divides bounce damage by a power of 3 (mod 256) only while the behavior is `7`. The divisor for hit k is `3^(k+2) mod 256`.
- Multiplying 3 by itself 64 times brings the remainder mod 256 back to 1, so hits 62, 126, 190 and 254 deal the full `18` from [Weapons.dat - Damage Amount](reference.md#eud-656eb0) again. The next hit deals 6, the one after 2, and most of the rest the minimum 0.5. Since 3 and 256 are coprime, the divisor is always odd and never 0. The 256 hits add up to about 236.
- Effect `15` (Yamato Gun) fixes the divisor at 1, so all 256 hits deal 18, a total of 4,608 against 0 armor.

## Caveats
- **Shared tables affect other units too.** The weapon fields apply to every player's Kukulza (Mutalisk) using weapon `49`. Images 511, 94 and 60, sprite 185 and bullet 165's speed are shared tables, so while this is on, every player's regular Mutalisk (weapon `48`) Glave Wurm also charges for 64 frames and then flies fast, and other stock effects using these images and sprites play with the changed scripts.
- **Follow the on and off order.** To turn on, change sprite 185 to 510 first, then the image scripts. To turn off, restore image 60's script to stock `34` first, then set sprite 185 back to `60`. If 185 is 60 while image 60 still has the ignition script, the graphic spawned when a bullet ends sends an order signal and the game freezes. The video removes the shooter and targets and waits until charging is over (72 frames after firing) before restoring the tables.
- **Turn on the full-iscript bit for image 60 only.** With 60 off, it cannot receive the bounce damage animation. With 94 on, it jumps outside its script range on a bounce; with 511 on, it runs the start of its script on every bounce and leaves a "rock" (a stray rock graphic over the unit).
- **Keep behavior 7 until the chain ends, and fire one shot at a time.** The decay checks for behavior 7 when calculating damage, so keep it at 7 after ignition until all 256 hits are done. A second shot fired meanwhile is created with 7 and gets no underflow, so the video holds the shooter's cooldown at `90` until the chain ends.
- **Run everything identically in every player's triggers on the same frame.** Every write is to a global table and firing is detected from the shooter's cooldown, a synced value, so it works in multiplayer as is. Only the demo map's `[J]`, `[K]`, `[L]` and `[F12]` key inputs are single-player only.
