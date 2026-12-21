# 노랑·빨강·검정 단색 실루엣 유닛

## 영상 설명
- 1막: 맨 왼쪽 원판 질럿 옆에 노랑·빨강·검정 단색 실루엣 질럿이 서 있다. 다시 만들지 않고 자세(프레임)가 바뀌고, 공격 자세로 360도 돌고, 셋이 서로 다른 자세로 따로 멈춘다.
- 2막: 노랑·빨강 실루엣 질럿이 위쪽 원판 질럿과 함께 오른쪽 히드라리스크 3기와 싸워 쓰러뜨리고, 방향을 돌려 되돌아온다. 화면 글씨는 두 질럿의 현재 프레임과 처치 수다.

## 개념
```
 ① 워프 실루엣 껍데기 ── 생성 순간만 이미지·그리기 방식 13·iscript 193을 바꿔 공중 운반체를 만든다
        │
        ▼ 생성 뒤 0·1·2틱
 ② 색 멈추기          ── 그 틱에 다른 애니메이션으로 튀면 색 색인이 노랑·빨강·검정에서 멈춘다
        │
        ▼ 원할 때마다
 ③ 프레임 바꾸기      ── 자기 자리에 다크 스웜 오더 → anim 208 → playframtile 0이 타일셋 번호만큼 프레임을 옮긴다
 ④ 잠그기             ── 다음 틱 자기 자리에 디스럽션 웹 오더 → anim 115 무한 대기
 ⑤ 싸우는 유닛        ── 0픽셀로 숨는 본체에 색 껍데기를 따라붙인다
```

