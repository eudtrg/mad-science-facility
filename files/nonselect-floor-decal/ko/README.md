# 클릭되지 않는 바닥 그림

## 영상 설명
- 1막: 바위·용암·수정 바닥 그림이 게임 중에 하나씩 깔리고, 유닛들이 그 위를 그냥 걸어 지나간다.
- 2막: 드래그 상자로 훑으면 유닛만 골라지고 바닥 그림은 안 잡힌다. SCV가 용암 그림 바로 위에 서플라이 디폿을 짓는다.
- 3막: 같은 바닥 그림 조각들이 화면 밖 구석으로 걷혔다가 새 자리에 다시 깔린다.

## 개념
```
 ① 바닥 깔개 종류      ── 테란 신호소를 높이 0·공중·무적·아주 작은 상자로 고친다
        │
        ▼ 생성하는 동안만
 ② 그림 갈아끼우기      ── 신호소 그림을 바닥 이미지로 바꿔 구석에 만들고 바로 되돌린다 → 조각 풀
        │
        ▼ 깔 때
 ③ 보조 유닛 비트로 옮기기 ── 0x10을 켠 채 MoveUnit → 위치 검색 목록에 안 들어가 클릭·드래그·건설에서 빠진다
        │
        ▼ 걷을 때
 ④ 회수 오더           ── 구석 좌표와 오더 155 → 엔진이 옮기면서 위치 검색 목록에 다시 넣는다
```

### ① 바닥 깔개 종류 — 신호소를 바닥에 붙인다
시작할 때 [Terran Beacon](reference.md#dat-units-195)(스프라이트 [Terran Beacon](reference.md#dat-sprites-284))을 한 번 고친다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)를 `0x20000004`로 둔다. 건물 표시를 빼고 공중·무적으로 만든다.
- [Units.dat - Unit Dimensions](reference.md#eud-6617c8)의 네 방향을 모두 `1`로 둔다. 중심에서 사방 1픽셀, 양쪽 경계를 포함해 3×3픽셀 상자가 된다.
- [Units.dat - Building Dimensions](reference.md#eud-662860)를 `0x00030003`(3×3픽셀)으로 줄인다.
- [Units.dat - Elevation Level](reference.md#eud-663150)을 `0`으로 둔다. 스프라이트는 높이가 낮은 것부터 그려지므로, 높이 `4`인 지상 유닛보다 먼저 그려져 바닥처럼 깔린다.

### ② 그림 갈아끼우기 — 생성 순간에만 바꾸고 되돌린다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

이미지와 iscript는 유닛이 생길 때 한 번 복사된다. 생성 직전에만 바꾸고 직후에 되돌려도 만든 조각은 그 모양을 그대로 지닌다.
- [Sprites.dat - Image](reference.md#eud-666160)의 284번 칸을 원하는 바닥 이미지 번호로 바꾼다(예: [2/28 Ash](reference.md#dat-images-605)).
- 그 이미지의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `89`(멈춰 있고 돌지 않는 스크립트)로, [Images.dat - Graphics Turns](reference.md#eud-66e860)·[Images.dat - Clickable](reference.md#eud-66c150)·[Images.dat - Use Full Iscript](reference.md#eud-66d4d8)·[Images.dat - Drawing Function](reference.md#eud-669e28)을 `0`으로 둔다.
- 구석 좌표에 P1 소유로 만들고 원래 값을 되돌린 뒤 `GiveUnits`로 P12에 넘긴다. `CreateUnit`은 P12로는 만들지 않기 때문이다. 이렇게 만든 조각들이 구석 풀이 된다.

```eps
const oImg = wread(0x666160 + 284 * 2); const oScr = dwread(0x66EC48 + 605 * 4);
wwrite(0x666160 + 284 * 2, 605);          // Sprites.dat - Image: 바닥 그림
dwwrite(0x66EC48 + 605 * 4, 89);          // Iscript ID: 정지·비회전
bwrite(0x66E860 + 605, 0); bwrite(0x66C150 + 605, 0);
bwrite(0x66D4D8 + 605, 0); bwrite(0x669E28 + 605, 0);
CreateUnit(1, "Terran Beacon", $L("LocHome"), P1);
wwrite(0x666160 + 284 * 2, oImg); dwwrite(0x66EC48 + 605 * 4, oScr);
GiveUnits(1, "Terran Beacon", P1, $L("LocHome"), P12);
```

### ③ 보조 유닛 비트로 옮기기 — 위치 검색 목록에서 빠진다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

`MoveUnit`하는 순간에만 신호소의 Advanced Flags에 보조 유닛 비트 `0x10`을 켜면, 옮겨진 조각은 위치 검색 목록에 등록되지 않는다. 그래서 클릭, 드래그, 건설 배치, 다음 `MoveUnit`의 대상에서 모두 빠진다. 옮긴 바로 그 자리에서 비트를 끈다.

```eps
DoActions(
    SetMemoryX(0x664080 + 4 * 195, SetTo, 0x10, 0x10),   // 보조 유닛 비트 켜기
    MoveUnit(1, "Terran Beacon", P12, $L("LocFrom"), $L("LocTo")),
    SetMemoryX(0x664080 + 4 * 195, SetTo, 0, 0x10)       // 바로 끄기
);
```

### ④ 회수 오더 — 구석으로 돌려보내며 다시 등록한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

`0x10`이 꺼진 상태에서 조각의 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 구석 좌표를 쓰고, [Main Order ID](reference.md#cunit-4d) `155`([Unknown CTF COP 2](reference.md#dat-orders-155)), [Main Order State](reference.md#cunit-4e) `0`, [Order Signal](reference.md#cunit-4f) 비트 0을 함께 넣는다.
- 엔진이 조각을 그 좌표로 옮기면서 위치 검색 목록에 다시 넣어 준다. 그 뒤로는 ③처럼 다시 `MoveUnit`으로 깔 수 있다.
- 다음 프레임에 오더를 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 되돌린다. 같은 풀 조각을 몇 번이고 걷었다 다시 깐다.

## 주의 사항
- **`0x10`을 켠 채 만들지 않는다.** 그 상태로 `CreateUnit`한 유닛을 `RemoveUnit`하면 소유 유닛 수가 음수로 넘어간다. 구석 풀은 `0x10` 없이 만들어 두고 `MoveUnit`과 오더 155로 돌려 쓴다.
- **보조 유닛 비트는 같은 액션 묶음 안에서 켜고 끈다.** Advanced Flags는 모든 플레이어의 신호소가 같이 쓰므로, 켜 둔 채 넘어가면 그동안 만들어지거나 옮겨지는 신호소도 같이 목록에서 빠진다.
- **조각 하나가 유닛·스프라이트·이미지를 하나씩 쓴다.** 유닛 1,700, 스프라이트 2,500, 이미지 5,000 한도 안에서 쓰고, 조각마다 미니맵에 작은 점이 남는다.
- **고친 신호소는 원래 용도로 같이 쓸 수 없다.** 그 종류의 Units.dat 값을 맵 전체에서 바꾼다.
- **회수 오더는 다음 프레임에 되돌린다.** 프레임 단위로 도는 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`) 환경에서 쓴다.
