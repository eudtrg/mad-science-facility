# 숨은 채 싸우는 수송선 승객

## 영상 설명
- `[J]`: 셔틀 두 대가 날아간다. 한 대에는 드라군과 아콘, 다른 한 대에는 골리앗·하이 템플러·리버가 탔다. 승객들이 셔틀 안에서 밖으로 쏘고 사이오닉 스톰을 떨어뜨려 적을 모두 잡고, 승객은 한 대도 맞지 않는다.
- `[K]`: 벙커 안 SCV가 깎인 벙커 체력을 채우고, 벙커 안 메딕이 벙커에 붙어 선 부상 마린을 치료한다. 메딕은 벙커 밖으로 끌려 나오지 않는다.
- `[L]`: 승객을 강제로 내렸다가 다시 태운다. 격추된 셔틀은 승객과 함께 사라지고, 부서진 벙커에서는 SCV가 걸어 나온다.

## 개념
```
 활성 목록  [보초 머리] ⇄ [승객] ⇄ [수송선…] ⇄ … ⇄ [보초 꼬리]
                            ▲
                            │ ① 연결 여섯 칸을 고쳐 옮긴다
 숨김 목록  [보초 머리] ⇄ … ⇄ [승객] ⇄ … ⇄ [보초 꼬리]

 ① 안쪽 노드 옮기기 ── 머리·꼬리는 보초 유닛에 맡기고 승객만 활성 머리 바로 뒤로
 ② 숨은 채 오더     ── 숨김 표시와 숨은 그림은 그대로, 오더만 돌고 표적은 안 된다
 ③ 수송선 따라가기  ── 이동 상태 7 · 한 프레임 256픽셀 · 이동 가능 비트 끔
 ④ 승객별 오더      ── 제자리 공격 · 스톰 · 리버 스캐럽 · 벙커 수리 · 벙커 밖 치료
```

### ① 안쪽 노드 옮기기 — 머리는 건드리지 않는다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

