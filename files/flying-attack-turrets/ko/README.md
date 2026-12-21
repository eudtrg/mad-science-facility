# 날아다니며 쏘는 방어 타워

## 영상 설명
파일런도 점막도 없는 북쪽 데크에 포톤 캐논, 미사일 터렛, 성큰 콜로니가 나란히 서 있다.

- 셋이 함께 이륙해 우주 공허 위로 편대 비행하고, 다가오는 공중·지상 적을 자동으로 쏴 잡는다. 스프라이트가 깨지지 않는다.
- 우주 공허 한가운데로 내려앉아 그 자리에서 다음 적 무리와 싸운다. 캐논과 성큰은 타일 격자에 맞지 않는 픽셀 자리에 앉는다.
- 공허에서 다시 이륙해 북쪽 데크로 편대 귀환한다.

## 개념
```
 ① 종류 준비 (만들기 전) ── 비행 건물 비트 · 전력·점막 요구 해제 · 기본 오더 경계 · flingy 비행 값
        │
        ▼
 ② 이륙 건너뛰기        ── 오더 단계 3 + 신호 0x10을 미리 채워 이륙 애니메이션 없이 공중으로
        │
        ▼
 ③ 걷기 애니메이션 막기 ── 움직이는 동안 이동 플래그 0x08, 멈추고 무기 대기가 끝나면 풀어 사격
        │
        ▼
 ④ 픽셀 착지            ── 속도 0 · 이동 상태 6 · 단계 3으로 배치 검사·착지 애니메이션 없이 그 픽셀에
```

### ① 종류 준비 — 방어 타워를 비행 건물로 만든다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [flingy](concepts/flingy.md)

