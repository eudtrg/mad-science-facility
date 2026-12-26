# 기갑이 스스로 찾아가는 SCV 정비소

## 영상 설명
- `[J]`: 전선의 배틀크루저, 골리앗, 마린 네 기를 태운 드랍십이 피해를 입는다. 드랍십은 전선에 마린을 먼저 내리고, 다친 부대가 공터의 SCV 정비소로 날아가거나 걸어간다. SCV가 광물·가스를 쓰며 용접해 체력을 다 채우자 부대가 전선으로 돌아간다.
- `[K]`: 수리하던 주력 SCV가 쓰러지자 옆에서 기다리던 예비 SCV가 바로 용접을 이어받는다. 수리 중인 기계 유닛이 격추돼도 루프가 흔들리지 않는다.
- `[L]`: 동쪽에 정비소를 하나 더 열자, 서쪽과 동쪽의 다친 부대가 각자 가장 가까운 정비소로 나뉘어 간다.

## 개념
```
 AI 스크립트 꼬리   [04 24] start_areatown · stop      [26 24] move_dt · stop
        │ "PB3F" 시작 위치를 잠깐 꼬리로 → RunAIScriptAt → 같은 틱에 원복
        ▼
 ① 공터 정비소   ── 건물 없는 로케이션의 SCV에 타운 일꾼 AI, 다음 프레임 오더 156
 ② 한 틱 위장    ── 프레임 T  : 기계 유닛을 다크 템플러로 바꾸고 move_dt 예약
                    프레임 T+1: AI 단계가 군사 AI와 전선을 묶음 → 원래 종류로
        │
        ▼ 이후 트리거 없이 엔진이 돈다
 ③ 정비 순환     ── 피해 → (드랍십은 하차) → 가까운 정비 SCV 따라가기 → 용접 → 전선 복귀
```

### ① 공터 정비소 — 건물 없이 타운 일꾼 AI를 붙인다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)

