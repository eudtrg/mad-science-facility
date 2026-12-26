# 상태이상이 풀리면 하던 일을 잇는 유닛

## 영상 설명
`[J]`·`[K]`는 원판을 먼저 보여 준 뒤 기법을 켠 결과를 이어 보여 준다.

- `[J]`: 파일런을 치던 드라군과 캐리어, 순찰하던 질럿, 이동하던 벌처가 락다운·스테이시스·마엘스트롬에 걸린다. 원판에서는 풀린 뒤 드라군·캐리어·벌처가 멈춰 서고 질럿은 출발한 쪽으로 되돌아가 왕복하지만, 기법을 켜면 풀리자마자 공격·인터셉터 출격·순찰·이동을 그대로 잇는다.
- `[K]`: 야마토 건을 쏘려던 배틀크루저, 사이오닉 스톰을 쓰려던 하이 템플러, 락다운을 쏘려던 고스트가 시전 직전에 상태이상에 걸린다. 원판에서는 마나만 빠진 채 굳지만, 기법을 켜면 배틀크루저·하이 템플러는 풀린 뒤 다시 쏘고 고스트는 굳지 않고 빠져나온다.
- `[L]`: 광물로 가던 SCV와 커맨드 센터를 감염하러 가던 퀸이 풀려도 멀리서 캐거나 감염하지 않고, 실제로 다가가서 한다.

## 개념
```
 락다운·스테이시스·마엘스트롬에 걸리는 순간
   Orders.dat - Keep Target When Disabled [지금 오더]가 0이면 → Order Target Unit을 비운다
        │
 ① 대상 유지 25종      ── 1로 열면 대상이 남아, 풀리자마자 추격·출격·유닛 표적 주문이 이어진다
                          (감염·채취 27·81·85는 0으로 막는다)
 매 프레임, 세 타이머 중 하나라도 켜진 유닛만 고친다
 ② 멈춘 이동 다시 걸기 ── 이동·순찰 상태 1 → 0, 풀린 뒤 길찾기를 다시 부른다
 ③ 시전 직전 굳음 풀기 ── 고스트가 아니면 마나 1회 환급 + 상태 0 / 고스트 계열은 신호 비트로 끝낸다
 ④ 원격 채취·감염 막기 ── 위험한 상태를 0으로 되돌린다
```

### ① 대상 유지 25종 — 걸리는 순간 표적을 지우지 않는다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

