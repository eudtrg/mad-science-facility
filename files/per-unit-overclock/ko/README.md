# 한 기만 빨라지는 유닛 배속

## 영상 설명
- 질럿 두 기가 각자 적 벙커로 간다. 위쪽은 원판 그대로, 아래쪽은 이 기법을 쓴 질럿이다. 아래쪽이 두 배 빠르게 달려가 세 배 빠르게 베어 벙커 HP가 훨씬 빨리 깎인다.
- 더미 연결을 끊으면 두 질럿이 곧바로 같은 속도로 돌아온다.
- 이어서 배럭 두 채가 마린을 뽑는다. 오른쪽 배럭은 생산 타이머가 세 배로 줄어 마린이 훨씬 빨리 쌓인다. 화면 글씨는 프레임마다 줄어드는 쿨다운·생산 타이머와 HP·마린 수다.

## 개념
```
                     대상 유닛 (질럿 · 배럭)
          ▲ Sub Unit       ▲ Sub Unit          ▲ Sub Unit (이동할 때만)
       더미 A1          더미 A2             숨김 더미 (벙커에 탄 보병)
       미완료 · 무적 · Nothing 2

 ① 미완료 더미  ── 이동 단계는 건너뛰고, 오더·쿨다운·애니메이션 단계는 Sub Unit을 한 번 더 돌린다
        │          더미 k기 → (k + 1)배
        ▼
 ② 신호 옮기기  ── 더미 쪽에 떨어진 애니메이션 완료 신호를 대상에게 OR로 옮긴다
        │
        ▼
 ③ 숨김 더미    ── 숨김 목록 처리에서 대상의 이동만 한 번 더 돌린다 → 이동 2배

 연결 끊기 (Sub Unit = 0) ── 남는 효과 없이 바로 1배속
```

### ① 미완료 더미 — 대상의 한 프레임을 한 번 더 돌린다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md) · [유닛 상태와 특성 플래그](concepts/unit-flags.md)

유닛 처리의 이동 맞추기 단계는 [Status Flags](reference.md#cunit-dc)의 완성 비트(`0x01`)가 꺼진 유닛을 바로 건너뛴다. 하지만 오더·쿨다운·애니메이션 단계는 완성 비트를 보지 않고, [Sub Unit](reference.md#cunit-70)이 가리키는 유닛을 이어서 한 번 더 돌린다.
- 더미의 Sub Unit에 대상 자신을 쓰면 대상이 프레임마다 한 틱을 더 받는다. 더미가 k기면 생산·연구·무기 쿨다운·오더·애니메이션이 `(k + 1)`배로 빨라진다. 시연은 더미 2기로 3배다.
- 더미는 공격하지 않는 유닛(시연은 테란 시민)을 쓴다. 완성 비트를 끄고 `0x04000000`(무적)을 켜고, [Main Order ID](reference.md#cunit-4d)와 [Secondary Order ID](reference.md#cunit-a6)를 [Nothing 2 (Normal)](reference.md#dat-orders-23)에 묶는다.
- 더미는 대상을 만든 **뒤에** 만든다. 새 유닛은 활성 목록 앞쪽에 끼워져 대상보다 먼저 돈다. 그러면 시야 단계에서 대상이 나중에 자기 시야를 다시 쓰므로 시야 쪽 부작용이 남지 않는다.
- Sub Unit을 `0`으로 비우면 그 순간 1배속으로 돌아온다. 남는 효과가 없다.

```eps
// 대상을 만든 뒤에 만든 더미를 미완료·무적 유휴로 두고 대상에 잇는다
function initActiveDummy(dummy) {
    dwwrite(dummy + 0xDC, (dwread(dummy + 0xDC) & 0xFFFFFFFE) | 0x04000000);
    bwrite(dummy + 0x4D, 23); // Nothing 2 (Normal)
    bwrite(dummy + 0xA6, 23);
}
dwwrite(dummy + 0x70, target); // 연결: 대상이 한 틱 더 돈다
dwwrite(dummy + 0x70, 0);      // 해제: 바로 1배속
```

### ② 신호 옮기기 — 공격·이동 전환이 멈추지 않게 한다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

더미를 거쳐 한 번 더 도는 동안 대상의 애니메이션 스크립트가 보낸 오더 신호(`sigorder`)가 더미의 [Order Signal](reference.md#cunit-4f)에 적힐 수 있다. 대상은 이 신호를 기다리며 공격이나 이동 전환을 하므로, 매 프레임 더미들의 Order Signal을 대상의 Order Signal에 OR로 옮기고 더미 쪽은 `0`으로 비운다.

### ③ 숨김 더미 — 이동 속도만 2배로
→ 개념 카드: [현재 오더](concepts/current-order.md)

보병 더미(화염방사병 등)를 구석 벙커에 [Move/Enter Transport](reference.md#dat-orders-92)로 태우면 숨김 목록으로 들어간다. 숨김 유닛 처리는 따로 돌면서 이 더미의 Sub Unit이 가리키는 대상의 이동 상태를 한 번 더 돌린다. 그래서 이동 속도만 2배가 된다.
- 대상이 실제로 움직일 때만 잇는다. 대상의 오더가 [Ignore (Normal)](reference.md#dat-orders-6)(이동), [Attack Move](reference.md#dat-orders-14)이거나, [Attack Unit (Normal)](reference.md#dat-orders-10)이면서 [Ground Weapon Cooldown](reference.md#cunit-55)이 `0`이고 [Movement Flags](reference.md#cunit-20)의 `0x02`(이동 중)가 켜져 있을 때다.
- 더미가 실제로 탔는지는 더미 Status Flags의 `0x60`으로 본다. 그 밖의 때와 대상이 죽었을 때는 Sub Unit을 `0`으로 비운다.

```eps
// 대상이 움직이는 구간에만 숨김 더미를 잇는다
const ord = bread(target + 0x4D);
const moving = bread(target + 0x20) & 0x02;
if (ord == 6 || ord == 14 || (ord == 10 && bread(target + 0x55) == 0 && moving != 0))
    dwwrite(hidDummy + 0x70, target);
else
    dwwrite(hidDummy + 0x70, 0);
```

## 주의 사항
- **연결된 채로 대상이 죽으면 게임이 꺼진다.** 같은 프레임에 Die 오더가 여러 번 돌기 때문이다. 대상을 무적으로 두거나, HP가 0이 되기 전에 모든 더미의 연결을 끊는다.
- **숨김 더미는 이동 구간에만 잇는다.** 이어 두면 대상의 [Guard (Player)](reference.md#dat-orders-3)·[Guard (Subunit)](reference.md#dat-orders-4)·[Attack (Subunit)](reference.md#dat-orders-22)·[Move/Enter Transport](reference.md#dat-orders-92) 오더가 [Nothing 2 (Normal)](reference.md#dat-orders-23)이나 [Guard (Bunker)](reference.md#dat-orders-5)로 바뀐다. 전투 중에도 이어 두면 공격 속도가 4배로 뛴다.
- **포탑이 딸린 유닛에는 쓰지 않는다.** 시즈 탱크·골리앗처럼 본체가 원래 자기 포탑을 Sub Unit으로 갖는 유닛은 포탑 위치 맞추기가 어긋날 수 있다. 본체 하나짜리 유닛에 쓴다.
- **매 프레임 돌아야 한다.** 신호 옮기기와 숨김 더미 연결·해제는 프레임마다 해야 하므로 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)와 함께 쓴다.
