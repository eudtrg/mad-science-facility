# 명령 카드 버튼으로 변신하는 보병

## 영상 설명
화면 위 글씨는 지금 종류, 변신 횟수, 광물이다. `[J]`는 상태 효과 걸기, `[K]`는 광물 채우기, `[L]`은 처음으로 되돌리기다.

- 마린을 고른 채 명령 카드 7번을 누르면 파이어뱃으로, 다시 고르지 않고 8번을 누르면 고스트로, 7번을 누르면 마린으로 그때그때 1틱 만에 바뀐다.
- 변신할 때마다 광물이 25씩 줄어든다(1000 → 975 → 950 → 925).
- `[J]`로 상태 효과를 걸어 둔 채 변신해도 선택이 풀리지 않고, 효과 타이머도 끊기지 않고 이어서 줄어든다.

## 개념
```
 준비 (프레임 2 이후 한 번)
   요구 조건 표: 마린·고스트·파이어뱃 조건 낱말을 0xFF0C(붙은 애드온 없음)로 제자리 교체
   명령 카드: 7·8번에 원판 훈련 버튼 · 세 종류에 저그 표시 · 건설 이미지 0 · 건설 시간 0
        │
        ▼ 플레이어가 7·8번 클릭
 ① 원판 훈련 처리 ── 자원·보급 검사 → 대기열에 목표 종류 기록 → 광물·가스 차감
        │               비건물이라 훈련 보조 오더가 아무것도 안 해서 대기열 값이 남는다
        ▼ 트리거가 대기열을 본다
 ② 변신 오더 끝 단계 주입 ── Unit Morph 단계 2 + 완료 신호 ──▶ 다음 틱 목표 종류로 교체
        │                       같은 유닛 개체: 선택 · 부대지정 · 포인터 유지
        ▼
 ③ 완성 유닛 수 보정 ── 건너뛴 시작 단계 몫으로 1 빼기
```

### ① 요구 조건 표 제자리 고치기 — 비건물도 훈련 조건을 통과한다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)

마린·고스트·파이어뱃의 원판 요구 조건에는 배럭이어야 한다는 조건(`0xFF02`, `0x006F`)과 내려앉아 있음 검사(`0xFF05`) 같은 건물 쪽 검사가 들어 있다. 보병이 이 버튼을 누르면 여기서 막힌다.
- [Unit Reqs data](reference.md#eud-514178) 안의 마린 칸(4낱말), 고스트 칸(6낱말), 파이어뱃 칸(5낱말)의 조건 낱말을 모두 `0xFF0C`(붙은 애드온 없음)로 바꿔 쓴다. 이 조건은 애드온 자리가 `0`인지만 보므로 마린·파이어뱃·고스트는 통과하고, 자원·보급·가용성 검사는 그대로 살아 있다. 마인이 남은 벌처, 안에 유닛이 있는 캐리어·리버, 모선이 있는 인터셉터, 물건을 든 일꾼처럼 이 자리를 다른 뜻으로 쓰는 비건물은 그동안 버튼이 사라진다.
- 각 칸의 길이와 `0xFFFF` 구분자는 건드리지 않는다. 엔진은 요구 조건을 처음 조회할 때 이 표를 읽어 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) 색인을 채우므로, 낱말만 바꾸면 색인이 어긋나지 않는다.
- 이 기법의 초기화 함수는 프레임 2 이상에서만 돌도록 막아 두었다.

```eps
function unlockMorphUnitReqs() {
    dwwrite(0x51417C + 0, 0xFF0CFF0C);
    dwwrite(0x51417C + 4, 0xFF0CFF0C); // Marine(0): 4낱말
    dwwrite(0x514188 + 0, 0xFF0CFF0C);
    dwwrite(0x514188 + 4, 0xFF0CFF0C);
    dwwrite(0x514188 + 8, 0xFF0CFF0C); // Ghost(1): 6낱말
    wwrite(0x51420E + 0, 0xFF0C);
    dwwrite(0x51420E + 2, 0xFF0CFF0C);
    dwwrite(0x51420E + 6, 0xFF0CFF0C); // Firebat(32): 5낱말
    return 3;
}
```

