# 무기마다 따로 두는 공격력 업그레이드

## 영상 설명
왼쪽 고스트(원판 보병 공격력 업그레이드), 가운데 마린(새 업그레이드 166), 오른쪽 히드라리스크(새 업그레이드 167)가 아래쪽 적 벌처를 쏜다. 세 무기 모두 기본 피해 6, 단계당 추가 1로 맞춰 두었다.

- 가운데 마린의 단계를 올리면 한 발 피해가 6에서 16, 31로 오르고, 선택한 마린의 상태창 무기 단계 숫자도 따라 바뀐다.
- 오른쪽 히드라리스크는 자기 슬롯이 오를 때만 21로 오르고, 왼쪽 고스트는 내내 6이다.

## 개념
```
 Weapons.dat - Upgrade = u (166~180, 범위 밖 번호)
        │
        ▼ 업그레이드 단계 조회
 ① u < 46  → SC 업그레이드 표
    u ≥ 46 → 상한 검사 없이 BW 업그레이드 표의 15 × p + (u − 46) 1바이트
              p = 0~3, u = 166~180 → 쓰이지 않는 P9~P12 칸 60바이트에 1:1로 놓임
        │
        ▼ 이 값을 쓰는 네 곳 (upgrades.dat은 안 본다)
 ② 투사체 명중 피해 · 근접/즉시 피해 · 상태창 무기 툴팁 · 상태창 단계 숫자
        │
 ③ 엔진이 덮어쓰지 않는 공유 칸 → 모든 클라이언트가 같은 프레임에 쓰면 동기
```

### ① 범위 밖 번호 — 쓰이지 않는 P9~P12 칸을 단계로 읽는다
→ 개념 카드: [피해 배율과 방어·업그레이드 계산](concepts/damage-armor.md)

업그레이드 단계 조회는 번호가 `46` 미만이면 [SC Upgrades Researched (0-45)](reference.md#game-e1c0)를 읽는다. `46` 이상이면 상한(`< 61`)이나 확장팩 여부를 보지 않고 [BW Upgrades Researched (46-60)](reference.md#game-1023c)의 `15 × p + (u − 46)` 위치에서 1바이트를 그대로 돌려준다.
- 플레이어당 간격이 15바이트라 `p = 0~3`(4인 이하)에 `u = 166~180`(15종)을 주면, P1~P8 원판 브루드워 업그레이드 칸 바로 뒤의 쓰이지 않는 P9~P12 칸 60바이트(전역 고정 주소 `0x58F3A4`~`0x58F3DF`)에 겹침 없이 하나씩 놓인다.
- 무기의 [Weapons.dat - Upgrade](reference.md#eud-6571d0)를 이 번호로 바꾸고 플레이어 칸에 `0~255`를 쓰면 그 무기만 독립 단계를 갖는다. 피해는 기본 피해 + [Weapons.dat - Upgrade Bonus](reference.md#eud-657678) × 단계다.

```eps
function bindWeaponUpgrade(weaponId, upgSlot) {
    if (weaponId >= MAX_WEAPONS) return 0;
    if (upgSlot < OOB_MIN || upgSlot > OOB_MAX) return 0;   // 166..180
    bwrite(WEAP_UPG_ADDR + weaponId, upgSlot);              // Weapons.dat - Upgrade
    bwrite(UI_REFRESH, 1);
    return 1;
}

function setWeaponUpgradeLv(player, upgSlot, lv) {
    if (player >= MAX_PLAYERS) return 0;                    // p = 0..3
    if (upgSlot < OOB_MIN || upgSlot > OOB_MAX) return 0;
    if (lv > 255) return 0;
    bwrite(0x58F32C + 15 * player + (upgSlot - 46), lv);    // BW_UPG_BASE(0x58F2FE) + 15*p + u
    bwrite(UI_REFRESH, 1);                                  // Selection Status Refresh Flag
    return 1;
}
```

### ② upgrades.dat을 안 보는 네 곳 — 추가 표를 맞출 필요가 없다
[Weapons.dat - Upgrade](reference.md#eud-6571d0)를 읽는 곳은 투사체 명중 피해, 근접·즉시 피해, 상태창 무기 툴팁, 상태창 무기 단계 숫자 네 곳이다. 네 곳 모두 번호를 단계 조회에만 넘기고 `upgrades.dat`은 한 번도 찾지 않는다.
- 무기 이름은 [Weapons.dat - Label](reference.md#eud-6572e0), 아이콘은 [Weapons.dat - Icon](reference.md#eud-656780)에서 무기 번호로 바로 찾고, 단계 숫자는 0~255를 그대로 글자로 찍는다.
- 그래서 방어 업그레이드([Units.dat - Armor Upgrade](reference.md#eud-6635d0))와 달리 다른 표를 미리 맞출 필요도, 아이콘 그림 범위를 벗어나 크래시가 날 위험도 없다.

### ③ 덮어쓰지 않는 공유 칸 — 같은 프레임에 쓰면 동기
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

P9~P12의 브루드워 업그레이드 칸은 보통 게임 진행 중 엔진이 덮어쓰지 않는다. [Weapons.dat - Upgrade](reference.md#eud-6571d0)와 단계 칸은 모두 모든 클라이언트가 공유하는 동기 상태라, 모든 클라이언트가 같은 프레임에 쓰면 전투 피해와 단계가 똑같이 맞는다. [Selection Status Refresh Flag](reference.md#eud-59723c) 쓰기만 그 창의 선택 상태창을 다시 그리는 로컬 처리다.

## 주의 사항
- **4인 이하 맵에서 P1~P4 무기에만 쓴다.** [Weapons.dat - Upgrade](reference.md#eud-6571d0)는 그 무기 종류 전체에 걸린다. `u = 166~180`에서 `p ≥ 4`(P5~P8)는 [BW Upgrade In Progress](reference.md#game-102f0) 비트 표와 바로 겹친다. 쓰면 정상 업그레이드 상태가 깨지고, P5~P8 유닛이 그 무기를 쏘면 연구 중 비트를 공격 단계로 잘못 읽는다.
- **P4의 마지막 칸은 중립 60번과 같이 쓴다.** `p = 3`, `u = 180` 칸은 중립(`p = 11`)의 업그레이드 `60`(없음) 칸과 겹친다. 중립 유닛이 [Weapons.dat - Upgrade](reference.md#eud-6571d0) `60`이고 [Weapons.dat - Upgrade Bonus](reference.md#eud-657678)가 0보다 큰 무기를 쓰는 맵이면, P4는 `u = 166~179`(14종)까지만 쓴다.
- **추가 피해 × 단계 × 공격 횟수는 32767 이하로 둔다.** 투사체 피해는 `추가 피해 × 단계`를 32비트로 계산하지만(핵 폭발 `5` 제외), 근접 피해는 하위 16비트 부호 없는 값으로 자르고 무기 툴팁의 보너스는 부호 있는 16비트로 찍는다. 이 범위 안에서만 전투 피해와 툴팁이 일치한다.
- **마우스를 올려 둔 툴팁은 늦게 바뀐다.** 갱신 플래그는 선택 중인 유닛의 단계 숫자를 바로 다시 그리지만, 커서가 아이콘 위에 머문 채 떠 있는 툴팁 문구는 커서가 아이콘을 벗어났다 다시 올라갈 때 새 단계로 바뀐다.
