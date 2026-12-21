# Archon and Ghost Healers That Heal Machines Too

## What the video shows
- An Archon and a Ghost seek out wounded allies on their own and heal burning Siege Tanks, Goliaths and Dragoons. A Vulture without the organic bit stays as it is even next to them. The on-screen Archon energy goes down.
- A Dark Archon stands in place and heals allies that come close, one at a time. After finishing the tank it moves on to the Dragoon.
- Once the Vulture gets the organic bit, the Archon alone heal-moves to it and heals it fully.

## Concepts
```
 ① Unlock the tech use check ── change the Healing use requirement's two cells to "pass if Brood War unit"
        │                       Medic orders 175–178 have no other place that checks whether the caster is a Medic
        ▼
 ② Prepare the healer        ── give the energy bit, energy and return order; issue auto (175), heal-move (177) or hold (178)
        │
        ▼ choosing targets
 ③ Organic bit               ── turning on the organic bit for mechanical and Protoss ground units makes them heal targets
 ④ Animation guard           ── images without the animations the heal orders call leave a rock, so block those calls
```

### ① Unlock the tech use check — lets non-Medics use Healing
→ Concept card: [Requirement table](concepts/unit-reqs.md)

Medic idle ([Idle (Medic)](reference.md#dat-orders-175)), heal ([Use Ability (Heal)](reference.md#dat-orders-176)), heal-move ([Move (Medic)](reference.md#dat-orders-177)), hold-heal ([Hold Position&Heal (Medic)](reference.md#dat-orders-178)) and the healing core have no branch that checks whether the caster is a Medic. The only caster filter is the use requirement check for Healing (tech `34`).
- Player p's Healing research is set by writing `1` to the fixed cell `0x58F140 + p*20 + 10` inside the global [BW Technologies Researched (24-43)](reference.md#game-10050) table.
- Healing's use requirement sits in [Tech Use Req Data](reference.md#eud-514a48) at the position given by [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8). The stock value is `0xFF02 0x0022` (current unit is a Medic).
- Changing those two cells to `0xFF21` (pass if Brood War) and `0xFFFF` (end) lets every unit pass the check.
- The start position table is empty (`0xFFFF`) when the game loads and is filled on the first requirement check. So first give one healer, such as a Ghost, the Medic idle order to fill the table, and overwrite only after a value appears.

```eps
function pollUnlockTech34(triggerHealer) {
    if (reqPatched != 0) return 1;
    const off = wread(0x6562F8 + 34 * 2);        // Techdata.dat Dat Requirement Offset: Healing
    if (off != 0xFFFF && off != 0) {             // only once the first check filled it
        wwrite(0x514A48 + off * 2, 0xFF21);       // Tech Use Req Data: pass if Brood War
        wwrite(0x514A48 + (off + 1) * 2, 0xFFFF); // end
        reqPatched = 1;
        setHealerOrder(triggerHealer, 175);       // restart the healer
        return 1;
    }
    return 0;
}
```

### ② Prepare the healer — give it energy and orders
- For healers that are not spellcasters, like the Archon, set `0x200000` (has energy, regenerates) in [Units.dat - Advanced Flags](reference.md#eud-664080) and fill [Energy](reference.md#cunit-a2) (for example `200 * 256`). Energy drops by half the amount healed, at the same rate as a Medic: 200/256 HP per frame.
- Setting [Units.dat - Idle Order](reference.md#eud-664898) to `175` or `178` returns the unit to auto-search or hold-heal after each heal.
- Give one of three orders: auto-search `175`, heal-move `177`, hold-heal in place `178`. For heal-move, put the destination in [Order Target X](reference.md#cunit-58) / [Y](reference.md#cunit-5a) and `0` in [Order Target Unit](reference.md#cunit-5c).

```eps
function setHealerOrder(u, ord) {
    if (u == 0 || bread(u + 0x4D) == 0) return;
    bwrite(u + 0x4E, 0);   // Main Order State
    bwrite(u + 0x54, 0);   // Main Order Timer
    bwrite(u + 0x85, 0);   // Order Queue Timer
    bwrite(u + 0x4D, ord); // Main Order ID: 175 / 177 / 178
}
```

### ③ Organic bit — makes mechanical and Protoss units heal targets
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

The heal target check looks only at these: not a building, not in the air (`0x04` in [Status Flags](reference.md#cunit-dc)), not the healer itself, both owners in P1–P8, allied, health below maximum, and the organic bit `0x10000` in [Units.dat - Advanced Flags](reference.md#eud-664080).
- Setting `0x10000` on the mechanical and Protoss ground types to heal makes their health fill at exactly the Medic's rate.
- As health rises, the fire and smoke on Terran mechanical units go out on their own.

### ④ Animation guard — keeps missing animations from being called
→ Concept card: [Images and iscript](concepts/iscript.md)

While healing, [Use Ability (Heal)](reference.md#dat-orders-176) and hold-heal call animation 13 (`SpecialState1`) on every image attached to the sprite. On finishing, [Return To Idle After Heal](reference.md#dat-orders-179) and the hold-heal idle call animation 12 (`WalkingToIdle`). Images where that entry is empty leave a rock. With `0x01` set in [Order Signal](reference.md#cunit-4f), the heal orders do not call animation 13 again.
- Ghost (`1`), Sarah Kerrigan (`16`): their shadow overlay has full script off, so no guard is needed.
- Archon (`68`), Dark Archon (`63`): before creating them, set [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` for the inner overlay images `135` and `926`. Give the heal order 22 frames after creation, once the birth `Init` (17 ticks) has finished. Set `0x01` on the Archon the frame after animation 13 first plays, and on the Dark Archon when its energy drops while healing, so the aura does not restart; clear it when the target is released.
- Ordinary ground heroes (Zealot, Dragoon, Tank, High Templar and so on): the main image has animation 12 but no 13. Keep `0x01` set from before they enter a heal order.

```eps
function guardGroundHeroHeal(u) {
    if (u == 0 || bread(u + 0x4D) == 0) return;
    const ord = bread(u + 0x4D);
    if (ord >= 175 && ord <= 178) {             // in a Medic order
        bwrite(u + 0x4F, bread(u + 0x4F) | 1);  // Order Signal: do not call animation 13 again
    }
}
```

## Caveats
- **The tables changed are shared by all players.** [Units.dat - Advanced Flags](reference.md#eud-664080), [Units.dat - Idle Order](reference.md#eud-664898) and the tech use requirement apply to the whole type or tech. With the organic bit on, mechanical and Protoss units become targets for Irradiate and Maelstrom, and Protoss robotic units and the Archon line also become Spawn Broodling targets. Using dedicated hero types is safer.
- **Overwrite the use requirement only after its start position is filled.** Writing while [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8) is `0xFFFF` hits the wrong place or gets overwritten later.
- **Do not give heal orders without a guard to units lacking animation 13.** They leave a rock. Never give the hold-heal order to buildings that lack even animation 12 (such as the Photon Cannon).
- **Only ground units that are not buildings get healed.** Air units and buildings (`0x01` in [Units.dat - Advanced Flags](reference.md#eud-664080)) are excluded by the check, and the healer itself and units owned by players past P8 are not healed either.
- **Start Archons and Dark Archons only after their birth animation.** A heal order right after creation overlaps `Init`. Wait about 22 frames.
