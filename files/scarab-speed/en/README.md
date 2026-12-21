# Reaver Scarab Speed Control (0.25× to 2.5×, 360° Homing)

## What the video shows
Reavers and enemy targets line up across a 240-pixel range. The bottom HUD shows the active act and each lane's flight ticks.

- `[J]` **Stock iscript paths (0.5× / 1× / 1.5× / 2× simultaneous race)**: four Reavers fire on the same tick at 0.5× Ensnare (`8 px/f`), 1× stock (`16 px/f`), 1.5× Stim (`24 px/f`) and 2× direct velocity (`32 px/f`), arriving and detonating in strict speed order.
- `[K]` **Flingy mode swap (0.25× / 0.5× / 1× / 2.5× simultaneous race)**: the same four lanes switch movement mode to compare 0.25× crawl (`4 px/f`) up to 2.5× hyper-speed (`40 px/f`). Even the 0.25× Scarab keeps its normal trail, reaches the target well within its 90-tick lifetime, and detonates cleanly.
- `[L]` **360° curved homing (moving targets)**: two Reavers fire 0.4× slow and 2.5× fast Scarabs at two enemy Siege Tanks shuttling north and south. Both keep their assigned speeds through sharp turns and curve cleanly into the moving targets.

## Concepts
```
 Stock Scarab (Flingy Movement Type = 2; iscript 160 runs `setflspeed 2048` + `move 16` every frame)
   │
   ├─ ① Status modifier path (0.5× / 1.5×)
   │     Ensnare Timer (+0x116) / Stim Timer (+0x115) or Status Flags (0x10000000)
   │     → iscript `move 16`'s built-in modifier scales speed to 8 px/f or 24 px/f
   │
   ├─ ② Direct velocity vector (2× straight line)
   │     Keep Current Speed 1 (+0x38 == 4096) intact and double Move Speed On X/Y-Axis (+0x40/+0x44)
   │     → flies straight at 32 px/f while preserving the engine's 16 px arrival snap
   │
   └─ ③ Flingy mode swap (0.25× to 2.5× arbitrary speed, 360° homing)
         Flingy Movement Type (+0x27) = 1 · Acceleration (+0x48) = 0x7FFF · rewrite Top Speed (+0x34) each frame
         → next frame's movement update computes direction table × Top Speed, tracking cleanly at any heading
```

### ① Status modifier path — rides the stock `move 16` multiplier
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

