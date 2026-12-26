# 한 자원을 함께 캐는 여러 일꾼

## 영상 설명
- `[J]` 광물 대조: 왼쪽 원판 광물은 SCV 10기가 한 기씩 차례로 캐고, 오른쪽 광물은 10기가 동시에 캔다.
- `[K]` 가스 대조: 왼쪽 리파이너리는 SCV가 한 기씩 들어가고, 오른쪽 리파이너리에는 8기가 한꺼번에 들어가 가스를 나른다. 들어가 있는 동안 리파이너리가 부서져도 8기 모두 살아서 나온다.
- `[L]` 봉인과 해방: 잠긴 광물 앞에 SCV들이 줄을 서 기다리다가, 잠금을 풀자 모두 다시 캐기 시작한다. 남은 양이 적은 광물이 바닥나자 일꾼들이 옆 광물로 옮겨 간다.

## 개념
```
 자원 (광물 176~178 · 완성된 리파이너리·익스트랙터·어시밀레이터)
   Resource - Gatherer Queue Count ── 0이어야 들어간다 · 들어가며 1 · 끝나면 무조건 −1
   대기열: 자원 → 일꾼 → 일꾼 …        (막혀서 기다리는 일꾼들)
        │
 ① 잠금 청소        ── 매 프레임 1~0xFF를 0으로 → 여러 일꾼이 한꺼번에 들어간다
        │               동시에 끝나 0 → 0xFF로 내려간 값도 같이 치운다
        ▼
 ② 덧그림 없는 깨우기 ── 기다리는 일꾼에 Cycle Counter 7 + Maelstrom Timer 1
        │               다음 프레임 상태이상 끝 처리가 대기열에서 떼고 바로 채취로 보낸다
        ▼
 ③ 봉인 게이트      ── 0x7F로 막아 대기열에 모았다가, 0으로 풀며 차례로 깨운다
```

### ① 잠금 청소 — 한 자원에 여럿이 들어가게 한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

