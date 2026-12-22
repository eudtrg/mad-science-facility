# 광물을 캐면서 미사일과 EMP를 쏘는 SCV

## 영상 설명
화면 아래 첫 줄은 모드, 이번 장면에서 나간 탄 수, 캐 온 광물, 적 보호막 합계를 보여 준다.

- `[J]`: SCV 4기가 광물 4덩이를, 프로브 2기가 광물 2덩이를 캔다. 캘 때마다 SCV는 안티매터 미사일 2발을 ±67.5°로, 프로브는 야마토 포 2발을 ±45°로 벌려 쏜다. 그사이 위쪽 광물 수가 8씩 오른다.
- `[K]`: SCV의 무기 14를 EMP로 바꾼다. 광물 바로 위에 드라군·아콘·아콘·드라군이 서 있고, SCV가 캘 때마다 그 광물에서 EMP가 터져 보호막 860이 0으로 떨어진다. SCV는 다치지 않고 계속 광물을 가져온다.
- `[L]`: 지금 장면을 원판 무기로 다시 시작한다. SCV는 원래 용접 불꽃만 튀기고 적 보호막은 860 그대로다. 한 번 더 누르면 바꾼 무기로 돌아간다. 일꾼을 직접 골라 다른 광물로 보내도 같은 탄을 쏜다.

## 개념
```
 ① 채굴 동작 15   ── 광물을 캐는 동안 SCV iscript 84가 9~11프레임마다 useweapon 14
        │            (프로브는 iscript 156의 useweapon 63) · 사거리·쿨다운·표적 검사 없음
        ▼
 ② 탄 생성        ── 일꾼 앞 20px · 일꾼이 보는 방향 · 표적은 캐는 광물
        │            Graphics가 0이 아니면 1발, Damage Factor 2면 같은 틱에 1발 더
        ├─▶ ③ V자 2연발 [J]      ── Launch Spin으로 두 발이 +·−로 갈림
        │                           Behavior 9: Maximum Range + 20px까지 직진
        └─▶ ④ EMP [K]            ── Effect 8: 탄이 사라진 자리 둘레 보호막·에너지 0
                                    둘레 크기 = 무기 33번의 Splash Inner Radius · 쏜 SCV만 뺌
```

### ① 채굴 동작이 무기를 쏜다 — 동작 15의 useweapon
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

