# Shift로 예약하는 시즈·버로우·마법

## 영상 설명
- 시즈 탱크 하나는 이동 뒤 Shift로 시즈 모드를 예약해 도착하자마자 시즈한다. 다른 하나는 시즈한 채 파일론을 쏘다가 Shift로 언시즈를 예약해, 파일론이 부서지자 바로 탱크 모드로 돌아오고 앞으로 옮겨 다시 시즈한다.
- 럴커 2기와 저글링 4기를 매복선으로 보내고 Shift+버로우를 누르면, 도착하는 대로 땅에 숨는다.
- 벌처는 Shift로 스파이더 마인 3개를 연달아 심고 빠져나가고, 하이 템플러는 사이오닉 스톰 2번을 쏜 뒤 뒤로 물러난다.

## 개념
```
 Shift + 명령 카드 버튼 (시즈 · 언시즈 · 버로우 · 마인 · 마법)
        │  클라이언트는 원래부터 Shift 상태를 명령 패킷에 담아 보낸다
        ▼
 ① 예약 가능 플래그 ── 0이면 기존 명령을 덮고, 1이면 대기열 끝에 쌓는다
        │
        ▼ 앞 명령이 끝나는 프레임
    엔진이 다음 예약을 꺼내 실행

 ② 강조 아이콘     ── 0xFFFF가 아니어야 예약 수가 늘고 8개 상한이 걸린다
```

### ① 예약 가능 플래그 — 받는 쪽의 잠금 한 바이트
→ 개념 카드: [현재 오더](concepts/current-order.md)

