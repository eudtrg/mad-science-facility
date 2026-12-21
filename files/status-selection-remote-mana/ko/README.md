# 조종과 따로 노는 상태창과 초상화

## 영상 설명
- `[J]`: 에너지 0 하이 템플러를 고른 채 원격 마나 유닛을 숨겨 넣는다. 상태창에는 템플러만 보이는데 사이오닉 스톰 버튼이 조준 커서를 연다.
- `[K]`: 마린 2기를 고른 채 하단 상태창 칸이 다른 유닛 4기로 바뀐다. 우클릭하면 여전히 마린 2기가 움직인다.
- `[L]`: 마린 1기를 고른 채 상태창과 초상화가 한 프레임 만에 배틀크루저로 바뀐다. 선택원과 조종은 마린에 남는다.

## 개념
```
 Current Player Selection (이 창에 보이는 선택)
        │  Selection Status Refresh Flag가 1일 때만 복사
        ▼
 statusScreenSelection (상태창 12칸) ── ① 써 둔 값이 그대로 남는다
        │
        ├─▶ ② 스펠 마나 검사   12칸의 에너지만 본다            → 원격 마나
        ├─▶ ③ 12칸 패널        체력·종류 캐시와 다르면 다시 그림 → 원격 패널
        └─▶ ④ 초상화           갱신 플래그면 영상 끝을 안 기다림 → 한 프레임 분리

 명령은 Player 1 Selection Group(실제 선택)으로 간다 → 보이는 것과 조종하는 것이 갈린다
```

### ① 상태창 선택 목록 — 한 번 쓰면 남는다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

