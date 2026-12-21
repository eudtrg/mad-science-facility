# 겹친 유닛 중 한 기만 넘기기

## 영상 설명
- `[J]`: 3×3으로 붙어 선 빨간 마린 9기 중 가운데 1기, 모서리 1기, 2기를 동시에 차례로 넘긴 뒤 남은 5기도 한 기씩 넘긴다.
- `[K]`: 마린 5기와 SCV 1기가 한 번에 넘어가고, 다시 누르면 같은 6기가 되돌아온다. 오른쪽에 떨어뜨려 둔 마린 3기는 그대로 남는다.
- `[L]`: 마린 8기를 태운 드랍십을 통째로 넘긴 뒤 바로 내린다.

## 개념
```
 화면 밖 구석의 더미 (대상과 다른 플레이어, 무적, 같은 종류 없음)
   지상 건물  ── 애드온 칸 ──────────────▶ [대상]                    ② 1기
   나이더스   ── 출구 칸 (+ 애드온 칸) ───▶ [대상] ([대상2])          ② 1~2기
   캐리어     ── 격납 머리 ──▶ [n1] ─▶ [n2] ─▶ … (노드마다 다음 칸)   ③ 255 + 255기
   수송선     ── 탑승 칸 8개 ──▶ 승객                                 ④ 8기
        │
        ▼ GiveUnits(1, 더미 종류, 주인, 더미 위 로케이션, 받는 쪽)
 ① 이전 처리 ── 더미를 넘긴 뒤 연결된 유닛도 종류 거름 없이 정식 경로로 넘긴다
        │
        ▼ 같은 틱
   연결 칸 비우기 → 더미를 주인에게 되돌리기
```

