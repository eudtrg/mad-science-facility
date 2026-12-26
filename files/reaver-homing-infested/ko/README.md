# 리버가 쏘는 유도 인페스티드 테란

## 영상 설명
빈 리버 한 기와 적 마린 분대들이 있다. 화면 글씨는 격납고 수, 발사 수, 폭발 수, 남은 적 마린 수다.

- 리버 격납고에 인페스티드 테란이 차고, 적이 사거리에 들어오자 리버가 하나씩 쏜다. 인페스티드 테란이 마린 분대를 쫓아가 터지며 분대를 한 번에 쓸어 낸다.
- `[J]`는 같은 리버에 두 발을 다시 채우고 위아래에 마린 분대 둘을 세운다. 두 발이 연달아 나가 두 분대를 잡는다.
- `[K]`는 같은 리버에 한 발을 다시 채우고 가운데에 분대를 세운다. 다 쓴 리버도 다시 장전돼 쏜다.

## 개념
```
 ① 격납 훈련    ── 빈 리버 생산 대기열 = 인페스티드 테란(50) · 보조 오더 Training (Subunit)
        │          모함이 캐리어·리버 계열인지만 보고 종류는 가리지 않는다 · 보급 0이면 공짜
        ▼ 적이 사거리에
 ② 유도 비행    ── 리버가 스캐럽처럼 꺼내 Move&Attack (Scarab)으로 쏜다
        │          표적 10픽셀 앞에서 애니메이션 13 → 500 스플래시 자폭, 단계 6
        ▼ 같은 프레임 트리거
 ③ 종류 바꾸기  ── Unit Type = 85(스캐럽) → 다음 프레임 사망 처리가 리버의 출격 칸을 비운다
        │
        ▼ 대기열을 다 쓰면
 ④ 재장전       ── Secondary Order State 4를 0으로 되돌리고 대기열을 다시 채운다
```

### ① 격납 훈련 — 리버 대기열에 인페스티드 테란을 넣는다
→ 개념 카드: [생산 대기열](concepts/build-queue.md)

