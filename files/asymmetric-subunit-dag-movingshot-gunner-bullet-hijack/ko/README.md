# 날면서 사방으로 쏘는 전함 포탑

## 영상 설명
- `[J]`: 탱크 포탑을 얹은 배틀크루저가 사각형으로 돌며 나는 동안 포탑이 가운데 마린을 계속 쏜다. 포수 P2가 질럿을 우클릭하면 전함은 그대로 날고 포탑만 질럿으로 표적을 바꾼다.
- `[K]`: 드라군이 눈앞의 저글링을 쏘는 순간 맵 반대편의 무적 울트라리스크가 죽고 드라군은 멀쩡하다. 이어 다크 스웜 안의 마린을 세 번 쏴 모두 맞히고, 마지막으로 저글링을 쏘면 멀리 있는 디파일러의 에너지가 50 찬다.

## 개념
```
 원판   본체 U ◀── Sub Unit ──▶ 포탑 T                       서로 가리킨다
 변경   본체 U ─── Sub Unit ──▶ 포탑 T ─── Sub Unit ──▶ 정지 더미 D
          위치: T를 U 위에 업는다      사격: D가 멈췄는지 본다
                                      사거리: D의 상자에서 잰다

 ① 연결 끊기       ── 포탑 쪽 Sub Unit 하나만 D로 바꾼다
 ② 무빙샷          ── 본체가 날아도 D가 서 있으니 포탑은 계속 쏜다
 ③ 포수 나누기     ── P2 선택 칸에 본체를 넣으면 P2의 우클릭은 포탑 표적만 바꾼다
 ④ 탄환 주인 바꾸기 ── 보조 유닛 플래그가 켜진 사수의 탄환은 Sub Unit이 가리키는 유닛이 쏜 것이 된다
```

