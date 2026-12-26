# 클릭 안 해도 늘 떠 있는 체력바

## 영상 설명
- `[J]`: 아무것도 누르지 않았는데 SCV·드랍십·사이언스 베슬 위에 선택원 없는 체력·에너지 막대가 뜬다. 유닛이 움직이고 체력·에너지가 바뀌어도 막대가 따라오고, 다른 유닛을 골라 조종하는 동안에도 남아 있다.
- `[K]`: 같은 적 플레이어의 메딕 세 기 가운데 하나는 빨강, 하나는 노랑 선택원과 체력바가 생기고 나머지 하나는 그대로다. 다른 유닛을 골라도 표시가 유지된다.
- `[L]`: 모든 표시를 안전하게 지우고 처음으로 돌아간다.

## 개념
```
 ① 동맹 갱신 순회   ── 로컬 선택 배열의 남의 유닛마다 선택원 + 실시간 막대를 새로 붙인다
        │ 내 유닛은 건너뛰므로 잠깐 중립(P12)에게 넘겨 둔다
        ▼
 ② 무적 비트       ── 무적 비트가 켜진 채 선택이 풀리면 선택원만 지우고 막대는 남긴다
        │ 소유자에게 돌려주는 순간 그 해제 경로를 탄다
        ▼
 ③ 개체별 적 색    ── 한 프레임에 선택 칸을 A → B → 0으로 바꾸며 동맹 값을 바꿔 색을 새긴다
```