A Scarab (unit `85`) has [Flingy Movement Type](reference.md#cunit-27) `2`, and its walking script (`160`) runs `setflspeed 2048` and `move 16` every frame. Editing [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) or [Flingy Top Speed](reference.md#cunit-34) alone therefore has no effect.
- `move 16` starts from `4096` (`16 px/f`) and applies the status modifier `b = (Stim ≠ 0) + (Speed Flag ≠ 0) − (Ensnare ≠ 0)`.
- Keeping [Ensnare Timer](reference.md#cunit-116) non-zero (such as `64`) gives `b < 0`, halving speed to `2048` (`8 px/f`, **0.5×**).
- Keeping [Stim Timer](reference.md#cunit-115) non-zero or setting the speed-upgrade bit (`0x10000000`) in [Status Flags](reference.md#cunit-dc) gives `b > 0`, raising speed to `6144` (`24 px/f`, **1.5×**). Enabling both still caps at 1.5×.

### ② Direct velocity vector — hits 2× while preserving arrival snap
→ Concept card: [flingy](concepts/flingy.md)

Each frame runs unit movement, then sprites/iscript, then triggers. By trigger time, `move 16` has already written next frame's [Current Speed 1](reference.md#cunit-38) and [Move Speed On X-Axis](reference.md#cunit-40)/[Move Speed On Y-Axis](reference.md#cunit-44).
- Leaving [Current Speed 1](reference.md#cunit-38) at `4096` and writing `8192` (`32 px/f`) into [Move Speed On X-Axis](reference.md#cunit-40) lets the next straight-line step advance at **2×** speed.
- Arrival snapping compares remaining distance against [Current Speed 1](reference.md#cunit-38), not the vector length. Because `+0x38` stays at `4096`, the Scarab snaps cleanly inside 16 pixels instead of overshooting.
- Even on open flat ground, pathfinding inserts an intermediate [Next Movement Waypoint X](reference.md#cunit-18) that a `32 px/f` step can jump past and waste 3 ticks reversing to. Pinning the waypoint straight to `(targetX, posY)`, keeping [Velocity Direction 1](reference.md#cunit-23) and [Current Direction 2](reference.md#cunit-4a) at East (`64`), and preserving ignore-collision (`0x200000`) in [Status Flags](reference.md#cunit-dc) keeps every tick at a full `32 px/f`.

```eps
// Paths ① & ② (keep stock movement mode +0x27 == 2; call each frame on flying Scarabs)
function applySlowEnsnare(scarab) { bwrite(scarab + 0x116, 64); } // 0.5x (8 px/f)
function applyFastStim(scarab)    { bwrite(scarab + 0x115, 64); } // 1.5x (24 px/f)
function applyDirectVelocityEast(scarab, vx, targetX) {           // 2.0x straight East (vx = 8192)
    dwwrite(scarab + 0xDC, dwread(scarab + 0xDC) | 0x00200000);   // avoid target-hitbox detour on 32px steps
    if (dwread(scarab + 0x38) == 4096) {
        const uy = wread(scarab + 0x2A);
        dwwrite(scarab + 0x18, (uy << 16) | targetX);             // bypass mid-flight A* sub-waypoint
        bwrite(scarab + 0x23, 64); bwrite(scarab + 0x4A, 64);     // lock East heading
        dwwrite(scarab + 0x40, vx); dwwrite(scarab + 0x44, 0);
    }
}
```

### ③ Flingy mode swap — 0.25× to 2.5× and 360° homing on stock iscript
→ Concept card: [Images and iscript](concepts/iscript.md)

Swapping [Images.dat - Iscript ID](reference.md#eud-66ec48) to another unit's slower script causes blinking (frames outside the 17-frame Scarab graphic) and spawns sprite 0 (a rock) when detonation requests an undeclared animation. Switching movement mode instead achieves any speed without touching script `160`.
- On a flying Scarab running [Move&Attack (Scarab)](reference.md#dat-orders-65) (before state `6`), set [Flingy Movement Type](reference.md#cunit-27) to `1` and [Flingy Acceleration](reference.md#cunit-48) to `0x7FFF`, and rewrite [Flingy Top Speed](reference.md#cunit-34) (`pixels/frame × 256`) every frame.
- Even though script `160` still runs `setflspeed 2048` and `move 16`, the trigger overwrites `+0x34` at the end of the frame. Next frame's movement step clamps speed straight to `+0x34` via `0x7FFF` acceleration and recomputes `(X, Y)` velocity along [Current Direction 2](reference.md#cunit-4a).
- Modes other than `2` halve the unit's turn step, so setting [Flingy Turn Radius](reference.md#cunit-22) to `54` preserves the stock `27` turn rate (and `120` enables tight curved homing).
- From `1024` (0.25×, `4 px/f`) to `10240` (2.5×, `40 px/f`), the native trail (`sprol 373`) and explosion (`useweapon 82`) work untouched with zero global DAT edits.

```eps
// Path ③ (stock iscript 160 untouched; arbitrary speed + 360-deg homing; call each frame)
function applyFlingySpeed(scarab, speedPx256, turnRadius) {
    if (speedPx256 > 4096) dwwrite(scarab + 0xDC, dwread(scarab + 0xDC) | 0x00200000);
    bwrite(scarab + 0x27, 1);           // Flingy Movement Type: 2 -> 1
    wwrite(scarab + 0x48, 0x7FFF);      // Flingy Acceleration: lock to Top Speed in 1 tick
    bwrite(scarab + 0x22, turnRadius);  // Flingy Turn Radius (halved outside mode 2)
    dwwrite(scarab + 0x34, speedPx256); // Flingy Top Speed: re-applied after setflspeed 2048
}
```

## Caveats
- **Per-frame trigger execution is required.** `move 16` overwrites the velocity vector in path ② and `setflspeed 2048` overwrites [Flingy Top Speed](reference.md#cunit-34) in path ③ every frame. Run with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
- **Path ② only holds on straight segments.** Whenever turning or tracking a moving target changes [Current Direction 2](reference.md#cunit-4a), the engine immediately recomputes `+0x40/+0x44` from `+0x38`. Use path ① or ③ for angled or moving-target shots.
- **Stay within the Scarab's 90-tick lifetime at low speeds.** [Move&Attack (Scarab)](reference.md#dat-orders-65) sets [Remove Timer](reference.md#cunit-110) to `90` on launch. At `0.25×` (`4 px/f`) a Scarab covers up to 360 pixels—clearing a Reaver's 256-pixel range cleanly—whereas `2 px/f` or less can expire before reaching a 240-pixel target.
- **Stop modifying once detonation starts (`Main Order State == 6`).** Apply speed writes only while in flight (`order == 65 && orderState < 6`), leaving hangar Scarabs untouched.
- **Multiplayer requires synchronous execution.** Because unit movement and combat outcomes change directly, every player must apply identical writes on the same tick to prevent desync.
