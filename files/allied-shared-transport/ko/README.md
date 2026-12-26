# 두 플레이어가 함께 타는 동맹 드랍십

## 영상 설명
빨강(P1)과 파랑(P2)은 동맹이다. 파랑 드랍십에는 파랑 마린이 먼저 타 있다.

- 빨강 마린과 파이어뱃이 파랑 드랍십에 올라타고, 드랍십은 비콘 옆 히드라리스크 앞으로 날아간다. 빨강 병력 둘만 내리고 파랑 마린은 그대로 남는다(`Red Drop 2/2`, `Blue Aboard 1`). 빨강이 파랑 마린을 내리려 한 명령은 거절된다(`Ally Blocked 1`).
- `[K]` 대조 장면: 왼쪽은 빨강 드랍십을 `GiveUnits`로 파랑에게 넘긴 경우다. 실려 있던 빨강 마린까지 파랑 것이 되어 빨강이 내리지 못한다(`GiveUnits 0/1`). 오른쪽은 이 기법으로 태운 경우라 빨강 병력 둘이 모두 내린다(`Handshake 2/2`).

## 개념
```
 ① 공유 탑승        ── 동맹 수송선의 소유자를 잠깐 승객 쪽으로 맞추고 탑승 오더를 준다
        │              탑승 검사는 승객·수송선 소유자와 빈 칸만 보고, 이미 실린 화물은 안 본다
        ▼ 탑승 완료 · 중단 · 35틱 제한
 ② 소유자 되돌리기  ── 원래 소유자로 바로 복원한다. 섞인 화물은 그대로 실려 있다
        │
        ▼ 내릴 때
 ③ 승객 하나만 내리기 ── 승객 소유자의 창에서 3바이트 하차 명령을 보낸다
                         엔진은 승객의 소유자만 보고 그 승객 칸 하나만 비운다
```

### ① 공유 탑승 — 수송선 소유자를 잠깐 승객 쪽으로 맞춘다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md), [현재 오더](concepts/current-order.md)

