# 아무 유닛이 찍는 핵 조준점

## 영상 설명
왼쪽에 핵 사일로가 붙은 커맨드 센터와 은폐한 옵저버, 배틀크루저, 아콘, 시즈 모드 탱크가 있다. 고스트는 없다. 오른쪽에는 적 기지가 있다.

- `[J]`: 옵저버 → 배틀크루저 → 아콘 차례로 사일로의 핵을 끌어와 적 기지에 붉은 조준점을 찍고, 핵이 떨어져 기지가 터진다. 옵저버는 은폐가 풀리지 않는다.
- `[K]`: 시즈 모드 탱크와 아콘이 번갈아 사일로를 거치지 않고 핵을 바로 쏜다.
- `[L]`: 조준 중이면 날아가던 핵과 붉은 조준점이 바로 사라지고, 대기 중이면 적 기지를 다시 세운다. 어느 시전자 머리 위에도 바위가 뜨지 않는다.

## 개념
```
 ① 사일로 조준 (오더 128·127) ── 고스트인지 묻지 않는다 → 사일로 핵을 오더 125로 쏘고
 ② 바로 쏘기   (오더 125)     ── 핵 미사일을 만들어 직접 건다. 사일로를 보지 않는다
        │
        ▼ 둘 다 시전자는 오더 129(핵 유도)로 간다
 ③ 상태 건너뛰기 ── 시전자는 상태 0을 밟지 않고 6(또는 7)으로 넘어간다
        │            → 없는 애니메이션의 바위와 조준점 누수를 피한다
        ▼
 ④ 대신 찍는 앵커 ── 애니메이션이 멀쩡한 다른 유닛이 상태 0을 밟아 조준점을 만든다
                      앵커는 시전자에 묶여, 시전자가 죽으면 핵과 조준점이 같이 정리된다
```

### ① 사일로 조준 — 고스트인지 묻지 않는 핵 조준
→ 개념 카드: [현재 오더](concepts/current-order.md)

