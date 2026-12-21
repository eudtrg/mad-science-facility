# 속도를 자유롭게 조절하는 리버 스캐럽

## 영상 설명
리버와 적 표적이 240픽셀 사격장에 나란히 선다. 아래 줄은 현재 단계와 각 레인의 비행 틱 수다.

- `[J]` **기본 스크립트 경로 (0.5배·1배·1.5배·2배 동시 발사)**: 리버 4기가 같은 틱에 쏜 스캐럽이 인스네어 0.5배(`8px/f`), 원판 1배(`16px/f`), 스팀 1.5배(`24px/f`), 속도 벡터 직접 쓰기 2배(`32px/f`)로 나란히 날아가 순서대로 터진다.
- `[K]` **이동 방식 전환 (0.25배·0.5배·1배·2.5배 동시 발사)**: 같은 4레인에서 이동 방식을 바꿔 0.25배(`4px/f`) 초저속부터 2.5배(`40px/f`) 고속까지 한 번에 비교한다. 0.25배 스캐럽도 잔상과 폭발이 멀쩡하고 90틱 수명 안에 표적에 닿아 터진다.
- `[L]` **360도 곡선 유도 (이동 표적 추적)**: 위아래로 왕복하는 적 시즈 탱크 두 대를 향해 0.4배 저속 스캐럽과 2.5배 고속 스캐럽을 쏜다. 두 발 모두 진행 방향이 바뀌어도 속도가 풀리지 않고 곡선으로 꺾어 명중한다.

## 개념
```
 원판 스캐럽 (Flingy Movement Type = 2, iscript 160이 매 프레임 setflspeed 2048 + move 16 실행)
   │
   ├─ ① 상태이상 보정 (0.5배 · 1.5배)
   │     Ensnare Timer(+0x116) / Stim Timer(+0x115) · Status Flags(0x10000000)
   │     → iscript move 16의 내장 보정 분기가 8px/f 또는 24px/f로 계산한다
   │
   ├─ ② 속도 벡터 직접 쓰기 (2배 직진)
   │     Current Speed 1(+0x38 == 4096)은 두고 Move Speed On X/Y-Axis(+0x40/+0x44)만 2배로 쓴다
   │     → 직선 구간을 32px/f로 날아가고, 표적 16px 안에서는 엔진이 정상 스냅한다
   │
   └─ ③ 이동 방식 전환 (0.25배~2.5배 임의 속도 · 360도 유도)
         Flingy Movement Type(+0x27) = 1 · Acceleration(+0x48) = 0x7FFF · Top Speed(+0x34) 매 프레임 쓰기
         → 다음 프레임 이동 갱신이 방향표 × Top Speed로 벡터를 다시 만들어 어떤 각도에서도 원하는 속도로 쫓는다
```

### ① 상태이상 보정 — 원판 `move 16`의 배율을 탄다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

