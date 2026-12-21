# 안개 속에서 들키지 않는 저격수

## 영상 설명
두 게임 창을 나란히 놓고 저격하는 P1의 화면과 막는 P2의 화면을 함께 보여 준다. 두 레인 모두 저격수와 P2의 포톤 캐논이 있다. 왼쪽 레인은 일반 무기를 쓰는 고스트, 오른쪽 레인은 무기 34를 쓰는 스투코프(은폐 안 함)다.

- 왼쪽 고스트가 쏘면 P2 화면에 고스트가 드러나고, 캐논이 반격해 고스트가 죽는다.
- 오른쪽 스투코프는 P2 화면에서 안개 속에 그대로 숨어 있고, 캐논은 한 발도 쏘지 못한 채 부서진다.
- 그 뒤 P2 프로브가 북쪽으로 올라와 시야를 밝히자, 탐지기 없이도 스투코프가 바로 표적이 되어 반격에 쓰러진다.

## 개념
```
 무기 피해 처리 ── 피격 통지 값을 정할 때
   │
   ├─ 무기 34 ── 통지 값 0 ──┬─▶ 공격자 자리 안개 공개 생략
   │                          └─▶ 피격 음성 · 미니맵 붉은 핑 생략      ①
   └─ 그 밖    ── 통지 값 1 ──▶ 공격자가 드러나고 경보가 울린다

 ② 직통 단일 명중(Effect 15) ── 빗나갔을 때의 통지 길도 건너뛴다
 ③ 반격 조건                ── 쏘기 직전 안개 가시성 검사 → 안개 속이면 0발 · 시야만 열면 바로 표적
```

### ① 무기 34만 통지를 끈다 — 안개도 경보도 생략된다
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

무기 피해 처리는 피격 통지 값을 정할 때, 무기 번호가 `34`(이레디에이트)인 경우에만 이 값을 `0`으로 내려 다음 단계로 넘긴다. 환상이 맞는 길도 같다. 통지 값이 `0`이면 두 동작이 함께 빠진다.
- 전투 중 공격자 자리의 안개를 밝혀 주는 유일한 공개 호출이 생략된다. 은폐하지 않은 공격자도 시야 밖에 숨은 채로 남는다.
- 방어자 화면의 피격 음성 경보와 미니맵 붉은 공격 핑도 같이 생략된다.

그래서 무기 34를 평범한 저격 무기로 바꿔 저격 유닛에 달면 된다.
- **무기 34**: [Weapons.dat - Graphics](reference.md#eud-656ca8) `143`(C-10 히트스파크), [Weapons.dat - Behavior](reference.md#eud-656670) `2`(표적 자리에 바로 생김, 궤적 없음), [Weapons.dat - Target Flags](reference.md#eud-657998) `3`(공중·지상), [Weapons.dat - Maximum Range](reference.md#eud-657470)는 원하는 사거리(예: `288` = 9타일), [Weapons.dat - Damage Type](reference.md#eud-657258) `3`(일반 100%), [Weapons.dat - Damage Amount](reference.md#eud-656eb0)는 한 발 피해, [Weapons.dat - Cooldown](reference.md#eud-656fb8)은 `1` 이상.
- **저격 유닛**: [Units.dat - Ground Weapon](reference.md#eud-6636b8)과 [Units.dat - Air Weapon](reference.md#eud-6616e0)을 `34`로, [Units.dat - Seek Range](reference.md#eud-662db8)는 사거리에 맞춰 `(사거리 + 31) / 32 + 1`타일(최대 11)로 둔다.

```eps
if (cooldown < 1) { cooldown = 1; }              // 0 나누기 크래시 방지
dwwrite(0x656CA8 + 34 * 4, 143);                 // Graphics: C-10 히트스파크
wwrite(0x657998 + 34 * 2, 3);                    // Target Flags: 공중·지상
dwwrite(0x657470 + 34 * 4, rangePx);             // Maximum Range
bwrite(0x657258 + 34, 3);                        // Damage Type: 일반
bwrite(0x656670 + 34, 2);                        // Behavior: 표적 자리에 생김
bwrite(0x6566F8 + 34, 15);                       // Effect: 직통 단일 명중
wwrite(0x656EB0 + 34 * 2, damage);               // Damage Amount
bwrite(0x656FB8 + 34, cooldown);                 // Cooldown
bwrite(0x6636B8 + unitId, 34);                   // Ground Weapon
bwrite(0x6616E0 + unitId, 34);                   // Air Weapon
```

### ② 직통 단일 명중 — 빗나감 통지도 막는다
→ 개념 카드: [피해 배율과 방어·업그레이드 계산](concepts/damage-armor.md)

[Weapons.dat - Effect](reference.md#eud-6566f8)를 일반 단일 명중 `1`로 두면, 탄이 AI 표적을 빗나갔을 때 따로 반응하는 길이 통지 값 `1`로 직접 불려 안개가 새는 경우가 있다. `15`(직통 단일 명중)로 두면 방어력·크기 배율·보호막 계산은 일반 단일 명중과 똑같이 하면서, 빗나감 통지 길을 통째로 건너뛴다.

### ③ 반격 조건 — 안개 속이면 0발, 시야가 열리면 바로 표적
포톤 캐논·시즈 탱크의 고정 사거리 공격과 [Hold Position (Normal)](reference.md#dat-orders-107)·벙커의 제자리 사격은 모두 쏘기 직전 안개 가시성 검사를 통과해야 한다. 저격수가 안개 속에 남아 있으니 반격은 한 발도 나가지 않는다.
- 반대로 [Status Flags](reference.md#cunit-dc)의 은폐 비트는 전혀 쓰지 않았다. 일반 정찰 유닛이 다가와 시야를 여는 순간 탐지기 없이도 바로 표적으로 잡혀 반격받는다.

## 주의 사항
- **무기 34는 맵 전체가 같이 쓴다.** 무기 34와 유닛 무기 칸은 모든 플레이어에게 걸리고, 켜 있는 동안 사이언스 베슬의 원판 이레디에이트가 덮인다. `restoreWeapon34()`로 원판 값으로 되돌린다.
- **쿨다운은 반드시 1 이상이다.** 다른 길로 이레디에이트 타이머가 켜진 유닛이 있을 때 무기 34의 [Weapons.dat - Cooldown](reference.md#eud-656fb8)이 `0`이면, 이레디에이트 틱 계산에서 0 나누기 크래시가 난다. `enableStealthSniper()`는 `1` 미만 입력을 `1`로 올린다.
- **평지에서 쉬고 있는 이동 전투 유닛은 쫓아올 수 있다.** 고정 포탑·시즈 탱크·벙커·홀드 포지션은 반격이 0발이지만, 대기 자동 탐색([Guard (Player)](reference.md#dat-orders-3)) 중인 유닛은 맞으면 공격자를 표적으로 기억해 안개 속 좌표로 걸어올 수 있다. 시야에 들어오기 전에는 쏘지 못하고, 절벽·벽 너머라면 포기한다.
- **은폐가 아니다.** 탐지기 없이도 정찰 유닛이 시야만 열면 들킨다. 저격 위치를 시야 밖에 두는 설계가 전제다.
