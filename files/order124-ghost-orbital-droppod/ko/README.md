# 고스트 레이저로 부르는 궤도 드롭포드

## 영상 설명
가운데에 핵 사일로를 단 사령부와 고스트가 있고, 오른쪽에 적 분대가 있다.

- 고스트를 고르고 `[N]`으로 빨간 점을 찍으면 "Nuclear launch detected" 경보와 함께 아군 울트라리스크가 위로 솟아 사라졌다가, 빨간 점 위에서 수직으로 내려와 살아서 착지한다.
- `[J]`로 탑재체를 바꾸면 적의 무적 아콘이 같은 길로 끌려 올라갔다가 가운데로 떨어진다.
- 한 번 더 `[J]`를 누르면 스파이더 마인이 올라갔다가 적 분대 위로 내려와 핵폭발을 일으키고, 분대가 모두 쓰러진다.

## 개념
```
 ① 사일로 장전   ── 사일로 생산 칸에 아무 유닛을 적고 오더 124를 걸면 2틱 만에 "핵"으로 무장한다
        │
        ▼ 고스트가 [N]으로 조준
 ② 핵 발사 오더   ── 탑재 유닛이 오더 125를 받는다: 경보 → 이륙 → 숨김 → 상공 320px에서 강하
        │            일반 유닛은 신호 하나를 대신 넣어 줘야 강하로 넘어간다
        ▼
 ③ 착지 갈래      ── 목표 36px 안에서 대기로 바꾸면 살아서 착지 / 스파이더 마인은 그대로 핵폭발
        │
        ▼
 ④ 연결 끊김      ── 다시 내려오기 전에 고스트가 죽으면 무적이어도 탑재 유닛이 궤도에서 죽는다
```