스캐럽(유닛 `85`)은 [Flingy Movement Type](reference.md#cunit-27)이 `2`이고, 걷기 스크립트(`160`)가 매 프레임 `setflspeed 2048`과 `move 16`을 실행한다. 그래서 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)나 [Flingy Top Speed](reference.md#cunit-34)만 고쳐서는 속도가 달라지지 않는다.
- `move 16`은 기본 `4096`(`16px/f`)을 만든 뒤 유닛의 상태이상 보정 `b = (Stim ≠ 0) + (Speed Flag ≠ 0) − (Ensnare ≠ 0)`을 적용한다.
- [Ensnare Timer](reference.md#cunit-116)를 `64`처럼 0이 아니게 유지하면 `b < 0`으로 절반인 `2048`(`8px/f`, **0.5배**)이 된다.
- [Stim Timer](reference.md#cunit-115)를 0이 아니게 두거나 [Status Flags](reference.md#cunit-dc)의 속도 업그레이드 비트(`0x10000000`)를 켜면 `b > 0`으로 `6144`(`24px/f`, **1.5배**)가 된다. 둘을 동시에 켜도 엔진 상한은 1.5배다.

### ② 속도 벡터 직접 쓰기 — 도착 스냅을 지키며 2배로 날린다
→ 개념 카드: [flingy](concepts/flingy.md)

한 프레임은 유닛 이동 → 스프라이트·iscript → 트리거 순으로 돈다. 트리거 시점에는 이번 프레임 `move 16`이 다음 프레임용 [Current Speed 1](reference.md#cunit-38)과 [Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)를 이미 채워 둔 상태다.
- [Current Speed 1](reference.md#cunit-38)은 `4096` 그대로 두고 [Move Speed On X-Axis](reference.md#cunit-40)에만 `8192`(`32px/f`)를 쓰면, 다음 프레임 이동이 방향 변화가 없을 때 이 성분을 그대로 더해 **2배**로 전진한다.
- 표적 도착 스냅 판정은 벡터 크기가 아니라 [Current Speed 1](reference.md#cunit-38)과 남은 거리를 비교한다. `+0x38`을 건드리지 않았으므로 표적 16픽셀 안에 들어오면 지나치지 않고 깔끔하게 멈춰 터진다.
- 평지 직선에서도 길찾기가 중간 [Next Movement Waypoint X](reference.md#cunit-18)를 끼워 넣으면 `32px/f` 보폭이 중간 경유점을 지나쳐 되돌아가며 3틱을 잃는다. 경유지를 표적 X·현재 Y로 바로 잇고 [Velocity Direction 1](reference.md#cunit-23)·[Current Direction 2](reference.md#cunit-4a)를 동쪽(`64`), [Status Flags](reference.md#cunit-dc)의 충돌 무시(`0x200000`)를 함께 유지하면 전 구간을 매 틱 `32px/f`로 통과한다.

```eps
// 경로 ① · ② (원판 이동 방식 +0x27 == 2 유지, 날아가는 스캐럽에 매 프레임 호출)
function applySlowEnsnare(scarab) { bwrite(scarab + 0x116, 64); } // 0.5배 (8 px/f)
function applyFastStim(scarab)    { bwrite(scarab + 0x115, 64); } // 1.5배 (24 px/f)
function applyDirectVelocityEast(scarab, vx, targetX) {           // 2.0배 직진 (vx = 8192)
    dwwrite(scarab + 0xDC, dwread(scarab + 0xDC) | 0x00200000);   // 고속 보폭 충돌 우회 방지
    if (dwread(scarab + 0x38) == 4096) {
        const uy = wread(scarab + 0x2A);
        dwwrite(scarab + 0x18, (uy << 16) | targetX);             // 중간 경유점 우회 제거
        bwrite(scarab + 0x23, 64); bwrite(scarab + 0x4A, 64);     // 동쪽 고정
        dwwrite(scarab + 0x40, vx); dwwrite(scarab + 0x44, 0);
    }
}
```

### ③ 이동 방식 전환 — 원판 스크립트 그대로 0.25배~2.5배 360도 유도
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

다른 유닛의 저속 스크립트를 [Images.dat - Iscript ID](reference.md#eud-66ec48)에 억지로 끼우면 스캐럽 그래픽(17프레임) 밖 프레임을 불러 깜빡이고, 폭발 애니메이션이 비어 있을 때 0번 스프라이트(바위 그림)가 튀어나온다. 원판 스크립트 `160`을 한 글자도 바꾸지 않고 임의 속도를 내는 길이 따로 있다.
- 날아가는 스캐럽([Move&Attack (Scarab)](reference.md#dat-orders-65), 상태 `6` 미만)에 [Flingy Movement Type](reference.md#cunit-27) `1`과 [Flingy Acceleration](reference.md#cunit-48) `0x7FFF`를 쓰고, 매 프레임 [Flingy Top Speed](reference.md#cunit-34)에 원하는 속도(`픽셀/프레임 × 256`)를 다시 쓴다.
- 스크립트 `160`이 프레임마다 `setflspeed 2048`과 `move 16`을 실행해도, 트리거가 프레임 끝에서 `+0x34`를 덮어써 두면 다음 프레임 이동 갱신이 가속도 `0x7FFF`로 속력을 즉시 `+0x34`에 맞추고 [Current Direction 2](reference.md#cunit-4a) 기준 `(X, Y)` 속도 벡터를 새로 뽑아 준다.
- 이동 방식이 `2`가 아니면 회전 반경이 절반으로 적용되므로 [Flingy Turn Radius](reference.md#cunit-22)를 원판 `27`의 두 배인 `54`(급선회 유도는 `120`)로 두면 원판 이상으로 부드럽게 꺾는다.
- `1024`(0.25배 `4px/f`)부터 `10240`(2.5배 `40px/f`)까지 잔상(`sprol 373`)과 폭발(`useweapon 82`)이 모두 원판 그대로 동작하고, 전역 DAT 표를 전혀 건드리지 않는다.

```eps
// 경로 ③ (원판 iscript 160 무수정 · 임의 속도 + 360도 곡선 유도, 매 프레임 호출)
function applyFlingySpeed(scarab, speedPx256, turnRadius) {
    if (speedPx256 > 4096) dwwrite(scarab + 0xDC, dwread(scarab + 0xDC) | 0x00200000);
    bwrite(scarab + 0x27, 1);           // Flingy Movement Type: 2 -> 1
    wwrite(scarab + 0x48, 0x7FFF);      // Flingy Acceleration: 1틱 만에 목표 속도 고정
    bwrite(scarab + 0x22, turnRadius);  // Flingy Turn Radius (모드 1에서 절반 적용)
    dwwrite(scarab + 0x34, speedPx256); // Flingy Top Speed: setflspeed 2048 뒤에 매 프레임 갱신
}
```

## 주의 사항
- **매 프레임 실행이 필요하다.** 경로 ②의 속도 벡터는 `move 16`이, 경로 ③의 [Flingy Top Speed](reference.md#cunit-34)는 `setflspeed 2048`이 매 프레임 덮어쓴다. 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)와 함께 매 틱 갱신한다.
- **경로 ②는 직진 구간 전용이다.** 회전하거나 움직이는 표적을 쫓아 [Current Direction 2](reference.md#cunit-4a)가 바뀌는 틱에는 엔진이 `+0x38` 기준으로 속도 벡터를 즉시 다시 계산한다. 대각선·이동 표적 추적에는 경로 ①이나 ③을 쓴다.
- **초저속은 스캐럽 90틱 수명 안에서 정한다.** [Move&Attack (Scarab)](reference.md#dat-orders-65)은 발사 시 [Remove Timer](reference.md#cunit-110)를 `90`으로 건다. `0.25배`(`4px/f`)는 90틱 동안 최대 360픽셀을 날아 리버 사거리(256픽셀) 안 표적에 여유 있게 닿지만, `2px/f` 이하는 240픽셀 도달 전에 수명이 다해 자폭할 수 있다.
- **폭발 단계(`Main Order State == 6`)에 들어가면 건드리지 않는다.** 날아가는 중(`order == 65 && orderState < 6`)에만 속도를 쓰고, 격납고 안 스캐럽은 건드리지 않는다.
- **멀티플레이에서는 동기 실행이 필수다.** 유닛 이동과 전투 판정을 직접 바꾸므로 모든 플레이어가 같은 틱에 같은 값을 써야 방이 갈리지 않는다.
