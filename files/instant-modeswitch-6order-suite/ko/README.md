# 즉시 끝나는 시즈·버로우·건물 이착륙

## 영상 설명
- `[J]` 왼쪽은 원판, 오른쪽은 기법을 쓴 시즈 탱크다. 시즈를 누르면 오른쪽은 3틱 만에 시즈 모드가 되어 왼쪽보다 먼저 포격하고, 언시즈는 1틱 만에 끝나 바로 움직인다.
- `[K]` 저글링·럴커·드론이 1틱 만에 잠복하고 3틱 만에 올라온다.
- `[L]` 애드온이 붙은 팩토리와 배럭이 바로 떠오르고, 착륙 자리에 닿자마자 내려앉는다. 팩토리는 애드온과 떨어졌다가 다시 붙는다.

## 개념
```
 플레이어 명령 (원판 버튼 · 단축키 · Shift 예약) ──▶ 전환 오더가 걸린다
        │
        ▼ 매 프레임 instantSwitchTick(u)
 ① 엔진이 기다리는 것을 그 유닛 칸에서 바로 채운다
      감속·정지  ── Target Pos · Waypoint · 속도 · Movement Flags · Movement State
      선회       ── Current Direction = 96
      9틱 주기   ── Order Queue Timer = 0
      완료 신호  ── Main Order State · Order Signal 비트
        │
        ▼ 엔진의 원래 처리가 이어서 돈다 (종류 교체 · 충돌 · 타일 · 포탑 · 애드온 · 지형 검사)
 ② 시즈 3틱 · 언시즈 1틱    ③ 버로우 1틱 · 언버로우 3틱    ④ 이륙 1틱 · 착륙 도착 후 1틱
```

