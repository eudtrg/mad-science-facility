# 혼자서도 시작되는 유즈맵 대기실

## 영상 설명
왼쪽에 P1 수비대(마린, 시즈 탱크), 오른쪽에 숨은 P8의 스폰 지점(비컨)이 있다. 위쪽 글씨는 P8의 슬롯 유형(`1`), 대기실 표시(`0`), 자동으로 생긴 P8 유닛 수(`0`)다.

- `[J]`: 숨은 P8이 저글링 4기와 히드라 2기를 만들어 P9에게 넘기고, 이 웨이브가 수비대를 공격한다.
- `[K]`: 울트라리스크 1기와 히드라 4기의 보스 웨이브가 같은 방식으로 나와 수비대로 진격한다.

## 개념
```
 CHK (대기실에서 이미 읽힘)
   맵 A  OWNR = [6,6,6,6,6,6,6,1, 0,0,0,0]   P1~P7 사람 + P8 숨김 컴퓨터(01)
         SIDE[7] = 0 / 1 / 2                 종족 고정 (5 사용자 선택 금지)
   맵 B  OWNR = [6,6,6,6,6,6,6,6, 5,0,0,0]   P1~P8 사람 + P9 컴퓨터

 ① 대기실 슬롯 판별 ── 유형 6·5·3·4·7만 보임 → 01인 P8은 세력 목록에서 빠진다
    시작 인원 검증   ── 슬롯 0~7에서 유형 1·2·5를 센다 → 사람 1 + P8 = 2, 혼자 시작
 ② 종족 5 함정      ── 사용자 선택 종족이면 UMS에서도 타운홀 + 일꾼 4기가 생긴다
 ③ 맵 B             ── 싱글 검사는 12칸을 다 봐 P9를 상대로 인정, 로드 때 P9~P12는 지워진다
 ④ 숨은 P8 공장     ── CreateUnit(P8) → GiveUnits(P9) → 공격 오더
```

