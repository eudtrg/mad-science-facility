# 자기 유닛끼리 싸우는 내전과 정전

## 영상 설명
- P1의 마린, 시즈 탱크, 포톤 캐논이 초록 선택원을 단 채 서로 쏜다. 화면의 킬 스코어는 +0에서 움직이지 않는다.
- 동맹 칸만 1로 되돌리면 이미 표적을 잡은 마린, 탱크 포탑, 캐논, 벙커 안 마린이 계속 쏜다. 다시 내전을 켰다가 사면을 부르면 모두 바로 멈춘다.
- 미리 열어 둔 동맹 창이 칸을 1로 덮어쓰는 상황을 세 번 흉내 내도 매번 다시 내전 상태로 잠긴다.

## 개념
```
 ① 자기 동맹 칸 0     ── 동맹 표의 p→p 칸만 0으로 쓰면 p의 유닛이 같은 주인 유닛을 적으로 본다
        │                 소유자는 그대로라 초록 원·시야·인구·승패 조건이 안 바뀐다
        ▼ 내전 중
 ② 매 프레임 다시 잠그기 ── 미리 열어 둔 동맹 창이 그 줄 12칸을 덮어도 다음 프레임에 0으로 되돌린다
        │
        ▼ 끝낼 때
 ③ 칸만 되돌리면 안 멈춘다 ── 이미 표적을 잡은 유닛은 동맹을 다시 보지 않고 계속 쏜다
        │
        ▼
 ④ 한 번에 사면       ── SetAllianceStatus(CurrentPlayer, Enemy) 한 번이 유닛 목록을 돌며 표적을 비운다
```