### ① 사일로 장전 — 아무 유닛이나 핵이 된다
→ 개념 카드: [생산 대기열](concepts/build-queue.md), [현재 오더](concepts/current-order.md)
핵 사일로([Terran Nuclear Silo](reference.md#dat-units-108))의 오더 124([Idle (Nuclear Silo)](reference.md#dat-orders-124))는 [Unit beingBuilt](reference.md#cunit-ec)에 적힌 유닛의 종류도 소유자도 보지 않는다.
- 1틱에 그 유닛을 사일로의 탑재 칸([Resource - Resource Count](reference.md#cunit-d0))과 탑재 유닛의 [Connected Unit](reference.md#cunit-80)으로 서로 잇는다.
- 2틱에 완성 상태만 보고 [Silo - Ready](reference.md#cunit-d4)를 `1`로 켠다.
- 장전 전에 탑재 유닛의 [Status Flags](reference.md#cunit-dc)에서 `0x1000`(중단 금지)을 끈다. 지금 오더가 중단 불가([Orders.dat - Can Be Interrupted](reference.md#eud-665040)가 `0`)이면 중단 가능한 오더 107([Hold Position (Normal)](reference.md#dat-orders-107))로 바꿔 둔다. 스파이더 마인의 기본 오더 20([Script (Spider Mine)](reference.md#dat-orders-20))이나 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))은 중단 불가라, 그대로 두면 핵 발사 오더가 바로 걸리지 않는다.

```eps
// 사일로 silo에 아무 유닛 payload를 핵으로 장전
dwwrite(payload + 0xDC, dwread(payload + 0xDC) & 0xFFFFEFFF); // 중단 금지 해제
if (bread(0x665040 + bread(payload + 0x4D)) == 0) {           // 중단 불가 오더면
    bwrite(payload + 0x4E, 0);
    bwrite(payload + 0x4D, 107);                              // Hold Position
}
dwwrite(silo + 0xEC, payload);  // Unit beingBuilt = 탑재 유닛
bwrite(silo + 0x4E, 0);
bwrite(silo + 0x4D, 124);       // Idle (Nuclear Silo): 2틱 장전
```

### ② 핵 발사 오더 — 이륙, 숨김, 수직 강하
고스트가 오더 128([Attack Ground (Nuke)](reference.md#dat-orders-128))로 조준하면 엔진이 무장된 사일로를 찾아 그 탑재 유닛에 그대로 오더 125([Attack (Nuke)](reference.md#dat-orders-125))를 건다. 고스트는 오더 129([Nuke Track (Ghost)](reference.md#dat-orders-129))로 빨간 점을 붙든다.
- 단계 0~2: 경보를 울리며 북쪽으로 이륙한 뒤 탑재 유닛을 숨김 목록에 숨긴다.
- 단계 3: 워프인 애니메이션을 돈다.
- 단계 4: [Order Signal](reference.md#cunit-4f)의 `0x02`를 기다렸다가 목표 320px 상공으로 순간이동한다.
- 단계 5: 남쪽으로 수직 강하한다.
- 일반 유닛은 워프인 애니메이션이 이 신호를 보내지 않는다. [Main Order State](reference.md#cunit-4e)가 `3`이나 `4`인 순간을 잡아 `4`로 쓰고 Order Signal에 `0x02`를 더하면, 대기나 바위 없이 바로 강하로 들어간다.
- 지상 유닛이 건물과 지형을 넘도록 이륙(단계 0~2)과 강하(단계 5) 동안 Status Flags에 `0x04`(공중)를 잠시 켠다.

```eps
// 매 프레임: 오더 125 단계 3·4를 잡아 강하 신호를 대신 넣는다
const st = bread(payload + 0x4E);
if (st <= 2 || st == 5) dwwrite(payload + 0xDC, dwread(payload + 0xDC) | 0x04); // 공중 통과
if (st == 3 || st == 4) {
    bwrite(payload + 0x4E, 4);
    bwrite(payload + 0x4F, bread(payload + 0x4F) | 2); // sigorder 2
}
```

### ③ 착지 갈래 — 살아서 내리거나, 핵으로 터지거나
- **생존 착지**: 강하(단계 5) 중 목표 36px 안에 들어오면 원래 지상 유닛은 공중 비트를 끄고, 고스트와 탑재 유닛의 Connected Unit을 `0`으로 비운 뒤 오더 2([Guard (Normal)](reference.md#dat-orders-2))로 바꾼다. 애니메이션 13과 자폭을 건너뛰고, 고스트의 빨간 점이 바로 사라지며 `[N]` 버튼이 돌아온다.
- **핵 스파이더 마인**: 스파이더 마인([Spider Mine](reference.md#dat-units-13))은 원판 iscript가 이동과 애니메이션 13(`castspell` → `sigorder 1`)을 모두 갖고 있다. 단계 5에서 6으로 그대로 넘어가 오더 125의 무기 [Nuclear Missile](reference.md#dat-weapons-31)을 터뜨리고 깔끔하게 자폭한다. flingy는 건드리지 않는다.
- 핵의 중심부 기본 피해는 `500`과 대상의 (최대 체력 + 최대 보호막) × 2/3을 내림한 값 중 큰 값이다. 시연에서는 적 5기가 모두 쓰러졌다.
- **적 납치**: 적 유닛을 실은 동안에는 오더 125의 Can Be Interrupted를 `0`으로 두어 적 플레이어가 명령으로 끊지 못하게 하고, 착지 뒤 `1`로 되돌린다. 비행 중에는 고스트의 `[Cancel Nuke]`도 먹히지 않는다.

### ④ 연결 끊김 — 무적도 뚫는 궤도 즉사
다시 내려오기 전에 고스트가 죽으면 궤도 연결이 끊기면서, 무적 플래그와 상관없이 탑재 유닛이 궤도에서 죽는다. 무적 보스를 끌어올린 뒤 고스트를 처형하면 그대로 처치된다.

## 주의 사항
- **장전이 끝나면 바로 사일로를 비운다.** 오더 124는 무장 뒤에도 사람 소유 사일로를 오더 124에 남겨 둔다. Silo - Ready가 `1`이 되는 즉시 사일로의 Unit beingBuilt를 `0`으로, 오더를 23으로 바꾼다. 그러지 않으면 3틱째에 다시 장전하면서 발사 뒤 탑재 유닛의 고스트 연결을 덮어쓴다.
- **중단 금지 비트와 중단 불가 오더를 풀고 장전한다.** `0x1000`이 켜져 있거나 오더가 중단 불가이면 오더 125가 바로 걸리지 않는다.
- **사일로는 사령부에 붙여 소유를 잡는다.** 사일로만 만들면 중립(P12)이 된다. 사일로를 먼저 만들고 사령부([Terran Command Center](reference.md#dat-units-106))를 만들면 엔진이 붙이면서 P1 소유로 넘긴다.
- **장전 중 탑재 유닛이 먼저 죽으면 사일로 칸을 직접 비운다.** 엔진은 원래 핵일 때만 정리하므로, 매 프레임 사일로의 Resource Count와 Silo - Ready를 `0`으로 비우는 가드를 둔다.
- **적 납치 때 바꾸는 1바이트는 모든 핵 발사가 같이 쓴다.** 그동안 모든 플레이어의 핵 발사가 취소 불가가 되므로 착지 직후 `1`로 되돌린다. 이 밖의 전역 표는 바꾸지 않는다.
