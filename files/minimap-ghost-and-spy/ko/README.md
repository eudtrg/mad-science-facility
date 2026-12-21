# 미니맵에서 사라지거나 아군으로 보이는 적

## 영상 설명
화면에 P2 울트라리스크 분대 셋이 있다. 왼쪽은 그대로, 가운데는 레이더 고스트, 오른쪽은 미니맵 스파이가 된다.

- `[J]`: 가운데 분대 점이 미니맵에서 사라지고, 오른쪽 분대 점은 P1 아군색(초록)으로 바뀐다. 화면에서는 세 분대 모두 그대로 P2 색이다.
- `[K]`: 로케이션 없는 `KillUnit`(P2 울트라리스크)을 실행하면 왼쪽 4기만 죽고 가운데·오른쪽 8기는 살아남는다.
- `[L]`: 원래 목록으로 되돌리면 미니맵 점이 다시 모두 파랑이 된다. 다시 `[J]`를 누르면 똑같이 된다.

## 개념
```
 firstPlayerUnit[P1] → [P1 센티널(무적)] → [P2 스파이] → [P1 유닛] → …
 firstPlayerUnit[P2] → [P2 유닛] → [P2 유닛] → …
                        [P2 고스트]  어느 목록에도 없음        (Player ID는 모두 P2 그대로)

 ① 미니맵       ── 플레이어 목록을 따라가며 목록 주인 색으로 점을 찍는다
 ② 글로벌 처치  ── 로케이션 없는 KillUnit·RemoveUnit도 같은 목록만 훑는다
 ③ 사망 정리    ── 목록 머리는 Player ID 기준으로만 고친다 → 스파이는 센티널 뒤에 붙인다
```

