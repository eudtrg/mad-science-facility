# 맞을 때마다 마법으로 받아치는 건물

## 영상 설명
- 1막(`[J]`): 마린·드라군이 멀리서 포톤 캐논을 쏘자, 손상이 늘 때마다 캐논이 조준한 적 무리 위에 사이오닉 스톰이 떨어져 공격대가 녹는다.
- 2막(`[K]`): 떠 있는 테란 배럭이 공격자를 조준한 채 맞을 때마다 야마토를 쏜다. 전투가 끝나고 SCV 6기가 공중에서 수리하면 불타던 손상이 사라지고, 다음 공격대가 오자 다시 야마토로 받아친다.
- 3막(`[L]`): 누를 때마다 반격 마법이 스톰 → 야마토 → EMP → 스테이시스로 바뀌며 새 공격대가 들어온다.

## 개념
```
 건물이 맞아 손상 단계가 내려감 ── 손상 겹그림(이미지 450~493) 생성
        │  원거리·스플래시 피해면 이때 "지금 처리 중인 유닛"이 비어 있음
        ▼
 ① 겹그림 iscript = 90 ── 1틱 기다린 뒤 이미지 252를 붙임
        │  1틱 뒤엔 일반 유닛 갱신 단계라 본체가 채워져 있음
        ▼
 ② 이미지 252 iscript = 314 ── 44틱 뒤 본체 문맥에서 castspell, 50틱에 스스로 사라짐
        │
        ▼
 ③ castspell ── 지금 오더(10 또는 19)의 Targeting 무기를 조준 중인 표적에 시전
        │
 ④ 수리·재생으로 체력 회복 → 큰 불꽃이 작은 불꽃으로 바뀔 때도 반격 발동, 그 뒤 다시 장전
```

### ① 1틱 늦춘 중계 — 빈 문맥에서 터지지 않게
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

