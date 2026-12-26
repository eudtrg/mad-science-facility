# 지상 길찾기를 따르는 공중 유닛

## 영상 설명
- 1막(`[J]`): 모드 A로 묶은 레이스와 배틀크루저가 아군 마린 4기 위는 그냥 지나가면서, 가운데 물 해자와 보급고 벽은 남쪽 통로로 돌아서 도착한다.
- 2막(`[K]`): 모드 B로 묶은 뮤탈리스크 12기를 한 점에 찍어도 서로 겹치지 않고 편대를 유지한다.
- 3막(`[L]`): 자유 비행으로 돌리면 원판처럼 한 점에 뭉치고 물 해자를 곧장 가로지른다.

## 개념
```
 공중 유닛 (공중 비트 · 고도 12 이상 · 42픽셀 그림자 그대로)
        │ 한 번 기록
        ▼
 ① 지상 상태 머신  ── Status Flags 0x100000 · Pathing Flags 0x01 · Movement State 11
        │              길찾기·지형 충돌·유닛 충돌은 공중 비트를 보지 않는다
        ▼
 ② 모드 고르기     ── 0x800000 켬: 움직일 때 유닛 통과, 지형·건물만 막힘 (모드 A)
        │              0x800000 끔: 공중끼리도 충돌 상자로 밀어냄 (모드 B)
        ▼
 ③ 반발 격자 파킹  ── 공중 반발 칸의 카운트를 끝 칸 (170,170)으로 옮겨 둔다
        │
        ▼ 되돌릴 때
 ④ 자유 비행 복귀  ── 0x100000 먼저 끔 → 오더 151 → 이동 상태 7로 돌아온다
```

### ① 지상 상태 머신 — 공중 속성은 두고 길만 바꾼다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

