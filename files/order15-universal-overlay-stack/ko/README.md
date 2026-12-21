# 유닛 위에 겹겹이 쌓는 덧그림

## 영상 설명
왼쪽 마린·질럿·배틀크루저는 원판, 오른쪽 같은 3기에 덧그림을 쌓는다.

- `[J]`를 누를 때마다 오른쪽 3기에 한 겹씩 쌓인다. 다크 아콘의 적홍 소용돌이 → 디펜시브 매트릭스 청록 방어막 → 주황 화염 → 사이언스 베슬 레이더 순서다.
- `[K]`: 오른쪽 3기가 북쪽으로 돌아 가운데 적(오버로드·파일런)을 쏜다. 레이더는 본체 방향을 따라 같이 돌고, 움직이고 쏘는 동안 바위가 생기지 않는다. 화면 글씨는 쌓인 겹 수다.

## 개념
```
 ① 표 세 칸 준비        ── 감염 뒤 종류 = 원래 종류 · 그 종류의 건설 그림 = 붙일 이미지 · 그 이미지의 전체 iscript = 0
 ② 1프레임 커맨드 센터  ── 종류를 커맨드 센터로, 체력은 절반 밑으로, 환영 비트·자기 표적을 걸고 감염 오더
        │
        ▼ 감염 완료 처리
 ③ 그림 한 겹           ── 엔진이 종류를 원래대로 돌리고 건설 그림을 본체 위에 얹는다
        │
        ▼ 다음 프레임 맨 앞
 ④ 원복                 ── 표 세 칸, 체력, 환영 비트를 되돌린다 → 그림 한 겹만 남는다
```

### ① 표 세 칸 준비 — 감염 결과를 '원래 종류 + 원하는 그림'으로
퀸이 체력이 절반 아래인 커맨드 센터를 감염시킬 때 쓰는 [Building Is Being Infested](reference.md#dat-orders-15) 오더는 감염이 끝나는 순간 대상을 [Units.dat - Infestation Unit](reference.md#eud-664980)의 종류로 바꾸고, 그 종류의 [Units.dat - Construction Animation](reference.md#eud-6610b0) 그림을 본체 스프라이트 위에 겹쳐 붙인다. 이 경로를 1프레임만 빌린다.
- Infestation Unit의 커맨드 센터 칸에 대상의 원래 종류 번호를 쓴다.
- 그 원래 종류의 Construction Animation에 붙일 원판 이미지 번호(`0`~`998`)를 쓴다.
- 그 이미지의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 둔다. 새로 생긴 이미지에 'Init·Death 말고는 무시' 표시가 새겨져, 공격·이동 모션이 없는 회전 포탑(`261`, `235` 등)을 붙여도 본체가 움직이거나 쏠 때 바위가 생기지 않는다.

```eps
// 전역 표 세 칸 (다음 프레임 맨 앞에서 원래 값으로 되돌린다)
function prepareOverlayTables(uid, imgId) {
    wwrite(0x664980, uid);              // Units.dat - Infestation Unit 표의 커맨드 센터(106) 고정 칸 = 원래 종류
    dwwrite(0x6610B0 + uid * 4, imgId); // Units.dat - Construction Animation 표 안 원래 종류 칸 = 붙일 이미지
    bwrite(0x66D4D8 + imgId, 0);        // Images.dat - Use Full Iscript 표 안 그 이미지 칸 = 0
}
```

### ② 1프레임 커맨드 센터 — 감염 경로를 통과시키는 위장
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md) · [현재 오더](concepts/current-order.md)

