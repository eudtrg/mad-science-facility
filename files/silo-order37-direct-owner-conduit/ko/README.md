# 선택된 채로 넘어가는 유닛

## 영상 설명
P1이 마린 2기와 시즈 탱크 1기를 선택하고 1번 부대로 지정해 둔 채 시작한다.

- `[J]`: 원판 `GiveUnits`로 넘기면 선택과 1번 부대가 풀리고, 팀색이 새 주인 색으로 바뀌고, 생산 점수가 올라간다.
- `[K]`: 이 기법으로 마린 1기를 P2에게 넘겨도 셋 다 선택된 채로 남고, 넘어간 마린의 선택 원만 초록에서 빨강으로 바뀐다. 팀색은 원래 색 그대로다. 우클릭 이동은 남은 마린만 따르고, 이어 넘긴 시즈 탱크는 포탑째 넘어간다. 점수는 변하지 않는다.
- `[L]`: P2에게 갔던 유닛을 다시 P1에게 돌려받으면 1번 부대로 셋 다 다시 불러진다. P2 파일런 옆에서 전력이 없던 P1 포톤 캐논을 P2에게 넘기자 바로 전력이 들어와 P1 SCV를 쏜다.

## 개념
```
 화면 밖 관로 한 쌍 (받는 플레이어 소유, 무적)
   핵 사일로 ── 주 오더를 Nothing 2로 고정해 둔다
   팩토리    ── 애드온 완성 단계의 더미 대상

 프레임 T     사일로 핵 슬롯   ← 넘길 유닛        사일로 생산 대상 ← 더미 팩토리
              더미 남은 생산 시간 ← 1             사일로 보조 오더 ← Build Add-On
              넘길 유닛에 무적 비트
        │
        ▼ 엔진의 보조 오더 처리
 ① 애드온 완성 경로 ── 본체가 사일로인 걸 보고 핵 슬롯의 유닛에 저수준 소유권 이전을 바로 부른다
        │               선택 해제 · 팀색 덮어쓰기 · 테크 복사 · 생산 점수는 모두 빠진다
        ▼
 프레임 T+1 맨 앞    사일로 포인터 세 칸을 0으로 · 무적 비트 원복     ◀ ② 안전 가드
```

