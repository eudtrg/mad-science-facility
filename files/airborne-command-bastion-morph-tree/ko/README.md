# 하늘 기지와 방어 성채로 변태하는 감염된 커맨드 센터

## 영상 설명
감염된 커맨드 센터 두 채로 두 길을 보여 준다.

- **왼쪽, 하늘 길**: Starport 모습의 하늘 기지가 떠 있을 때는 변태 버튼이 잠겨 있다. 내려앉으면 Factory 모습의 하늘 요새로 변태하고, 같은 방법으로 Science Facility 모습의 하늘 정점까지 올라가 다시 떠오른다.
- **오른쪽, 성채 길**: 성큰 공격을 쓰는 지상 보루가 지상 적(저글링)을 막는다. 대공 성채로 변태하면 스포어 공격으로 공중 적(뮤탈리스크)을 막고, 다시 지상 보루로 돌아간다. 크립은 없다.
- 변태할 때마다 저그 고치와 진행 막대가 뜨고, 그동안 선택이 풀리지 않는다.

```
감염된 커맨드 센터 (뿌리)
 ├─ 하늘 기지 (Lair 자리) → 하늘 요새 (Hive 자리) → 하늘 정점 (Greater Spire 자리)
 └─ 지상 보루 (Sunken Colony 자리) ⇄ 대공 성채 (Spore Colony 자리)
```

## 개념
```
 ① 요구 조건 표 ── "지금 이 유닛이면, 내려앉아 있으면" 변태 버튼을 연다
 ② 명령 카드   ── 그 버튼과 이륙·착륙 버튼을 카드에 놓는다
        │
        ▼ 버튼을 누르면
 ③ 건물 변태   ── 같은 유닛이 원래 종류인 채 변태하고, 완료 때 새 종류로 바뀐다
        │
        ▼ 다 지어지는 순간
 ④ 모습 바꾸기 ── 대상 종류의 flingy대로 테란 건물 모습·비행 속도를 얻는다
        │
        ▼ 떠오르는 건물이면
    원판 이륙·비행·착륙 오더가 그대로 돈다 ──▶ 내려앉으면 다시 ①이 다음 단계를 연다

 ⑤ 크기 맞추기 ── ③에서 바뀌는 앞뒤 종류의 타일 크기를 같게 해서 어긋나지 않게 한다
```