[AIScript pointer](reference.md#eud-68c104)가 가리키는 버퍼 꼬리에 2바이트 루틴 두 개를 적는다. `04 24`(`start_areatown`, `stop`)와 `26 24`(`move_dt`, `stop`)다. 실행할 때마다 `PB3F` 시작 위치를 꼬리 쪽으로 바꾸고 같은 틱에 되돌린다. 그래서 [Player Type](reference.md#player-08)이 사람(`2`)인 테란 슬롯 그대로 돌아간다.
- 해안·물·절벽에서 4타일(128픽셀) 넘게 떨어진, 건물과 커맨드 센터가 하나도 없는 공터에 로케이션을 잡고 SCV(예비 SCV 포함)를 둔다. 이 로케이션에 `04 24`를 `RunAIScriptAt`으로 돌리면 안의 SCV들에 정식 일꾼 AI가 붙는다.
- 바로 다음 프레임 트리거 실행 초입에 SCV의 [Main Order ID](reference.md#cunit-4d)를 [Script (Computer)](reference.md#dat-orders-156)로 한 번 바꾼다. 첫 SCV가 그 타운의 수리 담당 자리 하나를 잡고, 반경 2048픽셀 안에서 자기를 찾아온 다친 기계 유닛을 고친다.
- 같은 타운의 예비 SCV는 본진 건물이 없어 광물을 캐러 떠나지 않고 기다리다, 주력 SCV가 죽어 자리가 비면 이어받는다. 예비 SCV는 10프레임쯤 뒤에 활성화하면 주력 순서가 확실히 정해진다.
- 정비소를 여러 곳 두려면 로케이션마다 `04 24`를 따로 돌린다. 그래야 정비소마다 자기 수리 담당 자리를 갖는다.

```eps
function activateRepairScv(scv) {
    if (isAliveUnit(scv) == 0) return 0;
    if (wread(scv + 0x64) != UID_SCV) return 0;
    bwrite(scv + 0x4D, ORDER_COMPUTER_AI);   // 156
    bwrite(scv + 0x4E, 0);
    bwrite(scv + 0x54, 0);
    bwrite(scv + 0x85, 0);
    return 1;
}
```

### ② 한 틱 위장 — 다크 템플러인 척 군사 AI를 받는다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

`move_dt`는 그 플레이어의 다크 템플러에게 군사 AI를 붙이는 명령이다. `RunAIScriptAt`은 부른 틱이 아니라 다음 프레임 AI 단계에서 바이트코드를 읽으므로, 종류를 한 프레임 동안 바꿔 둬야 한다.
- 대상은 테란([Units.dat - Group Flags](reference.md#eud-6637a0) `0x02`)이고 기계([Units.dat - Advanced Flags](reference.md#eud-664080) `0x40000000`)이며 건물·애드온·일꾼이 아닌 유닛이다. 배틀크루저, 골리앗, 드랍십 등이다.
- **프레임 T**: [Status Flags](reference.md#cunit-dc)에 무적 `0x04000000`을 켜고, [Main Order Timer](reference.md#cunit-54)와 [Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)을 `15`로 묶어 위장 중 근접 공격이 잘못 나가지 않게 한 뒤, [Unit Type](reference.md#cunit-64)을 다크 템플러(`61`)로 바꾸고 전선 로케이션으로 `26 24`를 예약한다.
- **프레임 T+1**: 프레임 맨 앞 AI 단계에서 군사 AI와 전선 지역이 묶인다. 이어 트리거 실행 초입에서 원래 종류로 되돌리고 무적을 끄고, 다크 템플러로 있던 동안 생긴 [Shield Points](reference.md#cunit-60)를 `0`으로 지운다.
- 같은 프레임 안에서 바꿨다 되돌리면 AI 단계가 원래 종류를 봐서 붙지 않는다. 한 프레임을 걸쳐야 정확히 붙는다.

```eps
function beginAttachMilitaryAi(u, frontLoc) {      // 프레임 T
    var owner = bread(u + 0x4C);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | ST_INVINCIBLE);
    bwrite(u + 0x54, 15);
    bwrite(u + 0x55, 15);
    bwrite(u + 0x56, 15);
    wwrite(u + 0x64, UID_DT);                       // 61
    return launchTailAt(owner, offMoveDt, frontLoc);
}

function finishAttachMilitaryAi(u, origUid) {      // 프레임 T+1 초입
    wwrite(u + 0x64, origUid);
    dwwrite(u + 0xDC, dwread(u + 0xDC) & ST_CLEAR_INVINCIBLE);
    dwwrite(u + 0x60, 0);                           // 보호막 잔여치 지우기
    bwrite(u + 0x54, 0);
    return 1;
}
```

### ③ 정비 순환 — 하차, 회항, 용접, 복귀
→ 개념 카드: [현재 오더](concepts/current-order.md)

이후에는 이동이나 수리를 시키는 트리거 없이 엔진 루프만으로 돈다.
- 군사 AI가 붙은 기계 유닛은 교전 중이 아닐 때 다치면 [Script (Computer)](reference.md#dat-orders-156)에서 가장 가까운 타운 수리 담당 SCV를 찾아 [Follow](reference.md#dat-orders-49)로 간다.
- 승객을 태운 드랍십은 먼저 [Unload Unit (Transport)](reference.md#dat-orders-111)로 전선에 다 내린 뒤 빈 몸으로 간다.
- 정비 SCV는 그 유닛의 [Order Target Unit](reference.md#cunit-5c)이 자기이고 같은 보행 구역에 있을 때만 [Repair Unit (SCV)](reference.md#dat-orders-34)로 용접한다. 서로가 서로를 목표로 잡는 양방향 결합이고, 실제 광물·가스가 깎인다.
- 체력이 다 차면(화면 표시 체력 올림 `(hp + 255) / 256`이 최대치) 둘 다 [Script (Computer)](reference.md#dat-orders-156)로 돌아가고, 군사 AI가 [Attack Move](reference.md#dat-orders-14)로 부대를 전선에 돌려보낸다. 무기가 없는 드랍십은 [Attack Move](reference.md#dat-orders-14)나 [Ignore (Normal)](reference.md#dat-orders-6)로 돌아간다.

## 주의 사항
- **꼬리 버퍼와 `PB3F` 헤더는 모든 플레이어가 같이 쓴다.** 헤더는 부른 직후 같은 틱에 되돌리고, 모든 함수는 로컬 분기 밖에서 모든 클라이언트가 같은 프레임에 부른다. 포인터 값은 위치 계산과 `0` 검사에만 쓴다.
- **정비소는 물·절벽·우주 공허에서 4타일 넘게 띄운다.** [Follow](reference.md#dat-orders-49)는 공중 유닛을 SCV 바깥 96픽셀 안에 세운다. SCV가 물이나 절벽에서 2타일 안에 있으면 배틀크루저·드랍십이 물 위에 서서 보행 구역이 어긋나 영영 수리가 안 된다. 정비소 안에는 맵 리빌러를 포함해 건물을 하나도 두지 않는다.
- **광물·가스를 0으로 말리지 않는다.** 자원이 0이면 수리가 15프레임마다 끊기고, 자원이 다시 들어오면 저절로 이어진다.
- **진짜 다크 템플러가 있는 플레이어에게는 쓰지 않는다.** `26 24`는 그 플레이어의 일반 다크 템플러(`61`)와 영웅 다크 템플러(`74`) 모두에게 군사 AI를 붙인다. 둘 중 한 기라도 있으면 위장 부착을 거부하고, P9~P12(플레이어 번호 8 이상)도 모든 꼬리 호출 입구에서 거부한다.
- **예비 SCV가 이어받기까지 최대 18프레임 걸린다.** 수리 담당을 18프레임마다 한 번 판단하므로, 주력 SCV가 죽은 직후 그만큼은 수리가 비어 있다.
- **전역 유닛 표는 바꾸지 않는다.** 위장은 유닛 한 기의 칸만 한 프레임 바꾸고, 사람 슬롯도 그대로다. 두 창 멀티플레이에서 어긋나지 않았다.
