# A Flying Nydus Exit Across the River

## What the video shows
- A Drone morphs a Nydus Canal on bare southern ground with no Hive and no creep, and a round creep island spreads around it when it finishes. An exit built at the edge of the island lifts off, and the exit, looking like a Science Facility, flies over a river ground troops cannot cross and hovers above the northern bank.
- A Siege Tank, Zealot and Marine right-click the home portal and drop onto the northern bank under the hovering exit; right-clicking the exit overhead brings them back beside the home portal in the south.
- Destroying just the exit (`[K]`) brings the home portal down with it.

## Concepts
```
 Only Nydus Canal (134) data changes · pairing, entry, arrival and death cleanup are stock flows
        │
 ① Bare-ground morph and creep island ── creep requirement off · creep bit on · Hive requirement → Drone check
        │
 ② Flying building     ── flying building bit · flingy 29 flight values · lift/land image · 6-button card
        │
        ▼ right-click
 ③ Entering a hovering exit ── entry never checks whether the exit is airborne · arrival on open ground below
        │
        ▼ when one end dies
 ④ Chain destruction   ── the engine clears both links and orders the partner to die
```

### ① Bare-ground morph and creep island — changes the creep and Hive conditions
→ Concept card: [Requirement table](concepts/unit-reqs.md)

Zerg building placement forces creep based only on the creep-required bit.
- Clearing the creep-required bit (`0x00020000`) in the Nydus Canal's [Units.dat - Advanced Flags](reference.md#eud-664080) lets a Drone start morphing on bare ground.
- Also setting the top bit `0x80000000`, which the Hatchery has, makes the engine's common completion step spread a round creep island around the building.
- For the Hive requirement, change only two words inside the Nydus block of [Unit Reqs data](reference.md#eud-514178) to `0xFF02`, `0x0029` (current unit is Drone). The length is unchanged, so later block positions and the `0xFFFF` terminator stay put.
- Set the Nydus Canal entry in [Player Units available](reference.md#game-18c) to `1` for the player who will use it.

### ② Flying building — opens lift-off and landing to the Nydus
→ Concept card: [Flingy](concepts/flingy.md), [Command card](concepts/button-set.md)

With the flying building bit (`0x20`) on, the stock lift-off and landing button conditions and orders ([Lift Off (Building)](reference.md#dat-orders-72) → [Is Lifting Off](reference.md#dat-orders-74), [Land (Building)](reference.md#dat-orders-71)) open to the Nydus as they are.
- The Nydus's own flingy `29` has all-zero speed and turning and script-controlled movement, so fill it with Command Center flight values: [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1`, [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `27`, [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `427`, [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `33`, [Flingy.dat - Halt Distance](reference.md#eud-6c9930) `2763`.
- The stock Nydus image has no lift-off or landing animation. Change sprite `174`'s [Sprites.dat - Image](reference.md#eud-666160) to `309`, the six-frame Science Facility image that has them. Do not pair that script with an image whose frame count does not match.
- Write six buttons (move, stop, patrol, build exit, land, lift off) into an unused hero button buffer and point the Nydus row of [s_button Offset](reference.md#eud-5187e8) at it with `6`, the buffer, `0xFFFF`. Write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw at once.
- Set [Units.dat - Right-click Action](reference.md#eud-662098) to `2` (move only) so a lifted exit can be moved by right-click.

```eps
// creep spawn + flying building on, creep requirement off
const fa = UNITS_FLAGS + NYDUS_UID * 4;
dwwrite(fa, (dwread(fa) | 0x80000020) & ~0x00020000);
bwrite(UNITS_RCLICK + NYDUS_UID, 2);                 // right-click = move
// flingy 29: same flight values as the Command Center
bwrite(FLINGY_CTRL + NYDUS_FLY, 1);
bwrite(FLINGY_TURN + NYDUS_FLY, 27);
dwwrite(FLINGY_SPEED + NYDUS_FLY * 4, 427);
wwrite(FLINGY_ACCEL + NYDUS_FLY * 2, 33);
dwwrite(FLINGY_HALT + NYDUS_FLY * 4, 2763);
wwrite(SPRITES_IMAGE + NYDUS_SPR * 2, 309);          // image with lift/land animations
```

### ③ Entering a hovering exit — nobody asks whether it is airborne
The Nydus entry check ([Enter (Nydus Canal)](reference.md#dat-orders-47)) only looks at whether entrance and exit are complete, whether they are paired ([Resource - Resource Count](reference.md#cunit-d0)), whether they share an owner, whether the entering unit is a ground unit, and its race.
- It never checks whether the target Nydus is airborne, so the exit overhead is a valid right-click target too. Arrival finds open ground cells around the exit's position and sets the unit down there.
- A Siege Tank's turret subunit follows the body's position on the next frame.
- Terran and Protoss units are accepted as Zerg entrants by setting [Units.dat - Group Flags](reference.md#eud-6637a0) to `(orig & 0xF9) | 0x01`.

### ④ Chain destruction — the engine cleans up the partner too
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

The common unit death cleanup has a branch just for the Nydus type. Ground or air, it first zeroes its own and its partner's link fields, then orders the partner to die. The partner's cleanup sees an already broken link, so they never keep calling each other. No per-frame watcher trigger is needed.

### What breaks without each part
- Without the **advanced flags**, it can only morph on creep, no creep island appears, and the lift-off button condition fails.
- Without the **right-click action**, the stock `0` (no right-click) means a lifted exit cannot be moved by right-click.
- Without the **movement control** or **turn and speed values**, it freezes in place right after lift-off or crashes dividing by a zero turn radius.
- Without the **sprite image**, the lift-off and landing animation slots are empty and a rock appears.
- Without the **button array** and **command card row**, only the stock single button (build exit) remains, so lift-off and landing cannot be pressed.
- Without the **unit requirement**, the Nydus Canal stays locked in the advanced morph menu of a Drone with no Hive.
- Without the **entrant race bit**, Terran and Protoss right-clicks become moves instead of entries.

## Caveats
- **Every player's Nydus Canals change.** All of them look like a Science Facility, can morph on bare ground, lift off and land, and can be built without a Hive. Flingy `29` and sprite `174` are used only by the Nydus in stock, so other units' looks and movement are unaffected.
- **It overwrites Infested Duran's (`104`) button buffer.** The six-button array goes into the front of Infested Duran's button buffer. On maps that use Infested Duran, pick a different unused buffer.
- **Units made into entrants use Zerg supply.** Marines, Siege Tanks and Zealots with their race bit set to Zerg use Overlord supply for every player and get Zerg supply warnings. Change it before any unit of that type exists, or supply counts at creation and death will drift.
- **Initialize once while there are zero Nydus Canals.** Flight values and image IDs are copied when a unit is created, so set them in `onPluginStart()`.
