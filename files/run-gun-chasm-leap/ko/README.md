# 옆으로 미끄러지며 쏘고 벽을 건너는 드라군

## 영상 설명
- `[J]`: 드라군이 위를 본 채로 옆·대각선으로 오가며 미끄러지고, 위아래 두 줄에 선 마린·저글링을 차례로 쏜다. 쏘는 동안에도 화면 글씨의 속도 값이 줄지 않는다.
- `[K]`: 아래를 본 드라군이 파일런 세 개에 부딪혀 멈춘다(스캐너 표시). 다시 출발하면 파일런과 그 뒤의 우주 공허를 그대로 지나 건너편 평지에 내린다.
- 내린 뒤에는 깃발까지 평소 걸음으로 걸어간다.

## 개념
```
 ① 직선 활주       ── 이동 상태 9 + 속도 벡터를 한 번 써 두면 엔진이 매 프레임 그 방향으로 민다
        │              도착·감속·회전 분기를 막아 속도가 그대로 남는다
        ▼ 활주 중에
 ② 위치 사수 사격  ── 위치 사수 오더의 "멈춰"는 활주에 안 먹고, 사격 각도 128이 사방을 연다
        │
        ▼ 벽 앞에서
 ③ 충돌 비트 끄기  ── 상태 칸 비트 20을 끄면 건물·유닛·지형 검사를 건너뛰고 지나간다
        │
        ▼ 평지에 닿으면
 ④ 걷기로 되돌리기 ── 저장한 이동 값 네 칸과 비트 20을 되돌리고 보통 이동 명령을 준다
```

### ① 직선 활주 — 경로 없이 속도 벡터로 민다
→ 개념 카드: [flingy](concepts/flingy.md)

