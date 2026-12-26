# AI 연결만 끊어 낸 컴퓨터 유닛

## 영상 설명
- 1막: 컴퓨터 테란 기지에서 왼쪽 대조군은 AI대로 움직이고, 오른쪽 SCV·배럭·시즈 탱크(포탑 포함)·마린 4기는 소속은 그대로인 채 AI에서 떨어져 나온다.
- 2막: P1 유닛 5기를 드래그로 선택하고 1번 부대로 지정한 뒤, Shift 우클릭 6번으로 예약 경로를 쌓는다. 한 프레임 만에 예약이 모두 비워져 제자리에 서는데, 선택과 1번 부대지정은 그대로다.
- 3막: 떼어 낸 SCV·마린·탱크에 새로 이동을 명령한 뒤, 배럭까지 4기를 교전으로 격파한다. 모두 정상으로 사라진다.

## 개념
```
 프레임 T          트리거       ── 대상에 스캐럽 자폭 정리 오더(165)를 건다
                     │
 프레임 T+1        오더 단계    ── ① 예약 명령 전부 반납 + AI 4종 연결 해제
                     │             주 오더를 0(Die)으로, 명령 불가 비트를 켠다
                     │             (실제 소멸은 다음 프레임으로 미뤄진다)
                     ▼
 프레임 T+1        트리거 맨 앞 ── ② 오더 0을 복원 오더로 바꾸고 명령 불가 비트를 끈다
                     │
                     ▼
 ③ AI 없는 컴퓨터 유닛 ── 소유자·선택·부대지정·포탑 그대로, AI가 다시 잡지 않는다
```

