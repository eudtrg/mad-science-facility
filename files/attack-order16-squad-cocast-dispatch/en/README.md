# A Co-Cast Button for Mixed Squads

## What the video shows
- `[J]`: Ten units — High Templar, Science Vessel, Arbiter, Dark Archon, Defiler, Queen, Marine, Siege Tank, Zergling and Dropship — are selected together and button 7 is clicked on the black fog. With no research, Psionic Storm, EMP, Stasis, Maelstrom, Dark Swarm and Ensnare land together in formation, and a Marine with 0 energy opens the fog with a scanner sweep. The tank sieges, the Zergling burrows, and the Dropship flies to the spot and unloads. A second spot clicked with Shift gets hit right after.
- `[K]`: Four Marines move, then blow themselves up on the spot with a Die order queued with Shift. In the same scene, a Firebat skips the button, a Probe builds a Pylon as usual and a Goliath fights with a normal A-click on the ground.
- `[L]`: Every changed table and the mixed selection card are restored, then the sandbox opens.

## Concepts
```
 Mixed selection card ──▶ button 7 = "order 8 target" button (copied into an unused button array)
        │ click on ground · black fog · water
        ▼
 ① Weapon targeting check off ── suppresses the 'Unable to attack target.' error text and sound on ground clicks
        │ command handling (blacklist and tech research checks pass as order 8)
        ▼
 ② Per-type substitution     ── a targetless click becomes each unit's Attack Move Order entry (23 is skipped)
 ③ Obstruction check off     ── no snapping the clicked point to walkable tiles, so water and cliff aiming works
 ④ Queueing allowed          ── Can Be Queued on the new orders lets Shift chains stack in the queue
```

### ① Mixed selection card — adds an order 8 targeting button
→ Concept card: [Command card](concepts/button-set.md)

