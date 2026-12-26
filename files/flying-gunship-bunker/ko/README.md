# 보병이 안에서 쏘는 공중 벙커 수송선

## 영상 설명
왼쪽은 원판 그대로인 드랍십(마린 6 + 고스트 2), 오른쪽은 이 기법을 건 드랍십(마린 6 + 고스트 2)·셔틀(마린 6 + 파이어뱃 2)·오버로드(마린 4 + 고스트 4) 편대다.

- 왼쪽 드랍십은 적 위를 왕복해도 한 발도 쏘지 않고, 오른쪽 편대는 날면서 저글링·뮤탈리스크·오버로드를 쏜다.
- 오른쪽 편대가 서쪽으로 날아가는 동안 동쪽에 나타난 적도 뒤돌아 쏜다.
- 드랍십이 착륙해 승객을 내리면 보병들이 미끄러지지 않고 원래 속도로 걸어간다.

## 개념
```
 ① 벙커 수비 오더     ── 탄 보병의 현재 오더를 5로 두면 숨은 채로 사격 처리기에 들어간다
        │
 ② 벙커 표시는 끈 채  ── 벙커 탑승 비트를 꺼 두어 총구 불꽃 조회(크래시)를 건너뛴다
        │
        ▼ 매 프레임
 ③ 비행 이동 스냅     ── 숨은 보병을 비행 이동 + 초고속으로 수송선 위치에 붙인다
        │
 ④ 발사 직전 고정     ── 쏘기 직전 1~2프레임만 제자리에 묶어 뒤쪽 적도 돌아본다
        │
        ▼ 내리면
 ⑤ 하차 복구          ── 엔진이 안 되돌리는 이동 칸을 원판 보행값으로 되돌린다
```

