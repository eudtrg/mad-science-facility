# 테란·저그 함대를 충전하는 비행 실드 배터리

## 영상 설명
남쪽에 사이언스 퍼실리티 모습의 급유기가, 깊은 우주 협곡 건너 북쪽에 실드가 깎인 배틀크루저·이륙한 스타포트·뮤탈리스크와 원판 레이스가 있다. 화면 안에 파일런은 없다. 화면 글씨는 급유기 에너지와 각 기체의 실드다.

- 급유기를 우클릭으로 협곡 너머 함대 쪽까지 날린다.
- 명령 카드의 실드 충전으로 함대 가운데를 찍으면 배틀크루저, 스타포트, 뮤탈리스크가 동시에 충전 광선을 받아 실드가 찬다. 같은 범위의 원판 레이스는 실드가 0 그대로다.
- `[J]`로 실드를 다시 비우고 `[K]`를 누르면 함대가 급유기를 따라와 다시 충전받는다.

## 개념
```
 실드 배터리(172) 네 칸                       충전받을 유닛 두 칸
   Graphics (Flingy ID) → 이륙 건물 flingy      Has Shields → 1
   Advanced Flags → 공중·이동·시전, 건물·전력 끔  Group Flags → 프로토스 비트만
   Elevation Level → 12
   Right-click Action → 1
        │                                          │
        ▼                                          ▼
 ① 날 수 있는 배터리 ── 이동·작업 애니메이션이 다 있는 flingy로 바꾼다
 ② 전력과 우클릭     ── 파일런 없이 켜져 있고, 우클릭 이동과 충전 명령이 살아 있다
 ③ 충전 판정         ── 실드 있음 + 프로토스 판정이면 원판 충전 광선이 그대로 나간다
```

### ① 날 수 있는 배터리 — 배터리 자체를 띄운다
→ 개념 카드: [flingy](concepts/flingy.md)