상태창 12칸 [statusScreenSelection](reference.md#eud-597208)을 [Current Player Selection](reference.md#eud-6284b8)에서 다시 복사하는 처리는 첫 줄에서 [Selection Status Refresh Flag](reference.md#eud-59723c)가 `0`이면 바로 돌아간다. 플레이어가 선택을 바꾸지 않는 한 써 둔 포인터는 매 프레임 덮이지 않는다.
- 이 기법이 쓰는 다섯 곳(상태창 12칸, 두 갱신 플래그, 보이는 선택, [Displayed HP](reference.md#eud-6ca94c))은 모두 이 창의 로컬 UI 상태다.
- 명령이 실제로 가는 선택은 [Player 1 Selection Group](reference.md#eud-6284e8)이고, 상태창을 바꿔도 그대로다.

### ② 원격 마나 — 다른 유닛의 에너지로 조준 커서를 연다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

스펠 버튼과 단축키의 마나 검사는 상태창 12칸을 차례로 돌며 유닛 종류나 소유자를 보지 않고 각 유닛의 [Energy](reference.md#cunit-a2)만 요구치와 비교한다. 단독 선택이면 상태창은 대표 한 기만 그린다.
- 그래서 둘째 칸에 마나가 충분한 원격 배터리 유닛을 넣으면, 화면에는 마나 0 본체만 보이면서 스펠 버튼이 조준 커서를 연다([Current Button Set](reference.md#eud-68c14c)이 `0xE5`).
- 배터리는 살아 있고, [Status Flags](reference.md#cunit-dc)에서 완성 비트만 켜져 있고 탑승·비활성 비트가 꺼져 있으며(`& 0x461`이 `0x001`), [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 모두 `0`인 유닛만 쓴다.

```eps
function injectRemoteBattery(battery) {
    if (isRemoteBatteryReady(battery) == 0) return 0;
    if (bread(STATUS_REFRESH) != 0) return 0;          // 복사가 예약돼 있으면 덮인다
    if (dwread(CLIENT_SEL) == 0 || dwread(CLIENT_SEL + 4) != 0) return 0;  // 단독 선택만
    dwwrite(STATUS_SEL + 4, battery);                  // 상태창 둘째 칸
    return 1;
}
```

### ③ 원격 12칸 패널 — 보이는 부대와 조종하는 부대를 가른다
2기 이상 선택하면 12칸 패널 갱신은 상태창 12칸의 체력을 [Displayed HP](reference.md#eud-6ca94c) 캐시와, 유닛 종류를 따로 있는 종류 캐시와 비교해 달라진 칸의 와이어프레임을 바로 다시 그린다.
- 상태창 칸에 다른 유닛들을 써 넣으면 패널은 그 유닛들을 보여 주고, 우클릭 명령은 [Player 1 Selection Group](reference.md#eud-6284e8)에 든 원래 부대로 간다.
- 비교 루프는 값이 `0`인 칸을 건너뛴다. 칸 수를 줄이거나 비울 때는 살아 있는 첫 칸의 Displayed HP에 `0xFFFFFFFF`를 써서 불일치를 만들어야 빈 칸이 바로 숨겨진다.

### ④ 초상화 즉시 분리 — 영상 끝을 기다리지 않는다
초상화 갱신은 [Portrait Refresh Flag](reference.md#eud-68ac74)가 `0`이 아니고 이전 초상화 유닛과 대표 상태창 유닛이 다르면, 재생 중인 초상화 영상이 끝날 때(최대 약 60프레임)까지 기다리지 않고 한 프레임 만에 새 초상화로 바꾼다.
- 단독 선택에서 [Current Player Selection](reference.md#eud-6284b8) 첫 칸에 대상 유닛을 넣고, 두 갱신 플래그를 `1`, Displayed HP를 `0xFFFFFFFF`로 쓴다.
- 복사가 끝난 다음 프레임([Selection Status Refresh Flag](reference.md#eud-59723c)이 `0`)에 첫 칸만 원래 유닛으로 되돌린다. 선택원과 조종은 원래 유닛에 남고, 상태창과 초상화만 대상 유닛을 보여 준다.

```eps
function triggerInstantRemoteStatus(target) {
    if (isStatusUnitAlive(target) == 0) return 0;
    if (dwread(CLIENT_SEL) == 0 || dwread(CLIENT_SEL + 4) != 0) return 0;
    dwwrite(CLIENT_SEL, target);           // 다음 프레임에 원래 유닛으로 되돌린다
    bwrite(STATUS_REFRESH, 1);
    bwrite(PORTRAIT_REFRESH, 1);
    dwwrite(DISPLAYED_HP, 0xFFFFFFFF);     // 다시 그리기 강제
    return 1;
}
```

## 주의 사항
- **화면만 바꾸는 로컬 기법이다.** 다른 플레이어 화면이나 게임 진행에는 영향이 없지만, 이 주소들에서 읽은 값을 유닛 생성이나 오더 같은 동기 분기에 쓰면 방이 갈린다.
- **원격 마나로 주문이 실제로 나가지는 않는다.** 조준 커서, 명령 카드 버튼 조건, 표적 명령 송신까지는 통과한다. 하지만 일반 좌클릭 시전은 서버가 실제 선택 본체에 오더를 넣은 직후, 같은 프레임 트리거보다 먼저 도는 유닛 처리의 에너지 재검사에서 취소된다. 쓸 수 있는 범위는 커서 열기, 이동 중 Shift 예약 입력, 버튼 조건 원격 해금이다.
- **죽은 원격 유닛은 매 프레임 치운다.** 상태창에 넣은 원격 유닛은 실제 선택에 없어서 죽거나 사라져도 엔진이 칸을 비우지 않는다. 사망 애니메이션이 끝나 [Sprite](reference.md#cunit-0c)가 풀린 뒤 그 아이콘을 누르면 널 참조로 게임이 꺼진다. 매 프레임 트리거 맨 앞에서 12칸을 모두 읽고(`0`으로 읽힌 칸은 생존 검사에서 뺀다), 죽은 포인터는 같은 칸의 실제 선택 유닛이 살아 있으면 그 포인터로, 아니면 `0`으로 바꾼 뒤 두 플래그 `1`, Displayed HP `0xFFFFFFFF`로 다시 맞춘다.
- **선택 칸에 `0`을 쓰면 그 칸 읽기가 `0`으로 굳는다.** [Current Player Selection](reference.md#eud-6284b8)과 [statusScreenSelection](reference.md#eud-597208) 칸에 `0`을 쓰면, 유효한 유닛 주소를 다시 쓸 때까지 그 칸의 EUD 읽기가 `0`으로 나온다. 보이는 선택에는 `0`을 쓰지 않고, 정리할 때도 대응 칸 유닛이 살아 있으면 그 포인터로 덮는다.
- **쓰기 폭과 갱신 조건을 지킨다.** 두 플래그는 1바이트 칸이고 예제는 `bwrite`를 쓴다(엔진 쓰기 처리는 하위 1바이트만 반영한다). 상태창 칸에는 `0`이나 정확한 유닛 시작 주소만 쓰며, 중간 주소나 엉뚱한 주소는 무시된다. 초상화 플래그는 대표 유닛이 실제로 다른 유닛으로 바뀔 때만 먹고, 상태창을 바꾼 채 우클릭 조종을 이어 가려면 보이는 대상 안에 로컬 플레이어 소유의 명령 가능한 유닛이 한 기 이상 있어야 한다.
