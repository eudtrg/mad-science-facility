# Infested Command Center That Morphs into Sky Bases and Bastions

## What the video shows
Two Infested Command Centers show the two paths.

- **Left, sky path**: while the Starport-looking sky base is airborne, its morph button is locked. Once it lands, it morphs into the Factory-looking sky fortress, and the same way up to the Science Facility-looking sky apex, which lifts off again.
- **Right, bastion path**: the ground bastion fires the Sunken attack and holds off ground enemies (Zerglings). Morphed into the anti-air citadel, it fires the Spore attack at air enemies (Mutalisks), then morphs back. There is no creep.
- Every morph shows the Zerg cocoon and progress bar, and the selection stays put.

```
Infested Command Center (root)
 ├─ Sky base (Lair slot) → Sky fortress (Hive slot) → Sky apex (Greater Spire slot)
 └─ Ground bastion (Sunken Colony slot) ⇄ Anti-air citadel (Spore Colony slot)
```

## Concepts
```
 ① Requirement table ── opens the morph button "if this is unit X and it has landed"
 ② Command card      ── puts that button and Lift Off / Land on the card
        │
        ▼ button pressed
 ③ Building morph    ── the same unit stays its original type while morphing, then switches to the new type on completion
        │
        ▼ the moment it finishes
 ④ Look swap         ── the target type's flingy gives it a Terran building's look and flight speed
        │
        ▼ if it is a flying building
    the stock Lift Off / fly / Land orders just work ──▶ once landed, ① opens the next stage

 ⑤ Size match        ── the types before and after ③ get the same tile size so nothing shifts
```

### ① Requirement table — decides what morphs into what, and where
→ Concept card: [Requirement table](concepts/unit-reqs.md)
When the morph button opens is written in [Unit Reqs data](reference.md#eud-514178) as a short list of conditions. Usable conditions include "current unit is X", "is landed" and "or".
- The three sky stages become "current unit is the previous stage and it has landed". "Is landed" is the same condition the stock Infested Terran entry and the lift-off/land orders use.
- The two bastions need "current unit is the root **or** the other bastion", which is longer than their original entries. So they are repacked together with the neighboring Nydus Canal and Creep Colony entries.
- The stock data stores where each entry starts in [Units.dat - Dat Requirement Offset](reference.md#eud-660a70). Entries that moved need this value fixed by hand.
- The button only shows if the unit can be made: turn on the five tree units in [Player Units available](reference.md#game-18c).

```eps
// addr: where a sky stage's entry starts inside the global Unit Reqs data table
function writeReq6(addr, selfUid, source) {
    wwrite(addr + 0,  selfUid);  // entry owner
    wwrite(addr + 2,  0xFF02);   // current unit is X
    wwrite(addr + 4,  source);   //   X = previous stage
    wwrite(addr + 6,  0xFF05);   // is landed
    wwrite(addr + 8,  0xFF07);   // not busy with another job
    wwrite(addr + 10, 0xFFFF);   // end of entry
}
```

### ② Command card — decides which buttons show
→ Concept card: [Command card](concepts/button-set.md)
- [s_button Offset](reference.md#eud-5187e8) points each unit at its button array. Stock array slots are reused to hold only Move, Stop, Morph, Land and Lift Off.
- After the change, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the card on screen right away.

### ③ Building morph — turns the same unit into another type
The morph button issues the [Building Morph](reference.md#dat-orders-43) order. It takes the cost, keeps **the same unit** as its original type while morphing, and switches it to the new type the moment it finishes. Only five types can be morph targets (Lair, Hive, Greater Spire, Spore Colony and Sunken Colony), so a stage that uses any other unit ID does not morph.
- Because it is the same unit, selection and control groups stay.
- Cancelling returns it to its original state with a 75% refund, as with any Zerg building.
- The morph cocoon uses the original type's [Units.dat - Construction Animation](reference.md#eud-6610b0). So the root also shows the Zerg cocoon, the Infested Command Center's value is set to the Zerg morph cocoon `103`. So cancelling has an animation to go back to, the root's main image [Images.dat - Iscript ID](reference.md#eud-66ec48) is set to the Command Center's (`102`), which uses the same graphic.

### ④ Look swap — becomes a Terran building when finished
→ Concept card: [flingy](concepts/flingy.md), [Unit status and advanced flags](concepts/unit-flags.md)
- [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) gets a Terran building's flingy: Lair `110` (Starport), Hive `97` (Factory), Greater Spire `107` (Science Facility). The moment it finishes, it takes that building's look, flight speed and lift-off/land animation.
- In [Units.dat - Advanced Flags](reference.md#eud-664080), all three sky stages turn on flying building; Lair and Hive turn off both the larva and creep requirements, while Greater Spire turns off only the creep requirement, so the Lift Off and Land buttons from ② run the stock orders. The two bastions also lose only the creep requirement.
- [Units.dat - Right-click Action](reference.md#eud-662098) is `2` so right-click moves while airborne. To skip larva and creep setup after finishing, [Units.dat - Human Init Action](reference.md#eud-662268) and [Computer Init Action](reference.md#eud-662ea0) are `23` (Nothing 2) and `156` for the sky base and fortress, and `18` (Guard (Building)) for the two bastions.

```eps
// Patch the sky base (Lair slot, 132) row in the global Units.dat tables
bwrite(0x6644F8 + 132, 110);                 // Graphics (Flingy ID): Starport
var f = dwread(0x664080 + 132 * 4);          // Advanced Flags
dwwrite(0x664080 + 132 * 4,
        (f | 0x20) & ~(0x80000000 | 0x20000)); // flying building on, larva/creep reqs off
bwrite(0x662098 + 132, 2);                   // Right-click Action: move
```

### ⑤ Size match — keeps tiles aligned through the morph
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)
The root is 4×3 tiles; Greater Spire and the two bastions are 2×2. A morph only changes the type in place, so those three get the root's size.
- Set [Units.dat - Building Dimensions](reference.md#eud-662860) to 128×96 and [Units.dat - Unit Dimensions](reference.md#eud-6617c8) to `[58, 41, 58, 41]`.

## Caveats
- **Not for maps where Zerg is played normally.** The requirement table, unit data and button sets are shared by all players. Stock Hatchery→Lair, Spire→Greater Spire and Creep Colony→Spore/Sunken morphs are blocked, and Nydus Canal cannot be built.
- **Lair, Hive and Greater Spire lose their own buttons.** Larva and upgrade buttons are gone, and the Infested Command Center shows the tree buttons instead of Infested Terran training and rally.
- **Every Spore and Sunken Colony changes.** They no longer spread creep, and ones placed on the map also take 4×3.
- **The name and portrait in the selection panel stay Zerg.** Selecting the sky base still shows "Zerg Lair".
- **Call it once at map start, before any tree units exist.** The stock tower button array shared by Spore, Sunken, Missile Turret and Photon Cannon is left alone.
