# Per-Unit Walking Speed

## What the video shows
Five Marines walk side by side at 0.25×, 0.5×, 1×, 1.5× and 2× speed. The on-screen text shows the distance walked in 24 frames (24 / 48 / 96 / 140 / 192 pixels).

## Concepts
```
 ① Movement type swap ── the top speed value, not the walk animation, decides distance moved
        │
        ▼
 ② One unit's speed   ── write the wanted value into that unit's top speed
```

### ① Movement type swap — makes top speed take effect
→ Concept card: [flingy](concepts/flingy.md)
Walking units such as Marines, Zerglings and Zealots have [Flingy Movement Type](reference.md#cunit-27) `2`. The walk animation's `move` commands then decide the distance per frame, so changing [Flingy Top Speed](reference.md#cunit-34) alone does not make them faster.
- Set [Flingy Movement Type](reference.md#cunit-27) to `1` and [Flingy Acceleration](reference.md#cunit-48) to the maximum `0x7FFF`. The engine then computes movement from [Flingy Top Speed](reference.md#cunit-34) instead of `move`.

### ② One unit's speed — others of the same type stay as they are
- [Flingy Top Speed](reference.md#cunit-34) is `pixels per frame × 256`. A Marine's default is `1024` (4 pixels per frame); `256` is 0.25× and `2048` is 2×.
- The field belongs to that one unit, so other units of the same type keep their speed. It does not need rewriting every frame.
- Reading [First Empty Unit](reference.md#eud-628438) right before creating the unit gives that unit's address.

```eps
// u: address of one walking unit, speedPx256: pixels per frame × 256
function setWalkSpeed(u, speedPx256) {
    bwrite(u + 0x27, 1);           // Flingy Movement Type: 2 -> 1
    wwrite(u + 0x48, 0x7FFF);      // Flingy Acceleration: max
    dwwrite(u + 0x34, speedPx256); // Flingy Top Speed: written once
}
```

## Caveats
- **Turning to the opposite direction can start slow for about the first 24 frames,** because of turning and deceleration.
- **The walk animation plays at its normal pace.** Only the distance moved follows [Flingy Top Speed](reference.md#cunit-34).
