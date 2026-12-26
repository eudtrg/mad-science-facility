# 떼어 내거나 터뜨리는 주문 덧그림

## 영상 설명
왼쪽(대조)과 오른쪽에 마린·질럿·드라군이 3기씩 있고, 모두 디펜시브 매트릭스·락다운·인스네어 덧그림 3겹을 달고 있다. 오른쪽 3기는 천천히 순찰한다.

- `[J]`: 오른쪽 3기의 디펜시브 매트릭스만 사라진다. 체력은 그대로다.
- `[K]`: 오른쪽 3기의 락다운 덧그림이 각각 프로토스 플라즈마·테란 화염·소형 폭발로 터진다. 유닛은 멀쩡히 살아 있다.
- `[L]`: 인스네어까지 벗겨져 오른쪽이 깨끗해지고, 다시 누르면 3겹을 다시 붙인다. 왼쪽은 내내 3겹 그대로다.

## 개념
```
 ① 덧그림 붙이기   ── 1프레임 감염 경로로 주문 이미지를 붙인다
        │             폭파용은 그 1틱 동안 그 이미지의 iscript를 폭발 스크립트로 장전한다
        ▼ 원하는 순간
 ② 1프레임 만료    ── 주문 주기 카운터 7 + 그 주문 타이머 1 → 다음 프레임에 만료 처리가 돈다
        │
        ├─ ③ 떼기 3종   ── 매트릭스·인스네어·애시드: 해당 이미지 대역의 첫 덧그림을 바로 뺀다
        └─ ④ 폭파 2종   ── 락다운·마엘스트롬: 해당 덧그림을 Death 애니메이션으로 넘긴다
```

### ① 덧그림 붙이기 — 감염 경로로 붙이고 폭발을 장전한다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md), [현재 오더](concepts/current-order.md)

