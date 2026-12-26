# 명령을 거부하고 체력 0에도 버티는 유닛

## 영상 설명
막은 차례로 이어지고, `[J]`·`[K]`·`[L]`로 각 막을 다시 볼 수 있다.

- `[J]`: 질럿 두 기가 해병 셋과 파이어뱃 하나에게 맞는다. 왼쪽 원판 질럿은 죽고, 오른쪽 잠긴 질럿은 명령을 받지 않으며 체력 0이 된 뒤에도 서서 적의 공격을 계속 받는다. 잠금을 풀자 체력 0인 채로 걸어 나간다.
- `[K]`: 디파일러가 저글링 한 기에 컨슘을 두 번 연달아 걸어도 저글링은 살아 있고 에너지만 찬다. 퀸의 스폰 브루들링을 맞아 브루들링 두 기가 나와도 저글링은 그대로다.
- `[L]`: 잠금을 먼저 푼 저글링은 `KillUnit`에 정상으로 죽는다.

## 개념
```
 Order Queue Count ← 20
        │
        ▼ 새 오더를 넣으려 할 때마다
 ① 오더 넣기 문   ── 개수가 8 이상이면 지금 오더가 끊길 수 있는지만 본다
        │            일반 대기·이동·공격 오더는 "아니오" → 새 오더 전부 거부
        │            유저 명령도, 엔진의 사망 오더(Die)도 같은 문을 지난다
        ▼
 ② 체력 0 불사    ── 사망 오더가 막혀 HP 0으로 남고, 그 뒤 피해 처리는 HP 0에서 바로 끝난다
        ▼
 ③ 풀어도 남는 불사 ── 개수를 0으로 되돌리면 명령은 다시 들어가고 불사는 그대로
```

### ① 오더 넣기 문 — 예약 개수 하나로 모든 오더를 막는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Order Queue Count](reference.md#cunit-84)는 Shift로 예약된 명령 중 [Orders.dat - Highlight Button](reference.md#eud-664ec0)이 `65535`가 아닌 것의 수다. 엔진의 오더 넣기 처리는 이 값이 `8` 이상이면 새 오더 대신 지금 [Main Order ID](reference.md#cunit-4d)가 끊길 수 있는지를 본다. 일반 대기·이동·공격 오더는 여기서 거짓이 나오므로, 값이 `8` 이상인 동안 새 오더는 하나도 들어가지 않는다.
- 우클릭 이동, 정지, 홀드, 어택땅이 모두 무시된다.
- 전역 데이터는 건드리지 않고 유닛 하나의 1바이트만 쓴다. 다른 유닛과 다른 플레이어는 그대로다.

```eps
function lockOrderQueue(u) {
    if (isUnitPresent(u) == 0) return 0;
    bwrite(u + 0x84, 20);   // Order Queue Count: 8 이상이면 새 오더 거부
    return 1;
}

function unlockOrderQueue(u) {
    if (u == 0 || dwread(u + 0x0C) == 0) return 0;
    bwrite(u + 0x84, 0);    // 명령 다시 받기
    return 1;
}
```

### ② 체력 0 불사 — 사망 오더도 같은 문에서 막힌다
엔진이 유닛을 죽일 때도 [Die](reference.md#dat-orders-0) 오더를 같은 오더 넣기 처리로 넣는다.
- 첫 치명타가 [HP](reference.md#cunit-08)를 `0`으로 깎아도 사망 오더가 거부된다. 그 뒤 들어오는 피격은 피해 처리 첫머리의 `HP == 0` 조기 종료를 타서 체력이 음수가 되지도, 킬 스코어가 더 오르지도 않는다.
- 무적 플래그는 꺼져 있으므로 적의 자동 표적 선정이 풀리지 않는다. 적은 계속 이 유닛을 쏜다.
- [Use Ability (Consume)](reference.md#dat-orders-145), [Use Ability (Spawn Broodling)](reference.md#dat-orders-121), 수명 만료도 안에서 같은 사망 처리를 부르므로 똑같이 산다. 컨슘은 대상이 죽든 말든 디파일러 에너지를 `+50` 채우므로 저글링 한 기로 계속 충전할 수 있다.

### ③ 풀어도 남는 불사 — 체력 0인 채로 다시 조종한다
체력이 이미 `0`이 된 뒤 [Order Queue Count](reference.md#cunit-84)를 `0`으로 되돌리면 유저 명령은 다시 들어간다. 그러나 피해 처리의 `HP == 0` 조기 종료는 그대로 작동하므로, 자유롭게 조종할 수 있는 불사 유닛이 된다.

### 한꺼번에 풀기
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

라운드를 정리할 때는 [First Unit Pointer](reference.md#eud-628430)에서 [Next Unit](reference.md#cunit-04)을 따라가며, 살아 있고 [Order Queue Count](reference.md#cunit-84)가 `16` 이상인 유닛을 모두 `0`으로 되돌린다.

## 주의 사항
- **잠금 값은 16 이상, 권장 `20`을 쓴다.** 유닛에 Shift 예약 명령이 최대 8개까지 쌓여 있으면, 예약이 꺼내지면서 개수가 줄어도 `8` 이상을 지켜야 한다.
- **죽이거나 지우기 전에 반드시 먼저 푼다.** 값이 `8` 이상인 채로 `KillUnit`을 부르면 사망 오더가 거부되어 유닛이 보이는 채 그대로 살아 있고, `RemoveUnit`을 부르면 유닛만 숨겨진 유령으로 남는다. 직전에 `0`을 먼저 쓴다.
- **살아 있는지 볼 때 `HP > 0`을 쓰지 않는다.** 체력 0 불사 유닛은 [HP](reference.md#cunit-08)가 `0`이라 죽은 것으로 잘못 판단된다. [Main Order ID](reference.md#cunit-4d)가 0이 아니고 [Sprite](reference.md#cunit-0c)가 0이 아닌지로 본다.
- **개수 칸만 바꾼다.** 실제 예약 목록([Order Queue Head](reference.md#cunit-74))이나 [AI Data](reference.md#cunit-134), 스프라이트의 [Elevation Level](reference.md#csprite-0d)·[Draw Flags](reference.md#csprite-0e)는 읽지도 쓰지도 않는다.