### ① 스캐럽 자폭 오더 — 정리는 바로, 소멸은 다음 프레임
→ 개념 카드: [현재 오더](concepts/current-order.md)
[Fatal (Scarab)](reference.md#dat-orders-165)(`165`)은 1차 오더 분기에서 바로 실행된다.
- Shift 예약 명령 노드를 모두 2,000칸 전역 풀에 차례로 돌려주고 [Order Queue Count](reference.md#cunit-84)를 0으로 만든다. 예약 명령 노드는 EUD로 직접 닿지 않는 곳인데, 엔진이 대신 비워 준다.
- 주 오더를 [Die](reference.md#dat-orders-0)(`0`)로 바꾸고 명령 불가 비트(`0x1000`)를 켠다. 바로 뒤 엔진 AI 해제 루틴을 불러 군사·일꾼·건물·경비 AI 4종을 각 풀과 목록에서 정리하고 AI 포인터를 0으로 지운다.
- 하지만 2차 오더 분기에는 오더 0 처리기가 없어서, 실제 소멸 루틴은 다음 프레임까지 돌지 않는다.

### ② 트리거 맨 앞에서 되살리기 — 같은 프레임 안의 틈
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
그 틈에 같은 프레임 트리거 맨 앞(어떤 `MoveUnit`, `KillUnit`, `Bring` 트리거보다 앞)에서 [Main Order ID](reference.md#cunit-4d)를 복원 오더로, [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 쓰고, [Status Flags](reference.md#cunit-dc)의 명령 불가 비트를 끈다.
- 소멸 처리가 돌지 않았으므로 선택 배열([Player 1 Selection Group](reference.md#eud-6284e8))과 부대지정 배열([Hotkeyed Unit](reference.md#game-d70))이 손대지 않은 채 남는다.
- 오더 0으로 바꿀 때 보조 유닛 전파 비트가 꺼져 있어, 시즈 탱크 포탑([Sub Unit](reference.md#cunit-70))도 함께 살아남는다.
- 복원 오더를 따로 주지 않으면 그 종류의 [Units.dat - Human Init Action](reference.md#eud-662268)을 쓴다(값이 없으면 `2`, 건물은 보통 [Nothing 2 (Normal)](reference.md#dat-orders-23)). 이동 중이던 부대를 제자리에 세울 때는 [Stop](reference.md#dat-orders-1)(`1`)을 주면 바로 감속해 멈춘다.

```eps
// 프레임 T: 표시 배열에 적고 스캐럽 자폭 정리 오더를 건다
function requestOrder165Purge(u, restoreOrd) {
    if (isSafeForOrder165Purge(u) == 0) return 0;
    var ro = restoreOrd;
    if (ro == 0) ro = getHumanIdleOrder(u);              // Units.dat - Human Init Action
    purgePtrs[purgeCount] = u;
    purgeRestoreOrd[purgeCount] = ro;
    purgeCount += 1;
    bwrite(u + 0x4D, 165);                              // Main Order ID: Fatal (Scarab)
    return 1;
}
// 프레임 T+1 트리거 맨 앞: 표시한 유닛 중 오더가 0인 것만 되살린다
function rescuePurgedUnits() {
    for (var i = 0; i < purgeCount; i++) {
        var u = purgePtrs[i];
        if (u != 0 && dwread(u + 0x0C) != 0 && bread(u + 0x4D) == 0) {
            bwrite(u + 0x4D, purgeRestoreOrd[i]);       // Main Order ID: 복원 오더
            bwrite(u + 0x4E, 0);                        // Main Order State
            bwrite(u + 0x85, 0);                        // Order Queue Timer
            dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFEFFF); // 명령 불가 비트 끄기
        }
        purgePtrs[i] = 0;
    }
    purgeCount = 0;
}
```

### ③ AI가 다시 잡지 않는다 — 소유자는 한 번도 바뀌지 않는다
컴퓨터 AI 오더 처리기와 `Send All Units on Strategic Suicide Missions`(`Suic`)는 AI 포인터가 0이 아닌 유닛만 다룬다. AI 포인터가 0이 된 유닛은 컴퓨터 소속인 채 [Guard (Normal)](reference.md#dat-orders-2)을 거쳐 [Script (Computer)](reference.md#dat-orders-156) 대기 표시를 띠더라도, [Guard (Computer)](reference.md#dat-orders-160)나 `Suic` 출동에 다시 잡히지 않는다. `Send All Units on Random Suicide Missions`(`SuiR`)는 그 플레이어의 모든 유닛을 보내므로 떼어 낸 유닛도 함께 출동한다.
- `GiveUnits`로 빈 플레이어에게 넘겼다가 되돌리는 방법과 달리 소유자가 한 번도 바뀌지 않으므로, 원래 소유자와 생산·업그레이드 상태가 그대로다.
- 떼어 낸 유닛에는 자유롭게 새 명령을 줄 수 있다. 나중에 전투로 죽어도 AI 포인터가 이미 0이라 두 번 해제되지 않고 정상으로 사라진다.

### ④ 넣기 전에 거르기 — 오더를 처리할 수 없는 유닛
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)
오더 165가 제대로 돌려면 유닛이 오더를 처리할 수 있어야 한다. 넣기 전에 아래 유닛을 막는다.
- 미완성, 비활성(`0x400`), 건물·수송 유닛 안(`0x20`, `0x40`), 이미 명령 불가(`0x1000`)인 유닛, 이미 오더가 0이나 165인 유닛.
- [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119), [Maelstrom Timer](reference.md#cunit-124) 중 하나라도 0이 아닌 유닛.
- [Hidden Unit List Head](reference.md#eud-628428)에서 시작하는 숨김 목록에 들어 있는 유닛.
- 오더 165를 넣은 유닛은 따로 표시 배열에 적어 두고, 다음 프레임에는 그 배열에 있으면서 오더가 0인 유닛만 되살린다. 그래야 그 사이 전투로 진짜 죽은 다른 유닛을 잘못 되살리지 않는다.

## 주의 사항
- **되살리기는 모든 트리거보다 먼저 둔다.** 되살리는 코드가 `MoveUnit`이나 `KillUnitAt` 같은 표준 트리거보다 뒤에 놓이면, 그 프레임에는 오더 0 상태가 사망으로 판정되어 액션이 대상을 건너뛴다.
- **반 프레임 동안 죽는 중으로 보인다.** 오더 165 실행 직후 잠깐 엔진이 대상을 사망 중으로 다뤄, 탄환이 빗나가거나 적이 어그로를 풀 수 있다. 그 지역 AI 전력 수치는 60프레임마다 다시 계산되어 돌아온다.
- **AI 포인터와 예약 명령 머리 칸은 직접 건드리지 않는다.** 두 칸은 직접 읽거나 쓰면 트리거 실행이 멈춘다. 이 기법은 엔진이 대신 정리하게 하므로 두 칸에 손대지 않고, 전역 데이터 표도 한 바이트도 고치지 않는다.
- **쓰지 말아야 할 유닛이 있다.** 파워업을 든 유닛, 건설·변태가 진행 중인 유닛에는 쓰지 않고, 예약 명령 풀이 바닥난 상태에서도 쓰지 않는다.
