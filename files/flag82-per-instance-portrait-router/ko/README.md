# 마린마다 다른 초상화

## 영상 설명
왼쪽은 P1 창, 오른쪽은 P2 창이다. 똑같은 마린 6기와 원판 파이어뱃 1기를 차례로 클릭한다.

- 파이어뱃은 두 창 모두 원판 파이어뱃 초상화다.
- 마린을 하나씩 고르면 P1 창에는 다크 아콘, 커세어, 카카루, 라그나사우르, 우르사돈, 9번 깃발이, P2 창에는 같은 마린에 커세어, 우라즈, 칼리스, 다크 아콘, 5번 깃발, 9번 깃발이 뜬다. 클릭하는 순간 바로 바뀌고 대사 초상화도 그대로 움직인다.

## 개념
```
 Units.dat - Portrait = 82 (깃발 초상화)
        │ 그 종류의 개체를 고르거나 클릭할 때
        ▼
 그 개체 스프라이트의 Player ID (색 칸 0~11)
        ├─ 0~7  ─▶ Player Color IDs[칸] = 값        ← 화면에서만 읽는 표 (창마다 달라도 됨)
        │            ├ 값 0      → 82 + 칸  = 82~89   깃발 1~8
        │            └ 값 1~11   → 98 + 값  = 99~105  다크 아콘 · 커세어 · 카카루 · 라그나사우르
        │                                              · 우르사돈 · 우라즈 · 칼리스
        │                                    106~109  깃발 9~12
        └─ 8~11 ─▶ 98 + 칸 = 106~109                  깃발 9~12
```

### ① 깃발 초상화 82 — 개체를 보고 초상화를 고른다
대상 유닛 종류의 [Units.dat - Portrait](reference.md#eud-662f88)를 `82`로 바꾼다. 초상화 번호가 `82`이고 고른 유닛이 살아 있으면, 엔진의 초상화 해석 함수는 소유자 [Player ID](reference.md#cunit-4c)가 아니라 그 개체 스프라이트의 [Player ID](reference.md#csprite-0a)(0~11)를 읽는다.
- 칸이 0~7이면 [Player Color IDs](reference.md#game-10352)의 그 칸을 본다. 값이 `0`이면 `82 + 칸`(깃발 1~8)을, 0이 아니면 하한 검사 없이 `98 + 값`을 돌려준다.
- 그래서 값 1~7은 99~105번, 곧 브루드워 초상화 7종(다크 아콘, 커세어, 카카루, 라그나사우르, 우르사돈, 우라즈, 칼리스)을 연다. 값 8~11은 106~109번(깃발 9~12)이다.
- 칸이 8~11이면 표를 거치지 않고 106~109번(깃발 9~12)으로 바로 간다.

```eps
const UNIT_PORTRAIT  = 0x662F88; // Units.dat - Portrait, 유닛 종류당 2바이트
const COLOR_PORT_MAP = 0x58F442; // Player Color IDs 0~7칸, 칸당 1바이트

function setUnitPortraitSlot(u, slot) {     // 모든 클라이언트가 같이 부른다
    if (u == 0 || slot >= 12) return 0;
    if (dwread(u + 0x08) == 0 || bread(u + 0x4D) == 0) return 0;
    const spr = dwread(u + 0x0C);
    if (spr == 0) return 0;
    bwrite(spr + 0x0A, slot);               // 스프라이트 Player ID = 색 칸
    return 1;
}

function setSlotPortraitCode(slot, code) {  // 12 이상은 게임을 튕긴다
    if (slot >= 8 || code >= 12) return 0;
    bwrite(COLOR_PORT_MAP + slot, code);
    return 1;
}
```

### ② 고를 때 바로 계산 — 같은 종류라 다시 안 불러오는 문제를 피한다
[Units.dat - Portrait](reference.md#eud-662f88)를 매 프레임 바꿔 끼우는 방식은 클릭 순간 이전 초상화가 먼저 올라가고, 엔진이 "이전과 같은 유닛 종류"로 보고 다시 불러오기를 건너뛰기 쉽다.
- `82`는 선택·클릭 대사 처리가 그 순간 개체의 [Player ID](reference.md#csprite-0a)와 [Player Color IDs](reference.md#game-10352)를 직접 조합한다. 매 프레임 감시나 깜빡임 없이 클릭하는 순간 맞는 초상화가 뜬다.

### ③ 창마다 다른 초상화 — 색 매핑 표는 화면에서만 읽힌다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

[Player Color IDs](reference.md#game-10352)는 전투·이동·유닛 그리기에서 읽지 않고, 초상화 패널과 게임이 끝난 뒤 점수 화면 막대 색만 본다.
- 스프라이트 [Player ID](reference.md#csprite-0a)만 모든 클라이언트가 같이 쓰면, 매핑 표는 [Local Nation ID](reference.md#eud-512684)로 창마다 다르게 써도 게임이 갈리지 않는다.
- 칸 8~11이 가는 106~109번은 110 미만이라 대기 초상화와 대사 초상화 모두 정상으로 돈다.

## 주의 사항
- **매핑 값 12 이상은 게임을 바로 튕긴다.** [Player Color IDs](reference.md#game-10352) 0~7칸(또는 [Player Color Mapping](reference.md#game-12c) 0~7칸)에 12 이상을 쓰면 초상화 번호가 110 이상이 된다. 대사 초상화 경로가 문자열 포인터 표 뒤쪽의 확률 바이트를 포인터로 읽어 튕긴다. 칸과 값 모두 12 미만으로 막는다.
- **스프라이트 Player ID는 모든 클라이언트가 같이 쓴다.** 이 값은 중립 판정 등 게임 계산에도 쓰인다. 창마다 다르게 쓰는 것은 매핑 표뿐이고, 로컬로 쓴 매핑 값을 동기 트리거 조건으로 읽지 않는다.
- **바꾸는 표는 전역이다.** [Units.dat - Portrait](reference.md#eud-662f88)는 그 유닛 종류 전체에, 매핑 표 0~7칸은 그 칸을 쓰는 모든 개체에 걸린다.
- **스프라이트 Player ID는 팀 색도 바꾼다.** 칸을 바꾼 개체는 그 칸의 색으로 보인다. `GiveUnits`로 P1~P8에 넘기면 새 소유자 색으로 다시 맞춰져 초상화도 바뀐다. 매핑 표는 게임이 끝난 뒤 점수 화면 막대 색에도 쓰이므로 끝나기 전에 `0`으로 되돌린다.
- **고를 수 있는 초상화는 원판 19종뿐이다.** `portdata.dat` 쪽을 늘려도 엔진에 이어지지 않는다. `Transmission`, `TalkingPortrait` 트리거 액션은 유닛 포인터가 없어 `82` 기본 깃발만 나온다.
