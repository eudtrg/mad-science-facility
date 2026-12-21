# 선택을 건드리지 않는 원격 생산·이동 명령

## 영상 설명
P1이 마린 6기를 박스로 골라 둔 채 진행한다.

- `[J]` 래퍼를 켜고 멀리 있는 배럭 생산과 스커지 이동을 보내는 동안에도, 아래 선택창과 초록 선택원은 마린 6기 그대로이고 우클릭하면 마린이 움직인다.
- `[K]` 래퍼를 끄고 같은 명령을 보내면 명령이 실제로 가는 선택이 배럭으로 넘어간다. 우클릭하자 마린은 서 있고 배럭 집결지만 옮겨 간다. 래퍼를 다시 켜자 우클릭이 마린에게 돌아온다.

## 개념
```
 이 창 분기 안에서 QueueGameCommand 한 번으로 묶어 보냄
   13 00 11      공유 선택을 숨은 17번 부대에 저장
   09 01 <tag>   원격 유닛 하나 선택
   1F / 14 / 20  생산 · 우클릭 이동 · 생산 취소
   13 01 11      17번 부대를 공유 선택으로 복원
        │
        ▼ 몇 프레임 뒤 모든 창이 같은 프레임에 끼어들기 없이 처리
 공유 선택: 마린 6기 → 배럭 → 마린 6기
 화면 선택: 처음부터 끝까지 마린 6기
```

### ① 묶음 명령 — 저장, 선택, 명령, 복원을 한 번에
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md) · [생산 대기열](concepts/build-queue.md)