활성 목록([First Unit Pointer](reference.md#eud-628430))과 숨김 목록([Hidden Unit List Head](reference.md#eud-628428))은 새 노드를 언제나 머리 바로 뒤에 넣는다. 이 규칙으로 두 목록의 머리와 꼬리를 보초 유닛에 묶어 둔다.
- 맵에서 처음 만든 유닛이 활성 목록 머리, 두 번째로 만든 유닛이 꼬리로 끝까지 남는다. 벙커에 처음 태운 유닛이 숨김 목록 머리, 다음에 태운 유닛이 꼬리가 된다. 이 네 기는 무적으로 화면 밖에 둔다.
- 머리 칸에는 직접 쓰지 않는다. 엔진이 따로 들고 있는 목록 정보와 어긋날 수 있다. 언제나 양옆에 이웃이 있는 승객 노드만 옮긴다.
- 옮길 때 [Previous Unit](reference.md#cunit-00)·[Next Unit](reference.md#cunit-04)을 모두 여섯 칸 고친다. 숨김 목록 이웃 두 칸, 승객 두 칸, 활성 목록 이웃 두 칸이다.
- 옮기기 전 준비 검사는 두 머리가 처음 그 보초 유닛인지, 머리 뒤에 노드가 있는지만 본다. 하나라도 어긋나면 옮기지 않는다.

```eps
function spliceHiddenAfterNode(u, node) {
    const aNext = dwread(node + 0x04);   // 활성 머리의 원래 다음
    const hPrev = dwread(u + 0x00);      // 숨김 목록 앞 이웃
    const hNext = dwread(u + 0x04);      // 숨김 목록 뒤 이웃
    if (aNext == 0 || hPrev == 0 || hNext == 0) return 0;
    dwwrite(hPrev + 0x04, hNext);        // 숨김 목록 이웃끼리 잇기
    dwwrite(hNext + 0x00, hPrev);
    dwwrite(u + 0x00, node);             // 승객을 머리 바로 뒤에
    dwwrite(u + 0x04, aNext);
    dwwrite(node + 0x04, u);
    dwwrite(aNext + 0x00, u);
    return 1;
}
```

수송선·벙커·적을 먼저 만들고 승객을 태운 다음 옮긴다. 그러면 승객은 머리 바로 뒤, 자기 수송선보다 앞에서 처리된다.
- 하차와 격추 처리는 승객 노드를 자기 앞뒤 연결로 떼어 낸 뒤 활성 머리 뒤에 다시 넣는다. 승객이 이미 활성 목록 안쪽에 있으면 이 떼어 내기가 그대로 맞아떨어진다.
- 승객이 수송선 바로 다음 칸에 있으면, 다시 넣은 뒤 목록 순회가 머리 쪽 구간을 같은 프레임에 한 번 더 돈다. 머리 바로 뒤에 두면 이 중복 처리가 생기지 않는다.

### ② 숨은 채 오더 — 표적이 되지 않고 자기 일을 한다
수송선·벙커에 탄 유닛이 들어가는 숨김 목록도 매 프레임 따로 돌지만, 이동과 대기 시간 외에는 죽기·벙커 사격 등 몇 가지 오더만 처리하고 공격·주문·수리·치료는 돌지 않는다.
- 승객 노드를 활성 목록에 다시 넣으면 숨김 표시와 숨은 스프라이트는 그대로인 채 오더만 돈다.
- 숨은 유닛은 공간 탐색 표에 들어가지 않아 적의 표적 검색에도 안 잡힌다.
- 하차하거나 수송선이 격추되면 엔진이 평소대로 승객을 내리거나 함께 처리한다.

### ③ 수송선 따라가기 — 한 프레임 안에 셔틀 좌표로 붙는다
→ 개념 카드: [flingy](concepts/flingy.md)

셔틀 승객은 매 프레임 다음 값을 받는다.
- [Target Pos X](reference.md#cunit-10)·[Y](reference.md#cunit-12)와 [Next Movement Waypoint X](reference.md#cunit-18)·[Y](reference.md#cunit-1a)에 셔틀 좌표를 넣어 길찾기 없이 바로 간다.
- [Movement State](reference.md#cunit-97) `7`(충돌 무시 직진), [Flingy Movement Type](reference.md#cunit-27) `1`(도착하면 멈춤), [Flingy Top Speed](reference.md#cunit-34)·[Current Speed 1](reference.md#cunit-38)·[Move Speed](reference.md#cunit-3c) `0x10000`(한 프레임 256픽셀), [Flingy Acceleration](reference.md#cunit-48) `0x7FFF`(가속 없이 최고 속도). 한 프레임 안에 셔틀 좌표로 붙고, 골리앗 포탑 같은 [Sub Unit](reference.md#cunit-70)도 본체를 따라온다.
- [Status Flags](reference.md#cunit-dc)를 `& 0xFFFDFFFF`로 이동 가능 비트를 꺼 두면 유닛끼리 밀어내는 처리에서 빠져 셔틀과 겹친 채 밀려나지 않는다. 좌표는 매 프레임 이동 목표를 셔틀 좌표로 다시 써서 셔틀에 붙여 둔다.
- 내릴 때는 그 종류의 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)가 가리키는 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)·[Flingy.dat - Acceleration](reference.md#eud-6c9c78)·[Flingy.dat - Movement Control](reference.md#eud-6c9858)을 읽어 이동 칸을 되돌린다.

### ④ 승객별 오더 — 쏘고, 던지고, 고치고, 치료한다
→ 개념 카드: [현재 오더](concepts/current-order.md)
- **드라군·골리앗·아콘**: 매 프레임 [Hold Position (Normal)](reference.md#dat-orders-107)을 줘 제자리에서 사거리 안 적을 쏜다.
- **하이 템플러**: 셔틀이 멈춘 뒤 [Use Ability (Psionic Storm)](reference.md#dat-orders-142)를 준다. 스톰 오더는 움직이는 중이거나 각도·주문 대기가 안 맞으면 시전을 미루므로, 이동 목표를 제자리로 맞춰 첫 프레임에 바로 시전하게 한다.
- **리버**: 타기 전에 [Build Queue 1](reference.md#cunit-98)에 스캐럽(`85`)을 넣고 [Secondary Order ID](reference.md#cunit-a6)를 [Training (Subunit)](reference.md#dat-orders-63)로 둬 정식 스캐럽 세 기를 만든다. 시연은 [Remaining Build Time](reference.md#cunit-ac)을 `1`로 줄여 바로 채웠다. 탄 뒤에는 [Hold Position (Reaver)](reference.md#dat-orders-62)로 사거리 안 적에게 쏜다.
- **벙커 SCV**: 테란이고 탑승 칸이 1이라 원판 벙커에 그대로 탄다. [Order Target Unit](reference.md#cunit-5c)을 자기 벙커로 두고 [Repair Unit (SCV)](reference.md#dat-orders-34)를 줘 고친다.
- **벙커 메딕**: [Movement State](reference.md#cunit-97)를 `6`(이동 동결)으로 묶고, 환자가 벙커 바깥 30픽셀 안에 있을 때만 [Use Ability (Heal)](reference.md#dat-orders-176)을 준다.

## 주의 사항
- **두 목록의 머리 칸에는 쓰지 않는다.** 보초 네 기는 무적으로 화면 밖에 둔다. 머리 유닛이 바뀌거나 머리 뒤에 노드가 없으면 준비 검사가 실패해 옮기지 않는다.
- **드랍십·셔틀·오버로드 승객에게 건물 탑승 비트 `0x20`을 켜지 않고, [Flingy Turn Radius](reference.md#cunit-22)에 `0`을 쓰지 않는다.** `0x20`을 켠 승객은 쏘는 순간 게임이 꺼지고, 회전 반경 `0`은 목표 가까이에서 방향이 어긋난 프레임에 게임이 꺼진다.
- **벙커 메딕은 이동 동결과 치료 오더를 함께 쓴다.** 이동 상태 `7`로 열린 채 [Move (Medic)](reference.md#dat-orders-177)를 받으면 숨은 좌표가 벙커 밖으로 끌려 나간다.
- **만피 판정은 벙커 350, 마린 40 기준이다.** 체력을 바꾼 맵이나 마린이 아닌 환자에 쓰려면 이 기준값을 고친다.
- **내리기 직전이나 내린 프레임에 이동 칸을 되돌린다.** 안 되돌리면 내린 유닛이 한 프레임 256픽셀 속도에 이동 불가 상태로 남는다.
- **위치 조건 트리거는 옮긴 승객을 수송선 좌표에서 볼 수 있다.** `Bring`·`KillUnitAt` 같은 트리거는 유닛 종류로 걸러 쓴다.
- **전역 표는 쓰지 않는다.** Units.dat·Flingy.dat는 되돌릴 값을 읽기만 하고, 사이오닉 스톰은 플레이어 연구 상태로 켠다. 두 창 멀티플레이에서도 어긋나지 않았다.
- **셔틀 한 대는 8칸이다.** 드라군·아콘·리버는 4칸, 골리앗·하이 템플러는 2칸이라 시연은 셔틀 A에 드라군과 아콘, 셔틀 B에 골리앗·하이 템플러·리버를 태웠다.