실드 충전 광역 탐색([Recharge Shields (Global)](reference.md#dat-orders-67))과, 따라가기에서 충전으로 넘어가는 흐름([Follow](reference.md#dat-orders-49) → [Recharge Shields (Unit)](reference.md#dat-orders-66))은 배터리 종류가 `172`로 고정돼 있다. 그래서 다른 유닛을 빌리지 않고 실드 배터리 자체를 날게 만든다.
- 배터리의 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)를 `107`(사이언스 퍼실리티 비행체)로 바꾼다.
- 비행 중 이동 애니메이션(걷기 `11`, 걷기→대기 `12`)과, 충전 보조 오더([Shield Battery Is Recharging](reference.md#dat-orders-68))가 부르는 작업 애니메이션(`19`, `20`)을 모두 갖춘 원판 스크립트는 398개 중 테란 이륙 건물 6종과 감염된 커맨드 센터까지 7종뿐이다. 이 7종 비행체만 써야 이동과 충전 중에 멈추거나 고인돌이 생기지 않는다.

### ② 전력과 우클릭 — 건물 비트를 끄면 생기는 구멍을 메운다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

배터리의 [Units.dat - Advanced Flags](reference.md#eud-664080)를 `0x4C200004`로 둬 건물·파일런 필요 비트를 끄고 공중·이동·주문 시전 비트를 켠다. 전력 갱신이 이 유닛을 건너뛰어 파일런 없는 전선에서도 꺼지지 않는다.
- 건물 비트가 꺼지면 명령 입력의 '지상 건물 전용 충전 우회'도 같이 꺼진다. 그러면 원판 우클릭 값 `0`이 이동과 충전 명령을 모두 버리므로 [Units.dat - Right-click Action](reference.md#eud-662098)을 `1`로 둔다.
- [Units.dat - Elevation Level](reference.md#eud-663150)을 `12`로 둬 공중 그림 층에 올리고 지상 충돌 비트를 끈다.

```eps
function enableAirborneTanker(flingyId) {
    if (isSafeTankerFlingy(flingyId) == 0) return 0;       // 이륙 건물 7종만
    if (hasValidFlingyDwordNeighbors() == 0) return 0;
    // (처음 한 번 원판 값 네 칸 백업)
    bwrite(UNITS_FLINGY_ID + 172, flingyId);
    dwwrite(UNITS_FLAGS + 172 * 4, 0x4C200004);            // 공중·이동·시전, 건물·전력 끔
    bwrite(UNITS_ELEVATION + 172, 12);
    bwrite(UNITS_RIGHTCLICK + 172, 1);
    return 1;
}
```

### ③ 충전 판정 — 실드와 프로토스 판정만 본다
→ 개념 카드: [현재 오더](concepts/current-order.md)

엔진의 충전 가능 검사는 대상의 [Units.dat - Has Shields](reference.md#eud-6647b0)와 프로토스 판정([Units.dat - Group Flags](reference.md#eud-6637a0), 저그 비트를 먼저 봄)을 모두 통과해야 한다.
- 테란·저그 대상의 실드 보유를 `1`로 켜고, 저그·테란 비트를 지운 뒤 프로토스 비트 `0x04`를 세운다.
- 그러면 2:1 에너지 전환과 원판 충전 광선([Recharge Shields (Unit)](reference.md#dat-orders-66) → [Harvesting Interrupted - Recharge Shields](reference.md#dat-orders-91))이 그대로 돈다.
- 이륙한 테란 스타포트([Lift Off (Building)](reference.md#dat-orders-72) → [Is Lifting Off](reference.md#dat-orders-74))는 지상 건물 비트가 꺼지고 이동 비트가 켜져 일반 공중 함대처럼 충전된다.
- 함대 쪽에 배터리를 목표로 한 [Follow](reference.md#dat-orders-49)를 걸면, 따라가기를 시작할 때 충전 조건을 보고 바로 [Recharge Shields (Unit)](reference.md#dat-orders-66)으로 넘겨 배터리까지 다가가 충전한다. 그때 배터리 에너지가 0이거나 실드가 가득하면 따라가기로 남아 충전하지 않는다.

```eps
function enableCrossRaceShieldTarget(uid) {
    if (uid >= 228 || uid == 73 || uid == 85) return 0;    // 인터셉터·스캐럽 제외
    const oldGroup = bread(UNITS_GROUPFLAGS + uid);
    bwrite(UNITS_HAS_SHIELD + uid, 1);
    bwrite(UNITS_GROUPFLAGS + uid, (oldGroup & 0xF8) | 0x04); // 프로토스 비트만
    return 1;
}
```

### 여섯 칸이 다 필요한 이유
- **비행체**를 빼면 원판 배터리 flingy(`64`)는 최고 속도가 0이라 못 움직이고, 스크립트(`183`)에 걷기 동작이 없어 이동 명령 즉시 고인돌이 생긴다.
- **특성 플래그**를 빼면 지상 건물로 생겨 움직이지 못하고, 파일런 밖에서 바로 꺼져 충전 버튼이 잠긴다.
- **고도**를 빼면 원판 `4`가 생성 때 지상 충돌 비트를 켜, 떠 있는 배터리가 지상 유닛 길을 막고 지형 아래층에 가려진다.
- **우클릭 동작**을 빼면 우클릭 이동과 실드 충전 명령이 모두 무시된다.
- **실드 보유**를 빼면 충전 판정 첫 단계에서 테란·저그 대상을 거부해 광역 탐색과 따라가기 충전이 모두 불발한다.
- **프로토스 비트**를 빼면 테란·저그 종족이 거부된다. 특히 저그 비트(`0x01`)를 지우지 않으면 저그 판정이 먼저 걸려 뮤탈리스크가 충전되지 않는다.

## 주의 사항
- **여섯 칸은 모든 플레이어와 그 유닛 종류 전체에 먹는다.** 프로토스 비트를 받은 테란·저그 유닛은 새로 생길 때 프로토스 보급(Psi)을 쓴다. 화면 밖 파일런 등으로 Psi 보급을 마련해 둔다.
- **배터리가 생기기 전에 바꾼다.** flingy·고도 값은 유닛이 생길 때 복사되므로 실드 배터리를 만들기 전에 설정한다.
- **비행체는 이륙 건물 7종만 쓴다.** `17`(감염된 커맨드 센터), `91`(배럭), `94`(커맨드 센터), `97`(팩토리), `107`(사이언스 퍼실리티), `110`(스타포트), `111`(엔지니어링 베이)이다. 일반 공중 유닛 flingy는 작업 애니메이션(`19`, `20`)이 없다. 또 실드 배터리부터 네 종류(`172`~`175`)의 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) 4바이트가 모두 209 미만인지 확인한다.
- **충전 대상에서 빼는 유닛이 있다.** 엔진이 막아 둔 인터셉터(`73`)와 스캐럽(`85`), 이동 애니메이션이 없는 시즈 모드 탱크(`30`)는 대상으로 정하지 않는다.
