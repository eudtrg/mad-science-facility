# 해협 너머 섬에 짓는 SCV

## 영상 설명
남쪽 해안과 북쪽 섬 사이에 2타일 폭의 물 해협이 있다.

- `[J]`: 원판 SCV는 해협 너머 섬에 건물을 짓지 못한다.
- `[K]`: 해안의 SCV들이 섬 위에 미사일 터렛, 벙커, 배럭을 착공하고 해안에 선 채 용접 불꽃을 튀기며 셋 다 완공한다. SCV는 물 위로 걸어 들어가지 않는다.
- `[L]`: 완공 뒤 원격 건설이 저절로 꺼져 해협 너머가 다시 막히고, 경로 플래그를 되돌려 손으로 막는 것도 보여 준다.

## 개념
```
 ① 경로 플래그 비트 0 ── 끄면 배치 검사의 보행 권역 비교만 건너뛴다 (지형 충돌·길찾기는 그대로)
        │
        ▼ 해안 SCV에게 건설 오더
 ② 착공 승격         ── 사거리 128픽셀 안이면 이동 목적지를 제자리로 맞추고 상태 1로 올린다
        │                 (안 하면 가장 가까운 곳까지 걸어가 멈춘 뒤 건설이 취소된다)
        ▼ 착공 직후
 ③ 해안 고정         ── 꺼진 충돌 비트를 되살리고 시공 오더 상태를 7로 묶는다 → 해안에 선 채 용접
        │
        ▼ 완공
 ④ 자동 복원         ── 예약돼 있던 충돌 복구 오더가 비트 0을 1로 되돌린다
```

