# 멀리서 아군을 고치고 불을 끄는 캐리어

## 영상 설명
- `[J]` 미네랄·가스 0, SCV 0인 상태에서 불타는 서플라이 디포 2채와 벙커 1채를 멀리 있는 캐리어 편대가 고친다. 체력이 오르면서 불길이 연기로 줄고, 이어서 연기까지 꺼진다.
- `[K]` 드라군 6기 중 많이 다친 2기만 먼저 50 HP까지 치료되고 나머지는 기다린다. 기준을 100으로 올리면 모두 끝까지 낫는다.
- `[L]` 캐리어 3기가 맵에서 사라진다. 보이는 캐리어 하나가 터지고 하나가 다른 플레이어에게 넘어가도 사슬에 걸린 드라군과 벙커는 멀쩡하다. 보이는 캐리어가 하나도 없는 상태에서 드라군 2기가 다 낫고 불타던 벙커도 꺼진다.

## 개념
```
 수리 캐리어   안쪽·바깥 격납고 수 0 · 생산 대기열 다섯 칸 빈 칸(0xE4) · 보조 오더 63
     │ 사슬 첫 칸 ──▶ 드라군 ──다음──▶ 보급고 ──다음──▶ 벙커 ──▶ 0
     ▼ 매 틱
 ① 사슬 수리     ── 사슬에서 체력이 임계치 미만인 첫 유닛 하나에 +0.5 HP
 ② 사슬 잇기     ── 다음 칸을 안전하게 쓸 수 있는 유닛만 매 프레임 다시 잇는다
 ③ 임계치 다이얼 ── 인터셉터 최대 체력 값 = 어디까지 고칠지. 올리면 테란 건물 불도 꺼진다
 ④ 세 겹 잠금    ── 격납고 수 0 → 출격 · 연쇄 파괴 · 소유권 동반 이관이 모두 안 돈다
 ⑤ 숨김 목록     ── 다른 캐리어 격납고로 들어가 맵에서 사라져도 수리는 계속된다
```

### ① 사슬 수리 — 빈 대기열의 캐리어는 사슬의 첫 부상자를 고친다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md), [생산 대기열](concepts/build-queue.md)

