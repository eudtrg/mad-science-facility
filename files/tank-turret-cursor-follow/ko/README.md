# 플레이어마다 마우스를 따라다니는 그림

## 영상 설명
P1 화면과 P2 화면을 나란히 보여 준다. 각 화면에 점선원·원·빨간 조준점이 그 플레이어의 마우스 커서 자리에 붙어 있다.

- 1단계는 P1만, 2단계는 P2만 마우스를 움직인다. 움직이는 쪽 화면에서만 그림이 커서를 따라가고, 다른 쪽 화면의 그림은 그 플레이어의 커서 자리에 그대로 있다. 화면 글씨의 APM은 계속 0이다.
- 3단계는 전투 중에 화면 위쪽에 카이다린 수정 3개가 목숨 표시로 고정되어, 화면을 옮겨도 같은 자리에 남는다. 마린이 줄면 수정 하나가 꺼진다.

## 개념
```
 ① 포탑 그림 바꾸기   ── 생성 1프레임 전, 시즈 탱크 포탑 스프라이트의 이미지와 그 이미지 속성 5칸을 바꾼다
        │
        ▼ 다음 프레임
 ② 본체 만들고 숨기기 ── P1로 만들어 P12로 넘기고 무적. 본체는 구석에 두고 3프레임 뒤 표를 되돌린다
        │
        ▼ 매 프레임 (하이퍼 트리거)
 ③ 로컬 좌표 쓰기     ── 자기 화면·마우스 좌표를 본체 정지 좌표에 쓰면 포탑 그림만 그 자리로 간다
```

### ① 포탑 그림 바꾸기 — 보여 줄 이미지를 포탑 자리에
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

