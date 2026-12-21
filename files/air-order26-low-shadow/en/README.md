# Air Unit Shadows Hugging the Ground

## What the video shows
The same air units side by side: stock on the left (42-pixel shadow), with this technique on the right (7-pixel shadow).

- Hovering, moving on patrol and fighting, the right-side shadows stay right under the units.
- When an Arbiter cloaks the units around it, the right-side shadows stay at 7 pixels.

## Concepts
```
 ① Order swap          ── set the unit's current order to 26 (Drone Mutate)
        │
        ▼ next frame
 ② Off-target cleanup  ── target position does not match, so it skips building and goes to cleanup
        │                  that cleanup writes 7 as the shadow's vertical offset
        ▼
 ③ Offset stays        ── nothing writes 42 again afterwards, so 7 stays
```

### ① Order swap — gives any unit a stock order
→ Concept card: [Current order](concepts/current-order.md)
- Units already on the map: write `26` to [Main Order ID](reference.md#cunit-4d).
- Units about to be created: right before `CreateUnit`, set that type's [Units.dat - Human Init Action](reference.md#eud-662268) and [Computer Init Action](reference.md#eud-662ea0) to `26`, then restore them in the same frame. The unit gets order 26 as it spawns.

### ② Off-target cleanup — order 26 fixes the shadow instead of building
Order 26 is [Drone Mutate](reference.md#dat-orders-26), the order a Drone uses to become a building. The first thing it checks is whether the unit's position equals [Order Target X](reference.md#cunit-58) and [Y](reference.md#cunit-5a).
- If not, it goes straight to cleanup without checking for a Drone or a valid build. Writing `0xFFFF` to the target X makes it always differ.
- Cleanup writes `7` as the vertical offset of the bottom shadow image. It then moves on to order 150 ([Reset Collision](reference.md#dat-orders-150)), which restores the height to [Units.dat - Elevation Level](reference.md#eud-663150) and returns to idle without touching the shadow offset.
- Neither order plays an animation, so no "rock" appears from calling a missing animation.

```eps
// Apply to an air unit already on the map (address u)
function applyLowShadow(u) {
    wwrite(u + 0x58, 0xFFFF); // Order Target X: always differs from current X
    bwrite(u + 0x4D, 26);     // Main Order ID: Drone Mutate (26)
}
```

### ③ Offset stays — written once, it sticks
Stock air units get a shadow offset of `42` when they spawn. After that, movement, thruster and attack effects only stack on top, and cloaking only hides and shows the shadow. Both SD and HD only read this value. So unless something like lift-off writes 42 again, 7 stays.

## Caveats
- **The two init action fields are shared by all players.** If not restored in the same frame, every player's units of that type spawn with the 7-pixel shadow. Leaving them on on purpose is a way to apply it to everything produced.
- **Do not use the creation path for Arbiters and Danimoth.** It overwrites their cloaking field order at spawn and the field turns off. Swap the current order after they spawn instead.
- **Exclude lifted Terran buildings.** Order 150 drops their height to ground level.
- **Filter out units that cannot take orders.** Dying, upgrading, locked down, in stasis, in a maelstrom or loaded: it does nothing or interrupts what they were doing.
- Nuclear missiles, scanner sweeps and map revealers have no shadow, so nothing visible changes. Neutral and rescuable units get their init order fixed by the engine, so use the current-order path for them.