### ① 미니맵 색은 목록이 정한다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
미니맵은 플레이어 번호 `11..0` 순서로 [firstPlayerUnit[0..11]](ref:eud-6283f8)에서 시작해 [Next Player Unit](reference.md#cunit-6c)을 따라 유닛을 그린다. 다른 플레이어 차례는 그 목록 번호의 팀·플레이어 색을 루프에 들어가기 전에 한 번만 정하고, 로컬 플레이어 차례는 자기 목록을 마지막에 아군색(초록)으로 덧그린다. 세 경로 모두 유닛마다 [Player ID](reference.md#cunit-4c)를 다시 보지 않는다.
- 목록에서 뺀 유닛(레이더 고스트)은 미니맵에서 사라진다.
- 로컬 플레이어 목록에 넣은 적 유닛(미니맵 스파이)은 아군색 점으로 찍힌다. P3·P4 같은 다른 플레이어 목록에 넣으면 그 플레이어 색으로 위장된다.
- 소유자는 그대로라 화면에서는 적 색으로 보이고 아군을 공격한다.

```eps
// 레이더 고스트: u를 지금 연결된 플레이어 목록에서 뗀다
function unlinkFromPlayerList(u) {
    const prev = dwread(u + 0x68);                          // Previous Player Unit
    const next = dwread(u + 0x6C);                          // Next Player Unit
    if (prev != 0) dwwrite(prev + 0x6C, next);
    else {
        for (var q = 0; q < 12; q++) {                      // 머리였으면 목록 머리를 다음으로
            if (dwread(0x6283F8 + q * 4) == u) dwwrite(0x6283F8 + q * 4, next);
        }
    }
    if (next != 0) dwwrite(next + 0x68, prev);
    dwwrite(u + 0x68, 0);
    dwwrite(u + 0x6C, 0);
}
```

### ② 글로벌 처치를 피한다 — 위치 처치는 그대로 걸린다
로케이션 없는 글로벌 `KillUnit`·`RemoveUnit`은 `firstPlayerUnit[player]` 목록만 훑으며 각 노드의 [Player ID](reference.md#cunit-4c)가 그 플레이어인지 본다.
- 목록에서 빠진 고스트는 어느 목록에도 없으니 걸리지 않는다.
- P1 목록에 들어간 P2 스파이는 `KillUnit(P2)`에서는 P2 목록에 없어서, `KillUnit(P1)`에서는 Player ID가 P2라서 양쪽 모두 걸리지 않는다.
- 반면 로케이션을 주는 `KillUnitAt`·`RemoveUnitAt`은 공간 색인으로 유닛을 찾으므로 고스트와 스파이도 정상으로 처치·제거한다.

### ③ 무적 센티널 뒤에 붙인다 — 사망 정리가 머리를 못 고치는 경우
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
유닛이 죽거나 사라질 때 엔진 정리는 [Previous Player Unit](reference.md#cunit-68)이 `0`이 아니면 앞 노드의 다음 칸을 이어 주지만, 목록 머리는 `firstPlayerUnit[그 유닛의 Player ID]`가 자기일 때만 고친다. P2 유닛을 P1 목록 맨 앞(이전 칸 `0`)에 두면, 죽을 때 P1 목록 머리에 해제된 칸이 남아 튕긴다.
- 그래서 스파이는 늘 P1 무적 센티널 바로 뒤에 붙여 이전 칸이 `0`이 되지 않게 한다. 센티널은 살아 있고, [Status Flags](reference.md#cunit-dc)의 무적 비트(`0x04000000`)가 켜져 있고, 자기 소유자 목록에 들어 있는지 확인한 뒤 쓴다.
- 새 유닛은 `firstPlayerUnit[소유자]` 맨 앞에 들어가므로, P1 유닛이 새로 생기고 죽어도 센티널 뒤 스파이의 조건은 깨지지 않는다.
- 목록 머리 칸은 올바른 유닛 시작 주소나 `0`만 받는 검사를 거치고, 이전·다음 칸은 한쪽씩 따로 써진다. 되돌릴 때는 이미 그 목록에 있는지 먼저 보고(중복으로 앞에 넣으면 순환이 생긴다) 양쪽 링크를 함께 고쳐 원래 소유자 목록 머리에 다시 넣는다.

```eps
// 미니맵 스파이: 무적 센티널 sent 바로 뒤에 u를 끼운다 (u의 이전 칸이 0이 되지 않게)
function spliceBehindSentinel(sent, u) {
    if (sent == u || isValidSentinel(sent) == 0) return 0;
    unlinkFromPlayerList(u);
    const oldNext = dwread(sent + 0x6C);   // 센티널의 Next Player Unit
    dwwrite(u + 0x68, sent);
    dwwrite(u + 0x6C, oldNext);
    if (oldNext != 0) dwwrite(oldNext + 0x68, u);
    dwwrite(sent + 0x6C, u);
    return 1;
}
```

## 주의 사항
- **모든 플레이어가 같은 프레임에 부른다.** 전역 데이터 표는 고치지 않고, 전역 쓰기는 모든 플레이어가 함께 쓰는 [firstPlayerUnit[0..11]](ref:eud-6283f8)(전역 고정 주소 `0x6283F8`)뿐이다. 플레이어 목록은 게임 진행 공유 상태이므로 반드시 동기 분기에서 같은 프레임에 호출한다.
- **센티널은 화면 밖 무적 유닛으로 계속 둔다.** 스파이가 뒤에 매달린 채 센티널이 죽거나 사라지면, 뒤따르던 다른 플레이어 유닛이 목록 머리(이전 칸 `0`)로 올라가 그 유닛이 죽을 때 튕긴다.
- **넘기거나 글로벌 제거하기 전에 원래 목록으로 되돌린다.** `GiveUnits`, 글로벌 `RemoveUnit`·`KillUnit` 대상으로 돌리거나 유닛을 정리하기 전에는 먼저 원래 소유자 목록 머리에 다시 넣는다.
- **원래 미니맵에 안 나오는 유닛이 있다.** 보조 유닛, 함정·문 등(`203..213`), 다크 스웜(`202`), 디스럽션 웹(`105`)은 원래 미니맵에 그려지지 않는다. 반면 맵 리빌러(`101`)는 점을 찍으므로, 시야용 맵 리빌러를 목록에서 떼면 시야는 그대로 두고 미니맵 점만 없앨 수 있다.
