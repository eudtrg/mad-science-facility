# 엔지니어링 베이 세 채 동시 업그레이드

## 영상 설명
- 1막(원판): 1번 베이가 보병 무기 1단계를 시작하면 2번 베이를 골랐을 때 같은 버튼이 보이지 않는다.
- 2막: 사이언스 퍼실리티가 하나도 없는데 세 베이가 1·2·3단계를 함께 돌리고, 아래 마린의 공격력 표시가 6 → 6+1 → 6+2 → 6+3으로 오른다.
- 3막: 세 채가 돌던 중 1·2번 베이를 부수면, 남은 3번 베이가 끝나는 순간 무기가 0에서 3으로 바로 뛴다. 이어서 두 채를 돌리다 2번을 취소해도 자원이 늘지 않는다.

## 개념
```
 ① 진행 비트 풀기    ── 플레이어·업그레이드별 진행 중 비트를 0으로 내린다
        │               → 다른 베이에도 버튼이 남고, 현재 단계 0 기준으로 선행 건물 검사를 건너뛴다
        ▼ 원판 버튼으로 시작할 때마다
 ② 목표 단계 나눠 주기 ── 새로 시작한 베이에 Upgrade Level을 1, 2, 3 순서로 적는다
        │
        ▼ 각 베이가 따로 시간을 줄이다 끝나면
 ③ 적힌 단계로 올리기 ── 끝난 베이에 적힌 단계로 플레이어 단계를 곧장 올린다
        │
 ④ 경제 가드         ── 차액 선결제, 취소·파괴 환불 정산, 최대 단계 예약 뒤 다시 잠그기
```

