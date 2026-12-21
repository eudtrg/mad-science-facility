# 드라군이 사방으로 뿌리는 대칭 탄막

## 영상 설명
- 가운데 드라군이 위쪽 오버로드 하나만 계속 조준하고 쏘는데, 탄이 좌우 대칭 쌍으로 나가며 각도가 돌아 나비 날개 모양 탄막이 펼쳐진다.
- 두 번째 막에서는 각도가 더 빨리 돌아 360도 이중 나선이 된다.
- 사방에서 몰려드는 저글링이 탄이 지나간 길의 폭발에 휩쓸려 정리된다. 화면 위에 발사각 값과 처치 수가 뜬다.

## 개념
```
 무기 Damage Factor = 2 ── 한 번에 두 발
        │  엔진이 1발엔 +발사각 회전, 2발엔 -발사각 회전을 더함
        ▼
 무기 Behavior = 9 ── 표적 좌표 대신 그 방향 그대로 (최대 사거리 + 20px) 지점까지 직선
        │
        ▼
 탄환 flingy → 스프라이트 510 ── 날아가는 동안 길마다 폭발(스프라이트 511)과 지면 스플래시
        │
 매 프레임: 발사각 회전 = (회전 + step) & 127 ── 7이면 나비형, 15면 이중 나선
```

### ① 탄환 몸 — 비어 있는 flingy에 럴커 가시 스프라이트
→ 개념 카드: [flingy](concepts/flingy.md)

다른 유닛이 쓰지 않는 [Right Upper Level Door](reference.md#dat-flingy-174)(flingy 174)를 탄환으로 쓴다.
- [Flingy.dat - Sprite](reference.md#eud-6ca318)를 럴커 가시 계열 스프라이트 [Subterranean Spines Hit](reference.md#dat-sprites-510)(`510`)로 잇는다.
- [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1536`(256이 1px/프레임이라 6px/프레임), [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `1536`(처음부터 같은 속도), [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `127`, [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1`(flingy 값대로 움직임).
- 스프라이트 [Subterranean Spines](reference.md#dat-sprites-511)(`511`)의 [Sprites.dat - Image](reference.md#eud-666160)를 [Explosion2 (Small)](reference.md#dat-images-332)(`332`)처럼 밝은 폭발로 바꾸면 궤적이 또렷이 보인다.

### ② 길 위 폭발 — 스프라이트 510의 원판 스크립트가 다 한다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

스프라이트 510의 원판 스크립트는 탄환이 살아 있는 동안 지나가는 길마다 땅 위에 자식 스프라이트 511을 만들고 지면 스플래시를 계속 부른다. 그래서 탄이 지나간 경로 전체에 폭발과 적 스플래시 피해가 이어진다. 발사 방향 계산과 경로 스플래시는 엔진이 다 처리하고, 트리거는 발사각 한 바이트만 고치면 된다.

### ③ 대칭 쌍발과 직선 관통 — 무기 칸 설정
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

쓸 무기 `W`는 럴커 무기([Subterranean Spines](reference.md#dat-weapons-109), `109`)가 아닌 일반 무기로 고른다. 예제는 드라군 무기 [Phase Disruptor (Normal)](reference.md#dat-weapons-66)(`66`)이다.
- [Weapons.dat - Damage Factor](reference.md#eud-6564e0) `2`: 한 번에 두 발을 만들 때 엔진이 1발과 2발의 방향에 각각 `+발사각 회전`, `-발사각 회전`을 먼저 더한다. 좌우 대칭 쌍이 된다.
- [Weapons.dat - Behavior](reference.md#eud-656670) `9`: 표적 좌표 대신 그 발사 방향 그대로 `최대 사거리 + 20px` 바깥을 도착점으로 고정한다. [Weapons.dat - Maximum Range](reference.md#eud-657470) `300`이면 320px을 곧게 관통한다.
- [Weapons.dat - Graphics](reference.md#eud-656ca8) `174`, [Weapons.dat - Target Flags](reference.md#eud-657998) `3`(지상·공중), [Weapons.dat - Effect](reference.md#eud-6566f8) `3`(적 스플래시), [Weapons.dat - Splash Inner Radius](reference.md#eud-656888)·[Middle](reference.md#eud-6570c8)·[Outer](reference.md#eud-657780) 모두 `22`, [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `20`, [Weapons.dat - Cooldown](reference.md#eud-656fb8) `5`.

### ④ 발사각 돌리기 — 매 프레임 한 바이트
매 프레임 [Weapons.dat - Launch Spin](reference.md#eud-657888)에 일정한 간격을 더한다. `step = 7`이면 좌우 대칭 나비형, `step = 15`면 360도 이중 나선이 된다. 매 프레임 갱신하려면 하이퍼 트리거(`SetMemory(0x6509A0, SetTo, 0)`) 환경에서 돌린다.

```eps
function stepLaunchSpin(w, curSpin, step) {
    if (w >= 130) return curSpin;
    var nextSpin = (curSpin + step) & 127;
    bwrite(0x657888 + w, nextSpin);   // Weapons.dat - Launch Spin
    return nextSpin;
}

// 매 프레임
spin = stepLaunchSpin(66, spin, 7);   // 7: 나비형, 15: 이중 나선
```

### 쏠 거리가 없을 때
주변에 적이 없어도 계속 쏘게 하려면, 사거리 안에 체력을 매 프레임 채워 주는 적 더미(예제는 체력을 `5000 × 256`으로 유지하는 오버로드)를 두고 [Attack Unit (Normal)](reference.md#dat-orders-10)으로 붙잡아 둔다. 무적을 걸면 공격 대상에서 빠지므로 체력을 채우는 방식을 쓴다.

## 주의 사항
- **탄환·이펙트 칸이 차면 발사가 빠진다.** 탄환은 100개, 이펙트는 500개까지다. 연사가 너무 빠르거나 사거리가 너무 길면 먼저 차서 일부 발사가 생략되니, `Cooldown >= 5`, `Maximum Range <= 320` 선을 기준으로 맞춘다.
- **럴커 무기 109는 쓰지 않는다.** 럴커 무기는 중복 타격 방지 표와 소유자 제외 분기를 따로 타서 경로 폭발이 의도대로 겹치지 않는다.
- **바꾼 무기·flingy·스프라이트는 맵 전체가 같이 쓴다.** 무기 `W`를 쓰는 모든 유닛(예제면 모든 드라군)이 같은 탄막을 쏘고, 스프라이트 511의 그림을 바꾸면 럴커 가시 이펙트도 같이 바뀐다.
