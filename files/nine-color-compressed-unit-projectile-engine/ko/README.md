# 아홉 가지 색의 질럿과 투사체

## 영상 설명
- 질럿 9기가 원판·파랑 환영·초록·50% 반투명·남색 워프·순백 발광·노랑·빨강·검정으로 나란히 선다. 노랑·빨강·검정 질럿은 24틱마다 대기·공격·걷기 포즈가 바뀐다.
- 그 옆에서 메딕이 적 마린에게 광학 섬광을 실제로 쓰고, 드라군 5기가 원판·파랑·초록·반투명·순백 다섯 색 투사체를 쏜다.
- `[K]`: 노랑·빨강·검정·남색·순백(야마토 충전) 다섯 색 그림이 유닛 칸 없이 편대로 날아 P1 시야에서 P2 시야로 안개 경계를 넘어간다.

## 개념
```
 유닛 9색 (9기 세트당 추가 유닛 3기)
   ① 본체 6색      ── 만드는 순간 이미지의 그리기 방식을 바꿨다 되돌린다      0 · 16 · 13(초록) · 6 · 12 · 17
   ② 껍데기 3색    ── 0픽셀로 숨긴 진짜 질럿 위에 색 껍데기 유닛 1기를 겹친다  13(노랑 · 빨강 · 검정)
        │
        ▼ 껍데기 포즈를 바꿀 때
   ③ 1틱 오더 빌리기 ── 주문 오더 2개를 1틱만 '프레임 교체'와 '정지'용으로 고쳐 쓴다

 투사체·스킬 9색 (추가 유닛 0기)
   ④ 직접 발사 5색 ── 탄환이 생길 때까지 투사체 이미지의 그리기 방식을 바꿔 둔다
   ⑤ 남은 그림 풀  ── 유닛은 반납하고 그림만 남겨 P12 조종기로 옮기고, 파일런으로 회수한다
```

### ① 본체 6색 — 추가 유닛 없이 만드는 순간 색을 새긴다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

