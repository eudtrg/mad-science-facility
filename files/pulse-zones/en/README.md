# Spell Fields Laid by a Single Basic Shot

## What the video shows
- A Marine, a Ghost and a Hydralisk each fire one shot in turn. A storm-shaped field appears where it lands, and the five enemies inside are frozen by Stasis, held by Maelstrom and slowed by Ensnare respectively. The on-screen text is the number affected.
- A Dragoon's EMP field at the stock 64-pixel radius strips the shields of only the middle one of five Archons; widened to 112 pixels it strips all five.
- While the widened EMP field is still down, a sixth Archon that walks in late loses its shields on the next pulse.

## Concepts
```
 One basic shot   weapon setup: graphic 157 · behavior 3 · lifetime L · explosion effect
        │
        ▼
 ① Laying the field  ── behavior 3 moves the bullet to the target point and runs the storm loop animation
        │
        ▼ remaining time −1 every frame
 ② 7-frame pulses    ── whenever the remaining time is a multiple of 7, it calls the explosion effect directly
        │                floor((L − 1) / 7) + 1 times in total
        ▼
 ③ EMP radius        ── the EMP effect always reads the inner radius of the EMP Shockwave weapon entry
```

### ① Laying the field — the bullet is placed on the target point
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

Write four entries for one basic weapon `w`.
- [Weapons.dat - Graphics](reference.md#eud-656ca8) `157`: the Psionic Storm graphic.
- [Weapons.dat - Behavior](reference.md#eud-656670) `3`: placed straight on the target point and goes off periodically.
- [Weapons.dat - Remove After](reference.md#eud-657040) `1..255`: how many frames the field lasts. With `0` it disappears at once without going off.
- [Weapons.dat - Effect](reference.md#eud-6566f8): one of EMP `8`, Ensnare `10`, Stasis `12`, Maelstrom `22`.

When the bullet is created, the Remove After value is copied to its [timeRemaining](reference.md#cbullet-61), and behavior 3 moves the bullet and its sprite straight to the target position. Five frames later the start animation of graphic 157 sends `sigorder 1`, and the bullet switches to the field state and runs a 28-frame looping animation. To lay it from afar, raise [Weapons.dat - Maximum Range](reference.md#eud-657470); set the firing interval with [Weapons.dat - Cooldown](reference.md#eud-656fb8) (never `0`).

```eps
function enablePulseZone(w, expType, lifetime) {
    if (lifetime < 1) lifetime = 1;
    if (lifetime > 255) lifetime = 255;
    dwwrite(0x656CA8 + w * 4, 157);     // Graphics: Psionic Storm
    bwrite(0x656670 + w, 3);            // Behavior: lingering field
    bwrite(0x657040 + w, lifetime);     // Remove After
    bwrite(0x6566F8 + w, expType);      // Effect: 8, 10, 12, 22
}
```

### ② 7-frame pulses — it goes off when the remaining time is a multiple of 7
A bullet in the field state lowers [timeRemaining](reference.md#cbullet-61) by 1 every frame. If the value before lowering is `0`, it plays its end animation and goes back to the bullet list; until then, each time the lowered value is a multiple of 7, it calls the [Weapons.dat - Effect](reference.md#eud-6566f8) explosion handler directly.
- With lifetime `L`, it goes off `floor((L - 1) / 7) + 1` times: 8 for `50`, 12 for `78`, 14 for `92`. With `L = 7k + 1` the first pulse fires as soon as the field lands.
- Each pulse checks again, so units that walk into the field late are hit by the next pulse.
- Each effect uses its stock radius: 64 pixels for Ensnare, 48 for Stasis and Maelstrom. EMP is set in ③.
- Pulse center: EMP and Ensnare stay fixed on the impact point. Stasis and Maelstrom read the target position, so if the target moves far away and dies, later pulses move to where it died.
- If the shooter or the target dies mid-field, the engine clears the bullet's [source](reference.md#cbullet-64) and [target](reference.md#cbullet-5c) to `0` and leaves the target's last position in [targetX](reference.md#cbullet-58) and [targetY](reference.md#cbullet-5a). All four effects pass through fine with a `0` shooter, and hit effects and status overlays disappear normally without stacking.

### ③ EMP radius — one entry of the EMP Shockwave weapon decides it
The EMP effect does not look at the firing weapon's splash entries. It always reads the EMP Shockwave entry (weapon `33`, 2 bytes, stock `64`) of [Weapons.dat - Splash Inner Radius](reference.md#eud-656888), zeroes the shields and energy of units and buildings inside the square `[x-R, x+R] × [y-R, y+R]`, and removes hallucinations. Widening this entry to `112` gives the wide EMP field in the video.

```eps
function setEmpRadius(r) {
    if (r > 8192) r = 8192;             // keep the signed 16-bit compare from flipping
    wwrite(0x656888 + 33 * 2, r);       // EMP Shockwave inner radius (stock 64)
}
```

## Caveats
- **The weapon table is shared by the whole map.** A changed weapon entry applies to every unit of every player using that weapon. In particular, changing the EMP radius also changes every player's Science Vessel EMP Shockwave radius, not just the EMP fields. Restore the original values when done.
- **Fields do not pick sides.** Only the shooter itself (and, for EMP, its subunit) and each effect's stock exclusions are skipped: Stasis, Maelstrom and Ensnare skip invincible, building and burrowed units, and EMP skips units in stasis. Allies and allied players outside those conditions are hit the same, and EMP and Maelstrom also remove friendly hallucinations at once.
- **Keep the graphic at 157.** It must have both the field loop and the end animation. A normal projectile graphic lacks the loop animation and leaves a rock or makes the script run wild.
- **Choose explosion effect numbers carefully.** `19`, `20`, `23` and `25` or above crash right away. `7` (Broodlings), `13` (Dark Swarm) and `17` (Disruption Web) create real units every 7 frames and clutter the unit list, so block them.
- **Keep the EMP radius at 8192 or less.** 8192 already covers the whole map. If the bullet position plus the radius exceeds 32767, the signed 16-bit comparison flips.
