# 마법을 쓰는 벌처·드라군·맵 리빌러

## 영상 설명
- `[J]`: 가운데의 보이지 않는 맵 리빌러가 네 방향으로 사이오닉 스톰, 야마토 건, 스테이시스 필드, EMP 쇼크웨이브를 차례로 쏘고 매번 대기 상태로 돌아간다.
- `[K]`: 벌처가 Shift로 예약한 경로를 달리다 EMP를 쏘고, 곧바로 남은 경로를 이어 달린다. 스파이더 마인 매설과 수류탄 평타도 원판 그대로다.
- `[L]`: 드라군이 앞선 대기 없이 락다운과 야마토 건을 연달아 쏜 뒤 원래 걸음과 평타로 돌아온다.

## 개념
```
 전용 주문 오더 180 · 181 · 185   (원판: 리스토레이션 · 디스럽션 웹 · 옵티컬 플레어)
   Orders.dat - Animation         ← 32 / 150 / 177   유닛 무리별 시전 자리
   Orders.dat - Energy Technology ← 44               기술·에너지 조건 없음
   Orders.dat - Targeting         ← 시전 직전에 원하는 주문 무기로 교체
        │ 사거리·시전 각도 통과
        ▼
 ① 시전 애니메이션 ── castspell이 Targeting 무기로 원판 주문 탄환을 만든다
        ▼ 다음 프레임
    sigorder 2      ── 기본 대기나 Shift 예약 이동으로 돌아간다
 ② 무기 표적 검사를 안 하는 오더라 지점·유닛 주문을 마음대로 바꾼다
 ③ 회전 못 하는 맵 리빌러 ── 무기 시전 각도 128 + 사거리 확인
```

### ① 유닛 무리별 시전 자리 — 끝까지 도는 애니메이션에 잇는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