`CreateUnit` 직전에 질럿 이미지의 [Images.dat - Drawing Function](reference.md#eud-669e28)를 바꾸고 바로 뒤 같은 틱에 되돌린다. 그리기 방식은 이미지를 만들 때 복사되므로 그 유닛만 그 색으로 남는다.
- `0` 원판, `16` 파랑 환영, `13` 초록 워프(만들 때 색 번호가 0이라 저절로 초록), `6` 50% 반투명.
- `12` 남색 워프: [Images.dat - Iscript ID](reference.md#eud-66ec48)도 워프 스크립트 `193`으로 같이 바꿔 만들고 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 대기시킨다. 스크립트가 16틱 진행하면 ③의 정지 오더로 멈춰 남색에 고정한다.
- `17` 순백 발광: 48틱이 지나면 강제 종료로 자폭(크래시)하므로, 32틱마다 제자리에서 살짝 방향을 틀게 해 다시 켠다.
- 아홉 번째 색으로는 메모리 배치에 따라 무작위로 깨지는 색 대신 반투명(`6`)을 써서 HD·SD·카툰 화면 모두에서 같은 결과를 낸다.

```eps
// 0x669E28: 전역 Images.dat - Drawing Function 표 시작(이미지마다 1바이트)
function spawnDirectColorUnit(uid, mainImg, drawMode, owner, loc) {
    const u = dwread(0x628438);              // First Empty Unit: 새로 만들 유닛 주소
    const origDf = bread(0x669E28 + mainImg);
    bwrite(0x669E28 + mainImg, drawMode);    // 0·16·13·6·17
    CreateUnit(1, uid, loc, owner);          // 이미지가 생길 때 그리기 방식이 복사된다
    bwrite(0x669E28 + mainImg, origDf);      // 같은 틱에 되돌린다
    if (dwread(0x628438) == u) return 0;     // 생성 실패
    return u;
}
```

### ② 껍데기 3색 — 숨긴 본체 위에 색 껍데기를 겹친다
그리기 방식 `13`은 색 번호가 0이면 초록, 1·2·3이면 노랑·빨강·검정이다. 1~3을 얻으려면 색 번호를 매 프레임 1씩 올리는 워프 스크립트 `193`을 1·2·3틱 돌리고 멈춰야 하므로 유닛이 1기 더 필요하다.
- **숨긴 본체(실제로 싸우는 질럿)**: 만드는 순간 질럿 스프라이트의 [Sprites.dat - Image](reference.md#eud-666160)를 `290`(1프레임짜리 작은 그림)으로, 290의 [Images.dat - Graphics Turns](reference.md#eud-66e860)를 `1`, 그리기 방식을 `10`(그림자), Iscript ID를 질럿 스크립트로, 질럿의 [Units.dat - Start Direction](reference.md#eud-6605f0)을 `8`로 두고, 만든 뒤 모두 되돌린다. 방향이 1개뿐인 그림이 0이 아닌 방향을 보면 그리기가 건너뛰어져 그림자 겹치기를 켜도 0픽셀이다.
- **껍데기**: 셔틀·드랍십·퀸을 본체와 같은 위치에 만든다. 만드는 순간 그 스프라이트의 주 이미지를 질럿 이미지로, 그리기 방식을 `13`, Iscript ID를 `193`으로 바꾸고, [Images.dat - Clickable](reference.md#eud-66c150) `0`과 선택 불가 특성으로 클릭·선택을 막는다. 만든 뒤 표는 되돌리고, 껍데기에는 [Status Flags](reference.md#cunit-dc)의 충돌 무시(`0x200000`)만 켜고 오더 23으로 대기시킨다.
- 본체는 제자리에 고정해 두고 껍데기의 포즈만 ③으로 바꾼다. 시연은 24틱마다 프레임 `85`(대기) → `68`(공격) → `153`(걷기)로 돌린다.

### ③ 1틱 오더 빌리기 — 프레임 교체와 정지
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

주문 오더 두 개를 1틱 동안만 고쳐 쓴다. 두 오더 모두 [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `0`, [Orders.dat - Energy Technology](reference.md#eud-664e00) `44`(기술 없음)로 둔다.
- **프레임 교체**: [Use Ability (Optical Flare)](reference.md#dat-orders-185)의 [Orders.dat - Animation](reference.md#eud-664d40)을 `208`로 둔다. 스크립트 193의 이 애니메이션은 `playframtile 0` 뒤 `wait 3`인데, `playframtile`은 [Tileset](reference.md#game-ec) 값만큼 더한 프레임을 띄우므로 그 틱에 원하는 프레임 번호를 타일셋 칸에 써 두면 프레임이 바로 바뀐다.
- **정지**: [Use Ability (Restoration)](reference.md#dat-orders-180)의 애니메이션을 `115`로 둔다. 이 자리는 `wait 125` 뒤 되돌아가는 무한 반복이라 유닛이 안전하게 멈춘다. 프레임 교체 다음 틱에 정지를 건다.
- 유닛 쪽은 목표 좌표를 자기 위치로, 목표 유닛을 0으로, 오더 상태와 [Order Queue Timer](reference.md#cunit-85)를 0으로 두고 [Main Order ID](reference.md#cunit-4d)를 바꾼다. 다음 프레임 맨 앞에서 오더 세 칸과 타일셋을 원래 값으로 되돌린다.
- 같은 틱에 실제 메딕이 이 두 오더를 수행 중이면 그 메딕의 Order Queue Timer에 `1`을 1틱만 써서 시전을 다음 프레임으로 미룬다. 같은 틱에 실제로 시전해도 오발이나 굳음이 없고, 광학 섬광은 정상으로 [Blind State](reference.md#cunit-123)를 건다.

```eps
// 프레임 교체: 오더 185를 1틱만 고쳐 쓰고 껍데기 u에 건다 (다음 프레임 맨 앞에서 되돌림)
function requestPft185(u, frameIdx) {
    bwrite(0x664B00 + 185, 0);     // 전역 Orders.dat - Use Weapon Targeting 표 안 185 칸
    bwrite(0x664E00 + 185, 44);    // Orders.dat - Energy Technology: 기술 없음
    bwrite(0x664D40 + 185, 208);   // Orders.dat - Animation: playframtile 0 → wait 3
    wwrite(0x57F1DC, frameIdx);    // 전역 Tileset 칸에 원하는 프레임 번호
    const pos = dwread(u + 0x28);  // Position X·Y
    dwwrite(u + 0x10, pos);        // Target Pos X·Y = 제자리
    dwwrite(u + 0x58, pos);        // Order Target X·Y = 제자리
    dwwrite(u + 0x5C, 0);          // Order Target Unit 없음
    bwrite(u + 0x4E, 0);           // Main Order State
    bwrite(u + 0x85, 0);           // Order Queue Timer
    bwrite(u + 0x4D, 185);         // Use Ability (Optical Flare)
}
```

### ④ 직접 발사 5색 — 진짜 탄환에 색을 입힌다
원판·`16`·`13`(초록)·`6`·`17` 다섯 색은 진짜 탄환으로 쏜다. 발사 직전에 투사체 이미지의 [Images.dat - Drawing Function](reference.md#eud-669e28)를 바꾸고, 탄환이 만들어진 뒤 되돌린다.
- 시연은 드라군 무기 66을 공격 선딜(약 9틱)이 지난 13틱 뒤에, 사이오닉 스톰 무기 84는 다음 틱에 되돌린다.
- `17`은 48틱이 지나면 강제 종료로 크래시하므로 [Weapons.dat - Remove After](reference.md#eud-657040)를 함께 줄여 Init 대기 틱과 제거 시간의 합을 47 이하로 맞춘다(보통 46 이하, 사이오닉 스톰은 42 이하). 이 값도 같이 되돌린다.

### ⑤ 남은 그림 풀 — 유닛 칸 0개로 오래 띄운다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

나머지 노랑·빨강·검정·남색과 오래 살아야 하는 순백(야마토 충전 이미지 `543`, 50틱)은 숙주 유닛으로 만든 뒤 유닛 칸만 반납하고 그림을 남긴다.
- 만드는 순간 스프라이트 이미지·그리기 방식·Iscript ID와 함께 [Units.dat - Start Direction](reference.md#eud-6605f0)으로 32방향 중 하나를 구워 넣는다. 숙주는 [Units.dat - Subunit 1](reference.md#eud-6607c0)이 `228`(포탑 없음)이고 건물이 아닌 종류만 쓴다.
- 스크립트 193의 Death는 `imgol 332; wait 3; end`로 폭발 그림을 붙인다. 죽이는 틱에 이미지 332의 Iscript ID를 `250`(`wait 2; end`)으로 1틱 바꾼 뒤 `KillUnitAt`으로 숙주를 죽이고, 다음 프레임 맨 앞에서 되돌린다. 한 번에 1기씩 차례로 죽인다.
- 다음 프레임에 죽는 오더(`0`)와 상태 `1`을 확인하고 [Sprite](reference.md#cunit-0c)에 `0`을 쓰면 유닛 칸만 빈 목록으로 돌아가고 [Unit Pool In-Use Count](reference.md#eud-6283f0)는 순증 0이다. `wait 3; end`가 끝나기 전에 바로 조종기의 스프라이트 칸에 이 그림을 꽂고 1틱 정지 오더(애니메이션 115)를 걸어 무한 대기로 살려 둔다. 오래 사는 순백은 처음부터 무한 대기 스크립트 `289`로 만든다.
- **P12 조종기**: P3으로 만들어 `GiveUnits`로 중립(P12)에 넘기고, 그 종류의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8)를 `[1,1,1,1]`로, 상태 비트에 충돌 무시와 무적(`0x04000000`)을 켜고 오더 23으로 둔다. 중립 조종기 1기로 그림을 옮기므로 P1·P2 시야가 서로 다른 안개 경계를 넘어도 방이 갈리지 않는다.
- **회수**: 2x2 평지에 더미 파일런(`156`)을 만들고 생성 성공·종류·스프라이트 있음·오라 칸 0을 모두 확인한 뒤, [Resource - Resource Count](reference.md#cunit-d0)에 남은 그림을 걸고 `RemoveUnitAt`으로 지운다. 파일런의 오더가 `0`이 됐는지로 성공을 확인한다.

## 주의 사항
- **바꾸는 표는 모두 게임 전체가 같이 쓴다.** [Tileset](reference.md#game-ec), 오더 185·180의 세 칸, 이미지의 Graphics Turns·Drawing Function·Iscript ID, [Sprites.dat - Image](reference.md#eud-666160), 유닛의 Start Direction, [Weapons.dat - Remove After](reference.md#eud-657040)는 그동안 모든 유닛과 투사체에 적용된다. 생성용 변경은 `CreateUnit` 바로 뒤 같은 틱에, 오더 185·180과 타일셋, 이미지 332의 스크립트는 다음 프레임 맨 앞에 되돌린다. 투사체 색을 바꿔 둔 동안 같은 무기를 쏘는 다른 유닛도 같은 색이 된다.
- **조종기 종류의 충돌 상자는 되돌리지 않는다.** `[1,1,1,1]`로 바뀐 채 남으므로 맵에서 따로 쓰지 않는 유닛 종류를 조종기로 쓴다.
- **기본 한도(유닛 1,700, 스프라이트 2,500, 이미지 5,000, 효과 500)에서만 쓴다.** 풀을 늘린 모드에서는 [Sprite](reference.md#cunit-0c)와 [Resource - Resource Count](reference.md#cunit-d0)에 들어가는 주소 범위가 맞지 않는다.
- **그리기 방식 17과 6은 쓸 곳이 정해져 있다.** 글레이브 웜(무기 48·49), 48틱 넘게 사는 효과, 야마토 충전(50틱)은 `17`로 직접 쏘지 말고 ⑤의 그림 풀로 돌린다. `6`은 아비터 은폐장에 들어가거나 스스로 은폐를 켜고 끄는 유닛에서는 엔진이 그리기 방식을 덮어쓰므로 은폐하지 않는 유닛과 투사체에만 쓴다.
- **껍데기는 `RemoveUnit`으로 지우고, 회수할 평지를 따로 잡아 둔다.** `KillUnit`으로 죽이면 스크립트 193의 Death가 폭발 그림(`332`)을 붙인다. 파일런 회수에는 더미 파일런이 놓일 2x2 평지 좌표가 따로 필요하다. 정지 오더는 행동 불가·스테이시스·락다운·마엘스트롬 상태인 유닛에는 걸지 않는다.