### ② 7·8번 버튼 — 원판 훈련 버튼을 보병 카드에 단다
→ 개념 카드: [명령 카드](concepts/button-set.md)

세 종류마다 7버튼짜리 카드를 만든다. 1~5번은 이동·정지·공격·순찰·홀드이고, 7·8번은 배럭의 유닛 훈련 버튼과 같은 조건(요구 조건 표 검사)과 동작(훈련)을 쓴다.
- 마린은 7번 파이어뱃·8번 고스트, 파이어뱃은 7번 마린·8번 고스트, 고스트는 7번 마린·8번 파이어뱃이다.
- 원판 버튼 배열을 건드리지 않도록 세 카드를 이미지 개체 표 영역(`0x52F568`, [prev](reference.md#cimage-00))에 256바이트 간격으로 두고, [s_button Offset](reference.md#eud-5187e8)의 마린·파이어뱃·고스트 줄에 버튼 수 `7`과 그 주소를 잇는다.
- [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 카드를 바로 다시 그린다.

### ③ 훈련 대기열을 변신 오더로 넘기기 — 1틱 만에 종류가 바뀐다
→ 개념 카드: [생산 대기열](concepts/build-queue.md), [현재 오더](concepts/current-order.md)

7·8번을 누르면 원판 훈련 처리기가 자원과 보급을 검사하고, 대상 유닛의 [Build Queue 1](reference.md#cunit-98)부터의 대기열([Build Queue Slot](reference.md#cunit-a4)이 가리키는 칸)에 목표 종류를 기록한 뒤 광물과 가스를 차감한다. 그리고 [Secondary Order ID](reference.md#cunit-a6)를 [Train (Normal)](reference.md#dat-orders-38)로 바꾼다. 비건물 유닛에게 이 보조 오더는 아무 일도 하지 않으므로 대기열 값이 그대로 남는다. 클릭이 원판 명령 패킷으로 들어오므로 멀티플레이에서도 모든 플레이어에게 똑같이 들어온다.

트리거는 매 틱 그 칸을 보고, 비어 있지 않고(`228`이 아님) 지금 종류와 다르면 변신 오더를 끝 단계로 건다.
- [Secondary Order ID](reference.md#cunit-a6)를 [Nothing 2 (Normal)](reference.md#dat-orders-23)로 비우고, [Main Order State](reference.md#cunit-4e) `2`, [Order Signal](reference.md#cunit-4f)에 완료 신호 `4`를 켠 뒤 [Main Order ID](reference.md#cunit-4d)를 [Unit Morph](reference.md#dat-orders-42)로 쓴다.
- 세 종류에는 미리 [Units.dat - Group Flags](reference.md#eud-6637a0)의 저그 비트(비트 0)를 켜고, [Units.dat - Construction Animation](reference.md#eud-6610b0)과 [Units.dat - Build Time](reference.md#eud-660428)을 `0`으로 둔다. Construction Animation이 `0`이라 다음 틱에 알 단계 없이 바로 목표 종류로 바뀌고, 저그 비트는 대기열이 빌 때 없는 애니메이션이 불리는 것을 막는다.
- 변신 비용은 [Units.dat - Mineral Cost](reference.md#eud-663888) `25`, [Units.dat - Gas Cost](reference.md#eud-65fd00) `0`, [Units.dat - Supply Used](reference.md#eud-663ce8) `2`로 두었다. 버튼 툴팁에도 이 값이 뜬다.
- 같은 유닛 개체가 그대로 바뀌므로 선택, 부대지정, 유닛 포인터가 유지된다. 상태 타이머 칸도 지워지지 않아 인스네어 같은 효과가 변신 뒤에도 이어진다.

```eps
function pollMorphQueue(u) {
    const slot = bread(u + 0xA4);
    if (slot >= 5) return 0;
    const qAddr = u + 0x98 + slot * 2;
    const targetUid = wread(qAddr);
    if (targetUid == 228 || targetUid == wread(u + 0x64)) {
        if (targetUid != 228) wwrite(qAddr, 228);
        return 0;
    }
    if (canSafeMultiMorph(u, targetUid) == 0) { wwrite(qAddr, 228); return 0; }
    bwrite(u + 0xA6, 23);                   // 훈련 보조 오더 비우기
    bwrite(u + 0x4E, 2);                    // Unit Morph 끝 단계
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);  // 완료 신호
    bwrite(u + 0x4D, 42);                   // Unit Morph
    return 1;
}
```

### ④ 완성 유닛 수 보정 — 건너뛴 시작 단계 몫을 뺀다
[Unit Morph](reference.md#dat-orders-42)를 단계 0 없이 바로 단계 2로 끝내면, 끝날 때의 [Completed Unit Counts Table](reference.md#game-5cf4) 더하기 1만 돌고 시작할 때의 빼기 1은 빠진다. [All Unit Counts Table](reference.md#game-3234)과 보급([Terran Supply Used](reference.md#game-3114), [Zerg Control Used](reference.md#game-3084))은 원래대로 맞는다.
- 그래서 종류가 바뀐 것을 본 직후(지금 종류 ≠ 지난 종류) 바뀐 종류·소유자의 완성 유닛 수에서 1을 빼면 모든 집계가 맞는다.

```eps
function compensateMorphCompletedCount(u) {
    const uid = wread(u + 0x64);
    const owner = bread(u + 0x4C);
    const addr = 0x584DE4 + (uid * 12 + owner) * 4;
    const cur = dwread(addr);
    if (cur > 1) { dwwrite(addr, cur - 1); return 1; }
    return 0;
}
```

## 주의 사항
- **초기화는 프레임 2 이후에 한 번 한다.** `initMultiMorphTree()`는 `frame >= 2`일 때만 돈다. 영웅을 만든 직후 [Build Queue 1](reference.md#cunit-98)을 `228`로 비우고, 초기화가 끝난 뒤에만 대기열 감시를 돌려야 대기열에 남은 값으로 혼자 변신하지 않는다.
- **변신 대상은 0~105번의 비건물·포탑 없는 유닛만 쓴다.** 106번 이상은 준비 음향 표 범위를 넘고, 포탑이 있는 유닛([Units.dat - Subunit 1](reference.md#eud-6607c0)이 `228`이 아니거나 [Sub Unit](reference.md#cunit-70)이 `0`이 아님)은 포탑 포인터가 어긋나 튕길 수 있다. 건물·보조 유닛([Units.dat - Advanced Flags](reference.md#eud-664080) `0x11`), 죽는 중, 업그레이드 중, 미완성·잠복·탑승·비활성 상태도 함께 거른다.
- **바꾼 값은 맵 전체가 같이 쓴다.** 세 종류의 요구 조건, 비용, 건설 이미지·시간, 저그 표시는 모든 플레이어와 그 종류 전체에 걸린다.
- **저그 표시를 켠 종류는 저그 보급 조건과 엮일 수 있다.** 그 플레이어의 보급 여유를 두거나 [Units.dat - Supply Used](reference.md#eud-663ce8)를 `0`으로 둔다.
- **디펜시브 매트릭스 칸을 헷갈리지 않는다.** 매트릭스 체력은 [Matrix Damage Absorption](reference.md#cunit-112)(2바이트), 타이머는 [Matrix Timer](reference.md#cunit-114)(1바이트), 스팀팩은 [Stim Timer](reference.md#cunit-115)다. [Pathing Collision Interval](reference.md#cunit-104)는 길찾기 충돌 간격 칸이다.