명령 카드 버튼 처리는 시즈·언시즈·버로우 같은 즉시 버튼을 누를 때도 Shift 상태를 읽어 명령 패킷의 예약 바이트에 담는다. 표적을 찍는 스파이더 마인과 마법도 땅이나 유닛을 클릭할 때 같은 방식으로 싣는다. 막혀 있는 곳은 받는 쪽이다.
- 동기 명령 처리기는 예약 바이트가 `1`이어도 그 오더의 [Orders.dat - Can Be Queued](reference.md#eud-665700)가 `0`이면 기존 명령을 바로 덮어쓴다.
- 이 값을 `1`로 바꾸면 새 오더가 표준 명령 대기열에 차례로 쌓이고, 앞 오더가 끝나는 프레임에 엔진이 다음 예약을 꺼내 실행한다. 명령은 표준 동기 패킷으로 가므로 싱글, 멀티, 리플레이에서 똑같이 돈다.
- 대상은 [Siege Mode](reference.md#dat-orders-98), [Tank Mode](reference.md#dat-orders-99), [Burrow](reference.md#dat-orders-116), [Place Spider Mine](reference.md#dat-orders-132)와 원판 마법 19종이다: [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (Defensive Matrix)](reference.md#dat-orders-141), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Plague)](reference.md#dat-orders-144), [Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Use Ability (Ensnare)](reference.md#dat-orders-146), [Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability  (Lockdown)](reference.md#dat-orders-115), [Use Ability (Hallucination)](reference.md#dat-orders-148), [Use Ability (Recall)](reference.md#dat-orders-137), [Use Ability (Restoration)](reference.md#dat-orders-180), [Use Ability (Disruption Web)](reference.md#dat-orders-181), [Use Ability (Mind Control)](reference.md#dat-orders-182), [Dark Archon Meld](reference.md#dat-orders-183), [Use Ability (Feedback)](reference.md#dat-orders-184), [Use Ability (Optical Flare)](reference.md#dat-orders-185), [Use Ability (Maelstrom)](reference.md#dat-orders-186).

### ② 강조 아이콘 — 8개 상한을 살리는 짝
대기열 등록 처리는 [Orders.dat - Highlight Button](reference.md#eud-664ec0)이 `0xFFFF`가 아닐 때만 유닛의 [Order Queue Count](reference.md#cunit-84)를 1 늘린다. 이 숫자가 8에 닿아야 더 받지 않으므로, 강조 아이콘이 비어 있으면 그 오더는 유닛당 상한 없이 쌓인다.
- 시즈(`245`), 언시즈(`246`), 버로우(`259`)는 원판부터 유효한 번호를 갖고 있어 예약 플래그만 켜면 된다.
- 스파이더 마인, 사이오닉 스톰, 이레디에이트, 스테이시스 필드, 플레이그, 다크 스웜, 인스네어, 리콜 8종은 원판 값이 `0xFFFF`다. 여기에 `230` 같은 유효 번호를 함께 써야 유닛당 8개 상한이 정상으로 걸린다.

```eps
function enableOrderShiftQueue(ord, guardIcon) {
    if (ord >= 189 || ord == 111) return 0;   // 하차 오더(111)는 뺀다
    if (originalsSaved == 0) saveOriginals();
    bwrite(ORDERS_QUEUEABLE + ord, 1);        // Can Be Queued
    if (wread(ORDERS_HIGHLIGHT + ord * 2) == 0xFFFF && guardIcon != 0xFFFF) {
        wwrite(ORDERS_HIGHLIGHT + ord * 2, guardIcon); // Highlight Button: 230
    }
    return 1;
}
```
맵 시작 때 `saveOriginals()`로 189개 오더의 두 값을 백업하고 `enableNativeShiftQueue()`를 한 번 부르면 된다. 매 프레임 트리거는 필요 없다. 되돌릴 때는 `disableNativeShiftQueue()`가 189개를 모두 원래 값으로 돌린다.

### 되는 순서와 안 되는 순서
엔진이 변신을 마칠 때 남은 예약을 지우는 곳이 있어서 방향에 따라 갈린다.
- 된다: 이동 → Shift+시즈, 시즈 표적 사격 → Shift+언시즈(표적을 부수면 바로 언시즈), 시즈 변신 막바지 → Shift+언시즈, 이동 → Shift+버로우, Shift+스파이더 마인·마법 ↔ Shift+이동·공격 모든 방향.
- 안 된다: 시즈 → Shift+이동·공격(시즈를 마칠 때 엔진이 중단 가능한 뒤 예약을 지운다), 버로우 → Shift+이동(버로우를 마칠 때 지운다), Shift+언버로우(언버로우 패킷이 Shift 바이트를 읽지 않는다), 버로우 대기([Idle (Burrowed)](reference.md#dat-orders-117)) 중 Shift 예약, 언시즈 도중 시즈 탱크 상태에서 바로 Shift+이동(언시즈가 끝나기 직전까지 움직일 수 없는 종류로 남는다).

## 주의 사항
- **두 표는 맵 전체가 같이 쓴다.** [Orders.dat - Can Be Queued](reference.md#eud-665700)와 [Orders.dat - Highlight Button](reference.md#eud-664ec0)은 모든 플레이어와 그 오더를 쓰는 모든 유닛에 걸린다. 구간이 바뀌어 원래 규칙이 필요하면 `disableNativeShiftQueue()`로 되돌린다.
- **강조 아이콘을 비워 두지 않는다.** 원판 값이 `0xFFFF`인 오더에 예약 플래그만 켜면 유닛당 8개 상한이 풀린다. 전역 명령 풀 사용량이 90%에 이르면 엔진이 더 받지 않지만, 그때는 다른 유닛의 Shift 예약까지 거절된다. 반드시 유효 아이콘 번호를 함께 쓴다.
- **하차 오더는 빼 둔다.** 오더 111([Unload Unit (Transport)](reference.md#dat-orders-111))은 벙커뿐 아니라 수송선도 이동 후 하차([Move&Unload Unit (Transport)](reference.md#dat-orders-112))할 때 쓰는 하차 오더라 이번 해금 대상에서 뺀다.
- **즉시 버튼은 명령 카드를 Shift+클릭해야 한다.** `Shift+O` 같은 키보드 단축키는 클라이언트가 무시한다. 시즈·언시즈는 7번 칸, 버로우는 9번 칸 버튼을 Shift+좌클릭한다.
