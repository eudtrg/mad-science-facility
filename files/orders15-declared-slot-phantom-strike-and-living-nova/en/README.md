# Long-Reach Melee Hits and a Blast That Spares the Caster

## What the video shows
- Act 1: Infested Kerrigan uses her stock `[E]` (the Ensnare button) on a distant Wraith and on an Archon inside Dark Swarm. 50 damage lands instantly, with no projectile.
- Act 2: a Zealot lands two 16-damage hits on an air target 9 tiles away, and still uses its stock attack on a Marine right next to it.
- Act 3: an Infested Terran sets off two 500-damage blasts at its feet in a row, keeping its full 60/60 HP.

## Concepts
```
 Spell order ── passes range and facing checks → spends energy → hands the Orders.dat - Animation number to the sprite
                │
                ├─ slot 5 (GndAttkRpt)       ① melee command attackmelee damages the target pointer directly
                │
                ├─ order with no weapon check ② shared order for the Zealot + Energy Technology 44
                │
                └─ slot 13 (SpecialState1)   ③ the Infested Terran spawns its suicide weapon at its feet and survives
```

### ① Slot 5 — a melee hit instead of the spell
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md), [Images and iscript](concepts/iscript.md)
Once a common spell order passes its range and facing conditions, it spends energy and immediately hands the [Orders.dat - Animation](reference.md#eud-664d40) number to the unit's sprite.
- On slot `5` (GndAttkRpt), a unit that is not already attacking automatically enters slot `2` (GndAttkInit), skips the original spell cast and runs the melee command `attackmelee`.
- `attackmelee` only checks whether [Order Target Unit](reference.md#cunit-5c) is set, and whether the attacker is a burrowed Lurker or a hallucination. It ignores whether the target is in the air, distance, weapon target flags, Dark Swarm, Disruption Web and the high-ground miss chance, and deals damage at once.
- Kerrigan: changing order 146's ([Use Ability (Ensnare)](reference.md#dat-orders-146)) Animation to `5` is one byte, and her stock `[E]` becomes a hitscan strike. To use it, turn on that player's Ensnare ([Ensnare](reference.md#dat-techdata-17)) in the `player × 24 + 17` cells of [SC Technologies Available (0-23)](reference.md#game-dd34) and [SC Technologies Researched (0-23)](reference.md#game-de54).

```eps
// Allow only stock declared animation slots (0–27)
function setDeclaredOrderAnim(ord, anim) {
    if (ord >= 189) return 0;
    if (anim > 27) return 0;
    bwrite(0x664D40 + ord, anim);  // Orders.dat - Animation
    return 1;
}
setDeclaredOrderAnim(146, 5);      // Kerrigan [E] → GndAttkRpt
```

### ② Shared order for the Zealot — pick an order with no weapon check
- Spell orders with weapon targeting on (Lockdown, for example) have weapon target conditions that reject organic air targets.
- Order 144 ([Use Ability (Plague)](reference.md#dat-orders-144), 9-tile range) has weapon targeting off. Give it Animation `5` and [Orders.dat - Energy Technology](reference.md#eud-664e00) `44` (no tech), and it skips both the weapon target check and the spell condition check. The Zealot's two-hit melee attack lands on any air or ground target as is.
- Zealots have no such button, so a trigger checks for a living enemy target and then issues the order. In melee range, the stock attack is unchanged.

### ③ Slot 13 — a suicide blast that does not kill
→ Concept card: [Current order](concepts/current-order.md)
Give order 113 ([Use Ability (Yamato Gun)](reference.md#dat-orders-113)) Animation `13` and Energy Technology `44`.
- The Infested Terran's declared slot `13` (SpecialState1) does not run the suicide death sequence. It spawns the suicide weapon ([Suicide (Infested Terran)](reference.md#dat-weapons-54)) at the caster's feet and runs only the explosion effect and `sigorder 1`.
- The splash damage routine excludes the caster itself, since it matches the bullet's source unit. So the Infested Terran survives with no HP loss.
- Slot `13` does not send the attack-repeat return command or completion signal `2`, though. Right after the blast, clear `0x08` in [Movement Flags](reference.md#cunit-20), remove `0x01` from [Order Signal](reference.md#cunit-4f) and add `0x02`, or the next cast is blocked. Call the function below every frame.

```eps
function finishLivingNova(u) {
    if (bread(u + 0x4D) != 113) return 0;  // during Use Ability (Yamato Gun)
    if (bread(u + 0x4E) != 2) return 0;
    var sig = bread(u + 0x4F);
    if ((sig & 1) == 0) return 0;          // after the blast's sigorder 1
    bwrite(u + 0x20, bread(u + 0x20) & 0xF7);  // clear Movement Flags 0x08
    bwrite(u + 0x4F, (sig & 0xFE) | 2);        // deliver completion signal 2
    return 1;
}
```

## Caveats
- **The order table is shared by the whole map.** Animation and Energy Technology apply to all players and every unit type that uses those orders. With order 146 changed, every time a Queen casts Ensnare it leaves a rock on the spot and uses up a bullet slot; once all 100 slots fill up, no new bullets spawn anywhere on the map (no crash). Order 144 replaces the Defiler's Plague, and 113 replaces the Battlecruiser's Yamato Gun. When you need the original behavior, restore the 5 backed-up bytes.
- **Write only declared slots `0`–`27` as animation numbers.** The engine does not check an upper limit on this number. Results for undeclared slots vary by script and number, and the Infested Terran's slot `145` crashes the game at once. Guard writes to 27 or below, as in the function above.
- **The melee strike needs an enemy unit clicked directly.** Clicking empty ground leaves Order Target Unit at 0, so it is spent for 0 damage; clicking a friendly unit damages that friendly.
- **The nova only hits within 60px of its feet, and it hits friendlies.** Damage is 500 within the inner 20px, 250 within the middle 40px and 125 within the outer 60px. Cast at a distant target, it blows up harmlessly at its feet for 0 damage. Friendly ground units inside the radius also take 500 damage, so keep them more than 60px away.