공통 주문 오더 처리는 사거리와 시전 각도를 통과하면 [Orders.dat - Animation](reference.md#eud-664d40)의 애니메이션 번호를 유닛 스프라이트에 넘긴다. 원판에서 세 유닛은 이 자리가 비어 있어 주문 오더를 받으면 멈추거나 외형이 깨진다.
- 맵 리빌러의 `32`, 벌처·인페스티드 테란의 `150`, 드라군의 `177`은 각 유닛 스크립트에서 `castspell`, `gotorepeatattk`, `sigorder 2`를 끝까지 실행하는 자리다. 이미지·스프라이트 표는 하나도 바꾸지 않는다.
- `castspell`은 지금 오더의 [Orders.dat - Targeting](reference.md#eud-665880)을 읽어 원판 주문 탄환을 만든다. 다음 프레임에 `sigorder 2`가 잡히면 기본 대기([Nothing 2 (Normal)](reference.md#dat-orders-23)이나 [Guard (Normal)](reference.md#dat-orders-2))나 Shift 예약 이동으로 알아서 돌아간다.
- 드라군의 `177`은 앞선 대기 없이 그 틱에 바로 `castspell`을 실행한다.

오더를 걸 때는 예약 목록을 건드리지 않고 지금 오더만 바꾼다. 그래서 벌처의 예약 이동이 시전 뒤에 이어진다.

```eps
function dispatchSpellOrder(u, ord, wpn, target, tx, ty) {
    bwrite(0x665880 + ord, wpn);   // Orders.dat - Targeting: 이번 주문 무기
    dwwrite(u + 0x5C, target);     // Order Target Unit (지점 주문은 0)
    wwrite(u + 0x58, tx);          // Order Target X
    wwrite(u + 0x5A, ty);          // Order Target Y
    bwrite(u + 0x4E, 0);           // Main Order State
    bwrite(u + 0x54, 0);           // Main Order Timer
    bwrite(u + 0x85, 0);           // Order Queue Timer
    bwrite(u + 0x4D, ord);         // Main Order ID: 180 · 181 · 185
    return 1;
}
```

### ② 무기 표적 검사 없는 오더 — 주문 무기를 시전마다 바꾼다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

[Use Ability  (Lockdown)](reference.md#dat-orders-115)처럼 [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)이 `1`인 오더는 무기 표적 걸러내기가 먼저 돌아, 기계 유닛만 받거나 지점 주문을 거부한다. 반면 이 값이 `0`인 [Use Ability (Restoration)](reference.md#dat-orders-180), [Use Ability (Disruption Web)](reference.md#dat-orders-181), [Use Ability (Optical Flare)](reference.md#dat-orders-185)에 [Orders.dat - Energy Technology](reference.md#eud-664e00) `44`를 주면 기술 조건과 무기 표적 걸러내기를 모두 건너뛴다.
- 에너지 없이 지점 주문과 유닛 주문을 자유롭게 바꿔 쏜다. 시전 직전에 [Orders.dat - Targeting](reference.md#eud-665880)을 스톰(`84`), 야마토(`30`), 스테이시스(`83`), EMP(`33`), 락다운(`32`) 등으로 바꾼다.
- 야마토·락다운은 [Order Target Unit](reference.md#cunit-5c)에 적 유닛을, 지점 주문은 `0`을 쓰고 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 좌표를 쓴다.

### ③ 회전 못 하는 맵 리빌러 — 시전 각도를 열고 사거리를 지킨다
맵 리빌러는 회전 속도가 `0`이라 몸을 돌리지 못한다. 원판 주문 무기 16종은 [Weapons.dat - Attack Angle](reference.md#eud-656990)이 `16`(±22.5도)이라, 앞쪽 45도 밖 87.5% 영역의 표적 앞에서는 영영 시전하지 못하고 멈춘다.
- 쓸 주문 무기의 [Weapons.dat - Attack Angle](reference.md#eud-656990)을 `128`(±180도)로 올리면 방향 차이 검사를 언제나 통과해 사방으로 쏜다.
- 표적이 [Weapons.dat - Maximum Range](reference.md#eud-657470) 밖이면 움직일 수 없는 맵 리빌러는 시전하지 못한 채 그 오더에 머문다. 시전 전에 사거리에서 8픽셀 여유를 둔 안쪽인지 먼저 본다.

## 주의 사항
- **바꾼 표는 맵 전체가 같이 쓴다.** 오더 180·181·185는 메딕의 리스토레이션·옵티컬 플레어, 커세어의 디스럽션 웹과 겹친다. 그 주문이 필요하면 쓰지 않는 다른 주문 오더로 옮기거나 바꾼 14바이트를 원래 값으로 되돌린다. 시전 각도도 야마토·락다운·EMP·스테이시스·스톰을 쓰는 모든 유닛에 함께 적용된다.
- **오더 하나에는 유닛 무리 하나만 쓴다.** 애니메이션 번호 `32`·`150`·`177`은 각 유닛 스크립트에서만 맞다. 맵 리빌러(`101`), 벌처(`2`)·레이너 벌처(`19`)·인페스티드 테란(`50`), 드라군(`66`)·페닉스 드라군(`78`) 외의 유닛에 그 오더를 걸면 이상 동작이나 튕김이 날 수 있으므로 [Unit Type](reference.md#cunit-64)으로 꼭 거른다.
- **연속 시전은 앞 시전이 끝난 뒤 무기를 바꾼다.** [Orders.dat - Targeting](reference.md#eud-665880)은 전역 값이고 `castspell` 순간에 읽힌다. 맵 리빌러는 이전 시전이 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 돌아온 것을 확인한 뒤 다음 무기로 바꾼다.
- **맵 리빌러는 사거리 확인을 빼지 않는다.** 사거리 밖 표적을 주면 오더가 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 돌아오지 않아 그 뒤 시전이 모두 멈춘다. 사거리 안의 표적으로 오더를 다시 걸면 풀려 시전한다.
