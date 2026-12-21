# 공중에 떠 보이는 지상 유닛

## 영상 설명
왼쪽은 원판 질럿·울트라리스크(그림자 0픽셀)와 벌처(7픽셀), 오른쪽은 질럿·하이 템플러·울트라리스크·벌처·마린 5기다.

- `[L]`: 오른쪽 5기의 그림자가 42픽셀 아래로 내려가 공중에 뜬 것처럼 보인다. 그대로 오른쪽 적 파일런까지 걸어가 싸우고 대형으로 돌아와도 42픽셀이 유지된다.
- `[K]`: 5기 모두 왼쪽 원판 벌처와 같은 7픽셀 저공 높이가 된다. `[J]`: 벌처까지 5기 모두 그림자가 발밑(0픽셀)에 붙는다.
- 다시 `[L]`을 누르면 42픽셀 부양으로 돌아가 다시 돌격한다.

## 개념
```
 ① 제자리 멈춤 ── 움직이던 유닛을 제자리에 세우고 도착 좌표를 지금 위치로 맞춘다
        │
        ├─▶ ② 42픽셀: 이륙 오더 상태 3 직행 ── 이륙·애니메이션은 건너뛰고 그림자 세로 위치만 42로 쓴다
        ├─▶ ③ 7픽셀:  드론 변태 오더        ── 목표가 안 맞으면 정리 단계가 그림자를 7로 쓴다
        └─▶ ④ 0픽셀:  변태 시작 → 착지 상태 2 → 예약 가로채기
                       착지가 그림자를 0으로 내리고, 뒤따르는 7 덮어쓰기는 트리거가 막는다
```

### ① 제자리 멈춤 — 이동 중에도 오더가 제자리에서 끝나게
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

