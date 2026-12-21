# 한 번 클릭으로 부르는 수송선 택시

## 영상 설명
- `[J]` 일반 이동 명령을 먼저 한 번 내린 뒤, 마린 8기와 탱크 1기(12칸)를 공수 버튼으로 한 번에 부른다. 수송선이 8칸을 꽉 채워 섬에 내려놓고 돌아와 나머지를 실어 나른다.
- `[K]` 섬 세 개 지형에서 같은 구역으로 나중에 부른 분대는 이미 오는 수송선에 합승하고, 다른 구역으로 부른 분대에는 두 번째 수송선이 따로 간다. 두 거점이 수송선을 서로 뺏지 않는다.
- `[L]` 가까이 있는 체력 70% 손상 드랍십은 건너뛰고 멀리 있는 멀쩡한 드랍십이 온다. 그 뒤 9번 칸 공수 버튼을 직접 눌러 볼 수 있다.

## 개념
```
 ① 공수 버튼        ── 지상 유닛 카드 9번 칸 · 지점을 찍으면 112(Move&Unload) 명령이 모든 창에 간다
        │
 ② 오더 요구 조건   ── 프레임 0에 189칸을 미리 채우고 112만 늘 허용(2)으로
        │
        ▼ 매 프레임
 ③ 112 → 96 전환    ── 탈 수 있는 지상 유닛만 Load Unit (Unknown)으로
        │
        ▼
 ④ 엔진 수송 배차   ── 수송선 찾기(75% 체력 필터) → 94로 부름 → 태우고 112로 비행 → 111 나선 하차
        │               같은 구역 합승 · 만석이면 해안 대기 → 다회 왕복
        ▼
 ⑤ 도착 대기        ── 93에 들어온 수송선의 승객을 바로 태움 · 고아 수송선은 3으로
```