오더 127([Attack Unit (Nuke)](reference.md#dat-orders-127))·128([Attack Ground (Nuke)](reference.md#dat-orders-128))과 무장된 사일로를 찾는 과정은 시전자가 고스트인지 전혀 보지 않는다.
- 움직이고 돌 수 있는 유닛이면 [Units.dat - Sight Range](reference.md#eud-663238) × 32픽셀까지 다가가 목표를 바라본다. 그다음 주인의 무장된 핵 사일로(108)에서 핵 미사일(14)을 오더 125로 띄우고, 자기는 오더 129([Nuke Track (Ghost)](reference.md#dat-orders-129))로 넘어간다.
- 이 경로 어디서도 은폐를 풀지 않는다. 옵저버나 다크 템플러도 은폐한 채 조준한다.
- 거는 법: [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 목표 좌표, [Order Target Unit](reference.md#cunit-5c)·[Main Order State](reference.md#cunit-4e)·[Order Queue Timer](reference.md#cunit-85)에 `0`을 쓰고 [Main Order ID](reference.md#cunit-4d)에 `128`을 쓴다. 대기 타이머를 0으로 두면 느린 오더(125·127·128)가 다음 프레임에 바로 돈다. 유닛을 노리려면 목표 유닛 칸에 대상을 넣고 `127`을 쓴다.

### ② 바로 쏘기 — 사일로를 보지 않는 오더 125
시즈 모드 탱크(30)처럼 돌 수 없는 유닛이나 사일로가 없는 곳에서는 핵 미사일(14)을 먼저 만들어 두고 오더 125([Attack (Nuke)](reference.md#dat-orders-125))를 직접 건다.
- 오더 125는 사일로를 전혀 참조하지 않는다. 올라간 뒤 숨은 채 궤도를 돌고(250프레임), 다시 나타나 내려와 목표 10픽셀 안에서 터진다.
- 피해는 원판 핵과 같다. 500과, 대상의 최대 체력과 최대 보호막을 더한 값의 2/3(내림) 가운데 큰 값이다.
- 미사일의 [Connected Unit](reference.md#cunit-80)에 시전자를, 시전자의 [Connected Unit](reference.md#cunit-80)에 미사일을 서로 넣고, 둘 다 목표 좌표를 맞춘 뒤 시전자를 오더 129로 보낸다.
- → 개념 카드: [명령 카드](concepts/button-set.md) — 상태 6으로 가는 시전자는 [Button Set](reference.md#cunit-94)를 `237`로 써서 핵 취소 버튼을 띄운다. 유도가 끝나면 원래 카드로 돌아온다.

### ③ 상태 건너뛰기 — 시전자는 오더 129의 상태 0을 밟지 않는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

오더 129는 상태 0에서 시전자의 `Anim 13`을 불러 붉은 조준점을 만들고, 상태 6에서 끝낼 때 `Anim 12`를 부른다. 고스트가 아닌 유닛이 이 길을 그대로 가면 두 가지가 터진다.
- **바위**: 배틀크루저·옵저버·마린·시즈 탱크 등 원판 유닛 82종은 주 이미지에 `Anim 13`이 없고, 아콘·다크 아콘은 자식 덧그림에 없다. 그대로 들어가면 머리 위에 바위가 뜨고, 벌처는 몸 그림이 사라진다.
- **조준점 누수**: 상태 0은 조준점 포인터를 [Resource - Resource Count](reference.md#cunit-d0) 자리에 적는다. 고스트가 아닌 유닛이 이걸 쥔 채 죽으면 엔진이 풀지 않아 조준점 풀이 계속 새고, 일꾼·사일로·파일런처럼 그 자리를 다른 뜻으로 쓰는 유닛에서는 크래시가 난다.

그래서 시전자는 상태 0 직전에 [Main Order State](reference.md#cunit-4e)를 `6`으로 바꿔 `Anim 13`과 조준점 기록을 통째로 건너뛴다. `Anim 12`까지 없는 6종(시즈 모드 탱크 25·30, 저그 알 36·59·97, 맵 리빌러 101)과 건물 이후 번호(106 이상)는 `7`로 건너뛴다. 상태 7은 끝맺는 애니메이션을 부르지 않는 대신 스스로 끝나지 않으므로, 핵이 터지거나 사라지면 매 프레임 검사가 시전자를 기본 명령([Units.dat - Human Init Action](reference.md#eud-662268))으로 돌려보낸다.

```eps
// tickDesignator: 시전자가 오더 129 상태 0에 들어서면 바로 건너뛴다
if (st == 0) {
    var nuke = dwread(u + 0x80);                   // Connected Unit = 핵 미사일
    if (hasBadAnim12(wread(u + 0x64)) != 0) bwrite(u + 0x4E, 7);
    else                                    bwrite(u + 0x4E, 6);
    if (nuke != 0 && dwread(nuke + 0x0C) != 0 && wread(nuke + 0x64) == 14) {
        wwrite(u + 0x58, wread(nuke + 0x58));      // 조준 좌표 = 착탄 좌표
        wwrite(u + 0x5A, wread(nuke + 0x5A));
        if (canDotAnchor(dotAnchor) != 0 && bread(dotAnchor + 0x4D) != 129) {
            dwwrite(dotAnchor + 0x80, u);          // 앵커는 시전자에 묶는다
            bwrite(dotAnchor + 0x4E, 0);
            bwrite(dotAnchor + 0x4D, 129);         // 앵커가 상태 0을 밟아 조준점 생성
        }
    }
}
```

### ④ 대신 찍는 앵커 — 다른 유닛이 조준점을 만든다
`Anim 12`·`13`이 멀쩡한 다른 유닛(도트 앵커)에 오더 129 상태 0을 걸어 붉은 조준점만 대신 만들고 거둔다. 앵커의 [Connected Unit](reference.md#cunit-80)에는 시전자를 넣는다.
- 앵커로 쓸 수 있는 유닛: 스캐너 스윕(33), 메딕(34), 지상에 내려앉은 테란 건물(106·111·113·114·116·122), 무적 파워업(128·129, 215~227), 고스트 계열(1·16·99·100·104).
- **미사일이 아니라 시전자에 묶는 까닭**: 핵 미사일은 올라간 뒤 숨는 단계(오더 125 상태 2)에서 자기를 가리키는 연결을 모두 지우고 시전자 하나만 되살린다. 앵커를 미사일에 묶으면 발사 직후 조준점이 사라진다. 시전자에 묶으면 미사일이 숨든 말든 착탄 직전까지 남는다.
- **시전자가 죽으면**: 엔진의 정리 과정이 미사일과 앵커의 [Connected Unit](reference.md#cunit-80)을 함께 `0`으로 민다. 날아가던 핵 취소와 조준점 제거가 한 번에 끝난다. 스캐너 스윕(33) 앵커는 엔진이 비우지 않으므로 매 프레임 검사가 죽은 시전자를 보고 그 칸을 `0`으로 쓴다.
- **스캐너 스윕 앵커**: 오더 129가 끝나면 기본 오더 140([Idle (Scanner Sweep)](reference.md#dat-orders-140))으로 돌아가면서 자폭 신호가 남을 수 있다. 매 프레임 [Order Signal](reference.md#cunit-4f)의 `0x04` 비트를 끄고 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))으로 바꿔 둔다.

## 주의 사항
- **멈춤·죽음·취소는 매 프레임 직접 정리한다.** 엔진의 핵 취소 명령과 락다운·스테이시스·마엘스트롬 자동 취소는 고스트 계열만 알아본다. 매 프레임 `beforeTriggerExec()`에서 `tickDesignator(u, dotAnchor)`를 불러 [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)와 [Status Flags](reference.md#cunit-dc)의 비활성 비트 `0x400`을 보고 핵과 조준점을 거둔다. 손으로 끊을 때는 `cancelDesignator(u, dotAnchor)`를 쓴다. → 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)
- **움직이지 못하거나 돌지 못하는 유닛은 사일로 조준을 쓰지 않는다.** 시즈 모드 탱크(30) 같은 유닛은 오더 128에서 방향을 못 맞춰 그 자리에 멈춰 버린다. `canOrderNuke()`가 이들과 건물·보조 유닛, 미완성·잠복·은닉·비활성 유닛을 거부하므로, 이런 유닛은 `launchDirectNuke()`로 쏜다. 포탑 같은 보조 유닛은 바로 쏘기에도 직접 걸지 않는다.
- **P1~P8만 쓴다.** P9 이상 확장 플레이어가 핵을 쏘면 크래시가 난다. [Player ID](reference.md#cunit-4c)가 8 미만인 시전자·미사일·앵커만 받는다.
- **바로 쏘기는 보급 8을 잠깐 차지한다.** 만든 핵 미사일(14)이 터지거나 취소될 때까지 주인의 보급 8을 쓴다.
