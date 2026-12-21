# 기함 캐리어 하나로 움직이는 혼성 함대

## 영상 설명
- `[J]`: 기함 캐리어 하나에 엮인 공중 혼성 함대 24기가, 기함에 표적을 한 번 주자 곧바로 전원 같은 표적을 친다. 표적이 터지면 추가 클릭 없이 다음 적으로 화력이 옮겨 가 세 표적을 잇달아 잡는다.
- `[K]`: 기술 연구가 하나도 없는 상태에서 기함을 한 번 지목하자 영웅 배틀크루저(히페리온)의 야마토 포와 영웅 하이 템플러(태사다르)의 사이오닉 스톰이 함께 나간다.
- `[L]`: 교전 중 사슬 가운데 팔로워 다섯 기가 격추돼도 다시 내린 명령이 문제없이 전달되고, 이어서 기함이 터져도 남은 함대는 그대로 살아 있다.

## 개념
```
 기함 캐리어   안쪽 격납고 머리 = 0 · 안쪽 수 = 0 · 바깥 수 = 1
   바깥 격납고 머리 ──▶ 팔로워1 ──▶ 팔로워2 ──▶ … ──▶ 팔로워24 ──▶ 0

 ① 사슬 엮기       ── 팔로워마다 다음 팔로워를 적어 목록 하나로 잇는다
        │
        ▼ 기함에 캐리어 공격 오더
 ② 사슬 중계       ── 사거리 검사 전에 사슬 전원에게 각자의 공격 오더와 기함 표적을 넘긴다
 ③ 자동 연쇄       ── 표적이 죽으면 기함 주변 8타일 안의 다음 적에게 다시 중계
 ④ 영웅 주문       ── 공격 오더 자리에 주문을 넣은 영웅은 연구 없이 함께 쏜다
 ⑤ 안전 장치       ── 죽은 팔로워 끊기 · 기함 폭사 구명 · 넘기기 전 해제 · 지상 높이
```

### ① 사슬 엮기 — 캐리어의 바깥 격납고를 함대 목록으로 쓴다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