캐리어의 보조 오더 [Training (Subunit)](reference.md#dat-orders-63)은 [Build Queue 1](reference.md#cunit-98)~[Build Queue 5](reference.md#cunit-a0) 가운데 지금 차례 칸(`CUnit+0xA4`가 가리키는 칸)이 빈 칸(`0xE4`)이면 스스로 수리 단계(상태 3)로 들어간다. 원래는 격납고 안 인터셉터를 고치는 단계다.
- 수리 단계는 격납고 안 수([Carrier/Reaver - In Hangar Count](reference.md#cunit-c8))를 보지 않고, 격납고 사슬 첫 칸에서 출발해 다음 칸을 따라간다.
- 사슬에서 현재 [HP](reference.md#cunit-08)가 인터셉터의 [Units.dat - Max HP](reference.md#eud-662350) `[73]` 미만인 첫 유닛 하나에 틱당 `+0.5 HP`(`0x80`)를 더하고, 그 유닛 자기 종류의 최대 체력으로 자른다.
- 사슬에 인터셉터 대신 드라군이나 건물을 걸어 두면 그 유닛들이 고쳐진다. 거리 제한도 없고 자원·일꾼도 쓰지 않는다.
- 캐리어 여러 기가 같은 사슬 첫 칸을 가리키면 회복 속도가 캐리어 수만큼 늘어난다.

### ② 사슬 잇기 — 다음 칸을 쓸 수 있는 유닛만 고른다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

사슬 첫 칸은 캐리어의 [Vulture - Spider Mines](reference.md#cunit-c0) 자리, 다음 칸은 각 노드의 [Building - Addon Building Type](reference.md#cunit-c4) 자리다. 둘 다 종류마다 뜻이 다른 공용 칸이라, 캐리어에게는 격납고 첫 칸, 인터셉터에게는 다음 격납물이 된다.
- 다음 칸을 쓸 때는 노드의 [Unit Type](reference.md#cunit-64)을 인터셉터(`73`)로 바꿔 쓰고 같은 틱에 원래 종류로 되돌린다.
- 매 프레임 노드 목록을 다시 훑어 죽은 노드([Main Order ID](reference.md#cunit-4d) `0` 또는 [Sprite](reference.md#cunit-0c) `0`), 연구·업그레이드·애드온 중인 건물, (켜 둔 경우) 체력이 가득 찬 노드를 빼고 남은 노드끼리 다시 잇는다. 마지막 노드의 다음 칸은 `0`이다.
- 다른 노드를 이을 수 있는 건 다음 칸을 따로 쓰지 않는 유닛뿐이다. 건물은 서플라이 디포, 리파이너리, 배럭, 미사일 터렛, 벙커 다섯 종만 되고, 엔지니어링 베이처럼 연구하는 건물은 다음 칸이 `0`인 꼬리 자리에 하나만 둔다.

```eps
function setNodeNextLink(u, nextPtr) {
    if (isSafeMultiChainNode(u) == 0) return 0; // 다음 칸을 따로 쓰지 않는 노드만
    var origUid = wread(u + 0x64);
    wwrite(u + 0x64, UID_INTERCEPTOR);          // Unit Type: 인터셉터(73)
    dwwrite(u + 0xC4, nextPtr);                 // 다음 칸
    wwrite(u + 0x64, origUid);                  // 같은 틱에 원래 종류로
    return 1;
}
```

### ③ 임계치 다이얼 — 어디까지 고칠지 정하고, 테란 건물 불을 끈다
수리 단계가 기준으로 삼는 값은 노드의 최대 체력이 아니라 인터셉터 최대 체력 한 칸이다. 이 값을 `HP × 256`으로 바꾸면 고치는 기준이 바뀐다.
- 기준을 50 HP로 두면 50 미만인 유닛만 50까지 고치고 나머지는 지나간다. 100으로 올리면 모두 끝까지 고친다. 많이 다친 유닛부터 살리는 응급 분류가 된다.
- 원판 값 `40 HP`(`10240`)는 테란 건물이 불타는 선보다 낮다. 건물을 고치려면 그 건물의 목표 체력 이상으로 올린다.
- 완성된 테란 건물은 표시 체력이 33% 이하면 매 프레임 `20/256 HP`씩 탄다. 캐리어 한 기가 `128/256 HP`씩 고치므로 순수하게 `108/256 HP`씩 오른다.
- 체력을 올리는 엔진 처리가 완성 건물의 손상 그림도 같이 갱신하므로, [Building Overlay State](reference.md#cunit-a7)가 단계별로 올라가며 불길 → 연기 → 깨끗한 건물 순서로 바뀐다.

### ④ 세 겹 잠금 — 격납고 수를 0으로 묶는다
인터셉터 출격, 캐리어가 죽을 때 격납물 연쇄 파괴, `GiveUnits` 때 격납물 동반 이관은 모두 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)·[Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9) 수만큼 도는 반복이다. 두 칸을 `0`으로 잠그면 세 부작용이 한꺼번에 막힌다. 그래서 사슬에 걸린 캐리어가 터지거나 다른 플레이어에게 넘어가도 연결된 아군은 다치지도, 넘어가지도 않는다.

```eps
function initRepairCarrier(carrier) {
    clearBuildQueue(carrier);            // Build Queue 1~5 = 0xE4: 인터셉터 생산 차단, 수리 단계 진입
    dwwrite(carrier + 0xC0, 0);          // 사슬 첫 칸
    dwwrite(carrier + 0xC4, 0);
    bwrite(carrier + 0xC8, 0);           // In Hangar Count
    bwrite(carrier + 0xC9, 0);           // Out Hangar Count
    bwrite(carrier + 0xCA, 0);
    bwrite(carrier + 0xA6, ORDER_TRAIN_FIGHTER); // Secondary Order ID: 63
    return 1;
}
```

매 프레임 대기열 다섯 칸, 두 격납고 수, [Secondary Order ID](reference.md#cunit-a6) `63`을 다시 확인해 풀린 것이 있으면 되돌린다. 초기화 때는 [Building - Larva Spawn Timer](reference.md#cunit-ca) 자리도 `0`으로 비운다.

### ⑤ 숨김 목록 — 맵에서 사라진 캐리어도 계속 고친다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

캐리어는 수송선에 탈 수 없지만, 다른 캐리어의 격납고로는 인터셉터처럼 돌아갈 수 있다. 숨길 캐리어와 같은 자리에 임시 호스트 캐리어를 만들고 다음처럼 잇는다.
- 호스트: [Main Order ID](reference.md#cunit-4d) [Nothing 2 (Normal)](reference.md#dat-orders-23), 다음 칸 = 숨길 캐리어, 바깥 격납고 수 `1`.
- 숨길 캐리어: 사슬 첫 칸 = 호스트, [Main Order State](reference.md#cunit-4e)·[Main Order Timer](reference.md#cunit-54)·[Order Queue Timer](reference.md#cunit-85) `0`, 주 오더 [Return To Parent (Interceptor)](reference.md#dat-orders-69). 둘 다 [Status Flags](reference.md#cunit-dc)에 무적(`0x04000000`)을 켠다.
- 숨길 캐리어는 호스트로 날아가 소리·애니메이션 없이 [Hidden Unit List Head](reference.md#eud-628428)의 숨김 목록으로 옮겨진다. 호스트가 충돌로 밀려나 따라붙어야 하므로 한 기에 35~45프레임쯤 걸린다.
- 숨김 목록에 들어간 것을 확인하면 호스트의 사슬 칸과 격납고 수를 비우고, 호스트 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a) 둘레에서 호스트를 지운다. 숨긴 캐리어는 주 오더를 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 정리한다.

숨김 목록의 유닛도 매 프레임 보조 오더를 돌리므로, 숨긴 캐리어는 보이지 않고 다치지도 않는 채로 사슬 수리를 이어 간다.

```eps
function beginHideCarrier(carrier, hostCarrier) {
    bwrite(hostCarrier + 0x4D, ORDER_NOTHING);   // 호스트: Main Order ID 23
    dwwrite(hostCarrier + 0xC4, carrier);        // 호스트 격납고에 숨길 캐리어를 건다
    bwrite(hostCarrier + 0xC9, 1);               // 호스트 Out Hangar Count = 1
    dwwrite(carrier + 0xC0, hostCarrier);        // 돌아갈 부모 = 호스트
    bwrite(carrier + 0x4E, 0);
    bwrite(carrier + 0x54, 0);
    bwrite(carrier + 0x85, 0);
    bwrite(carrier + 0x4D, ORDER_RETURN_PARENT); // Main Order ID 69
    return 1;
}
```

## 주의 사항
- **임계치 칸은 맵 전체 인터셉터의 최대 체력이다.** 인터셉터 [Units.dat - Max HP](reference.md#eud-662350) `[73]`은 모든 플레이어가 같이 쓰는 전역 표 안의 고정 칸이라, 기준을 올리는 동안 실제 인터셉터의 최대 체력도 같이 바뀐다. 실전 인터셉터와 같이 쓰지 않거나, 다 쓴 뒤 원판 `10240`(`40 HP`)으로 되돌린다.
- **사슬 앞에 최대 체력이 기준보다 낮은 유닛을 두지 않는다.** 그 유닛은 늘 "기준 미만"이라 매 프레임 고쳤다가 잘리기만 반복하고, 뒤의 노드는 영영 차례가 오지 않는다. 최대 체력이 같은 유닛끼리 사슬을 만들거나, 다 나은 노드를 자동으로 빼는 설정을 켠다.
- **연구·업그레이드·애드온 건물은 중간 노드로 쓰지 않는다.** 이 건물들은 일하는 동안 다음 칸 자리에 정수를 써서, 사슬을 따라가다 그 값을 포인터로 읽으면 튕긴다. 꼬리 자리에 하나만 두고, 연구·업그레이드·애드온을 시작하기 직전에 사슬에서 먼저 뗀다.
- **사슬에 넣지 않는 유닛이 있다.** 일꾼, 캐리어, 리버, 인터셉터, 스캐럽, 파일런, 뉴클리어 사일로, 나이더스 커널, 벌처는 노드로 받지 않는다. 수리 캐리어는 대기열을 늘 빈 칸으로 두어 인터셉터를 만들지 못하게 한다.
- **숨기기는 한 기씩, 숨김 목록 진입을 확인한 뒤 호스트를 지운다.** 한 기에 35~45프레임쯤 걸리므로 다음 틱에 바로 지우면 안 된다. 모든 쓰기는 게임 상태라 로컬 분기 밖에서 모든 창이 같이 실행해야 한다.
