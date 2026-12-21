# 32프레임 피격 무적이 붙은 화염 고리

## 영상 설명
왼쪽과 오른쪽에 화염 쌍고리를 쏘는 발사자와 울트라리스크가 하나씩 있다. 두 고리는 무기 번호만 다르고 제원이 같다.

- `[J]`: 양쪽이 동시에 쏜다. 왼쪽(일반 무기) 고리는 2프레임마다 맞혀 울트라리스크를 순식간에 녹이고, 오른쪽(무기 109) 고리는 계속 울트라리스크 둘레를 돌아도 32프레임에 한 대씩만 들어간다.
- `[K]`: 오른쪽 발사자를 없애면 남은 고리가 곧장 2프레임 연타로 바뀌어 울트라리스크 체력이 빠르게 깎인다.
- `[L]`: 아레나를 초기화하고 다시 쏜다.

## 개념
```
 화염 쌍고리 탄 (2프레임마다 폭발 판정)
        │ 폭발 종류가 스플래시(2·3·5)이고 무기 번호가 109면
        ▼
 ① 전용 처리기   ── 32프레임 × 16쌍 링 버퍼에 (공격자, 표적)이 있으면 피해 0
        │
        ├─ 다른 발사자 ── 쌍이 다르다 → 각자 따로 32프레임
        └─ 발사자 죽음 ── 발사자 칸이 0 → 링 버퍼를 건너뜀 → 2프레임 연타   ②
        
 ③ 공전 고리     ── 비미사일 flingy로 반경 약 122픽셀을 돌고, 스플래시 132로 표적을 덮는다
```

### ① 무기 109 전용 처리기 — 같은 쌍은 32프레임에 한 번
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

