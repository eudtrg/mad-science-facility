# 선명한 은폐와 일렁임 없는 스텔스

## 영상 설명
- `[J]`: 왼쪽은 원판처럼 파랗게 일렁이는 은폐 레이스, 가운데와 오른쪽은 원색 불투명 그대로 은폐한 레이스와 질럿이다. 순찰하는 적 마린은 원색 쪽도 공격하지 못하고 지나친다.
- `[K]`: 적 화면 기준으로 왼쪽 원판 은폐 레이스는 파란 일렁임이 보이지만, 가운데 레이스는 완전히 사라지고, 오른쪽 사이언스 베슬은 선체가 사라진 채 레이더 돔만 떠 있다.
- `[L]`: 가운데 레이스와 베슬 선체가 1틱 만에 허공에서 드러나고, 다시 누르면 일렁임 없는 스텔스로 돌아간다. 원판 은폐 레이스는 그대로 은폐 상태다.

## 개념
```
 ① 3틱 각인       ── 스파이더 마인 오더 상태 2·4·5를 한 틱씩 밟아 스프라이트에 은폐 불투명 비트를 심고 T+3에 빠져나온다
        │
        ▼
 ② 은폐 목록 등록  ── 보조 오더를 Cloak으로 걸어 엔진 은폐 목록에 올린다
        │               아군 화면은 원색 불투명, 미탐지 적은 공격 불가 (모드 A)
        ▼ 다음 틱 Images.dat - Draw If Cloaked = 0
 ③ 일렁임 없는 스텔스 ── 미탐지 적 화면에서 그 이미지만 0px로 사라진다. 부위만 골라 지울 수도 있다 (모드 B·C)
        │
        ▼ 1틱 동안 잠복 비트 + 보조 오더 Decloak
 ④ 동기 실체화     ── 모든 클라이언트에서 숨김을 지우고 은폐를 푼다 → 다시 ②부터 되풀이
```

### ① 3틱 각인 — 스프라이트 칸을 직접 쓰지 않고 비트를 심는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

