# 기계까지 치료하는 아콘·고스트 힐러

## 영상 설명
- 아콘과 고스트가 스스로 다친 아군을 찾아가 불붙은 시즈 탱크, 골리앗, 드라군을 치료한다. 생체 비트를 켜지 않은 벌처는 옆에 있어도 그대로다. 화면 글씨에서 아콘 에너지가 줄어든다.
- 다크 아콘은 제자리에 선 채 다가온 아군을 한 기씩 치료한다. 탱크를 다 고친 뒤 드라군으로 넘어간다.
- 벌처에 생체 비트를 켜자, 아콘 혼자 벌처에게 힐 무브로 다가가 끝까지 치료한다.

## 개념
```
 ① 기술 사용 조건 풀기 ── 힐링 사용 조건 두 칸을 "브루드워 유닛이면 통과"로 바꾼다
        │                  메딕 오더 175~178에는 시전자가 메딕인지 보는 곳이 따로 없다
        ▼
 ② 힐러 준비          ── 에너지 비트·에너지·복귀 오더를 주고 자동(175)·힐 무브(177)·고정(178)을 건다
        │
        ▼ 치료 대상 고르기
 ③ 생체 비트          ── 기계·프로토스 지상 유닛에 생체 비트를 켜면 치료 대상이 된다
 ④ 애니메이션 가드    ── 치료 오더가 부르는 애니메이션이 없는 이미지는 바위가 생기므로 막는다
```

### ① 기술 사용 조건 풀기 — 메딕이 아니어도 힐링을 쓰게 한다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)

