# 열면 지나가고 닫으면 밀어내는 건물

## 영상 설명
- `[J]` 중립 워프 게이트로 막은 벽 사이에 보급고와 포톤 캐논이 있다. 닫힌 동안 마린·드라군은 지나가지 못하고, 열면 아군은 동쪽으로, 적 저글링은 서쪽으로 건물 한가운데를 곧장 지나간다. 그동안 포톤 캐논은 계속 쏜다.
- `[K]` 열린 보급고 한가운데로 탱크·울트라리스크·SCV·질럿 8기를 모은다. 영상에서는 7기가 건물과 겹친다(`Inside Depot 7/8`). 닫자마자 겹친 유닛이 모두 밖으로 밀려나 8기 모두 건물 밖에서 살아 있고, 그 뒤 마린을 한가운데로 보내도 들어가지 못한다.
- `[L]` 마린을 만드는 배럭과 저글링·드라군을 쏘는 포톤 캐논을 20번 빠르게 여닫는다. SCV가 열린 배럭을 가로지르고, 마린은 끊기지 않고 나오며 캐논도 계속 쏜다.

## 개념
```
 ① 열기            ── 완공 지상 건물의 Status Flags에 0x00200000을 켠다
        │              길찾기·이동 충돌·밀치기·배치 검사가 이 건물을 건너뛴다
        │              보급·전력·생산·사격은 이 비트를 안 봐서 그대로 돈다
        ▼
 ② 닫기 전 검사    ── 주 오더가 대기·포탑 오더인지, 충돌 상자 안에 못 움직이는 유닛이 없는지
        ▼
 ③ 오더 151로 닫기 ── 주 오더 151과 상태 0을 쓴다
        │              다음 틱: 0x00200000 해제 → 상자 안 지상 유닛 전원에 밀어내기 표시
        ▼
     겹친 유닛이 밖으로 밀려나고, 건물은 원래 대기 오더로 돌아간다
```

### ① 열기 — 비트 하나로 충돌만 끈다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md), [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

