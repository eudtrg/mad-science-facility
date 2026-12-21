# 유도 자폭병을 미끼로 빼돌리는 채프

## 영상 설명
아군 시즈 탱크 두 대(북쪽·남쪽) 오른쪽에 미끼 비콘이 하나씩 있다. 적 스파이더 마인, 리버 스캐럽, 인페스티드 테란이 탱크를 노린다.

- `[J]` 비콘을 180픽셀 옆에 두고 채프를 켜면, 세 종류 모두 탱크 대신 비콘 쪽으로 꺾여 들어가 멈추거나 헛되이 터진다. 탱크 피해는 `0`이다.
- `[K]` 비콘을 320픽셀로 벌리면 스파이더 마인만 계속 비콘으로 끌려가고, 인페스티드 테란은 탱크 쪽으로 되돌아온다. 이어 표적의 비트 `0x02`를 끄면 마인은 여전히 끌려가지만 인페스티드 테란이 북쪽 탱크를 직격해 터뜨린다(`150 HP`).
- `[L]` 채프를 끄면 같은 자폭병들이 곧바로 탱크를 직격한다.

## 개념
```
 아군 표적 (채프 켜짐)                               미끼 좌표 (비콘 자리)
   Movement State   6           제자리에 세워 둔다          ▲
   Movement Flags   | 0x02 | 0x04 (제동)                    │ 추적자의 목적지를
   Target Pos X/Y   = 미끼 ─────────────────────────────────┘ 그대로 덮어쓴다
        ▲
        │ "제동 중인 표적이 멈출 자리"를 예측하려고 읽는다
 유도 자폭병의 요격 경로
   스파이더 마인            표적과 576픽셀 이하면 0x02를 보지 않고 예측
   리버 스캐럽 · 인페스티드  표적과 256픽셀 이하 + 0x02가 켜져 있을 때만 예측
```

### ① 제동 예측 — 자폭병은 표적이 멈출 자리로 간다
→ 개념 카드: [flingy](concepts/flingy.md), [현재 오더](concepts/current-order.md)

