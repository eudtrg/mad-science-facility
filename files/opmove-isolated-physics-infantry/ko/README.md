# 서서히 가속하고 미끄러지듯 서는 보병

## 영상 설명
- `[J]` 경주: 같은 물리값(최고 속도 1536, 가속도 36)을 준 일반 마린은 첫 걸음에 속도가 1024로 튀어 오른다. 이 기법의 마린은 0에서 1536까지 서서히 올렸다가 목적지 앞에서 0으로 줄이며 선다. 화면 글씨는 두 마린의 속도와 보조 유닛의 이동 단계(3)다.
- `[K]` 마린·질럿·히드라리스크·드라군 4종이 생성 뒤 트리거 반복 없이 관성 곡선을 그리며 달린다.
- `[L]` 차체가 죽으면 보병 모습의 보조 유닛도 함께 사라진다. 그 뒤에 만든 일반 시즈 탱크는 원판 모습 그대로 싸우고 시즈 모드로 바뀐다.

## 개념
```
 생성 틱: CreateUnit 앞뒤로 DAT 다섯 칸을 바꿨다가 같은 틱에 되돌린다
   차체 = 에드먼드 듀크 탱크(23)  ── 안 보이는 차체 · 이동 방식 0 · 최고 속도 · 가속도
     └─ 보조 유닛(24)            ── flingy를 보병으로 바꿔 보병 모습 · 무기 없음
        │
        ▼ 그 뒤 매 틱 (트리거 없음)
 ① 걷기 애니메이션의 move  ── 보조 유닛 자기 속도 칸만 덮어쓴다
 ② 차체                     ── flingy 물리로 가속 · 선회 · 감속, 덮어쓰기가 닿지 않는다
 ③ 엔진의 본체·포탑 동기화  ── 보조 유닛을 차체 위치·방향에 붙이고 걷기·멈춤 애니메이션을 바꾼다
```

### ① 속도 덮어쓰기 — 물리 이동을 켠 보병이 망가지는 이유
→ 개념 카드: [flingy](concepts/flingy.md)

