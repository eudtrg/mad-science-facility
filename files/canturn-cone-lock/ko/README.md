# 앞쪽 45도만 쏘는 시야 원뿔

## 영상 설명
- `[J]`: 보초 서는 마린과 순찰하는 마린의 옆과 뒤로 적이 지나가도 쏘지 않다가, 앞쪽 45도 안에 들어오는 순간 바로 쏜다.
- `[K]`: 왼쪽 탱크는 비트만 꺼서 포탑이 여전히 돌아가며 쏜다. 오른쪽 탱크는 포탑이 차체에 붙어 차체를 돌려 겨눠야만 쏘고, 표적이 원뿔 밖으로 빠지면 앞쪽의 다른 표적을 다시 잡는다.
- `[L]`: 동쪽을 보는 포톤 캐논이 서쪽 뒤에서 오는 공격은 내버려 두고 동쪽의 지상·공중 표적만 쏜다.

## 개념
```
                Status Flags 0x10000 (돌아서서 공격해도 됨)
                          │ 끄면
                          ▼
 ① 각도 관문      ── 지금 방향과 표적 방위의 차 > Attack Angle 이면 쏘지 않는다
                     (원판 보병·탱크·골리앗 지상 무기 16 → 좌우 22.5°, 합 45°)
                          │ 그런데 포탑과 포대는
                          ▼
 ② 이동 상태 잠금 ── 포탑(상태 3)·포대(상태 5)는 비트를 안 보고 방향을 계속 돌린다
                     → Movement State를 포탑은 0, 포대는 2로 같이 쓴다
                          │
                          ▼
 ③ 고정 포탑      ── 잠긴 포탑이 차체 방향을 그대로 따라 돈다
 ④ 교착 풀기      ── 원뿔 밖 표적에 멈춘 Attack (Subunit)을 Guard (Subunit)로 되돌린다
```

