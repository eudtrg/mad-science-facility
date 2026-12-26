# 무기 동작과 주문 오더 공격

> 탄이 어떻게 날아가고 닿으면 무엇을 하는지 정하는 무기 두 칸, 그리고 주문 오더가 그 무기를 쏘게 잇는 오더 세 칸.

```
주문 오더 ─┬─▶ Orders.dat - Use Weapon Targeting   1: 무기 표적 검사 · 0: 기술 표적 검사
           ├─▶ Orders.dat - Targeting             무기 번호 (사거리 · 각도 · 표적 · 탄)
           └─▶ Orders.dat - Energy Technology     에너지 비용 · 대상을 볼 기술 (44 = 없음)
                    │  시전 동작(Orders.dat - Animation) 중에 탄 생성
                    ▼
            무기 ─┬─▶ Weapons.dat - Behavior   날아가는 법
                  └─▶ Weapons.dat - Effect     닿을 때 일어나는 일
```

### Weapons.dat - Behavior
[Weapons.dat - Behavior](../reference.md#eud-656670)는 탄이 가는 법이다.
- `0` 쫓지 않고 날아감(지점으로 직선), `1` 쫓으며 날아감(유도), `2` 대상 유닛에 나타남, `3` 대상 지점에 머묾, `4` 대상 지점에 나타남, `5` 쏜 유닛 자리에 나타남, `6` 공격 뒤 자폭, `7` 튕김, `8` 3×3 범위, `9` 최대 사거리까지 감.
- 한 대상만 맞히는 무기(효과 Normal Hit)를 `0`으로 두면 탄 그림은 처음 자리에서 터져 빗나가 보이지만 피해는 표적에 그대로 들어간다. 그림을 맞추려면 `1`로 두고, 피할 수 있는 탄을 만들려면 효과를 범위로 바꾼다.

### Weapons.dat - Effect
[Weapons.dat - Effect](../reference.md#eud-6566f8)는 탄이 닿을 때 하는 일이다.
- 일반: `1` Normal Hit. 범위: `2` Splash (Radial), `3` Splash (Enemy), `24` Splash (Air). 반경은 [Weapons.dat - Splash Inner Radius](../reference.md#eud-656888) 등 세 칸이 정한다.
- 마법 탄두: `4` Lockdown부터 `22` Maelstrom까지(Irradiate, Ensnare, Plague, Stasis Field, EMP Shockwave 등). 일반 공격 무기에 붙여도 그 효과를 건다.
- 처리되는 값은 0~18, 21, 22, 24다. `19`·`20`·`23`이나 25 이상을 넣은 탄이 닿으면 게임이 꺼진다.

### 주문 오더를 무기로 잇는 세 칸
주문 오더는 시전 동작 중에 [Orders.dat - Targeting](../reference.md#eud-665880)이 가리키는 무기의 탄을 만든다. 사거리·최소 사거리·공격 각도도 이 무기에서 읽는다.
- [Orders.dat - Use Weapon Targeting](../reference.md#eud-664b00)이 `1`이면 그 무기의 [Weapons.dat - Target Flags](../reference.md#eud-657998)로 대상을 고르고, `0`이면 기술의 표적 검사를 쓴다.
- [Orders.dat - Energy Technology](../reference.md#eud-664e00)는 에너지 비용과 대상을 정하는 기술이다. `44`(없음)면 에너지 없이 쏜다. 연구 여부는 플레이어가 버튼으로 명령을 낼 때만 본다. 에너지가 모자라면 오더가 바로 끝나고, 통과하면 시전 동작 전에 에너지부터 깎는다.
- 쏠 유닛의 [Units.dat - Attack Unit Order](../reference.md#eud-663320)를 그 주문 오더로 두면, 시전 뒤 대기로 돌아가 다시 표적을 찾으며 계속 쏜다.

## 주의 사항
- **쏠 유닛에게 시전 동작이 있어야 한다.** 주문 오더는 [Orders.dat - Animation](../reference.md#eud-664d40)의 동작(보통 `7` Cast Spell)을 요청한다. 그 동작이 없는 유닛은 바위(고인돌)가 생기거나 게임이 꺼진다. 고스트·하이 템플러·디파일러·메딕 같은 원판 지상 시전자를 쓴다.
- **시전 동작이 탄을 만들고 끝 신호를 보내야 오더가 끝난다.** [Order Signal](../reference.md#cunit-4f)의 `0x02`가 오지 않으면 에너지만 깎인 채 멈춘다. 이동 명령을 주면 풀린다.
- **범위 탄두는 아군도 맞힌다.** Splash (Radial)은 쏜 유닛만 빼고 범위 안 모두를 맞힌다. Splash (Enemy)도 쏜 플레이어의 다른 유닛만 뺄 뿐, 다른 플레이어의 동맹 유닛은 맞힌다. Radial·Enemy·Air와 Nuclear Missile은 맞을 후보마다 Target Flags를 다시 본다.
- **오더·무기 표는 맵 전체가 같이 쓴다.** 원판 주문을 그대로 쓰는 맵이면 쓰지 않는 주문 오더를 골라 바꾼다.
