# 맵 곳곳 유닛 위에 뜨는 반투명 설계도

## 영상 설명
왼쪽 아래 마린을 고르면 배치 화면이 열린다.

- `[J]`: 날아다니는 공중 유닛 12기마다 반투명 배틀크루저 설계도와 초록 테두리가 붙어 함께 움직인다.
- `[K]`: 컴샛 스테이션 4기 오른쪽 빈 땅에 벙커 패드가 뜬다. 1번 패드 위 탱크가 시즈 모드가 되면 그 패드만 사라지고, 탱크 모드로 돌아오면 다시 나타난다.
- `[L]`: 앵커 65기 가운데 64기에만 설계도가 뜨고 65번째는 건너뛴다. 배치를 닫고 10기를 지운 뒤 다시 열면 남은 55기 위에 뜬다. 우클릭하면 모든 설계도가 한 번에 정리된다.

## 개념
```
 ① 착륙 트램펄린   ── 마린 버튼셋 줄 → 1버튼 배열(보일 조건 = 착륙 동작, 값 = 설계도 번호)
        │             카드를 다시 그리면 착륙 배치 화면이 열린다
        ▼
 ② 중립 애드온 스캔 ── 중립(P12) 유닛 가운데 애드온 비트 + 요구 조건 [0xFF02, 설계도]인 앵커마다
        │             전용 64칸 풀에서 반투명 설계도·초록 테두리를 앵커 스프라이트에 붙인다
        ▼
 ③ 배치 크기       ── 31×31이면 타일 검사 0번 → 어디든 뜬다 / 96×64면 막힌 패드는 숨긴다
 ④ 앵커 번호 대역   ── 애드온 오프셋 칸이 다른 표와 겹치지 않는 번호만 쓴다
 ⑤ 착륙 가로채기    ── 같은 종류 유닛에 착륙 오더가 닿으면 1틱 안에 대기로 되돌린다
```