원판 보병은 iscript가 움직임을 맡는 이동 방식 2를 쓴다. 걷기 애니메이션 안의 `move` 명령이 걸음마다 그 유닛의 [Move Speed](reference.md#cunit-3c)를 직접 덮어쓴다.
- 그래서 일반 보병에 [Flingy Movement Type](reference.md#cunit-27) `0`(flingy 물리 이동)과 [Flingy Acceleration](reference.md#cunit-48)만 넣으면, 첫 걸음에 속도가 고정값(마린은 `1024`)으로 되돌아가 가속 곡선과 제동이 무너진다.
- 덮어쓰기가 일어나는 곳은 걷기 애니메이션을 돌리는 유닛 자신이다. 이 점을 이용해 걷는 그림과 실제로 움직이는 몸을 서로 다른 유닛으로 나눈다.

### ② 보조 유닛에 가두기 — move가 차체 속도에 닿지 않는다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

에드먼드 듀크 탱크(23)를 차체로 만들면 엔진이 포탑 보조 유닛(24)을 같은 생성 과정에서 붙인다. 엔진은 보조 유닛의 iscript를 돌릴 때 실행 대상 유닛을 보조 유닛으로 바꾼다.
- 보병 모습을 입힌 보조 유닛이 실행하는 `move`는 보조 유닛의 [Move Speed](reference.md#cunit-3c)에만 적히고 차체의 속도 칸에는 닿지 않는다.
- 엔진의 본체·포탑 동기화가 차체 이동에 맞춰 보조 유닛의 32방향 회전, 0픽셀 위치 맞춤, 걷기(`Walking`)·걷다 멈춤(`WalkingToIdle`) 애니메이션 전환을 그대로 넘겨준다. 그래서 생성 뒤에 트리거 반복이 필요 없고, 차체가 죽으면 보조 유닛도 엔진이 함께 거둔다.
- 이때 보조 유닛의 [Movement State](reference.md#cunit-97)는 `3`으로 유지된다.

차체 개체에는 생성 직후 한 번만 물리값을 넣는다: [Flingy Movement Type](reference.md#cunit-27) `0`, [Flingy Top Speed](reference.md#cunit-34) `1536`, [Flingy Acceleration](reference.md#cunit-48) `36`, [Flingy Turn Radius](reference.md#cunit-22) `36`~`48`. 처음 한 번은 보조 유닛 24의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0)을 `130`(무기 없음)으로, 차체 flingy의 [Flingy.dat - Halt Distance](reference.md#eud-6c9930)를 `14569`로 맞춰 감속이 시작되는 거리를 정한다.

```eps
function applyHullPhysics(u, topSpd, accel, turnRate) {
    if (u == 0) return;
    var tr = turnRate;
    if (tr < 1) tr = 1;
    else if (tr > 126) tr = 126;   // 회전 속도 0은 크래시
    bwrite(u + 0x27, 0);           // 이동 방식 0: flingy 물리
    dwwrite(u + 0x34, topSpd);     // 최고 속도
    wwrite(u + 0x48, accel);       // 가속도
    bwrite(u + 0x22, tr);          // 회전 속도
}
```

### ③ 생성 브래킷 — DAT 다섯 칸을 한 틱만 바꾼다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

`CreateUnit` 바로 앞에서 다섯 칸을 바꾸고, 바로 뒤 같은 틱에 원래 값으로 되돌린다.
- 차체 스프라이트의 [Sprites.dat - Image](reference.md#eud-666160)를 `250`(포탑 부착 표가 있는 탱크 차체 이미지)으로 둔다. 차체 스프라이트 번호는 차체 flingy의 [Flingy.dat - Sprite](reference.md#eud-6ca318)에서 읽는다.
- 이미지 250의 [Images.dat - Graphics Turns](reference.md#eud-66e860)를 `0`으로 끈다. 이 값은 만들어지는 이미지 개체의 플래그로 복사되므로, 탱크 부착 표의 좌우 반전 부호가 바뀔 때 생기는 미세한 흔들림이 사라진다.
- 이미지 250의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 꺼서 선언되지 않은 애니메이션을 막고, [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `76`(차체가 안 보이는 스크립트)으로 둔다.
- 보조 유닛 24의 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)를 보병 flingy로 바꾼다: 마린 `78`, 질럿 `49`, 히드라리스크 `8`, 드라군 `40`.

다섯 칸을 같은 틱에 모두 되돌리므로, 그 뒤에 만드는 일반 시즈 탱크(5·6)는 원판 모습과 회전, 포격, 시즈 모드 변신을 그대로 쓴다. 만든 차체는 생성 전에 읽어 둔 [First Empty Unit](reference.md#eud-628438) 값으로 찾고, 값이 바뀌었고 [Unit Type](reference.md#cunit-64)이 23일 때만 물리값을 넣는다.

```eps
var u = dwread(0x628438);              // 다음에 만들 유닛 자리
CreateUnit(1, UID_HULL, loc, owner);   // 차체 23 + 보병 모습 보조 유닛 24

wwrite(SPRITES_IMG + hullSpr * 2, oSprImg);     // 같은 틱에 다섯 칸 복원
bwrite(IMAGES_DIR + IMG_TANK, oImgDir);
bwrite(IMAGES_FULL + IMG_TANK, oImgFull);
dwwrite(IMAGES_ISC + IMG_TANK * 4, oImgIsc);
bwrite(UNITS_FLINGY + UID_SUB, oSubFid);

if (dwread(0x628438) == u) return 0;
if (wread(u + 0x64) != UID_HULL) return 0;
applyHullPhysics(u, topSpd, accel, turnRate);
```

## 주의 사항
- **바꾼 DAT의 적용 범위를 알고 쓴다.** 보조 유닛 24의 [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0)은 모든 플레이어의 에드먼드 듀크 포탑 전체에 걸린다(일반 시즈 탱크 5·6과는 따로다). [Flingy.dat - Halt Distance](reference.md#eud-6c9930)는 차체 flingy를 같이 쓰는 유닛 전체에 걸린다. 생성 브래킷의 다섯 칸은 `CreateUnit` 직후 같은 틱에 꼭 되돌린다.
- **보조 유닛 24의 [Units.dat - Advanced Flags](reference.md#eud-664080)는 건드리지 않는다.** 원판 값 `0x30000010` 그대로 둬야 보조 유닛의 [Movement State](reference.md#cunit-97)가 `3`으로 유지된다. 바꾸면 격리가 깨진다.
- **회전 속도는 `1`~`126`만 쓴다.** 움직이는 차체의 [Flingy Turn Radius](reference.md#cunit-22)에 `0`을 쓰면 크래시가 난다.
- **싸우지 않는 보행 전용이다.** 보조 유닛의 무기를 비워 두었다. 차체가 안 보이는 스크립트를 쓰므로 한 번 클릭은 그냥 지나가고, 드래그 상자나 부대지정으로 고른다.
