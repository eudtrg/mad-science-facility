# 걷던 자세 그대로 멈추는 유닛

## 영상 설명
위아래 환영 질럿 두 기가 같은 수명을 받고 오른쪽으로 걷는다. 화면 아래 글씨는 두 질럿의 X 좌표와 남은 수명(Timer)이다.

- 2초쯤 위 질럿만 걷던 자세 그대로 멈추고, X와 Timer 숫자도 멈춘다. 아래 질럿은 계속 걷고 수명이 줄어든다.
- 아래 질럿이 수명이 다해 먼저 사라져도 위 질럿은 멈춘 채 남아 있다.
- 위 질럿을 다시 넣으면 멈춘 자리에서 남은 수명 그대로 걸어가다가 사라진다.

## 개념
```
 활성 목록 ── 엔진은 매 프레임 이 목록만 돌며 이동·오더·타이머·애니메이션을 돌린다
 First Unit Pointer ─▶ [A] ⇄ [대상] ⇄ [B] ⇄ … ⇄ [앵커(꼬리)]
                              │
 ① 떼기                       ▼ 앞뒤 칸을 서로 잇고 대상의 연결은 0으로
 First Unit Pointer ─▶ [A] ⇄ [B] ⇄ … ⇄ [앵커]      [대상] 그림만 남고 0틱으로 멈춤
                                                      │
 ③ 멈춘 동안 죽거나 사라짐 ── 엔진은 다시 넣을 때까지 기다린다
 ④ 표적 정리      ── 사라진 유닛을 가리키는 칸을 비운다
                                                      ▼
 ② 머리 앞에 넣기
 First Unit Pointer ─▶ [대상] ⇄ [A] ⇄ [B] ⇄ … ⇄ [앵커]   멈춘 자리에서 이어 움직임
```