### ① 착륙 트램펄린 — 클릭 없이 배치 화면을 연다
→ 개념 카드: [명령 카드](concepts/button-set.md)
버튼의 보일 조건 칸에 원판 버튼 동작을 넣고 카드를 다시 그리게 하면, 카드 구성이 그 동작을 한 번 부른다.
- 1버튼 배열의 보일 조건 칸에 원판 착륙 버튼 동작을, 값 칸에 설계도 유닛 번호를 넣는다. 시연은 배틀크루저(`12`)용과 벙커(`125`)용 배열 둘을 쓴다.
- 대상 플레이어 화면에서 마린의 [s_button Offset](reference.md#eud-5187e8) 줄을 한 틱 동안 그 배열로 바꾸고 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 쓴다.
- 착륙 동작은 자원·보급을 보지 않고 바로 [Land (Building)](reference.md#dat-orders-71) 배치 화면을 열고, 카드는 배치 취소 카드 `230`(`0xE6`)이 된다. 자원이나 일꾼이 없는 영웅에게도 열린다.
- 닫을 때는 [s_button Offset](reference.md#eud-5187e8) 표 안 230번 줄(전역 표의 고정 칸 `0x5192B0`)을 배치 취소 버튼 동작(`CancelPlacement`) 1버튼 배열로 한 틱 바꾼다. 우클릭으로 닫아도 된다. 어느 쪽이든 1틱 안에 모든 칸이 정리된다.

### ② 중립 애드온 스캔 — 앵커 64기에 설계도를 붙인다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)
설계도가 애드온 비트가 꺼진 테란 유닛([Units.dat - Group Flags](reference.md#eud-6637a0) 비트 1, 가스 건물 제외)이면, 배치 화면을 여는 순간 엔진은 중립 플레이어(P12)의 살아 있는 유닛을 모두 훑는다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)의 애드온 비트(`0x2`)가 켜져 있고 요구 조건 첫 쌍이 `[0xFF02, 설계도 번호]`인 유닛을 앵커로 본다.
- 앵커마다 전용 64칸 풀에서 반투명 GRP 설계도와 초록 테두리 이미지를 꺼내 앵커 스프라이트에 자식 이미지로 붙인다. 그래서 앵커가 공중에서 움직여도 트리거 없이 화면 프레임마다 따라가고, F5로 HD·SD를 바꿔도 깨지지 않는다.
- 65기째부터는 풀이 바닥나 조용히 건너뛴다. 배치가 닫히면 모든 칸을 한꺼번에 회수한다.
- 앵커 종류를 [Unit Reqs data](reference.md#eud-514178)의 꼬리 칸에 잇는다. 시연은 `535`번 워드에 `[0xFF02, 12]`, `540`번 워드에 `[0xFF02, 125]`를 쓰고, 앵커의 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)을 `535`·`540`으로 둔다. 게임 2프레임 뒤에 쓰고 매 프레임 유지한다.

```eps
// 전역 Units.dat 표와 Unit Reqs data 꼬리 칸으로 앵커와 설계도를 잇는다
function configureAnchor(anchorUid, blueprintUid, reqSlot, offX, offY) {
    const tr = dwread(0x664080 + anchorUid * 4);
    dwwrite(0x664080 + anchorUid * 4, tr | 2);           // Advanced Flags 애드온 비트
    dwwrite(addonOffsetAddr(anchorUid), (offX & 0xFFFF) + (offY & 0xFFFF) * 65536);
    wwrite(0x514178 + reqSlot * 2, 0xFF02);              // 요구 조건 첫 쌍 [0xFF02, 설계도]
    wwrite(0x514178 + (reqSlot + 1) * 2, blueprintUid);
    wwrite(0x660A70 + anchorUid * 2, reqSlot);           // Dat Requirement Offset
    return 1;
}
```

### ③ 배치 크기 — 무조건 뜨는 설계도와 막히면 숨는 패드
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)
앵커마다의 배치 가능 검사는 설계도 [Units.dat - Building Dimensions](reference.md#eud-662860)의 가로·세로 픽셀을 32로 나눈 타일 수만큼 지형과 점유를 훑는다.
- `31 × 31`을 주면 타일 수가 `0 × 0`이 되어 검사가 한 번도 돌지 않는다. 움직이는 공중 앵커 위나 절벽 위에도 언제나 뜬다.
- `96 × 64`(3×2 타일)를 그대로 두고 [Units.dat - Addon Placement](reference.md#eud-6626e0)에 음수 X 오프셋(`−96, 0`)을 주면 앵커 오른쪽 빈 땅에 패드가 뜬다.
- 점유 검사는 움직일 수 있는 유닛은 비켜설 수 있다고 보고 통과시킨다. 시즈 모드 탱크처럼 움직일 수 없는 지상 유닛이나 내려앉은 건물이 올라와 있으면, 다시 열 때 그 패드의 설계도를 숨기고 비켜나면 다시 보여 준다.

### ④ 앵커 번호 대역 — 겹쳐도 되는 칸만 쓴다
애드온 오프셋 배열은 유닛 번호 `106`부터 시작한다. 그보다 작은 번호는 앞 표의 칸을 대신 읽는다.
- `80`~`105`(`92` 제외)는 쓰이지 않는 [Units.dat - Building Dimensions](reference.md#eud-662860) `[202]`~`[227]` 칸과 겹치므로 안전하다. 시연의 공중 앵커 모조(`80`)는 이 칸을 `0`으로 둔다.
- `106`~`201`은 정식 [Units.dat - Addon Placement](reference.md#eud-6626e0)을 쓴다. 시연의 지상 앵커 컴샛 스테이션(`107`)은 `(−96, 0)`이다.
- `0`~`79`는 실제 건물의 배치 크기를, `202`~`227`은 충돌 상자 표를 덮으므로 쓰지 않는다.
- 설계도 이미지 오프셋은 부호 있는 8비트(`−128`~`+127`)라, 오프셋과 두 배치 크기로 계산한 값이 이 범위를 넘으면 쓰지 않는다.

### ⑤ 착륙 가로채기 — 잘못 내린 착륙을 1틱 안에 되돌린다
배치 화면에서 지도를 좌클릭해도 고른 유닛 종류가 설계도와 다르면(마린 `0` 대 `12`·`125`) 엔진이 명령을 스스로 거부한다. 종류가 같은 떠 있는 유닛에 착륙 오더가 닿으면, 트리거가 첫 틱에 [Main Order ID](reference.md#cunit-4d)를 [Guard (Player)](reference.md#dat-orders-3)로, [Main Order State](reference.md#cunit-4e)를 `0`으로 돌리고 목표 좌표를 현재 위치로 맞춘다.

```eps
function interceptLandOrder(u) {
    if (bread(u + 0x4D) != 71) return 0;   // Land (Building)
    bwrite(u + 0x4D, 3);                   // Guard (Player)
    bwrite(u + 0x4E, 0);
    const ux = wread(u + 0x28); const uy = wread(u + 0x2A);
    wwrite(u + 0x10, ux); wwrite(u + 0x12, uy);   // Target Pos
    wwrite(u + 0x58, ux); wwrite(u + 0x5A, uy);   // Order Target
    return 1;
}
```

## 주의 사항
- **쓰는 자료는 모두 전역이다.** [Units.dat - Advanced Flags](reference.md#eud-664080), [Units.dat - Building Dimensions](reference.md#eud-662860), [Units.dat - Addon Placement](reference.md#eud-6626e0), [Units.dat - Dat Requirement Offset](reference.md#eud-660a70), [Unit Reqs data](reference.md#eud-514178), [s_button Offset](reference.md#eud-5187e8)의 0번·230번 줄, 빌린 버튼 배열 세 자리는 모든 플레이어와 그 유닛 종류 전체가 같이 쓴다. 요구 조건 표는 545워드(`0`~`544`) 안의 꼬리 칸(`535`~`536`, `540`~`541`)만 써서 `0xFFFF` 경계를 지키고, 2프레임 뒤에 써야 지연 초기화에 덮이지 않는다.
- **화면 조작은 대상 플레이어만, 나머지는 모든 플레이어가 한다.** [s_button Offset](reference.md#eud-5187e8) 교체와 [Current Button Set](reference.md#eud-68c14c) 읽기·쓰기는 로컬 UI라 `getuserplayerid()` 분기 안에서만 돌린다. 유닛 생성, P12로 넘기기, Units.dat 설정, 이동 오더, 착륙 가로채기는 모든 클라이언트에서 똑같이 돌린다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
- **공중 앵커는 배치를 먼저 닫고 지운다.** 배치 중 `RemoveUnit`이 풀을 저절로 떼어 내는 경로는 지상 건물 비트([Status Flags](reference.md#cunit-dc)의 `0x2`)가 켜진 건물 앵커(`106`~`201`)에서만 돈다. 공중 비건물 앵커(`80`~`105`)는 먼저 배치 취소로 닫고 지운 뒤 필요하면 다시 연다. 순서를 어기면 전용 풀이 망가지고 게임이 멈출 수 있다.
- **설계도와 앵커 조건을 지킨다.** 설계도는 애드온 비트가 없는 테란 유닛이어야 하고 가스 건물(`110`, `149`, `157`)은 안 된다. 앵커와 설계도가 같은 번호여도 안 된다.
