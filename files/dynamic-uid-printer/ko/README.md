# 버프까지 복사하는 유닛 프린터

## 영상 설명
가운데 프린터(쌍둥이 부화 그림)가 `[J]`를 누를 때마다 유닛 하나를 찍어 내고, 찍힌 유닛은 옆 진열 자리로 간다.

- 배틀크루저, 질럿, 울트라리스크가 차례로 나오고, 셋 다 디펜시브 매트릭스를 두른 채 나온다. 보호막 그림은 유닛 크기에 맞는다.
- `[K]`로 매트릭스 복제를 끈 뒤 찍은 드라군은 맨몸으로 나온다.

## 개념
```
 ① 프린터 준비      ── 민간인 그림을 두 점 .lob를 가진 쌍둥이 부화 이미지 56으로 바꾼다
        │
        ▼ 찍을 때 한 프레임만
 ② 종류 바꾸고 부화 ── 프린터 종류를 uid로, 그 종류에 쌍둥이 플래그를 켜고 Zerg Birth를 건다
        │
        ▼ 쌍둥이 생성 분기
 ③ 새 유닛과 상태 복제 ── .lob 두 번째 점에 uid 유닛을 만들고 프린터의 상태이상 칸을 통째로 복사
        │
        ▼ 다음 프레임
 ④ 프린터 되돌리기  ── 종류·명령 카드·오더·플래그를 원래대로
```