[Status Flags](reference.md#cunit-dc)의 `0x00200000`이 켜진 유닛은 엔진의 충돌 검사 네 곳에서 모두 "충돌 없음"으로 빠진다. 길찾기 장애물 검사, 움직일 때의 충돌 검사, 밀어낼 유닛을 모으는 검사, 유닛 배치 충돌 검사다. 반면 건물의 보급, 파일런 전력, 보조 오더로 하는 생산, 포탑 사격은 이 비트를 보지 않으므로 건물 본래 기능은 그대로다.
- 열 수 있는 건물은 살아 있고, [Status Flags](reference.md#cunit-dc)에 `0x01`(완공)과 `0x02`(지상 건물)가 모두 켜진 건물이다.
- 행동 불가 건물은 뺀다. 전력이 끊긴 `0x400`, [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124) 중 하나라도 0이 아니면 열지도 닫지도 않는다.

```eps
function openBuildingGate(bldg) {
    if (isEligibleGateBuilding(bldg) == 0) return 0; // 살아 있음 + 완공 지상 건물 + 행동 가능
    dwwrite(bldg + 0xDC, dwread(bldg + 0xDC) | 0x00200000); // Status Flags: 충돌 끄기
    return 1;
}
```

### ② 닫기 전 검사 — 끊기면 안 되는 일과 빠져나갈 수 없는 유닛을 거른다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md), [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

닫는 오더는 건물의 주 오더를 덮어쓰므로, 두 가지를 먼저 본다.
- **주 오더**: [Main Order ID](reference.md#cunit-4d)가 [Nothing 2 (Normal)](reference.md#dat-orders-23), [Guard (Building)](reference.md#dat-orders-18), [Attack (Building)](reference.md#dat-orders-19) 중 하나일 때만 닫는다. 생산은 보조 오더라서 이 검사에 걸리지 않는다.
- **못 움직이는 유닛**: [First Unit Pointer](reference.md#eud-628430)부터 [Next Unit](reference.md#cunit-04)를 따라 보이는 유닛을 돌며, 공중(`0x04`)도 지상 건물(`0x02`)도 아닌 유닛 중 움직일 수 있음(`0x20000`)이 꺼졌거나 버로우(`0x10`)가 켜진 유닛을 찾는다. 시즈 모드 탱크와 버로우 유닛이 여기에 든다.
- 겹침은 건물과 그 유닛 각각의 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)를 중심으로 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)의 네 방향 거리를 펼친 상자 두 개가 겹치는지로 본다. 하나라도 겹치면 닫지 않는다.

### ③ 오더 151로 닫기 — 충돌 복원과 밀어내기를 엔진이 한 번에
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Main Order ID](reference.md#cunit-4d)에 `151`, [Main Order State](reference.md#cunit-4e)에 `0`을 1바이트씩 쓴다. 다음 틱에 [Reset Collision (Harvester&Mine)](reference.md#dat-orders-151)이 돌면서 이런 순서로 처리한다.
- 건물 자신의 `0x00200000`과 `0x00800000`(다른 유닛과 겹쳐 지나가는 표시)을 지워 단단한 충돌을 되살린다.
- 건물의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 상자 안에 있는 유닛을 모두 찾는다. 부른 쪽이 지상 건물이면 `0x00800000`이 켜진 유닛(자원을 나르는 일꾼 등)도 건너뛰지 않고, 모두의 [Status Flags](reference.md#cunit-dc)에 `0x00040000`(밀어내기)을 켠다. 다음 틱부터 엔진의 이동 처리가 이 유닛들을 건물 밖으로 밀어낸다.
- 끝나면 주 오더를 [Units.dat - Idle Order](reference.md#eud-664898)로 되돌린다. 보급고·배럭은 [Nothing 2 (Normal)](reference.md#dat-orders-23), 포톤 캐논은 [Guard (Building)](reference.md#dat-orders-18)다.

```eps
function closeBuildingGate(bldg) {
    if (isEligibleGateBuilding(bldg) == 0) return 0;
    if (isSafeCloseOrder(bldg) == 0) return 0;  // 주 오더가 23·18·19일 때만
    if (hasImmobileInAABB(bldg) != 0) return 0; // 상자 안 시즈 탱크·버로우 유닛이 있으면 거부
    bwrite(bldg + 0x4D, 151); // Main Order ID: Reset Collision (Harvester&Mine)
    bwrite(bldg + 0x4E, 0);   // Main Order State
    return 1;
}
```

오더 151은 주 오더만 바꾸고 생산 쪽은 건드리지 않는다. [Secondary Order ID](reference.md#cunit-a6)의 [Train (Normal)](reference.md#dat-orders-38), [Build Queue 1](reference.md#cunit-98)부터 다섯 칸의 [생산 대기열](concepts/build-queue.md), 지금 만들고 있는 [Unit beingBuilt](reference.md#cunit-ec)가 그대로 남아 생산이 이어진다. 애니메이션도 부르지 않으므로 없는 애니메이션을 불러 생기는 고인돌도 없다.

## 주의 사항
- **닫기는 주 오더가 대기·포탑 오더일 때만 한다.** [Is Researching Technology](reference.md#dat-orders-75), [Is Performing Upgrade](reference.md#dat-orders-76), [Place Add-On](reference.md#dat-orders-36), [Land (Building)](reference.md#dat-orders-71), [Lift Off (Building)](reference.md#dat-orders-72)처럼 주 오더로 하는 일이 돌고 있는 건물에 오더 151을 쓰면 그 일이 끊기고, 연구·업그레이드는 자원이 돌아오지 않은 채 진행 중으로 멈춘다. 행동 불가 건물도 거른다.
- **못 움직이는 유닛이 겹쳐 있으면 닫지 않는다.** 시즈 모드 탱크(`0x20000` 꺼짐)나 버로우 유닛(`0x10` 켜짐)은 밀어내기 표시를 받아도 움직이지 못해 닫힌 건물 안에 끼인다. 먼저 시즈를 풀거나 언버로우시킨다.
- **한 번에 다 겹치지는 않는다.** 열린 건물 한가운데로 8기를 모아도 서로 밀치느라 한 번에 겹치는 건 6~7기 정도다. 닫으면 겹친 유닛은 모두 밖으로 나온다.
- **열기와 닫기 사이는 2프레임 이상 둔다.** 오더 151은 다음 틱에 비트를 지우고 대기 오더로 돌아가므로, 같은 틱에 열기와 닫기를 겹쳐 부르지 않는다.
- **건물 한 채의 동기 칸만 쓴다.** DAT 표는 하나도 바꾸지 않아 같은 종류의 다른 건물에는 영향이 없다. 대신 [Status Flags](reference.md#cunit-dc)·[Main Order ID](reference.md#cunit-4d)·[Main Order State](reference.md#cunit-4e)는 게임 상태이므로 모든 창이 같은 프레임에 쓰도록 로컬 분기 밖에서 부른다.