### ① 공수 버튼 — 지상 유닛 카드에 지점 지정 하차를 단다
→ 개념 카드: [명령 카드](concepts/button-set.md)
전역 여유 버퍼([prev](reference.md#cimage-00), `0x52F568`)에 버튼 6개(이동, 정지, 공격, 순찰, 홀드와 9번 칸 공수)를 적고, 테란 지상 유닛 7종(마린, 고스트, 벌처, 골리앗, 탱크 모드 시즈 탱크, 파이어뱃, 메딕)의 [s_button Offset](reference.md#eud-5187e8) 줄이 이 배열을 가리키게 한다. 바로 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써 지금 골라 둔 카드도 다시 그린다.
- 공수 버튼의 보일 조건과 누를 때 동작은 원판 버튼에 들어 있는 값을 쓴다. 건물이 아닌 지상 유닛을 고르면 늘 켜져 있고, 누르면 [Move&Unload Unit (Transport)](reference.md#dat-orders-112) 지점 조준으로 들어간다.
- 찍은 목적지는 공식 지점 지정 명령 패킷(`0x15`)에 실려 모든 창에 같이 전해진다.

### ② 오더 요구 조건 — 112를 지상 유닛에 연다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)
오더에도 요구 조건이 있다. [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)은 오더마다 2바이트 시작 위치다. 처음엔 `0xFFFF`로 차 있다가, 처음 검사하는 칸이 `0xFFFF`이면 [Order Req Data](reference.md#eud-514cf8) 표를 훑어 등재된 모든 오더의 값을 한꺼번에 채운다.
- 112 칸만 먼저 `2`로 써 두면, 뒤이어 일반 이동 같은 다른 오더가 처음 검사될 때 원판 위치로 덮인다.
- 그래서 프레임 0에 189칸 전체를 엔진과 같은 순서로 미리 채운 뒤 112를 `2`(늘 허용)로 연다. 창마다 UI를 처음 쓰는 시점에 따로 채우면서 생기는 창별 차이도 사라진다. 매 프레임 112 칸이 `2`인지 다시 맞춘다.
- [Orders.dat - Can Be Queued](reference.md#eud-665700)의 112 칸을 `0`으로 해 Shift 예약을 막는다. 예약 큐에 들어간 112는 ③이 볼 수 없다.

### ③ 112를 96으로 — 탈 수 있는 지상 유닛만 바꾼다
→ 개념 카드: [현재 오더](concepts/current-order.md)
매 프레임 [First Unit Pointer](reference.md#eud-628430)부터 활성 유닛 목록을 돌며, [Main Order ID](reference.md#cunit-4d)가 112인 유닛 중 탈 수 있는 지상 유닛만 [Load Unit (Unknown)](reference.md#dat-orders-96)으로 바꾼다.
- 탈 수 있는 지상 유닛: 수송 칸을 주지 않고([Units.dat - Transport Space Provided](reference.md#eud-660988) `0`), 차지하는 칸([Units.dat - Transport Space Required](reference.md#eud-664410))이 `1`~`8`이고, [Status Flags](reference.md#cunit-dc)가 완성 상태이면서 건물·공중·잠복·탑승이 아닌(`& 0x77`이 `0x01`) 유닛이다.
- 바꿀 때 [Order Target Unit](reference.md#cunit-5c)과 [Main Order State](reference.md#cunit-4e)를 `0`으로 해 수송선 찾기를 처음부터 시작하고, [Order Queue Timer](reference.md#cunit-85)도 `0`으로 해 9프레임 주기를 기다리지 않는다.

```eps
function canConvertToAirlift(u) {
    const uid = wread(u + 0x64);
    if (bread(0x660988 + uid) != 0) return 0;          // 전역 Units.dat: 수송선 자신은 제외
    const spReq = bread(0x664410 + uid);
    if (spReq == 0 || spReq > 8) return 0;             // 못 타는 유닛은 255
    if ((dwread(u + 0xDC) & 0x77) != 0x01) return 0;   // 완성, 건물·공중·잠복·탑승 아님
    return 1;
}
// 활성 유닛 목록을 돌며
if (bread(u + 0x4D) == 112 && canConvertToAirlift(u) == 1) {
    dwwrite(u + 0x5C, 0);   // Order Target Unit
    bwrite(u + 0x4E, 0);    // Main Order State: 수송선 찾기부터
    bwrite(u + 0x85, 0);    // Order Queue Timer: 바로 실행
    bwrite(u + 0x4D, 96);   // Load Unit (Unknown)
}
```

### ④ 엔진 수송 배차 — 사람 유닛에게도 열려 있다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
96 처리는 유닛의 AI 정보([AI Data](reference.md#cunit-134))가 `0`이면 AI 전투 반응 검사를 건너뛰고 바로 아군 수송선 찾기를 부른다.
- 수송선이 1픽셀 밖이면 수송선에 [Load Unit (Mobile Transport)](reference.md#dat-orders-94)를 내려 부르고, 1픽셀 안에 닿으면 승객을 태운 직후 승객이 들고 있던 목표 좌표로 수송선에 112를 낸다. 사람 수송선은 AI 조기 하차 분기를 건너뛰고 목표 섬까지 곧장 가서 [Unload Unit (Transport)](reference.md#dat-orders-111)로 15틱 간격 나선 하차를 마치고 쉬는 상태로 돌아온다.
- 75% 체력 필터: 수송선 찾기는 올림한 체력이 최대 체력의 3/4 미만인 수송선을 건너뛴다. 드랍십(150)이면 111은 건너뛰고 112부터 부른다. 보호막이 가득 찬 셔틀은 예외다.
- 다회 왕복: 쓸 만한 수송선이 한 대라도 있으면 남은 공간을 보기 전에 "있음" 표시를 세운다. 그래서 수송선이 8칸을 채워 떠난 뒤에도 남은 병력은 96을 취소하지 않고 해안에서 기다리다가, 수송선이 비는 즉시 다시 부른다.
- 합승과 따로 배차: 이미 112로 날고 있는 수송선도 공간이 남고 목적지 AI 구역이 같으면 돌아와 태운다. 구역이 다르면 다른 쉬는 수송선을 따로 보낸다.

### ⑤ 도착 대기 — 수송선을 뺏기지 않게 한다
사람 수송선은 승객 1픽셀 안에 닿으면 AI 대기 대신 [Idle (Transport)](reference.md#dat-orders-93)로 넘어간다. 수송선 찾기는 94와 111만 빼고 93은 빼지 않는다. 그래서 승객의 96 주기가 최대 9틱 남은 사이 다른 거점의 호출이 그 수송선을 가로채 오락가락할 수 있다.
- 수송선이 93에 들어오면 대상 승객([Order Target Unit](reference.md#cunit-5c))의 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 내려 바로 태운다.
- 대상이 사라진 93 수송선은 [Guard (Player)](reference.md#dat-orders-3)로 돌려보낸다.
- 수송 비행과 섬 하차 중에는 트리거가 끼어들지 않는다.

## 주의 사항
- **쓰는 표는 모든 플레이어가 같이 쓴다.** 오더 요구 조건, 예약 가능 여부, 버튼 줄, 여유 버퍼, 현재 카드 칸은 모든 플레이어와 지정한 지상 유닛 종류 전체에 걸린다. Units.dat은 한 바이트도 고치지 않고 수송 칸 두 값은 거르는 데 읽기만 한다.
- **탈 수 있는 지상 유닛만 바꾼다.** 원판에서 못 타는 유닛(시즈 모드 탱크 `30`, 공중 유닛, 건물, 포탑 보조 유닛 등)의 [Units.dat - Transport Space Required](reference.md#eud-664410)는 `0`이 아니라 `255`다. 세 조건을 같이 보지 않으면 수송선 자신의 정상 하차(112)나 시즈 모드 탱크까지 96으로 잘못 바뀐다.
- **요구 조건 표는 프레임 0에 통째로 채운다.** 112 칸만 먼저 쓰면 다른 오더를 처음 검사할 때 덮이고, 창마다 처음 검사하는 시점이 달라 멀티플레이에서 창별 값이 어긋난다.
- **목적지는 해안에서 2타일 넘게 안쪽 평지에 찍는다.** 여러 유닛을 한 지점으로 부르면 엔진이 진형을 조금 흩트린다. 해안 가까이 찍으면 일부가 다른 AI 구역으로 나뉜다.