### ① 애드온 완성 경로 — 소유권 이전을 직접 부른다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
[Secondary Order ID](reference.md#cunit-a6)가 [Build Add-On](reference.md#dat-orders-37)(`37`)인 유닛은 [Unit beingBuilt](reference.md#cunit-ec)에 걸린 애드온의 [Remaining Build Time](reference.md#cunit-ac)을 깎는다. 더미 팩토리의 남은 시간을 `1`로 두면 완공 통계를 더하는 단계를 건너뛰고 `0`으로 내려 바로 완공으로 통과한다.
- 이어 애드온 연결 단계에서 엔진은 애드온 대신 호출한 본체가 핵 사일로인지 보고, 사일로 핵 슬롯([Resource - Resource Count](reference.md#cunit-d0) 자리)에 든 유닛에 저수준 소유권 이전을 생산 점수 표시 `0`으로 바로 부른다.
- 이 경로는 `GiveUnits`가 하는 선택 해제, 팀색 덮어쓰기, 테크·업그레이드 복사, 생산 점수 가산을 모두 빠뜨린다. 대신 선택 원 제자리 재착색, 프로토스 건물 전력 재계산, 포탑 같은 보조 유닛([Sub Unit](reference.md#cunit-70)) 이전은 그대로 한다.
- 그래서 원래 주인의 선택([Player 1 Selection Group](reference.md#eud-6284e8))과 부대 지정([Hotkeyed Unit](reference.md#game-d70))이 남고, 적대 주인으로 바뀐 유닛은 선택 원만 초록에서 빨강으로 바뀐다. 스프라이트의 [Player ID](reference.md#csprite-0a)는 그대로라 팀색은 원래 주인 색으로 남는다. [Unit Count for Score](reference.md#game-2d54)와 [Completed Unit Counts Table](reference.md#game-5cf4)의 더미 팩토리 칸도 늘지 않는다.

```eps
// 프레임 T: 관로 장전 (silo, fac은 등록해 둔 사일로와 더미 팩토리)
    bwrite(silo + 0x4D, 23);                     // Main Order ID: Nothing 2
    dwwrite(target + 0xDC, origFl | 0x04000000); // 넘길 유닛 무적 (T..T+1)
    wwrite(fac + 0xAC, 1);                       // 더미 Remaining Build Time = 1
    dwwrite(silo + 0xD0, target);                // 핵 슬롯 = 넘길 유닛
    dwwrite(silo + 0xEC, fac);                   // Unit beingBuilt = 더미 팩토리
    bwrite(silo + 0xA6, 37);                     // Secondary Order ID: Build Add-On
```

### ② 두 안전 가드 — 사일로 주 오더 고정과 T..T+1 무적
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
- 핵 사일로의 기본 주 오더 [Idle (Nuclear Silo)](reference.md#dat-orders-124)는 핵 생산을 맡는다. 주 오더는 보조 오더보다 먼저 돌아 생산 대상을 핵 슬롯 값으로 덮어쓰므로, 사일로의 [Main Order ID](reference.md#cunit-4d)를 [Nothing 2 (Normal)](reference.md#dat-orders-23)(`23`)으로, [Main Order State](reference.md#cunit-4e)를 `0`으로 고정해 둔다.
- 넘길 유닛이 T+1에 교전으로 죽으면, 사망 정리는 그 유닛을 가리키는 일꾼 쪽 같은 칸만 비우고 사일로의 핵 슬롯은 비우지 않는다. 그러면 바로 뒤 보조 오더가 해제된 칸을 다시 연결하다 게임이 꺼진다.
- 그래서 프레임 T에 넘길 유닛의 [Status Flags](reference.md#cunit-dc) 무적 비트(`0x04000000`)를 켠다. T+1 트리거 맨 앞에서 사일로의 핵 슬롯, [Vulture - Spider Mines](reference.md#cunit-c0) 자리(애드온 연결), 생산 대상을 `0`으로 비운 뒤, 원래 무적이 아니었던 유닛만 무적 비트를 끈다.

### 관로 설치
- 화면 밖에 받는 플레이어 소유의 무적 착지 핵 사일로(`108`)와 무적 완성 팩토리(`113`)를 둔다. P1~P8 소유 사일로는 사일로를 먼저 만든 뒤 사일로 기준 `(-96, -16)` 위치에 사령부(`106`)를 만들어 자동으로 붙게 해 소유권을 확보한다. 중립 P12 관로는 따로 만든 사일로를 그대로 쓴다.
- 받는 플레이어마다 관로 한 쌍을 등록하고, 이미 그 플레이어 소유인 유닛은 넘기지 않는다. 같은 관로에 여러 요청이 몰리면 대기열에 쌓아 한 프레임에 하나씩 처리한다.

## 주의 사항
- **T..T+1 무적과 T+1 맨 앞 정리는 빼지 않는다.** 둘 중 하나라도 빠지면 같은 틱 교전 사망으로 게임이 꺼진다.
- **넘기지 못하는 대상은 미리 거른다.** 연구·업그레이드·생산 중인 건물, 수송선·벙커, 인터셉터나 스캐럽이 격납·출격 중인 캐리어·리버는 거부한다. 빈 캐리어·리버는 된다. 수송선·벙커는 수송 칸([Loaded Unit Index 1](reference.md#cunit-b0) 등)을 건드리지 않고 읽기 전용 [Units.dat - Transport Space Provided](reference.md#eud-660988)로, 건물 여부는 [Units.dat - Advanced Flags](reference.md#eud-664080)로 가른다.
- **부대 지정은 넘어가 있는 동안 원래 주인이 그 숫자 키를 누르면 바로 빠진다.** 누르지 않은 채로 다시 돌아올 때만 그대로 남는다. 선택이 남아 있는 남의 생산 건물을 우클릭하면 집결지가 바뀔 수 있다.
- **사람 플레이어가 받으면 애드온 완료 음성과 미니맵 신호가 나간다.** 매 프레임 연달아 쓰지 말고 띄엄띄엄 일어나는 사건에만 쓴다. 중립 P12 소유 사일로로 받는 관로는 소리가 나지 않는다.
- **더미 애드온은 안전한 대기 루프가 있는 팩토리로 고정하고 스타포트는 쓰지 않는다.** 기법은 전역 DAT를 한 바이트도 쓰지 않는다.
