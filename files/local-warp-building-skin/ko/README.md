# 창마다 다르게 보이는 프로토스 건물

## 영상 설명
왼쪽은 P1 창, 오른쪽은 P2 창이다. 프로브가 워프하는 건물은 모두 진짜 파일런이고, 왼쪽 파일런 2기는 아무것도 바꾸지 않은 대조군이다.

- `[J]`: 오른쪽에 파일런 3기를 워프하면 P1 창에는 포톤 캐논으로, P2 창에는 파일런으로 완성된다.
- `[K]`: 다음 2기는 P1 창에 게이트웨이, P2 창에 옵저버토리로 완성되고, 왼쪽 아래에 바꾸지 않고 워프한 1기는 양쪽 다 원래 파일런 그대로다.
- `[L]`: 무대를 지우고 되돌리면 두 창 모두 원래 외형으로 돌아온다.

## 개념
```
 ① 완료 직전 1틱   ── 워프 오더가 마지막 단계에서 완료 신호를 켠 프레임을 잡는다
        │
        ▼ 그 1틱 동안
 ② 로컬 이미지 쓰기 ── 창마다 Local Nation ID를 보고 표에 다른 이미지 번호를 쓴다
        │
        ▼ 다음 프레임
 ③ 완료 처리        ── 엔진이 표를 다시 읽어 건물의 마지막 그림을 만든다 → 창마다 다른 그림이 남는다
        │              같은 프레임 시작에 모든 창이 표를 원래 값으로 되돌린다
        ▼
 ④ 동기 검사 밖     ── 그림은 동기 검사에 들어가지 않아서 방이 갈리지 않는다
```

### ① 완료 직전 1틱 — 워프가 끝나는 프레임을 정확히 잡는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

