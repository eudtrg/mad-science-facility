# 적과 건물 곁으로 내려앉는 워프

## 영상 설명
화면 아래에는 질럿 한 기가 줄곧 선택되어 있다. 워프가 일어나도 이 선택은 바뀌지 않는다(`Sel Kept 1`).

- `[J]` 파일런 5기로 둘러싼 적 서플라이 디포 곁으로 시즈 탱크·울트라리스크·마린 2기가 한꺼번에 내려앉는다(`Warped 4/4`, `Burst 0f`). 탱크 포탑은 본체와 어긋나지 않고(`Turret Gap 0px`), 착지하자마자 쿨다운 없이 바로 사격한다(`Cooldown 0`).
- `[K]` 움직이는 적 드라군을 기준으로 아콘 2기와 배틀크루저가 한 기씩 차례로 드라군 곁에 내려앉는다(`Warped 3/3`). 한 기를 내릴 때마다 드라군 쪽 대기(`Anchor Timer`)와 내린 유닛의 마법 쿨다운(`Spell CD`)이 걸린다.

## 개념
```
 ① 한쪽만 잇기       ── 승객의 Connected Unit에 앵커를 넣고 '수송선 안' 비트만 켠다
        │                앵커의 탑승 칸은 그대로. 모든 플레이어가 같은 프레임에 실행
        ▼ 승객 소유자의 창에서만
 ② 하차 명령         ── 3바이트 하차 명령을 송신 버퍼에 붙인다
        │                받는 쪽은 선택·앵커 소유자·수송 용량·승객 크기를 보지 않는다
        ▼ 턴 경계에서 모든 창이 같이
 ③ 하차 배치         ── 엔진이 앵커 곁 빈자리를 찾아 내려놓는다
        │                지상 건물 앵커면 하차 간격과 착지 쿨다운을 건너뛴다
        ▼
 ④ 정리              ── 수송 용량 0인 앵커라 탑승 칸 정리가 칸 밖을 덮지 않는다
```

### ① 한쪽만 잇기 — 승객만 앵커에 탄 것처럼 만든다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md), [유닛 상태와 특성 플래그](concepts/unit-flags.md)