### ① 공통 원리 — 더미를 넘기면 연결 칸의 유닛도 따라간다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
`GiveUnits`는 위치와 유닛 종류로만 대상을 고르므로 한 점에 겹친 같은 종류 유닛 중 한 기만 넘기기 어렵다. 그런데 소유권 이전 처리는 더미 본체를 넘긴 뒤 애드온, 나이더스 출구, 격납물, 탑승 승객 같은 연결 유닛을 종류 거름 없이 정식 이전 경로로 함께 넘긴다.
- 이 경로가 선택·부대 해제, 플레이어 유닛 목록 다시 잇기, 보급·통계·시야 갱신, 포탑 보조 유닛([Sub Unit](reference.md#cunit-70)) 동반 이전까지 원판 그대로 처리한다.
- 환영·자원·인터셉터·애드온 거름은 더미 본체에만 걸리고, 연결된 대상은 곧바로 정식 경로를 탄다. 받는 쪽은 P1~P12 모두 된다.
- 이전 처리는 더미의 지금 소유자가 받는 플레이어와 같으면 아무것도 하지 않는다. 그래서 더미 주인에게 넘길 때는 더미를 다른 슬롯으로 한 번 옮긴 뒤 그 슬롯에서 넘긴다.

### ② 방법 A — 건물 애드온 칸과 나이더스 출구 칸
지상 건물 더미는 [Vulture - Spider Mines](reference.md#cunit-c0) 자리(건물에서는 애드온 칸)에, 나이더스 커널은 [Resource - Resource Count](reference.md#cunit-d0) 자리(짝 출구 칸)에 든 유닛을 함께 넘긴다.
- EUD로 쓴 값은 두 칸 모두 그 종류에서 실제 유닛 포인터로 쓰이고, 이전 처리는 두 칸을 지우지 않는다. 그래서 꽂기, 넘기기, 비우기, 되돌리기를 한 틱 안에서 몇 번이고 되풀이할 수 있다.
- 나이더스 커널은 출구 칸과 애드온 칸을 같이 쓰면 한 번에 2기를 넘긴다.

```eps
// 꽂고, 넘기고, 같은 틱에 비우고, 더미를 되돌린다
var srcHolder = holder;
if (dstPlayer == holder) {               // 주인에게 넘길 때는 더미를 bounce로 먼저 옮김
    dwwrite(bldg + 0xC0, 0);
    GiveUnits(1, bldgUid, holder, loc, bounce);
    srcHolder = bounce;
}
dwwrite(bldg + 0xC0, targetPtr);         // 애드온 칸에 대상
GiveUnits(1, bldgUid, srcHolder, loc, dstPlayer);
dwwrite(bldg + 0xC0, 0);                 // 같은 틱에 비움
if (dstPlayer != holder) GiveUnits(1, bldgUid, dstPlayer, loc, holder);
```

### ③ 방법 B — 캐리어 격납 체인으로 최대 510기
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)
캐리어나 리버 더미를 넘기면 안쪽 수([Carrier/Reaver - In Hangar Count](reference.md#cunit-c8))만큼 Vulture - Spider Mines 자리에서, 바깥쪽 수([Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9))만큼 [Building - Addon Building Type](reference.md#cunit-c4) 자리에서 시작해, 노드마다 Building - Addon Building Type 자리의 다음 노드를 따라가며 넘긴다. 안쪽 255기와 바깥쪽 255기로 한 번에 510기까지 된다.
- 노드의 그 자리에 포인터를 쓰려면 쓰는 순간 노드 종류가 인터셉터나 스캐럽이어야 한다. [Unit Type](reference.md#cunit-64)을 `73`(인터셉터)으로 잠깐 바꿔 쓰고 되돌린다.
- 마지막 노드의 다음 칸은 따라가지 않는다.
- 넘긴 뒤 같은 틱에 같은 `73` 바꾸기로 노드의 다음 칸을 되돌린다. 건물과 일꾼은 이 자리에 원래 정수(일꾼은 채취 목표 좌표)가 있어 백업값을 비트 그대로 다시 쓰고, 캐리어류·인터셉터·스캐럽은 원래 포인터를 돌려놓는다.

```eps
// 체인 포인터를 쓰는 순간만 인터셉터(73)로 바꿨다 되돌린다
var origUid = wread(u + 0x64);           // Unit Type
wwrite(u + 0x64, 73);
dwwrite(u + 0xC4, _chainPtr[i + 1]);     // 다음 노드
wwrite(u + 0x64, origUid);
```

### ④ 방법 C — 수송선 탑승 칸
→ 개념 카드: [현재 오더](concepts/current-order.md)
수송선과 벙커는 [Loaded Unit Index 1](reference.md#cunit-b0)부터 8칸에 든 유효한 승객을 함께 넘긴다. 이 칸은 EUD로 읽고 쓸 수 없어서 승객은 원판 탑승 오더([Move/Enter Transport](reference.md#dat-orders-92))로만 태운다.
- 더미로 쓸 수 있는 종류는 [Units.dat - Transport Space Provided](reference.md#eud-660988)가 `1` 이상인 것뿐이다.
- 넘긴 직후 제자리 하차: [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 수송선의 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)를 쓰고, [Order Target Unit](reference.md#cunit-5c)·[Main Order State](reference.md#cunit-4e)·[Main Order Timer](reference.md#cunit-54)·[Order Queue Timer](reference.md#cunit-85)를 `0`으로 비운 뒤 [Main Order ID](reference.md#cunit-4d)에 `111`([Unload Unit (Transport)](reference.md#dat-orders-111))을 쓴다.
- 수송선이 아닌 유닛에 승객을 직접 꽂는 방법은 「11기를 한꺼번에 지지고 빼앗는 중계 유닛」에 따로 있다.

### 원판에서도 함께 넘어가는 것
- 애드온을 짓는 중인 지상 건물은 짓고 있는 미완성 애드온([Unit beingBuilt](reference.md#cunit-ec))을 함께 넘긴다.
- 완성된 정제소·추출장·융화소는 안에서 가스를 캐는 일꾼(그 일꾼의 Order Target Unit이 가스 건물이고 오더가 가스 채취 `83`)을 함께 넘긴다.

## 주의 사항
- **연결 칸은 `GiveUnits` 직후 같은 틱에 비우고, 더미는 무적으로 둔다.** 연결 칸에 포인터가 남은 채 더미가 죽으면, 나이더스는 양쪽 출구 칸을 덮어쓰며 연결된 대상을 같이 죽이고, 건물은 애드온 떼기 처리가 돈다. 대상이 죽거나 유닛 칸이 다시 쓰이면 남은 포인터는 엉뚱한 유닛을 가리킨다. 더미의 [Status Flags](reference.md#cunit-dc)에 `0x04000000`(무적)을 켜 둔다. → 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
- **더미는 대상과 다른 플레이어 소유로, 같은 종류 유닛이 없는 구석에 둔다.** 그래야 `GiveUnits`의 1기 조건이 더미만 잡는다. 캐리어 더미는 인터셉터 없이 둔다. 시연은 서플라이 디포·나이더스 커널·캐리어 더미를 화면 밖 구석에 P8 소유 무적으로 둔다.
- **체인 대상 목록에 같은 유닛을 두 번 넣지 않는다.** 노드의 다음 칸은 넘긴 직후 같은 틱에 원래 값으로 되돌린다.
- **탑승 칸은 원판 오더로만 채운다.** 오버로드는 수송 업그레이드가 있어야 하고, 환영 수송선은 승객을 넘기지 않는다.
- **더미가 오가는 동안 두 플레이어의 보급과 유닛 통계가 같은 틱 안에서 잠깐 바뀌었다가 돌아온다.** 전역 dat 표는 읽기만 한다.
