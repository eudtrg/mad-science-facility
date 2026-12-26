# 엔진 길찾기로 뽑은 우회 경유점

## 영상 설명
가운데 보급고 벽을 사이에 두고 왼쪽 출발점(테란 비콘)과 오른쪽 도착점(프로토스 비콘)이 있다. 뽑은 경유점 자리에는 표시용 스커지가 놓인다.

- `[J]`: 벽의 남쪽 틈이 열린 상태에서 경유점 표시가 남쪽으로 돌아가는 길을 따라 놓이고, 마린이 그 자리를 차례로 지나 도착한다. 지나간 표시는 색이 바뀐다.
- `[K]`: 남쪽 틈을 막고 북쪽을 열면 표시가 북쪽 우회로로 다시 놓이고, 마린이 그 길로 끝까지 간다.

## 개념
```
 T    ① 질의 걸기     ── 도우미를 출발점에 MoveUnit으로 놓고 목표 좌표로 이동 오더를 건다
         │
 T+1     ▼ 오더 단계   ── 이동 목표가 목표 좌표로 바뀌고 기존 경로가 무효가 된다
 T+2     ▼ 이동 단계   ── 엔진 A*가 첫 우회 경유점을 기록한다
         │
 T+3  ② 경유점 읽기   ── 다음 경유점 칸을 읽어 목록에 붙이고, 그 자리에서 ①을 다시 건다
         │
         ▼ 반복
      ③ 끝내기        ── 도착·도달 불가·제자리·재방문·홉 상한에서 멈추고 도우미를 치운다
```

