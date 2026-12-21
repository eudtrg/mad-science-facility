# 트리거가 여닫는 조준 커서

## 영상 설명
에너지가 없는 마린 한 기로 세 장면을 차례로 보여 준다.

- 2단 조준: 조준 커서가 저절로 열리고, 시작점을 찍으면 깃발이 꽂히며 두 번째 커서가 바로 열린다. 방향을 찍으면 두 점을 잇는 직선 위로 폭발 5발이 차례로 떨어진다.
- 강제 취소: 조준 커서가 열린 채 마린이 피격되자, ESC나 우클릭 없이 커서가 닫힌다.
- 땅과 유닛 갈림: 공격 커서로 빈 땅을 찍으면 그 자리로 순간이동하고, 이어 열린 커서로 울트라리스크를 찍으면 그 적을 타격한다.

## 개념
```
 ① 열기   ── 유닛 버튼셋 줄 → 1버튼 배열 (보일 조건 = 기술 사용 또는 공격 동작)
        │      카드를 다시 그리면 한 번 불려 조준 모드로 들어가고, 카드는 229(조준 취소)로 바뀐다
        ▼ 플레이어 클릭
 ② 갈림   ── 대상이 있으면 유닛 오더, 없으면 땅 오더로 일반 명령 전송
        │      트리거는 결과 오더와 목표 칸만 읽는다
        ▼ 필요하면
 ③ 닫기   ── 조준 중 카드(229) 줄 → 조준 취소 동작 1버튼 배열
```

### ① 커서 열기 — 버튼 없이 조준 모드로 들어간다
→ 개념 카드: [명령 카드](concepts/button-set.md)

버튼의 보일 조건 칸에 원판 버튼 동작을 넣고 카드를 다시 그리게 하면, 카드 구성이 그 동작을 한 번 부른다.
- 쓰지 않는 버튼 배열 자리를 1버튼 배열로 덮고, 보일 조건 칸에 기술 사용 동작(`UseTech`, 값 `12`) 또는 공격 동작(`Attack`)을 넣는다. 누를 때 동작에는 혹시 눌려도 취소만 하는 조준 취소 동작을 둔다.
- Infestation(기술 12)의 [Techdata.dat - Energy Cost](reference.md#eud-656380)을 `0`으로 낮춰 두면 에너지 없는 일반 유닛도 기술 사용 커서를 연다.
- 대상 플레이어 화면에서 마린의 [s_button Offset](reference.md#eud-5187e8) 줄을 그 배열로 바꾸고 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 쓴다.
- 엔진은 조준 모드로 들어가며 카드를 `229`(`0xE5`, 조준 취소 카드)로 바꾼다. 그래서 바뀐 마린 줄이 다음 프레임에 또 불리지 않는다. 다음 프레임에 Current Button Set이 `0xFFFF`가 아니면 원래 줄을 되돌리고 `0xFFFF`를 한 번 더 써서 카드를 정리한다.

```eps
var cur = dwread(CUR_SET) & 0xFFFF;
if (pendUnit == 1 && cur != 0xFFFF) {             // 커서가 열렸으면 원래 줄 복원
    writeButtonRow(savedRow, rowUa, rowUb, rowUc);
    refreshCommandCard();
    pendUnit = 0;
}
if (armSeq != lastSeq) {                          // 새 열기 요청 (동기 값)
    lastSeq = armSeq;
    if (armKind == KIND_TECH) {                   // 줄을 트램펄린으로
        writeButtonRow(savedRow, 1, ARR_TECH, 0xFFFF);
        refreshCommandCard();
        pendUnit = 1;
    }
}
```

### ② 땅과 유닛 갈림 — 결과 오더만 읽으면 된다
→ 개념 카드: [현재 오더](concepts/current-order.md)

플레이어가 맵을 찍으면 엔진이 대상이 있는지에 따라 유닛 오더와 땅 오더를 갈라 일반 명령으로 보낸다.
- 기술 사용 커서(기술 12)로 땅을 찍으면 오더 6([Ignore (Normal)](reference.md#dat-orders-6))이 된다.
- 공격 커서로 빈 땅을 찍으면 [Attack Move](reference.md#dat-orders-14), 유닛을 찍으면 [Attack Unit (Normal)](reference.md#dat-orders-10)이나 [Attack](reference.md#dat-orders-8)이 된다.
- 모든 플레이어가 같은 트리거로 [Main Order ID](reference.md#cunit-4d), [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a), [Order Target Unit](reference.md#cunit-5c)(빈 땅이면 `0`)을 읽어 클릭을 알아챈다. 이 창에만 있는 Current Button Set 대신 이 값을 쓴다.
- 2단 조준은 첫 클릭을 읽자마자 커서를 다시 열어 만든다.

```eps
const ord = bread(hero + 0x4D);
const tx = wread(hero + 0x58); const ty = wread(hero + 0x5A);
const tp = dwread(hero + 0x5C);
if (ord == 6 && (tx != stopX || ty != stopY)) {
    // 클릭 결과(ord, tx, ty, tp)를 처리하고 제자리 Move로 세운다
}
```

### ③ 강제 닫기 — ESC 없이 커서를 닫는다
조준하는 동안 화면에 걸린 카드는 `229`다. 대상 플레이어 화면에서 Current Button Set이 `0xE5`일 때 [s_button Offset](reference.md#eud-5187e8) 표 안 229번 줄(전역 표의 고정 칸 `0x5192A4`)을 조준 취소 동작 1버튼 배열로 바꾸고 카드를 다시 그리면, 엔진이 조준 상태를 닫고 유닛 카드로 돌아간다. 카드가 `229`도 `0xFFFF`도 아닌 값이 되면 229번 줄을 원래대로 되돌린다.

## 주의 사항
- **열고 닫기는 대상 플레이어 창에서만 한다.** 커서는 로컬 UI라 멀티플레이에서는 대상 플레이어 분기 안에서만 줄을 바꾼다. 언제 열고 닫을지는 동기 값으로 정해 모든 창이 같은 순서를 따르고, 클릭으로 나가는 유닛 오더는 엔진이 정상 동기화한다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
- **선택된 유닛이 있어야 한다.** 고른 유닛이 없으면 카드 구성이 돌지 않아 커서가 열리지 않는다.
- **결과 오더는 읽자마자 덮는다.** 클릭으로 들어온 오더는 트리거보다 한 프레임 먼저 실행된다. 읽은 즉시 제자리 `Move`로 덮어 유닛이 이동하거나 사격하지 않게 막는다.
- **빌린 버튼 배열 세 자리는 다른 유닛의 것이다.** 맵에서 그 배열을 원래 쓰는 유닛이 나오면 쓰지 않는 다른 유닛의 버튼 배열 자리를 쓴다.
- **Infestation 에너지 0은 맵 전체에 걸린다.** 기술 에너지 비용은 모든 플레이어가 같이 쓰는 전역 표다.
