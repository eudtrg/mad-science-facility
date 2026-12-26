# A Battlecruiser Mothership Carrying a Fighter Squadron

## What the video shows
One friendly Battlecruiser is the mothership; the squadron is three Wraiths and two Scouts with shields worn down to around 10%. The on-screen text is the docked count (Docked), launched count (Out) and Scout shields (Scout Shd).

- The five fighters fly to the moving mothership and disappear inside (Docked 5/5).
- When an enemy Battlecruiser appears, the mothership launches the squadron. The Scouts' shields jump from 13% to 100%, and the fighters circle the enemy, each firing its own weapon.
- A global recall brings all five back inside the mothership, and then they launch again.

## Concepts
```
 ① Linking the hangar  ── within one tick, switch types to Carrier/Interceptor, write the hangar links, switch back
        │
        ▼
 ② Docking and launch  ── give fighters the return order and the mothership the carrier attack order
        │                  the interceptor-only 50% HP check is skipped, and launching fills shields
        ▼ every 9 frames
 ③ Circling and mass recall ── shields are compared to a quarter of the Interceptor max shield; short means return
        │                      raising that value to 65535 for 9 frames recalls everyone
        ▼
 ④ Death cleanup       ── stock hangar cleanup is skipped, so empty the links in the same tick
```

### ① Linking the hangar — writing hangar fields with a same-tick type swap
→ Concept card: [Temporary unit type swap](concepts/type-swap.md) · [Transport slots and subunits](concepts/transport-and-subunits.md)

Carriers and Interceptors form a doubly linked list through their hangar fields. These are shared fields whose meaning depends on the unit type, and they act as hangar fields only while [Unit Type](reference.md#cunit-64) is Carrier (`72`) or Interceptor (`73`). So switch the type briefly within one tick, write, and switch it right back.
- Mothership (Battlecruiser, while switched to `72`): the [Vulture - Spider Mines](reference.md#cunit-c0) slot is the docked list head `0`, the [Building - Addon Building Type](reference.md#cunit-c4) slot is the launched list head (first fighter), then [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) is the docked count `0` and [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9) the launched count `n`.
- Fighters (while switched to `73`): the same three slots become parent (mothership), next fighter and previous fighter, and [Scarab/Interceptor - In Hangar](reference.md#cunit-cc) gets `1` (currently outside the mothership).
- Reading the mothership's hangar counts also needs a brief switch to `72` and back to get the real values.

```eps
wwrite(boss + 0x64, UID_CARRIER);       // mothership briefly a Carrier
dwwrite(boss + 0xC0, 0);                // docked list head
dwwrite(boss + 0xC4, ptrs[0]);          // launched list head
dwwrite(boss + 0xC8, count * 256);      // docked 0, launched count
wwrite(boss + 0x64, bossUid);
for (var i = 0; i < count; i++) {
    // c = ptrs[i], nxt/prv = neighbouring fighters (0 if none), orig = original type
    wwrite(c + 0x64, UID_INTERCEPTOR);  // fighter briefly an Interceptor
    dwwrite(c + 0xC0, boss);            // parent
    dwwrite(c + 0xC4, nxt);             // next
    dwwrite(c + 0xC8, prv);             // previous
    dwwrite(c + 0xCC, 1);               // outside the mothership
    wwrite(c + 0x64, orig);
}
```

### ② Docking and launch — stock carrier orders as they are
→ Concept card: [Current order](concepts/current-order.md)

Once linked, the stock docking, launch and circling orders run on ordinary fighters unchanged, skipping the 50% HP check applied only to Interceptors.
- Docking: write `69` ([Return To Parent (Interceptor)](reference.md#dat-orders-69)) to the fighter's [Main Order ID](reference.md#cunit-4d) and `0` to [Main Order State](reference.md#cunit-4e). It follows the mothership even while it moves and goes inside.
- Launch: write the enemy to the mothership's [Order Target Unit](reference.md#cunit-5c), the enemy's [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a) to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), set the current order to `56` ([Attack Unit (Carrier)](reference.md#dat-orders-56)), and set the state and [Main Order Timer](reference.md#cunit-54) to `0`.
- Launched fighters get their max shields refilled at once. They then circle the enemy under [Move&Attack (Interceptor)](reference.md#dat-orders-64), firing their own original weapons.

### ③ Circling and mass recall — one global cell is the recall switch
Every 9 frames ([Order Queue Timer](reference.md#cunit-85)), [Move&Attack (Interceptor)](reference.md#dat-orders-64) compares the fighter's current shields with a quarter of the Interceptor (`73`) cell (`0x660E92`), a fixed entry inside the global [Units.dat - Shield Amount](reference.md#eud-660e00) table, and switches to the return order `69` if they fall short. At the stock `40` a fighter returns below `10` shields, so to set a custom return threshold write four times the desired shield value.
- With the stock value, shieldless Wraiths return as soon as they engage. Setting this cell to `0` at map start lets shieldless fighters keep fighting.
- Raising it to `65535` for 9 frames and then back to `0` catches every fighting squadron member on its next check and sends it home. The whole map's squadrons return at once without writing to each unit.

### ④ Death cleanup — empty the links in the same tick
A non-Carrier mothership and non-Interceptor fighters skip the stock hangar cleanup when they die. Watch for deaths every frame ([Main Order ID](reference.md#cunit-4d) is `0` ([Die](reference.md#dat-orders-0)) or [Sprite](reference.md#cunit-0c) is `0`) and zero the links within that tick, so no pointer to a removed unit crashes the game.
- When the mothership dies, `unlinkAllOnBossDeath` clears its list heads and counts and every fighter's links. Fighters outside switch to [Guard (Player)](reference.md#dat-orders-3) and fly free; fighters inside are cleaned up with [Die](reference.md#dat-orders-0).
- When one fighter dies, `unlinkFighter` clears its links and joins the previous fighter's next field to the next fighter's previous field. If it was the first fighter it also fixes the mothership's list head, and it updates the mothership's docked and launched counts. All of this is written with the same-tick type swap.

## Caveats
- **The Interceptor max shield cell is shared by the whole map.** If regular Carriers and Interceptors are on the map, the `0` baseline and the `65535` recall pulse apply to them just the same.
- **Fix the list in the same tick when a single fighter dies.** Unless the front link (previous fighter's next field), back link (next fighter's previous field) and the mothership's counts are updated with a same-tick type swap, a link to the removed unit remains.
- **Swap the type to read the mothership's hangar counts too.** Read as a Battlecruiser, the hangar fields do not give their real values. Switch to `72` briefly and back.
- **If returning fighters wander around the mothership, tighten their turning and checks.** The return order's slow 9-frame check and air unit separation can leave ordinary fighters circling the mothership. While returning, keep [Flingy Turn Radius](reference.md#cunit-22) at `127` and [Order Queue Timer](reference.md#cunit-85) at `0` so they dock on the first pass. Restore the original turn value (such as `40`) before launching.
