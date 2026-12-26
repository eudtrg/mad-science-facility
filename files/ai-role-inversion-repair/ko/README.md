# 날아가는 배틀크루저를 쫓아 고치는 SCV

## 영상 설명
컴퓨터 테란 본진 옆에서 체력이 40%인 배틀크루저를 날린다. 화면 글씨는 배틀크루저 체력과 지금 수리 중인 SCV 수다.

- 그냥 넘긴 배틀크루저에는 SCV가 한 기도 붙지 않는다. 역할을 바꿔 넘긴 배틀크루저에는 SCV 5기가 모두 따라붙어 날아가는 기체를 100%까지 용접한다.
- `[K]` 장면에서 왼쪽 SCV는 미네랄을 캐고, 오른쪽 경비 SCV 2기는 미네랄 바로 옆에서도 캐지 않는다. 하이 템플러로 꾀어냈다가 치우면 원래 초소로 돌아간다.
- 경비 SCV 하나를 죽이면 커맨드 센터가 SCV를 새로 뽑고, 새 SCV가 죽은 SCV의 초소로 걸어간다.

## 개념
```
 ① 깨끗한 마을 ── 받는 컴퓨터에 자동 생산이 없는 마을만 먼저 연다
        │
        ▼ GiveUnits 한 번 (같은 트리거 안에서 표를 바꿨다가 바로 원복)
 ② AI 갈림길   ── Computer AI Unit Type 0x02 켜짐 → 마을 AI (일꾼 목록 / 건물 목록)
        │                                꺼짐 → 경비 AI (초소 좌표를 기억)
        ├──────────────────────────────┐
        ▼                              ▼
 ③ 마을 건물이 된 배틀크루저       ④ 경비가 된 SCV
    유휴 SCV가 건물 목록을 돌며        캐지 않고 초소로 돌아가고
    거리 제한 없이 수리를 건다         죽으면 커맨드 센터가 다시 뽑는다
        │                              │
        └──────────────┬───────────────┘
                       ▼
 ⑤ 안전하게 떼기 ── 해제 경로가 AI를 마을로 잘못 읽지 않게 비트를 잠깐 맞춘다
```

### ① 깨끗한 마을 — 받는 컴퓨터에 마을만 연다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)