탄이 터질 때 피해를 나누는 곳은 [Weapons.dat - Effect](reference.md#eud-6566f8)가 스플래시 계열(`2`, `3`, `5`)이면, [Weapons.dat - Behavior](reference.md#eud-656670)와 상관없이 무기 번호가 `109`(원판 러커 가시)인지 본다. 109면 일반 스플래시 대신 전용 처리기로 보낸다.
- 발사자가 살아 있으면 전역 링 버퍼(32프레임 × 프레임당 16쌍, 모두 512칸)를 차례로 훑는다. 같은 `(공격자, 표적)` 쌍이 이미 있으면 바로 0을 돌려주어 체력도 실드도 깎지 않는다.
- 엔진은 매 프레임 한 묶음(16쌍)씩 돌아가며 비운다. 그래서 첫 피격 뒤 정확히 32프레임(약 1.33초)이 지나야 다음 한 대가 들어간다.
- 이 처리기는 [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) 하나를 100% 피해 반경으로 쓰고, [Weapons.dat - Splash Outer Radius](reference.md#eud-657780)는 후보를 찾는 상자 크기로만 쓴다. 바깥 반경은 안쪽 반경 이상으로 둔다.

### ② 발사자별 창과 고아 탄환 — 열쇠는 (공격자, 표적) 쌍이다
링 버퍼의 열쇠는 표적 하나가 아니라 공격자와 표적의 쌍이다.
- 무기 109를 쓰는 발사자 2기가 같은 표적을 때리면 쌍이 서로 달라서, 각자 따로 32프레임 창으로 때린다.
- 발사자가 죽거나 지워지면 엔진의 탄환 정리 과정이 살아 있는 탄의 발사자 칸을 `0`으로 지운다. 다음 2프레임 타격 때 처리기는 발사자가 `0`인 것을 보자마자 링 버퍼 검사를 통째로 건너뛰고 바로 피해를 준다. 남은 고리가 곧장 2프레임 연타(16배 빠르기)로 바뀐다.

### ③ 공전 고리 — 표적 둘레를 도는 비미사일 탄
→ 개념 카드: [flingy](concepts/flingy.md) · [이미지와 iscript](concepts/iscript.md)

무기 109의 탄을 유도 탄 대역 밖의 flingy 173으로 바꾸고 튕김 행동으로 표적을 쫓게 하면, 수명이 끝나지 않고 표적 둘레를 계속 돈다. 그 스프라이트가 2프레임마다 스플래시를 되풀이해 연타가 된다.
- **flingy 173**: [Flingy.dat - Sprite](reference.md#eud-6ca318) `510`(2프레임마다 스플래시를 되풀이하는 스프라이트), [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)와 [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `3072`(12픽셀/프레임, 쏘자마자 최고 속도), [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `8`, [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1`(감속 없는 등속). 실제 회전량은 프레임당 4/256이라 반경 약 122픽셀(3072 ÷ (2π × 4) ≈ 122), 주기 64프레임으로 돈다.
- **무기 109**: [Weapons.dat - Graphics](reference.md#eud-656ca8) `173`, [Weapons.dat - Behavior](reference.md#eud-656670) `7`(튕김 추적), [Weapons.dat - Effect](reference.md#eud-6566f8) `3`, 스플래시 세 반경 모두 `132`, [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `20`. [Weapons.dat - Damage Factor](reference.md#eud-6564e0) `2`와 [Weapons.dat - Launch Spin](reference.md#eud-657888) `64`로 시계·반시계 두 발을 함께 쏜다. 사거리는 [Weapons.dat - Minimum Range](reference.md#eud-656a18) `64`~[Weapons.dat - Maximum Range](reference.md#eud-657470) `160`이고, [Weapons.dat - Target Flags](reference.md#eud-657998) `3`, [Weapons.dat - Damage Type](reference.md#eud-657258) `3`, [Weapons.dat - Attack Angle](reference.md#eud-656990) `128`로 둔다.
- 중심에서 약 128픽셀 떨어져 쏘고, 반경 약 122픽셀로 돌며 132픽셀 스플래시가 표적 중심까지 덮는다. 탄이 표적 충돌 상자로 말려 들어가지 않고 계속 돌면서 2프레임마다 판정을 이어 간다.
- 주 이미지 985의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)는 `0`으로 둔다. `Anim 2`·`Anim 13` 요청을 무시해 공전 중 바위가 생기지 않는다.
- 쏠 유닛의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)과 [Units.dat - Air Weapon](reference.md#eud-6616e0)을 `109`로 둔다.
- 고르면 지면 잔상 스프라이트 511의 [Sprites.dat - Image](reference.md#eud-666160)를 `332`로 바꿔, 18프레임 뒤 `end`로 깔끔히 끝나는 화염 잔상을 입힐 수 있다.

```eps
// configureOrbitWeapon: 무기 109에 공전 쌍고리 제원을 넣는다
dwwrite(0x656CA8 + wid * 4, fid);       // Graphics = flingy 173
bwrite(0x656670 + wid, 7);              // Behavior: 튕김 추적
bwrite(0x6566F8 + wid, expType);        // Effect: 2·3·5만
wwrite(0x656888 + wid * 2, rad);        // Splash Inner = 실제 피해 반경
wwrite(0x6570C8 + wid * 2, rad);        // Splash Middle
wwrite(0x657780 + wid * 2, rad);        // Splash Outer = 탐색 상자
wwrite(0x656EB0 + wid * 2, dmg);        // Damage Amount
bwrite(0x6564E0 + wid, 2);              // Damage Factor: 두 발
bwrite(0x657888 + wid, 64);             // Launch Spin: 시계·반시계로 벌림
```

## 주의 사항
- **고친 칸은 모두 전역이다.** 무기 109(원판 러커 가시와 같은 칸), flingy 173, 스프라이트 511의 이미지, 이미지 985의 전체 iscript 칸, 유닛 무기 칸은 모든 플레이어가 같이 쓴다. 러커 가시도 함께 바뀐다. `restoreAll()`로 원래 값으로 되돌린다.
- **링 버퍼는 직접 읽거나 쓸 수 없고, 한 프레임 새 등록은 16쌍까지다.** 그 영역은 EUD로 닿지 않는다. 같은 프레임에 17번째부터 새로 맞은 표적은 피해는 받지만 등록이 빠져 그 프레임의 무적시간이 붙지 않는다.
- **같은 주인의 유닛만 빠진다.** 동맹 유닛은 스플래시에 맞는다.
- **궤도는 기본 규격을 지킨다.** 반경 약 60픽셀 이하의 좁은 궤도는 32~45프레임 안에 울트라리스크 같은 대형 표적의 충돌 상자로 말려 들어가 일찍 끝난다. 중심 거리 약 128픽셀, 반경 약 122픽셀, 스플래시 132픽셀을 지킨다.
- **크래시와 바위를 막는 조건을 지킨다.** 회전값은 `2` 이상(그 아래는 가까이서 0 나누기 크래시나 직선 이탈), flingy는 유도 대역(`141`~`171`, `201`~`206`) 밖, 폭발 종류는 `2`·`3`·`5`, 이미지 985의 전체 iscript는 `0`이어야 한다. 함수들이 이 조건을 강제한다.
- **공전 탄은 탄환 칸(100개)을 계속 차지한다.** 동시에 띄우는 고리 수를 제한한다.
