# 강 건너 짓고 함대를 고치는 공병 레이스

## 영상 설명
강 남쪽에 레이스 한 기와 체력이 40%인 캐리어·뮤탈리스크·스카우트가 떠 있다. 화면 글씨는 세 기체의 체력이다.

- 레이스를 골라 기본 건설 메뉴에서 서플라이 디폿을 고르고 강 건너 북쪽 평지에 놓는다. 레이스가 물 위를 곧장 날아가 파란 빔으로 용접하며 건물을 올린다.
- 손상된 캐리어와 뮤탈리스크를 우클릭하면 공중에서 그대로 용접해 체력을 끝까지 채운다.
- 옆의 원판 스카우트는 우클릭해도 따라가기만 하고 체력이 그대로다.

## 개념
```
 ① 명령 카드     ── 레이스 카드에 SCV 원판 버튼 7칸 (이동·정지·공격·수리·기본 건설·고급 건설·건설 중단)
 ② 요구 조건     ── 건설·수리 오더와 테란 건물 12종의 "현재 유닛이 SCV"를 "레이스"로
        │
        ▼ 건물을 놓을 때
 ③ 공중 건설자   ── 땅으로 닿는지 보는 검사를 건너뛴다 · 타일 건설 가능 검사는 그대로
 ④ 용접 동작     ── 프로브 iscript로 바꿔 작업 동작에서 빔을 쏜다
        │
        ▼ 수리할 때
 ⑤ 수리 대상     ── 손상 · 수송 중 아님 · 완성 · 기계 · 테란 판정만 본다 (공중 여부는 안 본다)
```

### ① 명령 카드 — SCV 버튼을 그대로 옮긴다
→ 개념 카드: [명령 카드](concepts/button-set.md)