메딕 대기([Idle (Medic)](reference.md#dat-orders-175)), 치료([Use Ability (Heal)](reference.md#dat-orders-176)), 힐 무브([Move (Medic)](reference.md#dat-orders-177)), 고정 치료([Hold Position&Heal (Medic)](reference.md#dat-orders-178))와 치료 본체에는 시전자가 메딕인지 보는 분기가 없다. 시전자를 거르는 곳은 힐링(기술 `34`)의 사용 조건 검사 하나다.
- 플레이어 p의 힐링 연구는 전역 [BW Technologies Researched (24-43)](reference.md#game-10050) 표 안의 고정 칸 `0x58F140 + p*20 + 10`에 `1`을 쓴다.
- 힐링의 사용 조건은 [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8)이 가리키는 [Tech Use Req Data](reference.md#eud-514a48) 위치에 있다. 원판은 `0xFF02 0x0022`(현재 유닛이 메딕)다.
- 이 두 칸을 `0xFF21`(브루드워면 통과), `0xFFFF`(끝)로 바꾸면 모든 유닛이 검사를 통과한다.
- 시작 위치 표는 게임을 불러올 때 `0xFFFF`로 비어 있다가 첫 조건 검사 때 채워진다. 그래서 먼저 고스트 같은 힐러 하나에 메딕 대기 오더를 걸어 표를 채우게 하고, 값이 들어온 것을 본 뒤에 덮어쓴다.

```eps
function pollUnlockTech34(triggerHealer) {
    if (reqPatched != 0) return 1;
    const off = wread(0x6562F8 + 34 * 2);        // Techdata.dat Dat Requirement Offset: 힐링
    if (off != 0xFFFF && off != 0) {             // 첫 검사로 채워졌을 때만
        wwrite(0x514A48 + off * 2, 0xFF21);       // Tech Use Req Data: 브루드워면 통과
        wwrite(0x514A48 + (off + 1) * 2, 0xFFFF); // 끝
        reqPatched = 1;
        setHealerOrder(triggerHealer, 175);       // 힐러 다시 출발
        return 1;
    }
    return 0;
}
```

### ② 힐러 준비 — 에너지와 오더를 준다
- 아콘처럼 마법 유닛이 아닌 힐러는 [Units.dat - Advanced Flags](reference.md#eud-664080)에 `0x200000`(에너지 보유·회복)을 켜고 [Energy](reference.md#cunit-a2)를 채운다(예: `200 * 256`). 치료량의 절반만큼 에너지가 줄고, 속도는 메딕과 같은 프레임당 200/256 HP다.
- [Units.dat - Idle Order](reference.md#eud-664898)를 `175`나 `178`로 두면 치료 한 건이 끝난 뒤 다시 자동 탐색이나 고정 치료로 돌아간다.
- 오더는 셋 중 하나를 건다: 자동 탐색 `175`, 힐 무브 `177`, 제자리 고정 치료 `178`. 힐 무브는 [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)에 목적지를, [Order Target Unit](reference.md#cunit-5c)에 `0`을 넣는다.

```eps
function setHealerOrder(u, ord) {
    if (u == 0 || bread(u + 0x4D) == 0) return;
    bwrite(u + 0x4E, 0);   // Main Order State
    bwrite(u + 0x54, 0);   // Main Order Timer
    bwrite(u + 0x85, 0);   // Order Queue Timer
    bwrite(u + 0x4D, ord); // Main Order ID: 175 / 177 / 178
}
```

### ③ 생체 비트 — 기계·프로토스 유닛을 치료 대상으로
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

치료 대상 판정은 다음만 본다: 건물이 아님, 공중이 아님([Status Flags](reference.md#cunit-dc)의 `0x04`), 자기 자신이 아님, 양쪽 소유자가 P1~P8, 동맹, 체력이 최대보다 낮음, 그리고 [Units.dat - Advanced Flags](reference.md#eud-664080)의 생체 비트 `0x10000`.
- 치료할 기계·프로토스 지상 유닛 종류에 `0x10000`을 켜면 메딕과 똑같은 속도로 체력이 찬다.
- 체력이 오르면서 테란 기계 유닛의 불과 연기도 저절로 꺼진다.

### ④ 애니메이션 가드 — 없는 애니메이션을 부르지 않게
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

치료 중인 [Use Ability (Heal)](reference.md#dat-orders-176)과 고정 치료는 스프라이트에 달린 모든 이미지에 애니메이션 13번(`SpecialState1`)을 부른다. 끝날 때 [Return To Idle After Heal](reference.md#dat-orders-179)과 고정 치료 대기는 12번(`WalkingToIdle`)을 부른다. 이 자리가 비어 있는 이미지는 바위(고인돌)가 생긴다. [Order Signal](reference.md#cunit-4f)의 `0x01`이 켜져 있으면 치료 오더가 13번을 다시 부르지 않는다.
- 고스트(`1`), 사라 케리건(`16`): 그림자 오버레이의 전체 스크립트가 꺼져 있어 가드가 필요 없다.
- 아콘(`68`), 다크 아콘(`63`): 만들기 전에 속 오버레이 이미지 `135`·`926`의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 끈다. 태어날 때 도는 `Init`(17틱)이 끝난 뒤인 생성 22프레임 뒤에 치료 오더를 건다. 아콘은 13번이 한 번 돈 다음 프레임에, 다크 아콘은 치료 중 에너지가 줄 때 `0x01`을 켜 오라가 다시 시작되지 않게 하고, 대상이 풀리면 끈다.
- 일반 지상 영웅(질럿, 드라군, 탱크, 하이 템플러 등): 주 이미지에 12번만 있고 13번이 비어 있다. 치료 오더에 들어가기 전부터 `0x01`을 켜 둔다.

```eps
function guardGroundHeroHeal(u) {
    if (u == 0 || bread(u + 0x4D) == 0) return;
    const ord = bread(u + 0x4D);
    if (ord >= 175 && ord <= 178) {             // 메딕 오더 중이면
        bwrite(u + 0x4F, bread(u + 0x4F) | 1);  // Order Signal: 13번 다시 부르지 않기
    }
}
```

## 주의 사항
- **바꾸는 표는 모든 플레이어가 같이 쓴다.** [Units.dat - Advanced Flags](reference.md#eud-664080), [Units.dat - Idle Order](reference.md#eud-664898), 기술 사용 조건이 그 종류·기술 전체에 걸린다. 기계·프로토스 유닛에 생체 비트를 켜면 이레디에이트와 마엘스트롬 대상이 되고, 프로토스 로봇과 아콘 계열은 스폰 브루들링 대상도 된다. 전용 영웅 종류에 쓰는 편이 안전하다.
- **사용 조건은 시작 위치가 채워진 뒤에 덮어쓴다.** [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8)이 `0xFFFF`인 동안 쓰면 엉뚱한 곳을 덮거나 나중에 덮인다.
- **13번이 없는 유닛은 가드 없이 치료 오더를 주지 않는다.** 바위가 생긴다. 12번까지 비어 있는 건물(포톤 캐논 등)에는 고정 치료 오더를 아예 주지 않는다.
- **치료되는 것은 지상의 건물 아닌 유닛뿐이다.** 공중 유닛과 건물([Units.dat - Advanced Flags](reference.md#eud-664080)의 `0x01`)은 판정에서 빠지고, 힐러 자신과 P9 이후 소유자의 유닛도 치료하지 않는다.
- **아콘·다크 아콘은 태어나는 애니메이션이 끝난 뒤에 출발시킨다.** 생성 직후 치료 오더를 걸면 `Init`과 겹친다. 22프레임쯤 기다린다.
