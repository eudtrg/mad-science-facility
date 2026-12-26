# 고른 유닛만 쏠 수 있는 디스럽션 웹

## 영상 설명
왼쪽 마린, 가운데 스투코프, 오른쪽 고스트가 각자 적을 쏜다. 화면 글씨는 셋이 준 피해량이다.

- 디스럽션 웹을 넓게 켜면 마린과 스투코프는 쏘지 못하고, 고스트만 계속 쏜다.
- 웹을 끄면(`[J]`) 셋 다 바로 쏘기 시작한다.
- 웹을 가운데만 덮게 줄이면(`[K]`) 밖에 있는 마린은 다시 쏜다.

## 개념
```
 ① 전체 스위치      ── 값 하나로 맵의 디스럽션 웹 효과를 켜고 끈다
 ② 덮는 크기        ── 웹 하나의 충돌 상자를 늘리면 덮는 구역이 넓어진다
        │
        ▼ 웹 안에서 공격하면
 ③ 막히는 오더와 안 막히는 오더 ── 일반 공격 오더는 웹을 보고 멈추고, 자동 탐색·어택땅·순찰·우클릭은 안 본다
        │
        ▼ 안 막히는 쪽이 주문 오더를 부르면
 ④ 주문 오더로 쏘기 ── 탄환을 만들 때 허용 목록에 든 무기만 웹 안에서 나간다
```