엔진은 유닛을 초기화할 때 [Units.dat - Elevation Level](reference.md#eud-663150)이 12 이상이면 [Pathing Flags](reference.md#cunit-105)의 `0x01`을 끄고 [Movement State](reference.md#cunit-97)를 `7`(자유 비행)로 준다. 그런데 지상 A* 길찾기, 지형 충돌, 유닛 충돌 검사는 공중 비트([Status Flags](reference.md#cunit-dc) `0x04`)를 보지 않는다. [Status Flags](reference.md#cunit-dc) `0x100000`, [Pathing Flags](reference.md#cunit-105) `0x01`, 이동 상태 `11`부터 이어지는 지상 상태 머신만 본다.
- 그래서 공중 비트는 그대로 두고 이 칸들만 쓰면, 공중 판정과 그림은 그대로인 채 지상 길에 묶인다. 지상 무기에는 여전히 맞지 않는다.
- [Movement Flags](reference.md#cunit-20)의 브레이크 비트 `0x04`를 꺼 지상 진입 분기를 타게 한다.
- 전역 표는 건드리지 않고, 한 번 쓰면 매 프레임 다시 맞출 필요가 없다.

```eps
function bindAirToGroundNav(u, ghostPassGroundUnits) {
    if (isBindableAirUnit(u) == 0) return 0;
    if (parkRepulseToken(u) == 0) return 0;          // ③ 반발 격자 파킹
    var flags = dwread(u + 0xDC) | 0x00100000;       // 지상 경로
    if (ghostPassGroundUnits != 0) flags = flags | 0x00800000;  // 모드 A
    else flags = flags & 0xFF7FFFFF;                            // 모드 B
    dwwrite(u + 0xDC, flags);
    bwrite(u + 0x105, bread(u + 0x105) | 1);         // 권역·충돌 검사
    bwrite(u + 0x20, bread(u + 0x20) & 0xFB);        // 브레이크 비트 끄기
    bwrite(u + 0x97, 11);                            // 지상 상태 머신 진입
    return 1;
}
```

### ② 모드 고르기 — 무엇과 부딪힐지 비트 하나로 정한다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

공중 유닛도 생길 때 공용 공간 트리에 등록돼 있다. 지상 충돌 상태에 들어가면 다른 유닛과의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 상자 검사를 그대로 탄다.
- [Status Flags](reference.md#cunit-dc) `0x800000`을 켜면(모드 A) 이 유닛이 움직일 때는 내려앉은 건물과 걸을 수 없는 지형만 막고 일반 유닛은 지나간다. 비트가 꺼진 지상 유닛이 다가올 때는 모드 A 유닛에 막힌다.
- 끄면(모드 B) 공중 유닛끼리 실제 상자(뮤탈리스크는 44×44픽셀)로 밀어내 겹치지 않는다.

### ③ 반발 격자 파킹 — 남는 카운트를 끝 칸으로 옮긴다
비행 유닛끼리 살짝 밀어내는 공중 반발 격자([repulseMap Pointer](reference.md#eud-6d5cd8))는 48픽셀 칸 171×171개의 1바이트 카운트다. 자유 비행 상태 `7`을 떠나면 엔진이 이 칸 갱신을 멈춘다. 그대로 두면 원래 칸에 카운트가 남아 다른 비행 유닛을 밀어내는 유령 반발이 생긴다.
- 묶을 때 원래 칸에서 1을 빼고 끝 칸 `(170, 170)`에 1을 더한 뒤, [Drift X](reference.md#cunit-14e)·[Drift Y](reference.md#cunit-14f)를 `170`으로 맞춘다.
- 그러면 묶인 채 죽거나 자유 비행으로 돌아올 때 엔진이 끝 칸에서 정확히 1을 빼 준다. 새는 카운트가 없다.

### ④ 자유 비행 복귀 — 비트를 먼저 끄고 정리 오더를 건다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Reset Collision (Harvester&Mine)](reference.md#dat-orders-151)은 `0x200000`과 `0x800000`만 끄고 `0x100000`은 끄지 않는다. 그래서 `0x100000`을 먼저 지우고 [Main Order ID](reference.md#cunit-4d)에 `151`, [Main Order State](reference.md#cunit-4e)에 `0`을 쓴다.
- 다음 오더 틱에 엔진이 내부 경로 구조를 반납하고 이동 상태를 `0`으로 돌린 뒤, 고도 12 이상을 보고 [Pathing Flags](reference.md#cunit-105) `0x01`을 스스로 다시 맞춘다.
- 이어지는 이동 틱에 상태 `7`로 돌아오며 끝 칸 카운트를 빼고, 지금 위치 칸을 반발 격자에 다시 올린다.

```eps
function unbindAirFromGroundNav(u) {
    if (isBindableAirUnit(u) == 0) return 0;
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFEFFFFF); // 지상 경로 끄기
    bwrite(u + 0x4D, 151);                            // Reset Collision (Harvester&Mine)
    bwrite(u + 0x4E, 0);
    return 1;
}
```

## 주의 사항
- **모드 B는 지상 유닛과도 부딪힌다.** 공중끼리 막는 원리 그대로 지상 유닛과도 서로 가로막는다. 지상군 위를 지나가며 지형과 건물만 피하려면 모드 A를 쓰되, 모드 A 유닛도 멈춰 서 있으면 지상군의 길을 막는다.
- **반발 격자는 모든 플레이어의 비행 유닛이 같이 쓴다.** 끝 칸은 1바이트라 동시에 묶을 수 있는 공중 유닛은 255기까지다. 255가 차면 더 묶지 않는다. 256×256 맵에서는 끝 칸이 오른쪽 아래 32픽셀과 겹쳐, 이동 목표 칸(`CUnit+0x10`·`+0x18`)을 직접 써서 그 구석으로 보낸 비행 유닛은 밀려난다. 포인터 값은 클라이언트마다 다를 수 있으니 `0` 검사와 위치 계산에만 쓴다.
- **걸을 수 있는 평지 위에서 묶는다.** 물, 절벽, 내려앉은 건물 위에서 묶으면 지형 충돌에 바로 걸려 밀려나거나 길찾기 실패를 되풀이한다.
- **묶을 수 있는 유닛만 고른다.** 살아 있고, 고도가 12 이상이고, 건물·인터셉터가 아니어야 한다. 락다운·스테이시스·마엘스트롬·비활성 상태([Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119), [Maelstrom Timer](reference.md#cunit-124))에서는 엔진이 오더 151을 건너뛰므로 묶지도 풀지도 않는다. 자세한 조건은 [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)에 있다.
- **풀고 2프레임은 다른 오더를 걸지 않는다.** 같은 프레임에 이동 같은 오더로 덮으면 오더 151이 취소된다.
