# 이동을 끊지 않는 영웅 스킬 대기열

## 영상 설명
마린 영웅의 명령 카드에 이동·정지·공격과 스킬 버튼 5개가 있다.

- `[J]`: 좌우로 걷다가 울트라리스크와 싸우는 동안 스킬을 연달아 눌러도 이동과 공격이 멈추지 않는다. 스킬마다 다른 폭발 효과가 터진다.
- `[K]`: 쿨다운 중에 스킬을 누르면 화면 글씨의 대기열(Queue)이 5/5까지 차고, 쿨다운이 끝나자 누른 순서대로 이어서 터진다.

## 개념
```
 ① 스킬 버튼      ── 영웅 명령 카드에 원판 생산 버튼을 채널 번호로 단다
        │ 누르면 동기 명령 {0x1F, 채널}
        ▼
 ② 생산 명령      ── 건물 검사 없이 채널 0~105를 받아 영웅의 5칸 생산 대기열에 넣는다
        │ 보조 오더만 생산으로 바꾸고 메인 오더는 그대로 둔다
        ▼
 ③ 채널 칸 준비   ── 비용·사용 가능 표·요구 조건을 채널마다 맞춘다
 ④ 생산 틱 무동작 ── 저그 비트를 켠 영웅은 대기열이 비어도 그림이 깨지지 않는다
        │
        ▼
 ⑤ 선입력 꺼내기  ── 쿨다운이 끝나면 맨 앞 채널을 꺼내 스킬을 쓴다, 5칸이 차면 버튼이 숨는다
```

