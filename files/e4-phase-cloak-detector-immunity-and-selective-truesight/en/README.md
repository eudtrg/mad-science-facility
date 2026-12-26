# A Cloaked Unit Only Chosen Players Can See

## What the video shows
Two windows side by side: P1 on the left with no detector, P2 on the right with an Observer, Missile Turret and Scanner Sweep. The two players do not share vision.

- At first, P1 sees the cloaked Dark Templar in the middle clearly without any detector and fires on it with three Marines. On P2's screen the same Dark Templar is only a shimmer, and P2's Marines fire not a single shot.
- Flipping it in one go, P1's three Marines lose their target and queued orders in the same frame. On P2's screen the Dark Templar is revealed at once and P2's three Marines open fire together.
- Releasing the lock, P2's Observer and turret detect it as usual, and P1 can no longer see it.

## Concepts
```
 Normally: detection updates every 31 frames (Secondary Order Timer 30 → 0)
   mask = owner | owner's shared vision | Parasite Flags | those players' shared vision
        + nearby detectors and Scanner Sweeps (only those with Blind State 0)

 Commit tick T  (ticks where the fog counter is 0 or 1 are pushed back one tick)
   ② nearby detectors and Scanner Sweeps Blind State = 1   → detectors contribute 0
      target Parasite Flags = players to show it to, M
      Visibility Status |= 0x80000000, Secondary Order Timer = 0 → recalculated this very tick
        │  new mask = owner | M
        │  the value changed, so the engine drops targets and queued orders and switches the cloak graphics
        ▼
 ③ T+1    restore blindness and Parasite Flags to 0
    after  Secondary Order Timer = 30 every tick → commit again if the mask changes
```

### ① What detection is built from — a mask recalculated every 31 frames
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md), [Unit status and advanced flags](concepts/unit-flags.md)

The detection mask of a cloaked or burrowed unit is normally recalculated once each time [Secondary Order Timer](reference.md#cunit-91) goes from `30` to `0`, so every 31 frames, and stored in [Visibility Status](reference.md#cunit-e4).
- It starts from `(1 << owner) | owner's shared vision | parasite mask | shared vision of the players who parasited it`. The parasite mask is [Parasite Flags](reference.md#cunit-121).
- It then finds normal detectors with a 352-pixel area search, and Scanner Sweeps by walking the whole revealer list from [firstRevealer](reference.md#eud-628434). The revealer list is walked without an area search box, but the final detection check still has a distance test.
- Each detector adds its detection bit only if it has the detector bit (`0x8000`) in [Units.dat - Advanced Flags](reference.md#eud-664080) and its [Blind State](reference.md#cunit-123) is `0` (not blinded).

### ② Commit tick — blind the detectors for one tick and swap the mask
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

At commit tick `T`, three things happen together.
- Walk the active list from [First Unit Pointer](reference.md#eud-628430) for detectors whose X and Y differences from the target are each 384 pixels or less, and the revealer list for detectors like Scanner Sweeps, and set their [Blind State](reference.md#cunit-123) to `1`. Up to 64 in total are held. The detectors contribute 0 this tick.
- Put the bits of the players to show it to, `M`, into the target's [Parasite Flags](reference.md#cunit-121).
- OR `0x80000000` into [Visibility Status](reference.md#cunit-e4) so it deliberately differs from the old value, and set [Secondary Order Timer](reference.md#cunit-91) to `0` to wake the update at once.

The new mask is `owner | M`. Since it differs from the old value, the engine itself removes attack targets and Shift-queued orders aimed at that unit on every client, and switches the HD and SD cloak graphics at once.

```eps
function executeCommitNow() {
    restoreBlinded();                       // undo the previous blinding
    blindNearbyDetectors(lockUnit);         // nearby detectors and Scanner Sweeps Blind State = 1
    bwrite(lockUnit + 0x121, wantMask & 0xFF);              // Parasite Flags = M
    dwwrite(lockUnit + 0xE4,
        (dwread(lockUnit + 0xE4) & 0xFF) | 0x80000000);     // force Visibility Status to change
    bwrite(lockUnit + 0x91, 0);             // Secondary Order Timer: recalculate now
    phaseState = 2;
}
```

### ③ Dodging the fog tick and locking — fixed with no trace
Fog recalculation runs on the tick when [Fog of War Update Counter](reference.md#eud-51ce98) is `1`. If the detectors are blinded on that tick, their terrain vision can shrink to 2 tiles and flicker. So on ticks where the counter is `0` or `1`, the commit is pushed back one tick.
- At `T+1`, every detector's [Blind State](reference.md#cunit-123) and the target's [Parasite Flags](reference.md#cunit-121) go back to `0`. No vision flicker or parasite marker is left.
- From then on, [Secondary Order Timer](reference.md#cunit-91) is held at `30` every tick. Every 300 frames, the engine reassigns this timer for all units, and any unit that gets `0` updates on that frame and picks up nearby detectors' bits. Check every tick whether [Visibility Status](reference.md#cunit-e4) holds the chosen value, and commit again if it differs.
- To release the lock, set the parasite flags to `0`, OR `0x80000000` in again and set the timer to `0`. Normal detector detection is recalculated at once and returns to the 31-frame cycle.

```eps
// Call at the very start of every tick
if (phaseState == 1) {                      // deferred commit
    if (dwread(0x51CE98) > 1) executeCommitNow();
} else if (phaseState == 2) {               // T+1: clear the traces
    restoreBlinded();
    bwrite(lockUnit + 0x121, 0);
    bwrite(lockUnit + 0x91, 30);
    phaseState = 3;
} else {                                    // keep the lock
    bwrite(lockUnit + 0x91, 30);
}
```

## Caveats
- **It only splits players who do not share vision.** The update ORs in the shared vision of the players in `M`, so between allies who share vision you cannot make it visible to only one side. On maps with team shared vision on, first separate vision at start with the "Turn OFF Shared Vision" script through `RunAIScript`.
- **Do not skip the fog-tick deferral or the next-tick restore.** If [Fog of War Update Counter](reference.md#eud-51ce98) is `1` or less right before committing, always push it back one tick; otherwise detector vision flickers or fog leaks through the temporary parasite. On the tick after the commit, put blindness and [Parasite Flags](reference.md#cunit-121) back to `0` right away.
- **Blinding covers up to 64 units at once.** If the detectors near the target plus the revealer-list detectors exceed 64 at the commit tick, the extra ones are not blinded and add their detection bits.
- **Write Visibility Status only as an aligned 4-byte value.** Leave [Resource Type](reference.md#cunit-e0) right before it alone. Use it only on living units that are properly cloaked or burrowed (`0x300` in [Status Flags](reference.md#cunit-dc)).
- **Fence off local input separately.** The core technique changes only unit fields inside the synced section with no global tables or dummy units, so the game does not desync. But parts that read the local [Virtual Key Array](reference.md#eud-596a18), such as the demo's key input, must be gated by player count so they do not run with several players.
