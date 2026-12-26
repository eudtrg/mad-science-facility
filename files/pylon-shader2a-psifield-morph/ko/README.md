# 유닛을 따라다니는 파일런 전력장

## 영상 설명
위쪽에 원판 파일런이 있고, 아래 왼쪽 질럿·가운데 하이 템플러·오른쪽 드라군이 각자 504×308픽셀 원형 전력장을 몸에 달고 있다.

- 왼쪽 질럿은 50% 반투명 청록 장판, 오른쪽 드라군은 검은 일식 그림자 장판을 단 채 순찰한다.
- 가운데 하이 템플러는 `[J]`를 누르면 청록 장판이 48프레임 동안 서서히 투명해지다 저절로 치워진다. `[K]`는 원판과 같은 100% 선명한 청록 장판을 붙여 비교한다.
- 위쪽 파일런의 원판 전력장은 그동안 그대로다.

## 개념
```
 ① 그리기 방식 4칸     ── 전력장 이미지 584~587의 그리기 방식 4칸을 4바이트 한 번에 쓴다
        │
        ▼ 같은 프레임
 ② 1프레임 덧그림      ── 감염 오더 경로로 584 한 장만 붙이면 iscript가 나머지 3장을 조립한다
        │                  다음 프레임 맨 앞에서 4칸과 표를 원판으로 되돌린다
        ▼ 그릴 때마다
 ③ 전력장 셰이더 가로채기 ── 584~587은 전력장 전용 셰이더로 먼저 덮이고, 그리기 방식은 알파만 정한다
 ④ 일식 그림자          ── 그리기 방식 10만 셰이더를 다시 그림자로 바꾼다
```