본체를 만들기 1프레임 전에 아래 값을 원래 값과 함께 저장해 두고 바꾼다.
- 시즈 모드 탱크 포탑 스프라이트(`243`)의 [Sprites.dat - Image](reference.md#eud-666160) 칸(원래 `254`)에 보여 줄 이미지 번호를 쓴다. 골리앗을 쓸 때는 포탑 스프라이트 `233`(원래 `235`)을 바꾸고 `"Terran Goliath"`로 만든다. 나머지 절차는 같다.
- 보여 줄 이미지의 속성 5칸: [Images.dat - Iscript ID](reference.md#eud-66ec48) `89`(멈춰 있고 돌지 않는 스크립트), [Images.dat - Graphics Turns](reference.md#eud-66e860) `0`(방향별 프레임 회전 끔), [Images.dat - Clickable](reference.md#eud-66c150) `0`(클릭 판정 끔), [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0`(추가 애니메이션 끔), [Images.dat - Drawing Function](reference.md#eud-669e28) `0`(보통 그리기, 선택원을 고대비로 그리려면 `13`).
- 시연은 속 빈 점선원(`574`)과 속 빈 원(`563`)을 그리기 방식 `13`으로, 빨간 조준점(`233`)을 방식 `14`로 커서에 붙이고, 카이다린 수정(`396`, 방식 `0`) 3개를 화면 고정 표시로 쓴다.

```eps
// 생성 1프레임 전: 전역 dat 표 안의 고정 칸 6개 (원래 값은 따로 저장해 둔다)
function prepareTurretImage(imageId, drawFunc) {
    dwwrite(0x66EC48 + imageId * 4, 89);  // Images.dat - Iscript ID: 멈춘 스크립트
    bwrite(0x66E860 + imageId, 0);        // Images.dat - Graphics Turns
    bwrite(0x66D4D8 + imageId, 0);        // Images.dat - Use Full Iscript
    bwrite(0x669E28 + imageId, drawFunc); // Images.dat - Drawing Function
    bwrite(0x66C150 + imageId, 0);        // Images.dat - Clickable
    wwrite(0x666346, imageId);            // Sprites.dat - Image 표의 포탑 스프라이트(243) 칸
}
```

### ② 본체 만들고 숨기기 — 포탑만 보이는 P12 무적 탱크
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
- `CreateUnit` 직전에 [First Empty Unit](reference.md#eud-628438)을 읽어 본체 주소를 얻는다.
- P12로 바로 만들면 생성이 건너뛰어지므로 P1로 만들고, 그 로케이션의 1기만 `GiveUnits`로 P12에 넘긴 뒤 무적을 건다.
- 본체는 카메라가 닿지 않는 구석에 둔다. 다만 모든 플레이어의 시야 안에 있어야 포탑 그림이 그려진다.
- 포탑 초기화가 끝나는 생성 3프레임 뒤에 ①에서 바꾼 6칸을 원래 값으로 되돌린다. 그러면 맵의 다른 일반 탱크나 같은 이미지에는 영향이 남지 않는다. 여러 개를 만들 때는 4프레임 간격으로 하나씩 만든다.
- 본체까지 클릭에서 빼거나 차체·그림자 그림을 감추려면 그 처리를 따로 더한다.

### ③ 로컬 좌표 쓰기 — 포탑은 본체 정지 좌표만 본다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

시즈 탱크 포탑은 매 프레임 본체의 [Halt X Coordinate](reference.md#cunit-2c)와 [Halt Y Coordinate](reference.md#cunit-30)을 읽어 자기 그림 위치만 맞춘다. 시즈 모드 본체는 고정 상태라 이 값이 본체 이동이나 충돌 판정에 쓰이지 않고, 본체는 구석 제자리에 남는다.
- [Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0)를 `0`으로 두고 매 프레임 [Screen Coordinate X](reference.md#eud-628448)·[Screen Coordinate Y](reference.md#eud-628470)와 [Mouse Coordinate X](reference.md#eud-6cddc4)·[Mouse Coordinate Y](reference.md#eud-6cddc8)를 읽는다.
- 목표 좌표(화면 좌표 + 마우스 좌표 + 보정값)에 256을 곱해 Halt X·Y에 쓰고, [Movement State](reference.md#cunit-97)를 `0x24`로 고정해 포탑이 좌표를 따라가는 상태를 유지한다. 그림 하나당 매 프레임 쓰기 3번이다.
- 그대로 두면 1프레임 늦게 따라오므로, 직전 프레임 대비 화면·마우스 이동량을 한 번씩 더 더해 앞질러 맞춘다.
- 화면 고정 표시는 마우스 항 대신 화면 안의 고정 오프셋을 더한다.
- 보정값은 이미지 중심 차이에 맞춘다. 시연에서 두 원은 (+9, +14), 빨간 조준점은 (0, 0)으로 화살표 끝에 바로 맞춘다.

```eps
function setTurretPos(body, tx, ty) {
    if (isSafeLocalTurret(body) == 0) return 0;      // 살아 있는 P12 무적 본체만
    dwwrite(body + 0x2C, tx * 256);                  // Halt X Coordinate
    dwwrite(body + 0x30, ty * 256);                  // Halt Y Coordinate
    bwrite(body + 0x97, 0x24);                       // Movement State: 포탑 좌표 추종
    return 1;
}
// sx·sy = 화면 좌표, mx·my = 마우스 좌표 (매 프레임 읽은 로컬 값), p가 붙으면 직전 프레임 값
function followCursor(body, ox, oy, lead) {
    var tx = sx + (sx - psx) + mx + ox;              // 화면 이동량만큼 앞질러
    var ty = sy + (sy - psy) + my + oy;
    if (lead == 1) { tx += mx - pmx; ty += my - pmy; } // 마우스 이동량도 앞질러
    return setTurretPos(body, tx, ty);
}
```
- 화면·마우스 좌표는 플레이어마다 다른 로컬 값이라, 각 화면에 자기 커서를 따라가는 그림이 따로 그려진다. 포탑은 활성 유닛 처리 목록에 들지 않고, 본체도 P12 무적이라 적을 겨누지 않는다. 그래서 포탑 위치가 플레이어마다 달라도 방이 갈리지 않고, 명령 패킷을 보내지 않으니 APM도 들지 않는다.

## 주의 사항
- **본체는 반드시 P12로 넘기고 무적을 건다.** P1 소유인 채로 두면 적이 다가와 포탑이 표적을 잡는 순간 2인 판에서 바로 방이 갈린다.
- **바꾼 6칸은 생성 직전부터 3프레임 동안 맵 전체에 걸린다.** 포탑 스프라이트 이미지와 대상 이미지 속성 5칸은 모든 플레이어가 같이 쓰므로, 3프레임 뒤에 꼭 되돌린다.
- **포탑 이미지에는 유효한 iscript(예: `89`)와 Use Full Iscript `0`을 같이 준다.** 없는 스크립트를 끝내거나 선언되지 않은 동작을 부르는 오류를 막는다.
- **시야 밖이면 그려지지 않는다.** 본체가 그 플레이어의 시야 밖이거나 그림이 놓일 자리가 아직 안 밝힌 검은 안개면 안 보이고, 회색 안개에서는 어둡게 보인다.
- **보이기만 하는 표시다.** 커서 좌표를 스킬 판정 같은 게임 진행에 쓰려면 따로 동기화해야 한다.