### ① 질의 걸기 — 도우미에게 이동 오더를 건다
→ 개념 카드: [현재 오더](concepts/current-order.md)
도우미는 중립(P12) 테란 민간인이다. 엔진 길찾기는 도우미 자신의 충돌 상자로 지나갈 수 있는지를 계산하는데, 민간인(17×20)은 마린과 크기가 같아서 보병 기준 우회 경로가 그대로 나온다.
- `T` 프레임 트리거에서 `MoveUnit`으로 도우미를 현재 출발점에 놓는다.
- [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 목표 좌표, [Order Target Unit](reference.md#cunit-5c)에 `0`을 써서 유닛 추적이 아닌 좌표 이동으로 가게 한다.
- [Order Signal](reference.md#cunit-4f) `0`, [Main Order State](reference.md#cunit-4e) `0`, [Main Order ID](reference.md#cunit-4d) `6`([Ignore (Normal)](reference.md#dat-orders-6), 원판 이동 오더)을 쓴다. [Order Queue Timer](reference.md#cunit-85)를 `0`으로 두면 기본 오더 주기를 기다리지 않고 다음 틱에 바로 실행된다.

```eps
// 도우미를 (cx, cy)에 놓고 목표 좌표로 이동 오더를 건다
function issueStep(loc, cx, cy) {
    setLocBox(loc, cx, cy, 4);
    MoveUnit(1, UID_CIVILIAN, P12, $L("Anywhere"), loc);
    placedX = wread(helperU + 0x28);                  // Position X: 실제로 놓인 자리
    placedY = wread(helperU + 0x2A);                  // Position Y
    dwwrite(helperU + 0x58, goalX + goalY * 65536);   // Order Target X·Y
    dwwrite(helperU + 0x5C, 0);                       // Order Target Unit
    bwrite(helperU + 0x4F, 0);                        // Order Signal
    bwrite(helperU + 0x4E, 0);                        // Main Order State
    bwrite(helperU + 0x4D, 6);                        // Main Order ID: 이동
    bwrite(helperU + 0x85, 0);                        // Order Queue Timer
}
```

### ② 경유점 읽기 — 3프레임마다 한 구간씩
한 프레임은 이동 단계, 오더 단계, 트리거 단계 순으로 돈다.
- `T+1` 오더 단계: 이동 목표([Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12))가 목표 좌표로 바뀌고 기존 경로가 무효가 된다.
- `T+2` 이동 단계: 지역 그래프 A*와 건물·지형 세부 회피 계산이 돌아, 첫 우회 경유점이 [Next Movement Waypoint X](reference.md#cunit-18)·[Next Movement Waypoint Y](reference.md#cunit-1a)에 적힌다.
- `T+3` 트리거에서 읽으면 상태 전이 여유까지 포함해 첫 경유점을 안정적으로 얻는다. 읽은 점을 목록에 붙이고, 그 점을 새 출발점으로 ①을 다시 건다.

엔진의 이동 목표 설정은 현재 이동 목표가 새 목표와 이미 같으면 경로 무효화를 건너뛴다. `MoveUnit`은 유닛 위치와 공간 색인을 고치면서 이동 목표를 새 출발점으로 되돌려 놓으므로, 같은 목표 좌표를 다시 걸어도 매번 새 구간 A*가 돈다. 전역 표는 하나도 고치지 않으므로, 게임 도중 건물이 지어지거나 부서져 통로가 바뀌면 다음 질의부터 바로 바뀐 길이 나온다.

### ③ 끝내기 — 막힌 목표와 무한 반복을 거른다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
이동 오더를 건 직후 엔진은 다음 경유점 칸에 목표 좌표를 먼저 채워 둔다. 길을 아예 못 만들면 이 칸을 덮어쓰지 않고 [Movement State](reference.md#cunit-97)를 실패 대기(`0x0F`, `0x10`)로 넘긴다. 갈 수 있는 데까지만 길을 만든 때에는 다음 경유점에 그 길의 첫 꺾이는 자리가 적히고 [Status Flags](reference.md#cunit-dc) 비트 19(도달 불가, `0x00080000`)가 켜진다. 남은 목표 좌표를 한 번에 직진 도착한 것으로 잘못 읽지 않도록 아래를 함께 본다.
- 이동 상태가 `0x0F`·`0x10`이거나 경유점이 `(0, 0)`이면 도달 불가로 끝낸다.
- 도달 불가 비트가 켜졌고 경유점이 목표에서 16픽셀보다 멀면 도달 불가로 끝낸다.
- 경유점이 현재 출발점이나 실제로 놓인 자리([Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a))에서 4픽셀 안이면 제자리 정체다. 목표 16픽셀 안이면 도착, 아니면 도달 불가로 끝낸다.
- 이미 모은 경유점을 다시 만나면 루프로 보고 끝낸다. 홉 수 상한(최대 16)에 닿아도 끝낸다.
- 경유점이 목표 16픽셀 안에 들어오면 도착이다. 어느 경우든 끝나면 도우미를 대기 자리로 옮기고 [Guard (Player)](reference.md#dat-orders-3) 오더로 돌린다.

## 주의 사항
- **경유점 하나에 3프레임이 걸린다.** 경유점 6~9개를 뽑는 데 약 18~27프레임(약 0.8~1.1초)이 든다.
- **도우미가 잠시 경유 자리에 놓인다.** 그 자리에 다른 지상 유닛이 서 있으면 `MoveUnit`이 도우미를 옆 칸으로 밀어낼 수 있다. 그래서 실제로 놓인 좌표를 함께 기록해 정체 여부를 대조한다.
- **얻는 길은 도우미 충돌 상자 기준이다.** 민간인은 마린과 크기가 같아 보병 기준 길이 나온다.
- **도우미는 활성 슬롯으로 만든 뒤 중립으로 넘긴다.** 중립으로 바로 만들면 생성이 빠질 수 있으니 `P1` 같은 활성 슬롯으로 `CreateUnit`한 뒤 `GiveUnits`로 `P12`에 넘기고, [Status Flags](reference.md#cunit-dc) 비트 26(무적, `0x04000000`)을 켠다.
- **지상 경로 풀은 맵 전체가 같이 쓴다.** 엔진의 지상 경로 개체 풀은 맵 전체에서 1,023칸을 나눠 쓰므로, 질의가 끝난 도우미는 대기 자리로 돌려 경로 점유를 정리한다. 전역 표는 고치지 않고 공유 `MoveUnit`과 유닛 오더·경로만 쓰므로, 모든 플레이어가 같은 프레임에 실행하면 동기가 유지된다.