레이스 버튼 배열에 SCV 원판 버튼 7칸(이동, 정지, 공격, 수리, 기본 건설, 고급 건설, 건설 중단)을 옮겨 적고, [s_button Offset](reference.md#eud-5187e8)의 레이스 줄 버튼 수를 `7`로 둔다. [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 쓰면 바로 다시 그린다.
- 보일 조건과 누를 때 동작이 SCV 원판 값 그대로라 조건 판정, 건물 고르기, 배치 미리보기, 동기 패킷이 원판과 똑같이 돈다.
- [Units.dat - Right-click Action](reference.md#eud-662098)을 `5`(일꾼)로 두면 손상된 기계 유닛 우클릭은 수리가, 짓다 만 테란 건물 우클릭은 건설 재개가 된다.

### ② 요구 조건 — 피연산자 한 워드만 바꾼다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)

짓고 고칠 수 있는지를 정하는 데에는 유닛 번호를 직접 비교하는 코드가 없다. [Order Req Data](reference.md#eud-514cf8)와 [Unit Reqs data](reference.md#eud-514178)의 "현재 유닛이 SCV" 블록만이 SCV를 고른다. 짓는 동안 다른 명령을 막아 주는 것은 SCV(`7`)뿐이라, 레이스는 짓는 중에 우클릭이나 이동 명령을 받으면 짓기가 끊긴다.
- [Build (SCV)](reference.md#dat-orders-30), [Is Building (SCV)](reference.md#dat-orders-33), [Repair Unit (SCV)](reference.md#dat-orders-34), [Repair Unit (Obscured)](reference.md#dat-orders-35)의 오더 요구 조건과 테란 건물 12종(`106`~`125`)의 유닛 요구 조건에서 피연산자 `7`(SCV)만 `8`(레이스)로 바꾼다.
- 블록 앞뒤 구조와 길이는 그대로라 엔진이 미리 계산해 둔 요구 조건 위치도 그대로 맞는다.

```eps
function initAirEngineer() {
    writeEngineerButtons();                                   // SCV 버튼 7칸
    orderReqHits = swapReqBuilder(ORDER_REQ_START, ORDER_REQ_END, 30, 35, SCV_UID, WRAITH_UID);
    unitReqHits = swapReqBuilder(UNIT_REQ_START, UNIT_REQ_END, 106, 125, SCV_UID, WRAITH_UID);
    if (orderReqHits == 0 || unitReqHits == 0) return 0;
    dwwrite(IMAGES_ISCRIPT + IMG_WRAITH * 4, SCR_PROBE);      // 프로브 iscript
    bwrite(UNITS_AIR_WPN + WRAITH_UID, WPN_NONE);             // 공중 무기 없음
    bwrite(UNITS_RCLICK + WRAITH_UID, RCLICK_WORKER);         // 우클릭 = 일꾼
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);            // 카드 다시 그리기
    return 1;
}
```

### ③ 공중 건설자 — 땅으로 닿는지 묻지 않는다
건물 배치 판정은 건설자가 정해져 있으면 먼저 "이 건설자가 땅으로 그 타일까지 갈 수 있나"를 묻는다. 건설자가 공중이면 이 경로 검사를 통째로 건너뛴다.
- 타일마다 건설 가능 여부를 보는 지형 검사는 남아 있어서 물 위에는 여전히 못 짓는다.
- 그래서 지상 SCV로는 닿을 수 없는 강 건너 평지만 공중 건설자에게 새로 열린다.

### ④ 용접 동작 — 프로브 iscript를 빌린다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

레이스 원판 iscript는 작업 동작 칸이 비어 있다(시작 위치 `0`). 그대로 건설이나 수리를 시키면 고인돌(빈 동작을 읽어 생기는 바위 그림)이나 멈춤이 날 수 있다.
- 레이스 이미지(`243`)의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 같은 1프레임 구조인 프로브 iscript(`156`)로 바꾸면 작업 동작에서 파티클 빔을 쏘며 용접한다.
- 프로브 iscript는 공중 공격 동작이 비어 있다. 레이스의 [Units.dat - Air Weapon](reference.md#eud-6616e0)을 `130`(없음)으로 둬 그 동작이 불릴 길을 막는다.

### ⑤ 수리 대상 — 공중인지는 보지 않는다
수리 오더는 대상이 손상됐는지, 수송 중이 아닌지, 완성됐는지, 기계 특성([Units.dat - Advanced Flags](reference.md#eud-664080) `0x40000000`)이 있는지, 종족 판정이 테란인지만 본다. 시전자와 대상 어느 쪽도 공중 여부를 보지 않아서 공중 레이스가 공중 함대를 고친다.
- 종족 판정은 [Units.dat - Group Flags](reference.md#eud-6637a0)를 저그(`0x01`), 프로토스(`0x04`), 테란(`0x02`) 순서로 읽는다. 테란 비트를 켜면서 나머지 두 비트를 꺼야 한다.
- 캐리어와 스카우트는 원판에 이미 기계 특성이 있어서, 둘을 가르는 것은 종족 그룹 한 칸이다. 뮤탈리스크는 기계 특성도 켠다.

```eps
function makeRepairable(uid) {
    if (uid >= 228) return 0;
    const fAddr = UNITS_FLAGS + uid * 4;
    dwwrite(fAddr, dwread(fAddr) | 0x40000000);       // 기계 특성
    const g = bread(UNITS_GROUP + uid);
    bwrite(UNITS_GROUP + uid, (g & ~5) | 2);          // 저그·프로토스 끄고 테란만
    return 1;
}
```

## 주의 사항
- **바꾸는 데이터는 맵 전체가 같이 쓴다.** 버튼 배열, 요구 조건 표, Images.dat, Units.dat가 모든 플레이어와 그 유닛 종류 전체에 먹는다. 레이스와 수리 대상이 나오기 전에 `onPluginStart()`에서 한 번 초기화한다.
- **SCV는 건설과 수리를 잃는다.** 요구 조건 블록에 '또는' 조건을 끼울 자리가 없어 피연산자를 바꾸므로, 같은 맵의 모든 SCV는 테란 건물을 짓거나 수리할 수 없다. 애드온은 원래 SCV 블록이 아니라 영향이 없다.
- **영웅 레이스도 같이 바뀐다.** 레이스와 영웅 레이스(`21`)는 버튼 배열을 같이 써서 둘 다 클로킹 버튼 대신 공병 버튼을 갖는다. 레이스는 공중 공격을 할 수 없고, iscript를 바꿔서 그림자 모양도 프로브 것이 된다.
- **캐리어와 뮤탈리스크는 모든 플레이어에서 테란 인구를 쓴다.** 테란 보급이 없는 프로토스·저그 플레이어는 이 두 유닛을 뽑을 수 없다. 뮤탈리스크는 체력 재생은 그대로지만 락다운 같은 기계 유닛 대상 기술에 걸린다.
- **수리 속도는 대상이 생길 때의 건설 시간으로 정해진다.** 캐리어처럼 건설 시간이 긴 유닛은 원판 그대로면 수리가 아주 느리다. 시연처럼 생성 전에 [Units.dat - Build Time](reference.md#eud-660428)을 줄인다. 수리 비용은 원판대로 대상 가격 비율만큼 광물과 가스가 빠진다.
