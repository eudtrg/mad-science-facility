# 발키리가 까는 은폐 공중 기뢰

## 영상 설명
가운데에 한 칸 폭의 우주 협곡이 세로로 있고, 서쪽 갑판에 발키리가 있다.

- 발키리 명령 카드에 기뢰 버튼(`[I]`)이 뜨고, 협곡 위 상공에 기뢰를 깔 때마다 화면 위 탄창 수가 줄어든다. 깔린 기뢰는 은폐된 채 떠 있다.
- `[K]`: 동쪽에서 적 비행 편대가 들어오면 기뢰가 스스로 날아가 들이받고 터진다. 스테이시스면 편대가 얼어붙고, EMP면 스카웃 보호막이 사라지고, 적 범위 피해면 레이스가 떨어진다. 발키리 탄창도 다시 채운다.
- `[J]`: 탄두가 스테이시스 → EMP → 인스네어 → 마엘스트롬 → 적 범위 피해 차례로 바뀐다.

## 개념
```
 ① 버튼과 탄창 빌리기 ── 벌처 카드 + 기술 사용 조건 + 진짜 탄창
        │  [I] 클릭 → 부설 오더
        ▼
 ② 협곡 위 부설, 공중 대기 ── 지형 검사 끄기 · 기뢰를 은폐 비행체로 · 매설 대신 Guard
        │  적 비행 유닛이 탐지 거리에 들어오면
        ▼
 ③ 돌진과 기폭     ── 공격 오더 = 감염된 테란 돌진 → 표적에 붙은 뒤 시전 무기 W6 발사
                       W6 탄두 종류만 바꾸면 다른 마법 탄두
```