유닛이 생기기 전, 방어 타워 종류마다 다음 값을 쓴다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)를 `(원래 값 | 0x20) & 0xFFF5FFFF`로 둔다. 이륙 건물 비트를 켜고, 점막 요구 `0x20000`과 전력 요구 `0x80000`을 끈다.
- [Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Human Init Action](reference.md#eud-662268)·[Idle Order](reference.md#eud-664898)를 `18`([Guard (Building)](reference.md#dat-orders-18))로 둔다. 성큰 콜로니의 점막 퍼뜨리기 오더 대신 제자리 경계를 하고, 이륙·정지·착지 뒤에도 자동 사격 경계로 돌아온다.
- [Units.dat - Attack Move Order](reference.md#eud-663a50)를 `14`([Attack Move](reference.md#dat-orders-14))로 둬 공중 어택땅을 허용한다.
- 그 종류의 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)가 가리키는 flingy에 비행 값을 준다. [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1280` 또는 `1792`, [Flingy.dat - Acceleration](reference.md#eud-6c9c78) `120` 또는 `256`, [Flingy.dat - Halt Distance](reference.md#eud-6c9930) `1536`, [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `60` 또는 `127`, [Flingy.dat - Movement Control](reference.md#eud-6c9858) `1`(flingy 물리 이동).

```eps
dwwrite(UNITS_FLAGS + uid * 4, (orig | 0x20) & 0xFFF5FFFF); // 비행 건물, 전력·점막 해제
bwrite(UNITS_CIDLE + uid, 18); bwrite(UNITS_HIDLE + uid, 18);
bwrite(UNITS_RET_IDLE + uid, 18); bwrite(UNITS_ATKMOVE + uid, 14);
dwwrite(FLINGY_SPEED + fid * 4, spd); wwrite(FLINGY_ACCEL + fid * 2, acc);
dwwrite(FLINGY_HALT + fid * 4, 1536); bwrite(FLINGY_TURN + fid, trn);
bwrite(FLINGY_CTRL + fid, 1);
```

### ② 이륙 건너뛰기 — 없는 이륙 애니메이션을 피한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Lift Off (Building)](reference.md#dat-orders-72)는 타일 점유를 풀고 유닛을 공중 상태([Status Flags](reference.md#cunit-dc) 공중 비트, 높이 12)로 바꾼 뒤 [Is Lifting Off](reference.md#dat-orders-74)로 넘긴다. 이때 [Main Order State](reference.md#cunit-4e)와 [Order Signal](reference.md#cunit-4f)를 초기화하지 않는다.
- 오더를 걸기 전에 단계를 `3`, 신호에 `0x10`을 더하고, 이동 목표 [Target Pos X](reference.md#cunit-10)를 지금 좌표로 채운다.
- 그러면 [Is Lifting Off](reference.md#dat-orders-74)가 곧장 3단계로 들어가 방어 타워에 없는 이륙 애니메이션(18번)과 감속 분기를 건너뛰고, 그림자 오프셋(+42픽셀)만 붙인 채 [Guard (Building)](reference.md#dat-orders-18)로 돌아온다.

```eps
function liftTurret(u) {
    if (isTurretAlive(u) == 0 || (dwread(u + 0xDC) & 0x02) == 0) return 0;
    const pos = dwread(u + 0x28);
    dwwrite(u + 0x10, pos); dwwrite(u + 0x18, pos);  // 이동 목표 = 지금 자리
    bwrite(u + 0x97, 0);
    bwrite(u + 0x4E, 3);                              // 3단계로 바로
    bwrite(u + 0x4F, bread(u + 0x4F) | 0x10);         // 애니메이션 끝 신호
    bwrite(u + 0x85, 0); bwrite(u + 0x4D, 72);        // 이륙
    return 1;
}
```

### ③ 걷기 애니메이션 막기 — 날 때는 막고 멈추면 쏜다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

포톤 캐논과 미사일 터렛 주 이미지, 미사일 터렛의 회전 포탑 덧그림(이미지 297), 성큰 콜로니 모두 스크립트에 걷기(11번)와 걷다 멈추기(12번) 애니메이션이 없다.
- 이동 처리는 출발·정지 순간 [Movement Flags](reference.md#cunit-20)에 `0x08`이 켜져 있으면 두 애니메이션 호출을 건너뛴다.
- 움직이고 감속하는 동안 `0x08`을 유지하고, 완전히 멈춘 뒤 [Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)이 모두 `0`일 때만 끈다. 그러면 공격 스크립트와 부딪히지 않고 [Guard (Building)](reference.md#dat-orders-18)·[Attack (Building)](reference.md#dat-orders-19)·[Attack Move](reference.md#dat-orders-14)로 공중에서 자동 사격한다.
- 이동은 [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)에 맵 안쪽 64픽셀 여백으로 자른 좌표를 넣고 [Ignore (Normal)](reference.md#dat-orders-6)나 [Attack Move](reference.md#dat-orders-14)를 건다.
- 미사일 터렛은 표적이 없을 때 회전 포탑 덧그림이 매 프레임 본체 방향과 속도를 시계 방향으로 민다. 선회 `127`, 가속 `256`, 최고 속도 `1792`로 다른 둘과 비행 속도를 맞춘다.

```eps
// 매 프레임: 움직이는 중이면 걷기 애니메이션을 막고, 멈추고 무기 대기가 끝나면 풀어 쏘게 한다
if (dwread(u + 0x10) != dwread(u + 0x28) || (mf & 2) != 0 || ord == 6 || ord == 14)
    bwrite(u + 0x20, mf | 0x08);
else if ((ord == 18 || ord == 19) && bread(u + 0x55) == 0 && bread(u + 0x56) == 0)
    bwrite(u + 0x20, mf & 0xF7);
```

### ④ 픽셀 착지 — 배치 검사 없이 그 자리에 앉는다
[Land (Building)](reference.md#dat-orders-71)도 같은 식으로 3단계로 바로 보낸다.
- 남은 속도와 관성([Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c), [Move Speed On X-Axis](reference.md#cunit-40), [Move Speed On Y-Axis](reference.md#cunit-44))을 `0`으로 비우고, [Movement State](reference.md#cunit-97)를 `6`(즉시 정지)으로 둬 다음 프레임의 비행 밀어내기와 좌표 보정을 막는다.
- 단계 `3`, 신호 `0x10`을 채우면 지형 배치 검사와 착지 애니메이션(17번)을 모두 건너뛴다.
- 엔진은 목표 타일 점유를 정리하고, 타일에 맞추지 않은 [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a) 픽셀 좌표로 바로 옮긴 뒤 지상 건물 상태와 이동 상태 `0`을 되돌리고 점유를 새로 적는다. 그래서 우주 공허 위 아무 픽셀에나 내려앉고, 거기서 다시 이륙할 수도 있다.
- 착지 사각형 안에 공격할 수 있고 살아 있는(오더가 `0`이 아닌) 대형 유닛이나 건물이 겹치면 엔진이 [Lift Off (Building)](reference.md#dat-orders-72)를 다시 건다. 매 프레임 가드가 이륙·착지 오더 중에도 단계와 신호를 다시 채워야 안전하다.

## 주의 사항
- **바꾸는 표는 모든 플레이어의 그 종류 전체에 걸린다.** 기본 오더 세 칸, 어택땅 오더, 특성 플래그와 flingy 다섯 값이다. 세 방어 타워의 flingy(`60`, `101`, `25`)는 다른 유닛과 같이 쓰지 않지만, 전력·점막 요구가 풀려 모든 플레이어의 해당 건물이 파일런·점막 없이 돌아간다. 미사일 터렛은 날고 있어도 체력 33% 이하에서 일반 테란 건물처럼 불타 체력이 준다. 원래 값은 미리 백업해 되돌린다.
- **가드는 매 프레임 돌린다.** 공격 반복 스크립트가 `0x08`을 끄면 다음 프레임 이동 처리 전에 다시 켜야 한다. [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)를 `0`으로 둬 트리거를 매 프레임 돌리고 그 안에서 가드를 부른다.
- **포톤 캐논과 성큰 콜로니는 선회 값을 `1` 이상으로 준다.** 원판 [Flingy.dat - Turn Radius](reference.md#eud-6c9e20)가 `0`이라, 가까이 멈출 때 0으로 나누어 게임이 꺼진다.
- **착지 좌표는 맵 안쪽 64픽셀 여백으로 자른다.** 가장자리 밖을 주면 타일 배열 밖을 써 버린다.
- **성큰 콜로니에는 공중 무기를 주지 않는다.** 공중 공격 애니메이션(3, 6, 9번)이 없다. 착지할 자리에 공격 가능한 대형 유닛·건물이 있으면 다시 떠오르니 착지 구역을 비워 둔다.
