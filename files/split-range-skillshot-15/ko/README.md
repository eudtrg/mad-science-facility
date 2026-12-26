# 마나 없는 마린의 전 맵 스킬샷

## 영상 설명
마나 바가 없는 마린의 명령 카드에 스킬 버튼 `[W]`·`[E]`·`[T]` 세 개가 붙어 있다.

- `[J]`: 원판 조준 커서로 울트라리스크, 빈 땅, 오른쪽의 탐험하지 않은 검은 안개를 차례로 찍는다. 마린은 제자리에 서 있고, 찍은 자리마다 폭발이 터지며 근처 적이 쓰러진다.
- `[K]`: 이동하는 도중 `Shift+W → Shift+E → Shift+T`로 스킬 세 개를 예약하면, 도착한 뒤 예약한 순서대로 하나씩 터진다.

## 개념
```
 ① 버튼과 조준 커서 ── 기술 에너지 0 + 기술 사용 버튼 → 에너지 0 유닛도 원판 조준 커서를 연다
        │  클릭 (유닛 · 빈 땅 · 검은 안개, Shift 예약 포함)
        ▼
 ② 오더 표 설정     ── 안개 속 건물도 땅 클릭 처리 · 요구 조건 바로 통과 · 예약 허용 → 표준 명령으로 보낸다
        │
        ▼ 유닛이 스킬 오더를 받으면
 ③ 분할 사거리 무기 ── 최대 사거리는 맵 전체라 걷지 않고,
        │              최소 사거리는 넘을 수 없어 원판 주문이 나가지 않는다
        ▼ 트리거
 ④ 수확과 다음 예약 ── 목표 좌표·유닛을 읽고 대기 단계에 묶었다가, 신호 비트로 다음 예약을 꺼낸다
```