명령은 [Network Buffer](reference.md#eud-654880)에 이어 붙고 [Network Buffer Used](reference.md#eud-654aa0)만큼 실려 나간다. 래퍼는 [Local Nation ID](reference.md#eud-512684) 분기 안에서 네 명령을 한 번의 `QueueGameCommand`로 적재한다. 턴 패킷 처리는 한 묶음을 프레임 끼어들기 없이 이어 돌리므로, 처리 직전의 공유 선택이 원격 명령 직후 그대로 돌아온다.
- 재선택 패킷으로 되돌리면 선택한 유닛 수(1~12기)만큼 길이가 늘고 패킷 사이에 선택이 엇갈릴 틈이 남는다. 숨은 부대 저장·복원은 유닛 수와 상관없이 늘 6바이트다.
- 원격 유닛은 16비트 태그로 고른다. 태그는 `(유닛 칸 번호 + 1) + [Uniqueness Identifier](reference.md#cunit-a5) × 2048`이다.
- 생산은 모든 창에서 그 건물의 [Build Queue 1](reference.md#cunit-98)에, 이동은 대상 유닛의 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 같은 프레임에 반영된다.

```eps
function sendTrainSafe(u, unitType, slot) {
    if (isAliveUnit(u) == 0) return 0;
    if (unitType > MAX_TRAIN_UID) return 0;
    if (isValidHiddenSlot(slot) == 0) return 0;   // 10..17만
    if (getQueueFreeBytes() < 13) return 0;
    bwrite(PKT_TRAIN_SAFE + 2, slot);             // 13 00 <slot>
    bwrite(PKT_TRAIN_SAFE + 12, slot);            // 13 01 <slot>
    wwrite(PKT_TRAIN_SAFE + 5, encodeUnitTag(u)); // 09 01 <tag>
    wwrite(PKT_TRAIN_SAFE + 8, unitType);         // 1F <unit>
    QueueGameCommand(PKT_TRAIN_SAFE, 13);
    return 1;
}
```

### ② 공유 선택과 화면 선택 — 래퍼가 없으면 선택을 빼앗긴다
부대 저장, 부대 복원, 유닛 선택 명령은 모두 플레이어별 공유 선택([Player 1 Selection Group](reference.md#eud-6284e8))만 바꾸고 화면 선택([Current Player Selection](reference.md#eud-6284b8))은 건드리지 않는다.
- 앞뒤 저장·복원 없이 `09 01 <tag>`만 보내면 공유 선택은 원격 건물로 바뀌고 화면은 원래 유닛으로 남는다. 그 뒤 플레이어의 우클릭은 공유 선택을 따라 원격 건물의 집결지([Rally - Rally Coordinates](reference.md#cunit-f8))로 간다.
- 클라이언트의 선택 송신은 마지막으로 보낸 목록과 비교해 같으면 보내지 않는다. 같은 유닛을 다시 드래그해도 패킷이 나가지 않아, 복원할 때까지 빼앗긴 상태가 이어진다.

### ③ 숨은 부대 칸 — 17번이 안전한 최상한
부대 지정 명령(`0x13`)은 키보드에 있는 `0..9`번 말고도 숨은 `10..18`번까지 받는다. 그런데 [Hotkeyed Unit](reference.md#game-d70) 표는 플레이어마다 `0x360`바이트(18칸 × `0x30`)라 자기 영역은 `0..17`번뿐이고, 숨은 칸의 최근 사용 시각 표도 플레이어마다 `10..17`번 8칸뿐이다.
- `18`번을 보내면 저장은 다음 플레이어의 0번 부대 48바이트를 지우고 덮어쓰고, 복원은 다음 플레이어의 10번 숨은 칸 시각 2바이트를 덮어쓴다. 그래서 `17`번이 사용자 부대 `0..9`와 겹치지 않는 최상한이고, `isValidHiddenSlot()`은 `10..17` 밖을 모두 거부한다.
- 플레이어가 2기 이상을 한꺼번에 고르면 엔진이 그 선택을 `10..17` 가운데 가장 오래 안 쓴 칸에 자동 저장한다. 후보를 17번에서 10번 쪽으로 훑으며 시각이 더 작을 때만 바꾸는데, 시작 때 8칸 시각이 모두 `0`이라 첫 다중 선택은 17번을 덮고 이후 16, 15 순으로 내려가 10번이 가장 늦게 덮인다. 묶음 안의 `09 01`은 1기 선택이라 묶음 도중에는 자동 저장이 돌지 않는다.

### ④ 저장이 멈추는 경우 — 남의 유닛을 골라 뒀을 때
부대 저장은 대상 칸 48바이트를 먼저 비운 뒤 공유 선택 `0..11`칸을 앞에서부터 옮겨 담는다. 이때 [Player ID](reference.md#cunit-4c)가 명령을 보낸 플레이어와 다른 첫 유닛을 만나면, 그 칸만 건너뛰지 않고 저장 전체를 끝낸다. 그 유닛과 뒤쪽 칸이 모두 빠진다. 0번 칸부터 상대나 중립 유닛이면 숨은 칸은 0기로 남고, 복원은 빈 칸을 만나면 아무것도 하지 않아 묶음 끝의 `13 01 11`이 헛돈다.

```eps
function hasOwnedSelection(playerId) {
    if (playerId >= 8) return 0;
    const base = SHARED_SEL_BASE + playerId * 48;    // Player 1 Selection Group
    if (isAliveUnit(dwread(base)) == 0) return 0;    // 빈 선택이면 0
    for (var k = 0 ; k < 12 ; k++) {
        const u = dwread(base + k * 4);
        if (u != 0) {
            if (isAliveUnit(u) == 0) return 0;
            if (bread(u + 0x4C) != playerId) return 0; // 남의 유닛이면 0
        }
    }
    return 1;
}
```

## 주의 사항
- **패킷 조립은 소유 플레이어 분기 안에서만 한다.** [Network Buffer](reference.md#eud-654880)와 [Network Buffer Used](reference.md#eud-654aa0)는 이 창이 턴 패킷을 쌓는 송신 버퍼다. `QueueGameCommand`는 [Local Nation ID](reference.md#eud-512684) 분기 안에서만 부르고, 그 안에서 모든 플레이어가 같이 쓰는 변수를 바꾸지 않는다.
- **남의 유닛을 골랐거나 아무것도 안 골랐으면 보내지 않는다.** 숨은 칸이 비어 복원이 일어나지 않는다. 원격 건물이 공유 선택에 남아 빼앗긴 상태가 풀리지 않고, 보던 상대·중립 유닛 선택은 공유 선택에서 사라진다. 래퍼 앞에서 `hasOwnedSelection()`이 `1`인지 보고, `0`이면 그 프레임은 건너뛰거나 다음 프레임으로 미룬다.
- **저장과 복원을 나누면 10번을 쓴다.** 한 묶음은 같은 턴에 끼어들기 없이 돌아 17번으로 충분하다. `saveSelection()`과 `restoreSelection()`을 다른 프레임이나 턴에 부르면 그 사이 드래그 같은 다중 선택이 17번부터 덮어 엉뚱한 부대가 돌아온다. 이때는 `SAFE_SPLIT_SLOT`(`10`)을 쓰거나, 비어 있지 않은 17번을 미리 한 번 복원해 사용 시각을 찍어 두거나, 한 묶음으로 바꾼다. 10번도 가장 늦게 덮일 뿐이라 다중 선택이 여러 번 이어지면 결국 덮인다.
- **18번 이상은 쓰지 않는다.** 다음 플레이어의 0번 부대와 10번 숨은 칸 시각이 함께 망가진다. `isValidHiddenSlot()` 가드를 빼거나 범위를 넓히지 않는다.
- **송신 버퍼 상한을 넘기지 않는다.** [Network Maximum Buffer Size](reference.md#eud-57f0d8)(128~512바이트)를 넘으면 명령이 조용히 빠진다. 매 프레임 난사하지 말고 `getQueueFreeBytes()`로 여유를 본 뒤 바뀐 것이 있을 때만 보낸다.
