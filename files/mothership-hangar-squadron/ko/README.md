# 전투기 편대를 싣는 배틀크루저 모선

## 영상 설명
아군 배틀크루저 한 기가 모선이고, 편대는 레이스 3기와 보호막이 10%대로 깎인 스카웃 2기다. 화면 글씨는 도킹 수(Docked)·출격 수(Out)와 스카웃 보호막(Scout Shd)이다.

- 움직이는 모선을 향해 전투기 5기가 날아들어 안으로 숨는다(Docked 5/5).
- 적 배틀크루저가 나타나면 모선이 편대를 내보낸다. 스카웃 보호막이 13%에서 100%로 차고, 전투기들이 적 주위를 돌며 각자 자기 무기를 쏜다.
- 전역 귀환을 걸면 5기가 모두 모선으로 돌아와 숨고, 이어서 다시 출격한다.

## 개념
```
 ① 격납고 잇기    ── 같은 틱에 종류를 캐리어·인터셉터로 바꿔 격납 칸에 연결을 쓰고 되돌린다
        │
        ▼
 ② 도킹과 출격    ── 전투기에 귀환 오더, 모선에 캐리어 공격 오더를 건다
        │             인터셉터 전용 50% 체력 검사는 건너뛰고, 출격하면 보호막이 꽉 찬다
        ▼ 9프레임마다
 ③ 선회 교전과 일제 귀환 ── 보호막을 인터셉터 최대 보호막의 1/4과 비교해 모자라면 귀환한다
        │                    이 기준을 9프레임 동안 65535로 올리면 모두 돌아온다
        ▼
 ④ 사망 정리      ── 원판 격납 정리를 타지 않으므로 같은 틱에 연결을 비운다
```

### ① 격납고 잇기 — 같은 틱 종류 바꾸기로 격납 칸을 쓴다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