승객의 [Connected Unit](reference.md#cunit-80)에 앵커 포인터를 넣고 [Status Flags](reference.md#cunit-dc)의 `0x40`(수송선 안) 비트만 켠다. 앵커의 탑승 칸([Loaded Unit Index 1](reference.md#cunit-b0)부터)은 고치지 않는 한쪽 연결이다. 승객 그림의 숨김 비트도 켜지 않는다.
- 이 두 칸 쓰기는 로컬 분기 밖에서 모든 플레이어가 같은 프레임에 실행한다.
- 승객은 살아 있고, 소유자가 P1~P8(`0..7`)이고, 지상 건물이 아니고, 이미 수송 중이 아니어야 한다.

```eps
function anchorWarp(u, anchor) {
    if (canAnchorWarp(u, anchor) == 0) return 0;
    dwwrite(u + 0x80, anchor);                               // Connected Unit: 앵커
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_IN_TRANSPORT); // Status Flags |= 0x40
    sendUnload29(u);  // 승객 소유자의 창에서만 3바이트 하차 명령을 붙인다
    return 1;
}
```

### ② 하차 명령 — 선택·소유·크기를 보지 않는 받는 쪽
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

하차 명령은 `[0x29, 태그 하위, 태그 상위]` 3바이트다. 받는 쪽은 태그로 승객을 찾은 뒤 [Connected Unit](reference.md#cunit-80)이 0이 아닌지, [Status Flags](reference.md#cunit-dc) `0x40`이 켜져 있는지, 승객의 [Player ID](reference.md#cunit-4c)가 보낸 플레이어인지 세 가지만 보고 곧장 하차 루틴을 부른다. 지금 선택, 앵커의 소유자·동맹 관계, 앵커의 수송 용량, 승객 크기는 보지 않는다. 그래서 적 유닛이나 건물도 그대로 워프 기준점이 된다.
- 태그는 `(칸 번호 + 1) + 세대 × 2048`이고, 세대는 [Uniqueness Identifier](reference.md#cunit-a5)의 하위 5비트다.
- [Local Nation ID](reference.md#eud-512684)가 승객 소유자와 같은 창에서만 `QueueGameCommand`로 [Network Buffer](reference.md#eud-654880)에 붙이고, [Network Buffer Used](reference.md#eud-654aa0)가 3 늘어난다. 붙이기 전에 [Network Maximum Buffer Size](reference.md#eud-57f0d8)에서 사용량과 예비 2바이트를 뺀 남은 공간이 3바이트 이상인지 본다.
- 선택 배열을 바꾸지 않고 로케이션도 쓰지 않는다.

### ③ 하차 배치 — 엔진이 앵커 곁 빈자리를 찾는다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

하차 루틴은 원판 수송선 하차와 같은 배치 규칙을 쓴다.
- 공중 유닛은 앵커 위로 바로 놓인다. 지상 유닛은 충돌 검사와 16픽셀 나선 탐색으로 건물·장애물 벽·절벽을 피해 빈자리에 착지한다. 아콘·울트라리스크·배틀크루저처럼 큰 유닛도 크기 제한 없이 옮겨진다.
- 본체와 포탑([Sub Unit](reference.md#cunit-70))을 같은 좌표로 함께 옮긴 뒤 기본 대기 오더를 주므로, 시즈 탱크도 포탑이 어긋나지 않고 착지 직후 교전한다.
- 앵커가 지상 건물([Status Flags](reference.md#cunit-dc) `0x02`)이면 15프레임 연속 하차 제한([Main Order Timer](reference.md#cunit-54)) 검사와 착지 후 쿨다운 부여를 둘 다 건너뛴다. 같은 프레임에 여러 기를 한꺼번에 워프해 바로 쏠 수 있다.
- 앵커가 건물이 아니면 한 기 내릴 때마다 앵커의 [Main Order Timer](reference.md#cunit-54)에 15프레임이 걸린다. 내린 유닛은 [Spell Cooldown](reference.md#cunit-57)에 30프레임, [Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)에 자기 무기의 쿨다운 한 번치가 들어가며, 리버는 셋 대신 자기 [Main Order Timer](reference.md#cunit-54)에 30프레임이 들어간다.
- 앵커가 정전(`0x400`)·락다운([Lockdown Timer](reference.md#cunit-117))·스테이시스([Stasis Timer](reference.md#cunit-119))·마엘스트롬([Maelstrom Timer](reference.md#cunit-124)) 상태면 하차 명령이 거절된다. 그래서 보내기 전에 이 넷을 먼저 걸러 낸다.

### ④ 정리 — 수송 용량 0인 앵커만 칸 밖을 덮지 않는다
하차 마무리는 앵커의 [Units.dat - Transport Space Provided](reference.md#eud-660988)만큼 탑승 칸 배열을 돌며 승객을 찾아 지운다.
- 용량이 `0`이면 한 번도 돌지 않고 첫 칸([Loaded Unit Index 1](reference.md#cunit-b0), 2바이트)만 0으로 정리하므로 그 뒤 칸은 건드리지 않는다.
- 승객 그림의 숨김 비트([Draw Flags](reference.md#csprite-0e) `0x20`)가 0이라 다시 보이게 하는 처리가 입구에서 바로 끝나, 두 번 등록되어 튕기는 일이 없다.
- 본체와 포탑의 [Connected Unit](reference.md#cunit-80)과 수송 비트는 하차 처리에서 자동으로 지워진다.

## 주의 사항
- **연결 쓰기는 모두 같이, 명령 송신은 로컬 분기에서만.** [Connected Unit](reference.md#cunit-80)·[Status Flags](reference.md#cunit-dc) 쓰기는 로컬 분기 밖에서 모든 플레이어가 같은 프레임에 한다. `QueueGameCommand`만 [Local Nation ID](reference.md#eud-512684)가 승객 소유자인 분기 안에서 부르고, 그 안에서는 공유 변수를 바꾸지 않는다. [Network Buffer](reference.md#eud-654880)는 같은 창의 모든 트리거와 원판 입력이 같이 쓰는 전역 송신 버퍼다.
- **앵커는 수송 용량이 0인 유닛만 쓴다.** 드랍십·셔틀·오버로드·벙커처럼 [Units.dat - Transport Space Provided](reference.md#eud-660988)가 0보다 큰 유닛을 앵커로 쓰면, 탑승 칸에서 승객을 못 찾고 끝까지 돈 뒤 `탑승 칸 시작 + 용량 × 2` 위치(용량 8이면 탑승 칸 바로 뒤의 공용 칸)를 0으로 덮어 구조가 망가진다. 지상 건물을 승객으로 쓰는 것도 막는다.
- **건물이 아닌 앵커는 한 기씩만 보낸다.** 앵커의 15프레임 대기가 0이 될 때까지 다음 워프는 거절되고, 내린 유닛은 주문 30프레임과 자기 무기 쿨다운 한 번치 동안 쏘거나 시전하지 못한다. 리버는 대신 [Main Order Timer](reference.md#cunit-54) 30프레임 동안 대기한다.
- **날아가는 중에 앵커가 죽으면 `0x40` 비트를 직접 끈다.** 명령이 도착하기 전에 승객이 죽으면 엔진이 무시하지만, 앵커가 죽으면 엔진이 승객의 [Connected Unit](reference.md#cunit-80)을 `0`으로 비우고 [Status Flags](reference.md#cunit-dc)의 `0x40` 비트는 남긴다. 대기 중인 승객마다 모든 플레이어가 매 프레임 [Connected Unit](reference.md#cunit-80)이 `0`인데 `0x40`이 켜져 있으면 `0x40`을 끈다.
- **유닛이 1700기를 넘는 확장 맵은 5바이트 하차 명령(`0x62`)을 쓴다.** 3바이트 명령의 16비트 태그는 원판 1700기 상한 기준이고, 확장 환경은 32비트 핸들을 쓰는 5바이트 명령이 필요하다.