엔진의 채취 진입 검사는 자원의 [Resource - Gatherer Queue Count](reference.md#cunit-d3)가 `0`이어야 통과시킨다. 들어가면 `1`을 쓰고, 채취가 끝나면 무조건 `1`을 뺀다.
- 동시 채취를 허용할 자원은 매 프레임 이 칸이 `1`~`0xFF` 중 무엇이든 `0`으로 지운다. 여럿이 동시에 끝나면 `0 → 0xFF → 0xFE`로 내려가므로 이런 값도 같이 지운다.
- 가스 채취([Enter/Exit Gas Mine](reference.md#dat-orders-83))는 건물 쪽에 한 명만 앉는 칸이 따로 없다. 잠금만 비워 주면 여러 일꾼이 동시에 들어간다. 들어가 있는 동안 건물이 부서져도, 숨는 타이머(최대 37프레임)가 끝날 때 일꾼마다 자기 좌표를 기준으로 안전하게 나온다.
- 여럿이 동시에 끝나 값이 `2` 이상이 된 프레임에는, 끝 처리가 대기자 한 기를 대기열에서 떼어 놓고 진입에 실패해 어디에도 줄 서지 않은 일꾼이 남을 수 있다. 이 일꾼은 [Can Harvest Minerals](reference.md#dat-orders-86)·[Can Enter Gas Mine](reference.md#dat-orders-82) 오더의 단계 `2`에 멈춰 있으므로, 그 프레임에 [Main Order State](reference.md#cunit-4e)를 `0`으로 되돌려 다시 들어가게 한다.

```eps
// 동시 채취 자원 resPtr: 매 프레임
const d3 = bread(resPtr + 0xD3);            // Resource - Gatherer Queue Count
if (d3 != 0) {
    if (d3 >= 2) recoverOrphanWorkers(resPtr); // 줄에서 떨어진 일꾼: 단계 0으로
    bwrite(resPtr + 0xD3, 0);               // 1~0xFF(내려간 값 포함) 모두 지움
}
if (dwread(resPtr + 0xD4) != 0) wakeQueuedWorkers(resPtr); // 대기열 머리가 있으면 깨우기
```

### ② 덧그림 없는 깨우기 — 줄 선 일꾼을 바로 채취로 보낸다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

이미 대기열에 들어간 일꾼은 잠금을 `0`으로 바꿔도 스스로 깨어나지 않는다.
- 기다리는 일꾼에 [Cycle Counter](reference.md#cunit-122) `7`과 [Maelstrom Timer](reference.md#cunit-124) `1`을 쓰면, 다음 프레임 주 오더보다 먼저 상태이상 끝 처리가 돈다. 마엘스트롬 덧그림이 전혀 없어도, 일꾼이면 대기열에서 떼기, 예약된 [Harvest 4 (Unknown)](reference.md#dat-orders-89) 지우기, 바로 채취 진입을 한 번에 처리한다.
- 깨울 일꾼은 [Can Harvest Minerals](reference.md#dat-orders-86)이나 [Can Enter Gas Mine](reference.md#dat-orders-82)의 단계 `2`에서 기다리고, 아무것도 들고 있지 않은([Worker - Is Carrying Something](reference.md#cunit-ce) `0`) 일꾼이다.
- 먼저 깬 일꾼이 곧바로 잠금 `1`을 차지하므로, 자원마다 한 프레임에 가드를 통과한 첫 대기자 한 기만 깨운다. 나머지는 다음 프레임에 차례로 깬다.
- 깨우기 전에 그 일꾼의 Maelstrom Timer, [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119)가 모두 `0`이고 [Status Flags](reference.md#cunit-dc)의 `0x400`(행동 불가)이 꺼져 있는지 먼저 본다. 진짜 마엘스트롬에 걸린 일꾼을 건드리면 그 효과를 지워 버린다.

```eps
// 가드를 통과한 첫 대기자 w 한 기만 깨운다
if (bread(w + 0x124) != 0 || bread(w + 0x117) != 0 || bread(w + 0x119) != 0 ||
    (dwread(w + 0xDC) & 0x400) != 0) {
    // Maelstrom · Lockdown · Stasis · 행동 불가: 건너뜀
} else {
    bwrite(w + 0x122, 7);   // Cycle Counter: 다음 프레임에 상태 타이머 처리
    bwrite(w + 0x124, 1);   // Maelstrom Timer 1: 덧그림 없이 끝 처리만 돈다
    return 1;
}
```

### ③ 봉인 게이트 — 모아 두었다가 한꺼번에 푼다
- 봉인할 자원은 동시 채취 모드가 아닌 봉인 모드로 등록한다. 동시 채취 모드는 매 프레임 잠금 칸을 지우므로 봉인 값도 지워 버린다.
- 지금 캐고 있는 일꾼이 한 기도 없을 때 잠금 칸에 `0x7F`를 쓴다. 새로 오는 일꾼은 들어가지 못하고 대기열에 쌓인다.
- 풀 때는 잠금 칸을 `0`으로 쓰고 그 자원을 동시 채취 모드로 바꾼 뒤 첫 대기자를 깨운다. 이후 프레임마다 ①·②가 이어져 줄 선 일꾼이 모두 다시 캔다.
- 광물이 바닥나면 일꾼들은 원판 동작대로 옆 광물로 옮겨 간다.

## 주의 사항
- **한 구역에 일꾼을 너무 몰지 않는다.** DAT는 바꾸지 않지만, 일꾼 충돌 크기([Units.dat - Unit Dimensions](reference.md#eud-6617c8))를 줄이거나 128×128픽셀 한 구역에 100기 넘게 넣으면 길찾기 버퍼가 넘쳐 게임이 꺼질 수 있다. 구역당 32기 이하로 둔다.
- **깨우기 전에 가드부터 본다.** Maelstrom·Lockdown·Stasis 타이머와 행동 불가 비트가 하나라도 있으면 그 일꾼은 건너뛴다.
- **줄에서 떨어진 일꾼은 같은 프레임에 되돌린다.** 잠금 값이 `2` 이상이 된 프레임에 복구하지 않으면 그 일꾼은 단계 `2`에 멈춘 채 남는다.
- **봉인은 캐는 일꾼이 없을 때만 건다.** 캐던 일꾼이 끝날 때 잠금이 `0x7F`에서 `0x7E`로만 줄고 대기자 한 기가 대기열에서 떨어져 진입하지 못한 채 단계 `2`로 멈춘다. 봉인을 풀 때 대기열만 깨우면 이 일꾼은 끝까지 남으므로 단계를 `0`으로 되돌려 풀어야 한다.
- **깨운 일꾼에게 짧은 부작용이 있다.** 깨우기를 건 다음 프레임 첫 틱 동안 그 일꾼에게 준 수동 명령이 빠질 수 있고, Cycle Counter `7`이 그 일꾼의 다른 8프레임 주기 상태이상 타이머를 최대 7프레임 앞당긴다.