### ① 목록에서 떼기 — 그림은 남기고 시뮬레이션만 멈춘다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
유닛의 이동 물리, 무기 쿨다운, 상태이상, 환영 수명([Remove Timer](reference.md#cunit-110)), 주 오더와 보조 오더, 스프라이트 애니메이션 틱은 모두 [First Unit Pointer](reference.md#eud-628430)에서 시작하는 활성 목록 순회 안에서만 돈다. 화면 그리기는 타일 줄마다 따로 꿴 스프라이트 목록을 돈다. 그래서 유닛만 활성 목록에서 빼면 화면에는 멈추기 직전 프레임이 그대로 남고, 모든 시뮬레이션과 타이머는 0틱으로 멈춘다.
- 대상의 앞 칸과 뒤 칸을 [Previous Unit](reference.md#cunit-00)·[Next Unit](reference.md#cunit-04)으로 서로 잇는다. 대상이 머리면 First Unit Pointer를 뒤 칸으로 옮긴다. 마지막으로 대상 자신의 두 연결을 `0`으로 비운다.
- 죽는 중인 유닛(오더 [Die](reference.md#dat-orders-0)), 벙커에 탄 유닛, 숨김 목록의 유닛은 떼지 않는다.
- 보조 유닛([Units.dat - Advanced Flags](reference.md#eud-664080) `0x10`)과 스캐너 스윕(`33`)·맵 리빌러(`101`)는 원래 활성 목록에 없으므로 대상에서 뺀다. 스캐너 스윕과 맵 리빌러는 따로 [firstRevealer](reference.md#eud-628434) 목록에 있다.

```eps
function freezeUnit(u) {
    const next = dwread(u + 0x04);          // Next Unit
    if (next == 0) return 0;                // 꼬리는 뗄 수 없다
    const prev = dwread(u + 0x00);          // Previous Unit
    if (prev == 0) {                        // 머리: 전역 활성 목록 머리를 뒤 칸으로
        dwwrite(FIRST_ACTIVE_UNIT, next); dwwrite(next + 0x00, 0);
    } else {                                // 중간: 앞뒤 칸을 서로 잇는다
        dwwrite(prev + 0x04, next); dwwrite(next + 0x00, prev);
    }
    dwwrite(u + 0x00, 0); dwwrite(u + 0x04, 0);
    return 1;
}
```

### ② 머리 앞에 넣기 — 목록 끝은 건드리지 않는다
활성 목록의 머리는 First Unit Pointer로 읽고 쓸 수 있지만, 목록 끝을 가리키는 전역 값은 EUD로 건드릴 수 없다. 그래서 뒤 칸이 없는(`Next Unit == 0`) 꼬리 유닛은 떼지 않고, 다시 넣을 때도 살아 있는 머리 앞에 끼운다. 이렇게 하면 꼬리를 건드리지 않고 머리와 중간 유닛을 몇 번이든 떼고 넣을 수 있다.
- 새 유닛은 머리 바로 뒤에 끼워지므로, 목록에 두 기 이상 살아 있을 때 두 번째로 만든 유닛이 계속 꼬리에 남는다. 이 유닛을 화면 밖의 무적 앵커로 두면 나머지 유닛은 모두 뗄 수 있다.
- 멈춘 유닛인지는 두 연결이 모두 `0`이면서 활성·[Hidden Unit List Head](reference.md#eud-628428)·firstRevealer·[First Empty Unit](reference.md#eud-628438)의 머리도, [lastDyingUnit](reference.md#eud-62842c)도 아닌지로 가린다. 다섯 목록 어디에도 없어야 멈춘 유닛이다. 이 검사로 두 번 넣기와 이미 지워진 유닛 넣기를 막는다.

```eps
// unfreezeUnit 끝부분: 표적 정리 뒤 전역 활성 목록 머리 앞에 끼운다
const head = dwread(FIRST_ACTIVE_UNIT);
dwwrite(u + 0x00, 0);       // Previous Unit: 새 머리
dwwrite(u + 0x04, head);    // Next Unit: 옛 머리
dwwrite(head + 0x00, u);
dwwrite(FIRST_ACTIVE_UNIT, u);
```

### ③ 멈춘 동안 죽거나 사라질 때 — 엔진은 다시 넣을 때까지 기다린다
- 떼어 낼 때 두 연결을 `0`으로 비워 두었으므로, 멈춘 동안 `RemoveUnit`이 불려도 엔진의 활성 목록 빼기는 아무 일도 하지 않고 유닛은 정상적으로 숨김 목록으로 넘어간다. 그 뒤에는 멈춘 유닛이 아니므로 다시 넣기가 막힌다. 수송 공간이 있는 유닛(셔틀·드랍십·벙커·수송 업그레이드를 한 오버로드, 환영은 제외)은 숨김 목록으로 가지 않고 그대로 서 있다가, 다시 넣은 뒤에 치워진다.
- 멈춘 동안 치명타를 맞거나 `KillUnit`을 받으면 엔진은 오더를 [Die](reference.md#dat-orders-0)로 쓰기만 하고 목록은 옮기지 않는다. 유닛은 멈춘 채 기다리다가, 다시 넣은 다음 프레임에 사망 처리가 진행되고 이후 칸이 회수된다.

### ④ 표적 정리 — 사라진 유닛을 가리키는 칸을 비운다
멈춘 동안 다른 유닛이 죽거나 숨겨지면, 엔진이 그 유닛을 가리키는 칸을 지우는 순회는 활성 목록과 숨김 목록만 돈다. 그래서 멈춘 유닛에는 이미 없는 유닛을 가리키는 표적이 남을 수 있다. 다시 넣기 전에 [Target Unit](reference.md#cunit-14), [Order Target Unit](reference.md#cunit-5c), [Auto-Target Unit](reference.md#cunit-7c), [Connected Unit](reference.md#cunit-80), [Unit beingBuilt](reference.md#cunit-ec), [Irradiated By](reference.md#cunit-11c) 여섯 칸을 보고, 가리키는 유닛의 [Sprite](reference.md#cunit-0c)가 `0`이거나 오더가 Die이거나 숨김 목록에 있으면 `0`으로 비운다. [Sub Unit](reference.md#cunit-70)이 있으면 그 보조 유닛의 같은 여섯 칸도 정리한다.

```eps
function clearStaleRef(u, off) {
    const t = dwread(u + off);
    if (t == 0) return;
    if (dwread(t + 0x0C) == 0        // Sprite 없음: 칸이 회수됨
        || bread(t + 0x4D) == 0      // Main Order ID 0: 죽는 중
        || isInHiddenList(t) != 0)   // 숨김 목록으로 감
        dwwrite(u + off, 0);
}
```

### 멈춘 유닛이 그대로 하는 일
- 보조 유닛은 활성 목록이 아니라 본체의 Sub Unit을 따라 함께 갱신된다. 그래서 본체를 멈추면 포탑도 같이 멈추고, 보조 유닛만 따로 멈출 수는 없다.
- 멈춘 유닛도 플레이어별 목록([Previous Player Unit](reference.md#cunit-68)·[Next Player Unit](reference.md#cunit-6c))과 공간 탐색에는 남는다. 선택, 피격, 트리거 감지는 그대로 된다.

## 주의 사항
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 부른다.** dat 표는 하나도 바꾸지 않고 전역에 쓰는 것은 활성 목록 머리뿐이지만, 활성 목록 순서는 모든 플레이어가 같이 쓰는 동기 상태다. 로컬 플레이어 분기 안에서 부르지 않는다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
- **목록 맨 끝 유닛은 멈출 수 없다.** 화면 밖에 무적 앵커 유닛을 두어 꼬리를 붙잡아 둔다. 대상 뒤에 살아 있는 활성 유닛이 하나도 없으면 떼기가 실패한다.
- **Shift 예약 명령에 유닛 표적이 걸린 채 오래 멈추지 않는다.** [Order Queue Head](reference.md#cunit-74) 뒤의 예약 명령은 EUD로 닿지 않아 정리할 수 없다.
- **멈춘 유닛은 시야 갱신에서 빠진다.** 다른 아군 시야가 없으면 주변에 안개가 다시 덮일 수 있다.
