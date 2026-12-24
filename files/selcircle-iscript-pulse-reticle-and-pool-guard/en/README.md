# Blinking Selection Circles and Target Reticles

## What the video shows
A Marine, Hydralisk, Dragoon, Siege Tank, Ultralisk and Battlecruiser (selection circle tiers 0-5) are selected together, with two enemies standing on the right.

- Act 1: each tier's circle blinks at its own rate (tier 0 static, the rest every 4, 6, 15, 24 and 48 frames).
- Act 2, alert levels: at normal all circles are static; at lock-on the squad's circles and the reticle on the right-clicked enemy pulse every 15 frames; at critical they strobe every 2 frames.
- Act 3: the static circles stay visible even when the squad is reselected rapidly.

## Concepts
```
 ① Find the tier         ── unit → flingy → sprite → selection circle tier (0-9) → image 561 + tier
        │
        ▼ change that image's iscript ID (read once when the circle is created)
 ② Static cure 244       ── forces frame 0 on the first tick, so leftover frame numbers in the 80 dedicated slots cannot hide it
 ③ Seven pulse scripts   ── alternate frame 0 and frame 1+ with fixed waits
        │                  on frame 1+ ticks the clip size is 0, so both HD and SD skip drawing
        ▼
 ④ Local split           ── changing it on one player's screen only uses no random, sound or overlays, so no desync
```

### ① Find the tier — which circle image a unit uses
→ Concept card: [Flingy](concepts/flingy.md)

Selection circles come in 10 size tiers, images `561`-`570`. Follow a unit's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) → [Sprites.dat - Selection Circle](reference.md#eud-665ac0) to get the tier (`0`-`9`); the image used is `561 + tier`.
- Tier 0: Marine, Zergling, Zealot. Tier 1: Hydralisk. Tier 2: Dragoon, Vulture. Tier 3: Siege Tank. Tier 4: Ultralisk. Tier 5: Battlecruiser, Carrier.
- Changing that tier image's [Images.dat - Iscript ID](reference.md#eud-66ec48) changes the circle of every unit using the tier.

```eps
// Reads three global dat tables in turn
function getUnitSelTier(uid) {
    const fid = bread(0x6644F8 + uid);          // Units.dat - Graphics (Flingy ID)
    const sid = wread(0x6CA318 + fid * 2);      // Flingy.dat - Sprite
    if (sid < 130 || sid >= 517) return 0xFF;   // sprite has no selection circle entry
    return bread(0x665AC0 + sid - 130);         // Sprites.dat - Selection Circle (0-9)
}
```

### ② Static cure 244 — stop circles vanishing from the recycled pool
→ Concept card: [Images and iscript](concepts/iscript.md)

The selection circle graphic has a single frame (`frame 0`), and selection circles and dashed rings share a dedicated 80-slot pool separate from the general image pool. Reused slots do not clear their leftover frame number, and the stock circle script `289` has no `playfram`. In an unmodified game every image using these 80 slots runs `289` and stays on frame 0, but in a map that mixes in blinking scripts (`playfram` 1 or higher), reusing a slot left on frame 1 or higher exceeds the 1-frame graphic bounds, writes a clip width and height of 0, and makes a static circle disappear entirely.
- Switching all 10 tiers to `244` (`playfram 0; wait 125`) forces frame 0 on the first tick and prevents this. Write it once at map start.

### ③ Seven pulse scripts — blinking on their own, no triggers
Seven verified stock scripts alternate `playfram 0` and a `playfram` of 1 or more with fixed `wait`s. On ticks where the frame number is 1 or more, the 1-frame circle's clip size comes out as 0, and the topmost draw gate skips zero-clip images. So the HD circle renderer and SD drawing blink at the same rate regardless of `F5` switching.
- `74` every 2 frames, `169` 4, `60` 6, `106` 12, `112` 15, `322` 24, `393` 48.
- Example alert levels: normal `244`, lock-on `112`, critical `74`.
- The target confirmation reticle that appears when right-clicking an enemy uses the same tier images, so it blinks too.

### ④ Local split — alerts on one screen only
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

Multiplayer sync checks do not look at iscript IDs or selection circle image state. None of the 8 scripts used (`244` and the seven pulses) contain `waitrand`, `playsnd`, `imgol`, `sprol` or `tmprm`.
- Split by [Local Nation ID](reference.md#eud-512684) and change them on one player's screen only; shared random and unit state stay identical everywhere.
- To restore stock, write `289` to all 10 tiers.

```eps
// 0x66EC48: global Images.dat - Iscript ID table, 4 bytes per image (circles are 561 + tier)
function setTierSelScriptLocal(targetPlayer, tier, scriptId) {
    if (isSafeSelScript(scriptId) == 0) return 0;   // only the 8 verified scripts and 289
    const me = dwread_epd(EPD(0x512684)) & 0xFF;    // Local Nation ID
    if (me == targetPlayer) {
        dwwrite(0x66EC48 + (561 + tier) * 4, scriptId);
    }
    return 1;                                       // same return value on every client
}
```

## Caveats
- **Every unit on a changed tier follows it.** The iscript ID table applies to all players on that screen and to every unit type sharing the same circle tier. Changing tier 0 (`561`) makes every tier 0 unit, such as Marines, Zerglings and Zealots, blink at the same rate.
- **Do not branch game logic on the locally split values.** Show different alerts per player and stop there; never run synced triggers based on those values or circle state.
- **New scripts show from the next circle created.** The ID is read only once, when the circle image is created. Units already selected pick it up when you click another unit and reselect them, or when you right-click an enemy to show a reticle.
- **Use only the 8 verified scripts and `289` for restoring.** Only iscript IDs below `411` actually take effect. Putting an arbitrary script with `tmprm`, `sethorpos`, random or overlay commands into a circle slot can shift positions, cause desyncs or make circles vanish unexpectedly.
