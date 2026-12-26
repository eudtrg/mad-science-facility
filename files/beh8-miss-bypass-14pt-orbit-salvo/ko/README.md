# 다크 스웜을 뚫고 원으로 터지는 탄

## 영상 설명
- `[J]`: 원판 드라군이 낮은 곳에서 절벽 위 탱크 둘을 쏜다. 왼쪽 언덕 위 표적에는 절반 가까이 빗나가고, 오른쪽 다크 스웜 아래 표적에는 피해가 전혀 들어가지 않는다.
- `[K]`: 탄 동작을 바꾸면 탄이 휘어 날아가면서 양쪽 표적에 여섯 발이 모두 맞아 둘 다 쓰러진다.
- `[L]`: 가운데 탱크를 겨냥해 쏘면 바깥 네 방향의 하이 템플러들에게 EMP와 인스네어가 둥글게 퍼진다.

## 개념
```
 Weapons.dat - Behavior = 8
        │
        ├─▶ ① 명중 검사 건너뛰기 ── 다크 스웜·언덕 빗나감을 굴리지 않는다
        ├─▶ ② 14지점 궤도        ── 쏠 때마다 표적 둘레 14곳 중 다음 자리로 날아간다
        │
        ▼ 둘레 자리에서 터질 때
 ③ 좌표 두 개의 갈림길 ── 탄 위치는 둘레 자리, 표적 좌표는 표적 중심
        ├─ 탄 위치로 터지는 효과 2·3·5·8·10·24   → 둘레에 원형으로 퍼진다
        └─ 표적 좌표로 터지는 효과 11·12·13·17·22 → 가운데 한 점에 모인다
```

