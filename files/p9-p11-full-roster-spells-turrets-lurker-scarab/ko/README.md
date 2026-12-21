# P9~P11의 마법·포탑·럴커·스캐럽 전투

## 영상 설명
왼쪽에 P9 유닛, 오른쪽에 P1 표적을 두고 두 장면을 번갈아 보여 준다.

- `[J]` 마법 장면: P9 하이 템플러가 스톰을 떨어뜨리고, 배틀크루저·사이언스 베슬·퀸·디파일러가 야마토·이레디에이트·브루들링·컨슘·락다운을 표적에 맞힌다. 원판 고스트의 락다운은 빗나가고, 아비터는 화면 밖 질럿 2기를 리콜로 불러온다.
- `[K]` 포탑 장면: 탱크는 앞으로 달리면서 포탑만 돌려 쏘고, 시즈 탱크는 포격하고, 골리앗은 움직이며 레이스를 쏜다. 잠복한 럴커가 가시를 쏘고, 미사일 터렛이 레이스를 요격한다.
- 같은 장면 아래쪽에서 리버 없이 혼자 생긴 스캐럽이 드라군을 쫓아가 터진다.

## 개념
```
 ① 자기 동맹 바로잡기  ── 처음엔 P9~P11이 자기 자신과 적이다 → 대각선 칸을 1로
        │
        ├─▶ ② 지점 주문·리콜      ── 지점 시야 검사가 8비트 밖이라 늘 통과한다
        ├─▶ ③ 표적 2프레임 바꿔치기 ── T-1: 땅을 노리는 척 진입 → T: 시전 단계에 표적 유닛을 넣는다
        ├─▶ ④ 포탑·럴커·터렛      ── 포탑 보조 유닛과 잠복 럴커에 공격 오더를 직접 건다
        └─▶ ⑤ 홀로 나는 스캐럽    ── 숨김 목록에서 꺼내고, 종류를 잠깐 바꿔 넘긴 뒤 쏜다
```

### ① 자기 동맹 바로잡기 — 프레임 0에 먼저 한다
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

