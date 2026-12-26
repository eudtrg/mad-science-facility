# 반격 못 할 공격을 피해 흩어지는 분대

## 영상 설명
- 위쪽 왼편에서 홀드 중인 질럿 셋과 파이어뱃 둘이 뮤탈리스크 두 기에게 맞는다. `[J]`(원판)에서는 맞으면서 그대로 서 있고, `[K]`(해금)에서는 홀드를 풀고 공격자 반대편으로 흩어진다. 뮤탈리스크가 쫓아오면 다시 흩어진다.
- 위쪽 오른편 마린 둘은 뮤탈리스크에게 맞아도 도망치지 않고 계속 쏜다.
- 아래쪽 마린 셋과 드라군 둘은 보이지 않는 다크 템플러에게 맞자 좌우로 흩어진다. `[L]`은 모드를 유지한 채 분대를 제자리 홀드로 되돌린다.

## 개념
```
 피격 ──▶ 피격 반응 처리 ── 반격할 수 있나? (대공 무기 · 은폐 탐지)
                │ 못 한다
                ▼
 ① 지금 오더의 회피 플래그 ── Orders.dat - Can Flee When Attacked가 1인 오더만 도망친다
                │             원판: 대기·순찰 13종만 1, 전투 오더 6종은 0
                ▼ 1이면
 ② 도망칠 자리 고르기      ── 공격자 반대 방향 192 → 128 → 64 → 32 → 16px, 첫 통행 지점으로 이동
                │
 ③ 끝단 전파               ── 주변 ±96px 아군의 자동 표적에 공격자를 적는다
                              홀드·이동 오더에서는 이 값이 남아 다음 회피를 막는다 → 비워 준다
```

### ① 회피 플래그 — 전투 오더 6종을 연다
→ 개념 카드: [현재 오더](concepts/current-order.md)

