# 길게 미끄러지거나 앞을 본 채 후진하는 벌처

## 영상 설명
아래 줄은 현재 막과, 멈춤 명령을 넣은 자리에서 잰 실제 이동 거리다.

- `[J]` **3레인 비교**: 벌처 3기가 동쪽으로 최고 속도까지 달려 위쪽 깃발이 꽂힌 같은 선에서 멈춘다. 위는 원판 `14569`, 가운데는 `51200`, 아래는 `-38400`이다. 위는 짧게 서고, 가운데는 길게 미끄러지고, 아래는 동쪽을 본 채 작은 곡선을 그리며 출발선 뒤까지 물러난다. 세 기가 멈춘 자리를 나란히 비교한다.
- `[K]` **치고 빠지기**: 적 포톤 캐논이 실제로 쏘는 가운데, 벌처 2기가 캐논으로 달려들다 캐논을 바라본 채 뒤로 물러난다(백스텝). 이어서 캐논 옆을 지나며 길게 미끄러져 반대편으로 빠진다(드라이브 바이 드리프트). 레이스 2기도 캐논 위 공중에서 같은 백스텝과 드리프트를 한다.
- `[L]` **원복**: 표를 되돌린 뒤 같은 3레인이 동시에 출발하면 세 기 모두 같은 자리에 선다. 아래 줄에 지금 표 값(`14569 / 21745`)과 전역 칸이 바뀌어 있던 프레임 수를 띄운다.

## 개념
```
 최고 속도로 달리는 중 (Move Speed = Flingy.dat Top Speed, Flingy Acceleration = 표 값)
        │ 같은 틱: Halt Distance 칸 쓰기 · Movement Flags 0x10 켬 0x40 끔 · Order Queue Timer 0 · Stop
        ▼ 다음 프레임
 ① 멈춤 지점      ── 정밀 좌표 + 가는 방향 × 멈춤 거리 ÷ 256 px → Target Pos, Movement Flags 0x04
        │
        ├─ ② 51200   ── 200px 앞: 최고 속도로 미끄러지다 원판 제동 거리에서 감속
        └─ ③ -38400  ── 150px 뒤: 가는 방향만 돌고 보는 방향은 그대로 → 앞을 본 채 후진
        │
        ▼ 0x04가 켜진 것을 본 트리거
 ④ 즉시 원복      ── 벌처 14569 · 레이스 21745, 전역 칸은 브레이크 한 번에 1프레임만 바뀐다
```

### ① 멈춤 지점 — 표 값은 정확히 최고 속도일 때만 읽힌다
→ 개념 카드: [flingy](concepts/flingy.md) · [현재 오더](concepts/current-order.md)

