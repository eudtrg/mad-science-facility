# 움직이는 셔틀 아래로 나오는 게이트웨이 포털

## 영상 설명
- 왼쪽에 게이트웨이와 보병들, 오른쪽에 이리저리 날아다니는 셔틀이 있다.
- 연결하기 전(`Link: OFF`)에는 보병에게 게이트웨이 진입을 시켜도 바로 거절되어 왼쪽에 남는다.
- 연결한 뒤(`Link: ON`)에는 질럿, 마린, 파이어뱃, 저글링이 차례로 게이트웨이에 들어가 셔틀이 지금 떠 있는 자리 아래로 튀어나온다. 저그 비트를 켜지 않은 메딕 두 기는 끝까지 왼쪽에 남는다.

## 개념
```
 ① 진입자 종족 비트 ── 통과시킬 종류의 그룹 플래그를 저그로 바꾼다 (유닛을 만들기 전에)
 ② 앵커 잇기       ── 같은 트리거 안에서 입구를 나이더스 커널로 바꿔 출구 주소를 쓰고 되돌린다
        │
        ▼ 진입 오더를 걸면
 ③ 나이더스 진입   ── 진입 오더는 입구·출구 종류를 안 보고 완성·소유자·지상·저그만 본다
        │              입구에 닿으면 출구 유닛의 지금 좌표 주변 빈 땅에 내려놓는다
        ▼ 앵커가 죽으면
 ④ 연결 끊기       ── 엔진이 짝의 연결을 안 지우므로 트리거가 매 프레임 양쪽을 0으로 만든다
```