- [Unit Type](reference.md#cunit-64)을 `106`(커맨드 센터)으로 바꾼다.
- 감염은 체력이 절반 미만이어야 하므로, [HP](reference.md#cunit-08)가 커맨드 센터 원판 기준 748 이상이면 커맨드 센터 [Units.dat - Max HP](reference.md#eud-662350)의 4분의 1(최소 1)로 잠깐 낮춘다.
- [Status Flags](reference.md#cunit-dc)에 환영 비트(`0x40000000`)를 켠다. 엔진의 보급·점수·유닛 수 집계 경로 5곳이 모두 입구에서 바로 빠져나가 통계와 인구수가 흔들리지 않는다.
- [Order Target Unit](reference.md#cunit-5c)에 자기 자신을 넣는다. 소유권·팀 색 변경 처리가 소유자가 같은 걸 보고 그냥 빠져나가 선택 해제나 플레이어 목록 변동이 없다.
- [Remaining Build Time](reference.md#cunit-ac) `0`, [Main Order State](reference.md#cunit-4e) `2`, [Order Queue Timer](reference.md#cunit-85) `0`을 쓰고 [Main Order ID](reference.md#cunit-4d)에 `15`를 쓴다. 대기 없이 감염 완료 단계로 바로 들어간다.

```eps
function attachOverlay(u, imgId) {
    prepareOverlayTables(wread(u + 0x64), imgId);            // ①
    const ccHalf = dwread(0x662350 + 106 * 4) / 2;           // 전역 Units.dat - Max HP 표 안 커맨드 센터 칸의 절반
    if (dwread(u + 0x08) + 512 >= ccHalf) dwwrite(u + 0x08, ccHalf / 2); // HP를 절반 밑으로
    wwrite(u + 0x64, 106);                                   // Unit Type: 커맨드 센터
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x40000000);        // Status Flags: 환영 비트
    dwwrite(u + 0x5C, u);                                    // Order Target Unit: 자기 자신
    wwrite(u + 0xAC, 0);                                     // Remaining Build Time
    bwrite(u + 0x4E, 2);                                     // Main Order State 2
    bwrite(u + 0x85, 0);                                     // Order Queue Timer
    bwrite(u + 0x4D, 15);                                    // Building Is Being Infested
}
```

### ③ 그림 한 겹 — 엔진이 알아서 종류를 되돌리고 그림을 얹는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

감염 완료 처리는 유닛 종류를 Infestation Unit 값(원래 종류)으로 바꾸고, 그 종류의 Construction Animation 이미지를 본체 위에 붙인다.
- 새 이미지는 본체 주 이미지 바로 앞에 끼워져 늘 본체 위에 그려진다. 먼저 붙인 겹이 맨 위에 온다.
- [Images.dat - Graphics Turns](reference.md#eud-66e860)가 `1`인 회전 이미지(레이더 `261` 등)는 본체가 방향을 바꿀 때마다 32방향 프레임이 같이 돈다.
- 유닛이 `KillUnit`으로 죽으면 각 겹도 Death를 돌고 풀로 돌아가고, `RemoveUnit`이면 모든 겹이 바로 회수된다.

### ④ 원복 — 다음 프레임 맨 앞에서 되돌린다
감염 완료 처리가 체력을 최대치로 덮어쓰므로, 다음 프레임 트리거 맨 앞에서 원래 체력, 환영 비트, 표 세 칸을 되돌린다. 그림 한 겹만 계속 남는다.

## 주의 사항
- **표 세 칸은 모든 플레이어와 유닛이 같이 쓴다.** 바뀐 1프레임 동안 맵의 다른 커맨드 센터가 퀸 감염을 마치면 그 임시 종류로 바뀔 수 있고, 그 종류의 건물이 건설을 시작하면 임시 그림이 쓰일 수 있다. 원판 Use Full Iscript가 `1`인 이미지(`261`, `235` 등)를 붙이는 그 1프레임에 다른 곳에서 같은 이미지가 새로 생기면 'Init·Death만' 표시가 같이 복사된다.
- **한 프레임에 1기, 1겹씩만 붙인다.** Infestation Unit의 칸 하나를 같이 쓰기 때문이다. 여러 기에 여러 겹을 쌓을 때는 프레임당 1기씩 대기열로 돌린다(3기에 4겹이면 12프레임, 약 0.5초).
- **붙이면 안 되는 유닛을 미리 거른다.** 벌처는 마인 개수가 든 [Vulture - Spider Mines](reference.md#cunit-c0) 칸을 주소로 읽어 게임이 꺼지고, 캐리어·리버는 같은 칸의 격납고 목록이 망가진다([탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)). 착지 건물은 파일런 목록이 제자리를 도는 고리가 되어 멈추거나 벙커 등 18종이 애니메이션 20에서 바위를 만든다. 탱크·골리앗의 포탑 보조 유닛은 서로를 부르다 꺼진다. [Build Queue 1](reference.md#cunit-98)이 진행 중인 유닛과 [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 켜진 유닛도 뺀다.
- **Init이 무한 반복이고 Death가 `end`로 끝나는 이미지를 고른다.** 그래야 죽을 때 남는 찌꺼기가 없다. 무난한 예: `983`(다크 아콘 적홍 소용돌이), `371`(디펜시브 매트릭스 청록 방어막), `450`(주황 화염), `380`(이레디에이트 녹색 구름), `359`(프로토스 발광 고리), `261`(32방향 사이언스 베슬 레이더), `235`(32방향 골리앗 포탑).
- **붙인 직후 예약 명령이 지워진다.** 대상은 기본 대기 오더([Units.dat - Idle Order](reference.md#eud-664898))로 바뀌므로 이동·공격 명령은 붙이기가 끝난 뒤에 내린다.
