# 움직이고 격추되는 다크 스웜 방어막

## 영상 설명
- P2의 다크 스웜이 혼자 좌우로 순찰하며 가운데 질럿을 덮는다. 마린들이 일제히 쏴도 질럿 체력이 그대로다.
- `[J]`로 게이트를 끄면 구름이 그대로 떠 있는데도 마린 사격이 바로 질럿에 박힌다. 다시 켜면 방어막이 돌아온다.
- `[K]`로 P1 레이스 편대를 어택땅으로 보내면 레이스가 움직이는 구름을 스스로 조준해 격추한다. `[L]`은 무대를 처음으로 되돌린다.

## 개념
```
 ① 전역 스위치 ── 완성 유닛 수 표의 [다크 스웜, P12] 칸
        │  0 → 다크 스웜 판정 자체를 건너뜀 / 1 이상 → 판정 시작
        ▼
 ② 구름 찾기 ── 주변 유닛 중 종류가 다크 스웜인지만 봄 (주인은 안 봄)
        │  → P2 소유 다크 스웜도 그대로 방어막
        ▼
 ③ 움직이는 몸 ── 특성 플래그(회전·이동·비행) + flingy 속도·선회 + 체력·크기
        │
        ▼
 ④ 순찰 오더 ── 사라지지 않게 하고 두 지점 사이를 왕복
```

