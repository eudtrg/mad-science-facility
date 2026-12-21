# 상태이상 타이머와 행동 불가 조건

> 주문 효과가 남은 시간을 유닛마다 1바이트로 세는 칸들. 락다운·스테이시스·마엘스트롬 중 하나라도 남아 있으면 유닛은 오더를 처리하지 않는다.

```
Cycle Counter  0 → 1 → … → 7 → 0 ──▶ 8프레임마다 한 번
                                     모든 상태 타이머 −1
                                     1 → 0 이 된 타이머는 끝 정리 (장식 떼기 · 마지막 피해)

행동 불가 = Lockdown Timer ≠ 0  또는  Stasis Timer ≠ 0  또는  Maelstrom Timer ≠ 0
            (Status Flags 0x400, 전력이 끊긴 건물 등도 같음)
               │
               ▼
          주 오더 처리를 건너뜀 → 써 넣은 오더가 돌지 않음
```

### 타이머 칸
- 행동을 막는 것: [Lockdown Timer](../reference.md#cunit-117), [Stasis Timer](../reference.md#cunit-119), [Maelstrom Timer](../reference.md#cunit-124).
- 속도를 바꾸는 것: [Stim Timer](../reference.md#cunit-115)는 이동·공격을 빠르게, [Ensnare Timer](../reference.md#cunit-116)는 느리게 한다. 둘이 같이 있으면 상쇄된다.
- 피해를 주는 것: [Irradiate Timer](../reference.md#cunit-118), [Plague Timer](../reference.md#cunit-11a). 1에서 0이 되는 마지막 회차에도 피해를 한 번 더 준다.
- 디펜시브 매트릭스는 두 칸이다. [Matrix Timer](../reference.md#cunit-114)는 남은 시간(정상 시전 168), [Matrix Damage Absorption](../reference.md#cunit-112)은 남은 흡수량(256배, 정상 시전 64000)이다. 흡수량만 있어도 장식 없이 피해를 막는다.

### 8프레임 주기
[Cycle Counter](../reference.md#cunit-122)가 매 프레임 1씩 올라 8에서 0으로 돌아갈 때 모든 상태 타이머가 함께 1씩 준다. 타이머 1은 약 8프레임이다.
- 위상은 유닛마다 달라, 효과가 걸린 뒤 첫 감소까지는 1~8프레임이다.
- 타이머가 1에서 0이 될 때만 엔진이 끝 정리를 한다. 장식을 떼고, 매트릭스는 흡수량을 지우고, 스테이시스는 무적을 끈다.
- 실명([Blind State](../reference.md#cunit-123))과 패러사이트([Parasite Flags](../reference.md#cunit-121))는 타이머가 아니어서 줄지 않는다.

### 행동 불가 검사
세 타이머 중 하나라도 0이 아니면 엔진은 그 유닛의 주 오더 처리를 건너뛴다. [Status Flags](../reference.md#cunit-dc)의 `0x400`도 같다.
- 그동안 [Main Order ID](../reference.md#cunit-4d)에 쓴 오더는 돌지 않고 칸에 남는다. 트리거 스킬은 비용·쿨다운만 쓰고 아무 일도 일어나지 않거나, 풀린 뒤 늦게 실행된다. 그래서 오더를 써 넣기 전에 세 타이머와 `0x400`을 먼저 보고 거른다.
- 걸리는 순간 지금 오더의 [Orders.dat - Keep Target When Disabled](../reference.md#eud-6651c0)가 `0`이면 [Order Target Unit](../reference.md#cunit-5c)이 비워진다.
- 이미 잡힌 이동은 오더 처리와 따로 돌아 계속된다. Status Flags의 `0x08`(Disabled)은 이름과 달리 행동 불가 표시가 아니다.

## 주의 사항
- **타이머에 `0`을 직접 쓰면 끝 정리를 건너뛴다.** 장식 그림과 매트릭스 흡수량이 남는다. 효과를 끝내려면 `1`을 써서 다음 회차에 저절로 끝나게 한다.
- **타이머만 써서는 장식이 붙지 않는다.** 스테이시스를 타이머로만 걸면 얼음·무적 없이 맞으면서 오더·사격·드래그 선택만 막힌다.
- **스테이시스가 끝나면 무적 비트가 꺼진다.** 트리거로 켠 무적도 같이 꺼지므로, 무적이 필요한 유닛은 끝난 뒤 다시 켠다.
- **타이머는 4바이트씩 붙어 있다.** Matrix·Stim·Ensnare·Lockdown이 한 4바이트, Irradiate·Stasis·Plague·[Storm Timer](../reference.md#cunit-11b)가 다음 4바이트다. 4바이트로 쓸 때는 마스크로 이웃 칸을 지킨다.
