# 마린 선택만으로 열리는 건물 배치 격자

## 영상 설명
- `[J]`: 광물·가스 0인 마린을 고르면 2×2 리버 실루엣 배치 화면이 열리고, 커서를 따라 타일이 초록·빨강으로 바뀐다. 초록 타일을 찍으면 마린은 제자리에 있고 그 타일 중심에 리버가 나타난다.
- `[K]`: 3×2 벙커 배치 화면이 열렸다가 ESC나 우클릭 없이 저절로 닫히고, 원래 마린 명령 카드로 돌아온다.

## 개념
```
 ① 배치 트램펄린   ── 마린 버튼셋 줄 → 1버튼 배열(보일 조건 = 건물 짓기 동작, 값 = 템플릿 번호)
        │             카드를 다시 그리면 한 번 불려 배치 화면(카드 230)이 열린다
        ▼
 ② 템플릿 준비     ── 배치 크기 · 비용 0 · 사용 가능 · 요구 조건 바로 통과
        │             건물 비트가 없어도 실루엣과 타일 격자가 그려진다
        ▼ 초록 타일 클릭
 ③ 첫 틱 가로채기  ── 건설 명령이 타일 중심과 템플릿을 적는다 → 첫 프레임에 오더를 정리
 ④ 강제 취소       ── 배치 중 카드(230) 줄 → 배치 취소 동작 1버튼 배열
```

### ① 배치 트램펄린 — 버튼 없이 배치 화면을 연다
→ 개념 카드: [명령 카드](concepts/button-set.md)