### ① 전역 스위치 — 표 한 칸으로 맵 전체를 켜고 끈다
원거리 탄환의 다크 스웜 빗나감 판정은 [All Unit Counts Table](reference.md#game-3234)이 아니라 [Completed Unit Counts Table](reference.md#game-5cf4)의 다크 스웜·P12 칸부터 본다. 이 칸은 전역 표 안의 고정 항목 `0x5873F0`이다.
- 값이 `0`이면 주변 탐색 자체를 건너뛰어 다크 스웜 때문에 빗나가는 일이 없어진다. 높은 지형처럼 지형에 따른 빗나감 판정은 그대로 남는다.
- `1` 이상이면 다크 스웜 판정이 열린다. 구름 그림과 위치는 건드리지 않고 한 프레임 안에 바뀐다.
- 엔진의 완성 수 증감은 결과가 음수가 되면 `0`으로 맞춘다. P12 다크 스웜을 한 기도 두지 않으면 엔진이 이 칸을 건드릴 일이 없어 트리거가 혼자 쥔다.

### ② 주인을 안 보는 구름 찾기 — 플레이어 다크 스웜도 방어막이 된다
게이트를 지난 뒤 도는 탐색은 후보 유닛의 종류가 [Dark Swarm](reference.md#dat-units-202)(`202`)인지만 본다. P12 유닛 목록이나 [Player ID](reference.md#cunit-4c)는 보지 않는다. 그래서 P2 같은 일반 플레이어 소유 다크 스웜도 유닛 목록을 건드리지 않고 그대로 원거리 빗나감 방어막으로 동작한다.

### ③ 움직이는 몸 — 특성 플래그와 flingy
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

- [Units.dat - Staredit Availability Flags](reference.md#eud-661518) `0x1CF`: 실행 중 `CreateUnit`으로 만들 수 있게 한다.
- [Units.dat - Advanced Flags](reference.md#eud-664080) `0x18000004`: 회전(`0x10000000`)·이동(`0x08000000`)·비행(`0x4`)을 켜고 무적을 뺀다. 유닛이 생길 때 회전·이동 비트가 [Status Flags](reference.md#cunit-dc)로 복사되므로, 비행만 주면 이동 단계 `2`에 굳어 버린다. 비행을 뺀 `0x18000000`을 쓰면 지상 구름이 되어 구름 자신도 원거리 공격을 막는다.
- [Units.dat - Size Class](reference.md#eud-662180) `3`(대형): 원판 `0`이면 피해가 최소 0.5로 깎인다. [Units.dat - Movement Flags](reference.md#eud-660fc8) `197`(`0xC5`, 레이스와 같은 공중 이동). [Units.dat - Max HP](reference.md#eud-662350)는 `체력 × 256`(1 이상).

→ 개념 카드: [flingy](concepts/flingy.md)

- 다크 스웜 비행체([Dark Swarm](reference.md#dat-flingy-125)): [Flingy.dat - Movement Control](reference.md#eud-6c9858) `0`(flingy 값대로 이동), [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `900`, [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `60`, [Flingy.dat - Halt Distance](reference.md#eud-6c9930) `100`.
- [Flingy.dat - Turn Radius](reference.md#eud-6c9e20)는 반드시 `1` 이상(권장 `40`)으로 올린다. 원판 `0`이면 목적지에서 멀리 있는 동안 방향을 틀지 못한 채 직진하다가, 목적지 32픽셀 안에서 방향이 어긋나는 프레임에 0으로 나눠 게임이 꺼진다.
- 다크 스웜 이미지([Dark Swarm](reference.md#dat-images-337))는 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)가 `0`이라 엔진이 시작·사망 외의 걷기 동작 요청을 알아서 무시하고, 죽을 때도 정상으로 끝난다. 그래서 움직이거나 격추돼도 바위(고인돌)가 생기지 않는다.

### ④ 영구 순찰 — 사라지지 않게 하고 오가게 한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

만든 구름의 [Remove Timer](reference.md#cunit-110)를 `0`으로 두면 사라지지 않는다. 순찰은 목표 좌표와 오더 상태를 비운 뒤 [Patrol (Normal)](reference.md#dat-orders-152)을 직접 건다.

```eps
function setDarkSwarmGate(enable) {
    if (enable != 0) dwwrite(0x5873F0, 1);  // 완성 수 표 [다크 스웜, P12]
    else             dwwrite(0x5873F0, 0);
}
function patrolSwarm(u, dstX, dstY) {
    wwrite(u + 0x58, dstX);   // Order Target X
    wwrite(u + 0x5A, dstY);   // Order Target Y
    dwwrite(u + 0x5C, 0);     // Order Target Unit
    bwrite(u + 0x4E, 0);      // Main Order State
    bwrite(u + 0x54, 0);      // Main Order Timer
    bwrite(u + 0x85, 0);      // Order Queue Timer
    bwrite(u + 0x4D, 152);    // Patrol (Normal)
}
```

[Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)에 반환점을, [Order Target Unit](reference.md#cunit-5c)·[Main Order State](reference.md#cunit-4e)·[Main Order Timer](reference.md#cunit-54)·[Order Queue Timer](reference.md#cunit-85)에 `0`을 쓰고 [Main Order ID](reference.md#cunit-4d)를 `152`로 바꾼다.

### 방어막 크기는 가로 256픽셀까지 늘릴 수 있다
다크 스웜 탐색은 맵 로드 때 구한 최대 폭과 높이인 256×160픽셀로 탐색 창을 자른다. 구름을 만들기 전에 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)를 바꾸면 가로는 256픽셀(1.6배)까지 넓어지고, 세로는 160픽셀에서 막힌다. 디스럽션 웹과 달리 그보다 더 키우면 넓어지지 않고 덮는 범위가 상자의 오른쪽 아래로 밀린다.

## 주의 사항
- **바꾼 표는 모든 플레이어의 다크 스웜에 적용된다.** 원판 디파일러가 거는 P12 다크 스웜도 함께 공중·파괴 가능으로 바뀐다. 게다가 P12 구름이 생기고 사라질 때마다 엔진이 스위치 칸을 올리고 내린다. 디파일러를 쓰지 않는 맵에서 쓰거나, P12 구름에는 [Status Flags](reference.md#cunit-dc)의 무적 비트 `0x04000000`을 따로 켜 둔다.
- **안전 장치 셋은 꼭 지킨다.** 움직이기 전에 Turn Radius를 `1` 이상으로 두고, 이미지 337의 Use Full Iscript는 절대 `1`로 바꾸지 않는다. Advanced Flags에서 `0x18000000`을 빼면 순찰을 걸어도 제자리에 멈춘다.
- **다크 스웜은 고를 수 없다.** 클릭·드래그로 선택되지 않고 미니맵에도 안 나오므로 순찰·이동 오더나 트리거로만 움직인다. 적 대공 유닛의 자동 조준과 어택땅 격추는 정상으로 된다.
- **원판 규칙대로 뚫리는 공격이 있다.** 근접 공격은 피해가 줄지 않고 다크 스웜을 그대로 뚫는다. 스플래시 계열 무기([Weapons.dat - Effect](reference.md#eud-6566f8) `2`·`3`·`5`)도 피해는 들어가지만 표적에서 30픽셀 앞에서 터져, 시즈 탱크 포격처럼 안쪽 반경이 작은 무기는 구름 안에서 피해가 절반이나 1/4로 준다.