### ① 동맹 갱신 순회 — 클릭 없이 막대를 붙인다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
`SetAllianceStatus`가 보는 사람(로컬 플레이어) 시점에서 실행되면, 엔진은 12바이트 동맹 색표를 고친 뒤 [Current Player Selection](reference.md#eud-6284b8)에 든 남의 유닛들을 돌며 선택원과 실시간 체력·에너지 막대 이미지를 새로 붙인다.
- 보는 사람의 화면에서만 로컬 선택 배열 첫 칸에 대상 유닛을 넣고 나머지 11칸을 비운 뒤 [Selection Status Refresh Flag](reference.md#eud-59723c)를 `1`로 둔다. 보는 사람 판정은 [Local Nation ID](reference.md#eud-512684)로 한다.
- 자기 소유 유닛은 이 순회에서 빠진다. 그래서 아군 유닛은 0단계에 `GiveUnits`로 잠깐 P12에게 넘겨 남의 유닛으로 만들고, 1단계에 [Player Alliances](reference.md#game-e544)의 현재 P12 동맹 값을 그대로 다시 적용한다.

```eps
// 보는 사람 화면에서만 로컬 선택 배열을 이 유닛 하나로 만든다
function setLocalSelectionSingle(viewer, u) {
    if (bread(0x512684) == viewer) {                 // Local Nation ID
        dwwrite(0x6284B8, u);                        // Current Player Selection 첫 칸
        for (var i = 1; i < 12; i += 1) dwwrite(0x6284B8 + i * 4, 0);
        if (u != 0) bwrite(0x59723C, 1);             // 상태창 선택 사본 갱신
    }
    return 1;
}
```

### ② 무적 비트 — 선택원만 벗겨 낸다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
선택 해제 루틴은 [Units.dat - Advanced Flags](reference.md#eud-664080)의 무적 비트(`0x20000000`)가 꺼져 있으면 체력 막대와 선택원을 모두 지운다. 켜져 있으면 선택원만 지우고 스프라이트 선택 비트를 끄며, 체력·에너지 막대 이미지는 건드리지 않는다.
- 2단계에서 그 유닛 종류의 무적 비트를 한 프레임 켜고, 로컬 선택을 다시 그 유닛으로 맞춘 뒤 `GiveUnits`로 원래 주인에게 돌려준다. 소유가 바뀌며 해제 경로를 타서 선택원만 벗겨진다.
- 남은 막대 이미지는 유닛 포인터를 들고 있어 이동, [HP](reference.md#cunit-08), [Energy](reference.md#cunit-a2) 변화를 계속 따라간다.
- 3단계에서 무적 비트를 끄고 로컬 선택을 비운다. 유닛 하나에 4프레임이 걸린다.

```eps
function stepFriendlyRinglessHpBar(step, viewer, u, unitType, owner, workLoc) {
    if (step == 0) {                                 // 잠깐 중립에게
        setLocAroundUnit(workLoc, u, 24);
        GiveUnits(1, unitType, owner, workLoc, P12);
    } else if (step == 1) {                          // 막대 붙이기
        setLocalSelectionSingle(viewer, u);
        refreshAllianceSame(viewer, P12);
    } else if (step == 2) {                          // 무적 비트 켠 채 돌려주기
        SetMemoryXEPD(EPD(0x664080) + unitType, SetTo, 0x20000000, 0x20000000);
        setLocalSelectionSingle(viewer, u);
        setLocAroundUnit(workLoc, u, 24);
        GiveUnits(1, unitType, P12, workLoc, owner);
    } else {                                         // 정리
        SetMemoryXEPD(EPD(0x664080) + unitType, SetTo, 0, 0x20000000);
        clearLocalSelection(viewer);
    }
}
```

### ③ 개체별 적 색 — 한 프레임에 줄지어 새긴다
동맹 갱신도, 플레이어 클릭으로 선택을 바꾸는 루틴도 지금 로컬 선택 배열에 든 포인터만 해제하고 갱신한다. 배열에서 빠진 유닛의 선택원과 막대는 아무도 건드리지 않는다.
- 같은 프레임에 첫 칸을 유닛 A로 두고 그 적과의 동맹을 적(빨강)으로, 유닛 B로 바꾸고 동맹(노랑)으로, 마지막에 `0`으로 비우고 원래 적 동맹으로 되돌린다.
- 같은 적 플레이어 소속이어도 개체마다 다른 색 선택원과 체력바가 남고, 각인이 끝나면 매 프레임 갱신할 필요가 없다.

## 주의 사항
- **무적 비트는 그 종류 전체가 같이 쓴다.** [Units.dat - Advanced Flags](reference.md#eud-664080)는 전역 표라 2단계 한 프레임 사이에 새로 생기거나 변신한 같은 종류 유닛은 무적으로 남는다. 3단계에서 바로 `0`으로 되돌린다.
- **로컬로 쓸 것과 공유로 쓸 것을 나눈다.** [Player Alliances](reference.md#game-e544) 갱신, `GiveUnits`, Advanced Flags 쓰기는 모든 플레이어가 같이 도는 구간에서 하고, [Current Player Selection](reference.md#eud-6284b8)과 [Selection Status Refresh Flag](reference.md#eud-59723c) 쓰기만 [Local Nation ID](reference.md#eud-512684) 가드 안에 둔다. 2인 이상 멀티플레이는 시연에서 다루지 않았다.
- **붙이는 동안 오더와 선택이 바뀐다.** P12 왕복으로 대상 유닛의 기존 오더가 대기로 초기화되고, 붙이는 동안 플레이어가 골라 둔 선택이 덮인다.
- **색을 새긴 적 유닛은 지우기 전에 먼저 정리한다.** 아군 쪽은 2단계에서 스프라이트 선택 비트가 `0`이 되어 그냥 죽거나 지워져도 안전하다. 적 쪽은 선택 비트가 `1`로 남아, 로컬 선택 배열이 빈 채 제거·사망·소유 변경을 겪으면 선택 배열을 줄여 복사하는 길이가 언더플로해 바로 튕긴다. 각인한 적 유닛을 없애거나 전투로 죽게 두기 전에 반드시 한 프레임짜리 해제(무적 비트 끄기 → 로컬 선택 → P12 왕복 → 선택 비우기)를 거치고, 2단계 `GiveUnits` 직전의 로컬 선택 다시 쓰기도 빼지 않는다.
- **로컬 선택 배열에 `0`을 쓰면 읽기가 굳는다.** 그 칸에 `0`을 쓴 뒤에는 EUD 포인터 처리기가 그 칸 읽기를 계속 `0`으로 돌려준다. 실제 플레이어 클릭은 쓰지 않은 동기 선택 배열 [Player 1 Selection Group](reference.md#eud-6284e8)에서 읽는다.
