# 피해 배율과 방어·업그레이드 계산

> 무기가 명중할 때 피해량에 업그레이드를 더하고, 보호막을 먼저 깎은 뒤, 남은 피해에서 방어력을 빼고 크기 배율을 곱해 체력을 줄이는 계산.

```
명중 순간 (원값 = 표시 값 × 256)
피해 = (Damage Amount + Upgrade Bonus × 공격 업그레이드 단계) × 256
   │  환상 × 2 · 스플래시 ÷ 1·2·4 · 디펜시브 매트릭스가 먼저 흡수
   ▼
보호막  (Has Shields 켜짐, 보호막 원값 256 이상)
   피해 − 보호막 업그레이드 단계 → 보호막이 가진 만큼 흡수   (크기 배율 없음)
   ▼ 남은 피해
체력
   (남은 피해 − (Armor + 방어 업그레이드 단계)) × 크기 배율 ÷ 256
   보호막 흡수가 0이었으면 최소 0.5 (원값 128)
```

### 피해량과 공격 업그레이드
기본 피해는 [Weapons.dat - Damage Amount](../reference.md#eud-656eb0)에 [Weapons.dat - Upgrade Bonus](../reference.md#eud-657678) × 단계를 더한 값이다.
- 단계는 [Weapons.dat - Upgrade](../reference.md#eud-6571d0)가 고른 업그레이드를 쏜 쪽 플레이어 칸에서 읽는다. 0~45번은 [SC Upgrades Researched (0-45)](../reference.md#game-e1c0), 46~60번은 [BW Upgrades Researched (46-60)](../reference.md#game-1023c)다.
- 투사체는 무기 번호만 들고 날아가 이 값들을 명중할 때 읽는다. 발사와 명중 사이에 바꾸면 명중 때 값이 들어간다.
- [HP](../reference.md#cunit-08)와 [Shield Points](../reference.md#cunit-60)도 같은 ×256 원값이다.

### 보호막 먼저
대상의 [Units.dat - Has Shields](../reference.md#eud-6647b0)가 켜져 있고 보호막 원값이 256 이상이면 보호막이 먼저 받는다.
- 방어 무시 무기가 아니면 [Protoss Plasma Shields](../reference.md#dat-upgrades-15) 단계만큼 빼고(최소 0.5), 그 값을 보호막이 가진 만큼 흡수한다.
- 이때 크기 배율은 곱하지 않는다. 피해 분류와 크기가 무엇이든 보호막은 원피해로 깎인다.
- 그보다 앞서 [Matrix Damage Absorption](../reference.md#cunit-112)이 남아 있으면 그쪽이 먼저 흡수한다.

### 체력에 들어가는 피해
보호막을 지난 피해에서 방어력을 빼고 배율을 곱한다.
- 방어력은 [Units.dat - Armor](../reference.md#eud-65fec8)에 [Units.dat - Armor Upgrade](../reference.md#eud-6635d0)가 고른 업그레이드의 맞는 쪽 단계를 더한 값이다. 빼서 0 아래면 0이다.
- 배율은 [Weapons.dat - Damage Type](../reference.md#eud-657258)과 대상 [Units.dat - Size Class](../reference.md#eud-662180)로 [Damage type/factor multipliers vs unit size](../reference.md#eud-515b84)에서 고른다. 256이 100%이고 끝수는 버린다.
- 기본 배율은 소·중·대형에 폭발형 50·75·100%, 진동형 100·50·25%, 일반과 방어 무시 100%다. 크기 0(Independent)은 모든 분류에서 0이다.
- 방어 무시는 방어력과 보호막 업그레이드를 빼지 않을 뿐 배율은 곱한다.

## 주의 사항
- **방어력이 배율보다 먼저 빠진다.** 진동형 10이 방어력 2인 대형을 치면 (10 − 2) × 25% = 2다. 방어력 1의 값도 배율에 따라 커지거나 작아진다.
- **보호막이 조금이라도 흡수하면 0.5 하한이 없다.** 배율이 0이면 보호막 1 이상인 대상은 체력이 그대로이고, 보호막이 1 미만이면 매 발 0.5가 들어간다.
- **배율표와 무기·유닛 칸은 모든 플레이어가 같이 쓴다.** 한 칸을 바꾸면 그 조합의 모든 무기와 유닛에 적용된다. 잠깐 바꾼 값은 원래대로 돌린다.
- **업그레이드 단계는 표에 쓰면 다음 명중부터 쓰인다.** 공격 단계는 쏜 쪽, 방어·보호막 단계는 맞는 쪽 플레이어의 칸을 고친다.
