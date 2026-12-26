# 한 기가 죽으면 멀리까지 터지는 사망 도미노

## 영상 설명
`[J]`에서는 적 유닛이 경기장을 가로질러 지그재그로, `[K]`에서는 적 마린이 두 줄로 선다. 아래 첫 줄은 지금 장면의 생존 수와 사망 프레임, 둘째 줄은 장면 버튼이다.

- `[J]` **전투 처치 이종 도미노**: 아군 마린 세 기가 맨 앞 적 마린 E0만 쏜다. E0이 쓰러지면 히드라리스크 → 질럿 → 드라군 → 시즈 탱크 → 아콘이 경기장 끝까지 1프레임에 한 기씩 터진다(`f0 → f0+5`). 처치 액션은 한 번도 쓰지 않는다. 연결된 질럿·드라군 바로 옆에 세운 같은 종류 두 기는 연결하지 않아 끝까지 살아 있다.
- `[K]` **대조군 vs 도미노**: 마린 여섯 기씩 두 줄을 세우고, 같은 프레임에 줄마다 맨 앞 한 기(C0·M0)만 `KillUnitAt`으로 죽인다. 연결하지 않은 위쪽 줄은 `5/6`이 남고, 연결한 아래쪽 줄은 M1~M5가 사망 정리만으로 죽어 5프레임 만에 `6 → 0`이 된다.
- `[L]` **다시 하기**: 지금 장면을 처음 상태로 다시 세운다. `[J]`에서는 아군 마린을 직접 골라 E0을 쏴도 같은 연쇄가 일어난다.

## 개념
```
 프레임 N    E0 사망 (전투 피해 → Main Order ID = 0, Die)
               트리거: E0.Unit beingBuilt = E1 · E0.Secondary Order ID = 38     ← 사망 프레임에 1회
 프레임 N+1  E0의 Die 처리 → 사망 정리
               Unit beingBuilt ≠ 0 이고 Secondary Order ID가 38 또는 63 → Unit beingBuilt를 죽임
               곧바로 보조 오더를 23으로 되돌림 → Unit beingBuilt = 0 (연결은 한 번 쓰고 사라짐)
             E1에 Die가 바로 걸림 → 트리거: E1 → E2 연결
 프레임 N+2  E1 사망 정리 → E2 죽음 → 트리거: E2 → E3   …
 프레임 N+5  E4 사망 정리 → E5 죽음          여섯 기 · 다섯 홉 · 처치 액션 0회
```

### ① 사망 정리의 생산 취소 분기 — 연결 하나에 한 번 죽인다
→ 개념 카드: [생산 대기열](concepts/build-queue.md)

