# 날아가는 중에 주인이 갈리는 탄

## 영상 설명
- `[J]`: P2 뮤탈리스크가 P1 드랍십에 글레이브 웜을 쏜 직후 P1에게 넘어간다. 첫 타는 원래 겨눈 드랍십을 치고, 둘째·셋째 타는 더 가까운 P1 SCV를 건너뛰어 옛 아군 P2 SCV 두 기로 튄다.
- `[K]`: P2 퀸의 Spawn Broodlings가 날아가는 동안 퀸이 넘어가, 맞은 자리에서 P1 브루들링 둘이 나온다.
- `[L]`: P2 럴커의 가시가 나아가는 동안 럴커가 넘어간다. 옛 아군 P2 SCV는 가시가 지나가도 멀쩡하고, 새 아군 P1 SCV 둘과 제3세력 P3 SCV가 쓰러진다. 장면이 끝나면 넘겨받은 유닛을 직접 조작할 수 있다.

## 개념
```
 탄을 만들 때
   탄 ─┬─ player : 쏜 플레이어 번호를 복사 (P2)
       └─ source : 쏜 유닛 포인터 ──▶ 사수
                                        │ 날아가는 중에 GiveUnits / Mind Control
                                        ▼
                                      사수 주인 P2 → P1   (탄은 고치지 않는다)

 ② source의 주인(새 주인)을 따름 ── 글레이브 웜 다음 표적, 브루들링 주인·처치, 유닛 Kill Count
 ③ 탄의 player(옛 주인)를 따름  ── 적 스플래시 면제, 공격 업그레이드, 일반 피해 킬 스코어·처치 수
 ④ 넘기는 때                    ── 쿨다운·에너지로 쏜 프레임을 잡고 첫 피해 전에 넘긴다
```