### ① 벙커 수비 오더 — 수송선 안의 보병이 계속 쏜다
→ 개념 카드: [현재 오더](concepts/current-order.md), [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

수송선이나 벙커에 탄 유닛은 숨김 목록에 들어가 매 프레임 따로 처리된다. 수송선에 탄 보병은 원래 대기 오더로 내려가지만, 숨김 처리 분기에서 [Guard (Bunker)](reference.md#dat-orders-5)(오더 5)만은 "벙커에 탔는가"를 따져 강등하는 단계를 거치지 않고 곧장 사격 처리기로 들어간다. 그래서 탄 보병의 [Main Order ID](reference.md#cunit-4d)에 `5`를 한 번 넣어 두면 내리거나 죽을 때까지 계속 쏜다.
- [Order Queue Timer](reference.md#cunit-85)를 `0`으로 두면 9프레임 주기를 기다리지 않고 바로 사격 판정에 들어간다.
- 쓰는 칸은 모두 승객 한 기의 칸이라 전역 DAT는 바꾸지 않는다. 원하는 수송선의 승객에게만 골라 건다.

```eps
function armGunshipPassenger(u) {
    bwrite(u + 0x4D, 5);              // Main Order ID: Guard (Bunker)
    bwrite(u + 0x85, 0);              // Order Queue Timer: 바로 판정
    bwrite(u + 0x97, 7);              // Movement State: 비행 이동
    bwrite(u + 0x27, 1);              // Flingy Movement Type
    bwrite(u + 0x22, SNAP_TURN);      // Flingy Turn Radius: 127
    dwwrite(u + 0x34, SNAP_SPEED);    // Flingy Top Speed: 0x10000
    dwwrite(u + 0x38, SNAP_SPEED);    // Current Speed 1
    dwwrite(u + 0x3C, SNAP_SPEED);    // Move Speed
    wwrite(u + 0x48, SNAP_ACCEL);     // Flingy Acceleration: 0x7FFF
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFDFFFF); // 0x20000 끄기
}
```

### ② 벙커 표시는 끈 채 — 총구 불꽃 조회를 건너뛴다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

[Status Flags](reference.md#cunit-dc)의 벙커 탑승 비트 `0x20`은 일부러 켜지 않는다. 사격 처리기는 이 비트가 켜져 있을 때만 태운 쪽 이미지의 공격 오버레이 좌표표를 찾아 벙커 총구 불꽃을 띄운다. 드랍십·셔틀·오버로드는 이 좌표표가 비어 있어서, 켜 둔 채 승객이 공격 동작을 시작하는 순간 게임이 꺼진다. `0x20`이 `0`이면 총구 조회를 통째로 건너뛰고 탄환만 안전하게 나간다. 탄 상태는 수송선 탑승 비트 `0x40`으로 남는다.

### ③ 비행 이동 스냅 — 숨은 보병이 수송선을 따라간다
→ 개념 카드: [flingy](concepts/flingy.md)

사거리 계산과 탄환 출발점은 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)가 아니라 [Sprite](reference.md#cunit-0c) 쪽 좌표를 읽는다. 숨은 보병의 스프라이트 좌표도 엔진이 스스로 옮기게 하려고 이동 칸을 바꾼다.
- [Movement State](reference.md#cunit-97)를 `7`(비행 이동)로 두면 숨은 상태에서도 비행 이동 경로로 좌표가 갱신된다.
- [Flingy Movement Type](reference.md#cunit-27) `1`, [Flingy Top Speed](reference.md#cunit-34)·[Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c) `0x10000`(틱당 256픽셀), [Flingy Acceleration](reference.md#cunit-48) `0x7FFF`로 두고, 매 프레임 [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)와 [Next Movement Waypoint X](reference.md#cunit-18)·[Next Movement Waypoint Y](reference.md#cunit-1a)에 수송선 좌표를 쓴다. 보병이 매 프레임 수송선 위치로 바로 붙는다.
- [Flingy Turn Radius](reference.md#cunit-22)는 부호 8비트 최댓값 `127`로 둔다. 한 프레임에 한 바퀴를 다 돌 수 있다.

### ④ 발사 직전 고정 — 뒤쪽 적도 한 프레임에 돌아본다
비행 중에는 이동 목표와 현재 좌표가 다르면 보병이 수송선 진행 방향만 보고 표적 쪽 회전을 건너뛴다. 그래서 표적을 잡고 쏘기 직전인 1~2프레임만 이동 목표를 보병 자기 위치로 묶는다. 선회 반경 `127` 덕분에 정반대 뒤쪽 표적도 한 프레임 만에 돌아보고 쏜 뒤, 다음 프레임에 다시 수송선에 붙는다.
- 쏘기 직전의 조건은 [Order Target Unit](reference.md#cunit-5c)이 있고, [Order Queue Timer](reference.md#cunit-85)가 `0`, [Ground Weapon Cooldown](reference.md#cunit-55)이 `1` 이하, [Movement Flags](reference.md#cunit-20) `8`이 꺼져 있고, 수송선과 거리 차가 20픽셀 안쪽일 때다.

```eps
if (dwread(u + 0x5C) != 0 && bread(u + 0x85) == 0
    && bread(u + 0x55) <= 1 && (bread(u + 0x20) & 8) == 0
    && dx <= AIM_HOLD_MARGIN && dy <= AIM_HOLD_MARGIN) {
    wwrite(u + 0x18, ux); wwrite(u + 0x1A, uy);   // 제자리 고정 → 선회 후 발사
} else {
    wwrite(u + 0x18, tx); wwrite(u + 0x1A, ty);   // 평소: 수송선 좌표로 스냅
    dwwrite(u + 0x38, SNAP_SPEED);
    dwwrite(u + 0x3C, SNAP_SPEED);
}
```

### ⑤ 하차 복구 — 공중 반발 격자를 지키고 걸음으로 돌아간다
지상 보병이 [Status Flags](reference.md#cunit-dc)의 `0x20000`을 켠 채 이동 상태 `7`로 돌면 공중 유닛끼리 밀어내는 반발 격자에 자기를 올려 수송선을 밀어낸다. 게다가 죽거나 내릴 때 지상 유닛이라 격자에서 빠지지 않아 기록이 계속 남는다. 타 있는 동안 `0x20000`을 꺼 두면 격자 접근이 입구에서 막힌다.
- 내리면 엔진이 오더·숨김·이동 상태·`0x20000`은 되돌리지만 이동 방식과 속도 칸은 그대로 둔다. 그대로 두면 땅에서 초고속으로 미끄러진다.
- 그래서 `Status Flags & 0x60`이 `0`이 된 프레임에 허용 보병 9종 공통의 원판 보행값으로 되돌린다: [Flingy Movement Type](reference.md#cunit-27) `2`, [Flingy Turn Radius](reference.md#cunit-22) `40`, [Flingy Top Speed](reference.md#cunit-34) `1`, [Flingy Acceleration](reference.md#cunit-48) `1`, 속도 칸([Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c)·[Move Speed On X-Axis](reference.md#cunit-40)·[Move Speed On Y-Axis](reference.md#cunit-44)) `0`.

## 주의 사항
- **쏘는 보병은 9종뿐이다.** 벙커 수비 사격 처리기는 마린(`0`), 짐 레이너(마린)(`20`), 파이어뱃(`32`), 구이 몬타그(`10`), 고스트(`1`), 사라 케리건(`16`), 사미르 듀란(`99`), 알렉세이 스투코프(`100`), 감염된 듀란(`104`)만 통과시킨다. 질럿·SCV 같은 다른 유닛은 쏘지 않고 그대로 빠져나온다.
- **수송선은 드랍십·셔틀·오버로드 모두 된다.** 건물이 아닌 수송선은 탑승 종족을 가리지 않아 같은 플레이어라면 셋 다 테란 보병을 태운다. 오버로드는 수송 업그레이드(Ventral Sacs)가 끝나 있어야 태운다.
- **벙커 사거리 보너스와 파이어뱃 화염은 없다.** 벙커 탑승 비트가 꺼져 있어 벙커 전용 +64픽셀 사거리가 붙지 않는다. 마린·고스트는 적 위치에 타격 불꽃과 총성이 정상으로 나오지만, 파이어뱃은 숨은 스프라이트라 화염 그래픽 없이 3연타 스플래시 피해와 화염 효과음만 난다.
- **선회 반경에는 `0`을 쓰지 않는다.** 목적지 32픽셀 안에서 방향이 어긋난 프레임에 게임이 꺼진다. 탑승 중 `127`, 하차 뒤 `40`만 쓴다.
- **벙커 탑승 비트 `0x20`은 절대 켜지 않는다.** 수송선 쪽에 총구 좌표표가 없어 승객이 공격 동작을 시작하는 순간 게임이 꺼진다. 허용 9종은 필요한 공격 애니메이션을 모두 갖춰 고인돌이 생기지 않고, 쏘는 중에 수송선이 격추되어도 엔진이 승객을 정상으로 정리한다.