[Movement State](reference.md#cunit-97)가 `9`이고 [Movement Flags](reference.md#cunit-20)의 `0x04`가 켜져 있으면, 엔진 이동 처리는 경로를 만들지 않고 바로 속도 적분과 충돌 검사로 간다. 트리거가 좌표를 옮기지 않아도 엔진이 매 프레임 고정소수점 이동, 충돌 검사, 위치 색인, 시야 갱신을 해 준다.
- [Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)에 부호 있는 속도(1/256픽셀/프레임)를 쓴다. 이 두 값이 그대로 적분된다.
- [Flingy Movement Type](reference.md#cunit-27) `3`은 이동 제어 분기 `0`·`1`·`2`를 모두 건너뛰어 도착 감속과 속도 0 만들기를 막는다.
- [Flingy Turn Radius](reference.md#cunit-22) `1`은 회전폭이 `1 >> 1 = 0`이 되어 진행 방향을 고정하면서 0 나눗셈도 피한다.
- [Current Speed 1](reference.md#cunit-38) = [Move Speed](reference.md#cunit-3c) ≤ [Flingy Top Speed](reference.md#cunit-34), [Flingy Acceleration](reference.md#cunit-48) `0`, [Velocity Direction 1](reference.md#cunit-23) = [Current Direction 2](reference.md#cunit-4a)로 맞추면 엔진이 속도 벡터를 다시 계산해 덮지 않는다.
- [Target Pos X](reference.md#cunit-10)·[Y](reference.md#cunit-12)와 [Next Movement Waypoint X](reference.md#cunit-18)·[Y](reference.md#cunit-1a)에 먼 가짜 좌표 `(16, 16)`을 둔다. 도착해서 멈추거나 걷기 애니메이션으로 바뀌지 않는다. 유닛이 맵 왼쪽 위 128픽셀 안에 있으면 `(512, 512)`를 쓴다.

```eps
bwrite(u + 0x27, 3);        // Flingy Movement Type: 도착·감속 분기 건너뜀
bwrite(u + 0x22, 1);        // Flingy Turn Radius: 방향 고정, 0 나눗셈 방지
wwrite(u + 0x48, 0);        // Flingy Acceleration: 가감속 없음
dwwrite(u + 0x34, topCap);  // Flingy Top Speed: 속도 이상
wwrite(u + 0x10, dx); wwrite(u + 0x12, dy); // 먼 가짜 목표
wwrite(u + 0x18, dx); wwrite(u + 0x1A, dy); // 먼 가짜 경유지
bwrite(u + 0x23, 0); bwrite(u + 0x4A, 0);   // 두 속도 방향을 같게
dwwrite(u + 0x38, speed); dwwrite(u + 0x3C, speed);
dwwrite(u + 0x40, vx); dwwrite(u + 0x44, vy); // 2D 속도 벡터
bwrite(u + 0x20, (bread(u + 0x20) & 0x08) | 0x06);
bwrite(u + 0x97, 0x09);     // Movement State: 경로 없는 직선 활주
```

### ② 위치 사수 사격 — 미끄러지면서 사방으로 쏜다
→ 개념 카드: [현재 오더](concepts/current-order.md)

활주 중인 유닛의 [Main Order ID](reference.md#cunit-4d)에 [Hold Position (Normal)](reference.md#dat-orders-107)을 건다. [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)도 `0`으로 같이 써서 첫 단계부터 시작한다.
- 위치 사수 오더는 들어온 첫 틱에 이동을 멈추는 처리를 부른다. 그런데 이 처리는 [Movement Flags](reference.md#cunit-20)의 `0x04`를 먼저 보고 바로 돌아가서 활주가 끊기지 않는다.
- 이어지는 무기 각도 검사에서 [Weapons.dat - Attack Angle](reference.md#eud-656990)이 `128`이면 시선과 표적의 각도 차(`0~128`)가 언제나 통과해 이동을 멈추지 않고 공격 애니메이션이 나간다. 드라군 무기 `66`은 원판부터 `128`이고, 마린·골리앗·시즈 탱크처럼 원판이 `16`인 무기에서 `128`로 바꾼다.
- [Movement Flags](reference.md#cunit-20)의 `0x02`가 켜져 있고 `0x01`이 꺼져 있으면 시선이 표적 쪽으로 돌지 않는다. [Current Direction 1](reference.md#cunit-21)에 써 둔 시선(`0` 위, `128` 아래)을 유지한 채 쏜다.

```eps
function armRunGun(u, weaponId, lockFacing) {
    const orig = bread(WEP_ATK_ANGLE + weaponId);
    bwrite(WEP_ATK_ANGLE + weaponId, 128); // Weapons.dat Attack Angle: 사방 사격
    bwrite(u + 0x21, lockFacing);          // Current Direction 1: 시선 고정
    bwrite(u + 0x4E, 0);                   // Main Order State
    bwrite(u + 0x85, 0);                   // Order Queue Timer
    bwrite(u + 0x4D, 107);                 // Main Order ID: Hold Position
    return orig + 1;                       // 되돌릴 때 쓸 원래 값 + 1
}
```

### ③ 충돌 비트 끄기 — 지상 그대로 벽과 공허를 지난다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

엔진의 유닛·건물 충돌 검사와 지형·절벽·공허 보행 검사는 모두 맨 앞에서 [Status Flags](reference.md#cunit-dc)의 비트 20(`0x00100000`)을 본다.
- 비트 20이 켜져 있으면 바리케이드나 절벽 경계에서 충돌이 나고, [Current Speed 1](reference.md#cunit-38)부터 [Move Speed On Y-Axis](reference.md#cunit-44)까지가 그 틱에 `0`이 되어 멈춘다. 영상에서 처음 파일런에 부딪혀 서는 장면이다.
- 비트 20을 끄면 건물·유닛 충돌과 절벽·공허 보행 검사를 모두 건너뛰고 맵 바깥 경계만 본다. 공중 비트(`0x04`)는 그대로 `0`이라 공중 유닛으로 바뀌지 않고 지상 상태로 지나간다.

```eps
function launchChasmLeap(u, speed, vx, vy) {
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFEFFFFF); // Status Flags 비트 20 끄기
    return launchGlide(u, speed, vx, vy);
}
```

### ④ 걷기로 되돌리기 — 내린 자리에서 평소처럼 걷는다
활주 전에 [Flingy Movement Type](reference.md#cunit-27), [Flingy Turn Radius](reference.md#cunit-22), [Flingy Acceleration](reference.md#cunit-48), [Flingy Top Speed](reference.md#cunit-34) 네 칸을 저장해 둔다. 평지에 닿으면 다음을 한꺼번에 한다.
- 네 칸을 되돌린다. 저장한 회전 반경이 `0`이면 `1`로 바꿔 쓴다.
- 활주를 멈춘다: [Movement Flags](reference.md#cunit-20)와 네 속도 칸을 `0`으로, 이동 목표와 경유지를 현재 위치로 맞춘다.
- [Status Flags](reference.md#cunit-dc)의 비트 20을 다시 켜고 비트 27(`0x08000000`, 위치 사수 표시)을 끈다. [Movement State](reference.md#cunit-97)는 `11`로 둔다.
- 그 뒤 보통 이동 명령을 주면 잔상이나 끼임 없이 걷기로 돌아간다.

## 주의 사항
- **사격 각도는 전역 무기 표다.** 원판이 `16`인 무기(마린·골리앗·시즈 탱크 등)의 [Weapons.dat - Attack Angle](reference.md#eud-656990)을 바꾸면 그 무기를 쓰는 모든 플레이어에게 한꺼번에 적용된다. 달리며 쏘기가 끝나면 원래 값으로 되돌린다.
- **움직이는 유닛의 회전 반경을 `0`으로 두지 않는다.** 가까이서 돌 때 감속 계산에서 0으로 나누어 게임이 꺼진다. 늘 `1` 이상을 쓴다.
- **[Pathing Pointer](reference.md#cunit-100)는 읽지도 쓰지도 않는다.** EUD로 건드릴 수 없는 칸이다. 활주 판단은 [Movement State](reference.md#cunit-97), [Current Speed 1](reference.md#cunit-38), [Movement Flags](reference.md#cunit-20)만으로 한다.
- **비트 20은 걸을 수 있는 평지 위에서만 되돌린다.** 건물·유닛·절벽·공허를 모두 지나가므로, 장애물 안에서 되돌리면 그 안에 끼인다.
- **벽에 부딪혀 멈춘 뒤 다시 미끄러뜨릴 때는 활주 칸을 전부 다시 쓴다.** 멈출 때 엔진이 이동 목표와 [Movement Flags](reference.md#cunit-20)의 `0x04`를 지운다.
