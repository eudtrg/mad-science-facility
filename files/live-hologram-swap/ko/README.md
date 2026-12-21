# 다른 유닛으로 갈아입는 워프 홀로그램

## 영상 설명
- [1/2] 왼쪽 일반 마린은 그대로 두고, 오른쪽 마린 1기만 시안빛 홀로그램 질럿으로 바뀐다. 모습은 질럿이지만 마린 사거리로 지상 적을 쏴서 잡는다.
- 위쪽 3기는 같은 울트라리스크 홀로그램을 어두운 남청·시안·청백광 세 밝기에 각각 멈춰 보여 준다. 그사이 오른쪽 유닛은 남청 울트라리스크, 청백광 히드라리스크로 차례로 바뀌며 계속 적을 잡는다.
- [2/2] 같은 유닛이 불투명한 질럿으로 돌아와 걷고 싸우고, 마지막에는 불투명한 마린 모습으로 돌아온다. 화면 글씨는 처치 수(0에서 4까지 쌓임)와 같은 유닛이 그대로 유지되는지다.

## 개념
```
 프레임 T    ① 표 우회      ── 그 유닛 스프라이트의 주 이미지 번호를 목표 스킨으로 1프레임만 바꾼다
                 │
             ② 재구축 오더  ── 프로토스 건설 오더가 새 이미지로 그림을 다시 짓고 워프 셰이더를 켠다
                 │
 프레임 T+1  ③ 원복과 대기  ── 표를 되돌리고, 램프가 끝날 때의 분기를 막는다
                 │             밝기가 매 프레임 1단계씩 오른다 (0~19)
                 ▼
 프레임 T+k  ④ 밝기 고정    ── 원하는 단계에서 걷기 애니메이션으로 넘기면 그 밝기에 멈춘다

 불투명 복귀 ⑤ 경로 A: 워프인 오더   (워프인 애니메이션이 있는 프로토스 스킨)
               경로 B: 테란 건설 오더 + 전체 iscript 잠금 (그 밖의 비건물 스킨)
```

### ① 표 우회 — 1프레임만 다른 이미지를 읽게 한다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