### ① 그리기 방식 4칸 — 4바이트 한 번으로 네 사분면 모드를 정한다
파일런 전력장은 이미지 `584`~`587` 네 장(사분면)으로 되어 있고, 이 네 장의 [Images.dat - Drawing Function](reference.md#eud-669e28) 칸은 4바이트 정렬 주소 `0x66A070`에 나란히 붙어 있다.
- 네 바이트 모두 유효 범위(`0`~`17`) 안의 같은 모드 값을 한 번에 쓴다. `0x11111111`(17), `0x06060606`(6), `0x09090909`(9, 원판), `0x0A0A0A0A`(10) 네 가지를 쓴다.
- 다음 프레임 트리거 맨 앞에서 원판 `0x09090909`로 되돌린다. 이미 만들어진 네 장은 생길 때 받은 모드를 그대로 지닌다.

```eps
// 전역 Images.dat - Drawing Function 표 안의 584~587 네 칸(0x66A070)
function spawnPsiField(u, mode4) {        // mode4 예: 0x06060606
    savedDraw4 = dwread(0x66A070);
    dwwrite(0x66A070, mode4);             // 네 사분면 모드를 한 번에
    attachOverlay(u, 584);                // ② 1프레임 덧그림
}
function finishPsiField() {               // 다음 프레임 트리거 맨 앞
    finishAttachOverlay();
    dwwrite(0x66A070, savedDraw4);        // 원판 0x09090909로
}
```

### ② 1프레임 덧그림 — 이미지 584 한 장만 붙이면 네 장이 조립된다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md) · [현재 오더](concepts/current-order.md)

살아 있는 기동 유닛에 원판 이미지를 1프레임 만에 덧붙이는 감염 오더 경로를 그대로 빌린다.
- [Units.dat - Infestation Unit](reference.md#eud-664980)의 커맨드 센터 칸에 대상의 원래 종류를, 그 원래 종류의 [Units.dat - Construction Animation](reference.md#eud-6610b0)에 `584`를 쓴다. 이미지 `584`의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)는 `0`으로 두어 이동·회전 중에 바위(고인돌)가 생기지 않게 한다.
- 대상의 [Unit Type](reference.md#cunit-64)을 `106`(커맨드 센터)으로 바꾸고, [HP](reference.md#cunit-08)가 커맨드 센터 [Units.dat - Max HP](reference.md#eud-662350)의 절반을 넘으면 잠깐 낮춘다. [Status Flags](reference.md#cunit-dc)에 환영 비트 `0x40000000`을 켜서 보급·점수·유닛 수 집계를 건너뛰게 한다.
- [Order Target Unit](reference.md#cunit-5c)은 자기 자신, [Main Order State](reference.md#cunit-4e) `2`, [Remaining Build Time](reference.md#cunit-ac) `0`, [Order Queue Timer](reference.md#cunit-85) `0`을 두고 [Main Order ID](reference.md#cunit-4d)에 `15`([Building Is Being Infested](reference.md#dat-orders-15))를 쓴다.
- 감염 완료 처리가 종류를 원래대로 돌리고 `584`를 본체 위에 붙인다. 이 이미지의 초기화 스크립트(Script 333)가 같은 프레임에 나머지 `586`·`585`·`587`을 자리 맞춰 붙여서, 네 장 모두 ①의 모드를 받은 504×308픽셀 원형 장판이 된다.
- 다음 프레임 맨 앞에서 그리기 방식 4칸, 표 세 칸, 체력, 환영 비트를 원래대로 되돌린다.

```eps
// attachOverlay(u, 584)의 핵심 (uid = 원래 종류, dc = 원래 Status Flags)
wwrite(0x664980, uid);                // 전역 Infestation Unit 표의 커맨드 센터 칸
dwwrite(0x6610B0 + uid * 4, imgId);   // 전역 Construction Animation 표의 원래 종류 칸 = 584
bwrite(0x66D4D8 + imgId, 0);          // 전역 Use Full Iscript 표의 584 칸 = 0
wwrite(u + 0x64, 106);                // Unit Type: 커맨드 센터
dwwrite(u + 0xDC, dc | 0x40000000);   // Status Flags: 환영 비트
dwwrite(u + 0x5C, u);                 // Order Target Unit: 자기 자신
wwrite(u + 0xAC, 0);                  // Remaining Build Time
bwrite(u + 0x4E, 2);                  // Main Order State
bwrite(u + 0x85, 0);                  // Order Queue Timer
bwrite(u + 0x4D, 15);                 // Building Is Being Infested
```

### ③ 전력장 셰이더 가로채기 — 그리기 방식은 알파만 정한다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

그리는 쪽은 이미지 번호가 `584`~`587`이면 그리기 방식 값이나 HD/SD 설정과 상관없이 그리기 함수를 전력장 전용 셰이더(텍스처 × 곱색상을 그대로 출력)로 먼저 덮어쓴다. 그 뒤에 도는 그리기 방식 분기는 함수를 바꾸지 않고 곱색상의 알파만 정하므로, 다른 원판 이미지에서는 안 나오는 조합이 생긴다.
- `17`(원래 순백 워프 플래시): 흰 실루엣 대신 원본 청록 텍스처가 48프레임 동안 부드럽게 투명해지고, 끝나면 사망 동작(`wait 1; end`)으로 네 장 모두 저절로 사라진다.
- `6`: 50% 반투명 청록 장판이 계속 남는다.
- `9`(원판): 100% 선명한 청록.
- `12`: HD에서는 완전히 투명해 안 보이고 SD에서는 불투명하게 그려진다.

### ④ 일식 그림자 — 그리기 방식 10만 셰이더를 다시 바꾼다
그리기 방식 분기 가운데 `10`(그림자)만 가로챈 전력장 셰이더를 다시 그림자 셰이더로 덮는다. 그래서 같은 504×308픽셀 윤곽이 거대한 검은 그림자 장판이 된다.

## 주의 사항
- **쓰는 표는 모든 플레이어가 같이 쓴다.** 그리기 방식 4칸, Infestation Unit, Construction Animation, Use Full Iscript는 맵 전체 표다. 다음 프레임 맨 앞에서 바로 되돌리므로 원판 파일런 전력장은 그대로지만, 붙이는 그 1프레임에 새 파일런이 완성되면 임시 모드가 복사될 수 있다. 한 프레임에 한 기씩만 붙인다.
- **클로킹 계열 그리기 방식 `2`·`4`·`5`·`7`은 쓰지 않는다.** 끝날 때 유닛의 클로킹 비트를 바꾸거나 게임이 꺼진다.
- **모드 `17`은 살아 있는 유닛에 붙인 덧그림으로만 쓴다.** 48프레임이 끝날 때 주인 유닛의 오더 신호(`sigorder 1`, 비트 0)를 켜므로, 유닛이 아닌 스프라이트에 붙이면 안 된다. 이 신호를 기다리는 오더를 하고 있는 유닛도 뺀다: [Script (Spider Mine)](reference.md#dat-orders-20), [Building Is Constructed (Protoss)](reference.md#dat-orders-48), [Move&Attack (Scarab)](reference.md#dat-orders-65), [Siege Mode](reference.md#dat-orders-98), [Tank Mode](reference.md#dat-orders-99), [Attack (Nuke)](reference.md#dat-orders-125), [Attack Unit (Infested Terran)](reference.md#dat-orders-134), [Attack Ground (Infested Terran)](reference.md#dat-orders-135), [Open Door](reference.md#dat-orders-168), [Close Door](reference.md#dat-orders-169), [Stop (Trap)](reference.md#dat-orders-170), [Attack (Trap)](reference.md#dat-orders-171), [Warp In (Unused)](reference.md#dat-orders-174), [Use Ability (Heal)](reference.md#dat-orders-176), [Hold Position&Heal (Medic)](reference.md#dat-orders-178).
- **붙이면 안 되는 유닛을 거른다.** [Vulture - Spider Mines](reference.md#cunit-c0) 칸을 마인·격납고 목록으로 쓰는 벌처·캐리어·리버, [Units.dat - Advanced Flags](reference.md#eud-664080)의 `0x10`으로 가리는 포탑 보조 유닛, 착지 건물과 탑승 중인 유닛, [Build Queue 1](reference.md#cunit-98)이 진행 중인 유닛, [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 켜진 유닛, 죽는 중이거나 업그레이드 중인 유닛은 건너뛴다. 붙인 직후 대상은 [Units.dat - Idle Order](reference.md#eud-664898)로 바뀌므로 명령은 그 뒤에 내린다.
- **HD와 SD는 보이는 밝기가 다를 수 있다.** `17`·`6`·`9`·`10`은 HD와 SD 모두 같은 셰이더 가로채기·자동 소멸 경로를 타지만, HD 텍스처와 SD 팔레트 그림의 밝기 차이는 있다. `12`는 HD에서 안 보이므로 장판으로 쓰지 않는다. 어느 쪽이든 게임 진행 동기에는 영향이 없다.