세 상태이상에 들어가는 길은 모두 [Orders.dat - Keep Target When Disabled](reference.md#eud-6651c0)의 지금 오더 칸 한 바이트만 보고, 값이 `0`이면 [Order Target Unit](reference.md#cunit-5c)을 비운다. 오더 번호, 목표 좌표, Shift 예약은 원판에서도 지워지지 않는다. 그래서 안전한 25종만 `1`로 열어 두면 풀릴 때 표적 추격, 인터셉터 출격, 유닛 표적 주문이 자연스럽게 이어진다.
- 전투·추격 6종: `10, 11, 21, 49, 100, 177`
- 캐리어·리버·수송·실드 9종: `53, 56, 57, 59, 61, 62, 66, 92, 94`
- 유닛 표적 주문 10종: `113, 115, 120, 121, 135, 143, 180, 182, 184, 185`

```eps
function enableOrders9Whitelist() {
    saveOrders9Originals();                // 원판 값 백업
    for (var i = 0; i < WL_COUNT; i++) {
        bwrite(0x6651C0 + WL_ORDERS[i], 1); // 대상 유지 25종 열기
    }
    bwrite(0x6651C0 + 27, 0);   // Use Ability (Infest 1)
    bwrite(0x6651C0 + 81, 0);   // Move to Harvest Gas
    bwrite(0x6651C0 + 85, 0);   // Move to Harvest Minerals
}
```

### ② 멈춘 이동 다시 걸기 — 상태를 0으로 내려 둔다
→ 개념 카드: [현재 오더](concepts/current-order.md)

매 프레임 [First Unit Pointer](reference.md#eud-628430)에서 [Next Unit](reference.md#cunit-04)을 따라 돌면서 [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124) 중 하나라도 켜진 유닛만 고친다.
- 이동형 오더(이동 [Ignore (Normal)](reference.md#dat-orders-6), [Attack Move](reference.md#dat-orders-14), [Move (Carrier&Reaver)](reference.md#dat-orders-51), [Build (SCV)](reference.md#dat-orders-30), [Recharge Shields (Unit)](reference.md#dat-orders-66))는 이동이 끊긴 채 상태 1에 머물러 있으면 풀린 뒤 그대로 멈춘다. [Patrol (Normal)](reference.md#dat-orders-152)은 풀린 뒤 걸린 자리에서 출발한 쪽으로 되돌아간다.
- 걸려 있는 동안 [Main Order State](reference.md#cunit-4e)를 `0`으로 내려 두면 풀린 직후 길찾기를 다시 불러, 순찰도 원래 목적지로 이어 간다.
- 순찰은 [Order Queue Count](reference.md#cunit-84)가 `8` 미만(0개 포함)인지만 본다. 트리거 순찰이든 유저 순찰이든 A-B 왕복이 그대로 남는다.

### ③ 시전 직전 굳음 풀기 — 마나를 돌려주거나 안전하게 끝낸다
주문 오더가 마나를 빼고 상태 2(시전 직전)에 들어선 순간 상태이상에 걸리면, 애니메이션 완료 신호([Order Signal](reference.md#cunit-4f)의 `2` 비트)가 더는 오지 않아 영영 굳는다.
- 고스트가 아닌 시전자는 지금 오더의 [Orders.dat - Energy Technology](reference.md#eud-664e00)로 기술을 찾고 [Techdata.dat - Energy Cost](reference.md#eud-656380)만큼 [Energy](reference.md#cunit-a2)를 한 번 돌려준 뒤 바로 상태 `0`으로 되돌린다. 상태가 바뀌므로 두 번 환급되지 않고, 풀리면 한 번 다시 시전한다.
- 고스트 계열 5종(`1, 16, 99, 100, 104`)은 [Order Signal](reference.md#cunit-4f)에 `2`를 더해 주문을 안전하게 끝낸다.
- 대상 주문은 기술 번호가 44 미만이고 오더 번호가 113 이상인 것 중 `125`~`129`, `132`, `139`, `176`, `183`을 뺀 것이다.

```eps
if (st == 2 && (bread(u + 0x4F) & 2) == 0) {        // 시전 직전에 멈춤
    const techId = bread(0x664E00 + ord);           // Energy Technology
    if (isSpellCastOrder(ord, techId) != 0) {
        if (isGhostUnit(wread(u + 0x64)) != 0) {
            bwrite(u + 0x4F, bread(u + 0x4F) | 2);  // 고스트: 완료 신호로 끝냄
        } else {
            var newE = wread(u + 0xA2) + wread(0x656380 + techId * 2) * 256;
            if (newE > 64000) newE = 64000;         // 250마나에서 자름
            wwrite(u + 0xA2, newE);                 // Energy 환급
            bwrite(u + 0x4E, 0);                    // 상태 0: 풀리면 다시 시전
        }
    }
}
```

### ④ 원격 채취·감염 막기 — 위험한 상태를 되돌린다
[Use Ability (Infest 1)](reference.md#dat-orders-27), [Move to Harvest Gas](reference.md#dat-orders-81), [Move to Harvest Minerals](reference.md#dat-orders-85)는 대상 유지 목록에서 뺀다. 그래도 걸려 있는 동안 감염 상태 1, 가스 상태 3, 광물 상태 1·3에 있으면 [Main Order State](reference.md#cunit-4e)를 `0`으로 되돌려 처음부터 다가가게 한다.

## 주의 사항
- **대상 유지 표는 전역 자료다.** 25종을 열면 모든 플레이어와 그 오더를 수행하는 모든 유닛에 같이 적용된다.
- **감염·채취 세 오더는 절대 열지 않는다.** `27`·`81`·`85`의 [Orders.dat - Keep Target When Disabled](reference.md#eud-6651c0)를 `1`로 켜면 풀린 직후 먼 거리에서도 도착한 것으로 잘못 판단해, 10타일 밖 원격 채굴, 리파이너리로 순간이동, 원격 커맨드 센터 감염이 생긴다. 세 오더는 `0`으로 두고 위험 상태 되돌리기도 함께 둔다.
- **마나 환급은 250마나에서만 자른다.** 16비트 넘침을 막는 `64000` 하나로만 제한하고, 유닛별 최대 마나로는 자르지 않는다.
- **순찰 확인에 실제 예약 목록을 쓰지 않는다.** [Order Queue Head](reference.md#cunit-74)는 읽지 않고 [Order Queue Count](reference.md#cunit-84)만 본다.