캐리어에서 [Building - Addon Building Type](reference.md#cunit-c4) 칸은 밖에 나간 격납물 사슬의 머리다. 이 칸이 첫 팔로워를, 각 팔로워의 같은 칸이 다음 팔로워를 가리키고 마지막은 `0`으로 끝낸다.
- 기함의 안쪽 격납고는 비운다. 캐리어에서 안쪽 머리인 [Vulture - Spider Mines](reference.md#cunit-c0)와 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)를 `0`으로 두고, [Build Queue 1](reference.md#cunit-98)부터 다섯 칸을 `228`로 비워 인터셉터 사출·생산·격납 수리 경로를 막는다.
- [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9)는 사슬이 비어 있지 않은 동안 `1`로 둔다.
- 팔로워의 칸을 쓸 때는 같은 트리거 안에서 [Unit Type](reference.md#cunit-64)을 인터셉터(`73`)로 잠깐 바꿔 쓰고 바로 되돌린다.
- 그 칸을 자기 용도로 쓰는 유닛은 받지 않는다. 일꾼, 건물, 캐리어·간트리서, 리버·워브링어, 인터셉터, 스캐럽, 파일런, 핵, 라바, 알, 고치, 럴커 알이다.
- 엔진의 사슬 순회에는 개수 제한이 없고, 스크립트는 기함 하나에 최대 64기까지 엮는다. 시연은 24기다.

```eps
// 팔로워 u의 다음 칸을 쓴다: 같은 틱 안에서 인터셉터로 바꿨다가 되돌린다
function writeChainNext(u, nextPtr) {
    if (isAliveUnit(u) == 0) return 0;
    var origUid = wread(u + 0x64);
    wwrite(u + 0x64, UID_INTERCEPTOR);
    dwwrite(u + 0xC4, nextPtr);
    wwrite(u + 0x64, origUid);
    return 1;
}
```

### ② 사슬 중계 — 기함 하나에 내린 명령이 전원에게 간다
→ 개념 카드: [현재 오더](concepts/current-order.md)

기함의 [Order Target Unit](reference.md#cunit-5c)에 표적을, [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)에 표적 좌표를 넣고 [Main Order State](reference.md#cunit-4e)·[Main Order Timer](reference.md#cunit-54)·[Order Queue Timer](reference.md#cunit-85)를 `0`으로 맞춘 뒤 [Main Order ID](reference.md#cunit-4d)에 [Attack (Carrier)](reference.md#dat-orders-53)를 넣는다.
- 이 오더는 표적이 유효한지만 보고, 사거리 검사보다 먼저 바깥 격납고 중계를 한 번 부른다.
- 중계는 사슬 머리부터 끝까지 개수나 거리 제한 없이 돌며 팔로워마다 그 종류의 [Units.dat - Attack Unit Order](reference.md#eud-663320)와 기함 표적을 넘긴다. 레이스는 일반 공격, 영웅은 그 자리의 주문 오더를 받는다.
- 다 넘기면 기함은 [Attack Unit (Carrier)](reference.md#dat-orders-56)로 바뀐다. 플레이어는 평소처럼 기함 캐리어를 우클릭하거나 어택땅하면 된다.

```eps
function issueArmadaAttack(target, autoChain) {
    var st = dwread(flagship + 0xDC);
    if (autoChain != 0) dwwrite(flagship + 0xDC, st | ST_AUTO_TARGET);
    else dwwrite(flagship + 0xDC, st & ST_CLEAR_AUTO);
    dwwrite(flagship + 0x5C, target);                // 표적
    wwrite(flagship + 0x58, wread(target + 0x28));
    wwrite(flagship + 0x5A, wread(target + 0x2A));
    bwrite(flagship + 0x4E, 0);
    bwrite(flagship + 0x54, 0);
    bwrite(flagship + 0x85, 0);
    bwrite(flagship + 0x4D, ORDER_CARRIER_ATTACK);   // 53
    return 1;
}
```

### ③ 자동 연쇄 — 표적이 죽으면 다음 적으로
[Attack Unit (Carrier)](reference.md#dat-orders-56)는 안쪽과 바깥 격납고 수의 합이 `0`이 아닐 때 유지된다. 바깥 수를 `1`로 두는 이유다.
- 기함 [Status Flags](reference.md#cunit-dc)의 자동 표적 비트 `0x08000000`이 켜진 채 표적이 죽으면, 엔진이 기함 주변 탐색 반경(사람 캐리어 기준 바깥 거리 256픽셀, 8타일) 안에서 다음 적을 찾아 중계를 다시 부른다.
- 순수 우클릭처럼 이 비트가 `0`이면 표적이 죽어도 다시 중계하지 않는다. 스크립트는 명령을 내릴 때 이 비트를 켜고 끄는 것을 직접 정한다.

### ④ 영웅 주문 — 연구 없이 함께 쏜다
주문 오더 처리는 [SC Technologies Researched (0-23)](reference.md#game-de54) 연구 표를 보지 않고 [Energy](reference.md#cunit-a2), 사거리, 재사용 대기, 대상 조건만 본다.
- 영웅 종류의 [Units.dat - Attack Unit Order](reference.md#eud-663320)를 [Use Ability (Yamato Gun)](reference.md#dat-orders-113)나 [Use Ability (Psionic Storm)](reference.md#dat-orders-142)로 바꿔 두면, 기함 중계로 이 주문을 받아 연구 없이 쏜다.
- 바꾸는 것은 [Units.dat - Advanced Flags](reference.md#eud-664080)에 영웅 비트 `0x40`이 있는 종류만 허용한다. 일반 종류를 바꾸면 컴퓨터 유닛까지 마구 주문을 쓴다. 다 쓰면 원래 값(일반 공격 [Attack Unit (Normal)](reference.md#dat-orders-10))으로 되돌린다.

### ⑤ 안전 장치 — 격추·폭사·양도·지상 유닛
- **죽은 팔로워 끊기**: 일반 유닛은 죽어도 격납고 사슬에서 저절로 빠지지 않는다. 매 프레임 트리거 실행 초입에서 죽은 팔로워를 빼고 사슬을 다시 이어야 빈 스프라이트를 읽고 게임이 꺼지는 일이 없다.
- **기함 폭사 구명**: 캐리어가 죽으면 밖에 나간 격납물에 자폭 타이머가 걸린다. 바깥 수를 실제 팔로워 수 이하인 `1`로 두면 타이머는 선두 한 기에만 걸리고, 기함이 죽은 프레임에 그 팔로워의 [Remove Timer](reference.md#cunit-110)를 `0`으로 지워 살린다.
- **넘기기 전 해제**: 기함을 `GiveUnits`로 넘기기 직전에 사슬을 먼저 끊는다. 안 끊으면 선두 팔로워의 소유권까지 같이 넘어간다.
- **지상 유닛 높이**: 원판 높이 16으로 태어난 기함이 지상 유닛을 중계하면 자식의 스프라이트 높이가 15로 오르고, `MoveUnit` 같은 이동 초기화를 거치면 [Movement State](reference.md#cunit-97)가 공중 이동(`7`)으로 바뀌어 물과 절벽 위를 난다. 지상 병력을 엮을 기함은 캐리어의 [Units.dat - Elevation Level](reference.md#eud-663150)을 `5`로 바꾼 틱에만 만들고(자식 높이 4) 같은 틱에 16으로 되돌린다.

## 주의 사항
- **바꾸는 표 두 개는 모든 플레이어가 같이 쓴다.** 캐리어 높이와 공격 오더 표는 그 종류 전체에 걸린다. 높이는 기함을 만드는 그 틱에만 바꾸고, 공격 오더는 영웅 종류에만 바꿨다가 끝나면 전부 되돌린다.
- **사슬 정리는 매 프레임 트리거보다 먼저 돌린다.** 한 프레임이라도 죽은 팔로워가 사슬에 남아 있으면 중계가 그 유닛을 읽다 게임이 꺼진다.
- **바깥 격납고 수는 실제 팔로워 수보다 크게 쓰지 않는다.** 사슬이 비면 바로 `0`으로 내린다. 크게 남기면 기함이 죽을 때 게임이 꺼진다.
- **그 칸을 따로 쓰는 유닛은 엮지 않는다.** 위 거부 목록의 유닛을 엮으면 그 유닛 본래의 연결이 깨진다.
- **멀티플레이에서는 모든 플레이어에게 같이 도는 트리거에서 쓴다.** 두 창 멀티플레이에서 어긋남 없이 돌았고, SD·HD 화면 모두 같다.