### ① 기다림 채우기 — 정지, 선회, 주기, 신호
→ 개념 카드: [현재 오더](concepts/current-order.md)
여섯 전환 오더는 몇 가지를 기다린다. 유닛이 멈추고, 방향을 맞추고, 느린 오더의 9틱 주기가 돌아오고, 애니메이션이 끝났다는 신호([Order Signal](reference.md#cunit-4f))가 오는 것이다. 이 조건을 그 유닛 칸에서만 바로 채우면, 엔진은 다음 단계로 넘어가 원래의 변신·충돌·타일맵·애드온 처리를 그대로 돈다.
- 정지: [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18), [Next Target Waypoint X](reference.md#cunit-1c)를 현재 좌표로 맞추고, [Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c)·[Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)를 `0`으로, [Movement Flags](reference.md#cunit-20)의 이동·감속 비트를 끄고(`& 0xF9`), [Movement State](reference.md#cunit-97)를 `6`으로 고정해 멈춘 프레임에 밀려가지 않게 한다.
- 주기: 느린 오더(116, 118, 74)는 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 내려 9틱 대기를 없앤다.
- 신호: [Main Order State](reference.md#cunit-4e)를 완료 직전 단계로 옮기고 Order Signal에 그 오더가 기다리는 비트(시즈 `0x01`, 버로우 `0x04`, 이착륙 `0x10`)를 켠다.
- 플레이어가 원판 버튼·단축키로 내린 지시와 Shift 예약은 그대로 남는다. 전역 표에 상태를 남기지 않으므로 함수 하나를 대상 유닛마다 부르면 된다.

### ② 시즈와 언시즈 — 포탑까지 한 번에 맞춘다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
[Siege Mode](reference.md#dat-orders-98)는 멈추고, 차체와 포탑 방향을 `96`으로 맞추고, 건물 겹침 검사를 통과하면 유닛 종류를 시즈 모드로 바꾼다. 그다음 상태 `3`에서 포탑 초기화의 53프레임 중단 불가 봉쇄와 신호 `0x01`을 기다린다.
- 첫 틱(상태 0~2): 정지시키고, 본체와 포탑([Sub Unit](reference.md#cunit-70))의 [Current Direction 1](reference.md#cunit-21)·[Velocity Direction 1](reference.md#cunit-23)을 `96`으로, 포탑의 이동 비트와 [Status Flags](reference.md#cunit-dc)의 중단 불가 비트(`0x2000`)를 끈다. 변신까지 바로 이어진다.
- 다음 틱(상태 3): 포탑의 중단 불가 비트를 다시 풀고 포탑 [Main Order Timer](reference.md#cunit-54)를 `0`으로, 본체 Order Signal에 `0x01`을 준다. 목표는 2틱이고, 시연에서는 3틱에 시즈를 마치고 원판보다 먼저 포격했다.
- [Tank Mode](reference.md#dat-orders-99): 포탑이 있는지 본 뒤 상태 `3`과 신호 `0x01`을 주면 1틱 만에 탱크 모드로 돌아온다.

```eps
// 언시즈(99): 포탑이 있어야 한다
if (ord == 99 && (uid == 30 || uid == 25)) {
    if (dwread(u + 0x70) == 0) return;        // Sub Unit이 0이면 엔진이 튕긴다
    bwrite(u + 0x4E, 3);                      // Main Order State: 완료 단계
    bwrite(u + 0x4F, bread(u + 0x4F) | 1);    // Order Signal: 0x01
}
```

### ③ 버로우와 언버로우 — 잠복 가능 비트로 가린다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
잠복할 수 있는 종류는 [Units.dat - Advanced Flags](reference.md#eud-664080)의 Burrowable 비트(`0x00100000`)로 가린다. 스파이더 마인(`13`)은 뺀다.
- [Burrow](reference.md#dat-orders-116): 정지시키고 상태 `2`, 신호 `0x04`, Order Queue Timer `0`을 같이 주면, 잠복 애니메이션이 시작된 같은 틱에 상태 3으로 이어져 1틱 만에 잠복한다.
- [Unburrow](reference.md#dat-orders-118): 상태 0의 원래 해제 절차는 건너뛰지 않는다. 모든 상태(0~3)에서 Order Queue Timer를 `0`으로 두고 상태 1·2에서만 신호 `0x04`를 줘 3틱 만에 끝낸다.
- 럴커(`103`)와 드론(`41`)은 공격 애니메이션이 프레임을 덮어쓰지 않는다. 잠복·해제 도중 공격이 끼어들면 땅속이나 흙더미 프레임에 굳으므로 [Ground Weapon Cooldown](reference.md#cunit-55)에 하한(럴커 `21`, 드론 `10`)을 둔다. 럴커의 20프레임 잠복 다이브도 이렇게 지켜진다.

```eps
// 버로우(116): 잠복 가능 종류이고 아직 잠복 전
if (ord == 116 && (fl & 0x10) == 0) {
    snapStop(u);
    dwwrite(u + 0xDC, (fl & 0xFFFFDFFF) | 0x1000);                 // Status Flags 정리
    bwrite(u + 0x4E, 2); bwrite(u + 0x4F, bread(u + 0x4F) | 4);    // 상태 2 + 신호 0x04
    bwrite(u + 0x85, 0);                                           // 9틱 주기 없앰
    if (uid == 103 && bread(u + 0x55) < 21) bwrite(u + 0x55, 21);  // 럴커 다이브 보호
}
```

### ④ 건물 이륙과 착륙 — 검사는 남기고 기다림만 없앤다
대상은 커맨드 센터, 배럭, 팩토리, 스타포트, 사이언스 퍼실리티, 감염된 커맨드 센터다.
- [Lift Off (Building)](reference.md#dat-orders-72)는 애드온을 떼고 타일을 비운 뒤 오더 칸만 [Is Lifting Off](reference.md#dat-orders-74)로 덮고 상태·신호·타이머는 그대로 둔다. 내려앉아 있고([Status Flags](reference.md#cunit-dc) `0x02`), 생산 중이 아니고([Build Queue 1](reference.md#cunit-98) `228`), 보조 오더가 쉬는 중([Secondary Order ID](reference.md#cunit-a6) `23`)인지 본 뒤, 정지·비행 속도([Flingy Top Speed](reference.md#cunit-34) `0x100`)·상태 `3`·신호 `0x10`·Order Queue Timer `0`을 넣으면 같은 프레임에 74의 완료 분기까지 이어서 돈다.
- [Land (Building)](reference.md#dat-orders-71)는 상태 0·1을 그대로 둔다. 이동, 지형·장애물 검사, 타일 예약이 모두 원래대로 돈다. 검사를 통과한 상태 `2`에서만 정지·상태 `3`·신호 `0x10`으로 바로 끝내고, 애드온도 원래대로 다시 붙는다. 장애물이 있는 자리에는 내려앉지 않는다.

## 주의 사항
- **부른 유닛에만 걸린다.** 전역 표는 [Units.dat - Advanced Flags](reference.md#eud-664080)를 읽기만 한다. 특정 플레이어나 영웅 유닛만 골라 넘기면 다른 유닛은 원판 그대로다. 플레이어가 원판 버튼·단축키로 쓰려면 시즈 모드(기술 `5`)와 버로우(기술 `11`)를 열어 둔다.
- **언시즈 전에 포탑을 꼭 확인한다.** [Sub Unit](reference.md#cunit-70)이 `0`이면 엔진이 튕기므로 이 검사를 빼지 않는다.
- **잠복 판별은 Burrowable 비트로 한다.** Organic 비트(`0x10000`)와 헷갈리면 엉뚱한 유닛에 버로우 처리가 걸린다.
- **행동할 수 없는 유닛은 건너뛴다.** 완성되지 않았거나 탑승·비활성 상태([Status Flags](reference.md#cunit-dc) `& 0x461`이 `0x001`이 아님)이거나 [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 남은 유닛은 손대지 않는다.
- **즉시 이착륙은 오르내리는 애니메이션을 건너뛴다.** 날고 있는 건물이 착지 다리 프레임(`playfram 0`)과 42픽셀 그림자 위치로 보인다. 튕기거나 고인돌(잘못된 바위 그래픽)이 생기지는 않는다. 어울리지 않는 맵은 `setAirBuildingsEnabled(0)`으로 시즈·버로우 4종만 켠다.