### ① 탄의 두 주인 — 이관은 날아가는 탄을 고치지 않는다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
- 탄을 만들 때 엔진은 쏜 유닛의 플레이어 번호를 탄의 [player](reference.md#cbullet-4c)에 복사하고, 쏜 유닛 포인터를 [source](reference.md#cbullet-64)에 따로 적는다.
- `GiveUnits`와 Mind Control은 같은 소유권 이관 처리를 거친다. 이 처리는 유닛의 [Player ID](reference.md#cunit-4c)와 플레이어 유닛 목록만 고치고, 활성 탄 목록은 돌지 않는다.
- 그래서 탄이 날아가는 동안 넘기면 탄에 적힌 번호는 옛 주인으로, source로 읽는 쏜 유닛의 주인은 새 주인으로 갈린다. 무기 표는 한 칸도 바꾸지 않는다.

```eps
// P2 유닛 u를 GiveUnits로 P1에게 넘긴다 (loc은 비워 둔 작업용 로케이션)
function transferP2ToP1At(u, uid, loc) {
    if (isSafeTransferUnit(u) == 0) return 0;     // 환영·자원·인터셉터·스캐럽·파워업 거름
    if (bread(u + 0x4C) != 1) return 0;           // 지금 P2인지
    var x = wread(u + 0x28);
    var y = wread(u + 0x2A);
    if (x < 8) x = 8;
    if (y < 8) y = 8;
    setloc(loc, x - 8, y - 8, x + 8, y + 8);      // 사수 둘레 16픽셀 상자
    if (uid == UID_MUTALISK) GiveUnits(1, UID_MUTALISK, P2, loc, P1);
    else GiveUnits(1, "(any unit)", P2, loc, P1); // 원본은 퀸·럴커도 종류별로 부른다
    if (bread(u + 0x4C) != 0) return 0;           // P1으로 넘어갔는지 다시 읽는다
    return 1;
}
```

### ② 새 주인을 따르는 것 — 튕김 표적, 브루들링, 유닛 처치 수
- 글레이브 웜은 맞힐 때마다 남은 튕김 수를 줄이고, 착탄점 둘레 96픽셀 안에서 쏜 유닛의 지금 주인에게 적이고, 은폐 탐지를 통과하고, 방금 맞힌 두 표적이 아닌 유닛을 다음 표적으로 고른다. 넘긴 뒤에는 P1의 적, 곧 옛 아군 P2 유닛으로 튀고 더 가까운 P1 유닛은 건너뛴다.
- [Use Ability (Spawn Broodling)](reference.md#dat-orders-121) 탄이 닿으면 쏜 유닛의 주인 번호로 브루들링 둘을 만들고 표적을 즉사시킨다.
- 일반 피해와 스플래시에서는 유닛의 [Kill Count](reference.md#cunit-8f)가 쏜 유닛이 피해자를 적으로 볼 때만 1 오른다. 스폰 브루들링은 항상 1 올린다.

### ③ 옛 주인을 따르는 것 — 스플래시 면제, 업그레이드, 점수
- 적 스플래시는 일반 효과든 럴커 가시 전용 처리든, 탄에 적힌 번호와 같은 플레이어의 유닛을 주 표적이 아니면 면제한다. 그래서 옛 아군 P2는 가시가 지나가도 멀쩡하고 새 아군 P1은 맞는다.
- 피해에 더하는 공격 업그레이드 단계도 탄에 적힌 번호로 읽는다.
- 일반 피해와 스플래시에서는 플레이어별 칸이 이어진 전역 표 [Score Kill Total](reference.md#game-2e14), [Number of Units Killed](reference.md#game-2db4), [Killed Unit Counts Table](reference.md#game-87b4)가 탄에 적힌 플레이어가 피해자 주인과 다를 때 그 플레이어에게 쌓인다. 스폰 브루들링은 쏜 유닛의 지금 주인에게 처치를 주므로, `[K]`의 퀸 처치는 새 주인 P1에 쌓이고 피해자가 P1 유닛이면 오르지 않는다.
- 그래서 `[L]`에서 P1 SCV 처치는 P2 점수로 들어가고, 넘겨받은 럴커의 처치 수는 그대로다(P1은 P1을 적으로 보지 않는다). P3 SCV 하나를 죽이면 P2 킬 스코어 +100과 P1 럴커 처치 수 +1이 함께 생기고, P1 킬 스코어는 오르지 않는다.

### ④ 넘기는 때와 방법 — 첫 피해 전에
→ 개념 카드: [현재 오더](concepts/current-order.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)
- 쏜 프레임은 탄을 읽지 않고 [Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)이 오른 프레임으로, 시전 유닛은 [Energy](reference.md#cunit-a2)가 준 프레임으로 잡는다.
- 뮤탈리스크는 공격 동작이 시작된 프레임(쿨다운이 30으로 오름) 1프레임 뒤 탄을 만들고, 2프레임 뒤 출발해 136픽셀 떨어진 드랍십에 약 11프레임 뒤 닿는다. 퀸은 에너지를 깎고 3프레임 뒤 탄을 만들어 256픽셀을 약 15프레임 난다. 럴커 가시는 쿨다운이 37로 오르고 2프레임 뒤부터 프레임당 약 18.75픽셀로 212픽셀을 나아간다. 그래서 뮤탈리스크·럴커는 쏜 뒤 3프레임, 퀸은 에너지가 준 뒤 6프레임에 넘기면 탄이 날고 있다.
- 다크 아콘으로 넘길 때는 오더 칸 다섯 개를 쓴다. [Order Target X](reference.md#cunit-58)에 사수 좌표, [Order Target Unit](reference.md#cunit-5c)에 사수를 넣고, [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 둔 뒤 [Main Order ID](reference.md#cunit-4d)에 [Use Ability (Mind Control)](reference.md#dat-orders-182)를 쓴다. 에너지가 150(`38400`) 이상이어야 하고, 주인은 시전이 끝나는 프레임에 바뀐다.
- 이관이 거절하는 유닛은 미리 거른다. [Status Flags](reference.md#cunit-dc)에 `0x40000000`이 켜진 환영, 미네랄·가스(`176`, `177`, `178`, `188`), 인터셉터(`73`), 스캐럽(`85`), [Units.dat - Advanced Flags](reference.md#eud-664080) 비트 `2`가 켜진 파워업이다.

```eps
function castMindControl(caster, target) {
    if (wread(caster + 0x64) != UID_DARK_ARCHON) return 0;
    if (wread(caster + 0xA2) < 38400) return 0;            // 에너지 150
    if (isSafeTransferUnit(target) == 0) return 0;
    if (bread(caster + 0x4C) == bread(target + 0x4C)) return 0;
    dwwrite(caster + 0x58, dwread(target + 0x28));          // Order Target X·Y
    dwwrite(caster + 0x5C, target);                         // Order Target Unit
    bwrite(caster + 0x4E, 0);                               // Main Order State
    bwrite(caster + 0x85, 0);                               // Order Queue Timer
    bwrite(caster + 0x4D, 182);                             // Use Ability (Mind Control)
    return 1;
}
```

### 쏜 유닛이 날아가는 중에 사라지면
유닛이 없어지면 엔진은 활성 탄 목록을 돌며 그 유닛을 가리키는 source를 0으로 지운다. 첫 타는 탄에 적힌 옛 주인의 업그레이드로 정상 명중하고, 쏜 유닛을 기준으로 하는 튕김은 그 자리에서 멈춘다.

## 주의 사항
- **[Player ID](reference.md#cunit-4c)를 직접 쓰지 않는다.** 플레이어 유닛 목록이 옛 주인 쪽에 남아, 그 유닛이 사라질 때 목록이 깨져 게임이 꺼진다. 반드시 `GiveUnits`나 Mind Control로 넘긴다.
- **첫 피해 전에 넘긴다.** 튕김 표적, 브루들링, 스플래시 면제는 피해 순간의 두 주인을 쓰므로 이미 맞힌 뒤에 넘기면 원판과 같다. Mind Control은 시전이 처리되는 프레임에 넘어가 `GiveUnits`보다 늦고, 다크 아콘이 사거리 밖이면 다가가는 동안 첫 타가 먼저 들어갈 수 있다.
- **사수 둘레에 같은 종류를 겹쳐 두지 않는다.** `GiveUnits`는 16픽셀 상자 안의 같은 종류 P2 유닛 1기를 넘기므로 다른 유닛이 넘어갈 수 있다. 함수는 사수 주인을 다시 읽어 `0`을 돌려주지만, 넘어간 다른 유닛을 되돌리지는 않는다.
- **넘긴 사수의 다음 공격을 막는다.** 넘긴 사수에는 원래 공격 오더가 남아 새 아군이 된 표적을 다시 쏠 수 있다. 영상은 이관을 확인한 프레임에 뮤탈리스크는 쿨다운을 160으로 올리고 멈추게 하며, 럴커는 쿨다운만 120으로 올려 가시 한 줄을 끝까지 보여 준다. 퀸은 그대로 둔다.
- **넘기는 때는 동기 칸으로만 고른다.** 이관은 정식 트리거 액션과 오더라 모든 플레이어에게 같은 프레임에 같은 결과가 나고, 전역 표도 바꾸지 않는다. 시점은 쿨다운·에너지 같은 동기 칸으로만 고른다. 영상 맵은 P1·P2의 Spawn Broodlings와 P1의 Mind Control을 연구 완료로 두고 P1·P2·P3를 서로 적으로 두었으며, 장면 키는 혼자 하는 맵에서만 맞다.