### ① 스킬 버튼 — 원판 생산 버튼을 영웅에게
→ 개념 카드: [명령 카드](concepts/button-set.md)
버튼 하나는 20바이트로, 위치·아이콘·조건 함수·액션 함수·두 변수·설명 문자열이 들어 있다. 스킬 버튼에는 원판 생산 건물의 유닛 생산 버튼이 쓰는 조건·액션 함수를 그대로 넣고, 두 변수(조건용·액션용)에 모두 채널 번호를 쓴다.
- 그 버튼 배열을 [s_button Offset](reference.md#eud-5187e8)의 영웅 종류 줄(12바이트: 버튼 수, 배열 주소, `0xFFFF`)에 건다.
- 설치 직후와 5칸 만석이 풀린 직후 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 명령 카드를 바로 다시 그린다.
- 이동·정지·공격 같은 기본 버튼은 원판 조건·액션 함수로 같은 배열에 함께 둔다.

### ② 생산 명령 — 106채널을 5칸 대기열로
→ 개념 카드: [생산 대기열](concepts/build-queue.md)
생산 버튼의 액션은 건물·자원 검사 없이 3바이트 동기 명령 `{0x1F, 채널(2바이트)}`를 명령 큐에 넣는다. 이 명령의 처리기는 단일 선택인지와 유닛 요구 조건만 보고, 건물인지는 보지 않으며, 채널 값을 `0`부터 `105`까지 받는다.
- 처리기가 부르는 적재 함수는 [Build Queue Slot](reference.md#cunit-a4)부터 다섯 칸([Build Queue 1](reference.md#cunit-98)~[Build Queue 5](reference.md#cunit-a0))을 돌며 첫 빈 칸(`0xE4`)에 채널 번호를 쓴다.
- 이어서 [Secondary Order ID](reference.md#cunit-a6)만 `38`([Train (Normal)](reference.md#dat-orders-38))로 바꾼다. [Main Order ID](reference.md#cunit-4d), 이동 목표, 무기 쿨다운은 건드리지 않으므로 걷거나 쏘던 일이 그대로 이어진다.
- 동기 명령이라 모든 플레이어에게 같은 채널이 같은 순서로 들어간다.

### ③ 채널 칸 준비 — 비용·사용 가능 표·요구 조건
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)
채널 번호는 곧 유닛 종류 번호라서, 그 종류의 생산 자료가 검사에 쓰인다.
- 비용: [Units.dat - Mineral Cost](reference.md#eud-663888)·[Units.dat - Gas Cost](reference.md#eud-65fd00)를 `0`으로 두면 공짜다. 양수면 엔진이 직접 검사하고 깎는다. [Units.dat - Supply Used](reference.md#eud-663ce8)를 `0`으로 두면 보급 검사도 건너뛴다.
- 사용 가능: 플레이어마다 228칸인 전역 [Player Units available](reference.md#game-18c) 표에서 그 플레이어·채널 칸을 `1`로 둔다. 기본으로 꺼진 영웅·특수 번호(`100`, `105` 등)는 이것이 없으면 통과하지 못한다.
- 요구 조건: [Unit Reqs data](reference.md#eud-514178)의 워드 색인 `0x220` 자리에 `0xFFFF` 종단자 하나만 두고, 채널의 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)을 `0x220`으로 이으면 조건이 비어 언제나 통과한다.

```eps
function configureChannel(p, ch, minCost, gasCost, supply) {
    wwrite(0x663888 + ch * 2, minCost);   // Units.dat - Mineral Cost
    wwrite(0x65FD00 + ch * 2, gasCost);   // Units.dat - Gas Cost
    bwrite(0x663CE8 + ch, supply);        // Units.dat - Supply Used
    bwrite(0x57F27C + p * 228 + ch, 1);   // 전역 Player Units available 표
    wwrite(0x660A70 + ch * 2, 0x220);     // 빈 요구 조건 종단자로 연결
}
```

### ④ 생산 틱 무동작 — 저그 비트 하나로 그림 깨짐을 막는다
보조 오더 [Train (Normal)](reference.md#dat-orders-38)의 생산은 땅에 앉은 건물과 캐리어·리버·알에서만 시작된다. 영웅의 대기열에 번호를 넣어도 유닛이 소환되지 않고 자원·보급도 깎이지 않으며 [Unit beingBuilt](reference.md#cunit-ec)는 `0`으로 남는다.
- 영웅 종류의 [Units.dat - Group Flags](reference.md#eud-6637a0) 비트 0(저그)을 켜면 대기열이 빌 때 나오는 애니메이션 20이 막힌다.
- 이 비트 없이 대기열이 비면 질럿 같은 유닛은 그림이 깨지고 바위가 생긴다.
- 비건물 전투 상태창은 생산 대기열을 읽지 않으므로 하단 진행바가 깜빡이지 않는다.

```eps
function enableNoOpTrain(heroType) {
    if (heroType >= 228 || heroType == 130) return 0;  // 감염된 커맨드 센터는 제외
    bwrite(0x6637A0 + heroType, bread(0x6637A0 + heroType) | 0x01); // Group Flags 저그 비트
    return 1;
}
```

### ⑤ 선입력 꺼내기 — 쿨다운 동안 5개까지 쌓인다
대기열을 비우지 않고 두면 엔진이 최대 5번의 입력을 순서대로 쌓아 둔다. 트리거는 쿨다운이 `0`일 때만 맨 앞 칸을 꺼내 그 채널의 스킬을 실행한다.
- 꺼낼 때는 나머지 칸을 한 칸씩 앞으로 당기고, 마지막 칸을 `0xE4`로, [Build Queue Slot](reference.md#cunit-a4)을 `0`으로 둔다.
- 대기열이 비면 [Secondary Order ID](reference.md#cunit-a6)를 `23`([Nothing 2 (Normal)](reference.md#dat-orders-23))으로 돌린다.
- 생산 버튼의 조건 함수는 다섯 번째 칸이 비었는지도 본다. 5칸이 꽉 차면 스킬 버튼이 저절로 숨어 여섯 번째 입력이 사라지지 않고, 앞 칸을 꺼낸 직후 명령 카드를 다시 그리면 바로 돌아온다.

```eps
function popFrontChannel(u, idleSecOrder) {
    const ch = wread(u + 0x98);                 // 맨 앞 칸
    if (ch == 0xE4) return 0xE4;
    const wasFull = wread(u + 0xA0) != 0xE4;
    wwrite(u + 0x98, wread(u + 0x9A)); wwrite(u + 0x9A, wread(u + 0x9C));
    wwrite(u + 0x9C, wread(u + 0x9E)); wwrite(u + 0x9E, wread(u + 0xA0));
    wwrite(u + 0xA0, 0xE4); bwrite(u + 0xA4, 0);
    if (wread(u + 0x98) == 0xE4 && bread(u + 0xA6) == 38) bwrite(u + 0xA6, idleSecOrder);
    if (wasFull) SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF); // 숨었던 버튼 다시 표시
    return ch;
}
```

## 주의 사항
- **쓰는 표는 모두 전역이다.** 저그 비트, 채널 번호의 비용·보급·요구 조건 색인, [Unit Reqs data](reference.md#eud-514178), [s_button Offset](reference.md#eud-5187e8), 버튼 배열은 모든 플레이어가 함께 쓴다. 그 영웅 종류 전체와, 같은 채널 번호를 생산하는 일반 생산 건물에도 같이 걸린다.
- **저그 비트를 켠 영웅은 저그로 세어진다.** 사망·보급 종족 집계와 일부 툴팁 아이콘이 저그로 분류된다. 저그 체력 자동 재생은 다른 플래그를 보므로 체력이 차오르지는 않는다. 감염된 커맨드 센터(`130`)는 저그 비트와 상관없이 실제 생산으로 들어가므로 쓰지 않는다.
- **요구 조건 색인의 `0xFFFF`를 정리한다.** 요구 조건 검사기는 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)에 `0xFFFF`가 남아 있으면 요구 조건 표를 처음부터 다시 읽어 덮어쓴다. 일반 생산 건물도 쓰는 맵이면 첫 초기화 뒤에 채널 칸을 맞추거나, 남은 `0xFFFF`를 미리 `0`으로 정리한다.
- **보조 오더를 쓰는 영웅은 돌아갈 오더를 바꾼다.** 은폐([Cloak](reference.md#dat-orders-109)) 같은 보조 오더를 쓰던 영웅은 대기열이 비었을 때 `23` 대신 원래 보조 오더 번호로 돌린다.
- **양수 비용은 따로 시험한다.** 광물·가스를 양수로 두면 엔진이 직접 차감하지만, 이것과 여러 쪽 버튼 전환을 함께 쓰는 조합은 시연에서 다루지 않았다.
