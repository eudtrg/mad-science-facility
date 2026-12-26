# 스스로 주문을 거는 아군 마법사

## 영상 설명
한 화면을 다섯 구역으로 나눴다. 왼쪽 위 하이 템플러, 오른쪽 위 배틀크루저, 가운데 사이언스 베슬, 왼쪽 아래 아비터, 오른쪽 아래 디파일러다. 화면 글씨는 클릭 수와 주문별 시전 횟수다.

- 앞 장면(`Vanilla OFF`)에서는 클릭 0회 상태로 다섯 마법사가 주문을 하나도 쓰지 않는다.
- 기법을 켠 뒤(`AutoCast ON`)에는 클릭 0회 그대로 사이오닉 스톰, 야마토 포(미사일 터렛·울트라리스크), 디펜시브 매트릭스(다친 질럿), 이레디에이트(오버로드·드론), 스테이시스 필드, 플레이그가 각 구역에서 연달아 나간다.
- 새로 만든 아비터는 은폐장을 켠 채(`Cloak:ON`) 스테이시스를 쓴다.

## 개념
```
 ① 기본 명령 세 칸  ── Human Init · Idle Order · Computer Init을 160(Guard (Computer))으로
        │
        ▼ 9프레임마다
 ② 컴퓨터 경계 오더 ── 플레이어 종류를 묻지 않고 내장 AI 주문 판단을 부른다
        │               쓸 주문이 없으면 156(Script (Computer)) → 다시 160
        ▼
 ③ 주문 조건        ── 에너지 · 기술 표 · 표적 조건이 맞으면 마법사 고유 주문 오더를 낸다
        │               AI가 없는 유닛은 전역 시전 쿨다운을 남기지 않아 연달아 쓴다
        ▼
 ④ 아비터 예외      ── Human Init은 130 그대로 두어 은폐장을 살린다
```