### ① 자기 동맹 칸 0 — 같은 주인 유닛을 적으로 보게 한다
[Player Alliances](reference.md#game-e544)는 플레이어마다 12칸씩, 칸마다 1바이트인 전역 12×12 표다. 플레이어 p가 자기 자신을 보는 칸은 그 표 안의 고정 위치 `0x58D634 + p*12 + p`다.
- 표준 `SetAllianceStatus` 액션은 대상이 현재 플레이어 자신이면 이 칸 쓰기를 건너뛴다. 그래서 일반 트리거로는 자기 진영에 적대를 걸 수 없고, 메모리에서 이 한 바이트를 직접 `0`으로 써야 한다.
- 쓰는 순간 p의 모든 유닛이 같은 주인의 다른 유닛을 적으로 본다. 자동 교전은 물론, 자기 유닛 위에 커서를 올리면 빨간 커서가 뜨고 우클릭으로 직접 공격할 수도 있다.
- [Player ID](reference.md#cunit-4c)는 건드리지 않으므로 초록 선택원, 시야, 인구, 승패 조건이 그대로다.
- 처치 점수([Score Kill Total](reference.md#game-2e14))와 피격 경고는 공격자와 피해자의 소유자가 다를 때만 돈다. 동족끼리 죽여도 점수가 오르지 않고 경고음도 울리지 않는다.
- 자동 교전 탐색은 첫 단계에서 후보가 자기 자신(같은 유닛 칸)이면 뺀다. 일반 유닛과 최소 사거리 64픽셀이 있는 시즈 모드 탱크는 자기를 쏘지 않는다.

```eps
const ALLIANCE_MATRIX = 0x58D634; // 전역 Player Alliances 표 시작 (12×12, 칸당 1바이트)
const PLAYER_TYPE     = 0x57EEE8; // 전역 플레이어 정보 표의 슬롯 종류 칸 (36바이트 간격)

function isHumanSlot(p) {
    if (p >= 8) return 0;
    if (bread(PLAYER_TYPE + p * 36) != 2) return 0; // 2 = 사람
    return 1;
}

function enableCivilWar(p) {
    if (isHumanSlot(p) == 0) return 0;
    bwrite(ALLIANCE_MATRIX + p * 12 + p, 0); // 자기 자신 칸만 0
    return 1;
}
```

### ② 매 프레임 다시 잠그기 — 동맹 창 막기
동맹 창(미니맵 위 왼쪽 단추)은 열릴 때의 12칸을 그대로 보낸다. 내전 전에 열어 둔 창에서 확인을 누르면 자기 칸이 열 때의 값으로 돌아가므로, 내전이 켜져 있는 동안 매 프레임 자기 칸에 `0`을 다시 쓴다. 내전 중에 연 창으로는 새 동맹이 맺어지지 않는다.

### ③ 칸만 되돌리면 안 멈춘다 — 이미 잡은 표적
→ 개념 카드: [현재 오더](concepts/current-order.md)

자기 칸을 `1`로 되돌려도 교전이 바로 멈추지 않는다. 사람 플레이어 유닛의 공격 유지 처리는 이미 [Order Target Unit](reference.md#cunit-5c)에 표적을 잡은 상태에서는 동맹 표를 다시 보지 않는다. 그래서 마린, 시즈 탱크 포탑, 포톤 캐논, 벙커 안 마린이 잡고 있던 아군을 계속 쏜다.

### ④ 한 번에 사면 — 동맹 트리거 한 번으로 표적을 비운다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

자기 칸을 `1`로 되돌린 뒤 `setcurpl(p)`로 현재 플레이어를 p로 두고 `SetAllianceStatus(CurrentPlayer, Enemy)`를 한 번 부른다.
- 액션 안에서 대상이 `CurrentPlayer`면 동맹 표를 한 바이트도 쓰지 않고 그 분기를 빠져나온다. 그 뒤 이어지는 플레이어 유닛 목록 정리와 로컬 화면 갱신만 돈다.
- 플레이어 유닛 목록에는 일반 유닛뿐 아니라 시즈 탱크 포탑 같은 [Sub Unit](reference.md#cunit-70)과 벙커 안 승객도 모두 이어져 있다.
- 그래서 무기 표적 오더([Attack Unit (Normal)](reference.md#dat-orders-10), [Attack In Range](reference.md#dat-orders-11), [Attack (Subunit)](reference.md#dat-orders-22), [Attack (Building)](reference.md#dat-orders-19), [Guard (Bunker)](reference.md#dat-orders-5))를 하던 유닛 전부의 표적이 트리거 루프 없이 한 번에 `0`으로 비워진다.

```eps
function endCivilWarWithAmnesty(p) {
    if (isHumanSlot(p) == 0) return 0;
    bwrite(ALLIANCE_MATRIX + p * 12 + p, 1); // 자기 칸 되돌리기
    const cp = getcurpl();
    setcurpl(p);
    SetAllianceStatus(CurrentPlayer, Enemy); // 동맹 칸은 안 쓰고 표적 정리만 돈다
    setcurpl(cp);
    return 1;
}
```

## 주의 사항
- **그 플레이어의 모든 유닛에 걸린다.** 전역 동맹 표의 자기 칸 하나를 바꾸므로 일부 유닛만 내전시킬 수는 없다. DAT 표는 건드리지 않는다.
- **사면 호출의 대상은 `CurrentPlayer`로 둔다.** `CurrentPlayer`면 두 번째 인자가 `Enemy`든 `AlliedVictory`든 동맹 칸을 쓰지 않는다. 다른 플레이어 번호를 넣으면 그 플레이어와의 동맹 칸이 바뀔 수 있다.
- **사람 슬롯(P1~P8, 슬롯 종류 `2`)에만 쓴다.** 컴퓨터 슬롯은 적 탐색에서 자기 슬롯을 빼지 않아 자기 기지와 영역을 공격 목표로 잘못 잡는다. 슬롯 종류는 [Player Type](reference.md#player-08)으로 확인한다.
- **내전 중 아군 우클릭은 공격으로 바뀐다.** 수송선·벙커 탑승, SCV 수리, 메딕 치료가 공격 오더에 가로채이므로 단축키 `L`, `R`, `H`로 직접 지정해야 한다. `Shift+Tab` 팀 색 모드에서도 미니맵의 자기 유닛 점은 색이 바뀌지 않는다.
- **최소 사거리 0인 포탑 유닛은 자기 차체를 쏠 수 있다.** 탱크 모드 시즈 탱크와 골리앗은 포탑과 차체가 다른 유닛 칸이라 포탑이 자기 차체를 표적으로 잡는다. 사면을 부르면 이 표적도 같이 풀린다. 반대로 Hold Position 상태의 유닛은 무기 표적 오더로 치지 않아 사면 정리에서 빠지므로, 대기·공격·포탑·벙커 오더 상태에서 쓴다.