### ① 버튼과 탄창 빌리기 — 발키리에게 벌처 기뢰를 준다
→ 개념 카드: [명령 카드](concepts/button-set.md) · [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

기뢰 버튼은 명령 카드, 기술 사용 가능 여부, 기술 사용 조건 세 곳이 모두 맞아야 켜진다.
- **카드**: [s_button Offset](reference.md#eud-5187e8)의 벌처 줄 12바이트를 발키리 줄에 그대로 복사한다. 벌처 카드의 7번 칸에 기뢰 버튼이 있다. 복사한 뒤 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 바로 다시 그린다.
- **기술**: 그 플레이어의 Spider Mines(기술 3) 칸을 [SC Technologies Available (0-23)](reference.md#game-dd34)과 [SC Technologies Researched (0-23)](reference.md#game-de54) 모두 `1`로 둔다.
- **사용 조건**: [Tech Use Req Data](reference.md#eud-514a48) 안의 Spider Mines 항목 `[벌처, 또는, 현재 유닛이, 영웅 벌처]`에서 마지막 영웅 벌처(`0x0013`) 칸을 발키리(`0x003A`)로 바꾼다. 위치는 표를 훑어 찾는다.
- **탄창**: 조건 끝의 "기뢰가 1 이상 남음" 검사는 그대로 남으므로 진짜 탄창이 있어야 한다. 탄창 칸 [Vulture - Spider Mines](reference.md#cunit-c0)는 유닛 종류마다 뜻이 다른 공용 칸이라, 발키리인 채로 쓰면 기뢰 수로 읽히지 않는다. 같은 트리거 안에서 [Unit Type](reference.md#cunit-64)을 벌처로 잠깐 바꿔 쓰고 되돌리면, 엔진이 부설할 때마다 줄이고 0이 되면 버튼을 끈다.

```eps
function loadSkyMineMagazine(u, count) {
    const origUid = wread(u + 0x64);
    if (origUid != 58) return 0;     // 발키리만
    wwrite(u + 0x64, 2);             // 벌처로 잠깐
    bwrite(u + 0xC0, count);         // Vulture - Spider Mines
    wwrite(u + 0x64, origUid);       // 같은 트리거 안에서 되돌림
    return 1;
}
```

### ② 협곡 위 부설과 공중 대기 — 기뢰를 은폐 비행체로 띄운다
- 원판 부설 오더 [Place Spider Mine](reference.md#dat-orders-132)은 부설 지점이 걸을 수 있는 땅인지를 기술 칸을 통해 본다. 이 오더의 [Orders.dat - Energy Technology](reference.md#eud-664e00)를 `44`(기술 없음)로 바꾸면 우주 협곡 위에도 깔린다. [Orders.dat - Dat Requirement Offset](reference.md#eud-665580)은 일반 공격과 같은 `173`으로 둬서 부설 명령 검증을 통과시킨다.
- 스파이더 마인(13)의 [Units.dat - Advanced Flags](reference.md#eud-664080)에 `0x00000004`(비행체)와 `0x00400000`(늘 은폐)을 더하고, [Units.dat - Elevation Level](reference.md#eud-663150) `16`, [Units.dat - Movement Flags](reference.md#eud-660fc8) `0xC5`로 공중에 띄운다.
- 기뢰는 원래 태어나자마자 매설 오더 [Script (Spider Mine)](reference.md#dat-orders-20)로 들어가는데, 그대로 두면 60프레임쯤 뒤 파묻히며 높이가 1로 내려가고 공중 표적은 거른다. [Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Human Init Action](reference.md#eud-662268)·[Units.dat - Idle Order](reference.md#eud-664898) 세 칸을 [Guard (Normal)](reference.md#dat-orders-2)(`2`)로 바꾸면 공중에 뜬 채 경계 상태로 남는다.

### ③ 돌진과 기폭 — 감염된 테란의 돌진에 마법 탄두를 붙인다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

은폐 유닛이 자동 공격을 참는 검사는 고스트 계열만 본다. 그래서 늘 은폐된 기뢰도 공중 무기와 탐지 거리만 있으면 적 비행 유닛을 스스로 잡는다.
- **포착**: 기뢰의 [Units.dat - Air Weapon](reference.md#eud-6616e0)을 `6`(Spider Mines 무기), [Units.dat - Seek Range](reference.md#eud-662db8)와 [Units.dat - Sight Range](reference.md#eud-663238)를 `6`타일로 두고, 무기 6의 [Weapons.dat - Target Flags](reference.md#eud-657998)를 `3`(공중·지상)으로 넓힌다.
- **돌진**: 기뢰의 [Units.dat - Attack Unit Order](reference.md#eud-663320)를 `134`([Attack Unit (Infested Terran)](reference.md#dat-orders-134))로 둔다. 기뢰가 스스로 적을 찾아 돌진하는 데는 이 칸이면 된다. 플레이어가 기뢰로 직접 공격을 찍게 하려면 [Order Req Data](reference.md#eud-514cf8) 안의 오더 134 항목에서 감염된 테란(`0x0032`) 칸을 스파이더 마인(`0x000D`)으로 바꾼다. 기뢰는 자기 비행 속도(16픽셀/프레임)로 표적에 돌진한다.
- **기폭**: 표적에 붙으면(간격 4픽셀 안) 기폭 애니메이션이 현재 오더의 시전 무기를 쏜다. 오더 134의 [Orders.dat - Targeting](reference.md#eud-665880)을 `6`으로 둔다. 무기 54(감염된 테란 자폭)의 [Weapons.dat - Splash Outer Radius](reference.md#eud-657780)는 원판 값 `60` 그대로 둔다.
- **탄두**: 무기 6의 [Weapons.dat - Effect](reference.md#eud-6566f8)만 바꾸면 같은 기뢰가 다른 탄두로 터진다. `12` 스테이시스, `8` EMP, `10` 인스네어, `22` 마엘스트롬, `3` 적 범위 피해. 경기 중 언제든 바꿀 수 있다.

## 주의 사항
- **고친 표는 모든 플레이어가 같이 쓴다.** 스파이더 마인, 무기 6, 오더 132·134 관련 칸이 전부 전역이라, 벌처가 까는 기뢰도 모두 은폐 공중 기뢰로 바뀌고 같은 탄두로 터진다. 영웅 벌처(짐 레이너)는 기뢰 버튼 조건에서 빠진다.
- **오더 134 항목을 바꾸면 감염된 테란은 직접 돌진 명령을 못 받는다.**
- **탄두 종류는 고른 다섯 개만 쓴다.** `19`·`20`·`23`이나 `25` 이상은 기폭하는 순간 게임이 꺼지므로 `setSkyMineWarhead()`가 거부한다. 적 범위 피해(`3`)는 폭발형 125라 소형(뮤탈리스크)에는 절반만 들어가고 대형(레이스)은 한 방에 떨어진다. 마엘스트롬은 생체 유닛에만 걸린다.
- **탄창을 읽고 쓰는 종류 바꾸기는 한 트리거 안에서 끝낸다.** 발키리가 아닌 유닛에는 `loadSkyMineMagazine()`이 `0`을 돌려준다.
- 기뢰는 터지는 순간 사라진다. 늘 은폐 상태라 상대는 탐지기가 없으면 보지도 공격하지도 못한다.
