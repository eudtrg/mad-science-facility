# Shuttle-Called Orbital Strikes Beyond the Fog

## What the video shows
P1 has only a Shuttle in the west; P2's garrison in the east is pitch-black fog to P1. The on-screen text shows the Shuttle's energy, the current warhead and strike count, plus P2's remaining garrison, Archon shield and casualties.

- Selecting the Shuttle shows a Scanner Sweep button on its command card. Clicking the middle of the black fog drops a beacon that opens vision, followed by targeting sparkles and the Yamato charge sound, then an explosion. The garrison Marines die and the Archon's shield drops.
- `[K]` respawns the garrison with a cloaked P1 Observer at the impact point, and the strike is fired again. The Observer is untouched.
- `[J]` switches the warhead to EMP; the next strike wipes the Archon's shield to 0.

## Concepts
```
 ① Command card graft   ── copy the Comsat Station's button row onto the Shuttle's and give it energy
 ② Requirement skip     ── push the Scanner Sweep requirement start onto its end word and allow the tech
        │
        ▼ click any position
 ③ Unchecked cast       ── creates a scanner object there without checking range, vision or exploration
        │
        ▼
 ④ Image chain          ── charge image after 63 frames, castspell 44 frames later, self-removal at 156 frames
        │
        ▼
 ⑤ Warhead              ── swap the scanner's resident order weapon so it detonates right at the beacon
```

### ① Command card graft — the Shuttle gets a Scanner Sweep button
→ Concept card: [Command card](concepts/button-set.md), [Unit status and advanced flags](concepts/unit-flags.md)
- Copy the Comsat Station (`107`) row of [s_button Offset](reference.md#eud-5187e8), all 12 bytes, over the Shuttle (`69`) row. Then write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the selected unit's card immediately.
- Turn on the `0x00200000` (spellcaster) bit in the Shuttle's [Units.dat - Advanced Flags](reference.md#eud-664080). Shuttles get 200 energy and natural regeneration.

```eps
// Copy the source unit's 12-byte button row onto the target unit
function graftButtonSet(dstUid, srcUid) {
    const dst = 0x5187E8 + dstUid * 12;
    const src = 0x5187E8 + srcUid * 12;
    dwwrite(dst,     dwread(src));
    dwwrite(dst + 4, dwread(src + 4));
    dwwrite(dst + 8, dwread(src + 8));
    SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF); // redraw command card now
}
```

### ② Requirement skip — castable without being a Comsat
→ Concept card: [Requirement table](concepts/unit-reqs.md)
Stock tech 4 ([Scanner Sweep](reference.md#dat-techdata-4)) has a three-word requirement: `[current unit is, Comsat Station, end]`. Pushing tech 4's entry in [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8) from `48` to `50` makes the interpreter read "end" as the first word, which passes as "no requirement".
- The command card's button check and the cast command validation use the same table. So the Shuttle's button lights up and casts are not rejected. The Comsat Station still passes as before.
- If the table still holds its initial `0xFFFF` values, hovering over the button refills the whole table with stock values on that machine only, desyncing it from the other players. So fill all 44 entries with stock values on the first frame and set only tech 4's entry to `50`.
- Allow the tech by writing `1` to the `player × 24 + 4` cell of [SC Technologies Available (0-23)](reference.md#game-dd34), for the chosen player only.

### ③ Unchecked cast — it lands even in black fog
The Scanner Sweep cast ([Use Ability (Scanner Sweep)](reference.md#dat-orders-139)) just creates a Scanner Sweep object ([Scanner Sweep](reference.md#dat-units-33)) at the target position. It does not check range, vision or whether the area was explored.
- Even with the Shuttle at the far west edge, the beacon appears at a position in never-visited black fog.
- The object only joins the revealer list and leaves no link pointing at another unit. There is nothing to break when a target disappears.

### ④ Image chain — scripts link the charge, the shot and the removal
→ Concept card: [Images and iscript](concepts/iscript.md)
Changing Scanner Sweep main image `246`'s [Images.dat - Iscript ID](reference.md#eud-66ec48) to the Science Vessel's base script `88` attaches overlay `261` and underlay `262` right after creation. Then swap the scripts of those and the following image in turn.
- `262` ← the original scanner script `81`: handles the targeting sparkles and removes the object with `sigorder 4` at 156 frames.
- `261` ← script `53`, which starts with `wait 63`: after the initial order 140 ([Idle (Scanner Sweep)](reference.md#dat-orders-140)) has settled, it attaches image `60` (12 frames, Use Full Iscript off) and ends.
- `60` ← the Yamato overlay script `314`: after the charge sound, it runs `castspell` once at 44 frames.
- Why the delay: `314` runs `nobrkcodestart` before its first wait. If that runs while the object is being created, the sprite is not linked yet and the game crashes. Even on the first tick after creation, it locks the object before it switches from order 23 ([Nothing 2 (Normal)](reference.md#dat-orders-23)) to its initial order 140, and `castspell` never fires.

```eps
// Link the delayed chain onto the Scanner Sweep images (Images.dat - Iscript ID)
dwwrite(0x66EC48 + 246 * 4, 88);  // main image: creates overlay 261 + underlay 262
dwwrite(0x66EC48 + 261 * 4, 53);  // wait 63, then create image 60
dwwrite(0x66EC48 + 60 * 4, 314);  // charge sound → castspell 44 frames later
dwwrite(0x66EC48 + 262 * 4, 81);  // targeting sparkles → self-removal at 156 frames
```

### ⑤ Warhead — detonates right at the beacon
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- Set [Orders.dat - Targeting](reference.md#eud-665880) of the scanner's resident order 140 to `33` (the [EMP Shockwave](reference.md#dat-weapons-33) slot). `castspell` fires this weapon.
- With weapon `33`'s [Weapons.dat - Behavior](reference.md#eud-656670) at `5` (appears on the attacker), it detonates right at the beacon.
- Change [Weapons.dat - Effect](reference.md#eud-6566f8) at runtime: `3` Splash (Enemy) with [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `250`, `8` EMP, `18` Acid Spores, `10` Ensnare.
- The default 250-damage Splash (Enemy) only spares non-target units owned by the beacon's owner. Other players' allied units are hit.

## Caveats
- **The Shuttle's card and flags are shared by all players.** The Shuttle's card keeps only Scanner Sweep, so the load and unload buttons disappear (right-click moving still works). Every Shuttle gets energy. Only the tech 4 permission is per player.
- **The image and weapon slots are shared with stock content too.** Images `261` and `262` are the Science Vessel turret and shadow, `60` is the Zerg building explosion, and weapon `33` is the Science Vessel's EMP. Keep Science Vessels and Zerg buildings off the map. The Comsat Station's normal Scanner Sweep also becomes the same orbital strike.
- **Only the default warhead spares friendlies, and only the same owner's.** Other players' allied units are hit even by the default warhead. EMP, Acid Spores and Ensnare follow their stock spell rules.
- **Use only Effect `3`, `8`, `10` or `18`.** Other values include ones that crash the game (`19`, `20`, `23`, 25 and above), ones that throw the effect to the map's top-left corner at (0, 0) (`11`, `13`, `17`), and ones that do nothing (`12`, `22`).
- **Attach the charge image only after the initial order has settled.** Attaching `314` directly crashes at creation or skips the shot on the first tick. Go through `wait 2` or more; here, script `53` with `wait 63`.