프레임 T에 그 유닛 스프라이트의 [Sprites.dat - Image](reference.md#eud-666160)를 목표 스킨의 이미지 번호(질럿 `151`, 울트라리스크 `50`, 히드라리스크 `29` 등)로 바꾼다. 다음 단계의 재구축이 이 값을 읽어 간다.
- 프레임 T+1에는 대상이 살았든 죽었든 반드시 원래 이미지 번호로 되돌린다.
- 같은 스프라이트를 쓰는 여러 개체를 한꺼번에 바꿀 때는 모두 교체 가능 상태인지 먼저 본 뒤 같은 프레임 T에 잇달아 건다.

### ② 재구축 오더 — 프로토스 건설 오더가 그림만 새로 짓는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

오더 루프는 `48`([Building Is Constructed (Protoss)](reference.md#dat-orders-48))과 `174`([Warp In (Unused)](reference.md#dat-orders-174))를 맨 먼저, 매 프레임 바로 실행한다.
- [Main Order ID](reference.md#cunit-4d) `48`, [Main Order State](reference.md#cunit-4e) `1`을 쓰고 [Order Signal](reference.md#cunit-4f)의 맨 아래 비트를 켠다.
- 상태 1은 이 신호 비트를 보면 [Sprites.dat - Image](reference.md#eud-666160)에서 새 주 이미지 번호를 읽어 지금 스프라이트의 이미지를 통째로 갈아 끼운다. 선택원과 체력바 표시는 원래대로 되살리고, 체력이나 건설 시간은 건드리지 않는다.
- 그래서 유닛 자체(가리키는 주소, 체력, 처치 수, 선택원, 체력바, 아래 상태창 초상화)는 그대로이고, 원래 유닛의 사거리와 무기로 싸운다.

```eps
// 프레임 T: ① 표 우회 + ② 재구축 오더
function beginHoloSwap(u, spriteId, targetImg) {
    if ((dwread(u + 0xDC) & 0x2000) != 0) return 0; // 공격 중단 불가 구간이면 다음 프레임에
    wwrite(0x666160 + spriteId * 2, targetImg);     // 전역 Sprites.dat - Image 표 안 그 스프라이트 칸
    bwrite(u + 0x4D, 48);                           // Building Is Constructed (Protoss)
    bwrite(u + 0x4E, 1);                            // Main Order State 1
    bwrite(u + 0x4F, bread(u + 0x4F) | 1);          // Order Signal 맨 아래 비트
    return 1;
}
```

### ③ 워프 셰이더와 대기 — 밝기는 오르고 램프 끝 분기는 막는다
재구축 뒤에 부르는 워프 텍스처 초기화가 핵심이다.
- 주 이미지의 [iscript_pc](reference.md#cimage-12)만 프로토스 워프 텍스처 스크립트(`193`)에 올린다. 이 스크립트의 `warpoverlay 0..19`가 [draw_parameter](reference.md#cimage-30)를 매 프레임 1씩 올린다.
- 곧바로 [iscript_header](reference.md#cimage-10)는 목표 스킨 자신의 iscript로 되돌리고, [draw_mode](reference.md#cimage-0a)에 `12`(워프 텍스처)를 쓴다. 그리기 방식 12의 매 프레임 갱신은 빈 동작이라 셰이더가 저절로 풀리지 않는다.
- 프레임 T+1에 표를 되돌리면서 대상의 오더를 `23`([Nothing 2 (Normal)](reference.md#dat-orders-23)), 상태 `0`으로 바꾸고 신호 비트를 끈다. 같은 종류의 다른 유닛은 1틱도 바뀌지 않고, 밝기가 19에 닿을 때 오더 48이 스킨에 없는 워프인 애니메이션을 부르는 분기도 미리 막힌다.

```eps
// 프레임 T+1
function stepHoloAfterRedirect(u, spriteId, origImg) {
    wwrite(0x666160 + spriteId * 2, origImg);  // 대상이 죽었어도 표는 반드시 되돌린다
    if (dwread(u + 0x0C) == 0) return;          // 스프라이트가 없으면(죽음) 여기까지
    bwrite(u + 0x4D, 23);                       // Nothing 2 (Normal): 램프 끝 분기 차단
    bwrite(u + 0x4E, 0);
    bwrite(u + 0x4F, bread(u + 0x4F) & 0xFE);   // 신호 비트 끔, 밝기는 계속 오른다
}
```

### ④ 밝기 고정 — 원하는 단계에서 걷기로 넘긴다
T+k에 오더를 `3`([Guard (Player)](reference.md#dat-orders-3)), 상태 `0`으로 바꾸고 신호 비트를 끈 뒤 일반 `Move` 명령을 1번 준다.
- 이미 목표 스킨으로 돌아가 있는 [iscript_header](reference.md#cimage-10)에서 걷기 애니메이션으로 넘어가고, [draw_mode](reference.md#cimage-0a) `12`와 그 순간의 [draw_parameter](reference.md#cimage-30) 밝기가 그대로 멈춘다.
- 시연 값은 k=`2` 어두운 남청, k=`9` 선명한 시안, k=`18` 청백광이다.

### ⑤ 불투명 복귀 — 스킨에 따라 두 경로
- **경로 A**: 오더 `174`([Warp In (Unused)](reference.md#dat-orders-174)), 상태 `0`, 신호 비트를 켠다. [Sprites.dat - Image](reference.md#eud-666160)로 이미지를 다시 짓고 워프인 애니메이션(21)을 재생한다. 애니메이션 21이 있는 프로토스 스킨(예: 질럿)은 걷기·공격까지 iscript 전체가 정상으로 돈다. T+1에 표를 되돌리고 오더 3과 `Move`를 준다.
- **경로 B**: 오더 `44`([Building Is Constructed (Terran)](reference.md#dat-orders-44)), 상태 `5`를 쓴다. 이 경로는 다시 지은 직후 AlmostBuilt(애니메이션 15)를 부르므로, 비건물 스킨(예: 마린)은 프레임 T 동안 목표 이미지의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 막아 둔다. 새 이미지에 이 값이 새겨져 복귀 뒤에는 Init(0)·Death(1)만 돈다. T+1에 표와 이 값을 되돌리고 오더 3을 준다.

### 교체 전 대기 — 공격을 끊을 수 없는 구간 피하기
[Status Flags](reference.md#cunit-dc)의 `0x2000`(공격 중단 불가)이 켜진 동안 이미지를 부수면 스프라이트 안의 잠금 표시가 남아 그 뒤 강제가 아닌 애니메이션이 모두 막힌다. [Draw Flags](reference.md#csprite-0e)를 직접 고쳐도 풀리지 않는다.
- 이 비트가 켜져 있으면 교체를 미루고 오더 `1`([Stop](reference.md#dat-orders-1))과 [Order Queue Timer](reference.md#cunit-85) `0`을 같이 써서 9프레임 대기 없이 그 프레임에 바로 풀고, 다음 프레임에 다시 시도한다.
- 교체 오더가 실제로 걸린 프레임만 T로 치고 T+1 원복으로 넘어간다.

## 주의 사항
- **표 두 개는 모든 플레이어가 같이 쓴다.** [Sprites.dat - Image](reference.md#eud-666160)와 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)는 프레임 T 1틱 동안 그 스프라이트·이미지를 쓰는 모든 플레이어의 같은 종류 유닛에 적용된다. 프레임 T에는 같은 종류 유닛을 새로 만들지 말고, 대상이 프레임 T에 죽어도 T+1에 두 값을 반드시 되돌린다.
- **번호 범위를 지킨다.** [Sprites.dat - Image](reference.md#eud-666160)는 4바이트로 묶인 두 칸이 모두 `999` 미만일 때만 반영되므로 스프라이트 번호는 `517` 미만, 이미지 번호는 `999` 미만으로 쓴다.
- **공중 공격 애니메이션이 없는 스킨은 지상전에만 쓴다.** 애니메이션 자리가 비어 있으면 유닛 위 124픽셀에 바위(고인돌)가 생긴다. 질럿(`151`)·울트라리스크(`50`)·저글링(`54`)·다크 템플러(`933`)는 공중 공격 애니메이션(3, 6, 9)이 없으니, 마린처럼 대공 무기가 있는 유닛에 입힐 때는 지상 적만 상대하게 하거나 지상 전용 유닛에만 쓴다. 대공전이 필요하면 히드라리스크(`29`)·고스트(`228`)·마린(`239`)을 쓴다.
- **전체 iscript를 쓰는 덧그림이 붙는 스킨은 따로 살펴야 한다.** 시연한 5종의 그림자·섬광 이미지는 모두 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)가 `0`이다. 아콘(`134`)이나 배틀크루저(`218`)처럼 이 값이 `1`인 덧그림이 붙는 스킨은 애니메이션이 바뀔 때 문제가 없는지 확인해야 한다.
- **워프 셰이더는 오더 48 상태 1로만 켠다.** 그리기 방식 12는 [draw_parameter](reference.md#cimage-30)를 범위 검사 없이 워프 그림(0~19)의 위치로 읽는다. 경로 B는 스테이시스·락다운·마엘스트롬·행동 불가([Status Flags](reference.md#cunit-dc) `0x0400`) 상태에서는 건너뛰므로 이런 상태를 먼저 거르고, 되돌아온 모습은 정지한 불투명 그림과 죽는 처리만 하고 걷기·공격 애니메이션으로 바뀌지 않는다.
