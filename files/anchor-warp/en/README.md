# Warp Landing Next to Enemies and Buildings

## What the video shows
A Zealot stays selected at the bottom of the screen the whole time. Warps never change that selection (`Sel Kept 1`).

- `[J]` A Siege Tank, an Ultralisk and two Marines all land at once next to an enemy Supply Depot walled in by five Pylons (`Warped 4/4`, `Burst 0f`). The tank's turret stays aligned with its body (`Turret Gap 0px`), and they fire right after landing with no cooldown (`Cooldown 0`).
- `[K]` Using a moving enemy Dragoon as the anchor, two Archons and a Battlecruiser land next to it one at a time (`Warped 3/3`). Each landing puts a wait on the Dragoon (`Anchor Timer`) and a spell cooldown on the landed unit (`Spell CD`).

## Concepts
```
 ① One-way link        ── put the anchor in the passenger's Connected Unit and set only the 'in transport' bit
        │                  the anchor's cargo slots stay untouched; all players run this in the same frame
        ▼ only on the passenger owner's client
 ② Unload command      ── append a 3-byte unload command to the send buffer
        │                  the receiver ignores selection, anchor owner, transport capacity and passenger size
        ▼ every client at the turn boundary
 ③ Unload placement    ── the engine finds a free spot next to the anchor
        │                  a grounded-building anchor skips the unload interval and landing cooldowns
        ▼
 ④ Cleanup             ── a zero-capacity anchor keeps cargo-slot cleanup from writing past the slots
```

### ① One-way link — make only the passenger look like it is aboard the anchor
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md), [Unit status and advanced flags](concepts/unit-flags.md)

Write the anchor pointer to the passenger's [Connected Unit](reference.md#cunit-80) and set only the `0x40` (in transport) bit of its [Status Flags](reference.md#cunit-dc). It is a one-way link: the anchor's cargo slots (from [Loaded Unit Index 1](reference.md#cunit-b0)) are not changed. The passenger's sprite hidden bit is not set either.
- These two writes run outside the local branch, on every player in the same frame.
- The passenger must be alive, owned by P1–P8 (`0..7`), not a grounded building and not already in a transport.

```eps
function anchorWarp(u, anchor) {
    if (canAnchorWarp(u, anchor) == 0) return 0;
    dwwrite(u + 0x80, anchor);                               // Connected Unit: anchor
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_IN_TRANSPORT); // Status Flags |= 0x40
    sendUnload29(u);  // append the 3-byte unload command on the passenger owner's client only
    return 1;
}
```

### ② Unload command — a receiver that ignores selection, ownership and size
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The unload command is 3 bytes: `[0x29, tag low, tag high]`. The receiver resolves the passenger from the tag, then checks only three things: [Connected Unit](reference.md#cunit-80) is not 0, [Status Flags](reference.md#cunit-dc) `0x40` is set, and the passenger's [Player ID](reference.md#cunit-4c) is the sender. Then it calls the unload routine. It never looks at the current selection, the anchor's owner or alliance, the anchor's transport capacity, or the passenger's size. So enemy units and buildings work as warp anchors as they are.
- The tag is `(slot index + 1) + generation × 2048`, where the generation is the low 5 bits of [Uniqueness Identifier](reference.md#cunit-a5).
- Only the client whose [Local Nation ID](reference.md#eud-512684) equals the passenger's owner appends it to [Network Buffer](reference.md#eud-654880) with `QueueGameCommand`, and [Network Buffer Used](reference.md#eud-654aa0) grows by 3. Before appending, check that [Network Maximum Buffer Size](reference.md#eud-57f0d8) minus the used size minus 2 spare bytes leaves at least 3 bytes.
- The selection array is not changed and no location is used.

### ③ Unload placement — the engine finds a free spot next to the anchor
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

The unload routine uses the same placement rules as a stock transport unload.
- Air units are placed right over the anchor. Ground units land on a free spot found by a collision check and a 16-pixel spiral search, avoiding buildings, obstacle walls and cliffs. Large units like Archons, Ultralisks and Battlecruisers move with no size limit.
- The body and turret ([Sub Unit](reference.md#cunit-70)) move to the same coordinates and then get their default idle order, so a Siege Tank keeps its turret aligned and fights right after landing.
- If the anchor is a grounded building ([Status Flags](reference.md#cunit-dc) `0x02`), the routine skips both the 15-frame unload-interval check ([Main Order Timer](reference.md#cunit-54)) and the post-landing cooldowns. Many units can warp in the same frame and fire at once.
- If the anchor is not a building, each unload puts 15 frames on the anchor's [Main Order Timer](reference.md#cunit-54). On the landed unit, it puts 30 frames on [Spell Cooldown](reference.md#cunit-57) and one weapon cooldown cycle on [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56), while a Reaver gets 30 frames on its [Main Order Timer](reference.md#cunit-54) instead.
- If the anchor is unpowered (`0x400`), locked down ([Lockdown Timer](reference.md#cunit-117)), in stasis ([Stasis Timer](reference.md#cunit-119)) or in a maelstrom ([Maelstrom Timer](reference.md#cunit-124)), the unload command is refused. Filter out these four before sending.

### ④ Cleanup — only a zero-capacity anchor stays inside its slots
Unload cleanup walks the anchor's cargo slots, as many as its [Units.dat - Transport Space Provided](reference.md#eud-660988), to find and clear the passenger.
- With a capacity of `0`, the loop runs zero times and only clears the first slot ([Loaded Unit Index 1](reference.md#cunit-b0), 2 bytes), so nothing after it is touched.
- The passenger sprite's hidden bit ([Draw Flags](reference.md#csprite-0e) `0x20`) is 0, so the re-show step returns right at its entry and no double registration crash happens.
- The body's and turret's [Connected Unit](reference.md#cunit-80) and transport bit are cleared automatically by the unload.

## Caveats
- **Link writes run for everyone; the command is sent only in the local branch.** Write [Connected Unit](reference.md#cunit-80) and [Status Flags](reference.md#cunit-dc) outside the local branch, on every player in the same frame. Call only `QueueGameCommand` inside the branch where [Local Nation ID](reference.md#eud-512684) equals the passenger's owner, and change no shared variables there. [Network Buffer](reference.md#eud-654880) is a global send buffer shared by every trigger and stock input on that client.
- **Use only zero-capacity units as anchors.** With a unit whose [Units.dat - Transport Space Provided](reference.md#eud-660988) is above 0, such as a Dropship, Shuttle, Overlord or Bunker, the cleanup fails to find the passenger, runs to the end and zeroes `cargo slot start + capacity × 2` (with capacity 8, the shared field right after the cargo slots), corrupting the unit. Grounded buildings are also refused as passengers.
- **Send one unit at a time to a non-building anchor.** Further warps are refused until the anchor's 15-frame wait reaches 0, and the landed unit cannot cast for 30 frames or fire for one weapon cooldown cycle. A Reaver waits 30 frames on its [Main Order Timer](reference.md#cunit-54) instead.
- **If the anchor dies while the command is in flight, clear the `0x40` bit yourself.** If the passenger dies first, the engine ignores the command. If the anchor dies, the engine clears the passenger's [Connected Unit](reference.md#cunit-80) to `0` and leaves the `0x40` bit of [Status Flags](reference.md#cunit-dc) set. For every waiting passenger, all players clear `0x40` each frame when [Connected Unit](reference.md#cunit-80) is `0` and `0x40` is set.
- **Extended maps above 1700 units use the 5-byte unload command (`0x62`).** The 16-bit tag of the 3-byte command assumes the stock 1700-unit limit; extended setups need the 5-byte command with a 32-bit handle.