유닛이 [Die](reference.md#dat-orders-0) 오더를 처음 처리할 때 엔진은 사망 애니메이션을 걸고 사망 정리로 넘어간다. 사망 정리에는 생산 건물이 부서질 때 만들던 유닛을 함께 지우는 분기가 있다.
- [Unit beingBuilt](reference.md#cunit-ec)가 0이 아니고 [Secondary Order ID](reference.md#cunit-a6)가 `38`([Train (Normal)](reference.md#dat-orders-38)) 또는 `63`([Training (Subunit)](reference.md#dat-orders-63))이면 Unit beingBuilt가 가리키는 유닛을 죽인다. 죽는 유닛이 건물인지는 보지 않으므로 마린이든 시즈 탱크든 두 칸만 맞으면 된다.
- 죽이는 함수는 대상의 예약 오더를 비우고 [Main Order ID](reference.md#cunit-4d)를 바로 `0`으로 바꾼다. 그래서 같은 프레임 트리거가 다음 유닛의 사망을 곧바로 본다.
- 분기 바로 뒤에서 엔진이 죽는 유닛의 보조 오더를 [Nothing 2 (Normal)](reference.md#dat-orders-23)(`23`)으로 되돌리며 Unit beingBuilt를 0으로 비운다. 연결 하나는 한 번만 쓰이므로 홉마다 다음 유닛의 사망 프레임에 새로 쓴다.

```eps
// 사망 프레임: Die 오더이고 스프라이트가 아직 남아 있다
function isDeathFrame(u) {
    if (u == 0 || bread(u + 0x4D) != 0 || dwread(u + 0x0C) == 0) return 0;
    return 1;
}
// 연결 하나: 다음 프레임 u의 사망 정리가 next를 죽인다
function linkDeathDomino(u, next) {
    dwwrite(u + 0xEC, next);  // Unit beingBuilt = 다음 대상
    bwrite(u + 0xA6, 38);     // Secondary Order ID 38 (0x26)
}
```

### ② 사망 프레임에만 쓴다 — `63`이 아니라 `38`인 이유
→ 개념 카드: [현재 오더](concepts/current-order.md)

엔진은 프레임마다 유닛의 본 오더를 먼저 처리하고 그다음 보조 오더 처리기를 부른다. 같은 두 칸이라도 살아 있는 유닛에 쓰면 결과가 다르다.
- 살아 있는 유닛에 `38`을 쓰면 일반 생산 처리기가 [Build Queue Slot](reference.md#cunit-a4)이 가리키는 칸이 비어 있는(`228`) 것을 보고 다음 프레임에 보조 오더를 `23`으로 되돌린다. Unit beingBuilt도 함께 지워져 연결이 사라지고, 이때 애니메이션 20이 없는 유닛에는 바위가 생긴다. 저그 유닛과 락다운·스테이시스·마엘스트롬에 묶인 유닛은 이 처리기를 건너뛰어 `38`도 남는다.
- `63`의 격납 생산 처리기는 [Protoss Carrier](reference.md#dat-units-72)·[Protoss Reaver](reference.md#dat-units-83)와 그 영웅이 아니면 첫 검사에서 바로 돌아간다. 가리킨 유닛이 먼저 죽으면 엔진이 이 칸을 비워 연결이 없어진다.
- 사망 프레임([Main Order ID](reference.md#cunit-4d) `0`)에 쓴 값은 다음 프레임 Die 처리 안의 사망 정리가 보조 오더 처리기보다 먼저 쓰고 지운다. 사망 정리는 `38`과 `63`을 똑같이 받지만, 잘못 들어가도 대개 스스로 지워지는 `38`을 쓴다. 유닛마다 래치를 두어 한 번만 쓰고, 다음 대상은 Main Order ID가 0이 아니고 [Sprite](reference.md#cunit-0c)가 남아 있을 때만 잇는다.

```eps
// units[0] -> units[1] -> … 를 매 프레임 한 번 훑는다
function pollDeathDominoChain(units: EUDArray, fired: EUDArray, n) {
    var linked = 0;
    for (var i = 0; i < n; i++) {
        if (fired[i] == 0) {
            const u = units[i];
            if (isDeathFrame(u) == 1) {
                fired[i] = 1;                                 // 유닛마다 한 번
                if (i + 1 < n) {
                    const t = units[i + 1];
                    if (t != 0 && bread(t + 0x4D) != 0 && dwread(t + 0x0C) != 0) {
                        linkDeathDomino(u, t);                // 살아 있는 대상만 잇는다
                        linked += 1;
                    }
                }
            } else if (isAlive(u) == 0) {
                fired[i] = 1;                                 // 만들지 못했거나 사망 프레임 없이 사라짐
            }
        }
    }
    return linked;
}
```

### ③ 1프레임에 한 홉 — 다음 유닛은 나중에 만든 유닛
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

엔진은 프레임마다 [First Unit Pointer](reference.md#eud-628430)부터 활성 목록을 차례로 처리하고, 새 유닛은 머리 바로 뒤에 끼워진다. 나중에 만든 유닛일수록 먼저 처리된다.
- E0의 사망 정리가 E1을 죽일 때 E1은 그 프레임 처리가 이미 끝났다. E1의 Die는 다음 프레임에 돌고, 그 사이 트리거가 E1 → E2를 쓴다. 한 홉에 정확히 한 프레임이 걸린다.
- 그래서 사슬은 연결 순서대로 만든다. 먼저 만든 유닛을 다음 대상으로 걸면 그 유닛의 Die가 같은 프레임 뒤쪽에서 바로 돌아, 트리거가 연결을 쓰기 전에 사망 정리가 지나간다.
- 첫 유닛에도 처치 액션은 필요 없다. 전투 피해로 [HP](reference.md#cunit-08)가 0이 되어도 같은 Die 오더로 들어가므로 `[J]`의 E0처럼 평범한 교전이 사슬을 연다.
- 시즈 탱크처럼 [Sub Unit](reference.md#cunit-70)(포탑)이 딸린 유닛은 본체를 잇는다. 포탑이 먼저 정리된 뒤 본체의 사망 정리가 다음 유닛을 죽인다.

## 주의 사항
- **살아 있는 유닛에는 쓰지 않는다.** `38`은 대개 다음 프레임에 지워져 연결이 사라지고, 애니메이션 20이 없는 유닛에는 바위가 생긴다. 저그·묶인 유닛의 `38`이나 캐리어·리버가 아닌 유닛의 `63`은 지워지지 않은 채 남아, 그 유닛이 나중에 죽을 때 가리킨 유닛도 같이 죽는다.
- **다음 대상이 살아 있을 때만 잇는다.** 이미 죽은 유닛의 칸은 곧 다른 유닛에게 넘어간다. 대상의 Main Order ID가 0이 아니고 Sprite가 남아 있는지 보고 쓴다. 더 엄격하게는 [Unit Type](reference.md#cunit-64)까지 기억해 두고 비교한다.
- **트리거가 매 프레임 돌아야 한다.** 연결은 홉마다 새로 써야 하므로 [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)를 `0`으로 두고 매 프레임 사망을 훑는다. 한 프레임이라도 건너뛰면 그 사이 사망 정리가 지나가 사슬이 끊긴다.
- **`[K]`의 첫 기는 `KillUnitAt`으로 죽인다.** 처치 액션은 줄마다 C0·M0에 한 번씩뿐이고 M1~M5는 사망 정리만으로 죽는다. `[J]`는 처치 액션을 한 번도 쓰지 않고 E0을 전투로 쓰러뜨린다.
- **연쇄로 죽은 유닛은 Deaths에 오르지 않는다.** 사망 정리가 부르는 처치는 `KillUnit` 액션과 같은 길이라 [Death Table Start](reference.md#game-b274)를 올리지 않는다. 연쇄 처치 수가 필요하면 트리거가 직접 센다.
- **이 시연은 보이는 지상 유닛끼리만 잇는다.** 건물이나 탑승·생산 중인 숨은 유닛을 대상으로 걸 때는 따로 시험한다.
- **멀티플레이에서는 모든 플레이어가 같은 프레임에 같은 값을 쓴다.** 두 칸과 오더는 동기 데이터다. 시연의 `[J]`·`[K]`·`[L]`은 [Virtual Key Array](reference.md#eud-596a18)의 로컬 키 상태를 읽으므로 멀티에서는 동기 입력으로 바꾼다.