[Stop](reference.md#dat-orders-1)은 [Order Queue Timer](reference.md#cunit-85)가 `0`인 프레임에만 실행되고, 실행할 때 타이머를 `8`로 되돌린다. 그냥 [Main Order ID](reference.md#cunit-4d)만 쓰면 0~8프레임을 더 달린 뒤 멈추므로, 타이머에 `0`을 같이 써서 다음 프레임에 바로 실행시킨다.
- 실행되면 flingy로 움직이는 유닛([Flingy Movement Type](reference.md#cunit-27) `0`)의 멈춤 지점을 [Halt X Coordinate](reference.md#cunit-2c) 정밀 좌표에서 [Velocity Direction 1](reference.md#cunit-23) 쪽으로 `멈춤 거리 ÷ 256`픽셀 떨어진 곳으로 잡는다. 이 지점을 [Target Pos X](reference.md#cunit-10)와 경유점에 넣고 [Movement Flags](reference.md#cunit-20) `0x04`(감속 중)를 켠다.
- 멈춤 거리는 [Move Speed](reference.md#cunit-3c)가 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)와 같고 [Flingy Acceleration](reference.md#cunit-48)이 [Flingy.dat - Acceleration](reference.md#eud-6c9c78)과 같을 때만 [Flingy.dat - Halt Distance](reference.md#eud-6c9930)에서 부호 있는 4바이트로 읽는다. 아니면 `v² ÷ (2 × a)`로 계산한다.
- 원판 값은 이 식의 최고 속도 결과와 같다. 벌처는 `1707² ÷ 200 = 14569`(57px), 레이스는 `1707² ÷ 134 = 21745`(85px)다.
- 이 칸은 유닛에 복사되지 않고 계산할 때마다 표에서 읽는다. 이미 달리고 있는 유닛에도 바로 먹는다.

```eps
// 최고 속도로 달리는 u에 멈춤 거리 halt(1/256px, 음수 가능)로 멈춤 명령
function requestHalt(u, halt) {
    const fid = wread(u + 0x24);                        // Flingy ID
    dwwrite(0x6C9930 + fid * 4, halt);                  // Flingy.dat - Halt Distance
    bwrite(u + 0x20, (bread(u + 0x20) | 0x10) & 0xBF);  // 매 프레임 감속 판정 건너뛰기
    bwrite(u + 0x4E, 0);                                // Main Order State
    bwrite(u + 0x85, 0);                                // Order Queue Timer: 다음 프레임에 실행
    bwrite(u + 0x4D, 1);                                // Stop
}
```

### ② 51200 — 멀리 잡힌 지점까지 최고 속도로 미끄러진다
`51200`이면 멈춤 지점이 200px 앞에 잡힌다. 이동 갱신은 남은 거리가 멈춤 거리 이하일 때만 감속하고, 그 사이 표는 원래 값으로 돌아가 있다.
- 남은 거리가 원판 제동 거리(57px)보다 긴 동안은 최고 속도를 유지하며 미끄러진다.
- 57px 안으로 들어오면 원판처럼 감속해 멈춤 지점에 정확히 선다.
- 최고 속도에 닿기 전(가속 중)에 멈추면 표를 건너뛰므로 `51200`을 써도 짧게 선다.

### ③ -38400 — 뒤에 잡힌 지점으로 앞을 본 채 물러난다
`-38400`이면 멈춤 지점이 가는 방향 반대쪽 150px 뒤에 잡힌다. 속도는 `0`~최고 속도로만 잘리므로 음수 속도가 아니라 방향이 돌아서 뒤로 간다.
- 감속 중(`0x04`)인 유닛은 경로 탐색 없이 직접 이동한다. 이때 [Current Direction 2](reference.md#cunit-4a)(가는 방향)만 멈춤 지점 쪽으로 [Flingy Turn Radius](reference.md#cunit-22)의 절반씩 돈다. 벌처·레이스는 프레임당 `20/256`이라 약 6프레임에 반 바퀴를 돈다.
- [Current Direction 1](reference.md#cunit-21)(보는 방향)은 이동 중 비트 `0x02`가 켜져 있고 회전 필요 비트 `0x01`이 꺼져 있으면 갱신을 건너뛴다. 곧게 달리던 유닛은 `0x01`이 꺼져 있어 보는 방향이 그대로 남는다.
- 도착하면 다음 목표점([Next Target Waypoint X](reference.md#cunit-1c))이 멈춤 지점 자신이라 돌아보지 않는다. 결과적으로 작은 곡선을 그리며 뒤로 미끄러지고, 앞을 본 채 선다.
- 이동 갱신의 감속 판정은 남은 거리와 멈춤 거리를 부호 없는 수로 비교한다. 음수가 들어 있는 동안 최고 속도로 달리면 매 프레임 감속 판정이 참이 되어 속도가 `1607`과 `1707` 사이를 오간다. 멈춤이 실행되는 순간 `1607`이면 표를 건너뛰고 앞으로 선다. 그래서 명령 틱부터 [Movement Flags](reference.md#cunit-20) `0x10`을 켜고 `0x40`을 꺼 이 판정을 건너뛴다. 두 비트는 멈춤 처리가 스스로 지운다.

### ④ 바로 원복 — 전역 칸은 1프레임만 바뀐다
멈춤 지점은 유닛의 [Target Pos X](reference.md#cunit-10)에 남는다. 그래서 `0x04`가 켜진 것을 본 트리거에서 바로 원래 값으로 되돌려도 활주와 후진은 끝까지 이어진다.
- 시연은 브레이크 한 번에 전역 칸이 1프레임만 바뀐다. `[L]` 화면 아래 줄에서 누적 프레임 수를 볼 수 있다.
- 같은 flingy 번호에는 한 프레임에 한 값만 걸 수 있다. 3레인은 20틱 간격으로 출발시켜 세 값을 차례로 쓴다. 벌처(`88`)와 레이스(`80`)는 칸이 달라 같은 프레임에 따로 쓴다.

```eps
// 요청 다음 프레임부터 매 프레임 호출: 멈춤 지점이 정해졌으면 1
function isHaltFixed(u) {
    if ((bread(u + 0x20) & 0x04) != 0) return 1;        // 감속 중: Target Pos에 지점이 들어감
    if (bread(u + 0x4D) != 1) return 1;                 // Stop이 이미 끝남
    bwrite(u + 0x20, (bread(u + 0x20) | 0x10) & 0xBF);  // 아직이면 최고 속도 유지
    bwrite(u + 0x85, 0);
    return 0;
}
// 1이 되면 바로: dwwrite(0x6C9930 + fid * 4, 원래 값);  (벌처 14569 · 레이스 21745)
```

## 주의 사항
- **flingy로 움직이는 유닛에만 먹는다.** 마린·질럿·골리앗처럼 [Flingy Movement Type](reference.md#cunit-27)이 `2`인 유닛은 이 칸을 읽지 않는다. 같은 flingy 줄을 쓰는 유닛은 함께 바뀐다. 벌처 줄은 [Jim Raynor](reference.md#dat-units-19)와, 레이스 줄은 [Tom Kazansky](reference.md#dat-units-21)와 같이 쓴다.
- **최고 속도가 표와 다르면 표를 건너뛴다.** [Ion Thrusters](reference.md#dat-upgrades-17)·스팀팩·인스네어로 [Flingy Top Speed](reference.md#cunit-34)가 바뀌었거나 [Flingy Acceleration](reference.md#cunit-48)을 따로 쓴 유닛은 `v² ÷ (2 × a)`로 멈춘다.
- **바뀌어 있는 동안은 같은 flingy 전체가 영향을 받는다.** 그 프레임에 최고 속도로 달리는 같은 종류 유닛의 감속 판정과 이동 중 공격 사거리 판정에도 이 값이 들어간다. 한 프레임 안에 되돌린다.
- **후진 곡선이 옆으로 최대 약 27px 휜다.** 동쪽으로 달리다 후진하면 북쪽, 서쪽으로 달리다 후진하면 남쪽으로 휜다. 그쪽과 멈춤 지점 사이를 비워 둔다.
- **동기 구간에서 쓴다.** 전역 표와 유닛 이동이 바뀌므로 모든 플레이어가 같은 틱에 같은 값을 써야 방이 갈리지 않는다. 매 프레임 확인이 필요하니 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)와 함께 쓴다.