### ① 프린터 준비 — 두 점 좌표를 가진 이미지를 단다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)
쌍둥이 생성 루틴은 프린터 주 이미지의 `.lob` 오프셋 두 점을 읽어, 0번 점으로 프린터를 옮기고 1번 점에 새 유닛을 만든다. 이 루틴은 `.lob` 포인터가 비었는지 보지 않으므로, 두 점짜리 `.lob 57`을 가진 원판 이미지 `56`(쌍둥이 부화)을 프린터에 달아 둔다.
- 프린터는 민간인(`15`)이다. [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318)로 스프라이트 번호(`226`)를 찾고, 그 스프라이트의 [Sprites.dat - Image](reference.md#eud-666160)를 `56`으로 바꾼다.
- [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)의 이미지 `56` 칸을 `0`으로 잠근다. 이미지 56에 없는 애니메이션 `2..12`로 들어가 유닛 위에 바위(고인돌)가 생기는 것을 막는다.

### ② 종류 바꾸고 부화 — 한 프레임 동안 프린터가 찍을 유닛이 된다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)
저그 부화 오더 [Zerg Birth](reference.md#dat-orders-41)는 매 프레임 실행된다. [Order Signal](reference.md#cunit-4f)의 부화 완료 비트(`4`)와 그 유닛 종류 [Units.dat - Advanced Flags](reference.md#eud-664080)의 `0x400`(한 알에서 두 마리)이 모두 켜져 있으면 쌍둥이 생성 루틴으로 간다. 이때 공중 유닛을 위로 42픽셀 올리는 보정은 하지 않는다.
- 찍을 유닛 번호 `uid`의 고급 플래그에 `0x400`을 한 프레임만 켠다.
- 프린터의 [Unit Type](reference.md#cunit-64)을 `uid`로 바꾸고 부화 완료 신호 `4`, [Main Order State](reference.md#cunit-4e) `0`, [Main Order ID](reference.md#cunit-4d) `41`을 쓴다.
- 새 유닛이 들어갈 칸은 미리 [First Empty Unit](reference.md#eud-628438)에서 읽어 둔다.

```eps
// 프린터로 uid 유닛 한 기를 찍기 시작한다 (다음 프레임에 finishPrint로 되돌림)
function beginPrint(printer, uid) {
    savedFlags = dwread(0x664080 + uid * 4);           // 전역 Units.dat - Advanced Flags
    savedBtnSet = wread(printer + 0x94);               // Button Set
    expectedNew = dwread(0x628438);                    // First Empty Unit
    dwwrite(0x664080 + uid * 4, savedFlags | 0x400);   // 한 알에서 두 마리
    wwrite(printer + 0x64, uid);                       // Unit Type
    bwrite(printer + 0x4F, 4);                         // Order Signal: 부화 완료
    bwrite(printer + 0x4E, 0);                         // Main Order State
    bwrite(printer + 0x4D, 41);                        // Main Order ID: Zerg Birth
}
```

### ③ 새 유닛과 상태 복제 — 프린터의 버프가 그대로 넘어간다
→ 개념 카드: [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)
쌍둥이 생성 루틴은 1번 점 자리에 프린터의 [Unit Type](reference.md#cunit-64) 종류로, 같은 소유자의 새 유닛을 만들어 완성시킨다. `CreateUnit`, 로케이션 이동, 유닛 종류마다 갈라지는 228갈래 분기가 필요 없다.
- 시즈 탱크(`5`)처럼 포탑 보조 유닛이 있는 종류는 엔진 생성 루틴이 포탑까지 만들어 붙인다.
- 완성 직후 엔진이 프린터의 상태이상 칸 묶음(디펜시브 매트릭스, 스팀팩, 인스네어, 락다운, 이레디에이트, 스테이시스, 플레이그, 마엘스트롬, 애시드 스포어)을 통째로 새 유닛에 복사하고 이동 속도를 다시 계산한다.
- 스팀팩은 타이머만 복사된다. 나머지 8종은 값이 0이 아니면 효과 그림을 다시 만드는 함수를 불러, 새 유닛 크기(소·중·대)에 맞는 그림이 붙는다.
- 그래서 프린터에 [Matrix Damage Absorption](reference.md#cunit-112)(흡수량 × 256)과 [Matrix Timer](reference.md#cunit-114)(`1..255`)를 써 두면 찍히는 유닛마다 매트릭스가 걸려 나온다. 타이머를 `0`으로 두면 맨몸으로 나온다.

### ④ 프린터 되돌리기 — 다음 프레임에 원래대로
프린터 쪽 완료 루틴은 `0x400` 분기에서 보급량을 빼고 더하는 일을 짝지어 처리하므로 프린터 보급량이 두 번 더해지지 않는다. 다만 완료 루틴이 프린터의 [Button Set](reference.md#cunit-94)을 `uid`로 덮어쓴다.
- 다음 프레임에 [Unit Type](reference.md#cunit-64)을 민간인으로, [Button Set](reference.md#cunit-94)을 백업 값으로, [Main Order ID](reference.md#cunit-4d)를 `2`([Guard (Normal)](reference.md#dat-orders-2))로 되돌린다.
- `uid`의 [Units.dat - Advanced Flags](reference.md#eud-664080)도 백업한 원래 값으로 되돌린다. 저글링·스커지는 원래 `0x400`이 켜져 있으므로 끄지 말고 백업 값을 그대로 쓴다.
- 새 유닛은 ②에서 읽어 둔 칸이 살아 있고 종류가 `uid`인지로 확인한다.

## 주의 사항
- **쓰는 표는 맵 전체가 같이 쓴다.** 민간인 스프라이트(`226`)의 [Sprites.dat - Image](reference.md#eud-666160), 이미지 `56`의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8), 한 프레임 바뀌는 `uid`의 [Units.dat - Advanced Flags](reference.md#eud-664080)는 모든 플레이어·유닛 종류가 함께 쓴다. 민간인 스프라이트를 쓰는 모든 유닛이 이미지 56 모양이 되고, 찍는 한 프레임 동안 같은 `uid`의 저그 부화가 겹치면 영향을 받는다. 모든 플레이어에서 같은 프레임에 실행한다.
- **프린터 이미지는 반드시 원판 이미지 `56`을 쓴다.** 쌍둥이 생성 루틴은 `.lob` 포인터가 비었는지 보지 않아, 일반 유닛 이미지로 Zerg Birth와 `0x400`을 걸면 바로 튕긴다.
- **찍으면 안 되는 `uid`를 거른다.** 스캐너 스윕(`33`)과 맵 리빌러(`101`)는 완료 루틴이 프린터를 보이는 유닛 목록에서 떼어 다른 목록으로 옮겨 프린터를 망가뜨린다. 건물(`0x1`)·보조 유닛(`0x10`)·크리터·파워업(`0x800`) 플래그를 가진 종류, 핵미사일(`14`), 감염된 듀란(`104`), 디스럽션 웹(`105`), 함정·문 등(`203` 이상), `228` 이상도 막는다.
- **프린터가 조금씩 움직이고 완성 수가 하나 더 센다.** 찍을 때마다 프린터가 `.lob` 0번 점만큼(X로 약 13픽셀) 움직인다. 그 `uid`의 [Completed Unit Counts Table](reference.md#game-5cf4) 값도 프린터 몫까지 1 더 세므로, `Command` 조건에 민감한 맵은 보조 플레이어를 쓰거나 수를 보정한다.