[Harvesting Minerals](reference.md#dat-orders-87) 중인 일꾼은 동작 15를 돌린다. 이 동작에는 원판부터 무기 발사가 들어 있다.
- [Terran SCV](reference.md#dat-units-7) 그림([SCV](reference.md#dat-images-247), iscript 84): `playfram 34` → `useweapon 14` → `wait 1` → `playfram 17` → `waitrand 8 10`을 되풀이한다.
- [Protoss Probe](reference.md#dat-units-64) 그림([Probe](reference.md#dat-images-137), iscript 156): `useweapon 63` → `wait 1` → `waitrand 8 10`으로 [Particle Beam (Harvest)](reference.md#dat-weapons-63)를 같은 간격으로 쏜다.
- `useweapon`은 사거리·쿨다운·표적 플래그를 보지 않는다. [Weapons.dat - Graphics](reference.md#eud-656ca8)가 0이 아니면 탄을 만들고, [Weapons.dat - Damage Factor](reference.md#eud-6564e0)가 `2`면 같은 틱에 1발을 더 만든다.
- 원판 무기 14는 [Fusion Cutter Hit](reference.md#dat-flingy-141)을 [Weapons.dat - Behavior](reference.md#eud-656670) `5`(쏜 유닛 자리에 나타남)로 내고, [Weapons.dat - Effect](reference.md#eud-6566f8)와 피해량이 0이다. 광물 위 용접 불꽃이 이 탄이다.

### ② 탄 생성 — 일꾼 앞 20px, 표적은 광물
→ 개념 카드: [현재 오더](concepts/current-order.md)

- Harvesting Minerals는 일꾼이 광물 쪽으로 돌아서면 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)를 일꾼이 보는 방향으로 20px 앞 지점으로 바꾼다. 용접 끝이 닿는 광물 가장자리다.
- `useweapon` 탄은 이 지점에서 일꾼의 [Current Direction 1](reference.md#cunit-21)을 보고 태어난다. 표적은 [Order Target Unit](reference.md#cunit-5c)인 캐는 광물이고, 표적 좌표는 그 광물의 중심이다.
- 그래서 Behavior `0`(쫓지 않고 날아감)은 광물 중심까지 짧게 날아가 곧바로 사라진다. 미사일을 길게 보여 주려면 `9`(최대 사거리까지 감)를 준다. `9`는 [Weapons.dat - Maximum Range](reference.md#eud-657470) + 20px 앞을 도착점으로 고정하고 표적을 쫓지 않는다.

### ③ V자 2연발 — Damage Factor 2와 Launch Spin
→ 개념 카드: [flingy](concepts/flingy.md)

- [Weapons.dat - Launch Spin](reference.md#eud-657888)이 0이 아니면 같은 유닛이 잇달아 낸 탄의 방향에 +spin과 −spin을 번갈아 더한다. Damage Factor `2`면 `useweapon` 한 번이 두 발을 내므로 늘 V자 한 쌍이 된다.
- 방향은 한 바퀴가 256이라 `48`은 ±67.5°, `32`는 ±45°다. 탄은 그 방향으로 출발해 flingy의 가속·속도로 도착점까지 간다.
- `[J]`의 SCV는 [Anti-Matter Missile](reference.md#dat-flingy-154), 프로브는 [Yamato Gun](reference.md#dat-flingy-158)을 쓴다. 사거리는 둘 다 `48`(68px 비행), Spin은 `48`과 `32`다.
- Effect는 원판 `0` 그대로다. 탄이 사라질 때 피해 처리가 아무것도 하지 않아 터지는 그림만 남는다.

```eps
function patchHarvestWeapon(w, flingy, behavior, range, hits, spin) {
    restoreHarvestWeapon(w);                // 부팅 때 저장한 원판 줄에서 시작
    dwwrite(0x656CA8 + w * 4, flingy);      // Graphics: 탄
    bwrite(0x656670 + w, behavior);         // Behavior: 9 = 최대 사거리 + 20px까지 직진
    dwwrite(0x657470 + w * 4, range);       // Maximum Range: Behavior 9가 도착점에 쓴다
    bwrite(0x6564E0 + w, hits);             // Damage Factor: 2면 같은 틱에 한 발 더
    bwrite(0x657888 + w, spin);             // Launch Spin: 두 발이 +spin, −spin으로 갈린다
}
// [J] patchHarvestWeapon(14, 154, 9, 48, 2, 48) · patchHarvestWeapon(63, 158, 9, 48, 2, 32)
```

### ④ EMP — Effect 8, 크기는 무기 33번 칸
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

`[K]`는 원판 [EMP Shockwave](reference.md#dat-weapons-33)의 탄 칸 셋만 무기 14로 옮긴다. Graphics = [EMP Missile](reference.md#dat-flingy-151), Behavior `0`, Effect `8`이다. 피해량 0, Damage Factor 1, Launch Spin 0은 원판 무기 14 그대로다.
- EMP Missile은 광물 중심에 닿아 사라질 때 EMP 폭발 그림을 붙이고 탄 피해 처리를 부른다. 그 처리가 Effect `8`을 보고, 탄 자리를 가운데로 한 네모 안의 유닛마다 [Shield Points](reference.md#cunit-60)와 [Energy](reference.md#cunit-a2)를 0으로 쓴다.
- 체력은 건드리지 않는다. 환상([Status Flags](reference.md#cunit-dc) `0x40000000`)은 없애고, 스테이시스에 갇힌 유닛은 건너뛴다. 빠지는 유닛은 탄을 쏜 SCV와 그 [Sub Unit](reference.md#cunit-70)뿐이고, 소유자는 보지 않는다.
- 네모의 반 변은 쏜 무기가 아니라 무기 33번의 [Weapons.dat - Splash Inner Radius](reference.md#eud-656888)에서 읽는다. 원판 `64`라 광물 중심에서 가로·세로 64px 안이다. 시연은 프로토스를 광물 중심에서 40px 위에 세운다.
- 아콘은 보호막 350에 체력 10이지만 EMP만으로는 죽지 않는다. 보호막은 원판 속도로 다시 차므로, 옆에서 계속 캐는 동안만 0 근처에 머문다.

```eps
function patchHarvestEmp(w) {
    restoreHarvestWeapon(w);                // 부팅 때 저장한 원판 줄에서 시작
    dwwrite(0x656CA8 + w * 4, 151);         // Graphics: EMP Missile
    bwrite(0x656670 + w, 0);                // Behavior 0: 광물 중심으로 날아가 사라진다
    bwrite(0x6566F8 + w, 8);                // Effect 8: 사라진 자리 둘레 보호막·에너지 0
}
```

### 원판 줄 저장과 되돌리기
- 부팅할 때 무기 14·63·33의 줄을 24칸 모두 저장한다. 두 패치는 저장한 줄로 먼저 되돌린 뒤 쓰므로 `[J]`의 사거리·Spin이 `[K]`에 남지 않는다.
- `[L]`은 저장값과 다른 칸만 다시 쓴다. 시연은 4프레임마다 세 줄을 다시 읽어, 바꾼 칸 말고는 모두 저장값과 같은지, 무기 33번 줄이 그대로인지 확인한다.

## 주의 사항
- **무기 표는 맵 전체가 같이 쓴다.** 무기 14를 바꾸면 모든 플레이어의 SCV가 캘 때 같은 탄을 쏜다. 드론 그림의 동작 15에는 `useweapon`이 없어 드론에는 통하지 않는다.
- **EMP는 아군을 가리지 않는다.** 캐는 광물 중심에서 가로·세로 64px 안의 자기 프로브·질럿·실드 배터리도 보호막과 에너지를 잃는다. SCV와 커맨드 센터는 보호막·에너지가 없어 그대로다.
- **EMP 크기를 바꾸려면 무기 33번 칸을 바꿔야 한다.** 무기 14의 범위 칸은 읽히지 않는다. 33번을 바꾸면 사이언스 베슬의 EMP와 Effect 8을 쓰는 모든 탄이 같이 커진다.
- **날아가던 탄은 새 Effect로 터진다.** 탄 피해 처리는 탄이 사라지는 순간 그 무기의 Effect를 읽는다. 미사일이 날아가는 동안 EMP 패치로 바꾸면 그 미사일도 EMP로 터진다.
- **Behavior 9의 도착점은 일꾼이 보는 방향이 정한다.** 광물 아래에서 캐면 위로, 옆에서 캐면 옆으로 날아간다. Maximum Range를 크게 주면 이웃 광물 줄 너머까지 간다.
- **범위 Effect에 피해를 주면 옆 일꾼이 맞는다.** Splash (Radial)은 쏜 SCV 하나만 빼므로 같은 광물 줄의 다른 일꾼이 다친다. 원판처럼 피해량 0을 두거나 Effect를 `0`·`8`로 둔다.
- **탄 칸이 다 차면 그 한 번은 아무것도 쏘지 않는다.** 일꾼이 많은 맵에서 Damage Factor 2를 주면 다른 유닛의 공격 탄도 같은 한도에 걸린다.