유닛을 넘겨주는 쪽은 사람 슬롯([Player Type](reference.md#player-08) `2`), 받는 쪽은 컴퓨터 슬롯(`1`)이다. 받는 컴퓨터에는 마을이 있어야 일꾼·건물 목록이 생긴다.
- [AIScript pointer](reference.md#eud-68c104)가 가리키는 버퍼 꼬리에 `0x03`(start_town), `0x24`(stop) 두 바이트만 적고, `PB3F` 이름을 빌려 `RunAIScriptAt`으로 돌린 뒤 시작 위치를 바로 되돌린다.
- 원판 스크립트를 돌리지 않으므로 컴퓨터가 일꾼이나 병력을 멋대로 뽑지 않는다.

### ② AI 갈림길 — 넘기는 한 번만 표를 바꾼다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

`GiveUnits`가 유닛을 컴퓨터에게 넘기면 엔진은 붙어 있던 AI를 떼고 새 AI를 붙인다. 새로 붙일 때 [Units.dat - Computer AI Unit Type](reference.md#eud-660178)의 비트 `0x02`를 본다.
- 켜져 있으면 마을 AI로 간다. [Units.dat - Advanced Flags](reference.md#eud-664080)에서 일꾼 비트(`0x08`)가 켜진 유닛은 일꾼 목록, 건물 비트(`0x01`)가 켜진 유닛은 건물 목록에 들어간다.
- 꺼져 있으면 지금 좌표를 초소로 기억하는 경비 AI 목록에 들어간다.
- 한 번 붙은 AI는 표를 되돌려도 그대로 남는다. 그래서 `GiveUnits` 바로 앞에서 비트를 바꾸고 바로 뒤에서 원래 값으로 돌린다.
- 배틀크루저는 `0x02`와 건물 비트를 켜서 넘기고, SCV는 `0x02`를 꺼서 넘긴다.

```eps
// 사람 기증자의 배틀크루저를 컴퓨터 마을의 건물 목록에 넣는다
const origAi = bread(UNIT_AI_FLAGS + uid);          // Computer AI Unit Type
const origSa = dwread(UNIT_SA_FLAGS + uid * 4);     // Advanced Flags
setUnitBox(loc, u, 16);
bwrite(UNIT_AI_FLAGS + uid, origAi | 0x02);         // 마을 AI 쪽으로
dwwrite(UNIT_SA_FLAGS + uid * 4, origSa | 0x01);    // 건물 목록으로
GiveUnits(1, uid, donorPl, loc, targetPl);
dwwrite(UNIT_SA_FLAGS + uid * 4, origSa);           // 같은 줄에서 원복
bwrite(UNIT_AI_FLAGS + uid, origAi);
```

### ③ 날아가는 배틀크루저 수리 — 유휴 SCV가 건물 목록을 돈다
놀고 있는 컴퓨터 일꾼은 마을 건물 목록을 돌며 [Connected Unit](reference.md#cunit-80)이 `0`인지, 안전한 곳인지, 완성됐는지, 체력이 깎였는지만 본다. 건물 비트는 다시 보지 않고, 거리 제한 없이 [Repair Unit (SCV)](reference.md#dat-orders-34)를 건다. 그래서 맵 끝까지 날아간 배틀크루저도 쫓아간다.
- AI SCV는 대상의 이동 가능 비트([Status Flags](reference.md#cunit-dc) `0x20000`)가 켜져 있으면 대상의 오더 목표가 자기일 때만 수리를 이어 간다. 이 비트는 서 있는 배틀크루저에도 늘 켜져 있으므로 한 번 꺼 둔다. 끈 채 멀리 가거나 죽으면 원래 자리에 다른 비행 유닛을 미는 값이 남는다.
- [Connected Unit](reference.md#cunit-80)은 한 기만 수리하게 잠그는 칸이다. 체력이 덜 찼으면 `0`으로 비워 유휴 SCV 전원이 한꺼번에 붙게 한다.
- 배틀크루저는 [Movement State](reference.md#cunit-97)를 `7`(공중 직접 이동)로 두고 [Target Pos X](reference.md#cunit-10)·[Next Movement Waypoint X](reference.md#cunit-18)·[Next Target Waypoint X](reference.md#cunit-1c)에 목표 좌표를 써서 날린다.
- 용접 사거리는 5픽셀이라, [Flingy Top Speed](reference.md#cunit-34)를 `180`쯤으로 낮춰 SCV보다 느리게 난다.

```eps
function keepAirRepairable(u, maxHpFixed) {
    if (isAliveUnit(u) == 0) return;
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFDFFFF); // 이동 가능 비트 끄기
    if (dwread(u + 0x08) < maxHpFixed) {
        dwwrite(u + 0x80, 0);                         // 수리 잠금 풀기
    }
}
```

### ④ 경비 SCV — 캐지 않고, 돌아가고, 다시 뽑힌다
→ 개념 카드: [생산 대기열](concepts/build-queue.md)

경비 AI가 붙은 SCV는 일꾼 AI가 아니라서 미네랄 옆에서도 캐러 가지 않는다. 놀 때 지금 좌표가 초소와 다르면 [Return To Base (Computer)](reference.md#dat-orders-163)로 돌아간다.
- 일꾼 비트를 잠깐 끄고 죽이면 경비 칸이 죽음으로 기록되고, 다음 AI 틱에 커맨드 센터가 SCV를 새로 뽑는다.
- 훈련이 끝나는 틱에 일꾼 비트가 꺼져 있으면 새 SCV가 일꾼 목록 대신 죽은 경비 칸에 붙어 원래 초소로 걸어간다. 커맨드 센터의 [Unit beingBuilt](reference.md#cunit-ec)가 `0`이 아니게 되면 비트를 끄고, 다시 `0`이 되면 되돌린다.
- 살아 있는 경비 SCV를 다시 뽑히지 않게 치우려면 환상 비트([Status Flags](reference.md#cunit-dc) `0x40000000`)를 켜 다음 AI 주기에 회수되게 한 뒤 제거한다.

### ⑤ 안전하게 떼기 — 해제 경로는 AI 종류를 보지 않는다
붙어 있던 AI를 떼는 경로는 그 AI가 실제로 무슨 종류인지 보지 않는다. [Units.dat - Advanced Flags](reference.md#eud-664080)의 건물·일꾼 비트만 보고 AI 안의 한 칸을 마을 주소로 읽는다. 경비 AI의 그 칸에는 초소 Y 좌표가 들어 있다.
- 넘겨주는 쪽은 AI가 없는 사람 슬롯으로 둔다. 떼어 낼 AI가 없으니 잘못 읽을 일도 없다.
- 건물 목록에 넣은 배틀크루저를 없앨 때는 건물 비트를 잠깐 켜고 `RemoveUnitAt`을 부른 뒤 되돌린다.
- 경비 SCV를 죽이거나 없앨 때는 일꾼 비트를 잠깐 끄고 `KillUnitAt`·`RemoveUnitAt`을 부른 뒤 되돌린다.

## 주의 사항
- **두 표는 모든 플레이어가 같이 쓴다.** [Units.dat - Computer AI Unit Type](reference.md#eud-660178)과 [Units.dat - Advanced Flags](reference.md#eud-664080)는 넘기기·제거·처치 바로 뒤에 원복하지만, 새 SCV 훈련이 끝나기를 기다리는 동안은 모든 플레이어의 SCV에서 일꾼 비트(`0x08`)가 꺼져 있다.
- **건물에는 경비 AI를 붙이지 않는다.** 맞는 순간 경비 AI의 칸을 마을 주소로 읽어 게임이 꺼진다.
- **경비 SCV가 일꾼 비트가 켜진 채 죽으면 게임이 꺼진다.** 맞기만 해서는 괜찮지만, 전투에서 죽는 순간 해제 경로가 마을을 잘못 읽는다. 실전 맵에서는 죽기 전에 회수하거나, 무적으로 지키거나, 일꾼 비트를 관리한다.
- **수리는 자원을 쓴다.** 컴퓨터 슬롯에 미네랄과 가스가 넉넉해야 한다. 시연은 짧게 보여 주려고 배틀크루저·SCV의 [Units.dat - Build Time](reference.md#eud-660428)과 커맨드 센터의 [Units.dat - Supply Provided](reference.md#eud-6646c8)를 잠깐 바꿨다가 끝날 때 되돌린다.
