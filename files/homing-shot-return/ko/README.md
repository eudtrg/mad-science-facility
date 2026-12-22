# 날아가던 유도탄을 쏜 유닛에게 되돌리기

## 영상 설명
평지에 드라군 두 기가 224픽셀 떨어져 선다. 왼쪽 A는 P1, 오른쪽 B는 P2이고 B는 끝까지 한 발도 쏘지 않는다. 두 기 사이 바닥의 프로토스 표지는 반사 타이밍을 보여 주는 중앙 패드다. 아래 첫 줄은 탄 상태, 두 드라군의 실드, 활성 탄 수다. 영상은 첫 발을 그대로 B에 맞힌 뒤 초기화하고, 둘째·셋째 발을 중앙을 지난 순간 되돌려 A에 맞힌다.

- `[J]` **발사**: A가 B에게 푸른 탄 한 발을 쏜다. 아무것도 누르지 않으면 탄은 B에 맞고 B의 실드만 `80 → 60`이 된다. 발사할 때마다 두 기의 실드를 먼저 채운다.
- `[K]` **비행 중 반사**: 탄이 중앙 패드를 지난 뒤 누르면 같은 탄이 그 자리에서 꺾여 A로 돌아가 터진다. 이번에는 A의 실드만 `80 → 60`이 되고 B는 그대로다. 활성 탄 수는 처음부터 끝까지 `0 → 1 → 0`이다. 발사 직후, 착탄 뒤, 탄이 없을 때는 무시한다.
- `[L]` **초기화**: 교차가 진행 중이거나 탄이 남아 있으면 끝날 때까지 기다렸다가 실드·체력을 채우고 무기 표를 원래대로 돌린다.

## 개념
```
 한 프레임 ── 유닛 갱신 → 탄 갱신 → 트리거

 T    트리거   A·B를 활성 목록에서 뗀다 · A의 Sprite ⇄ B의 Sprite
 T+1  유닛     A·B는 건너뛴다 (교차한 그림을 아무도 움직이지 않는다)
      탄       표적은 여전히 B → B의 Sprite(= A의 그림) 좌표를 읽는다
               → 이동 목적지·경유지 = A의 자리
      트리거   그림 원복 · 활성 목록 복원
               제자리 MoveUnit(B) → 탄의 target = 0  (마지막 목적지로 계속 난다)
               제자리 MoveUnit(A) → 탄의 source = 0  (범위 피해가 A를 건너뛰지 않는다)
 T+2~ 탄       표적 없음 → 이동 상태로 A의 자리까지 직진 → 폭발 2 → A의 실드만 감소
```

### ① 유도탄은 표적의 그림에서 좌표를 읽는다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)