### ① 기본 명령 세 칸 — 마법사를 컴퓨터 경계 오더에 묶는다
→ 개념 카드: [현재 오더](concepts/current-order.md)
마법사 종류마다 기본 명령 세 칸을 `160`([Guard (Computer)](reference.md#dat-orders-160))으로 바꾼다.
- [Units.dat - Human Init Action](reference.md#eud-662268): 새로 태어난 사람 유닛이 받는 오더다. 태어나자마자 160에 들어간다.
- [Units.dat - Idle Order](reference.md#eud-664898): 주문이나 이동이 끝난 뒤 돌아가는 오더다. 시전 뒤에도 다시 160으로 온다.
- [Units.dat - Computer Init Action](reference.md#eud-662ea0): 쓸 주문이 없을 때 [Script (Computer)](reference.md#dat-orders-156)이 AI 정보가 없는([AI Data](reference.md#cunit-134) `0`) 사람 유닛을 이 오더로 되돌린다. 160이면 160과 156 사이를 끊김 없이 돈다.
- 이미 맵에 있는 마법사는 [Main Order ID](reference.md#cunit-4d)에 `160`을 한 번 쓴다. [Main Order State](reference.md#cunit-4e), [Main Order Timer](reference.md#cunit-54), [Order Queue Timer](reference.md#cunit-85)를 `0`으로 같이 두면 다음 틱에 바로 시전 판단을 한다.

```eps
// 전역 Units.dat 표의 마법사 종류(uid) 칸 세 개를 Guard (Computer)로
function enableHumanAutocast(uid) {
    bwrite(0x662EA0 + uid, 160);                // Computer Init Action
    bwrite(0x664898 + uid, 160);                // Idle Order
    if (uid != 71) bwrite(0x662268 + uid, 160); // Human Init Action (아비터는 130 유지)
}
// 이미 맵에 있는 마법사(주소 u)를 바로 진입시킨다
function activateUnitAutocast(u) {
    bwrite(u + 0x4E, 0); bwrite(u + 0x54, 0); bwrite(u + 0x85, 0);
    bwrite(u + 0x4D, 160);                      // Main Order ID
}
```

### ② 컴퓨터 경계 오더 — 플레이어 종류를 묻지 않는다
유닛 오더는 [Order Queue Timer](reference.md#cunit-85)가 `0`이 될 때마다 `8`을 다시 채우는 9프레임 주기로 느린 처리를 돈다. 이때 표적이 겹치지 않게 하는 표시([AI Action Flag](reference.md#cunit-92))도 지운다.
- [Guard (Computer)](reference.md#dat-orders-160)는 플레이어 종류나 [AI Data](reference.md#cunit-134)를 보지 않고 곧바로 내장 AI 주문 판단을 부른다.
- 쓸 주문이 없으면 [Script (Computer)](reference.md#dat-orders-156)으로 넘어가고, 156은 ①의 Computer Init Action으로 되돌린다. 세 칸이 모두 160이면 사람 유닛도 이 순환에서 빠지지 않는다.

### ③ 주문 조건 — 에너지, 기술, 표적
주문 판단은 [Energy](reference.md#cunit-a2), 기술 표, 표적 조건이 맞으면 마법사 고유 주문 오더를 낸다: [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability (Defensive Matrix)](reference.md#dat-orders-141), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Plague)](reference.md#dat-orders-144).
- 기술은 사용 가능·연구 완료 두 표를 본다. 원판 기술(`0`~`23`)은 [SC Technologies Available (0-23)](reference.md#game-dd34)·[SC Technologies Researched (0-23)](reference.md#game-de54), 확장팩 기술(`24`~`43`)은 [BW Technologies Available (24-43)](reference.md#game-ff60)·[BW Technologies Researched (24-43)](reference.md#game-10050)다. 시전할 기술은 두 표 모두 `1`로 열어 둔다.
- 공통 주문 실행 루틴은 [AI Data](reference.md#cunit-134)가 있는 유닛이면 전역 AI 시전 쿨다운을 세우고, AI가 없는 유닛만 이를 건너뛰어 연달아 쓴다. 같은 사람 플레이어에게 AI가 붙은 마법사가 한 번이라도 시전하면, 이 대기는 AI 타운이 열린 컴퓨터 플레이어에서만 줄어들기 때문에 그 뒤로 자동 시전이 모두 멈춘다.
- 디펜시브 매트릭스: 은폐하지 않은 아군이 교전 중([Order Target Unit](reference.md#cunit-5c)이 `0`이 아님)이고, 최대 체력 `100` 이상, 현재 체력 `75` 이하일 때.
- 야마토 포: 공격할 수 있는 방어 건물, 유닛이 탄 벙커, 체력과 보호막 합이 `200`~`450`인 영웅 아닌 유닛 가운데 가장 가까운 적을 고른다. 쉴 때는 맵 전체의 보이는 적에서, 맞았을 때는 512픽셀 안에서 찾는다.
- 스톰·스테이시스·플레이그: 96픽셀 범위 적 점수 합 `250` 이상과 아군 피해 비율 조건을 본다. 스테이시스는 아군과 교전 중인 건물 아닌 적이 있어야 한다.
- 이레디에이트: UMS 맵에서는 엔진이 모든 플레이어의 AI 전술 플래그를 켜므로 유기체 일꾼(드론, SCV), 오버로드, 메딕에만 반응한다.

### ④ 아비터 예외 — 은폐장을 살린다
원판 아비터(`71`)는 Computer Init Action과 Human Init Action이 `130`, Idle Order가 `2`다. [Script (Cloak Nearby Units)](reference.md#dat-orders-130)이 보조 오더 `131`(은폐장)을 건 직후 Idle Order로 넘어간다.
- 그래서 Human Init Action은 `130` 그대로 두고 나머지 두 칸만 `160`으로 바꾼다. 새 아비터는 130으로 은폐장을 켠 뒤 Idle Order를 따라 160으로 넘어가 은폐장과 자동 시전을 같이 유지한다.
- 태어난 직후 130이 도는 동안에는 현재 오더를 160으로 덮지 않는다. 덮으면 은폐장([Secondary Order ID](reference.md#cunit-a6) `131`)이 꺼진다.

## 주의 사항
- **기본 명령 세 칸은 모든 플레이어가 같이 쓴다.** 바꾼 마법사 종류는 사람과 컴퓨터 모두에게 적용된다. 처음 바꿀 때 원래 세 바이트를 저장해 두었다가 되돌리고, 이미 160에 들어가 있는 유닛은 일반 대기 오더로 따로 돌려놓는다.
- **지원 종류와 플레이어를 제한한다.** 고스트(`1`), 사이언스 베슬(`9`), 배틀크루저(`12`), 퀸(`45`), 디파일러(`46`), 커세어(`60`), 다크 아콘(`63`), 하이 템플러(`67`), 아비터(`71`) 9종과 P1~P8만 쓴다. P9 이상은 8인 AI 배열 밖을 건드릴 위험이 있고, 라바(`35`)는 156의 특수 분기에서 강제로 끝날 수 있고, 메딕(`34`)은 [Idle (Medic)](reference.md#dat-orders-175)으로 빠져 순환이 끊긴다.
- **무기가 있는 마법사는 평타를 알아서 쏘지 않는다.** 배틀크루저, 아비터, 고스트, 커세어는 160 대기 중 AI 정보가 없는 분기에서 자동 교전을 건너뛴다. 에너지가 모자라거나 표적이 없으면 서 있기만 한다. 직접 공격·어택땅·홀드를 주거나 원래대로 되돌리면 정상으로 쏜다.
- **주문을 막을 때는 두 표를 같이 `0`으로 쓴다.** 기본 해금 주문인 디펜시브 매트릭스(`6`)와 다크 스웜(`14`)은 연구 완료 표가 아니라 사용 가능 표만 본다. 원치 않는 경쟁 주문(예: 디파일러의 다크 스웜)을 꺼 두면 원하는 주문만 쓴다.
- **무기 없는 마법사는 적 사거리 밖에 둔다.** 하이 템플러, 디파일러, 사이언스 베슬은 적 사거리 안에서 맞으면 스스로 도망간다.