이륙·착지 오더는 도착해야 다음 단계로 가므로 먼저 유닛을 그 자리에 세운다.
- [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18), [Next Target Waypoint X](reference.md#cunit-1c)에 [Position X](reference.md#cunit-28)의 현재 좌표를 쓰고, [Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c)·[Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)를 0으로 둔다.
- [Movement Flags](reference.md#cunit-20)의 감속 비트(`0x04`)만 끄고 이동 중 비트는 남겨 보행 정지 동작을 유도한다. [Status Flags](reference.md#cunit-dc)에서는 이동 실패 관련 비트(`0x40000`, `0x80000`)를 끈다.
- [Movement State](reference.md#cunit-97)에 `9`(정지로 넘어가는 단계)를 쓴다. 이미 고정 상태(`2`)인 유닛은 그대로 둔다. 움직이던 유닛에 `2`를 쓰면 영원히 굳어 버리지만, `9`면 다시 명령할 때 경로 풀이 새지 않고 바로 걷는다.

### ② 42픽셀 — 이륙 오더의 마지막 단계만 빌린다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Main Order State](reference.md#cunit-4e) `3`, [Order Signal](reference.md#cunit-4f)에 `0x10`(완료 신호), [Order Queue Timer](reference.md#cunit-85) `0`을 쓰고 [Main Order ID](reference.md#cunit-4d)에 `74`([Is Lifting Off](reference.md#dat-orders-74))를 쓴다.
- 상태 3으로 바로 들어가면 상승 이동, 이륙 애니메이션, 감속 단계를 모두 건너뛴다.
- 처리는 건물이 아닌 유닛의 최고 속도를 원판 값으로 되돌린 뒤, 일꾼이 아니면 꼬리 그림자(그리기 방식 `10`)의 세로 위치를 `42`로, 일꾼이면 `7`로 쓰고 기본 대기 오더로 돌아간다.
- 공중 플래그, 충돌 상자, 스프라이트 고도, 좌표는 전혀 건드리지 않는다. 지상 판정은 그대로인 채 SD·HD 모두에서 그 프레임에 바로 떠 보인다.

```eps
function setShadow42(u) {
    if (canControlShadow(u) == 0) return 0;
    prepareStaticStop(u);                     // ① 제자리 멈춤
    bwrite(u + 0x4E, 3);                      // Main Order State: 상태 3 직행
    bwrite(u + 0x4F, bread(u + 0x4F) | 0x10); // Order Signal: 완료 신호
    bwrite(u + 0x85, 0);                      // Order Queue Timer: 다음 프레임 실행
    bwrite(u + 0x4D, 74);                     // Main Order ID: Is Lifting Off
    return 1;
}
```

### ③ 7픽셀 — 드론 변태 오더의 정리 단계
[Order Target X](reference.md#cunit-58)의 아래 2바이트에 `0xFFFF`를 쓰고 오더를 `26`([Drone Mutate](reference.md#dat-orders-26))으로 바꾼다.
- 목표 X가 `-1`로 읽혀 지금 좌표와 절대 맞지 않으므로 배치 검사를 건너뛰고 정리 단계로 간다. 정리 단계는 그림자를 `7`로 맞추고 [Reset Collision (2 Units)](reference.md#dat-orders-150)을 거쳐 원래 대기로 돌아간다.

### ④ 0픽셀 — 착지 오더를 빌리고 뒤따르는 7을 가로챈다
그림자를 0으로 내리는 건물 착지 오더 [Land (Building)](reference.md#dat-orders-71)는 지상 전투 유닛에 쓰면 착지 건물 표시를 강제로 켠다. 배치 크기 32픽셀 이상인 벌처·울트라리스크·드라군·탱크·골리앗·리버 자리에 건물 타일 점유가 영구히 남고, 여러 기 선택이 풀리며, 발밑의 잠복 유닛이 깔려 죽는다. 그래서 2틱 연쇄를 쓴다.
- **첫 틱**: ①로 세운 뒤 Order Target을 현재 좌표로, 큐 타이머 `0`, 오더 `25`([Drone Start Mutate](reference.md#dat-orders-25))를 쓴다. 이 오더는 [Land (Drone)](reference.md#dat-orders-70)으로 넘어가면서 예약 큐에 Drone Mutate를 함께 건다.
- **착지 오더가 보이면**: 다시 세우고 Order Target을 현재 좌표로, [Status Flags](reference.md#cunit-dc)의 `0x00800000`을 끈 뒤 상태 `2`, 큐 타이머 `0`을 쓴다. 착지 상태 2는 꼬리 그림자를 `0`으로 내린 직후 예약된 Drone Mutate를 보고 `7` 덮어쓰기를 건너뛴 채 그 오더를 꺼내고 끝난다.
- **꺼내진 Drone Mutate가 보이면**: 다음 틱에 실행되기 전에 같은 프레임 트리거가 오더를 [Units.dat - Idle Order](reference.md#eud-664898)로 바꿔 0픽셀을 확정한다. 이때 `0x00800000`이 켜져 있으면 착지 오더가 AI 유닛이라 다시 켠 것이므로, 비트를 끄고 [Script (Computer)](reference.md#dat-orders-156)로 돌려보낸다. [AI Data](reference.md#cunit-134)를 직접 읽으면 트리거 실행이 게임 끝까지 멈추기 때문에 이 비트로 대신 판별한다.
- ③의 `0xFFFF`가 든 Drone Mutate와는 Order Target X 값으로 구분해, 착지 직후 꺼내진 것만 가로챈다.

```eps
if (ord == 70) {                                      // stepShadow0: 매 프레임, 착지 오더가 보이면
    prepareStaticStop(u);
    dwwrite(u + 0x58, dwread(u + 0x28));              // Order Target = 현재 좌표
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFF7FFFFF); // 0x00800000 끄기
    bwrite(u + 0x4E, 2);                              // 착지 상태 2
    bwrite(u + 0x85, 0);
} else if (ord == 26 && wread(u + 0x58) != 0xFFFF) {  // 착지 직후 꺼내진 Drone Mutate
    var retOrd = bread(0x664898 + uid);               // 전역 Units.dat - Idle Order 표의 이 종류 칸
    if ((dwread(u + 0xDC) & 0x00800000) != 0) {       // AI 유닛이면
        dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFF7FFFFF);
        retOrd = 156;                                 // Script (Computer)
    }
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4D, retOrd);                         // 실행 전에 바꿔 0픽셀 확정
}
```

## 주의 사항
- **일꾼은 42픽셀로 띄울 수 없다.** 이륙 오더 처리가 [Units.dat - Advanced Flags](reference.md#eud-664080)의 일꾼 비트(`0x08`)를 가진 SCV·드론·프로브에는 42 대신 7을 쓴다. 아콘·다크 아콘·다크 템플러·라바·스캐럽·포탑 보조 유닛은 꼬리 그림자가 없어 걸어도 꺼지지는 않지만 보이는 변화가 없다.
- **0픽셀은 하이퍼 트리거에서 매 프레임 살펴야 한다.** 꺼내진 Drone Mutate를 다음 프레임 전에 가로채야 하므로 [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)를 0으로 두고 매 프레임 확인한다. 하이퍼 트리거가 없으면 꺼지지는 않지만 Drone Mutate가 실행되어 7픽셀로 끝난다.
- **바꾼 그림자는 스프라이트를 새로 만들 때만 돌아간다.** 보행·공격·스킬·피격·은폐와 해제 중에는 계속 유지되고, 잠복·잠복 해제, 시즈 모드 전환, [Unit Morph](reference.md#dat-orders-42) 변신 때 원판 값으로 돌아간다.
- **42픽셀을 걸면 최고 속도가 원판 값으로 돌아간다.** 이속 업그레이드·스팀팩·인스네어는 반영되지만, [Flingy Top Speed](reference.md#cunit-34)를 직접 바꿔 둔 유닛은 호출 뒤 다시 적용한다.
- **걸면 안 되는 상태를 거른다.** 공격 모션을 끊을 수 없는 상태([Status Flags](reference.md#cunit-dc) `0x3000`), 오더 `25`·`26`·`70`·`74`·`150` 진행 중, 잠복·탑승 중, [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 켜진 유닛은 빼야 한다([상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)). 전역 표는 하나도 바꾸지 않으므로 다른 유닛이나 다른 플레이어에는 영향이 없다.
