# 벽에 튕기거나 부딪혀 기절하는 드라군

## 영상 설명
- `[J]`: 파일런으로 막은 네모난 경기장 안에서 드라군이 대각선으로 미끄러지며 네 벽에 핀볼처럼 튕긴다. 부딪힐 때마다 스캐너 불빛이 번쩍이고, 속도는 줄지 않는다.
- `[K]` 위쪽: 오른쪽으로 미끄러진 드라군이 파일런 벽에 부딪혀 실드와 체력이 깎이고 잠깐 락다운으로 멈춘다. 풀린 뒤에는 깃발까지 평소처럼 걸어간다.
- `[K]` 아래쪽: 다른 드라군은 두 벽 사이를 몇 번 왕복하며 튕기다가 활주를 멈추고 깃발까지 걸어간다.

## 개념
```
 ① 직선 활주   ── 그 유닛의 이동 칸만 한 번 써 두면 엔진이 매 프레임 속도 벡터대로 민다
        │          이동·충돌·위치 색인·시야 갱신을 엔진이 다 한다
        ▼ 벽에 닿으면
 ② 충돌 신호   ── 그 프레임에 Current Speed 1이 정확히 0이 되고 목적지·이동 플래그도 지워진다
        │
        ├─▶ ③ 탄성 반사 ── 어느 벽인지 골라 축 부호를 뒤집고 활주 칸 전체를 다시 쓴다
        └─▶ ④ 벽꿍      ── 이동 값을 되돌리고 피해와 락다운 기절을 준다, 풀리면 보통 걸음
```

### ① 직선 활주 — 유닛 칸만으로 엔진이 민다
→ 개념 카드: [flingy](concepts/flingy.md) · [현재 오더](concepts/current-order.md)