### ① 각도 관문 — 선회 비트를 끄면 원뿔 밖은 쏘지 않는다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
- 유닛 한 기의 [Status Flags](reference.md#cunit-dc) `0x10000`(비트 16)은 몸을 돌려 공격해도 된다는 표시다. 원판 유닛은 켜져 있어서 사거리 안 적에게 360도로 돌아서 쏜다.
- 이 비트를 끄면 엔진의 각도 판정이 살아난다. 자동 표적 포착은 비트가 0일 때 지금 방향 [Current Direction 1](reference.md#cunit-21)과 표적 방위의 짧은 각도 차를 [Weapons.dat - Attack Angle](reference.md#eud-656990)과 비교해 원뿔 밖 표적을 고르지 않는다. 제자리 사격은 각도 차가 허용각을 넘을 때 비트가 0이면 쏘기를 거부하고, 1이면 돌아선다.
- 포탑이 있는 유닛은 포탑 보조 유닛이 공격자라 포탑의 비트를 본다.
- 보병·탱크·골리앗의 원판 지상 무기는 허용각이 이미 16(좌우 22.5도, 합 45도)이라 전역 표를 하나도 고치지 않고 원뿔이 생긴다. 방향은 256단계로 0이 북, 64가 동, 128이 남, 192가 서다.
- 기동 유닛은 비트만 끈다. 움직일 수 있다는 표시는 그대로라 [Hold Position (Normal)](reference.md#dat-orders-107) 보초와 [Patrol (Normal)](reference.md#dat-orders-152) 순찰도 그대로 돈다.

```eps
function lockMobileCone(u) {
    if (canApplyConeLock(u) == 0) return 0;                 // 대공 전용·럴커 거부
    if (getTurretSubunit(u) != 0) return lockTurretCone(u); // 포탑 유닛은 ③으로
    if ((dwread(u + 0xDC) & 0x00000002) != 0) return 0;     // 지상 건물 제외
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFEFFFF);       // 선회 공격 비트만 끈다
    return 1;
}
```

### ② 이동 상태 잠금 — 포탑과 포대는 비트만으로 멈추지 않는다
- 포탑 보조 유닛은 생기자마자 이동 상태 3, 방어 건물은 이동 상태 5에 들어간다. 두 상태는 매 프레임 선회 비트를 다시 보지 않고 목표 좌표 쪽으로 방향을 360도 돌린다. 그래서 비트만 끄면 교전할 때 포탑·포대 방향이 그대로 돌아가 버린다.
- [Movement State](reference.md#cunit-97)를 반드시 같이 쓴다. 포탑은 `0`(다음 틱에 상태 2로 안전하게 넘어간다), 건물 포대는 바로 `2`다.
- 쓸 때 방향 칸들과 이동 목표·경유 좌표도 지금 방향·지금 자리로 맞춰 둔다. 남아 있는 목표 쪽으로 다시 돌지 않게 하기 위해서다.

### ③ 고정 포탑 — 차체를 돌려야 겨눈다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
- 탱크·골리앗 본체의 [Sub Unit](reference.md#cunit-70)이 가리키는 포탑에 비트 해제와 이동 상태 `0`을 한 번에 쓰고, 방향을 차체에 맞춘다. 다음 프레임에 포탑 이동 상태가 2로 넘어가 혼자 도는 일이 멈춘다.
- 이 상태에서 포탑 방향이 차체와 같으면, 본체 이동 처리가 표적이 없는 동안 차체가 도는 각도를 포탑 방향과 그림에 그대로 복사한다. 포탑이 차체에 붙은 채 함께 돌아, 차체를 돌려야만 겨누는 돌격포가 된다.
- [Siege Mode](reference.md#dat-orders-98)·[Tank Mode](reference.md#dat-orders-99) 변신은 변신 전에 포탑이 다 돌기를 기다리고, 변신하는 순간 특성 플래그를 원래 값으로 덮어쓴다. 그래서 변신 중에는 잠금을 잠시 풀고, 끝난 직후 한 번 다시 건다.

```eps
function lockTurretCone(tank) {
    const sub = getTurretSubunit(tank);
    if (sub == 0) return 0;
    const hullDir = bread(tank + 0x21);
    bwrite(sub + 0x21, hullDir);   // 포탑 방향을 차체에 맞춘다 (나머지 방향 칸도 같이)
    // ... 이동 목표·경유 좌표를 포탑 자리로 맞춘다
    dwwrite(sub + 0xDC, (dwread(sub + 0xDC) & 0xFFFEFFFF) | 0x02000000); // 선회 비트 끄기, 정렬 표시
    bwrite(sub + 0x97, 0);         // 이동 상태 0 → 다음 틱에 2로 잠긴다
    return 1;
}
```

### ④ 교착 풀기 — 원뿔 밖 표적에 멈춘 포탑 오더
→ 개념 카드: [현재 오더](concepts/current-order.md)
- 포탑의 [Attack (Subunit)](reference.md#dat-orders-22)는 사거리를 벗어났는지만 보고, 각도가 넘어 쏘지 못해도 오더를 풀지 않는다. 표적이 원뿔 밖으로 나가면 그대로 영영 멈춰 있다.
- 포탑 오더가 이 오더인데 표적이 죽었거나 원뿔 밖이면, [Order Target Unit](reference.md#cunit-5c)을 `0`으로 비우고 [Main Order ID](reference.md#cunit-4d)를 [Guard (Subunit)](reference.md#dat-orders-4)로 되돌린다. 그러면 앞쪽의 새 표적을 다시 잡는다.
- 원뿔 밖인지는 트리거에서 두 유닛 좌표로 256단계 방위를 계산해 지금 방향과의 차를 허용각과 비교한다.

```eps
function resetStalledTurret(tank) {
    const sub = getTurretSubunit(tank);
    if (sub == 0 || bread(sub + 0x4D) != 22) return 0;
    const tgt = dwread(sub + 0x5C);
    if (tgt == 0 || isAliveUnit(tgt) == 0 || isOutsideCone(sub, tgt) == 1) {
        dwwrite(sub + 0x5C, 0);    // 표적 비우기
        bwrite(sub + 0x4D, 4);     // Guard (Subunit)
        bwrite(sub + 0x4E, 0);
        return 1;
    }
    return 0;
}
```

### 한 방향만 지키는 포톤 캐논
원판 포톤 캐논은 허용각이 128(360도)이라 각도 관문이 의미가 없다. [Weapons.dat - Attack Angle](reference.md#eud-656990)에서 지상 무기 `80`과 공중 무기 `81`을 함께 `16`으로 줄이고, 캐논에 비트 해제와 [Movement State](reference.md#cunit-97) `2`를 같이 쓰며 방향을 정한다. 그러면 정한 방향 45도만 쏘고 뒤에서 오는 적에게는 손을 쓰지 못한다. 다른 건물 무기도 같은 방법으로 줄일 수 있다.

## 주의 사항
- **대공 전용 유닛과 럴커에는 쓰지 않는다.** 자동 포착의 각도 검사는 공중 무기를 보지 않고 [Units.dat - Ground Weapon](reference.md#eud-6636b8)으로 무기 표를 바로 찾는다. 지상 무기가 130(없음)인 대공 전용 유닛(미사일 터렛 `124`, 스포어 콜로니 `144`, 발키리 `58`, 커세어 `60`, 스커지 `47`, 디바우러 `62`)은 표 끝 너머의 0을 읽어 허용각 0(좌우 약 0.7도)이 되어 거의 쏘지 못한다. 럴커(`103`)는 각도 판정 안에서 방향을 표적 쪽으로 덮어써 원뿔을 그냥 지나친다.
- **포탑과 포대는 비트와 이동 상태를 한 번에 쓴다.** 비트만 끄면 이동 상태 3·5가 방향을 계속 돌려 원뿔이 생기지 않는다.
- **포톤 캐논 각도는 모든 플레이어가 같이 쓴다.** 경비병과 고정 포탑은 전역 표를 건드리지 않지만, 무기 `80`·`81`의 각도는 모든 플레이어의 모든 포톤 캐논에 적용된다. 지상만 줄이면 공중 표적이 뒤에서 맞으므로 둘 다 줄이고, 다 쓰면 `128`로 되돌린다.
- **시즈 변신 중에는 잠금을 풀어 둔다.** 잠긴 포탑은 변신 전 회전을 끝내지 못하고, 변신이 끝나면 플래그가 원래대로 덮어써진다. 변신이 끝난 직후 다시 잠근다.