보조 오더 [Training (Subunit)](reference.md#dat-orders-63)은 모함이 캐리어·리버 계열(`72`, `81`, `82`, `83`)인지만 보고, [Build Queue 1](reference.md#cunit-98)부터 적힌 유닛 종류는 가리지 않고 격납고에 만든다. 자원은 빼지 않고 보급만 검사한다.
- [Units.dat - Supply Used](reference.md#eud-663ce8) [50]을 `0`으로 두면 프로토스 리버도 종족 보급과 상관없이 인페스티드 테란을 훈련한다. [Units.dat - Build Time](reference.md#eud-660428) [50]은 원판 `600`에서 `20`처럼 짧게 줄인다.
- 리버가 지금 훈련 중이 아닐 때([Unit beingBuilt](reference.md#cunit-ec) `0`) 대기열 다섯 칸([Build Queue 1](reference.md#cunit-98)~[Build Queue 5](reference.md#cunit-a0)) 중 앞 `count`칸에 `50`, 나머지에 `228`(빈칸)을 쓰고, [Build Queue Slot](reference.md#cunit-a4)을 `0`으로 둔 뒤 [Secondary Order ID](reference.md#cunit-a6)에 `63`을 쓴다.
- 훈련된 유닛의 부모 링크는 엔진이 직접 적으므로, 겹쳐 쓰는 칸을 트리거가 건드릴 필요가 없다. 격납 수는 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)로 볼 수 있다.

```eps
// 빈 리버 대기열에 인페스티드 테란 count기(1~5)를 채우고 훈련을 건다
if (dwread(reaver + 0xEC) != 0) return 0;   // Unit beingBuilt: 훈련 중이면 건너뜀
for (var i = 0; i < 5; i++) {
    if (i < count) wwrite(reaver + 0x98 + i * 2, 50);  // Build Queue: 인페스티드 테란
    else           wwrite(reaver + 0x98 + i * 2, 228); // 빈칸
}
bwrite(reaver + 0xA4, 0);   // Build Queue Slot
bwrite(reaver + 0xA6, 63);  // Secondary Order ID: Training (Subunit)
```

### ② 유도 비행 — 스캐럽 오더로 쫓아가 자폭한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

리버의 발사는 출격 중인 자식이 없을 때만 격납고에서 하나를 꺼내 [Move&Attack (Scarab)](reference.md#dat-orders-65)과 표적을 넘긴다.
- 이 오더는 수명 90프레임과 7프레임 충돌 무시를 걸고 표적을 쫓는다. 자기 지상 무기의 안쪽 스플래시 반경 절반(인페스티드 테란 무기 54는 안쪽 20 → 10픽셀) 안에 들어오면 공격 애니메이션 13을 부른다.
- 인페스티드 테란의 원판 스크립트에서 애니메이션 13은 기다림 없이 500 스플래시 공격, 폭발 이펙트, 오더 끝 신호를 한 번에 내고 오더 단계를 `6`으로 바꾼다. 원래 있는 애니메이션이고 자식 덧그림이 없어 고인돌이 생기지 않는다.
- 쏘아진 직후 [Status Flags](reference.md#cunit-dc)에 `0x04000000`(무적)을 켠다. 원판 스캐럽처럼 날아가는 도중에 맞아 죽지 않게 하는 것이다. 자폭과 수명 만료 제거는 무적과 상관없이 정상으로 끝난다.

### ③ 종류 바꾸기 — 죽기 직전 스캐럽으로 바꿔 출격 칸을 비운다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

엔진 사망 처리는 죽는 유닛의 종류가 `73`(인터셉터)이나 `85`(스캐럽)일 때만 부모 리버의 출격 중 자식 칸과 [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9)를 정리한다. 인페스티드 테란 그대로 죽으면 이 칸이 영영 차 있어 다음 발이 나가지 않는다.
- 한 프레임은 유닛 처리 → 탄환 → 트리거 순이다. Move&Attack (Scarab)이 종류 `50`으로 자폭을 마치고 단계 `6`으로 넘어간 그 프레임의 트리거에서 [Unit Type](reference.md#cunit-64)을 `85`로 바꾼다. 다음 프레임 사망 때 엔진이 스캐럽으로 보고 리버의 출격 칸을 비운다.
- 표적에 닿지 못하고 수명이 다하는 경우도 [Remove Timer](reference.md#cunit-110)가 2 이하일 때 똑같이 바꿔 막힘을 막는다.

```eps
// 매 프레임, 쏘아진 인페스티드 테란 u마다
if (wread(u + 0x64) != 50 || bread(u + 0x4D) != 65) return 0;
dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x04000000); // 날아가는 동안 무적
const st = bread(u + 0x4E);
const life = wread(u + 0x110);                    // Remove Timer
if (st == 6 || (st >= 2 && life > 0 && life <= 2))
    wwrite(u + 0x64, 85);                         // 죽기 직전 스캐럽으로
```

### ④ 재장전 — 다 쓴 리버를 다시 돌린다
대기열이 비면 리버의 [Secondary Order State](reference.md#cunit-e2)가 `4`로 올라가, 보조 오더가 더는 대기열을 읽지 않는다.
- 다시 채울 때는 Unit beingBuilt가 `0`인지 보고 [Resource Type](reference.md#cunit-e0)에 4바이트 `0`을 써서 그 안에 든 Secondary Order State까지 0으로 만든다.
- 이 4바이트 쓰기가 바로 뒤의 [Visibility Status](reference.md#cunit-e4)까지 덮는 일이 있다. 쓰기 직전에 Visibility Status를 읽어 두었다가 바로 되돌린다.
- SC:R에서는 `+0xE2`/`+0xE3`을 EUD로 직접 읽으면 `+0xE6`/`+0xE7` 값이 나오고 쓰면 `+0xE4`의 4바이트까지 함께 덮으므로 직접 건드리지 않는다.

## 주의 사항
- **바꾼 두 DAT 칸은 모든 인페스티드 테란에 먹는다.** Supply Used [50]과 Build Time [50]은 맵의 모든 플레이어와 모든 인페스티드 테란에 적용된다. 인페스티드 테란을 일반 병력으로도 쓰는 맵이면 장전할 때만 바꾸고 그 밖에는 원판 값(Supply Used `2`, Build Time `600`)으로 되돌린다.
- **날아가는 도중 죽으면 리버가 막힌다.** 적 사격으로 탄환 단계에서 죽으면 트리거가 종류를 바꾸기 전에 사망 처리가 끝나 리버의 출격 칸이 영구히 찬다. 쏘아진 직후 무적을 꼭 켠다.
- **자폭은 데스 수에 잡히지 않고 유닛 수가 어긋난다.** 이 자폭은 사망만 지시하고 데스 집계를 거치지 않으므로 스캐럽 데스가 늘지 않는다. 발사 수나 폭발 수가 필요하면 트리거로 따로 센다. 보급은 0이라 남는 보급은 없다. 한 발마다 인페스티드 테란 수와 병력 수가 1씩 남으므로, `Command` 조건이나 병력 수를 쓰는 맵은 쏠 때마다 1씩 빼 준다.
- **리버 본체가 죽어도 남는 참조는 없다.** 격납·훈련·비행 중에 리버가 부서지면 엔진 정리가 자식과 훈련 중인 유닛을 알아서 떼고 지운다.
- **쏘아진 유닛은 매 프레임 살핀다.** 단계 `6`이 된 프레임을 놓치면 안 되므로 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)와 함께 쓴다.