캐리어와 인터셉터는 격납 칸으로 이중 연결 목록을 만든다. 이 칸들은 종류마다 뜻이 다른 공용 칸이라, [Unit Type](reference.md#cunit-64)이 캐리어(`72`)나 인터셉터(`73`)일 때만 격납 칸으로 읽고 쓰인다. 그래서 같은 틱 안에서 종류를 잠깐 바꿔 쓰고 곧바로 원래 종류로 되돌린다.
- 모선(배틀크루저, 종류 `72`로 바꾼 동안): [Vulture - Spider Mines](reference.md#cunit-c0) 자리는 격납 중 목록 머리 `0`, [Building - Addon Building Type](reference.md#cunit-c4) 자리는 출격 중 목록 머리(첫 전투기), 그 뒤 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)는 격납 수 `0`, [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9)는 출격 수 `n`이다.
- 전투기(종류 `73`으로 바꾼 동안): 같은 세 자리가 부모(모선), 다음 전투기, 이전 전투기가 되고, [Scarab/Interceptor - In Hangar](reference.md#cunit-cc)에 `1`(지금 모선 밖에 있음)을 쓴다.
- 모선의 격납 수를 읽을 때도 종류를 `72`로 잠깐 바꿨다 되돌려야 실제 값이 읽힌다.

```eps
wwrite(boss + 0x64, UID_CARRIER);       // 모선을 잠깐 캐리어로
dwwrite(boss + 0xC0, 0);                // 격납 중 머리
dwwrite(boss + 0xC4, ptrs[0]);          // 출격 중 머리
dwwrite(boss + 0xC8, count * 256);      // 격납 수 0, 출격 수 count
wwrite(boss + 0x64, bossUid);
for (var i = 0; i < count; i++) {
    // c = ptrs[i], nxt·prv = 앞뒤 전투기(없으면 0), orig = 원래 종류
    wwrite(c + 0x64, UID_INTERCEPTOR);  // 전투기를 잠깐 인터셉터로
    dwwrite(c + 0xC0, boss);            // 부모
    dwwrite(c + 0xC4, nxt);             // 다음
    dwwrite(c + 0xC8, prv);             // 이전
    dwwrite(c + 0xCC, 1);               // 모선 밖에 있음
    wwrite(c + 0x64, orig);
}
```

### ② 도킹과 출격 — 원판 캐리어 오더를 그대로 쓴다
→ 개념 카드: [현재 오더](concepts/current-order.md)

연결만 이어 두면 원판 도킹·출격·선회 교전 오더가 일반 전투기에서 그대로 돈다. 이때 인터셉터에만 거는 50% 체력 검사는 건너뛴다.
- 도킹: 전투기의 [Main Order ID](reference.md#cunit-4d)에 `69`([Return To Parent (Interceptor)](reference.md#dat-orders-69)), [Main Order State](reference.md#cunit-4e)에 `0`을 쓴다. 모선이 움직이는 중에도 따라가 안으로 들어간다.
- 출격: 모선의 [Order Target Unit](reference.md#cunit-5c)에 적을, [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 적의 [Position X](reference.md#cunit-28)·[Position Y](reference.md#cunit-2a)를 쓰고, 현재 오더를 `56`([Attack Unit (Carrier)](reference.md#dat-orders-56)), 상태와 [Main Order Timer](reference.md#cunit-54)를 `0`으로 둔다.
- 출격하는 전투기는 최대 보호막이 즉시 완충된다. 그 뒤 [Move&Attack (Interceptor)](reference.md#dat-orders-64)로 적 주위를 돌며 자기 원래 무기를 쏜다.

### ③ 선회 교전과 일제 귀환 — 전역 칸 하나가 귀환 스위치다
[Move&Attack (Interceptor)](reference.md#dat-orders-64)는 9프레임 주기([Order Queue Timer](reference.md#cunit-85))마다 전투기의 현재 보호막을 [Units.dat - Shield Amount](reference.md#eud-660e00) 전역 표 안의 인터셉터(`73`) 고정 칸(`0x660E92`) 값의 1/4과 비교해, 모자라면 귀환 오더 `69`로 바꾼다. 원판 값 `40`이면 보호막이 `10` 아래로 떨어질 때 돌아오므로, 특정 보호막 기준을 맞추려면 원하는 값의 4배를 써야 한다.
- 원판 값 그대로면 보호막이 없는 레이스는 교전하자마자 귀환한다. 맵 시작에 이 칸을 `0`으로 두면 보호막 없는 전투기도 끝까지 교전한다.
- 이 칸을 9프레임 동안 `65535`로 올렸다가 `0`으로 되돌리면, 교전 중인 편대기 전부가 다음 주기 검사에 걸려 모선으로 돌아온다. 유닛 하나하나에 쓰지 않아도 맵 전체 편대가 한꺼번에 귀환한다.

### ④ 사망 정리 — 연결을 같은 틱에 비운다
캐리어가 아닌 모선과 인터셉터가 아닌 전투기는 죽을 때 원판 격납 정리를 건너뛴다. 매 프레임 사망을 살펴([Main Order ID](reference.md#cunit-4d)가 `0`([Die](reference.md#dat-orders-0))이거나 [Sprite](reference.md#cunit-0c)가 `0`) 그 틱 안에 연결을 `0`으로 비우면, 지워진 유닛을 가리키는 포인터 때문에 튕기지 않는다.
- 모선이 죽으면 `unlinkAllOnBossDeath`가 모선의 목록 머리와 수, 전투기 전부의 연결을 비운다. 밖에 있던 전투기는 [Guard (Player)](reference.md#dat-orders-3)로 바꿔 자유롭게 날게 하고, 안에 있던 전투기는 [Die](reference.md#dat-orders-0)로 함께 정리한다.
- 전투기 하나가 죽으면 `unlinkFighter`가 그 전투기의 연결을 비우고, 이전 전투기의 다음 칸과 다음 전투기의 이전 칸을 서로 잇는다. 첫 전투기였다면 모선의 목록 머리를, 그리고 모선의 격납·출격 수를 고친다. 모두 같은 틱 종류 바꾸기로 쓴다.

## 주의 사항
- **인터셉터 최대 보호막 칸은 맵 전체가 같이 쓴다.** 맵에 일반 캐리어와 인터셉터가 함께 있으면 `0`으로 둔 기준과 `65535` 귀환 펄스가 그들에게도 똑같이 걸린다.
- **전투기 하나가 죽어도 목록을 같은 틱에 고친다.** 앞(이전 전투기의 다음 칸)과 뒤(다음 전투기의 이전 칸) 연결과 모선의 수를 같은 틱 종류 바꾸기로 갱신하지 않으면 지워진 유닛을 가리키는 연결이 남는다.
- **모선 격납 수를 읽을 때도 종류를 바꾼다.** 배틀크루저 종류 그대로 읽으면 격납 칸의 실제 값이 나오지 않는다. `72`로 잠깐 바꿨다 되돌린다.
- **귀환하는 전투기가 모선 주위를 겉돌면 회전과 판정을 당긴다.** 귀환 오더의 9프레임 느린 판정 주기나 공중 유닛 분리 때문에 일반 전투기가 모선 주위를 맴돌 수 있다. 귀환 중에는 [Flingy Turn Radius](reference.md#cunit-22)를 `127`, [Order Queue Timer](reference.md#cunit-85)를 `0`으로 유지하면 처음 지나갈 때 바로 도킹한다. 출격 전에는 원래 회전 값(예: `40`)으로 되돌린다.