완성 건물의 체력 단계가 내려가면 손상 겹그림([Flames1 Type1 (Small)](reference.md#dat-images-450)부터 [Flames8 Type3 (Large)](reference.md#dat-images-493)까지)이 생긴다. 원거리 탄환이나 스플래시로 맞은 경우 이 순간은 탄환 갱신 단계라 "지금 처리 중인 유닛" 전역 값이 0이다.
- 여기에 첫 틱부터 본체 유닛을 읽는 스크립트 314를 바로 걸면 그 자리에서 게임이 꺼진다.
- 그래서 450~493의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `90`으로 바꾼다. 스크립트 90은 첫 틱에 `wait 1`로 쉬고 이미지 252를 붙인다.
- 1틱 뒤엔 일반 유닛 갱신 단계라 맞은 건물이 본체로 채워져 있고, 이때 이미지 252의 스크립트가 시작된다.

### ② 시전 스크립트 314 — 붙은 지 44틱에 마법을 건다
이미지 [Siege Tank (Tank) Base Shadow](reference.md#dat-images-252)의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 원판 `Init castspell` 스크립트인 `314`로 바꾼다.
- 314는 생긴 지 44틱(중계까지 합쳐 피격 45틱 뒤, 약 1.9초)에 본체 문맥에서 `castspell`을 실행하고, 50틱에 `end`로 스스로 사라진다.
- 252는 51장짜리 그림자 그림이라 [Images.dat - Graphics Turns](reference.md#eud-66e860)를 `0`으로 꺼서 0~10번 장만 쓰게 고정한다. HD·SD 모두 안전한 범위다.

```eps
function installCounterspellRelay() {
    for (var j = 0; j < 44; j++) {                    // 이미지 450~493
        dwwrite(0x66EC48 + (450 + j) * 4, 90);        // wait 1 -> 이미지 252
    }
    bwrite(0x66E860 + 252, 0);                        // 252 회전 끄기
    dwwrite(0x66EC48 + 252 * 4, 314);                 // Init castspell
}
```

### ③ 전투 오더로 시전 — 마나·기술 없이 조준 중인 표적에
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

`castspell`은 건물의 지금 오더가 가리키는 [Orders.dat - Targeting](reference.md#eud-665880) 무기를, 그 순간 오더가 조준하고 있는 표적과 좌표에 시전한다. 일반 전투 오더 [Attack Unit (Normal)](reference.md#dat-orders-10)과 [Attack (Building)](reference.md#dat-orders-19)은 [Orders.dat - Energy Technology](reference.md#eud-664e00)가 `44`(없음)이고 [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)이 `1`이라, 마나·기술·사거리·시야를 보지 않고 바로 건다.
- 두 오더의 Targeting에 반격 마법을 넣는다: [Yamato Gun](reference.md#dat-weapons-30) `30`, [Psi Storm](reference.md#dat-weapons-84) `84`, [EMP Shockwave](reference.md#dat-weapons-33) `33`, [Stasis Field](reference.md#dat-weapons-83) `83`.
- 포톤 캐논은 조준 중에 오더 19, 떠 있는 배럭은 오더 10에 있으므로 각각 그 칸의 마법이 나간다.
- 마법은 맞은 순간의 공격자가 아니라 피격 45틱 뒤 건물이 조준하고 있는 표적에 떨어진다.

### ④ 떠 있는 배럭 요새와 자동 재장전
→ 개념 카드: [현재 오더](concepts/current-order.md)

배럭은 공격 동작 머리가 없어서 일반 무기를 주면 쏘는 순간 바위(고인돌)가 생긴다. 쓰지 않는 무기 [Unknown129](reference.md#dat-weapons-129)를 조준 전용으로 만든다.
- 무기 129: [Weapons.dat - Target Flags](reference.md#eud-657998) `0x0003`(지상·공중), [Weapons.dat - Minimum Range](reference.md#eud-656a18) `10000`, [Weapons.dat - Maximum Range](reference.md#eud-657470) `500`. 최소 사거리가 최대보다 커서, 배럭은 공격자를 오더 10으로 붙잡고 사거리 안에서 멈춰 서지만 쏘기 직전 최소 사거리 검사에서 빠져나와 표적만 쥐고 있는다.
- [Terran Barracks](reference.md#dat-units-111): [Units.dat - Human Init Action](reference.md#eud-662268)·[Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Idle Order](reference.md#eud-664898)를 [Guard (Player)](reference.md#dat-orders-3)(`3`), [Units.dat - Attack Unit Order](reference.md#eud-663320) `10`, [Units.dat - Attack Move Order](reference.md#eud-663a50) `14`, [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0) `129`(타격 수 `1`), [Units.dat - Seek Range](reference.md#eud-662db8) `10`, [Units.dat - Right-click Action](reference.md#eud-662098) `1`로 두고 [Units.dat - Advanced Flags](reference.md#eud-664080)에 자동 공격 비트 `0x10000000`을 더한다.
- 이륙해도 완성·기계 속성이 남아 SCV 공중 수리([Repair Unit (SCV)](reference.md#dat-orders-34))를 받는다. 포톤 캐논에는 체력 재생 비트 `0x80`을 더한다.
- 체력이 돌아오면 엔진이 손상 겹그림을 떼며 [Building Overlay State](reference.md#cunit-a7)를 되돌린다. 큰 불꽃(`472`~`493`)이 작은 불꽃(`450`~`471`)으로 바뀔 때는 새 겹그림이 붙어 반격이 한 번 더 나가므로, 많이 부서진 건물이 싸우면서 수리나 재생을 받으면 맞지 않아도 조준하던 적에게 반격한다. 단계가 다시 내려가면 새 겹그림이 생겨 반격이 또 나간다.

## 주의 사항
- **손상 단계 나눗셈이 0이 되지 않게 체력을 맞춘다.** 겹그림의 단계 수 `N`([Images Damage Overlay Frame](reference.md#eud-5240d0)의 그 이미지 칸)이 `2` 이상이고, `(최대 체력 - 최대 체력 / 3) >= N + 1`이어야 한다. 시연은 [Units.dat - Max HP](reference.md#eud-662350)를 포톤 캐논 `1000 × 256`, 배럭 `900 × 256`으로 둔다. 건물 현재 [HP](reference.md#cunit-08)는 최대 체력을 넘기지 않는다.
- **오더 10·19의 무기 표적 검사는 `1`을 유지한다.** 0이면 시전 경로가 달라진다.
- **시즈 탱크를 쓰지 않는다.** 중계 이미지 252는 원판 시즈 탱크 그림자라서, 이 기법을 켠 맵에 시즈 탱크가 나오면 그림자가 스크립트 314를 돈다.
- **바꾼 표는 모든 플레이어와 같은 종류 전체가 같이 쓴다.** 손상 겹그림 450~493, 이미지 252, 오더 10·19의 Targeting, 무기 129, 배럭·포톤 캐논 칸이 모두 전역이다. 손상 겹그림을 쓰는 건물은 누구 것이든 맞으면 이 중계를 타므로, 반격시킬 건물 구성을 맵 전체 기준으로 정한다.