### ① 숨김 컴퓨터 슬롯 — 대기실엔 안 보이고 인원엔 들어간다
→ 개념 카드: [CHK 청크와 맵 로드 순서](concepts/chk-chunks.md)
멀티플레이(배틀넷·LAN)에서 8슬롯 전부 사람인 채로 혼자 시작하는 건 엔진의 두 제약 때문에 안 된다. 대신 맵 A처럼 8번 슬롯의 `OWNR`을 `01`(숨김 컴퓨터)로 둔다.
- 대기실 슬롯 판별은 소유자 유형 `6`, `5`, `3`, `4`, `7`만 참으로 보고 `1`에는 거짓을 돌려준다. 그래서 P8의 [Player's Force](reference.md#game-e4c0) 표시 칸과 세력 배정이 비고, 대기실 Force 1~4 목록에는 P1~P7만 보인다.
- 게임 시작 인원 검증은 슬롯 0~7에서 유형이 `1`, `2`, `5`인 슬롯을 모두 센다. 사람 1명(유형 `2`)과 숨김 컴퓨터 P8(유형 `1`)이 합계 2를 채우므로 배틀넷과 LAN 모두에서 혼자 시작이 바로 열린다.
- 게임 안에서는 [Human ID](reference.md#player-00)로 시작하는 플레이어 표에서 P8의 [Player Type](reference.md#player-08)이 `1`인지로 확인한다.

### ② 종족 고정 — 사용자 선택이면 기지가 생긴다
맵 로더는 슬롯 종족이 `5`(사용자 선택)이면 UMS 모드라도 종족을 무작위(`0`/`1`/`2`)로 바꾸면서 타운홀 1채와 일꾼 4기, 모두 5기를 자동으로 만든다. 그래서 숨김 컴퓨터 P8의 `SIDE[7]`은 `0`(저그), `1`(테란), `2`(프로토스) 중 하나로 고정한다.
- 게임 안에서는 P8의 [Race](reference.md#player-09)가 `5`가 아닌지, [All Unit Counts Table](reference.md#game-3234)의 P8 합계가 `0`인지로 확인한다.

```eps
// 맵 A 불변량: 숨김 컴퓨터 · 종족 고정 · 대기실 비표시 · 숨김 슬롯 1개
function auditHiddenP8SoloConfig() {
    if (getPlayerType(7) != 1) return 0;       // Player Type: 숨김 컴퓨터(01)
    if (getPlayerRace(7) == 5) return 0;       // Race: 사용자 선택이면 자동 스폰
    if (getLobbySlotVisible(7) != 0) return 0; // Player's Force 표시 칸
    if (countHiddenCompSlots() != 1) return 0; // OWNR=01 슬롯은 하나만
    return 1;
}
```

### ③ 8인 사람 + P9 컴퓨터 — 멀티 풀방과 싱글 테스트 겸용
맵 B처럼 `OWNR`을 `[6,6,6,6,6,6,6,6,5,0,0,0]`으로 두면 멀티에서는 2~8인 사람 방을 그대로 쓴다.
- 싱글 커스텀 맵 검사는 `OWNR` 12바이트를 모두 보므로 `OWNR[8]=05`를 컴퓨터 상대로 인정해, 1인 테스트에서 상대가 부족하다는 경고를 통과한다.
- 실제 게임 로드 때는 로더가 슬롯 8~11의 소유자를 `0`으로 지우므로, 멀티 2~8인과 싱글 1인 모두 시작하자마자 승패가 나지 않고 정상으로 진행된다.

### ④ 숨은 P8 공장 — 만들고 넘기고 진격시킨다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)
숨은 P8에는 자동 유닛이 없으므로 `CreateUnit(P8)`로 만든 유닛을 바로 `GiveUnits(P9)`로 넘겨 PvE 진영으로 쓴다.
- 먼저 [Player Alliances](reference.md#game-e544)에서 P9의 자기 동맹을 켜고, P9과 P1~P7을 서로 적대로 둔다.
- 만든 유닛은 [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)와 [Order Target Unit](reference.md#cunit-5c)을 수비대 대장으로 두고, [Main Order State](reference.md#cunit-4e)를 `0`, [Main Order ID](reference.md#cunit-4d)를 [Attack Unit (Normal)](reference.md#dat-orders-10)으로 바꿔 바로 진격시킨다.

```eps
// 숨은 P8로 만들어 P9에게 넘긴다 (u는 새 유닛이 들어갈 칸)
    const u = dwread(0x628438);          // First Empty Unit: 다음 생성이 쓸 칸
    CreateUnit(1, uid, spawnLoc, P8);
    if (dwread(0x628438) == u) return 0; // 생성 실패
    GiveUnits(1, uid, P8, spawnLoc, P9);
```

## 주의 사항
- **숨김 컴퓨터 슬롯의 `SIDE`는 `5`(사용자 선택)로 두지 않는다.** UMS에서도 타운홀과 일꾼 4기가 자동으로 생긴다.
- **`OWNR=01` 슬롯은 맵 전체에서 하나만 쓴다.** 두 개 이상이면 사람 수 집계가 언더플로될 수 있다.
- **P8은 Force 1~4 어디에도 속하지 않는다.** 트리거 대상은 Force 대신 `P8` 슬롯이나 `AllPlayers`로 지정하고, `FORC` 플래그에서 랜덤 시작 위치 비트는 끈다. [Player Alliances](reference.md#game-e544)는 전역 동맹 표라 바꾼 플레이어 쌍의 모든 유닛에 걸린다.
- **멀티에서 8슬롯 전부 사람인 채 혼자 시작하는 구성은 안 된다.** 멀티 로더가 P9~P12를 강제로 지우고 시작 검증이 슬롯 0~7만 돌기 때문이다. 관전자 슬롯, 리플레이, 퇴장으로 인한 자동 승리 방지는 맵 A에서도 그대로 안전하다.
