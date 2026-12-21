# 플레이어마다 다른 리더보드

## 영상 설명
왼쪽은 P1 창, 오른쪽은 P2 창이다. 중립 건물 4기(보급고, 벙커, 아카데미, 아머리)가 스위치이고, 각자 클릭한 건물에 따라 자기 리더보드가 바뀐다.

- 처음에는 두 창 모두 리더보드가 없다.
- 같은 순간 왼쪽 위에는 광물 순위(`Minerals`)가, 오른쪽 위에는 킬 순위(`Total Kills`)가 뜬다.
- 다음에는 왼쪽이 커스텀 점수(`Custom Score`), 오른쪽이 광물 순위로 바뀐다. 마지막에는 왼쪽만 리더보드를 숨기고 오른쪽은 광물 순위를 그대로 둔다.

## 개념
```
 리더보드 설정 칸 (게임 전체에 하나, 이 창에서 직접 씀)
   종류 · 표시 대상 · 목표값 · 제목 · 컴퓨터 포함
        │
        ▼ 16프레임마다 순위 계산 (트리거와 상관없이)
 ② 종류에 따라 갈림
   ├─ 숨김 · 자원 · 킬 · 점수 · 목표 3종 · 탐욕 ── 플레이어별 값을 읽어 화면용 표만 정렬
   └─ Control 4종 ── 트리거 조건이 같이 쓰는 유닛 집계를 다시 채움   ✗ 쓰지 않음
        │
        ▼ 1초마다 그리기
 ① 종류 = 0 ? 숨김 : 표 그리기
```

### ① 자동 갱신 — 종류 칸 하나로 켜고 끈다
UMS 게임이 시작되면 엔진은 리더보드 대화상자를 숨긴 채 만들어 두고, 16프레임마다 순위 계산을, 1초 UI 타이머마다 표 그리기를 트리거와 상관없이 돌린다. 그리기는 [Leader Board Type](reference.md#game-e61c)이 `0`이면 대화상자를 숨기고, 아니면 계산된 표를 그린다. 그래서 종류 칸 하나만 바꿔도 다음 주기에 표가 나타나거나 사라진다.
- 나머지 칸을 먼저 쓰고 종류 칸을 맨 마지막에 써서 표를 켠다.
- [Leader Board Subtype](reference.md#game-e61e)은 순위를 매길 대상이다. 자원 `0`(광물)·`1`(가스)·`2`(합계), 유닛 `0..232`(`229` 전체, `230` 병력, `231` 건물, `232` 생산 건물), 점수 `0..7`(`0` 총점, `7` 커스텀).
- [Leader Board Goal](reference.md#game-e620)은 목표판과 탐욕의 남은 양을 셀 기준이다. [Leader Board String Index](reference.md#game-e624)는 제목 문자열 번호(하위 16비트)이고, [Leaderboard Has Computer Players](reference.md#game-e618)는 컴퓨터 행을 보일지 정한다.

```eps
function setLocalLeaderboard(lbType, param, goal, labelStrId, showComputers) {
    if (isSafeLeaderboardType(lbType) == 0) return 0;   // 8종만 통과
    if (isValidLeaderboardParam(lbType, param) == 0) return 0;
    if (labelStrId > 0xFFFF) return 0;
    if (lbType == LB_HIDE) {
        bwrite(LB_TYPE, 0);
        return 1;
    }
    var show = 0;
    if (showComputers != 0) show = 1;
    dwwrite(LB_SHOW_COMPUTERS, show);
    wwrite(LB_PARAM, param);
    dwwrite(LB_GOAL, goal);
    dwwrite(LB_LABEL_STR, labelStrId);
    bwrite(LB_TYPE, lbType);                            // 마지막에 써서 켠다
    return 1;
}
```

### ② 읽기만 하는 8종 — Control 4종은 뺀다
계산 함수는 종류 값에 따라 12갈래로 나뉜다.
- 숨김(`0`), 자원(`19`), 킬(`20`), 점수(`21`), 목표 자원(`35`), 목표 킬(`36`), 목표 점수(`37`), 탐욕(`40`)은 플레이어별 자원·킬·점수 칸을 읽어 화면용 8줄 배열에 정렬만 한다.
- Control(`17`), Control at Location(`18`), Goal Control(`33`), Goal Control at Location(`34`)은 `Bring`, `Command` 계열 트리거 조건이 같이 쓰는 유닛 집계 캐시를 다시 채우고, 로케이션판은 공간 탐색까지 돌린다. 한 창에서만 켜면 그 캐시를 읽는 조건 결과가 창마다 갈릴 수 있다.

### ③ 창마다 다른 표 — 동기 계산 밖
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

동기 검사는 유닛, 자원, 공유 난수, 타일 시야만 해시하고 리더보드 설정 칸과 화면용 정렬 배열은 넣지 않는다. 8종 계산 경로는 공유 난수나 게임 상태를 쓰지 않는다. 그래서 [Local Nation ID](reference.md#eud-512684)나 이 창의 선택([Current Player Selection](reference.md#eud-6284b8))으로 갈린 분기 안에서 쓰면 그 창의 리더보드만 바뀐다. 시연은 이 창에서 고른 스위치 건물을 로컬 선택 칸으로 판정해 광물, 킬, 커스텀 점수, 숨김을 고른다.

## 주의 사항
- **표준 리더보드 트리거와 섞지 않는다.** 설정 칸은 게임 전체에 하나뿐인 전역 칸이라, 표준 트리거를 같이 쓰면 그 트리거가 모든 플레이어의 칸을 한꺼번에 덮어쓴다. 이 칸을 조건으로 읽는 트리거가 없고 8종만 쓸 때에 한해 창마다 달라도 안전하다.
- **Control 4종은 쓰지 않는다.** `17`, `18`, `33`, `34`를 넘기면 `setLocalLeaderboard`가 `0`을 돌려주고 아무 칸도 쓰지 않는다. 이 4종만 읽는 로케이션 칸([Leader Board Condition](reference.md#game-e61d))도 건드리지 않는다.
- **로컬에서 고른 값은 리더보드 칸에만 흘린다.** 동기 변수, 유닛, 자원, 트리거 흐름에는 섞지 않는다. 시연의 건물 클릭도 선택만 바꿀 뿐 유닛 오더를 내리지 않는다.
- **반영이 최대 1.7초쯤 늦다.** 직접 쓰기는 트리거 액션처럼 즉시 재계산을 예약하지 않아 다음 16프레임 계산과 1초 UI 타이머를 기다린다. 한 화면을 48프레임 이상, 녹화할 때는 96프레임쯤 유지한다.
- **제목과 컴퓨터 행은 매번 같이 쓴다.** 제목이 `0`이나 빈 문자열이면 엔진 기본 제목이 나온다. 엔진이 게임 시작 때 컴퓨터 포함 칸을 `1`로 두므로, 사람 플레이어만 올리려면 `0`을 함께 쓴다.