### ① 전체 스위치 — 맵의 웹 효과를 한 번에 켜고 끈다
매 프레임 디스럽션 웹 처리는 모든 지상 유닛의 웹 표시를 먼저 지운 뒤, 중립(P12) 디스럽션 웹의 완성 수가 0이면 덮는 계산을 통째로 건너뛴다.
- 그 완성 수는 전역 [Completed Unit Counts Table](reference.md#game-5cf4) 표 안의 디스럽션 웹(`105`)·P12 고정 칸(`0x5861C0`)이다. 여기에 `1`을 쓰면 켜지고 `0`을 쓰면 꺼진다. 유닛을 옮기거나 소유를 바꾸지 않아도 한 프레임 안에 바뀐다.
- 웹을 없애 수가 음수로 내려갈 때는 엔진이 0으로 맞춘다.

```eps
// 전역 Completed Unit Counts 표 안의 디스럽션 웹(105)·P12 고정 칸
function setBarrierGate(on) {
    if (on != 0) dwwrite(0x5861C0, 1); // 맵 전체 웹 효과 켜기
    else dwwrite(0x5861C0, 0);         // 덮는 계산을 통째로 건너뜀
}
```

### ② 덮는 크기 — 웹 하나로 넓은 구역을 덮는다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)
덮는 계산은 매 프레임 디스럽션 웹의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 상자를 그대로 읽고, 유닛 크기 상한을 두지 않는다. 그래서 웹 하나의 상자만 늘려도 그림 밖의 넓은 구역까지 바로 덮는다.
- 웹을 트리거로 만들 수 있게 디스럽션 웹(`105`)의 [Units.dat - Staredit Availability Flags](reference.md#eud-661518)를 `0x1CF`로 둔다.
- 만든 웹의 [Remove Timer](reference.md#cunit-110)를 `0`으로 두면 사라지지 않는다. 중립으로 넘길 때는 `GiveUnits`를 쓴다.

### ③ 막히는 오더와 안 막히는 오더 — 길이 갈리는 곳
- 일반 공격 오더([Attack Unit (Normal)](reference.md#dat-orders-10), [Attack In Range](reference.md#dat-orders-11), [Attack (Building)](reference.md#dat-orders-19), [Hold Position (Normal)](reference.md#dat-orders-107))는 무기를 보기도 전에 공격자의 웹 표시를 보고 사격을 멈춘다.
- 대기 중 자동 탐색([Guard (Player)](reference.md#dat-orders-3)), 어택땅([Attack Move](reference.md#dat-orders-14)), 순찰([Patrol (Normal)](reference.md#dat-orders-152)), 우클릭은 웹 표시를 보지 않고 그 유닛의 [Units.dat - Attack Unit Order](reference.md#eud-663320) 오더를 그대로 실행한다.

### ④ 주문 오더로 쏘기 — 허용 목록 무기만 웹을 뚫는다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)
공격 오더 자리에 주문 오더를 넣으면 시전 동작을 거쳐 탄환을 만든다. 탄환을 만드는 곳에는 웹 안에서도 나가는 무기 23종의 허용 목록이 있고, 그 안에 쓰이지 않는 무기 `50`, `51`, `68`이 들어 있다.
- 주문 오더 [Use Ability (Spawn Broodling)](reference.md#dat-orders-121)을 일반 사격처럼 쓰게 바꾼다: [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `1`, [Orders.dat - Targeting](reference.md#eud-665880) `50`, [Orders.dat - Energy Technology](reference.md#eud-664e00) `44`(기술 없음, 에너지·연구가 필요 없다).
- 쏠 유닛(고스트)의 [Units.dat - Attack Unit Order](reference.md#eud-663320)를 `121`로, [Units.dat - Ground Weapon](reference.md#eud-6636b8)을 `50`으로 둔다. 시전이 끝나면 대기로 돌아가 다시 표적을 찾으므로 계속 쏜다.

```eps
// 전역 Orders.dat 표: 주문 오더 121을 에너지 없는 일반 사격으로
bwrite(0x664B00 + 121, 1);  // Use Weapon Targeting: 무기 표적 검사
bwrite(0x665880 + 121, 50); // Targeting: 허용 목록 안의 무기 50
bwrite(0x664E00 + 121, 44); // Energy Technology: 기술 없음
// 전역 Units.dat 표: 고스트(1)가 그 오더로 쏜다
bwrite(0x663320 + 1, 121);  // Attack Unit Order
bwrite(0x6636B8 + 1, 50);   // Ground Weapon
```
- 비교용 스투코프는 [Use Ability (Restoration)](reference.md#dat-orders-180)에 허용 목록 밖의 무기 `30`을 붙였다. 같은 구조라도 웹 안에서는 탄환이 안 만들어져 멈춘다.
- 우클릭 공격을 쓰려면 두 오더의 [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)을 일반 공격과 같은 `173`으로 둔다. 엔진이 처음 쓸 때 이 값을 0으로 덮으므로 매 프레임 다시 맞춘다.

## 주의 사항
- **쓰는 자료는 맵 전체가 같이 쓴다.** 오더 121(브루들링)·180(레스토레이션), 무기 30(야마토), 디스럽션 웹의 충돌 상자가 원판 주문·무기·모든 디스럽션 웹과 함께 바뀐다. 원판 주문이 필요하면 해당 맵에서 쓰지 않는 다른 주문 오더(예: `142`, `145`, `185`, `186`)로 대신한다.
- **넓힌 상자는 생성 위치 검사에 걸릴 때가 있다.** 웹을 하나 더 만들 때와, 넓힌 채 `MoveUnit` 등으로 웹을 옮긴 뒤 그 구역에 지상 유닛을 만들 때는 원판 크기 `[60, 40, 59, 39]`로 잠깐 되돌렸다가 같은 틱에 다시 넓힌다.
- **쏠 유닛은 원판 시전 동작이 있는 지상 시전자만 쓴다.** 고스트, 스투코프, 듀란, 케리건, 하이 템플러, 태사다르, 디파일러, 다크 아콘, 메딕이다. 다른 유닛은 없는 애니메이션을 불러 바위(고인돌)가 생긴다.
- **한 대상만 맞히는 무기는 [Weapons.dat - Behavior](reference.md#eud-656670)를 `1`(유도)로 둔다.** `0`이면 피해는 들어가지만 탄 그림이 처음 자리에서 터져 빗나가 보인다.
- **웹 좌표에 상자 한 변을 더한 값이 32,767을 넘지 않게 둔다.** 넘으면 16비트 부호 값이 뒤집힌다.