### ① 버튼과 조준 커서 — 에너지 0 유닛이 조준 커서를 연다
→ 개념 카드: [명령 카드](concepts/button-set.md)
- 원판 기술 사용 버튼 동작(`UseTech`)은 기술을 연구했는지, 마법 유닛인지 보지 않고 [Techdata.dat - Energy Cost](reference.md#eud-656380)만 현재 에너지와 비교한다. 이 값을 `0`으로 두면 마나 바가 없는 마린도 원판 조준 커서를 연다.
- 마린의 [s_button Offset](reference.md#eud-5187e8) 줄을 쓰지 않는 버튼 배열 자리에 만든 6버튼 배열(이동·정지·공격 + 스킬 3개)로 돌리고, [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 카드를 바로 다시 그린다.
- 이 방식으로 똑같이 쓸 수 있는 기술·오더 조합은 15개다: [Use Ability  (Lockdown)](reference.md#dat-orders-115), [Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Use Ability (Parasite)](reference.md#dat-orders-120), [Use Ability (Spawn Broodling)](reference.md#dat-orders-121), [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Plague)](reference.md#dat-orders-144), [Use Ability (Consume)](reference.md#dat-orders-145), [Use Ability (Ensnare)](reference.md#dat-orders-146), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Restoration)](reference.md#dat-orders-180), [Use Ability (Disruption Web)](reference.md#dat-orders-181), [Use Ability (Optical Flare)](reference.md#dat-orders-185), [Use Ability (Maelstrom)](reference.md#dat-orders-186). 이 중에서 골라 카드에 배치하며, 시연은 다크 스웜·EMP·사이오닉 스톰 세 조합을 `[W]`·`[E]`·`[T]`에 둔다.

### ② 오더 표 설정 — 어디를 찍든 표준 명령으로 보낸다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)

스킬로 쓸 오더마다 Orders.dat 일곱 칸을 맞춘다.
- [Orders.dat - Obscured Order](reference.md#eud-665400) `0xBD`: 안개 속에 남은 건물 그림 위를 찍어도 땅 클릭으로 보낸다.
- [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `0`: 무기의 표적 종류 제한을 건너뛰어 땅과 유닛을 모두 받는다.
- [Orders.dat - Can Be Queued](reference.md#eud-665700) `1`: 이동 중 `Shift`로 대기열에 이어 예약할 수 있다.
- [Orders.dat - Energy Technology](reference.md#eud-664e00) `0x2C`(기술 없음): 명령 검증이 기술 요구 대신 오더 요구 표를 본다. 이때 [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)을 `3`으로 두면 [Order Req Data](reference.md#eud-514cf8) 안에서 바로 `0xFFFF` 끝표시가 오는 자리를 가리켜, 환영이 아닌 모든 유닛이 연구나 유닛 종류 제한 없이 통과한다.
- [Orders.dat - Highlight Button](reference.md#eud-664ec0)에는 `0xFFFF`가 아닌 아이콘 번호를 둔다. 그래야 예약 수 [Order Queue Count](reference.md#cunit-84)가 제대로 늘고 준다.
- [Orders.dat - Targeting](reference.md#eud-665880) `121`: 사거리 검사를 ③의 분할 사거리 무기에 잇는다.

```eps
function setupSkillOrder(ord, tech, icon) {
    wwrite(TECH_ENERGY + tech * 2, 0);   // 기술 에너지 0
    bwrite(ORD_WEAP_TGT + ord, 0);       // 표적 종류 제한 없음
    bwrite(ORD_QUEUE + ord, 1);          // Shift 예약 허용
    bwrite(ORD_WEAPON + ord, 121);       // 분할 사거리 무기
    bwrite(ORD_TECH + ord, 0x2C);        // 기술 대신 오더 요구 표
    wwrite(ORD_HILITE + ord * 2, icon);  // 예약 수 갱신용 아이콘
    wwrite(ORD_REQ + ord * 2, 3);        // 바로 끝나는 요구 조건
    bwrite(ORD_OBSCURED + ord, 0xBD);    // 안개 속 건물도 땅 클릭으로
}
```

### ③ 분할 사거리 무기 — 걷지 않고, 원판 주문도 나가지 않는다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

쓰지 않는 무기 `121`에 두 사거리를 따로 건다. [Weapons.dat - Maximum Range](reference.md#eud-657470)는 `0x7FFF`, [Weapons.dat - Minimum Range](reference.md#eud-656a18)는 `0x7FFFFFFF`다. 두 값은 무기 표 안의 121번 칸(최소 사거리 `0x656BFC`, 최대 사거리 `0x657654`)이다.
- 15개 스킬 오더는 모두 같은 주문 처리기로 들어가 연결된 무기의 사거리부터 본다.
- 보이는 유닛이나 땅을 찍으면 최대 사거리 판정을 바로 통과해 그 자리에서 멈춘다(이동 0px).
- 검은 안개를 찍으면 이동 목표가 먼저 잡힌다. 같은 프레임에 트리거가 ④에서 이동 예약을 지워 0px를 지킨다.
- 이어지는 최소 사거리 검사는 늘 실패한다. 그래서 원판 주문 발사, 에너지 차감, 시전 애니메이션(없는 애니메이션을 부를 때 생기는 고인돌의 원인)이 모두 막힌다.

### ④ 수확과 다음 예약 — 좌표를 받아 두고 Shift 콤보를 잇는다
→ 개념 카드: [현재 오더](concepts/current-order.md)
- 트리거는 [Main Order ID](reference.md#cunit-4d)가 15개 스킬 오더 중 하나이고 [Main Order State](reference.md#cunit-4e)가 `2`가 아닌 유닛을 찾는다. [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)가 찍은 좌표, [Order Target Unit](reference.md#cunit-5c)이 찍은 유닛이다(빈 땅이면 `0`).
- 이동 칸을 정리한다. [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)와 [Next Movement Waypoint X](reference.md#cunit-18)·[Next Movement Waypoint Y](reference.md#cunit-1a)를 현재 위치([Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a))로 맞추고, [Target Unit](reference.md#cunit-14)과 [Current Speed 1](reference.md#cunit-38)을 `0`으로, [Movement Flags](reference.md#cunit-20)의 `0x12` 비트를 끈다.
- 단계를 `2`로 쓰고 [Order Signal](reference.md#cunit-4f)의 `0x02` 비트를 끈 뒤 목표 유닛을 `0`으로 비우면, 주문 처리기 앞부분의 아무것도 안 하는 대기 분기에 머문다.
- 원하는 연출이 끝난 뒤 [Order Signal](reference.md#cunit-4f)에 `0x02`를 켜면 엔진이 Shift 대기열에서 다음 예약 오더를 직접 꺼내 실행한다.

```eps
function harvestSkillshot(u) {
    if (bread(u + 0x4E) == 2) { return 0; }        // 이미 대기 중
    const ord = bread(u + 0x4D);
    if (isCatalogOrder(ord) == 0) { return 0; }
    lastX = wread(u + 0x58);                       // 찍은 좌표
    lastY = wread(u + 0x5A);
    lastTargetPtr = dwread(u + 0x5C);              // 찍은 유닛 (빈 땅이면 0)
    stopMoveFields(u);                             // 안개 클릭의 이동 예약 정리
    bwrite(u + 0x4E, 2);                           // 대기 단계
    bwrite(u + 0x4F, bread(u + 0x4F) & 0xFD);
    dwwrite(u + 0x5C, 0);
    return ord;
}

function popNextOrder(u) {
    bwrite(u + 0x4F, bread(u + 0x4F) | 2);         // 다음 예약 오더 꺼내기
}
```

## 주의 사항
- **쓰는 표는 맵 전체가 같이 쓴다.** 무기 121의 두 사거리, 기술 에너지, 오더 표 일곱 칸, 버튼 배열, 마린 버튼셋 줄은 모든 플레이어와 그 기술·오더·유닛 종류 전체에 걸린다. 스킬샷으로 돌린 오더·기술의 원판 주문은 맵 전체에서 쓸 수 없고, 초기화는 모든 플레이어에서 똑같이 돌린다.
- **오더 요구 위치는 매 프레임 `3`으로 되돌린다.** 첫 이동·공격 명령이 오더 요구 처리에 들어올 때 지연 초기화가 [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)을 덮을 수 있다.
- **예약 수는 [Order Queue Count](reference.md#cunit-84)로만 읽는다.** [Order Queue Head](reference.md#cunit-74)는 읽으면 안 되는 칸이다.
- **검은 안개 클릭의 이동 예약은 위에 든 이동 칸만 정리한다.** 다른 내부 경로 칸은 건드리지 않는다.
- **명령 카드는 9칸이다.** 15개 조합은 고를 수 있는 목록이고, 한 카드에 올릴 수 있는 스킬은 이동·정지·공격을 두고 남는 칸만큼이다.
