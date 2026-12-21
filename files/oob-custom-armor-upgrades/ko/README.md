# 유닛마다 따로 두는 방어 업그레이드

## 영상 설명
가운데 P1 마린에 새 방어 업그레이드(키틴질 아이콘)를 붙이고, 왼쪽 파이어뱃·가운데 P1 마린·오른쪽 P2 마린을 피해 30 드라군이 한꺼번에 쏜다.

- 가운데 마린을 선택하면 상태창에 새 아이콘과 이름, 단계 숫자가 뜬다. 단계 25에서 파이어뱃은 29, 가운데 P1 마린은 5, P2 마린은 30이 깎인다.
- 단계를 100·255로 올리면 가운데 마린은 한 대에 0.5만 깎인다. 선택한 채로 아이콘을 다른 그림으로 바꿔도 바로 바뀐다.
- 단계를 0으로 되돌리면 가운데 마린도 다시 30씩 깎인다.

## 개념
```
 Units.dat - Armor Upgrade = u (126~155, 범위 밖 번호)
        │
        ├─▶ ① 방어 단계  BW 업그레이드 표를 15 × p + (u − 46) 에서 1바이트 읽음
        │                → 전투 경감(기본 방어 + 단계, 최대 510) · 상태창 단계 숫자
        │
        └─▶ ② 아이콘·이름  상한 검사 없이 2바이트씩 색인
                          → 게임 중 아무도 안 읽는 Race · Brood War Flag 칸에 정확히 포개짐
        │
 ③ 쓸 수 있는 번호 대역 ── 실제 플레이어 칸·중립 60번·연구 진행 표를 피한다
```

### ① 방어 단계 — 범위 밖 번호로 빈 업그레이드 칸을 읽는다
→ 개념 카드: [피해 배율과 방어·업그레이드 계산](concepts/damage-armor.md)