### ① 명중 검사 건너뛰기 — 유도탄 가운데 동작 8만 빗나감을 굴리지 않는다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)
- 탄을 만들 때 [Weapons.dat - Behavior](reference.md#eud-656670)에 따라 길이 갈린다. 날아가는 탄(`0`, `1`, `7`)과 대상에 나타나는 탄(`2`, `4`)은 모두 다크 스웜(100%)과 낮은 곳에서 높은 곳으로 쏠 때(약 47%) 빗나갈지를 굴려 빗나감 표시를 세운다.
- `3`, `5`, `6`, `8`, `9`는 모두 이 검사를 건너뛴다. 이 가운데 유도탄으로 쓸 수 있는 것은 발키리 로켓이 쓰는 `8`뿐이라, [Weapons.dat - Effect](reference.md#eud-6566f8)를 `1`(Normal Hit)로 두면 다크 스웜과 언덕을 100% 뚫는 직격탄이 된다.
- 바꾸는 칸은 두 칸뿐이고 트리거 루프도 필요 없다. 영상은 드라군 무기 `66`(Phase Disruptor)을 바꿨다.

```eps
function armBeh8DirectPierce(wepId) {
    if (canArmBeh8Weapon(wepId) == 0) return 0; // 검증된 유도탄 그래픽, 무기 103 제외
    _captureOrig(wepId);                         // 바꿀 무기 칸 6개의 원래 값 저장
    bwrite(DAT_WEP_BEH + wepId, 8);              // Behavior: 8
    bwrite(DAT_WEP_EXP + wepId, 1);              // Effect: Normal Hit
    return 1;
}
```

### ② 14지점 궤도 — 쏠 때마다 둘레의 다음 자리로
- 동작 8 탄은 쏜 유닛의 내부 카운터로 고정된 14지점 오프셋 표(0~13번, 14번은 `(0, 0)` 끝 표시)를 돌아가며 고른다. 가로로 최대 54, 세로로 최대 53픽셀 벗어나고, 중심에서 가장 먼 지점(36, 52)은 약 63픽셀 떨어져 있다. 14발마다 한 바퀴 돈다.
- 목적지는 매 프레임 맵 경계 안으로 잘린다.
- 탄 수가 탄 풀의 80%를 넘으면 쏘지 않는 제한은 발키리 무기 `103`(Halo Rockets)에만 걸려 있다. 다른 무기에 동작 8을 붙이면 이 제한을 받지 않는다.
- 직격 모드에서도 탄은 이 궤도로 휘어 날아가지만 직격 판정이라 표적에 맞는다. 날아가는 중에 표적이 죽어 표적이 비면 마지막 좌표로 곧장 날아가 끝나는 쪽으로 넘어가므로 게임이 꺼지지 않는다.

### ③ 좌표 두 개의 갈림길 — 둘레에서 터지는 효과와 가운데로 모이는 효과
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)
- 동작 8 탄이 둘레 자리에 닿아 터질 때, 엔진은 탄의 실제 위치는 그 자리에 두고 표적 좌표 칸만 표적 유닛 중심으로 덮어쓴다.
- 탄 위치로 터지는 효과 `2`, `3`, `5`, `8`(EMP Shockwave, 반경 64픽셀), `10`(Ensnare, 반경 64픽셀), `24`는 둘레 14곳에서 원형으로 펼쳐진다. 범위 피해(`2`, `3`, `5`, `24`)의 반경은 [Weapons.dat - Splash Inner Radius](reference.md#eud-656888), [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8), [Weapons.dat - Splash Outer Radius](reference.md#eud-657780)로 정한다.
- 표적 좌표로 터지는 `11`(Plague), `12`(Stasis Field), `13`(Dark Swarm), `17`(Disruption Web), `22`(Maelstrom)는 유닛을 겨냥하면 가운데 한 점으로 모인다.
- 그래서 가운데 적 하나만 겨냥해도 둘레 포위진의 [Shield Points](reference.md#cunit-60)와 [Energy](reference.md#cunit-a2)를 EMP로 한꺼번에 비우거나, [Ensnare Timer](reference.md#cunit-116)를 거는 인스네어 결계를 사방에 펼친다. 빨리 돌리려면 [Weapons.dat - Cooldown](reference.md#eud-656fb8)을 줄인다(영상은 `6`).

```eps
function isOrbitRingExplosion(expType) {
    if (isValidExplosionId(expType) == 0) return 0;          // 19, 20, 23, 25 이상 거부
    if (expType == 2 || expType == 3 || expType == 5) return 1; // 범위 피해·핵
    if (expType == 8 || expType == 10 || expType == 24) return 1; // EMP, 인스네어, 공중 범위
    return 0;                                                 // 11, 12, 13, 17, 22는 가운데로 모임
}

function armBeh8OrbitRing(wepId, expType) {
    if (canArmBeh8Weapon(wepId) == 0 || isOrbitRingExplosion(expType) == 0) return 0;
    _captureOrig(wepId);
    bwrite(DAT_WEP_BEH + wepId, 8);
    bwrite(DAT_WEP_EXP + wepId, expType);
    return 1;
}
```

## 주의 사항
- **무기 표는 모든 플레이어가 같이 쓴다.** Behavior, Effect, Splash 반경 세 칸, Cooldown은 그 무기를 쓰는 모든 유닛에 함께 적용된다. 아군과 적이 같은 무기를 쓰지 않게 전용 무기를 따로 두고, 다 쓰면 바로 원래 값으로 되돌린다.
- **원형으로 펼칠 때는 효과 `2`, `3`, `5`, `8`, `10`, `24`만 쓴다.** `11`, `12`, `13`, `17`, `22`는 유닛을 겨냥하면 가운데 한 점으로 모이고, 처리되지 않는 값(`19`, `20`, `23`, 25 이상)은 피해를 처리할 때 게임이 꺼진다.
- **탄 그래픽이 검증된 유도탄인 무기만 쓴다.** [Weapons.dat - Graphics](reference.md#eud-656ca8)가 `158`, `159`, `160`, `162`인 탄은 시작 스크립트가 `wait 1` 뒤에 `sigorder 1`을 보낸다. 기다리지 않고 바로 `sigorder 1`을 보내는 그래픽을 쓰면 탄이 쏜 자리에 멈춘 채 터지지도 않는다.
- **발키리 무기 `103`은 쓰지 않는다.** 탄 풀 80% 제한이 이 무기에만 걸린다.