발사할 때 한 번만 쓰면 트리거가 매 프레임 좌표를 옮기지 않아도 엔진이 고정소수점 2D 이동, 건물·지형 충돌 검사, 위치 색인, 시야 갱신을 해 준다. 전역 표는 쓰지 않으므로 같은 종류의 다른 유닛은 그대로다.
- [Movement State](reference.md#cunit-97) `9`와 [Movement Flags](reference.md#cunit-20)의 `0x04`: 이동 단계가 도착 판정, 선회, 경로 할당을 모두 건너뛰고 시험 적분과 충돌 검사로 바로 간다.
- [Main Order ID](reference.md#cunit-4d)는 [Hold Position (Normal)](reference.md#dat-orders-107)으로 둔다. 이 오더가 첫 틱에 부르는 정지 처리도 `0x04`를 보고 바로 돌아가서 활주가 끊기지 않는다. 오더를 바꿀 때는 [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 같이 쓴다.
- [Flingy Movement Type](reference.md#cunit-27) `3`: 이동 제어는 `0`·`1`·`2`만 갈라 처리하므로, `3`이면 도착 감속과 걷기 스크립트의 속도 0 만들기가 모두 빠진다.
- [Flingy Turn Radius](reference.md#cunit-22) `1`: 내부 시프트(`1 >> 1 = 0`)로 진행 각도가 고정된다. [Velocity Direction 1](reference.md#cunit-23) = [Current Direction 2](reference.md#cunit-4a)면 삼각함수 표가 [Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)를 덮지 않는다.
- [Current Speed 1](reference.md#cunit-38) = [Move Speed](reference.md#cunit-3c) ≤ [Flingy Top Speed](reference.md#cunit-34), [Flingy Acceleration](reference.md#cunit-48) `0`이면 써 둔 `(vx, vy)`(1/256픽셀/프레임)가 그대로 매 프레임 적분된다.
- [Target Pos X](reference.md#cunit-10)·[Y](reference.md#cunit-12)와 [Next Movement Waypoint X](reference.md#cunit-18)·[Y](reference.md#cunit-1a)에는 활동 구역과 안 겹치는 맵 안쪽 가짜 좌표 `(16, 16)`을 둔다.

```eps
bwrite(u + 0x27, 3);        // Flingy Movement Type: 도착·감속 분기 건너뜀
bwrite(u + 0x22, 1);        // Flingy Turn Radius: 방향 고정
wwrite(u + 0x48, 0);        // Flingy Acceleration
dwwrite(u + 0x34, topSpd);  // Flingy Top Speed: max(speed, 0x2000)
wwrite(u + 0x10, 16); wwrite(u + 0x12, 16); // 가짜 목적지
wwrite(u + 0x18, 16); wwrite(u + 0x1A, 16); // 가짜 경유지
bwrite(u + 0x23, 0); bwrite(u + 0x4A, 0);   // 두 방향 값을 같게
dwwrite(u + 0x38, speed); dwwrite(u + 0x3C, speed);
dwwrite(u + 0x40, vx); dwwrite(u + 0x44, vy); // 2D 속도 벡터
bwrite(u + 0x20, (bread(u + 0x20) & 0x08) | 0x06);
bwrite(u + 0x97, 0x09);     // Movement State: 직행 적분
```

### ② 충돌 신호 — 부딪힌 프레임에 속도가 0이 된다
부딪히지 않으면 엔진은 시험 좌표를 확정하고 위치 색인과 타일 시야를 갱신한다. 건물이나 지형에 부딪히면 시험 좌표를 취소하고 다음을 한꺼번에 한다.
- [Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c), 두 축 속도를 `0`으로 지운다.
- 목적지([Target Pos X](reference.md#cunit-10)부터 [Next Movement Waypoint Y](reference.md#cunit-1a)까지)를 현재 좌표로 되돌린다.
- [Movement Flags](reference.md#cunit-20)의 `0x04`를 끈다.

트리거는 매 프레임 [Current Speed 1](reference.md#cunit-38)이 `0`인지만 보면 충돌한 틱을 정확히 잡는다.

### ③ 탄성 반사 — 활주 칸 전체를 다시 쓴다
충돌한 틱에 유닛 위치와 경기장 네 변의 거리를 비교해 어느 벽에 부딪혔는지 고른다. 진행 방향 쪽 두 거리가 서로 12픽셀 안으로 비슷하고 둘 다 28픽셀 이하면 모서리로 보고 두 축을 같이 뒤집는다. 아니면 가까운 쪽 축 하나만 뒤집는다.
- 뒤집은 속도로 다시 발사할 때는 속도 칸만이 아니라 목적지·경유지와 [Movement Flags](reference.md#cunit-20)까지 발사 칸 전체를 다시 쓴다. 충돌 때 엔진이 목적지와 `0x04`를 지웠기 때문에, 속도만 쓰면 다음 프레임에 바로 멈춘다.
- 같은 방법으로 두 벽 사이를 왕복시키다가 원하는 때 ④의 되돌리기만 하면 그 자리에서 걷기로 돌아간다.

### ④ 벽꿍 — 피해와 락다운 기절을 준다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

튕기는 대신 다음을 차례로 한다.
- 발사 전에 저장해 둔 네 칸([Flingy Movement Type](reference.md#cunit-27), [Flingy Turn Radius](reference.md#cunit-22), [Flingy Acceleration](reference.md#cunit-48), [Flingy Top Speed](reference.md#cunit-34))을 되돌린다. 저장한 회전 반경이 `0`이면 `1`로 쓴다.
- 활주를 멈추고([Movement Flags](reference.md#cunit-20)와 네 속도 칸 `0`, 목적지·경유지는 현재 위치) [Movement State](reference.md#cunit-97)를 `11`로 둔다.
- [Shield Points](reference.md#cunit-60)와 [HP](reference.md#cunit-08)를 깎는다. 체력은 1 아래로 내리지 않는다.
- [Lockdown Timer](reference.md#cunit-117)에 기절 시간을 1바이트로 쓴다. 이 값은 8프레임마다 1씩 줄고, 0이 되면 유닛이 기본 오더로 돌아온다. 그 뒤 보통 이동 명령을 주면 평소처럼 걷는다.

```eps
function applyWallSlam(u, origMoveType, origTurn, origAccel, origTopSpd, shieldDmg, hpDmg, stunTicks) {
    restoreNormal(u, origMoveType, origTurn, origAccel, origTopSpd); // 이동 값 4칸 + 상태 11
    const curS = dwread(u + 0x60);                                   // Shield Points
    if (curS > shieldDmg * 256) dwwrite(u + 0x60, curS - shieldDmg * 256);
    else dwwrite(u + 0x60, 0);
    const curH = dwread(u + 0x08);                                   // HP: 1 밑으로 안 내림
    if (curH > hpDmg * 256 + 256) dwwrite(u + 0x08, curH - hpDmg * 256);
    else dwwrite(u + 0x08, 256);
    bwrite(u + 0x117, stunTicks);                                    // Lockdown Timer
    return 1;
}
```

## 주의 사항
- **충돌 뒤에는 발사 칸을 전부 다시 쓴다.** 엔진이 목적지를 현재 위치로 되돌리고 [Movement Flags](reference.md#cunit-20)의 `0x04`를 끄므로, 속도 칸만 다시 쓰면 다음 프레임에 멈춘다.
- **회전 반경 `0`은 쓰지 않는다.** 가까이서 돌 때 감속 식에서 0으로 나누어 게임이 꺼진다. 늘 `1` 이상이다.
- **최고 속도는 발사 속도 이상으로 둔다.** [Flingy Top Speed](reference.md#cunit-34)가 발사 속도보다 작으면 엔진이 속도를 깎으면서 두 축 속도를 덮어쓴다.
- **[Pathing Pointer](reference.md#cunit-100)는 읽지도 쓰지도 않는다.** EUD가 거부하는 칸이라 조건으로 한 번 읽기만 해도 초반 프레임에 게임이 멈춘다. 활주와 충돌 판정은 [Movement State](reference.md#cunit-97), [Current Speed 1](reference.md#cunit-38), [Movement Flags](reference.md#cunit-20)만으로 한다.
- **가짜 목적지는 맵 안, 활동 구역 밖에 둔다.** 유닛이 그 근처로 가면 도착으로 판정되어 멈출 수 있다.
