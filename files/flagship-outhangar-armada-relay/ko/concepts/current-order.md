# 현재 오더

> 유닛이 지금 하고 있는 일의 번호. 이 칸에 다른 번호를 쓰면 원판 오더를 아무 유닛에게나 걸 수 있다.

```
유닛 생성 ──▶ Human / Computer Init Action의 오더
                │  끝나면
                ▼
          예약된 오더 → 없으면 Idle Order

트리거가 Main Order ID를 쓰면 ──▶ 그 유닛은 그 오더를 처리한다
                                  단계: Main Order State
                                  목표: Order Target 칸
```

### Main Order ID
[Main Order ID](../reference.md#cunit-4d)는 0~188의 오더 번호다. `0`은 Die(죽는 중)다.
- 유닛이 만들어지면 소유자가 사람이면 [Units.dat - Human Init Action](../reference.md#eud-662268), 컴퓨터면 [Units.dat - Computer Init Action](../reference.md#eud-662ea0)의 오더를 받는다.
- 그 오더가 끝나면 예약된 오더와 AI 판단을 거쳐 [Units.dat - Idle Order](../reference.md#eud-664898)로 돌아간다.
- 매 프레임 유닛의 오더 처리가 트리거보다 먼저 돈다. 트리거가 읽는 값은 그 프레임 처리가 끝난 뒤의 값이다.

### Main Order State
[Main Order State](../reference.md#cunit-4e)는 한 오더 안의 단계다. 오더 번호를 쓸 때 이 칸을 `0`으로 같이 쓰면 그 오더를 첫 단계부터 시작한다.

### 오더가 읽는 목표
많은 오더가 [Order Target X](../reference.md#cunit-58)·[Order Target Y](../reference.md#cunit-5a)나 [Order Target Unit](../reference.md#cunit-5c)을 읽는다. 오더 번호와 함께 이 칸을 써 두면 목표까지 정해 건다.

### 태어날 때부터 걸기
`CreateUnit` 직전에 그 종류의 두 Init Action 칸을 원하는 오더로 바꾸고, 같은 프레임에 원래 값으로 되돌린다. 새 유닛은 그 오더를 받고 태어난다.

## 주의 사항
- **`0`을 직접 쓰면 체력이 남은 채 죽는다.** 이때 Deaths는 오르지 않는다.
- **같은 4바이트에 [Player ID](../reference.md#cunit-4c), Main Order ID, Main Order State, [Order Signal](../reference.md#cunit-4f)가 붙어 있다.** 4바이트로 쓸 때는 마스크로 다른 칸을 지킨다.
- **Init Action 두 칸은 모든 플레이어가 같이 쓴다.** 같은 프레임에 되돌리지 않으면 그 종류가 태어날 때마다 같은 오더를 받는다.
- **죽는 중인 유닛은 오더 0이 여러 프레임 남을 수 있다.** 한 번만 처리할 일은 다른 표시와 함께 막는다.