엔진의 피격 반응 처리가 [Orders.dat - Can Flee When Attacked](reference.md#eud-664c80)를 읽는 곳은 한 군데뿐이다. 맞은 유닛이 반격할 수 없고 지금 오더의 이 값이 `1`이면 공격자 반대 방향으로 이동 오더([Ignore (Normal)](reference.md#dat-orders-6))를 낸다.
- 원판에서도 대기·순찰·AI 대기 계열 13종(`2, 3, 4, 7, 50, 52, 93, 95, 152, 156, 160, 162, 166`)은 이미 `1`이다. 가만히 서 있는 유닛이 반격 못 할 공격에 도망치는 것은 그래서다.
- 반면 전투 오더 6종 [Stop](reference.md#dat-orders-1)(`1`), 이동([Ignore (Normal)](reference.md#dat-orders-6), `6`), [Attack Unit (Normal)](reference.md#dat-orders-10)(`10`), [Attack In Range](reference.md#dat-orders-11)(`11`), [Attack Move](reference.md#dat-orders-14)(`14`), [Hold Position (Normal)](reference.md#dat-orders-107)(`107`)은 `0`이다. 교전·행군·홀드 중에는 반격 못 할 공격을 맞고도 서 있는다.
- 이 6종을 `1`로 열면, 움직일 수 있는 비건물 유닛이 대공 무기가 없거나 은폐한 공격자를 탐지하지 못해 반격할 수 없을 때만 회피한다.

```eps
function enableCombatReactiveFlee() {
    // (원판 값 백업은 생략)
    bwrite(0x664C80 + 1, 1);    // Stop
    bwrite(0x664C80 + 6, 1);    // 이동
    bwrite(0x664C80 + 10, 1);   // Attack Unit (Normal)
    bwrite(0x664C80 + 11, 1);   // Attack In Range
    bwrite(0x664C80 + 14, 1);   // Attack Move
    bwrite(0x664C80 + 107, 1);  // Hold Position (Normal)
}
```

### ② 도망칠 자리 고르기 — 다섯 단계로 줄여 가며 찾는다
도주 좌표 계산은 공격자 반대 방향으로 192, 128, 64, 32, 16픽셀 순서로 후보를 잡아 맵 경계 안으로 맞춘다. 지상 유닛은 같은 연결 구역인지, 실제로 갈 수 있는지까지 보고 처음 통과하는 지점을 고른다. 다섯 단계가 모두 막히면 제자리를 돌려주므로 멈춰 버리는 일이 없다.
- 건물, 시즈 모드 탱크·알·코쿤 같은 움직일 수 없는 유닛, 잠복한 러커, 다크 스웜 안 유닛, 보이는 지상 적과 싸우는 중인 유닛은 엔진이 알아서 도주에서 뺀다.
- 홀드 중에 도망칠 때는 엔진이 홀드 비트를 풀어 준다. 끊을 수 없는 공격 동작 중이거나 치명타 직전이면 예약으로 미뤄지거나 사망이 먼저 처리된다.
- 일반 이동 오더만 쓰므로 없는 애니메이션을 부를 때 생기는 고인돌이 나오지 않는다.

### ③ 끝단 전파 — 밀집 분대에서 굳는 회피를 풀어 준다
피격 반응 처리의 끝은 회피 플래그와 상관없이, 맞은 유닛 둘레 가로세로 ±96픽셀 안 아군 전투 유닛의 [Auto-Target Unit](reference.md#cunit-7c)에도 공격자를 적는다.
- 그런데 [Hold Position (Normal)](reference.md#dat-orders-107)과 이동 오더([Ignore (Normal)](reference.md#dat-orders-6))는 [Order Target Unit](reference.md#cunit-5c)이 없을 때 이 반격 못 할 공격자를 지우지 않는다.
- 그 상태로 같은 공격자에게 다시 맞으면 피격 반응 입구의 "같은 공격자" 검사에서 바로 빠져서, 그 뒤 회피가 계속 막힌다.
- 원판에서 해금 모드로 바꿀 때, 그리고 밀집 분대 중 [Order Target Unit](reference.md#cunit-5c)이 0인 유닛에 [Auto-Target Unit](reference.md#cunit-7c)을 `0`으로 써 주면 이 잠금이 풀린다.

```eps
function clearReactiveFleeLock(u) {
    if (u == 0 || bread(u + 0x4D) == 0 || dwread(u + 0x08) == 0 || dwread(u + 0x0C) == 0) return 0;
    dwwrite(u + 0x7C, 0);   // Auto-Target Unit 비우기
    return 1;
}
```

## 주의 사항
- **전역 자료라 모든 플레이어에게 같이 적용된다.** 아군과 적군 모두 AI가 붙지 않은 유닛의 해당 오더가 바뀐다. 컴퓨터의 AI 유닛은 반격 못 할 공격에 맞으면 언제나 도망친다. 마린·드라군·히드라리스크처럼 대공이 되는 유닛은 보이는 공중 적에게는 반격하고, 탐지 못 한 은폐 적에게 맞을 때만 피한다. 원판 값으로 되돌리면 다음 피격부터 바로 원판 동작이다.
- **이동 오더를 열면 수동 이동도 꺾인다.** 행군 중 기습 회피와 추격당할 때마다 다시 흩어지는 연쇄 회피가 되는 대신, 플레이어가 직접 우클릭으로 보낸 유닛도 반격 못 할 공격에 맞으면 도주 방향으로 길이 꺾인다. 수동 이동을 우선하려면 이동 오더(`6`)만 `0`으로 둔다. 홀드는 회피 때 풀리고, 도주가 끝나면 [Guard (Player)](reference.md#dat-orders-3)로 돌아간다.
- **끊을 수 없는 오더는 열지 않는다.** [Orders.dat - Can Be Interrupted](reference.md#eud-665040)가 `0`인 [Die](reference.md#dat-orders-0), [Idle (Burrowed)](reference.md#dat-orders-117), [Enter/Exit Gas Mine](reference.md#dat-orders-83) 같은 오더와 189 이상 번호는 설정 함수가 거부한다.
- **채취 관련 오더(`79`~`91`)는 건드리지 않는다.** 일꾼은 무기가 있든 없든 반격 못 하는 쪽으로 처리되므로, 이 오더를 열면 채취 중인 일꾼이 흩어진다.
- **자동 표적은 아무 때나 비우지 않는다.** 지상 적과 반격 중인 유닛의 표적까지 끊기므로, 모드를 바꿀 때 한 번 부르거나 [Order Target Unit](reference.md#cunit-5c)이 0인 유닛에만 쓴다.