게임 초기화는 [Player Alliances](reference.md#game-e544)에서 플레이어 0~7의 자기 칸만 `1`(동맹)로 채우고, P9~P11의 대각선 칸(`8×12+8`, `9×12+9`, `10×12+10`)은 `0`으로 둔다. 곧 P9~P11은 자기 자신과 적이다.
- 프레임 0에 이 칸을 `1`로 써야 컨슘·리콜처럼 아군을 대상으로 하는 주문이 성립한다. 같은 자리에서 상대 플레이어와의 두 칸은 `0`(적대)으로 쓴다.
- 지정한 플레이어(시연은 P9)의 기술도 같이 연다. [SC Technologies Researched (0-23)](reference.md#game-de54)는 플레이어마다 24바이트, [BW Technologies Researched (24-43)](reference.md#game-10050)는 20바이트다. SC 11종(락다운, EMP, 스파이더 마인, 이레디에이트, 야마토, 브루들링, 플레이그, 컨슘, 스톰, 리콜, 스테이시스)과 BW 2종(레스토레이션, 럴커)에 `1`을 쓴다.
- P9~P11 유닛은 `RemoveUnit`을 그 플레이어에게 바로 걸어 지울 수 있다.

### ② 지점 주문·리콜 — 표 수정 없이 검은 안개에 바로 쓴다
→ 개념 카드: [현재 오더](concepts/current-order.md)

주문 공통 처리의 지점 시야 검사는 8비트 시야 바이트를 뒤집어 `1 << 플레이어` 비트를 보는데, 플레이어 8~10의 비트는 바이트 밖이라 검사가 늘 통과한다. 그래서 다크 스웜·EMP·스톰·플레이그·인스네어·스테이시스·디스럽션 웹·마엘스트롬 8종(시연은 [Use Ability (Psionic Storm)](reference.md#dat-orders-142))이 DAT를 하나도 바꾸지 않고 검은 안개 속 지점에 바로 떨어진다. [Use Ability (Recall)](reference.md#dat-orders-137)에는 시야 검사도 플레이어 상한 검사도 없다.
- [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 지점을, [Order Target Unit](reference.md#cunit-5c)에 `0`을 쓰고, [Main Order State](reference.md#cunit-4e) `0`과 함께 [Main Order ID](reference.md#cunit-4d)에 주문 오더를 쓴다.
- [Energy](reference.md#cunit-a2)는 `51200`(200)으로 채우고, [Spell Cooldown](reference.md#cunit-57)과 [Order Queue Timer](reference.md#cunit-85)는 `0`으로, [Status Flags](reference.md#cunit-dc)의 `0x08000000`은 끈다.

### ③ 표적 2프레임 바꿔치기 — 유닛 대상 주문을 시야 벽 너머로 맞힌다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

유닛을 노리는 주문 6종([Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability  (Lockdown)](reference.md#dat-orders-115), [Use Ability (Spawn Broodling)](reference.md#dat-orders-121), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Consume)](reference.md#dat-orders-145), [Use Ability (Restoration)](reference.md#dat-orders-180))은 두 틱에 나눠 건다.
- **T-1**: 그 오더의 [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)을 `1`로, 그 오더가 쓰는 무기([Orders.dat - Targeting](reference.md#eud-665880))의 [Weapons.dat - Target Flags](reference.md#eud-657998)에 `0x40`(지형 허용)을 켜고, 표적 유닛 `0`으로 오더를 건다. 땅을 노리는 꼴이라 시야 벽을 지나 T틱에 시전 단계(Main Order State `2`)로 넘어간다.
- **T**: 같은 틱 트리거가 단계 `2`를 보자마자 Order Target Unit에 표적을 넣고 두 DAT 칸을 원래 값으로 되돌린다. 뒤이어 애니메이션이 주문을 쏠 때는 시야 검사가 없는 발사 길을 타서 맞는다.
- 사거리가 짧은 주문(컨슘 무기 61은 16픽셀)은 표적 없이 중심 거리를 잴 때 표적 충돌 반경에 걸린다. [Weapons.dat - Maximum Range](reference.md#eud-657470)가 32 이하면 T-1에는 시전자 자기 좌표로 들어가고, T틱에 표적 좌표를 같이 넣는다.
- 원판 고스트의 락다운은 시전 동작의 `wait 1` 같은 틱에 쏴 버려 트리거가 끼어들기 전에 끝난다. 그래서 대기가 2프레임 이상인 시전자(사이언스 베슬)에게 락다운 오더를 걸어 대신 쏘게 한다.

```eps
// T틱: 시전 단계(2)에 들어선 순간 표적을 넣고 DAT를 되돌린다
if (bread(caster + 0x4D) != orderId || bread(caster + 0x4E) != 2) return 0;
const wepId = bread(ORD_WEAPON_ID + orderId);
bwrite(ORD_USE_WEP_TGT + orderId, savedToken & 1);             // Use Weapon Targeting 되돌림
wwrite(WEP_TGT_FLAGS + wepId * 2, (savedToken / 256) & 0xFFFF); // Target Flags 되돌림
wwrite(caster + 0x58, wread(targetU + 0x28));
wwrite(caster + 0x5A, wread(targetU + 0x2A));
dwwrite(caster + 0x5C, targetU);                                // 이제 표적 유닛을 넣는다
```

### ④ 포탑·럴커·터렛 — 보조 유닛과 잠복 유닛에 공격을 직접 준다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
- `GiveUnits`는 본체와 함께 포탑([Sub Unit](reference.md#cunit-70))도 P9로 넘긴다. 포탑에 직접 [Attack Unit (Normal)](reference.md#dat-orders-10)과 표적을 준다. 포탑이 이미 이 오더의 회전 단계(Main Order State `3`)에 있으면 단계를 덮지 않아야, 처음 각도와 상관없이 다 돌고 나서 쏜다.
- 본체는 [Ignore (Normal)](reference.md#dat-orders-6)으로 이동시키면, 본체가 달리는 동안 포탑이 따로 돌아 쏜다. 시즈 탱크 포격과 골리앗 대공도 같은 방법이다.
- 잠복한 럴커([Status Flags](reference.md#cunit-dc) `0x10`)에도 Attack Unit (Normal)을 직접 주면 잠복·은폐를 유지한 채 192픽셀 안의 표적에 가시를 쏜다. 잠복은 [Burrow](reference.md#dat-orders-116) 오더로 시킨다.
- 미사일 터렛은 무기 29의 [Weapons.dat - Attack Angle](reference.md#eud-656990)을 `128`로 넓히면 돌아볼 필요 없이 바로 대공 사격한다. 끝나면 원판 값 `16`으로 되돌린다.

### ⑤ 홀로 나는 스캐럽 — 숨김 목록에서 꺼내 넘긴다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md) · [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
- 스캐럽(`85`)의 [Units.dat - Staredit Availability Flags](reference.md#eud-661518)에 `2`를 켜고 P3에 `CreateUnit`한 뒤 같은 틱에 되돌리면 만들어지긴 한다. 하지만 완성 처리가 격납물(인터셉터 `73`, 스캐럽 `85`)의 보이기 처리를 건너뛰어 [Hidden Unit List Head](reference.md#eud-628428) 쪽 숨김 목록에 남고, `GiveUnits`도 `85`는 받지 않는다.
- 숨김 목록 처리에서 도는 [Idle (Power-Up)](reference.md#dat-orders-97)을 한 틱 걸면 보이기, 활성 목록으로 옮기기, 유닛 검색 등록이 한 번에 끝난다.
- 다음 틱에 [Unit Type](reference.md#cunit-64)을 `0`으로 바꿔 `GiveUnits`로 P9에 넘기고 `85`로 되돌린다. 완성 비트(`0x01`)를 켜고 `0x400`을 끈 뒤 [Move&Attack (Scarab)](reference.md#dat-orders-65)에 표적을 주면, 부모 리버가 없어도 꺼지지 않고 검은 안개 속 표적을 쫓아가 터진다.

```eps
// 다음 틱: 종류를 잠깐 0으로 바꿔 P9로 넘기고 발사
wwrite(sc + 0x64, 0);                    // Unit Type: GiveUnits가 85를 거부하지 않게
GiveUnits(1, 0, P3, spawnLoc, extPlayerObj);
wwrite(sc + 0x64, 85);                   // 바로 스캐럽으로 되돌림
dwwrite(sc + 0xDC, (dwread(sc + 0xDC) | 1) & 0xFFFFFBFF);
dwwrite(sc + 0x5C, targetU);
bwrite(sc + 0x4E, 0);
bwrite(sc + 0x4D, 65);                   // Move&Attack (Scarab)
```

## 주의 사항
- **구조상 안 되는 것이 있다.** P9~P11에서는 리버·캐리어 본체의 사출, 메딕 치료, 디펜시브 매트릭스, 할루시네이션, 마인드 컨트롤, 피드백, 패러사이트, 옵티컬 플레어, 고스트가 직접 거는 락다운이 이 방법으로 되지 않는다. 락다운은 ③처럼 사이언스 베슬이 대신 쏘게 한다.
- **바꿔치기 동안 바꾼 DAT는 맵 전체가 같이 쓴다.** Use Weapon Targeting과 Target Flags는 T틱에 바로 되돌리고, 시전이 끊기면 그 자리에서 원래 값으로 되돌린다. 스캐럽의 Staredit Availability Flags는 같은 틱 안에, 무기 29의 Attack Angle은 끝날 때 `16`으로 되돌린다.
- **시즈 탱크가 변신하는 동안에는 포탑에 오더를 넣지 않는다.** 본체가 [Siege Mode](reference.md#dat-orders-98)·[Tank Mode](reference.md#dat-orders-99) 오더 중이면 건너뛴다.
- **자기 동맹은 프레임 0에 먼저 고친다.** 그 전에 아군 대상 주문(컨슘, 리콜)을 쓰면 자기 유닛을 적으로 보고 실패한다.