유도 자폭병의 요격 경로는 움직이다 제동 중인 표적을 쫓을 때, 표적이 멈출 자리를 미리 노리려고 공용 예측 이동 함수를 부른다. 이 함수는 표적의 [Movement Flags](reference.md#cunit-20)에 제동 비트 `0x04`가 켜져 있고, 표적의 [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)가 현재 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)와 다르면, 추적자의 목적지를 표적의 Target Pos 좌표로 곧바로 덮어쓴다.
- X와 Y 중 하나 이상만 현재 좌표와 다르면 된다. 둘 다 같으면 예측이 일어나지 않는다.
- 이 경로를 타는 곳은 스파이더 마인([Script (Spider Mine)](reference.md#dat-orders-20)), 리버가 쏜 스캐럽([Move&Attack (Scarab)](reference.md#dat-orders-65)), 인페스티드 테란([Attack Unit (Infested Terran)](reference.md#dat-orders-134))의 추적이다.
- 그래서 표적 쪽 Target Pos에 미끼 좌표를 적어 두면, 달려오던 자폭병이 표적 대신 그 미끼 좌표로 향한다.

### ② 거리 경계 — 마인은 576픽셀, 스캐럽·인페스티드는 256픽셀과 비트 `0x02`
세 추적자가 예측으로 들어가는 조건은 서로 다르다.
- 스파이더 마인은 표적과 576픽셀(18타일) 이하이면 비트 `0x02`를 보지 않고 무조건 예측으로 간다.
- 리버 스캐럽과 인페스티드 테란은 표적과 256픽셀(8타일) 이하이면서 [Movement Flags](reference.md#cunit-20)의 비트 `0x02`가 켜져 있을 때만 예측으로 간다.
- 미끼를 표적 256픽셀 안에 두면 자폭병이 미끼에 닿은 뒤에도 표적과 256픽셀 안에 머문다. 그래서 계속 미끼로 끌려가 본체로 돌아오지 못하고 허공에서 멈추거나, 불발하거나, 다시 땅에 묻힌다.
- 미끼를 8타일 밖으로 벌리면 스파이더 마인만 576픽셀 한도까지 계속 끌려가고, 스캐럽과 인페스티드 테란은 경계를 넘는 순간 표적 본체로 돌아온다. 비트 `0x02`만 꺼도 같은 갈림이 생긴다.

### ③ 표적 파킹과 해제 — 표적 쪽 칸 세 개만 쓴다
[Movement State](reference.md#cunit-97)를 `6`으로 두면 표적이 제자리에 서고, 채프 비트와 미끼 좌표가 그대로 유지된다. 적 유닛이나 전역 DAT는 한 바이트도 쓰지 않고, 매 프레임 다시 쓸 필요도 없다.
- 끌 때는 [Movement Flags](reference.md#cunit-20)에서 `0x06`을 지우고, Target Pos를 현재 좌표로 맞추고, Movement State를 `0`으로 되돌린다. 다음 프레임에 엔진이 일반 지상·공중 이동 상태로 다시 분류한다.

```eps
function enableBrakingChaff(u, decoyX, decoyY) {
    if (isDecoyCoordValid(u, decoyX, decoyY) == 0) return 0; // 미끼 != 현재 좌표
    wwrite(u + 0x10, decoyX);                            // Target Pos X
    wwrite(u + 0x12, decoyY);                            // Target Pos Y
    bwrite(u + 0x20, bread(u + 0x20) | FLAG_CHAFF_PAIR); // Movement Flags | 0x06
    bwrite(u + 0x97, MSTATE_PARKED);                     // Movement State 6
    return 1;
}

function disableBrakingChaff(u) {
    bwrite(u + 0x20, bread(u + 0x20) & MASK_CLEAR_CHAFF); // & 0xF9
    wwrite(u + 0x10, wread(u + 0x28));                   // Target Pos = 현재 좌표
    wwrite(u + 0x12, wread(u + 0x2A));
    bwrite(u + 0x97, MSTATE_RESET);                      // Movement State 0
    return 1;
}
```

### 한꺼번에 끄기
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

여러 표적의 채프를 한 번에 끌 때는 [First Unit Pointer](reference.md#eud-628430)부터 [Next Unit](reference.md#cunit-04)를 따라가며, [Main Order ID](reference.md#cunit-4d)가 0이 아니고 Movement State가 `6`인 유닛 중 원하는 [Player ID](reference.md#cunit-4c)의 것만 위와 같이 되돌린다.

## 주의 사항
- **세 종류를 모두 잡으려면 미끼를 표적 256픽셀 안에 두고 비트 `0x02`를 켜 둔다.** 스캐럽과 인페스티드 테란은 256픽셀을 벗어나거나 비트 `0x02`가 꺼지면 표적 본체를 직접 쫓는다. 576픽셀까지 되는 것은 스파이더 마인뿐이다.
- **스커지는 끌려가지 않는다.** 원판 스커지는 일반 공격 오더([Attack Unit (Normal)](reference.md#dat-orders-10))로 들이받아 이 예측 경로를 부르지 않는다.
- **채프가 켜진 동안 표적 자신의 시야는 0타일이 된다.** Movement State `6`의 부작용이다. 옵저버나 파일런 같은 다른 아군 시야원을 함께 두어야 주변이 어두워지지 않는다.
- **미끼를 적이 오는 방향의 정반대 일직선에 두지 않는다.** 자폭병이 미끼로 가다가 사이에 있는 표적을 스치며 터질 수 있다. 적이 오는 방향에서 비껴난 옆이나 앞쪽에 둔다.
- **끌 때는 세 칸을 한 번에 되돌린다.** 플래그·Target Pos·Movement State만 복원하고, 유닛 내부 연결 포인터나 스프라이트 내부 플래그는 건드리지 않는다.
