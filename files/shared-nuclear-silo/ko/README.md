# 동맹 핵 사일로를 빌려 쓰는 고스트

## 영상 설명
왼쪽에 P2 사령부와 핵 사일로, 가운데에 사일로가 없는 P1 고스트, 오른쪽에 P3 표적 기지가 있다. 화면 글씨는 연결 상태, P1 사일로 수(`0`), 남은 표적 수다.

- 연결하지 않은 동안에는 P1 사일로가 0개라 핵 발사가 막힌다(`Launch: BLOCKED`).
- `[J]`로 P2 사일로를 P1 목록에 연결하고 `[K]`로 발사를 지시하면, 파란 P2 사일로에서 핵이 솟고 P1 고스트가 조준한 P3 기지에 떨어진다.
- `[L]`은 사일로를 원래 P2 목록으로 되돌리고 무대를 다시 세운다.

## 개념
```
 firstPlayerUnit[P1] ──▶ [P1 센티널(불사)] ⇄ [P2 사일로] ⇄ [P1 고스트] ⇄ …
                                              ▲ 주인(Player ID)은 P2 그대로
 firstPlayerUnit[P2] ──▶ … (사일로가 잠시 빠진 P2 목록)

 ① 사일로 탐색    ── 고스트 주인의 목록을 돌며 종류 108 + 장전만 본다. 사일로 주인은 안 본다
        │            핵 조준 오더 · [N] 버튼 · AI 핵 판정이 같은 탐색을 쓴다
 ② 트리거 발사    ── 고스트의 현재 오더를 Attack Ground (Nuke)로 바꾼다
        ▼ 발사 확정
 ③ 발사와 분리    ── 사일로 칸을 비우고 탄두와 고스트를 서로 잇는다. 그 뒤로 사일로와 무관
 ④ 센티널 뒤 이식 ── 목록 머리가 아니라 불사 유닛 뒤에 끼워야 사일로가 죽어도 안전하다
```