프로토스 건물의 워프 오더 [Building Is Constructed (Protoss)](reference.md#dat-orders-48)는 건설 시간([Remaining Build Time](reference.md#cunit-ac)이 0이 될 때까지), 워프 텍스처(상태 1), 워프 섬광(상태 2)을 거쳐 상태 3에 머문다.
- 엔진은 한 프레임 안에서 오더 처리를 먼저 하고 스프라이트 갱신을 나중에 한다. 그래서 워프 섬광이 끝나는 프레임의 뒷부분에서 [Order Signal](reference.md#cunit-4f)의 비트 0이 켜진다.
- 그 뒤 도는 트리거에서 [Main Order ID](reference.md#cunit-4d) `48`, [Main Order State](reference.md#cunit-4e) `3`, 신호 비트 0 켜짐이 동시에 맞는 건 정확히 1프레임뿐이다. 살아 있는지([HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c)가 0이 아님)도 같이 본다.

```eps
function isWarpCompletionTick(u) {
    if (dwread(u + 0x08) == 0 || dwread(u + 0x0C) == 0) return 0; // HP·Sprite
    if (bread(u + 0x4D) != 48) return 0;  // Main Order ID: Building Is Constructed (Protoss)
    if (bread(u + 0x4E) != 3) return 0;   // Main Order State 3
    return bread(u + 0x4F) & 1;           // Order Signal 비트 0
}
```

### ② 로컬 이미지 쓰기 — 그 1틱에만 창마다 다른 값을 쓴다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

건물 스프라이트의 [Sprite ID](reference.md#csprite-08)(파일런 `214`)를 읽어, 그 칸의 [Sprites.dat - Image](reference.md#eud-666160)에 [Local Nation ID](reference.md#eud-512684)에 따라 다른 이미지 번호를 쓴다.
- 예: P1 창은 포톤 캐논 `183`·게이트웨이 `171`, P2 창은 파일런 `189`·옵저버토리 `161`.
- 바로 다음 프레임 시작에 모든 창이 같은 원래 번호(`189`)로 되돌린다. 이후에 워프하는 다른 파일런은 원래 외형 그대로다.

```eps
const SPRITES_IMAGE_TABLE = 0x666160; // 전역 Sprites.dat - Image 표 시작(스프라이트마다 2바이트)

function applyLocalWarpSkin(u, spriteId, p1Img, p2Img) {
    if (isWarpCompletionTick(u) == 0) return 0;
    const me = dwread_epd(EPD(0x512684)) & 0xFF;   // 전역 Local Nation ID: 창마다 다른 값
    if (me == 0) wwrite(SPRITES_IMAGE_TABLE + spriteId * 2, p1Img);
    else wwrite(SPRITES_IMAGE_TABLE + spriteId * 2, p2Img);
    return 1;                                      // 반환값은 모든 창이 같다
}
// 다음 프레임 시작, 모든 창에서: wwrite(SPRITES_IMAGE_TABLE + spriteId * 2, 189);
```

### ③ 완료 처리 — 엔진이 표를 다시 읽고 그림을 굳힌다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

다음 프레임에 상태 3의 완료 처리가 [Sprites.dat - Image](reference.md#eud-666160)에서 그 스프라이트 번호의 값을 다시 읽는다. 원래 이미지를 걷어 내고 건물의 마지막 이미지를 새로 만든 뒤, Built 애니메이션(`16`)을 재생하고 완성 상태([Status Flags](reference.md#cunit-dc)의 비트 0)로 빠져나온다.
- 각 창은 자기 창에 쓰인 번호로 이미지를 만들었으므로 창마다 다른 그림이 남는다.
- 이미 만들어진 이미지는 그 뒤 표를 되돌려도 바뀌지 않는다.

### ④ 동기 검사 밖 — 그림은 창마다 달라도 된다
멀티플레이 동기 검사는 유닛의 종류·체력·실드·에너지·좌표, 자원, 공유 난수 시드, 타일 시야만 해시한다. [Sprites.dat - Image](reference.md#eud-666160)와 스프라이트·이미지 구조체는 들어가지 않는다.
- 바꿔 넣은 이미지의 Init(0)·Built(16)·Death(1) 스크립트가 공유 난수를 쓰지 않으면 두 창의 난수 시드가 비트 단위로 같게 유지된다.
- DAT 표는 원래 공유 상태지만, 이 칸은 그림을 만들 때만 읽히고 그 1틱 안에서만 다르기 때문에 예외로 쓸 수 있다.

## 주의 사항
- **표는 같은 종류 건물 전체가 같이 쓴다.** 완료 직전 1틱에만 쓰고 다음 프레임 시작에 모든 플레이어가 원래 값으로 되돌려야 같은 종류의 다른 건물이 물들지 않는다. 2기 이상이 같은 프레임에 완료 신호를 받으면 둘 다 같은 로컬 이미지를 받으므로, 서로 다른 외형을 줄 건물은 10프레임 이상 간격을 두고 배치한다.
- **로컬 분기 안에서는 표 쓰기 말고 아무것도 바꾸지 않는다.** 공유 변수·유닛 상태·트리거 흐름이 한 창에서만 바뀌면 방이 갈린다. [Sprites.dat - Image](reference.md#eud-666160)는 4바이트로 묶인 두 칸이 모두 `999` 미만일 때만 반영되므로 이미지 번호는 `0`~`998`로 쓴다.
- **Built 애니메이션이 없는 이미지는 넣지 않는다.** 완료 직후 엔진이 애니메이션 16을 강제로 부르므로, 전체 iscript를 쓰면서 16이 없는 전투 유닛 이미지는 유닛 위 124픽셀에 바위(고인돌)를 만든다.
- **스크립트나 피해 처리가 난수를 쓰면 방이 갈린다.** 어시밀레이터(`158`)처럼 Built에 `waitrand`가 있는 이미지는 한 창에서만 공유 난수를 써서 완료 즉시 방이 갈린다. 건물 체력이 깎일 때도 주 이미지의 손상 덧그림 단계 수에 따라 난수로 불꽃 위치를 뽑으므로, 피해를 받는 건물은 두 창 이미지의 손상 단계 수를 맞추거나 실드·무적으로 체력이 깎이지 않게 둔다.
- **무난하게 쓸 수 있는 이미지는 정해져 있다.** 파일런(`189`), 포톤 캐논(`183`), 게이트웨이(`171`), 옵저버토리(`161`), 로보틱스 퍼실리티(`192`), 플릿 비콘(`208`)은 Init·Built·Death에 난수가 없고 Built 애니메이션이 제대로 있다.