### ① 워프 실루엣 껍데기 — 생성하는 0틱 동안만 표를 바꾼다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)
- `CreateUnit` 직전에 공중의 무기 없는 운반체(셔틀 `69`, 드랍십 `11`, 퀸 `45`) 스프라이트의 [Sprites.dat - Image](reference.md#eud-666160)를 보여 줄 외형 이미지로 바꾼다. 그 이미지의 [Images.dat - Drawing Function](reference.md#eud-669e28)은 `13`(워프 실루엣), [Images.dat - Iscript ID](reference.md#eud-66ec48)는 `193`(프로토스 워프), [Images.dat - Clickable](reference.md#eud-66c150)은 `0`으로 둔다.
- 정적 장식이면 [Units.dat - Advanced Flags](reference.md#eud-664080)에 `0x10`을 더해 선택과 탐색에서 뺀다.
- 생성이 성공했든 아니든 같은 틱에 모두 되돌린다. 맵 전체에 드러나는 시간은 0프레임이다.

```eps
// CreateUnit 직전 0틱: 전역 dat 표 칸들을 바꾼다 (같은 틱에 endColorSpawn()이 되돌린다)
function beginColorSpawn(carrierUid, carrierSpr, targetImg, noSelect) {
    wwrite(0x666160 + carrierSpr * 2, targetImg);  // Sprites.dat - Image: 운반체 → 외형 이미지
    bwrite(0x669E28 + targetImg, 13);              // Images.dat - Drawing Function: 워프 실루엣
    dwwrite(0x66EC48 + targetImg * 4, 193);        // Images.dat - Iscript ID: 프로토스 워프
    bwrite(0x66C150 + targetImg, 0);               // Images.dat - Clickable
    if (noSelect == 1) {                           // 정적 장식: Advanced Flags에 0x10
        dwwrite(0x664080 + carrierUid * 4, _bakUFlags | 0x10);
    }
}
```
- 만든 직후 [Status Flags](reference.md#cunit-dc)에 충돌 무시 비트 `0x200000`을 켜고, [Main Order ID](reference.md#cunit-4d)를 `23`([Nothing 2 (Normal)](reference.md#dat-orders-23)), [Main Order State](reference.md#cunit-4e)를 `0`으로 둔다.

### ② 색 멈추기 — 생성 뒤 0·1·2틱
`CreateUnit`은 Script 193의 초기화(`warpoverlay 0`)를 돌린 뒤, 같은 호출 안에서 스프라이트 스크립트를 한 번 더 진행해 `warpoverlay 1`(노랑)까지 올린 채 돌아온다. 그 뒤 매 프레임은 유닛 오더 처리가 스프라이트 갱신보다 먼저 돈다.
- 생성 경과 틱 `0`·`1`·`2`에 ③으로 다른 애니메이션으로 튀면 색 색인([draw_parameter](reference.md#cimage-30))이 각각 `1`(노랑)·`2`(빨강)·`3`(검정)에서 그대로 멈춘다. 다음 틱에 ④로 잠근다.
- 그리기 방식 `13`의 매 프레임 갱신은 아무것도 하지 않는다. 색인 `1`·`2`는 `tselect.pcx`(24바이트) 안의 팔레트를, 색인 `3`은 바로 뒤 고정 상수의 위쪽 0바이트를 읽어 SD·HD 모두 언제나 검정(RGB 0, 0, 0)이 된다.
- 색인 `4` 이상은 동적 메모리를 읽어 실행할 때마다 색이 달라지므로 세 색까지만 쓴다.

### ③ 프레임 바꾸기 — 자기 자리에 거는 다크 스웜
→ 개념 카드: [현재 오더](concepts/current-order.md)

지면 표적 주문 오더 [Use Ability (Dark Swarm)](reference.md#dat-orders-119)와 [Use Ability (Disruption Web)](reference.md#dat-orders-181)은 무기 표적 검사가 없다.
- 시작할 때 두 오더의 [Orders.dat - Energy Technology](reference.md#eud-664e00)를 `44`로 두면 기술 검사와 에너지 차감을 건너뛴다. [Orders.dat - Animation](reference.md#eud-664d40)은 119를 `208`(프레임 바꾸기), 181을 `115`(무한 대기)로 둔다.
- 오더를 걸 때 [Target Pos X](reference.md#cunit-10)·[Y](reference.md#cunit-12), [Next Target Waypoint X](reference.md#cunit-1c)·[Y](reference.md#cunit-1e), [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)에 자기 위치([Position X](reference.md#cunit-28)·[Y](reference.md#cunit-2a))를 쓴다. [Order Target Unit](reference.md#cunit-5c), Main Order State, [Spell Cooldown](reference.md#cunit-57), [Order Queue Timer](reference.md#cunit-85)는 `0`으로, [Movement Flags](reference.md#cunit-20)는 이동·시전 진행 비트를 끈다(`& 0xF5`). 그러면 돌거나 움직이지 않고 같은 틱에 Animation 칸의 애니메이션 번호(`0`~`255`)를 바로 부른다.
- Script 193에서 anim 208을 부르면 정의되지 않은 1바이트 명령을 그냥 건너뛰고 `playframtile 0`을 실행한다. 이 명령은 현재 [Tileset](reference.md#game-ec) 번호를 프레임 오프셋으로 더하고, GRP 총 프레임 수(`& 0x7FFF`)와 부호 없이 범위를 비교한 뒤 프레임셋과 방향 오프셋을 바로 바꾼다. 그래서 오더를 걸기 직전에 Tileset에 원하는 프레임 번호를 써 둔다.
- 방향은 [Current Direction 1](reference.md#cunit-21)·[Velocity Direction 1](reference.md#cunit-23)·[Current Direction 2](reference.md#cunit-4a)에 같은 값(`0`~`255`)을 쓰면 실시간으로 360도 돈다.

```eps
function _fireSelfSpellAnim(u, orderId) {      // 119 → anim 208, 181 → anim 115
    const pos = dwread(u + 0x28);              // Position X·Y
    dwwrite(u + 0x10, pos);                    // Target Pos X·Y
    dwwrite(u + 0x1C, pos);                    // Next Target Waypoint X·Y
    dwwrite(u + 0x58, pos);                    // Order Target X·Y
    dwwrite(u + 0x5C, 0);                      // Order Target Unit
    bwrite(u + 0x4E, 0);                       // Main Order State
    bwrite(u + 0x57, 0);                       // Spell Cooldown
    bwrite(u + 0x85, 0);                       // Order Queue Timer
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5);  // Movement Flags: 이동·시전 진행 비트 끄기
    bwrite(u + 0x4D, orderId);
}
wwrite(0x57F1DC, frameIdx);                    // 프레임 바꾸기: 전역 Tileset 칸에 프레임 번호
_fireSelfSpellAnim(u, 119);                    // 그리고 바로 다크 스웜
```

### ④ 잠그기 — 다음 틱에 거는 디스럽션 웹
`playframtile 0` 다음은 `wait 3`이고, 이게 끝나면 추가 스프라이트를 계속 만드는 루프로 넘어간다.
- 다음 틱에 같은 방법으로 181을 걸어 anim 115(`wait 125` 무한 반복)를 부르면 색 색인·프레임셋·실시간 방향 회전을 그대로 둔 채 멈춘다.
- 프레임을 바꾸지 않는 틱에는 Tileset을 원래 값으로 되돌린다.

### ⑤ 싸우는 유닛 — 투명 본체에 색 껍데기를 붙인다
정적 장식은 껍데기 1기로 충분하고, 실제로 걷고 싸워야 하는 유닛은 2기로 만든다.
- 본체를 만드는 0틱 동안 [Sprites.dat - Image](reference.md#eud-666160)를 1프레임짜리 작은 이미지 `290`(4×5, 그리기 방식 `10`)으로 바꾸고, `290`의 Iscript ID에 원래 유닛의 원판 스크립트를 새긴다. 같은 틱에 되돌린다.
- 보행·공격 중 프레임 번호가 1 이상이면 엔진이 표시 크기를 0픽셀로 처리해 본체가 완전히 숨는다. `playfram 0`인 1틱도 위에 덮인 색 껍데기에 가려진다.
- 색 껍데기를 `MoveUnit`으로 본체에 따라붙이고, 본체의 동작과 방향에 맞춰 껍데기의 프레임과 방향을 바꾼다.

## 주의 사항
- **두 오더를 바꾼 동안 원판 다크 스웜·디스럽션 웹은 시전되지 않는다.** 119·181의 Energy Technology와 Animation은 되돌리기 전까지 모든 플레이어에게 걸린다. 기법을 끝낼 때 두 오더와 Tileset을 원래 값으로 되돌린다.
- **Tileset은 맵 전체에 한 칸뿐이다.** 같은 틱에 프레임을 바꾼 유닛은 모두 같은 프레임 번호를 받는다. 다른 프레임이 필요한 유닛들은 틱별로 묶거나 번갈아 바꾸고, 쉬는 틱마다 Tileset을 되돌린다. 프레임을 바꾸는 틱에는 타일셋에 따라 모양이 바뀌는 중립 장식물을 만들지 않는다. 생성용 표(Sprites.dat Image, 이미지 칸 3개, Advanced Flags)는 `CreateUnit` 직후 같은 틱에 되돌린다.
- **바꾼 다음 틱에는 꼭 잠근다.** 다음 틱에 이어서 바꾸지 않을 거면 181로 anim 115에 잠가야 스프라이트 `351`이 새어 나오지 않는다.
- **색 껍데기 운반체에는 이동·공격 명령을 주지 않는다.** Script 193의 이동·공격 슬롯(`2`, `3`, `5`, `7`, `11`, `12`)은 선언되지 않은 곳을 가리킨다. `MoveUnit` 위치 이동과 오더 `23`·`119`·`181`만 쓴다.
- **범위와 행동 불가 상태를 거른다.** 운반체 종류 `228` 미만, 스프라이트 `517` 미만, 이미지 `999` 미만, 본체 원판 스크립트 `411` 미만만 쓰고, 투명 본체에는 실제 있는 유닛의 원판 iscript 번호만 넣는다. Status Flags의 행동 불가 비트(`0x400`), [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124), 경로 대기([Pathing Flags](reference.md#cunit-105) `0x02`)인 유닛은 오더를 걸지 않고 건너뛴다([상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)). Script 193의 사망 동작과 자식 이미지(`332`)는 18프레임 안에 끝나 풀로 돌아가고, 관련 스크립트에 무작위 분기가 없어 동기화 문제는 없다.
