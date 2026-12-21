# 전투 중 사라졌다 다시 나오는 유닛

## 영상 설명
- 적 드라군·마린에게 맞고 있던 시즈 탱크(포탑 포함), 피닉스, 질럿 2기가 한꺼번에 사라진다. 적의 사격이 끊기고, 숨은 동안 탱크와 피닉스의 HP는 그대로다. 잠시 뒤 탱크·피닉스·질럿이 제자리에 다시 나타난다.
- 피닉스와 질럿 분대가 다시 사라졌다가 오른쪽 전장의 셔틀 옆으로 나와 바로 싸운다.
- 이어서 오른쪽에서 사라진 분대가 왼쪽 셔틀 옆으로 돌아온다. 시연 맵의 진입용 가스 건물, 셔틀 2기, 화면 밖 넥서스는 무적이다.

## 개념
```
 ① 진입        ── Order Target Unit = 아군 완성 가스 건물(맵 구석 앵커) · Enter/Exit Gas Mine
        │          일꾼인지, 거리가 얼마인지는 보지 않는다
        ▼
 ② 숨기        ── 본체와 포탑을 위치 색인과 그림에서 뺀다 → 충돌·시야·표적이 끊긴다
        │          Main Order State 5 · Main Order Timer 37
        ▼ 37프레임이 지나기 전에 한 번
 ③ 출구 바꾸기 ── Order Target Unit = 0       → 제자리 주변 빈 타일로
        │          Order Target Unit = 셔틀 등 → 그 유닛 쪽 빈 타일로
        ▼ 타이머가 0이 되면
    다시 나온다 (나올 때는 가스 건물을 다시 보지 않는다)
```

### ① 진입 — 아무 전투 유닛이나 가스 건물로 보낸다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Enter/Exit Gas Mine](reference.md#dat-orders-83)의 진입 처리는 [Order Target Unit](reference.md#cunit-5c)이 완성된 아군 가스 건물인지만 본다. 들어가는 유닛이 일꾼인지, 가스 건물이 얼마나 먼지는 묻지 않는다.
- 맵 구석에 아군 가스 건물(어시밀레이터·리파이너리·익스트랙터 중 하나)을 하나 두고 [Status Flags](reference.md#cunit-dc)에 `0x04000001`(무적 + 완성)을 켜서 앵커로 쓴다.
- 숨길 유닛의 Order Target Unit에 앵커를 넣고, [Main Order State](reference.md#cunit-4e) `0`, [Order Queue Timer](reference.md#cunit-85) `0`을 쓴 뒤 [Main Order ID](reference.md#cunit-4d)를 `83`으로 쓴다. 큐 대기 타이머를 비워 두면 9프레임을 기다리지 않고 다음 틱에 바로 들어간다.

```eps
// 완성된 아군 가스 건물 앵커로 숨기를 시작한다
function startPhaseDive(u, gasAnchor) {
    dwwrite(u + 0x5C, gasAnchor); // Order Target Unit: 진입용 가스 건물
    bwrite(u + 0x4E, 0);          // Main Order State
    bwrite(u + 0x85, 0);          // Order Queue Timer: 다음 틱에 바로
    bwrite(u + 0x4D, 83);         // Enter/Exit Gas Mine
}
```

### ② 숨기 — 충돌·시야·표적에서 통째로 빠진다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

조건을 통과하면 엔진의 숨기기 처리가 본체와 [Sub Unit](reference.md#cunit-70)의 포탑을 위치 색인과 그림에서 함께 뺀다. 그래서 그 유닛을 노리던 공격과 어그로가 바로 끊기고, 다른 유닛과 부딪히지도 않으며 피해를 받지 않는다.
- 숨기가 끝나면 엔진이 Main Order State를 `5`로, [Main Order Timer](reference.md#cunit-54)를 `37`(약 1.5초)로 쓰고, Status Flags의 `0x800000`을 켠다. 이 비트는 다시 나올 때 엔진이 끈다.
- Main Order Timer는 1바이트라 한 번에 줄 수 있는 숨는 시간은 `255`프레임(약 10.6초)까지다. 더 길게 숨기려면 0이 되기 전에 다시 채운다.

### ③ 출구 바꾸기 — 제자리로, 또는 먼 아군 옆으로
나올 때는 가스 건물 검사를 다시 하지 않고 Order Target Unit만 본다. 숨기가 끝난 직후 한 번, 이 칸을 앵커가 아닌 값으로 바꾼다.
- `0`이면 자원 채취 처리를 건너뛰고, 자기 지금 좌표 둘레를 나선으로 훑어 부딪히지 않는 타일에 나온다.
- 셔틀처럼 자원과 상관없는 유닛을 가리키면 역시 자원 채취 처리를 건너뛰고, 그 출구 유닛과 아군 본진 쪽의 안전한 타일로 내보낸다. 이렇게 먼 곳으로 옮기는 원격 출구가 된다.
- 바꿀 때 Main Order Timer에 숨을 시간을 같이 쓴다. 숨은 동안 앵커 가스 건물이 부서져도 나올 때 그 건물을 다시 보지 않으므로, 제자리 출구의 탱크와 포탑은 그대로 돌아온다.

```eps
// 매 프레임: 숨기가 끝난 직후 한 번만 출구와 숨는 시간을 바꾼다
if (bread(u + 0x4D) == 83 && bread(u + 0x4E) == 5 && dwread(u + 0x5C) == gasAnchor) {
    dwwrite(u + 0x5C, exitAnchorOrZero); // 0 = 제자리, 셔틀 등 = 원격 출구
    bwrite(u + 0x54, holdTicks);         // 최대 255프레임
}
```

## 주의 사항
- **나오기 전에 출구를 반드시 바꾼다.** 나올 때 Order Target Unit이 아직 가스 건물이면, 가스 주머니 덧그림을 붙이는 처리가 일꾼이 아닌 유닛의 빈 덧그림 표를 읽어 게임이 꺼진다. 기본 타이머 37프레임이 끝나기 전에 매 프레임 살펴 바꾼다. 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)와 함께 쓴다.
- **원격 출구는 충돌 폭 32픽셀 이하 유닛만 쓴다.** 출구 자리를 1타일 기준으로 검사하므로 질럿·피닉스 같은 유닛에서만 안정적으로 나온다. 시즈 탱크(33×33) 같은 큰 유닛은 `0`을 쓰는 제자리 출구만 쓴다.
- **원격 출구에는 아군 본진 건물이 필요하다.** 맵에 아군 넥서스·커맨드 센터·해처리가 한 채 이상 있어야 출구 유닛 좌표를 쓴다.
- **앵커 가스 건물은 아군 소유의 완성 건물이어야 한다.** 무적으로 두어 진입 전에 부서지지 않게 한다.