[Move/Enter Transport](reference.md#dat-orders-92) 오더의 탑승 검사는 승객과 수송선의 [Player ID](reference.md#cunit-4c)가 같은지, 빈 칸이 있는지만 본다. 이미 실린 화물이 누구 것인지는 보지 않는다. 그래서 수송선 소유자 바이트를 승객 소유자로 잠깐 맞추면 동맹 화물이 실린 수송선에도 탈 수 있다.
- 수송선인지는 [Unit Type](reference.md#cunit-64)의 [Units.dat - Transport Space Provided](reference.md#eud-660988)가 0보다 큰지로 본다. 지금 소유자가 원래 소유자나 승객 소유자일 때만 바꾼다.
- 승객에게는 [Order Target Unit](reference.md#cunit-5c)에 수송선, [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 수송선의 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)를 넣고 [Main Order ID](reference.md#cunit-4d) `92`를 준다.
- [Main Order State](reference.md#cunit-4e)를 `1`로 두면 수송선에게 승객을 데리러 오라고 시키는 첫 단계를 건너뛴다. [Order Queue Timer](reference.md#cunit-85) `0`은 다음 틱에 바로 오더를 처리하게 한다.

```eps
function orderBoardTransport(u, tr) {
    if (isInsideTransport(u, 0) != 0) return 0; // 이미 탄 유닛은 건너뛴다
    dwwrite(u + 0x5C, tr);                  // Order Target Unit: 수송선
    wwrite(u + 0x58, wread(tr + 0x28));     // Order Target X
    wwrite(u + 0x5A, wread(tr + 0x2A));     // Order Target Y
    bwrite(u + 0x4E, 1);                    // Main Order State
    bwrite(u + 0x4D, ORDER_ENTER_TRANSPORT);// Main Order ID: 92
    bwrite(u + 0x85, 0);                    // Order Queue Timer
    return 1;
}
```

`GiveUnits`로는 같은 일을 할 수 없다. 수송선을 넘기면 실려 있던 승객 전원의 소유자도 새 소유자로 함께 옮겨 가기 때문이다. 영상의 `[K]` 왼쪽 장면이 이 경우다.

### ② 소유자 되돌리기 — 탑승이 끝나면 바로 원래대로
탑승을 기다리는 동안은 매 틱 수송선 소유자를 승객 쪽으로 다시 맞춘다. 승객이 다 타거나, 탑승이 중단되거나, 35틱 제한에 닿으면 바로 원래 소유자를 다시 쓴다.
- 탔는지는 승객의 [Status Flags](reference.md#cunit-dc) `0x40`(수송선 안)과 [Connected Unit](reference.md#cunit-80)이 그 수송선을 가리키는지로 본다.
- 되돌린 뒤에도 섞인 화물은 그대로 실려 있고, 각 승객은 자기 소유자를 유지한다. 이 상태에서 수송선이 격파되어도 화물까지 정상적으로 정리된다.

### ③ 승객 하나만 내리기 — 하차 명령은 승객의 소유자만 본다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

하차 명령은 `[0x29, 태그 하위, 태그 상위]` 3바이트다. 엔진은 지목한 승객의 소유자가 명령을 보낸 플레이어인지만 확인하고, 수송선 소유자와 선택 상태는 보지 않는다. 실행할 때는 그 승객의 태그가 든 칸 하나만 비우므로 다른 플레이어의 화물은 그대로 남는다. 다른 플레이어의 승객을 지목한 명령은 처리 단계에서 버려진다.
- 태그는 `(칸 번호 + 1) | (세대 × 2048)`이고, 세대는 [Uniqueness Identifier](reference.md#cunit-a5)의 하위 5비트다. 엔진은 칸 번호와 세대가 모두 맞는 살아 있는 유닛에만 명령을 적용한다.
- 명령은 [Local Nation ID](reference.md#eud-512684)가 승객 소유자와 같은 창에서만 `QueueGameCommand`로 [Network Buffer](reference.md#eud-654880)에 붙인다. 그 창의 [Network Buffer Used](reference.md#eud-654aa0)가 늘어난다.
- 붙이기 전에 [Network Maximum Buffer Size](reference.md#eud-57f0d8)에서 사용량과 예비 2바이트를 뺀 남은 공간이 3바이트 이상인지 본다.
- 명령은 턴 경계에서 모든 창이 같은 순서로 실행하므로, 한 창에서만 보내도 결과는 모두에게 같다. 유닛 칸도 선택도 바꾸지 않는다.

```eps
function sendUnloadPacket(u, senderPlayer) {
    if ((dwread(LOCAL_PLAYER_ID) & 0xFF) != senderPlayer) return 0; // 승객 소유자의 창에서만
    if (getQueueFreeBytes() < 3) return 0;  // 상한 - 사용량 - 예비 2바이트
    const h = encodeUnitTag(u);             // (칸 번호 + 1) | (세대 * 2048)
    bwrite(PKT_UNLOAD + 1, h & 0xFF);
    bwrite(PKT_UNLOAD + 2, (h / 256) & 0xFF);
    QueueGameCommand(PKT_UNLOAD, 3);        // [0x29, 태그 하위, 태그 상위]
    return 1;
}
```

## 주의 사항
- **송신 버퍼는 로컬 분기 안에서만 건드린다.** [Network Buffer](reference.md#eud-654880)와 [Network Buffer Used](reference.md#eud-654aa0)는 모든 명령이 같이 쓰는 전역 송신 버퍼다. [Local Nation ID](reference.md#eud-512684)가 승객 소유자와 같은 분기 안에서만 부르고, 그 분기 안에서는 공유 변수나 유닛 칸을 고치지 않는다. 남은 공간이 3바이트 이상인지 먼저 확인한다.
- **수송선 소유자는 반드시 되돌린다.** 소유자 바이트만 바꾸면 플레이어별 유닛 목록에 다시 이어지지 않는다. 탑승 완료·중단·35틱 제한 때 바로 복원해야 수송선이 파괴되거나 제거될 때 목록이 망가지지 않는다. 장면을 지울 때도 유닛을 없애기 전에 먼저 복원한다.
- **드랍십·셔틀은 한 기 내릴 때마다 대기가 걸린다.** 건물이 아닌 수송선은 하차 한 번에 [Main Order Timer](reference.md#cunit-54)에 15프레임 대기가 걸린다. 내린 유닛에는 주문 대기 30프레임과 자기 지상·공중 무기의 쿨다운 한 번치가 붙고, 리버는 셋 대신 [Main Order Timer](reference.md#cunit-54)에 30프레임이 걸린다. 연달아 내리려면 수송선의 대기가 0이 된 뒤 다음 명령을 보낸다.
- **컴퓨터 소유 수송선은 대기 오더로 묶어 둔다.** 컴퓨터 수송선의 전체 하차 오더([Unload Unit (Transport)](reference.md#dat-orders-111))는 소유자와 관계없이 화물을 모두 내린다. 떠 있는 동안에는 [Nothing 2 (Normal)](reference.md#dat-orders-23)를 준다.
- **유닛이 1700기를 넘는 확장 맵은 5바이트 하차 명령(`0x62`)을 쓴다.** 이 글의 3바이트 명령은 원판 1700기 상한 기준이다.