살아 있는 기동 유닛에 원판 이미지를 1프레임 만에 덧붙이는 감염 오더 경로를 쓴다.
- [Units.dat - Infestation Unit](reference.md#eud-664980)의 커맨드 센터 칸에 대상의 원래 종류를, 원래 종류의 [Units.dat - Construction Animation](reference.md#eud-6610b0)에 붙일 이미지를, 그 이미지의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 둔다.
- 대상의 [Unit Type](reference.md#cunit-64)을 `106`(커맨드 센터)으로, [HP](reference.md#cunit-08)를 커맨드 센터 [Units.dat - Max HP](reference.md#eud-662350)의 절반 밑으로 잠깐 내리고, [Status Flags](reference.md#cunit-dc)에 환영 비트를 켠다. [Order Target Unit](reference.md#cunit-5c)은 자기 자신, [Main Order State](reference.md#cunit-4e) `2`, [Remaining Build Time](reference.md#cunit-ac) `0`, [Order Queue Timer](reference.md#cunit-85) `0`을 두고 [Main Order ID](reference.md#cunit-4d)에 `15`([Building Is Being Infested](reference.md#dat-orders-15))를 쓴다. 다음 프레임 맨 앞에서 표와 체력, 환영 비트를 되돌린다.
- 떼기용은 `371`(디펜시브 매트릭스), `384`(인스네어), `986`(애시드 스포어)을 그대로 붙인다.
- 폭파용은 `361`(락다운)이나 `982`(마엘스트롬)를 붙이는 그 1틱 동안 그 이미지의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 폭발 스크립트 `160`(플라즈마), `207`(화염), `131`(소형 폭발) 중 하나로 바꿔 두고 다음 프레임에 되돌린다. 붙은 덧그림은 장전된 스크립트를 계속 지닌다.

```eps
// 0x66EC48: 전역 Images.dat - Iscript ID 표, 이미지마다 4바이트
function armDetonateOverlay(u, slotImg, boomScr) {  // 예: 361(락다운) + 160(플라즈마)
    const origScr = dwread(0x66EC48 + slotImg * 4);
    dwwrite(0x66EC48 + slotImg * 4, boomScr);       // 1틱 동안 폭발 스크립트로 장전
    attachOverlay(u, slotImg);                      // 1프레임 감염 경로로 붙인다
    armImg = slotImg;
    armOrigScr = origScr;                           // 다음 프레임 finishArmOverlay()가 되돌린다
}
```

### ② 1프레임 만료 — 오더보다 먼저 도는 주문 타이머
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

유닛의 매 프레임 처리는 메인 오더와 행동 불가 검사보다 주문 타이머를 먼저 처리한다.
- [Cycle Counter](reference.md#cunit-122)를 `7`로 두고 다룰 주문의 타이머를 `1`로 쓰면, 다음 프레임에 카운터가 `8`이 되면서 만료 처리가 돈다. 타이머가 `1`에서 `0`으로 정리되고, 같은 프레임의 오더는 평소대로 지나간다.
- 디펜시브 매트릭스는 [Matrix Damage Absorption](reference.md#cunit-112)을 `0`으로 비운 뒤 [Matrix Timer](reference.md#cunit-114)를 `1`로 쓴다.
- 인스네어는 [Ensnare Timer](reference.md#cunit-116), 락다운은 [Lockdown Timer](reference.md#cunit-117), 마엘스트롬은 [Maelstrom Timer](reference.md#cunit-124)를 `1`로 쓴다.
- 애시드 스포어는 [Acid Spore Count](reference.md#cunit-126) 2바이트에 `0x0101`(개수 1, 첫 타이머 1)을 쓴다.

```eps
function detachDMatrix(u) {                         // ③ 떼기
    if (canControlSpellOverlay(u, 371, 376) == 0) return 0;
    if (bread(u + 0x114) != 0) return 0;            // 진짜 매트릭스가 걸려 있으면 건너뛴다
    wwrite(u + 0x112, 0);                           // Matrix Damage Absorption = 0
    bwrite(u + 0x114, 1);                           // Matrix Timer = 1
    bwrite(u + 0x122, 7);                           // Cycle Counter = 7: 다음 프레임 만료
    return 1;
}
function detonateLock(u) {                          // ④ 폭파
    if (canControlSpellOverlay(u, 361, 363) == 0) return 0;
    if (bread(u + 0x117) != 0) return 0;
    bwrite(u + 0x117, 1);                           // Lockdown Timer = 1
    bwrite(u + 0x122, 7);
    return 1;
}
```

### ③ 떼기 3종 — 피해 없이 바로 뺀다
디펜시브 매트릭스, 인스네어, 애시드 스포어의 만료 처리는 스프라이트의 이미지 목록에서 해당 이미지 번호 대역의 첫 덧그림을 찾아, 사망 애니메이션 없이 바로 빼서 풀로 돌려준다.
- 디펜시브 매트릭스는 `371`~`373`과 `374`~`376` 두 대역을 따로 처리해서 각 대역에서 첫 1장씩, 최대 2장을 뺀다.
- 인스네어는 `384`~`386`, 애시드 스포어는 `986`~`997` 대역에서 첫 1장을 뺀다.
- 피해도 경직도 없고 선택도 풀리지 않는다.

### ④ 폭파 2종 — Death 애니메이션으로 넘긴다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

락다운(`361`~`363`)과 마엘스트롬(`982`~`984`)의 만료 처리는 무적 비트를 건드리지 않고 해당 덧그림에 `Death`(애니메이션 1) 전환만 명령한다.
- 붙일 때 Use Full Iscript를 `0`으로 새겨 이동·공격 중 고인돌(없는 애니메이션을 불렀을 때 생기는 바위)을 막아도, 애니메이션 전환은 `Init`(0)과 `Death`(1)만큼은 늘 허용한다.
- 그래서 ①에서 장전한 폭발 스크립트의 Death가 그 순간 살아 있는 유닛 위에서 돌고(`160`·`131`은 효과음 포함, `207`은 무음), 끝이 `end`로 닫혀 있어 남는 찌꺼기 없이 사라진다.

## 주의 사항
- **유닛 본체의 주 이미지가 그 대역에 있으면 쓰지 않는다.** 본체 [Sprite](reference.md#cunit-0c)의 [Sprite ID](reference.md#csprite-08)로 찾은 [Sprites.dat - Image](reference.md#eud-666160)가 다루려는 주문 이미지 대역에 들어 있으면 주 이미지가 빠져서 게임이 꺼진다. 감염 경로로 붙인 덧그림에만 쓴다.
- **바꾸는 표는 모든 플레이어가 같이 쓴다.** 장전용 Iscript ID와 감염 경로용 Infestation Unit·Construction Animation·Use Full Iscript는 1프레임 동안 맵 전체에 걸린다. 그 1프레임 안에 다른 고스트나 다크 아콘이 락다운·마엘스트롬을 맞히면 바뀐 스크립트가 쓰일 수 있다.
- **진짜 주문이 걸린 유닛에는 쓰지 않는다.** 같은 채널을 건드리면 진짜 주문이 일찍 끝난다. 그 주문 타이머가 `0`일 때만 쓴다. 애시드 스포어는 개수와 [Acid Spore Timer 2/9](reference.md#cunit-128)·[Acid Spore Timer 6/9](reference.md#cunit-12c)를 포함한 타이머가 모두 `0`일 때만 쓴다.
- **폭파 2종은 이동이 1프레임 멈칫하고 다음 오더가 밀릴 수 있다.** 터뜨릴 때 이동 처리가 주문 만료보다 먼저 돌고 [Order Queue Timer](reference.md#cunit-85)에 `15`가 쓰여, 공격처럼 9프레임마다 도는 오더는 다음 차례가 최대 15프레임 늦어지며 포탑은 기본 대기 오더로 돌아간다. 스테이시스(무적 해제 부작용), 이레디에이트·플레이그(1틱 피해)는 이 방식에 쓰지 않는다.
- **폭발 스크립트는 `160`·`207`·`131`만 쓴다.** `imgul`이 없고, 띄우는 폭발 이미지가 `end`로 끝나는 것만 골랐다. 붙일 때 고르는 대상은 감염 경로와 같은 기준(벌처·캐리어·리버, 포탑 보조 유닛, 생산 중, [Stasis Timer](reference.md#cunit-119) 등 행동 불가 상태 제외)으로 거르고, 붙인 직후 대상은 [Units.dat - Idle Order](reference.md#eud-664898)로 바뀐다.