브루드워 업그레이드 단계 조회는 업그레이드 번호 상한(`< 61`)을 검사하지 않는다. 플레이어 `p`, 번호 `u`에 대해 [BW Upgrades Researched (46-60)](reference.md#game-1023c) 표의 `15 × p + (u − 46)` 위치에서 1바이트를 부호 없이 읽는다. 이 값이 전투 피해 경감(기본 방어력 + 단계, 최대 255 + 255 = 510)과 상태창 단계 숫자(`0~255`)에 그대로 쓰인다.
- 유닛 종류의 [Units.dat - Armor Upgrade](reference.md#eud-6635d0)를 `126~155` 중 하나로 바꾸면, 그 유닛은 쓰이지 않는 플레이어 칸을 자기 방어 단계로 읽는다. 원판 방어 업그레이드 7종과 그 연구 단계는 그대로다.
- 단계를 쓴 뒤 [Selection Status Refresh Flag](reference.md#eud-59723c)에 `1`을 쓰면 선택 중인 유닛의 아이콘·단계·툴팁이 바로 다시 그려진다.

```eps
function setCustomArmorLv(p, u, lv) {
    if (p >= MAX_PLAYERS) return 0;                 // p = 0..5
    if (u < OOB_MIN || u > OOB_MAX) return 0;       // u = 126..155
    if (15 * p + u > MAX_SLOT_OFF) return 0;        // 15p + u <= 224
    if (lv > 255) return 0;
    bwrite(BW_UPG_BASE + 15 * p + u, lv);
    bwrite(UI_REFRESH_ADDR, 1);                     // Selection Status Refresh Flag
    return 1;
}
```

### ② 아이콘·이름 — 읽히지 않는 두 칸에 먼저 써 둔다
상태창의 방어 아이콘 조회와 마우스를 올렸을 때의 이름 조회도 업그레이드 번호 상한 없이 2바이트씩 색인한다. 32비트 클라이언트의 메모리 배치에서 `u = 126~155`(30종, 60바이트)의 두 조회가 각각 [Upgrades.dat - Race](reference.md#eud-655bfc)(61바이트)와 [Upgrades.dat - Brood War Flag](reference.md#eud-655b3c)(61바이트) 안에 정확히 포개진다. 두 칸은 엔진이 게임 중 한 번도 읽지 않는다.
- 그래서 [Upgrades.dat - Race](reference.md#eud-655bfc)의 `2 × (u − 126)` 자리에 아이콘 번호(`0~389`)를, [Upgrades.dat - Brood War Flag](reference.md#eud-655b3c)의 같은 자리에 이름 문자열 번호(`1~1539`)를 쓰면 그대로 상태창에 뜬다.
- 상태창 아이콘 렌더러는 아이콘 번호 상한을 보지 않고 `번호 × 16` 위치를 바로 읽는다. 원판 Race 칸의 바이트 쌍(예: `u = 145`에서 `514`, `u = 155`에서 `771`)을 그대로 읽으면 바로 크래시가 난다. [Units.dat - Armor Upgrade](reference.md#eud-6635d0)를 바꾸기 전에 유효한 아이콘부터 써 둔다.
- 이름 조회는 내부에서 `< 1539` 경계를 검사하므로 그 안의 번호면 원하는 방어 이름이 뜬다.

```eps
function initCustomArmor(uid, u, iconId, lblId) {
    if (uid >= 228) return 0;
    if (u < OOB_MIN || u > OOB_MAX) return 0;
    if (iconId > MAX_ICON_ID) return 0;                          // 0..389
    if (lblId < MIN_LABEL_ID || lblId > MAX_LABEL_ID) return 0;  // 1..1539
    const off = (u - OOB_MIN) * 2;
    wwrite(UPG_RACE_ADDR + off, iconId);   // Upgrades.dat - Race 자리에 아이콘 먼저
    wwrite(UPG_BW_ADDR + off, lblId);      // Upgrades.dat - Brood War Flag 자리에 이름
    bwrite(UNIT_ARMOR_UPG_ADDR + uid, u);  // 그다음 Units.dat - Armor Upgrade 연결
    bwrite(UI_REFRESH_ADDR, 1);
    return 1;
}
```

### ③ 쓸 수 있는 번호 대역 — 인원 수에 따라 갈린다
1바이트 번호로 실제 플레이어 `P1~PN`의 브루드워 업그레이드 칸을 피하려면 `46 + 15N ≤ u ≤ 240 − 15N`이어야 한다. 또 `15 × p + u`가 225면 중립 플레이어의 60번 업그레이드 칸, 226부터는 [BW Upgrade In Progress](reference.md#game-102f0) 표라서 `15 × p + u ≤ 224`를 지킨다.
- 6인 맵: `u = 136~149`(14종). `p`는 6인 제한으로 `0~5`만 받는다.
- 5인 이하 맵: `u = 126~140`(15종, 중립 칸을 건드리지 않음).
- 1인 맵: `u = 126~155`(30종).

## 주의 사항
- **32비트 메모리 배치에 기댄다.** 전투 방어력 쪽은 한 구조체 안이라 어디서나 같지만, 상태창 아이콘·이름이 빈 칸에 포개지는 것은 32비트 클라이언트 전역 배열이 붙어 있는 배치에 달려 있다. 64비트 클라이언트에서 정렬 여백이나 배치 순서가 다르면 아이콘 조회가 엉뚱한 값을 읽어 그 창만 크래시가 날 수 있다. 32비트와 64비트가 섞인 환경에서는 직접 확인하기 전에 쓰지 않는다.
- **아이콘을 먼저, 연결은 나중에 쓴다.** [Units.dat - Armor Upgrade](reference.md#eud-6635d0)는 그 유닛 종류 전체(모든 플레이어)에 걸린다. 반드시 [Upgrades.dat - Race](reference.md#eud-655bfc)(`0~389`)와 [Upgrades.dat - Brood War Flag](reference.md#eud-655b3c)(`1~1539`)부터 쓰고 연결한다. 아이콘 390 이상은 크래시이고, `u = 156` 이상은 배열 끝 여백을 넘으므로 막는다.
- **`15 × p + u`는 224를 넘기지 않는다.** 225는 중립 60번 칸, 226부터는 연구 진행 표다. 예를 들어 `p = 5`면 `u`는 149까지만 쓴다.
- **울트라리스크·토라스크는 253에서 멈춘다.** 브루드워 모드([Is Expansion](reference.md#game-10350)이 0이 아님)에서 원판 울트라리스크(`39`)는 업그레이드 52(키틴질 장갑) 연구 시, 토라스크(`48`)는 기본으로 방어 보너스에 `+2`가 8비트로 더해진다. 단계가 254 이상이면 `0`·`1`로 감기므로 253 이하로 묶는다.