### ① 경로 플래그 비트 0 — 배치 검사와 이동 충돌은 다른 비트를 본다
건물 배치 검사는 지상 일꾼이 목표 타일과 같은 보행 권역에 있는지 볼 때 [Pathing Flags](reference.md#cunit-105)의 비트 0부터 본다. 이 비트가 `0`이면 정적 보행 권역 비교를 건너뛰고 바로 도달 가능으로 돌려준다.
- 지상 지형 충돌과 길찾기는 [Status Flags](reference.md#cunit-dc) 비트 20(`0x00100000`)을 본다. 그래서 비트 0만 꺼도 SCV는 여전히 물 위를 걷지 못하지만, 배치 고스트는 해협 너머 섬에서도 초록색으로 열리고 [Build (SCV)](reference.md#dat-orders-30)의 착공 검사도 통과한다.
- 비트 0을 다시 `1`로 켜면 해협 너머 건설은 바로 다시 막힌다.
- 비트만 끄고 끝내면 착공은 일어나지 않는다. SCV가 해안에서 158픽셀이나 벗어나 헤매고 한 채도 짓지 못한다. ②와 ③을 함께 써야 한다.

### ② 착공 승격 — 걷기 전에 먼저 착공시킨다
→ 개념 카드: [현재 오더](concepts/current-order.md)

해안 SCV가 물 너머 이어지지 않은 땅으로 [Build (SCV)](reference.md#dat-orders-30) 상태 0을 받으면, 길찾기는 닿을 수 있는 가장 가까운 곳으로 길을 내어 [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)를 그 자리로 바꾸고 도달 불가 비트([Status Flags](reference.md#cunit-dc) 비트 19, `0x00080000`)를 켠다. SCV가 거기까지 걸어가 멈추면 건설 오더가 취소된다. 길 자체를 못 만들었을 때만 약 10프레임 뒤 다시 찾다가 목표를 현재 좌표로 되돌린다.
- 매 프레임 트리거에서 이 상태를 먼저 잡는다. SCV 좌표([Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a))가 건물 중심([Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a))에서 128픽셀 안이면, 이동 목적지를 현재 좌표로 맞추고 도달 불가 비트를 지운 뒤 [Main Order State](reference.md#cunit-4e)를 `1`로, [Order Queue Timer](reference.md#cunit-85)를 `0`으로 둔다. 그러면 걷기 전에 곧바로 착공한다.
- 지을 건물은 [Build Queue Slot](reference.md#cunit-a4) `0`이 가리키는 [Build Queue 1](reference.md#cunit-98)에 [Terran Missile Turret](reference.md#dat-units-124)·[Terran Bunker](reference.md#dat-units-125)·[Terran Barracks](reference.md#dat-units-111) 번호로 넣는다.

```eps
function promoteRemoteBuildInRange(scv) {
    if (bread(scv + 0x4D) != 30) return 0;                 // Build (SCV)
    if (bread(scv + 0x4E) > 1) return 0;                   // 상태 0·1만
    if ((bread(scv + 0x105) & 1) != 0) return 0;           // 비트 0을 끈 SCV만
    const px = wread(scv + 0x28); const py = wread(scv + 0x2A);
    if (isWithinBuildRange(px, py, wread(scv + 0x58), wread(scv + 0x5A), 128) == 0) return 0;
    wwrite(scv + 0x10, px); wwrite(scv + 0x12, py);        // 이동 목적지 = 제자리
    const st = dwread(scv + 0xDC);
    if ((st & 0x00080000) != 0) dwwrite(scv + 0xDC, st - 0x00080000); // 도달 불가 지우기
    bwrite(scv + 0x4E, 1);                                 // 착공 판정으로 승격
    bwrite(scv + 0x85, 0);                                 // Order Queue Timer
    return 1;
}
```

### ③ 해안 고정 — 물을 건너지 않고 용접한다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

착공하면 SCV는 [Is Building (SCV)](reference.md#dat-orders-33)으로 넘어가고, 엔진이 충돌 비트(비트 20)를 끈다.
- 매 프레임 이 비트를 다시 켜고, 시공 오더 상태가 3~6이면 이동 목적지를 현재 좌표로 맞춘 뒤 상태를 `7`로 둔다.
- 그러면 SCV는 물을 건너지 않고 해안에 선 채 매 틱 건설을 진행해 완공까지 마친다.
- 다른 SCV를 거들게 하려면 [Order Target Unit](reference.md#cunit-5c)에 짓는 중인 건물을 넣고 같은 시공 오더로 묶는다.

### ④ 자동 복원 — 완공하면 원래대로 막힌다
[Build (SCV)](reference.md#dat-orders-30)는 착공할 때 충돌 복구 오더 [Reset Collision (2 Units)](reference.md#dat-orders-150)를 뒤에 예약해 둔다. 건물이 완공되면 이 오더가 지상 고도에 맞춰 비트 0을 `1`로 되돌려 원래 권역 차단이 바로 돌아온다.
- 거리 계산: 2타일(64픽셀) 해협 남쪽 해안에 선 SCV(반경 11픽셀)에서 북쪽 섬 남단 건물 중심까지 2×2 터렛과 3×2 벙커는 108픽셀, 4×3 배럭은 124픽셀이다. 모두 SCV 착공 사거리 128픽셀 안이다.

## 주의 사항
- **프로브로는 안 된다.** [Build (Probe)](reference.md#dat-orders-31)는 [Protoss Assimilator](reference.md#dat-units-157)(88픽셀)를 뺀 일반 건물에 70픽셀 사거리를 요구한다. 가장 좁은 1타일 해협에서도 프로브 반경 11 + 물 32 + 2×2 파일런 반높이 32 = 최소 75픽셀이라, 비트 0을 꺼도 소환이 일어나지 않는다.
- **해협이 넓으면 안 된다.** 해안에 선 SCV에서 건물 중심까지 128픽셀 안에 들어와야 착공 승격이 걸린다.
- **새로 만든 SCV에는 한 틱 뒤에 쓴다.** 첫 이동 틱에 이동 상태 초기화가 비트 0을 `1`로 되돌린다.
- **완공하면 비트 0이 다시 켜진다.** 계속 원격으로 지으려면 완공 뒤 비트 0을 다시 내린다.
- **착공 승격과 해안 고정은 매 프레임 돌린다.** 둘 중 하나라도 빠지면 건설 오더가 취소되거나 SCV가 해안을 벗어난다. Units.dat는 건드리지 않으므로 다른 SCV에는 영향이 없다.