The normal attack button (A) sends order 14 ([Attack Move](reference.md#dat-orders-14)) when you click the ground. Stock data also has a separate targeting button action that sends order 8 ([Attack](reference.md#dat-orders-8)) for empty ground and black fog clicks alike, and this technique puts that action on a button. Clicking a building image left in the fog does not trigger co-casting.
- The default mixed selection card is row 244 of [s_button Offset](reference.md#eud-5187e8). The stock mixed selection array is 100 bytes (5 buttons) at the fixed spot `0x515D68` in the global button table. Copy those 5 buttons into the 12-button spot `0x518148` (the Factory button array, unused on this map), write the co-cast button for slot 7 as the 6th button, and point row 244 at this 6-button array.
- The Probe's basic build menu (9 buttons) sits at a separate spot, `0x516D08`, and this technique never touches it.
- Setting the order 8 entry of [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) to `0` turns off the weapon targeting check. Ground clicks do not trigger the `Unable to attack target.` error text and sound.
- Right after linking or restoring, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the card at once.

```eps
function installCocastDispatch() {
    if (defaultsSaved == 0) initCocastDefaults();
    bwrite(ORDERS_USE_WEAPON + ORDER_ATTACK1, 0);    // order 8 weapon targeting check off
    bwrite(ORDERS_OBSTRUCT + ORDER_ATTACK1, 0);      // order 8 walkable-tile snap off
    for (var i = 0; i < 25; i++)                     // copy the stock 5-button mixed card (100B)
        dwwrite(ARR_COCAST_SLOT + i * 4, dwread(ARR_F4_ORIG + i * 4));
    // 6th button: slot 7, order 8 targeting action
    writeButtonEntry(ARR_COCAST_SLOT, 5, 7, 250, REQ_ALWAYS, ACT_ATTACK_ORDER8, 0, 0, 400, 0);
    dwwrite(S_BUTTON_F4 + 0, 6);                     // button count
    dwwrite(S_BUTTON_F4 + 4, ARR_COCAST_SLOT);       // button array address
    dwwrite(S_BUTTON_F4 + 8, 0xFFFF);
    refreshCommandCard();
    return 1;
}
```

### ② Per-type substitution — one ground click becomes a different order per unit
→ Concept card: [Current order](concepts/current-order.md) · [Transport slots and subunits](concepts/transport-and-subunits.md)

When the synced command handler receives order 8, it runs the 24-order blacklist and the tech research check against order 8 and passes them. Then, for a targetless ground click, it replaces each unit's order with its [Units.dat - Attack Move Order](reference.md#eud-663a50) value, skipping units whose value is `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)).
- So the substituted orders never check research again. [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Maelstrom)](reference.md#dat-orders-186), [Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Use Ability (Ensnare)](reference.md#dat-orders-146), [Siege Mode](reference.md#dat-orders-98) and [Burrow](reference.md#dat-orders-116) run without research.
- Give the Dropship [Move&Unload Unit (Transport)](reference.md#dat-orders-112), and units that should blow themselves up [Die](reference.md#dat-orders-0).
- To give [Use Ability (Scanner Sweep)](reference.md#dat-orders-139) to an energyless Marine, lower the scan (4) entry of [Techdata.dat - Energy Cost](reference.md#eud-656380) to `0`. Recall (21) works the same way.

```eps
function setCocastOrder(uid, orderId) {
    if (uid >= 228 || orderId >= 189) return 0;
    if (uid == UID_MEDIC) return 0;                  // hijacked into heal-move
    if (isCastSpellAoeOrder(orderId) == 1 && isSafeAoeCaster(uid) == 0) return 0;
    if (orderId == ORDER_BURROW && (dwread(UNITS_FLAGS + uid * 4) & FLAG_BURROWABLE) == 0) return 0;
    bwrite(UNITS_ATTACK_MOVE + uid, orderId);
    if (orderId == ORDER_DIE || orderId == ORDER_SCANNER_SWEEP || orderId == ORDER_RECALL
        || isCastSpellAoeOrder(orderId) == 1)
        bwrite(ORDERS_QUEUEABLE + orderId, 1);       // allow Shift queueing
    var subUid = wread(UNITS_SUBUNIT1 + uid * 2);    // lock tank/Goliath turrets to skip
    if (subUid < 228) bwrite(UNITS_ATTACK_MOVE + subUid, ORDER_NOTHING2);
    return 1;
}
```

### ③ Obstruction check off — aim directly at water and cliffs
Setting the order 8 entry of [Orders.dat - Can Be Obstructed](reference.md#eud-6654c0) to `0` drops the step that pulls the clicked point onto a walkable tile.
- You can aim precisely at water or cliff tops.
- Over land, area spells spread out in the squad's shape without stacking on one point. Clicking the middle of wide water stacks ground casters' spells on the clicked point.

### ④ Queueing allowed — Shift chains stack in the command queue
The queueing step that follows checks [Orders.dat - Can Be Queued](reference.md#eud-665700) for the substituted order. Stock area spells, scan, recall and Die all have `0`, so a Shift click overwrites the previous command.
- Raising that order's value to `1` when you assign it lets double Shift casts of area spells and a Shift-queued Die after a move stack in the standard queue.

## Caveats
- **Every table changed is global.** [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00), [Orders.dat - Can Be Queued](reference.md#eud-665700), [Orders.dat - Can Be Obstructed](reference.md#eud-6654c0), [Units.dat - Attack Move Order](reference.md#eud-663a50), [Techdata.dat - Energy Cost](reference.md#eud-656380), row 244 of [s_button Offset](reference.md#eud-5187e8) and the `0x518148` array apply to every player and every unit of that type. `0x518148` is the Factory (113) stock button array, so borrow it only on maps with no Factory, and restore everything with `restoreCocastDefaults()` when done.
- **Never overwrite the Probe's basic build menu (`0x516D08`).** Write the new buttons into the separately borrowed array, not into or around the stock mixed selection array.
- **Limit which units can take each order.** Give the 8 area spells (Storm, EMP, Stasis, Maelstrom, Dark Swarm, Ensnare, Plague, Disruption Web) only to casters with a cast-finished signal (Science Vessel, Queen, Defiler, Corsair, Dark Archon, High Templar, Arbiter and their heroes), and Burrow only to Zerg units that can burrow. Otherwise the unit gets stuck in that order. Leave out the Medic (34), which the engine hijacks into heal-move, and for the Siege Tank (5) and Goliath (3) lock their turret subunits (6, 4) to `23` as well.
- **Normal A-clicks on units change too.** With order 8's weapon targeting check off, the client no longer pre-rejects A-clicks directly on air units, invincible units or minerals. Sync and stability are unaffected, and A-clicking the ground (attack-move, order 14) works as before.