### ① 사일로 탐색 — 주인을 보지 않고 장전만 본다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
엔진의 장전 사일로 탐색은 고스트의 [Player ID](reference.md#cunit-4c)로 [firstPlayerUnit[0..11]](ref:eud-6283f8)에서 그 플레이어 목록의 머리를 꺼내 [Next Player Unit](reference.md#cunit-6c)을 따라 돈다. 각 유닛에서 [Unit Type](reference.md#cunit-64)이 `108`(핵 사일로)인지와 [Silo - Ready](reference.md#cunit-d4)가 `0`이 아닌지만 본다.
- 후보 사일로의 주인이 고스트와 같은지는 보지 않는다. 그래서 P1 목록에 끼운 P2 사일로가 그대로 선택된다.
- 고스트의 [Attack Ground (Nuke)](reference.md#dat-orders-128) 오더, 명령 카드의 `[N]` 핵 발사 버튼 조건, AI 핵 발사 판정이 모두 이 탐색을 부른다. 연결 전에는 결과가 0이라 오더가 바로 대기로 취소되고, 연결 직후에는 트리거 발사와 손으로 누르는 `[N]`이 함께 된다.

### ② 트리거 발사 — 고스트의 현재 오더를 핵 조준으로 바꾼다
→ 개념 카드: [현재 오더](concepts/current-order.md)
트리거로 쏠 때는 고스트의 현재 오더를 핵 조준으로 바로 바꾼다. 착탄 좌표는 고스트 시야 안쪽이어야 한다.

```eps
// 고스트에게 좌표 (x, y) 핵 조준 지시
function orderNukeStrike(ghost, x, y) {
    wwrite(ghost + 0x58, x);    // Order Target X
    wwrite(ghost + 0x5A, y);    // Order Target Y
    dwwrite(ghost + 0x5C, 0);   // Order Target Unit: 지점 조준
    bwrite(ghost + 0x4E, 0);    // Main Order State: 첫 단계
    bwrite(ghost + 0x85, 0);    // Order Queue Timer: 9프레임 주기를 기다리지 않음
    bwrite(ghost + 0x4D, 128);  // Main Order ID: Attack Ground (Nuke)
    return 1;
}
```
[Order Queue Timer](reference.md#cunit-85)를 `0`으로 두면 오더가 9프레임 주기를 기다리지 않고 바로 돈다.

### ③ 발사와 분리 — 주인을 가리지 않고, 발사 순간 사일로와 끊긴다
발사가 확정되면 엔진은 사일로의 [Resource - Resource Count](reference.md#cunit-d0) 자리(장전된 탄두)와 [Silo - Ready](reference.md#cunit-d4)를 바로 `0`으로 비우고, 핵탄두에 [Attack (Nuke)](reference.md#dat-orders-125), 고스트에 [Nuke Track (Ghost)](reference.md#dat-orders-129)를 넣은 뒤 둘의 [Connected Unit](reference.md#cunit-80)을 서로 잇는다.
- 두 오더 모두 탄두와 고스트의 주인이 같기를 요구하지 않는다.
- 사일로와의 연결은 발사 순간 끊어진다. 그래서 날아가는 도중 사일로를 원래 P2 목록으로 되돌려도 핵은 취소되지 않고 그대로 떨어진다.

### ④ 센티널 뒤 이식 — 목록 머리에 두지 않는다
유닛이 죽을 때의 목록 정리는 [Previous Player Unit](reference.md#cunit-68)이 `0`이 아니면 이웃 칸끼리 이어 준다. 하지만 목록 머리는 `firstPlayerUnit[그 유닛의 주인]`이 그 유닛일 때만 고친다.
- P2 사일로를 P1 목록 맨 앞(앞 칸 `0`)에 두면, 사일로가 죽을 때 P2 목록 머리만 비교하므로 P1 목록 머리에 해제된 칸이 남아 게임이 꺼진다.
- 대상 플레이어의 화면 밖 불사 센티널 바로 뒤(사일로의 앞 칸 = 센티널)에 끼우면, 장전된 사일로가 파괴돼도 안의 탄두 정리와 목록 분리가 모두 안전하게 끝난다.

```eps
// 사일로를 원래 목록에서 뺀 뒤 대상 플레이어 센티널 바로 뒤에 끼운다
    unlinkPlayerUnit(silo);
    const oldNext = dwread(sentinel + 0x6C);
    dwwrite(silo + 0x68, sentinel);   // Previous Player Unit = 센티널 (0이 아님)
    dwwrite(silo + 0x6C, oldNext);    // Next Player Unit
    if (oldNext != 0) dwwrite(oldNext + 0x68, silo);
    dwwrite(sentinel + 0x6C, silo);
```
- 되돌릴 때는 사일로를 빼서 진짜 주인([Player ID](reference.md#cunit-4c)) 목록의 머리에 다시 꽂는다. 자기 주인 목록의 머리라 죽어도 엔진이 머리를 바르게 고친다.
- 끼우기 전에 사일로와 센티널이 살아 있는지, 사일로 주인과 대상 플레이어가 다른지, 센티널이 정말 대상 플레이어 목록에 있는지 확인한다.

## 주의 사항
- **플레이어별 목록은 모든 플레이어가 같이 쓰는 동기 상태다.** [firstPlayerUnit[0..11]](ref:eud-6283f8)은 전 플레이어 공용 시뮬레이션 목록이므로, 연결과 복원은 모든 클라이언트에서 같은 동기 트리거로 실행한다.
- **연결된 동안 사일로는 대상 플레이어 목록에 있는 것처럼 다뤄진다.** 미니맵 점이 P1 색으로 보이고, 로케이션 없는 전역 `KillUnit`·`RemoveUnit(..., P2)` 트리거는 그 사일로를 건너뛴다. `KillUnitAt`·`RemoveUnitAt`처럼 위치를 지정하는 트리거는 공간 색인으로 정상 탐지한다. 되돌리면 미니맵 색과 전역 트리거 탐지가 바로 원래대로 돌아온다.
- **소유권을 바꾸거나 리셋하기 전에 반드시 되돌린다.** 남의 목록 맨 앞에 있는 사일로는 넘긴 뒤에도 그 목록에 남아 사일로가 부서질 때 게임이 꺼진다. 사일로를 넘기거나 맵 리셋에서 전역 `RemoveUnit`을 부르기 전에 원래 주인 목록으로 먼저 돌려놓는다.
- **기법 자체는 전역 DAT를 건드리지 않는다.** 시연 무대만 반복해서 보기 쉽게 P2 핵탄두 생산 시간·비용을 줄이고 고스트 소총을 비웠다.