### ① 연결 끊기 — 포탑 쪽 Sub Unit 하나만 정지 더미로
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
- 공중 본체는 원래 포탑이 없다. `CreateUnit` 직전에 그 종류의 [Units.dat - Subunit 1](reference.md#eud-6607c0)을 포탑 종류(`4` 골리앗 포탑, `6` 탱크 포탑)로 바꾸고 같은 틱에 되돌리면, 본체와 포탑이 서로를 [Sub Unit](reference.md#cunit-70)으로 가리키는 쌍이 생긴다.
- 그다음 포탑의 Sub Unit만 교전 구역 가운데 둔 더미 D로 바꾼다. 본체 → 포탑 연결은 그대로라 포탑은 계속 본체 위에 업혀 다닌다.
- D는 오버로드를 무적으로 만들고 [Hold Position (Normal)](reference.md#dat-orders-107)으로 세워 둔 공중 유닛이다. 여러 전함이 D 하나를 같이 쓴다.

```eps
const origSub = wread(UNITS_SUBUNIT1 + hostUid * 2);
wwrite(UNITS_SUBUNIT1 + hostUid * 2, turUid);   // 공중 본체에 포탑 종류를 잠깐 붙인다
CreateUnit(1, hostUid, loc, owner);
wwrite(UNITS_SUBUNIT1 + hostUid * 2, origSub);  // 같은 틱에 되돌린다

const tPtr = dwread(u + 0x70);                  // 본체 → 포탑
if (tPtr == 0 || wread(tPtr + 0x64) != turUid) return 0;
dwwrite(tPtr + 0x70, dummyD);                   // 포탑 → 정지 더미 D
```

### ② 무빙샷 — 위치는 본체를, 사격은 D를 본다
- 포탑 위치를 맞추는 처리는 본체의 Sub Unit을 따라가 포탑을 본체 위에 올린다. 여기는 원판 그대로다.
- 포탑의 사격 오더 [Attack (Subunit)](reference.md#dat-orders-22)는 본체가 아니라 포탑의 Sub Unit이 가리키는 유닛의 [Movement Flags](reference.md#cunit-20)에서 이동 중인지를 본다. 그 유닛이 D라서 본체가 날고 있어도 포탑은 멈추지 않고 360도로 쏜다. 트리거가 공격에 끼어드는 줄은 없고, 본체에 이동 명령만 준다.
- 포탑의 사거리도 포탑 자신이 아니라 Sub Unit이 가리키는 D의 상자에서 잰다. 그래서 D를 공중·무적·정지 상태로 교전 구역 가운데 둬야 전함이 어디를 날든 표적이 사거리 안에 든다.

### ③ 포수 나누기 — P2 선택 칸에 본체를 넣는다
- 플레이어별 선택 목록은 전역 표 [Player 1 Selection Group](reference.md#eud-6284e8)에서 플레이어마다 48바이트(12칸)씩 이어진다. 그 안의 고정 칸인 P2 몫(`0x628518`)을 `[U, 0, 0, …]`으로 채운다.
- 이 상태에서 P2가 적을 우클릭하면, 본체 U의 이동 오더(6번, [Ignore (Normal)](reference.md#dat-orders-6))는 건드리지 않고 연결된 포탑의 [Order Target Unit](reference.md#cunit-5c)만 새 적으로 바뀐다. P1은 계속 몰고, P2는 포탑만 쏜다.
- 영상에서는 P2가 자기 더미 유닛을 고르는 순간 선택 칸을 `[U, 0]`으로 바꿔 넣는다.

### ④ 탄환 주인 바꾸기 — 보조 유닛 플래그를 잠깐 켠 사수
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)
- 탄환을 만들 때 쏜 유닛 종류의 [Units.dat - Advanced Flags](reference.md#eud-664080)에 `0x10`(보조 유닛)이 켜져 있으면, 탄환의 [source](reference.md#cbullet-64)에 쏜 유닛 대신 그 유닛의 Sub Unit을 적는다. 포탑이 쏜 탄을 본체 것으로 치는 원판 규칙이다.
- 걸림돌은 사거리 재는 처리다. 이 처리도 같은 비트를 보면 Sub Unit을 따라가는데, 비어 있는지 보지 않는다. 독립 유닛에 비트만 켜면 Sub Unit이 0이라 게임이 꺼진다.
- 그래서 공격 동작을 시작하고 7틱 뒤에 쏘는 드라군을 사수로 쓴다. F틱에는 비트를 끈 채 [Attack Unit (Normal)](reference.md#dat-orders-10)으로 사거리 검사를 통과하고 공격 동작에 들어간다. F+1틱에 [Main Order ID](reference.md#cunit-4d)를 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 바꿔 사거리 검사가 아예 불리지 않게 한 뒤, 비트를 켜고 사수의 Sub Unit에 주인으로 삼을 유닛을 적는다. F+7틱에 공격 동작이 탄환을 만들면 그 유닛이 주인이 되고, 동작이 끝나면 바로 되돌린다.

```eps
function enterHijackWindow(shooterS, uid, origFlags, srcPtr) {
    if ((bread(shooterS + 0x20) & 8) == 0) return 0; // 공격 동작 중이 아니면 거부
    bwrite(shooterS + 0x4E, 0);
    bwrite(shooterS + 0x4D, 23);                     // Nothing 2: 사거리 검사를 부르지 않는다
    dwwrite(UNITS_FLAGS + uid * 4, origFlags | 0x10); // 보조 유닛 플래그
    dwwrite(shooterS + 0x70, srcPtr);                // 탄환 주인이 될 유닛 (0이면 주인 없음)
    return 1;
}
```

사수의 지상 무기는 [Units.dat - Ground Weapon](reference.md#eud-6636b8)으로 즉발 무기 `2`(C-10 Canister Rifle)를 붙여 쓴다. 주인을 무엇으로 두고 무기를 어떻게 바꾸느냐에 따라 세 가지가 나온다.
- **원격 즉사**: 주인 = 맵 반대편 무적 영웅, [Weapons.dat - Behavior](reference.md#eud-656670) `6`(공격 뒤 자폭). 자폭하는 쪽이 탄환 주인으로 바뀌어 사수는 살고, 무적인 영웅이 죽는다.
- **주인 없는 탄**: 주인 = `0`, Behavior `6`. 자폭할 주인이 없어 사수는 죽지 않고 계속 쏜다. 다크 스웜 안의 표적도 빗나감 판정을 건너뛰어 모두 맞고, 맞은 유닛의 [Last Attacking Player](reference.md#cunit-90)는 `8`(없음)로 남아 반격 대상을 찾지 않는다.
- **원격 컨슘**: 주인 = 멀리 있는 아군 디파일러, [Weapons.dat - Effect](reference.md#eud-6566f8) `14`(Consume). 사수가 저글링을 쏘면 컨슘의 에너지 +50이 탄환 주인인 디파일러에게 간다. 거리는 상관없다.

## 주의 사항
- **본체와 포탑은 정해진 조합만 쓴다.** 공중 본체는 포탑을 얹을 오버레이 자리 정보가 있는 배틀크루저(`12`)·레이스(`8`)·사이언스 베슬(`9`)만 되고, 캐리어(`72`) 등은 안 된다. 포탑은 걷기 애니메이션이 있는 골리앗 포탑(`4`)·탱크 포탑(`6`)만 쓰고 시즈 포탑(`31`)은 쓰지 않는다.
- **보조 유닛 플래그가 켜진 유닛의 Sub Unit을 비워 두지 않는다.** 플래그가 켜진 채 Sub Unit이 0이면 공격·탐색 오더의 사거리 검사에서 게임이 꺼진다. 포탑에는 늘 살아 있는, 보조 유닛이 아닌 더미 D를 잇고, 주인 없는 탄환은 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 막아 둔 공격 동작 구간 안에서만 쓴다.
- **바꾸는 표는 맵 전체가 같이 쓴다.** Subunit 1, Ground Weapon, Advanced Flags, Behavior, Effect는 모든 플레이어의 같은 종류·무기에 함께 적용된다. Subunit 1은 본체를 만든 그 틱에 되돌리고, 보조 유닛 플래그와 무기 값은 구간과 연출이 끝나는 대로 원래 값으로 돌려놓는다.
- **더미 D는 공중·무적·정지로 교전 구역 가운데 둔다.** 포탑 사거리의 기준이 D다. 전함이 죽어도 D는 남으므로 다른 전함이 계속 같이 쓸 수 있다.