스프라이트의 [Draw Flags](reference.md#csprite-0e)는 직접 써도 따로 떼어 둔 사본에만 적혀 실제 그리기에 닿지 않는다. 그 대신 오더 20([Script (Spider Mine)](reference.md#dat-orders-20))의 상태를 한 틱씩 밟게 하면 엔진이 스스로 은폐 불투명 비트(`0x40`)를 심는다.
- T: [Main Order State](reference.md#cunit-4e) `2`, [Order Signal](reference.md#cunit-4f)에 `0x04`를 더하고, [Order Queue Timer](reference.md#cunit-85) `0`, [Main Order ID](reference.md#cunit-4d) `20`. 상태 `2`가 스프라이트 `0x40` 비트를 켜고 유닛을 엔진 은폐 목록에 올린다.
- T+1: 상태 `4`, Order Signal에 `0x04`, [Order Target Unit](reference.md#cunit-5c) `0`, Order Queue Timer `0`. 상태 `4`가 잠깐 낮아진 고도를 원래대로 돌려 공중 유닛이 내려앉지 않는다.
- T+2: 상태 `5`, Order Target Unit `0`, Order Queue Timer `0`. 상태 `5`가 임시 상태 비트를 정리하고, 스프라이트 `0x40` 비트와 이미지 목록은 그대로 남는다.
- T+3: Main Order ID `23`, 상태 `0`으로 오더를 빠져나온다. 이 단계가 있어야 공중 유닛도 고도 손실 없이 정상 이동·전투한다.

```eps
// T: 오더 20 상태 2가 스프라이트 0x40 비트를 켜고 은폐 목록에 올린다
function stampTick0(u) {
    bwrite(u + 0x4E, 2);                   // Main Order State
    bwrite(u + 0x4F, bread(u + 0x4F) | 4); // Order Signal에 0x04
    bwrite(u + 0x85, 0);                   // Order Queue Timer
    bwrite(u + 0x4D, 20);                  // Main Order ID: Script (Spider Mine)
}
// T+1은 상태 4, T+2는 상태 5, T+3에 Main Order ID 23·상태 0으로 빠져나온다
```

### ② 은폐 목록 등록 — 아군에게는 원색, 적에게는 공격 불가
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)
- 각인된 유닛의 [Secondary Order ID](reference.md#cunit-a6)를 `109`([Cloak](reference.md#dat-orders-109))로 걸어 엔진 은폐 목록에 올린다.
- 다음 틱에 [Visibility Status](reference.md#cunit-e4)를 `0x80000000`으로, [Secondary Order Timer](reference.md#cunit-91)를 `0`으로 써서 은폐 시야 갱신을 같은 틱에 강제로 다시 돌린다.
- 은폐 시야 갱신은 소유자·아군 화면에서 스프라이트 `0x40` 비트가 켜진 유닛을 일반 불투명(그리기 방식 `0`)으로 그린다. 레이스(`8`)·질럿(`65`)이 원색 그대로 보이면서 미탐지 적은 공격하지 못한다(모드 A).
- 모드 A는 [Images.dat - Draw If Cloaked](reference.md#eud-667718)를 한 바이트도 바꾸지 않는다.

### ③ 일렁임 없는 스텔스 — 이미지마다 적 화면에서 지운다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

미탐지 적 화면에서는 이미지마다 [Images.dat - Draw If Cloaked](reference.md#eud-667718)를 보고, `0`인 이미지에 이미지 숨김 비트를 세운다. 숨김 비트가 선 이미지는 HD·SD 공통 그리기 맨 앞 단계에서 통째로 건너뛰어 파란 일렁임도 남지 않는다(모드 B).
- Draw If Cloaked가 `1`인 상태에서 ②의 `109` 등록을 먼저 하고, 다음 틱에 본체 이미지의 값을 `0`으로 내린 뒤 Visibility Status·Secondary Order Timer로 갱신을 강제한다.
- 본체 이미지 번호는 [Unit Type](reference.md#cunit-64) → [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) → [Sprites.dat - Image](reference.md#eud-666160) 순서로 찾는다.
- 부위만 지우기(모드 C): 사이언스 베슬(`9`)은 선체 `260`을 `0`, 레이더 돔 `261`을 `1`로 두면 선체만 사라지고 돔만 떠 있다. 아콘(`68`)은 `134` `0`, `135` `1`, `136` `0`으로 같은 방식으로 나뉜다.
- 시즈 탱크 포탑(이미지 `251`)은 본체와 다른 보조 유닛에 속하므로 부위 분리 대상이 아니다. [Sub Unit](reference.md#cunit-70)이 있는 유닛과 탱크 계열은 거른다.

```eps
// 틱 1(②): Draw If Cloaked가 1인 상태에서 보조 오더 Cloak 등록
function beginCloakRegister(u) {
    bwrite(u + 0xA6, 109);         // Secondary Order ID: Cloak
}

// 틱 2: 전역 Images.dat - Draw If Cloaked 표의 본체 이미지 칸만 0으로 내리고 갱신을 강제
function triggerZeroShimmer(u, bodyImg) {
    bwrite(0x667718 + bodyImg, 0); // 미탐지 적 화면에서 0px (모드 B)
    dwwrite(u + 0xE4, 0x80000000); // Visibility Status
    bwrite(u + 0x91, 0);           // Secondary Order Timer
}
```

### ④ 동기 실체화 — 1틱으로 허공에 드러나기
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

- Draw If Cloaked를 `0`으로 둔 채, 한 틱 동안 [Status Flags](reference.md#cunit-dc)에 잠복 비트 `0x10`을 켜고 Secondary Order ID를 `110`([Decloak](reference.md#dat-orders-110))으로 둔다.
- 은폐 해제 경로가 모든 클라이언트에서 이미지 숨김 비트를 똑같이 지우고 은폐 목록에서 빼낸 뒤, 보조 오더를 `23`으로 되돌린다.
- 다음 틱에 잠복 비트를 끄고 Draw If Cloaked를 원래 값 `1`로 되돌린다. 그 뒤 다시 ②의 `109` 등록부터 몇 번이든 숨었다 드러났다 할 수 있다.

## 주의 사항
- **Draw If Cloaked는 그 이미지를 쓰는 모든 유닛이 같이 쓴다.** 모든 플레이어와 같은 이미지 번호를 쓰는 유닛 종류 전체에 걸린다. 모드 A는 이 표를 건드리지 않아 전역 부작용이 없고, 모드 B·C에서 `0`으로 내린 값은 실체화 직후나 장면이 끝날 때 반드시 원래 값 `1`로 되돌린다.
- **등록 순서를 지킨다.** 처음 숨을 때도 다시 숨을 때도, Draw If Cloaked가 `1`인 상태에서 한 틱 먼저 보조 오더 `109`로 등록하고 다음 틱에 `0`으로 내린다.
- **각인 뒤 T+3에 오더를 꼭 빠져나오고, 상태 `2` 틱에는 가까이에 땅의 적이 없어야 한다.** T+3 이탈을 빠뜨리면 다음 오더 차례에 잠복 애니메이션(`25`)이 걸린다. Order Queue Timer를 `0`으로 안 쓰면 그 차례는 9프레임 뒤다. 모든 애니메이션을 받는 유닛에는 이 애니메이션이 걸린다. 예를 들어 사이언스 베슬과 질럿은 본체가 안 그려지며 위 124px에 바위가 생기고, 레이스는 iscript 파일 밖을 읽는다. 상태 `2`를 밟는 틱에 탐색 거리 안에 땅의 적이 있으면 같은 틱에 상태 `3`까지 이어져 심은 비트가 도로 꺼지고 애니메이션 `26`도 요청된다. 질럿은 탐색 거리가 3타일이며, 이 경우 오더 `23`으로 빠져나와도 죽는 그림이 한 번 지나가고 14틱 뒤 본체 이미지가 끝난다.
- **보조 유닛이 있는 유닛은 부위 분리에 쓰지 않는다.** 시즈 탱크처럼 포탑이 따로 붙은 유닛은 선체와 포탑을 한 유닛의 이미지로 나눌 수 없다.
- **디텍터에 들켜도 적 화면에는 0px 그대로 남는다.** 은폐가 유지된 채 적 디텍터 범위에 들어가도 탐지 쪽 다시 그리기가 이미지 숨김 비트를 지우지 않는다. 적에게 다시 보이게 하려면 반드시 ④의 실체화를 거친다.