### ① 진입자 종족 비트 — 테란·프로토스 보병을 저그로 보이게 한다
나이더스 진입은 저그 유닛만 받는다. 통과시킬 종류의 [Units.dat - Group Flags](reference.md#eud-6637a0)에서 테란(`0x02`)·프로토스(`0x04`) 비트를 끄고 저그(`0x01`) 비트를 켠다.

```eps
const UNITS_GROUP_FLAGS = 0x6637A0; // 전역 Units.dat Group Flags 표 (종류마다 1바이트)

function enablePortalUser(uid) {
    const addr = UNITS_GROUP_FLAGS + uid;
    const orig = bread(addr);
    bwrite(addr, (orig & 0xF9) | 0x01); // 테란·프로토스 끄고 저그 켜기
    return orig;                        // 되돌릴 원래 값
}
```

### ② 앵커 잇기 — 나이더스 커널 칸을 빌려 출구를 적는다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

나이더스 커널은 짝 출구의 주소를 [Resource - Resource Count](reference.md#cunit-d0) 자리에 둔다. EUD에서 이 칸은 [Unit Type](reference.md#cunit-64)이 나이더스 커널(`134`)일 때만 유닛 주소를 실제 포인터로 바꿔 읽고 쓴다.
- 같은 트리거 안에서 입구의 종류를 `134`로 바꾸고, 그 칸에 출구 유닛 주소를 쓰고, 바로 원래 종류로 되돌린다. 일반 건물이나 비행 유닛도 포털 앵커가 된다.
- 다시 읽어 `0`이면 연결에 실패한 것이다. 양방향으로 이을 때는 한쪽이 실패하면 먼저 이은 쪽을 끊는다.
- 시연은 게이트웨이(`160`)를 입구, 셔틀(`69`)을 출구로 썼다. 배럭(`111`), 팩토리(`113`), 드랍십(`11`), 오버로드(`42`)도 안전한 앵커다.

```eps
function linkPortal(entrance, exit) {
    if (isPortalAlive(entrance) == 0 || isPortalAlive(exit) == 0) return 0;
    if (entrance == exit || isSafePortalAnchor(entrance) == 0) return 0;
    const orig = wread(entrance + 0x64);
    wwrite(entrance + 0x64, 134);       // Unit Type: 나이더스 커널로 잠깐
    dwwrite(entrance + 0xD0, exit);     // 짝 출구 주소 쓰기
    const wrote = dwread(entrance + 0xD0);
    wwrite(entrance + 0x64, orig);      // 같은 트리거 안에서 되돌리기
    if (wrote == 0) return 0;
    return 1;
}
```

### ③ 나이더스 진입 — 출구의 지금 자리로 내보낸다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Enter (Nydus Canal)](reference.md#dat-orders-47)은 입구와 출구가 정말 나이더스 커널인지 보지 않는다. 보는 것은 네 가지다.
- 두 앵커 모두 완성 상태([Status Flags](reference.md#cunit-dc)의 `0x01`)인지.
- 진입자와 입구의 [Player ID](reference.md#cunit-4c)가 같은지. 출구의 소유자는 보지 않는다.
- 진입자가 날지 않는지([Status Flags](reference.md#cunit-dc)의 `0x04`가 `0`).
- 진입자 종류의 [Units.dat - Group Flags](reference.md#eud-6637a0)에 저그 비트 `0x01`이 있는지.

진입자가 입구에 닿아 [Main Order State](reference.md#cunit-4e) `2`에 들어가면, 입구의 연결 칸에서 출구를 읽고 그 유닛의 지금 좌표를 본다. 진입자를 잠깐 숨긴 뒤 출구 주변의 걸을 수 있는 빈 땅을 찾아 내려놓고 다시 보이게 하며, 양쪽에서 나이더스 효과음이 난다. 셔틀이 움직여도 진입하는 순간의 자리 아래로 나온다.

오더를 걸 때는 [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)에 입구 좌표를, [Order Target Unit](reference.md#cunit-5c)에 입구를 넣는다. [Main Order State](reference.md#cunit-4e)와 [Main Order Timer](reference.md#cunit-54)는 `0`으로 초기화한다. 이 오더는 [Order Queue Timer](reference.md#cunit-85)가 `0`이 될 때 처리되고 처리 뒤 `8`로 다시 맞춰지므로, 이 칸도 `0`으로 써야 9프레임 주기를 기다리지 않고 다음 프레임에 바로 판정한다.

```eps
function enterPortal(u, entrance) {
    if (isPortalAlive(u) == 0 || isPortalAlive(entrance) == 0) return 0;
    wwrite(u + 0x58, wread(entrance + 0x28)); // Order Target X
    wwrite(u + 0x5A, wread(entrance + 0x2A)); // Order Target Y
    dwwrite(u + 0x5C, entrance);              // Order Target Unit
    bwrite(u + 0x4E, 0);                      // Main Order State
    bwrite(u + 0x54, 0);                      // Main Order Timer
    bwrite(u + 0x85, 0);                      // Order Queue Timer: 바로 판정
    bwrite(u + 0x4D, 47);                     // Main Order ID: Enter (Nydus Canal)
    return 1;
}
```

### ④ 연결 끊기 — 한쪽이 죽으면 양쪽을 0으로
나이더스 커널이 아닌 앵커는 죽어도 엔진이 짝 앵커의 연결 칸을 비우지 않는다. 그대로 두면 죽은 유닛을 가리키는 주소가 남는다.
- 매 프레임 도는 트리거에서 두 앵커가 살아 있는지 보고, 하나라도 죽었으면 양쪽 연결 칸을 같은 방법(종류를 잠깐 `134`로)으로 `0`으로 쓴다.
- 트리거 `RemoveUnit`으로 앵커를 없앨 때는 그 직전에 먼저 연결을 끊는다.
- 연결이 끊긴 뒤 남은 보병이 다시 진입하려 하면 오더가 크래시 없이 취소된다.

## 주의 사항
- **그룹 플래그는 모든 플레이어의 그 종류 전체에 걸린다.** 저그 비트를 켜면 보급 사용량과 완성 집계가 저그 보급 쪽으로 합산되고, 화면의 종족 문구와 SCV 수리 판정(테란 전용)도 저그 기준으로 바뀐다. 보급이 어긋나지 않게 유닛을 만들기 전에 켠다. 체력 자동 회복은 [Units.dat - Advanced Flags](reference.md#eud-664080)의 `0x80`을 따로 보므로 생기지 않는다.
- **엔진이 연결 칸을 다른 뜻으로 쓰는 유닛은 앵커로 쓰지 않는다.** 파일런(`156`)은 죽을 때 이 칸을 전력장 그림으로 보고 풀어 게임이 꺼진다. 나이더스 커널(`134`), 핵 사일로(`108`), 해처리 계열(`131`~`133`), 고스트 계열(`1`, `16`, `99`, `100`, `104`), 일꾼(`0x08`)·파워업(`0x800`)·자원(`0x2000`) 특성의 종류도 칸이 겹친다. 연결 전에 종류와 [Units.dat - Advanced Flags](reference.md#eud-664080)를 보고 거른다.
- **앵커가 죽는 프레임을 놓치지 않는다.** 매 프레임 생존 검사를 돌리고, 트리거로 지울 때는 먼저 끊는다. 끊지 않은 연결은 죽은 유닛을 가리킨다.
- **진입자는 날지 않는 지상 유닛이고 입구와 주인이 같아야 한다.** 출구 주변에 빈 땅이 없으면 진입자는 원래 자리로 돌아가고 다음 9프레임 주기에 다시 시도한다.