버튼의 보일 조건 칸에 원판 버튼 동작을 넣고 카드를 다시 그리게 하면, 카드 구성이 그 동작을 한 번 부른다.
- 1버튼 배열의 보일 조건 칸에 원판 건물 짓기 버튼 동작(`ProtossBuild`)을, 값 칸에 템플릿 유닛 번호를 넣는다. 시연은 2×2 리버 실루엣용(`81`)과 3×2 벙커용(`125`) 배열 둘을 쓴다.
- 대상 플레이어 화면에서 마린의 [s_button Offset](reference.md#eud-5187e8) 줄을 그 배열로 바꾸고 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 쓴다.
- 비용·보급 검사를 통과하면 엔진이 배치 중 표시를 켜고 카드를 배치 전용 취소 카드 `230`(`0xE6`)으로 바꾼다. Current Button Set이 `0xFFFF`가 아닌 값이 되면(늦어도 6틱 뒤) 마린 줄을 원래대로 되돌린다.

### ② 템플릿 준비 — 건물이 아니어도 실루엣과 격자가 뜬다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md), [요구 조건 표](concepts/unit-reqs.md)

배치 화면은 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)의 그림과 [Units.dat - Building Dimensions](reference.md#eud-662860)의 배치 크기만 보고, [Units.dat - Advanced Flags](reference.md#eud-664080)의 건물 비트는 요구하지 않는다. 그래서 건물이 아닌 유닛도 반투명 실루엣과 실시간 초록·빨강 타일 격자가 그대로 뜬다.
- [Units.dat - Building Dimensions](reference.md#eud-662860)에 `폭 + 높이 × 65536`을 쓴다(2×2 타일이면 `64, 64`).
- [Units.dat - Mineral Cost](reference.md#eud-663888), [Units.dat - Gas Cost](reference.md#eud-65fd00), [Units.dat - Supply Used](reference.md#eud-663ce8)를 `0`으로 두어 자원 0에서도 들어간다.
- [Player Units available](reference.md#game-18c)의 그 플레이어·템플릿 칸을 `1`로 두어 쓰지 않는 영웅·특수 번호도 유닛 요구 검사를 통과한다.
- [Unit Reqs data](reference.md#eud-514178)의 540번 워드와 [Order Req Data](reference.md#eud-514cf8)의 650번 워드에 빈 끝표시 `0xFFFF`를 두고, 템플릿의 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)을 `540`, 건설 오더 30([Build (SCV)](reference.md#dat-orders-30))의 [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)을 `650`으로 이어 두 요구 조건을 바로 통과시킨다.

```eps
function configureTemplate(playerId, tplUid, wPx, hPx) {
    dwwrite(PLACE_SIZE + tplUid * 4, wPx + hPx * 65536);   // 배치 크기
    wwrite(COST_MIN + tplUid * 2, 0);
    wwrite(COST_GAS + tplUid * 2, 0);
    bwrite(COST_SUP + tplUid, 0);
    bwrite(UNIT_AVAIL + playerId * 228 + tplUid, 1);       // 사용 가능
    keepTemplateReqs(tplUid);
}

function keepTemplateReqs(tplUid) {
    wwrite(UNIT_REQ_DAT + 540 * 2, 0xFFFF);                // 빈 끝표시
    wwrite(ORD_REQ_DAT + 650 * 2, 0xFFFF);
    wwrite(UNIT_REQ_OFF + tplUid * 2, 540);
    wwrite(ORD_REQ_OFF + ORD_BUILD * 2, 650);
}
```

### ③ 첫 틱 가로채기 — 걷지도 짓지도 않는다
→ 개념 카드: [현재 오더](concepts/current-order.md), [생산 대기열](concepts/build-queue.md)

초록 타일을 좌클릭하면 클라이언트가 표준 8바이트 건설 명령(`0x0C`: 오더 30, 타일 좌표, 템플릿 번호)을 보낸다.
- 받는 쪽은 오더 30에서 일꾼인지 보지 않고 유닛·오더 요구 조건과 지형 충돌만 확인한 뒤, 타일 중심 좌표(`타일 × 32 + 크기 / 2`)를 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에, 템플릿 번호를 [Build Queue 1](reference.md#cunit-98)에 적는다.
- 오더 30은 첫 프레임([Main Order State](reference.md#cunit-4e)이 `0`)에는 건물을 만들지 않고 이동 준비만 하고 돌아간다.
- 그 프레임에 트리거가 대기열 첫 칸을 빈 표시(`0xE4`)로, [Main Order ID](reference.md#cunit-4d)를 [Guard (Player)](reference.md#dat-orders-3)로, 단계를 `0`으로 정리하고 제자리 `Move`로 세우면, 마린은 0px 움직이고 건물도 생기지 않는다. 받아 둔 타일 중심에 원하는 유닛이나 장판을 만든다.

```eps
function interceptPlacement(u, expectedTpl) {
    const ord = bread(u + 0x4D);
    const bq0 = wread(u + 0x98);
    if (ord != ORD_BUILD || bq0 != expectedTpl) return 0;
    lastSnapX = wread(u + 0x58);         // 타일 중심 좌표
    lastSnapY = wread(u + 0x5A);
    wwrite(u + 0x98, QUEUE_EMPTY);       // 대기열 비우기
    bwrite(u + 0x4D, ORD_GUARD);         // 건설 오더 끊기
    bwrite(u + 0x4E, 0);
    return 1;
}
```

### ④ 강제 취소 — ESC 없이 배치 화면을 닫는다
배치하는 동안 화면에 걸린 카드는 조준 커서 카드 `229`가 아니라 `230`이다. 대상 플레이어 화면에서 [s_button Offset](reference.md#eud-5187e8) 표 안 230번 줄(전역 표의 고정 칸 `0x5192B0`)을 배치 취소 버튼 동작(`CancelPlacement`) 1버튼 배열로 바꾸고 카드를 다시 그리면, 엔진이 배치 표시와 실루엣을 풀고 한 프레임 만에 원래 유닛 카드로 돌아간다. 카드가 `230`이 아닌 값으로 돌아오면 230번 줄을 원래대로 되돌린다.

## 주의 사항
- **템플릿은 맵에서 쓰지 않는 번호로 잡는다.** Units.dat 다섯 칸, 오더 요구 위치, 두 요구 조건 표, s_button 0번·230번 줄, 빌린 버튼 배열 세 자리는 모든 플레이어와 그 유닛 종류 전체가 같이 쓴다. 템플릿에는 실제 전투에 안 쓰는 영웅 번호(예: `81` 워브링거)를 쓰고 실제 소환은 일반 유닛(`83` 리버)으로 하면 충돌 상자나 생산 비용에 영향이 없다. 빌린 버튼 배열을 원래 쓰는 유닛이 맵에 나오면 다른 자리를 쓴다.
- **화면 조작은 대상 플레이어만, 명령 처리는 모든 플레이어가 한다.** s_button 교체, Current Button Set 읽기·쓰기, 배치 화면 열기와 강제 취소는 로컬 UI라 대상 플레이어 창 안에서만 돌린다. 초록 타일 클릭의 건설 명령과 오더 가로채기는 동기 경로라 템플릿 설정·요구 조건 유지·가로채기는 모든 플레이어에서 똑같이 돌린다. 2인 이상 멀티플레이는 시연에서 다루지 않았다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
- **요구 조건 위치는 매 프레임 다시 쓴다.** 요구 조건 처리가 표에 `0xFFFF`가 남아 있으면 지연 초기화로 시작 위치 표를 덮을 수 있으므로 `540`과 `650`을 매 프레임 유지한다.
- **걸어갈 수 없는 타일은 거절된다.** 지상 비건물 시전자는 목표 타일까지 갈 수 있는지 검사를 받는다. 언덕 너머나 섬에 원격 배치하려면 공중이나 건물 속성의 시전자를 쓴다(시연은 지상 마린만 다룬다).
- **애드온이 붙는 건물 템플릿은 다루지 않았다.** 본체와 애드온 실루엣이 함께 뜨는 경우는 따로 살펴야 한다.