드라군 무기 Phase Disruptor(무기 `66`)의 [Weapons.dat - Behavior](reference.md#eud-656670)는 `1`(표적 추적)이다.
- 날아가는 상태의 탄은 표적이 살아 있고 빗나간 탄이 아니면 탄 갱신마다 표적 유닛의 [Sprite](reference.md#cunit-0c)를 따라가 그 그림의 좌표를 읽는다. 좌표가 바뀌었으면 탄의 [moveTargetX](reference.md#cbullet-10)와 [nextWaypointX](reference.md#cbullet-18)에 그대로 적는다. 추적 대상 [target](reference.md#cbullet-5c)과 [targetX](reference.md#cbullet-58)는 이동 목적지와 따로 관리되는 칸이다.
- 한 프레임은 유닛 갱신 → 탄 갱신 → 트리거 순으로 돈다. 그래서 트리거가 T에 바꿔 둔 포인터를 T+1의 탄 갱신이 정확히 한 번 읽는다. 이 한 번 동안 B의 그림 칸에 A의 그림이 들어 있으면, 탄은 여전히 B를 표적으로 든 채 A의 좌표를 목적지로 적는다.

### ② 한 회만 쉬게 하고 그림을 맞바꾼다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

교차한 채로 두 기가 유닛 갱신을 받으면 B의 애니메이션과 이동 처리가 A의 그림을 움직인다. 그래서 두 기를 [Previous Unit](reference.md#cunit-00)·[Next Unit](reference.md#cunit-04)으로 앞뒤 칸을 이어 활성 목록에서 한 회만 뗀다. 화면 그리기는 따로 꿴 스프라이트 목록을 돌기 때문에 그림은 제자리에서 그대로 보인다.
- [First Unit Pointer](reference.md#eud-628430)인 머리는 쓸 수 있지만 꼬리를 가리키는 전역 값은 쓸 수 없다. 새 유닛은 머리 바로 뒤에 끼워지므로 맨 처음 만든 보급고가 머리, 두 번째 보급고가 꼬리로 남는다. A와 B는 늘 그 사이의 중간 칸이고, 다시 넣을 때도 머리 바로 뒤에 끼워 머리도 꼬리도 바뀌지 않는다.
- 같은 종류의 두 기가 살아 있고, 숨김 상태가 아니고, 서로 다른 그림을 가지며, 둘 다 중간 칸일 때만 교차한다. 엔진이 다음에 돌 때 각 그림에는 주인이 정확히 하나다.

```eps
// T: 생존·같은 종류·서로 다른 그림·중간 칸을 확인한 뒤 (검사 줄 생략)
function beginReflectSwap(shooter, target) {
    var sa = dwread(shooter + 0x0C);
    var sb = dwread(target + 0x0C);
    unlinkActive(shooter);                  // 앞뒤 칸을 잇고 자기 연결은 0
    unlinkActive(target);
    dwwrite(shooter + 0x0C, sb);            // A ⇄ B Sprite
    dwwrite(target + 0x0C, sa);
    swapArmed = 1;                          // 다음 트리거에서 무조건 먼저 원복
    return 1;
}
```

### ③ 제자리 MoveUnit 두 번 — 추적과 발사자 예외를 끊는다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

T+1의 트리거는 그림 포인터부터 되돌리고 두 기를 머리 뒤에 다시 넣는다. 그다음 B, A 순서로 제자리 `MoveUnit`을 부른다.
- `MoveUnit`은 착지 건물이 아닌 유닛을 옮기기 전에 활성 탄 목록을 돈다. 그 유닛이 [target](reference.md#cbullet-5c)인 탄은 지금 좌표를 [targetX](reference.md#cbullet-58)에 남기고 target을 지운다. 그 유닛이 [source](reference.md#cbullet-64)인 탄은 source를 지운다. 탄의 이동 목적지는 쓰지 않고, 목적지가 현재 자리와 같아도 이 정리는 한다.
- 다음 탄 갱신에서 표적이 없는 추적 탄은 [state](reference.md#cbullet-4d)가 이동 상태로 바뀐다. 이 전환도 이동 목적지를 고치지 않으므로 탄은 T+1에 적은 A의 자리로 계속 날아가 닿는 순간 터진다.
- 폭발 `2`(범위 피해)는 탄 자신의 그림 좌표 둘레를 찾고, source와 같은 유닛만 건너뛴다. source가 지워졌으니 A가 맞는다. 피해량은 탄의 [player](reference.md#cbullet-4c)(P1)로 계산하고, 폭발 `2`는 맞는 쪽의 주인을 따지지 않아 P1의 A도 깎인다.
- 한 기씩 격리한다. 정확한 좌표를 중심으로 둔 4×4 상자를 원본·목적지로 함께 쓰고(중심이 곧 현재 좌표), 종류와 주인으로 1기만 고르며, A와 B에 서로 다른 로케이션을 쓴다. [Status Flags](reference.md#cunit-dc)의 완성 비트(`0x1`)는 이 호출 동안만 끈다. `MoveUnit`의 마지막 오더 초기화만 빠져서 두 기는 [Nothing 2 (Normal)](reference.md#dat-orders-23)에 그대로 남는다.

```eps
// T+1: Sprite 원복 → 머리 뒤에 다시 넣기 → detachInPlace(B) → detachInPlace(A)
function detachInPlace(u, loc) {
    var x = wread(u + 0x28);
    var y = wread(u + 0x2A);
    var uid = wread(u + 0x64);
    var owner = bread(u + 0x4C);
    setloc(loc, x - 2, y - 2, x + 2, y + 2);                   // 중심 = 현재 좌표
    var flags = dwread(u + 0xDC);
    dwwrite(u + 0xDC, flags & (0xFFFFFFFF - FLAG_COMPLETED));  // 오더 초기화 건너뛰기
    MoveUnit(1, uid, owner, loc, loc);                         // 종류·주인·상자로 1기만
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_COMPLETED);
    if (wread(u + 0x28) != x || wread(u + 0x2A) != y) return 0;
    return 1;
}
```

### ④ 한 발 전용 무기 조정
→ 개념 카드: [flingy](concepts/flingy.md)

원판 Phase Disruptor는 사거리 128에 범위 피해가 없고, 탄이 프레임당 66픽셀을 날아 중간에 손댈 틈이 없다. 기준 발사와 반사 발사에 똑같이 아래 값을 `[J]`에서 쓰고, [Bullet Pool In-Use Count](reference.md#eud-64debc)가 0으로 돌아오면 바로 원값으로 되돌린다.
- [Weapons.dat - Maximum Range](reference.md#eud-657470) `256`: 224픽셀 떨어진 B를 A가 걸어가지 않고 쏜다.
- [Weapons.dat - Effect](reference.md#eud-6566f8) `2`, [Weapons.dat - Splash Inner Radius](reference.md#eud-656888)·[Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8)·[Weapons.dat - Splash Outer Radius](reference.md#eud-657780) 각 `32`: 돌아온 탄이 표적 없이도 A 둘레를 친다.
- [Weapons.dat - Cooldown](reference.md#eud-656fb8) `180`: 두 번째 발사를 막는다. A는 탄이 생기자마자 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 돌린다.
- flingy `159`의 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1024`(프레임당 4픽셀): 224픽셀을 약 56프레임에 날아 중앙에서 누를 여유가 생긴다.
- 표적 플래그 `3`, 추적 `1`, [Weapons.dat - Remove After](reference.md#eud-657040) `255`, [Weapons.dat - Graphics](reference.md#eud-656ca8) `159`, [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `127`은 원판 그대로다. 탄의 이동 방식은 `1`이라 회전 값이 절반으로 적용된다. 프레임당 63씩 꺾어 3프레임이면 반대 방향을 본다. 미사일 대역 flingy(`141`~`171`)는 방향을 다시 잡을 때마다 탄의 [turnRadius](reference.md#cbullet-22)가 `+1`씩 쌓이지만, `127`에서 0으로 감기려면 129번이 필요하고 이 비행은 약 70프레임 안에 끝난다.

### 판정 — 같은 한 발인지
탄 구조체는 맵에서 직접 읽히지 않으므로 다음 값으로만 판정한다. 타이밍도 발사 후 프레임 수로 잡는다. `[K]`는 발사 8프레임 뒤부터 받고, 약 30프레임이면 중앙을 지난 것으로 본다.
- [Bullet Pool In-Use Count](reference.md#eud-64debc)는 `0 → 1 → 0`이고 최댓값이 1이다. B의 [Ground Weapon Cooldown](reference.md#cunit-55)은 한 번도 오르지 않는다.
- A·B의 [Position X](reference.md#cunit-28)·Y는 생성 위치에서 1픽셀도 벗어나지 않고, [Player ID](reference.md#cunit-4c)·[Unit Type](reference.md#cunit-64)·원래 그림 포인터도 그대로다. [Shield Points](reference.md#cunit-60)는 기준 발사에서 B만, 반사 발사에서 A만 줄어든다.

## 주의 사항
- **T와 T+1은 연속한 두 프레임이어야 한다.** 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)로 트리거를 매 프레임 돌린다. 교차는 탄 갱신 한 회만 걸쳐야 하고, 그림 포인터는 다음 트리거에서 무조건 먼저 되돌린다.
- **머리와 꼬리는 별도 앵커로 붙잡는다.** 엔진은 유닛을 뺄 때 머리일 때만 머리 칸을 고치고, 꼬리는 EUD로 고칠 수 없다. 화면 밖 무적 보급고 두 기를 먼저 만들어 두고, A·B가 머리나 꼬리이면 교차를 거절한다.
- **제자리 `MoveUnit`은 연관된 모든 참조를 끊는다.** 두 기를 노리던 모든 탄의 추적, 두 기가 쏜 모든 탄의 발사자, 다른 유닛이 두 기를 가리키던 칸이 함께 지워진다. 탄이 한 발뿐인 전용 무대에서만 쓴다. 여러 탄 중 하나를 골라 되돌리는 범용 요격은 아니다.
- **돌아온 탄은 T+1의 A 자리로 간다.** 표적이 지워졌으므로 그사이 A가 움직이면 따라가지 않고 빈자리에서 터진다. 범위 반경 32픽셀 안에 다른 유닛을 두지 않는다.
- **너무 늦으면 그대로 맞는다.** 탄이 이미 B에 닿아 폭발 단계로 들어간 뒤에는 교차해도 목적지를 다시 읽지 않는다. 착탄 뒤의 `[K]`는 무시한다.
- **무기 표는 전역이다.** 조정한 값은 맵의 모든 드라군 탄에 걸린다. 탄이 사라지면 바로 원값으로 돌리고, `[L]`은 교차와 탄이 끝날 때까지 기다린 뒤 다시 확인한다.
- **멀티플레이에서는 같은 프레임에 같은 쓰기를 해야 한다.** 활성 목록과 그림 포인터, 무기 표는 모두 동기 상태다. 영상의 키 입력은 로컬 키 상태를 읽으므로 혼자 하는 맵에서만 맞다. → 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