### ① 진행 비트 풀기 — 버튼과 선행 건물 검사를 연다
→ 개념 카드: [명령 카드](concepts/button-set.md)
업그레이드 버튼 조건은 먼저 [BW Upgrade In Progress](reference.md#game-102f0)에서 그 플레이어의 해당 업그레이드 비트가 0인지 본다. 이 칸은 전역 게임 구조체 안의 고정 표로, 플레이어마다 8바이트(`0x58F3E0` + 플레이어 × 8)에 업그레이드 번호당 1비트씩 들어 있다. 원판에서는 한 건물이 시작하면 이 비트가 켜져 다른 건물의 버튼이 바로 사라진다.
- 그다음 현재 업그레이드 단계([SC Upgrades Researched (0-45)](reference.md#game-e1c0))에 따라 선행 건물을 본다. 현재 단계가 0인 채로 비트만 내려 두면 2단계 이상에 필요한 사이언스 퍼실리티 검사 분기를 건너뛴다.
- 그래서 원판 버튼 클릭 그대로 여러 건물에서 같은 업그레이드를 이어서 시작할 수 있다. 업그레이드 오더를 직접 넣지 않고 플레이어의 클릭만 감지한다.
- 비트를 내린 뒤에는 소유자 화면에서만 [Selection Status Refresh Flag](reference.md#eud-59723c)를 `1`로 써서 놀고 있는 베이의 버튼을 바로 다시 켠다.

```eps
// 소유자 화면에서만 상태창 갱신 플래그를 켠다 (공유 게임 상태는 바꾸지 않음)
function refreshLocalUiForOwner(owner) {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    if (getcurpl() == owner) {
        bwrite(0x59723C, 1);   // 전역 Selection Status Refresh Flag
    }
    setcurpl(cp);
}
```

### ② 목표 단계 나눠 주기 — 베이마다 다른 단계
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
매 프레임 각 베이의 진행 업그레이드 번호 칸([Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9), 쉬고 있으면 `61`)을 읽어, 플레이어가 원판 버튼으로 새로 시작한 베이를 찾는다. 이 칸은 종류에 따라 뜻이 바뀌는 공유 칸이라 건물에서는 업그레이드 번호로 쓰인다.
- 새로 시작한 베이의 [Building - Upgrade Level](reference.md#cunit-cd)에 지금까지 예약된 최고 단계 + 1을 적는다. 첫 베이 1, 둘째 2, 셋째 3이 된다.
- [Building - Upgrade Level](reference.md#cunit-cd)은 바로 앞 [Scarab/Interceptor - In Hangar](reference.md#cunit-cc)와 붙어 있으므로 반드시 1바이트(`bwrite`)로만 쓴다.
- 관전자 생산 탭은 업그레이드 번호가 아니라 유닛마다 고유한 32비트 핸들로 등록·제거하므로, 세 채가 함께 표시되고 끝난 건물 하나만 정확히 빠진다.

```eps
// 베이의 목표 단계를 1바이트로만 쓴다 (바로 앞 칸을 건드리지 않음)
function writeUpgradeTargetTier(bldg, tier) {
    bwrite(bldg + 0xCD, tier);   // Building - Upgrade Level
}
```

### ③ 적힌 단계로 올리기 — 남은 한 채가 0에서 3으로
→ 개념 카드: [피해 배율과 방어·업그레이드 계산](concepts/damage-armor.md)
원판 업그레이드 오더([Is Performing Upgrade](reference.md#dat-orders-76))는 건물마다 [Building - Upgrade/Research Time](reference.md#cunit-c6)을 따로 줄이고, 끝나면 현재 단계에 1을 더하는 게 아니라 그 건물의 [Building - Upgrade Level](reference.md#cunit-cd)에 적힌 값으로 플레이어 단계를 곧장 올린다.
- 세 채가 함께 돌면 먼저 끝나는 베이부터 1, 2, 3단계가 차례로 반영된다.
- 1·2번 베이가 중간에 부서져도, 3단계를 적어 둔 3번 베이가 끝나는 순간 업그레이드가 0에서 3으로 바로 뛴다. 올라간 단계는 실제 피해에도 그대로 반영되어 마린 한 발 피해가 `6`에서 `9`가 된다.

### ④ 경제 가드 — 자원 복사와 증발을 막는다
엔진의 업그레이드 시작은 시작 시점 현재 단계의 비용만 빼지만, 취소(100%)와 파괴(75%) 환불은 끝나는 시점 현재 단계의 비용으로 돌려준다. 단계별 비용은 [Upgrades.dat - Mineral Cost Base](reference.md#eud-655740) + 단계 × [Upgrades.dat - Mineral Cost Factor](reference.md#eud-6559c0)이고, 가스는 [Upgrades.dat - Gas Cost Base](reference.md#eud-655840)와 [Upgrades.dat - Gas Cost Factor](reference.md#eud-6557c0)로 같게 계산한다.
- 목표 단계 `k`를 적는 틱에 차액 `(k - 1 - 현재 단계) × 인자`를 [Player Minerals](reference.md#game-00)·[Player Gas](reference.md#game-30)에서 바로 뺀다. 자원이 모자라면 그 베이에는 현재 단계를 적어 거부하고, 엔진이 다음 틱에 관전자 탭까지 정리한 뒤 환불한다.
- 취소·파괴 때는 엔진이 돌려준 금액과 실제로 낸 원금 기준 금액의 차이를 정산해 순이익을 0으로 맞춘다. 보병 무기 세 단계를 한꺼번에 돌리면 정확히 광물 525·가스 525가 든다.
- 앞선 베이가 끝나면 엔진이 진행 비트를 0으로 내린다. 최대 단계까지 예약이 끝난 상태라면 바로 1로 다시 잠근다. 안 그러면 버튼이 다시 떠서 넷째 베이가 시작했다가 환불 없이 증발한다.
- 시연은 진행 속도를 위해 [Building - Upgrade/Research Time](reference.md#cunit-c6)을 낮추기만 한다. 2막은 120·168·216프레임, 3막은 110·150·170과 48·220·240프레임으로 줄인다.

## 주의 사항
- **쓰는 칸마다 범위를 지킨다.** 전역 데이터 표(Upgrades.dat, [s_button Offset](reference.md#eud-5187e8) 등)는 한 바이트도 고치지 않는다. [BW Upgrade In Progress](reference.md#game-102f0)와 [Player Minerals](reference.md#game-00)·[Player Gas](reference.md#game-30)는 플레이어별로 나뉜 공유 상태라 모든 창에서 같은 프레임에 같은 값을 쓴다. [Selection Status Refresh Flag](reference.md#eud-59723c)(전역 고정 주소 `0x59723C`)는 로컬 상태창 갱신 전용이라 소유자 화면에서만 `1`을 쓴다. 그래야 모든 플레이어와 관전자 창에서 동기가 유지된다.
- **남은 시간은 줄이기만 한다.** 진행바가 `원판 총 시간 - 남은 시간`을 부호 없이 계산하므로, [Building - Upgrade/Research Time](reference.md#cunit-c6)을 현재 단계 원판 총 시간([Upgrades.dat - Time Base](reference.md#eud-655b80) + 단계 × [Upgrades.dat - Time Factor](reference.md#eud-655940))보다 크게 올리면 안 된다.
- **업그레이드 중인 건물을 `GiveUnits`로 넘기면 진행이 취소되고 비용이 옛 소유자에게 돌아온다.** 환불은 넘기는 시점의 단계로 계산되므로 경제 가드로 차액을 정산한다. 오더 `76`을 직접 써서 시작한 건물은 넘기면 게임이 꺼진다.
- **업그레이드는 원판 버튼으로만 시작한다.** [Is Performing Upgrade](reference.md#dat-orders-76) 오더를 직접 넣지 않는다.
- **경제 가드는 늘 켜 둔다.** 가드를 끄면 고단계 예약을 취소할 때 자원이 불어나고, 최대 단계 뒤에 시작한 베이가 환불 없이 증발한다.