### ① 요구 조건 표 — 어디서 무엇으로 변태할지 정한다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)
변태 버튼이 열리는 조건은 [Unit Reqs data](reference.md#eud-514178)에 짧은 조건 목록으로 들어 있다. 쓸 수 있는 조건에는 "현재 유닛이 x", "내려앉아 있음", "또는"이 있다.
- 하늘 3단은 "현재 유닛이 앞 단계이고 내려앉아 있음"으로 바꾼다. "내려앉아 있음"은 원판 감염된 테란과 이착륙 오더가 쓰는 조건을 그대로 빌린 것이다.
- 성채 둘은 "현재 유닛이 뿌리 **또는** 맞은편 성채"라서 원래 자리보다 길다. 그래서 바로 옆 Nydus Canal·Creep Colony 항목과 묶어 다시 배치한다.
- 원판 자료는 각 항목이 표의 어디서 시작하는지 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)에 미리 계산해 둔다. 항목을 옮겼으면 이 값도 직접 고쳐야 한다.
- 버튼이 보이려면 그 유닛을 만들 수 있어야 한다: [Player Units available](reference.md#game-18c)에 트리 5종을 켠다.

```eps
// addr: 전역 Unit Reqs data 표 안에서 하늘 단계 항목이 시작하는 자리
function writeReq6(addr, selfUid, source) {
    wwrite(addr + 0,  selfUid);  // 항목 주인
    wwrite(addr + 2,  0xFF02);   // 현재 유닛이 x
    wwrite(addr + 4,  source);   //   x = 앞 단계
    wwrite(addr + 6,  0xFF05);   // 내려앉아 있음
    wwrite(addr + 8,  0xFF07);   // 다른 작업 중이 아님
    wwrite(addr + 10, 0xFFFF);   // 항목 끝
}
```

### ② 명령 카드 — 어떤 버튼을 보일지 정한다
→ 개념 카드: [명령 카드](concepts/button-set.md)
- 유닛마다 쓸 버튼 배열은 [s_button Offset](reference.md#eud-5187e8)이 가리킨다. 원판 배열 자리를 다시 써서 이동·정지·변태·착륙·이륙만 둔다.
- 바꾼 뒤 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 지금 보이는 카드를 바로 다시 그린다.

### ③ 건물 변태 — 같은 유닛을 다른 종류로 바꾼다
변태 버튼은 오더 [Building Morph](reference.md#dat-orders-43)을 건다. 이 오더는 비용을 걷고 **같은 유닛**을 원래 종류 그대로 변태 상태로 두었다가, 다 지어지는 순간 새 종류로 바꾼다. 변태 대상은 Lair·Hive·Greater Spire·Spore Colony·Sunken Colony 다섯 종류뿐이라 다른 종류 번호를 단계로 쓰면 변태가 되지 않는다.
- 같은 유닛이라 선택과 부대 지정이 남는다.
- 취소하면 저그 건물이라 원래 모습으로 되돌리고 비용 75%를 돌려준다.
- 변태 중 고치 그림은 원래 종류의 [Units.dat - Construction Animation](reference.md#eud-6610b0)을 쓰므로, 뿌리에서도 저그 고치가 뜨도록 감염된 커맨드 센터의 이 값을 저그 변태 고치 `103`으로 바꾼다. 취소했을 때 되돌아가는 동작이 있도록, 뿌리 본체 이미지의 [Images.dat - Iscript ID](reference.md#eud-66ec48)는 같은 그림을 쓰는 커맨드 센터 것(`102`)으로 바꾼다.

### ④ 모습 바꾸기 — 다 지어지면 테란 건물이 된다
→ 개념 카드: [flingy](concepts/flingy.md), [유닛 상태와 특성 플래그](concepts/unit-flags.md)
- [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)에 테란 건물의 flingy를 준다: Lair `110`(Starport), Hive `97`(Factory), Greater Spire `107`(Science Facility). 다 지어지는 순간 그 건물의 모습과 비행 속도, 이착륙 동작이 붙는다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)에서 하늘 3단은 떠오르는 건물을 켜되, Lair·Hive는 라바·크립 조건을 끄고 Greater Spire는 크립 조건만 끈다. 그러면 ②의 이륙·착륙 버튼으로 원판 오더가 돈다. 성채 둘도 크립 조건만 끈다.
- 떠 있을 때 우클릭이 이동이 되도록 [Units.dat - Right-click Action](reference.md#eud-662098)을 `2`로 둔다. 다 지어진 뒤 라바·크립 준비를 건너뛰도록 [Units.dat - Human Init Action](reference.md#eud-662268)·[Computer Init Action](reference.md#eud-662ea0)은 하늘 기지·요새는 `23`(Nothing 2)·`156`, 성채 둘은 `18`(Guard (Building))로 둔다.

```eps
// 전역 Units.dat 표에서 하늘 기지(Lair 자리, 132) 줄을 고친다
bwrite(0x6644F8 + 132, 110);                 // Graphics (Flingy ID): Starport
var f = dwread(0x664080 + 132 * 4);          // Advanced Flags
dwwrite(0x664080 + 132 * 4,
        (f | 0x20) & ~(0x80000000 | 0x20000)); // 떠오르는 건물 켬, 라바·크립 조건 끔
bwrite(0x662098 + 132, 2);                   // Right-click Action: 이동
```

### ⑤ 크기 맞추기 — 변태해도 타일이 어긋나지 않게 한다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)
뿌리는 4×3 타일이고 Greater Spire와 성채 둘은 원래 2×2다. 변태는 같은 자리에서 종류만 바꾸므로 셋의 크기를 뿌리와 같게 둔다.
- [Units.dat - Building Dimensions](reference.md#eud-662860)를 128×96으로, [Units.dat - Unit Dimensions](reference.md#eud-6617c8)를 `[58, 41, 58, 41]`로 맞춘다.

## 주의 사항
- **저그를 보통 종족으로 쓰는 맵에는 맞지 않는다.** 요구 조건 표, 유닛 자료, 버튼 묶음은 모든 플레이어가 같이 쓴다. Hatchery→Lair, Spire→Greater Spire, Creep Colony→Spore/Sunken 원판 변태가 막히고 Nydus Canal은 지을 수 없다.
- **Lair·Hive·Greater Spire는 원래 버튼을 잃는다.** 라바·업그레이드 버튼이 없어지고, 감염된 커맨드 센터는 감염된 테란 훈련·집결 버튼 대신 트리 버튼을 쓴다.
- **Spore·Sunken Colony 전부가 바뀐다.** 크립을 퍼뜨리지 않고, 맵에 미리 둔 것도 4×3을 차지한다.
- **선택 창의 이름과 초상화는 원래 저그 건물 그대로다.** 하늘 기지를 골라도 "Zerg Lair"로 보인다.
- **맵 시작 때, 트리 유닛을 두기 전에 한 번만 부른다.** Spore·Sunken·Missile Turret·Photon Cannon이 같이 쓰는 원판 타워 버튼 배열은 건드리지 않는다.
