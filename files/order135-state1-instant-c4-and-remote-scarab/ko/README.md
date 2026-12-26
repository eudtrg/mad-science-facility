# 즉시 터지는 감염된 테란과 원격 스캐럽 포격

## 영상 설명
- 1막: 서 있는 감염된 테란 두 기. 왼쪽은 오더 171(Attack (Trap))을 받고도 표적이 없어 피해 없이 불발하고, 오른쪽은 이 기법으로 그 자리에서 500 범위 폭발을 일으킨다.
- `[K]` 2막: 걸어가던 감염된 테란이 목적지에 닿는 순간 저절로 터진다.
- `[L]` 3막: 멈춰 선 스캐럽 두 기가 장벽과 양쪽 디스럽션 웹 너머 맵 반대편 좌표에 100, 125 피해 폭발을 떨어뜨린다. 스캐럽 옆의 P1 질럿은 다치지 않는다.

## 개념
```
 ① 단계 1로 바로 넣기 ── 오더 135를 단계 1, 대기 타이머 0으로 쓴다
        │
        ▼
 ② 도착 판정만 남음   ── 단계 1은 이동 지시 없이 도착 판정만 부른다
        │                멈춰 있으면 바로 참 → 자기 자신을 표적으로 적고 애니메이션 13
        │                걷는 중이면 거짓 → 목적지에 닿고 8프레임 안에 참
        ▼
 ③ 스캐럽 꺼내기      ── 숨김 목록의 스캐럽을 보이는 목록으로 올리고 그 자리에 세운다
        │
        ▼
 ④ 원격 탄            ── 스캐럽의 애니메이션 13이 오더 목표 좌표에 스캐럽 탄을 바로 만든다
```

### ① 단계 1로 바로 넣기 — 짧은 호출 하나
→ 개념 카드: [현재 오더](concepts/current-order.md)
[Main Order State](reference.md#cunit-4e)에 `1`, [Order Queue Timer](reference.md#cunit-85)에 `0`, [Main Order ID](reference.md#cunit-4d)에 `135`([Attack Ground (Infested Terran)](reference.md#dat-orders-135))를 쓴다. 대기 타이머가 0이면 9프레임 주기를 기다리지 않고 다음 프레임에 처리된다.
- 허용 대상은 감염된 테란([Infested Terran](reference.md#dat-units-50))과 스캐럽([Protoss Scarab](reference.md#dat-units-85)) 두 종이다.
- 벌처(`2`)와 레이너 벌처(`19`)는 애니메이션 13이 `end`를 실행해 본체 이미지를 지우므로 따로 막는다.

```eps
function triggerOrder135State1(u) {
    if (canUseOrder135State1(u) == 0) return 0;         // 감염된 테란·스캐럽만
    if (isUnitHidden(u) != 0) return 0;                 // 숨김 목록이면 안 됨
    if ((dwread(u + 0xDC) & 0x80000) != 0) return 0;    // 이동 실패 비트가 켜져 있으면 안 됨
    bwrite(u + 0x4E, 1);    // 단계 1
    bwrite(u + 0x85, 0);    // 대기 타이머 0
    bwrite(u + 0x4D, 135);  // Attack Ground (Infested Terran)
    return 1;
}
```

### ② 도착 판정만 남음 — 서 있으면 즉시, 걸으면 도착할 때
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
오더 135는 단계 0에서만 목적지로 이동하라고 지시하고, 단계 1에서는 도착 판정만 부른다.
- **서 있을 때**: [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)가 지금 위치와 같고 [Status Flags](reference.md#cunit-dc)의 `0x80000`(이동 실패)이 꺼져 있으면 도착 판정이 바로 참이다. 이동이 실패했을 때만 도는 거리 검사를 건너뛰고, 자기 자신을 [Order Target Unit](reference.md#cunit-5c)에 적은 뒤 애니메이션 13을 같은 흐름에서 실행한다. 감염된 테란은 [Suicide (Infested Terran)](reference.md#dat-weapons-54) 500 범위 폭발, 화염 연출, 자기 소멸까지 한 번에 끝낸다. 전역 표는 하나도 바꾸지 않는다.
- **비교**: 오더 171([Attack (Trap)](reference.md#dat-orders-171))은 Order Target Unit을 채우지 않은 채 애니메이션 13을 부른다. 표적이 없는 감염된 테란은 `attackwith 1`이 피해 0으로 바로 끝나고 본체도 사라지지 않는다.
- **걷고 있을 때**: 오더 6([Ignore (Normal)](reference.md#dat-orders-6))으로 이동을 시작한 뒤 단계 1로 바꾸면 이동 지시를 덮지 않아 원래 경로를 끝까지 걷는다. 걷는 동안 도착 판정은 거짓이다가 목적지에 닿고 8프레임 안에 참이 되어, 거리를 재는 트리거 반복 없이 저절로 터진다. 닿는 프레임에 맞추려면 걷는 동안 대기 타이머를 매 프레임 `0`으로 쓴다.

### ③ 스캐럽 꺼내기 — 숨김 목록에서 보이는 목록으로
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)
`CreateUnit`으로 만든 스캐럽은 [Hidden Unit List Head](reference.md#eud-628428)에서 시작하는 숨김 목록에 들어간다. 숨김 유닛의 오더 처리에는 오더 135 갈래가 없다.
- 광물 없이 만들려면 `CreateUnit` 직전에 스캐럽의 [Units.dat - Staredit Availability Flags](reference.md#eud-661518)에 `0x2`를 켜고, 같은 프레임에 바로 원래 값으로 되돌린다.
- 만든 스캐럽에 오더 29([Infest (Queen)](reference.md#dat-orders-29)) 단계 3을 걸고 [Remaining Build Time](reference.md#cunit-ac)을 `0`으로 두면, 1프레임 만에 보이는 목록으로 올라가고 이동 실패 비트도 0으로 정리된다.
- 끝나자마자 붙는 복귀 오더 65([Move&Attack (Scarab)](reference.md#dat-orders-65))만 다음 프레임에 오더 23([Nothing 2 (Normal)](reference.md#dat-orders-23))으로 바꾼다. 이때 [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18), [Next Target Waypoint X](reference.md#cunit-1c), [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)를 지금 위치로 맞추면 멈춰 선 보이는 스캐럽이 된다.

```eps
// 광물 0 생성 → 오더 29 단계 3으로 승격 예약
var origAvail = wread(0x661518 + 85 * 2);
wwrite(0x661518 + 85 * 2, origAvail | 2);  // 잠깐 켜고
var sc = dwread(0x628438);                 // 다음에 생길 유닛 칸
CreateUnit(1, 85, spawnLoc, owner);
wwrite(0x661518 + 85 * 2, origAvail);      // 같은 프레임에 되돌림
bwrite(sc + 0x4E, 3);
wwrite(sc + 0xAC, 0);
bwrite(sc + 0x4D, 29);                     // Infest (Queen)
```

### ④ 원격 탄 — 맵 반대편에 스캐럽 폭발
멈춰 선 보이는 스캐럽의 Order Target X·Y에 원격 좌표를 쓰고, ①과 같이 단계 1·대기 타이머 0·오더 135를 건다.
- 스캐럽 iscript(`160`)의 애니메이션 13이 `useweapon 82`로 그 좌표에 [Scarab](reference.md#dat-weapons-82) 탄을 바로 만든다. 지형 장벽과 안개는 상관없고, 탄을 만드는 곳의 디스럽션 웹 허용 목록에 `82`가 들어 있어 웹도 뚫는다.
- 스캐럽 본체는 발사 다음 프레임에 사라지고 유닛 칸은 발사 10프레임 뒤에 비워진다. 피해는 발사 5프레임 뒤에 들어간다. 피해는 100이고 [Scarab Damage](reference.md#dat-upgrades-35) 1단계면 125다.
- 착탄 원형 표식은 원판에서 숨겨져 있다. 보이게 하려면 스프라이트 `370`의 [Sprites.dat - Visible](reference.md#eud-665c48)을 `1`로 둔다.

## 주의 사항
- **즉발 폭발과 도착 기폭은 전역 표를 바꾸지 않는다. 원격 포격만 두 칸을 쓴다.** 광물 없는 스캐럽 생성은 Staredit Availability Flags의 `0x2`를 같은 프레임 안에 켰다 끈다. 착탄 표식을 켜는 Sprites.dat - Visible은 모든 플레이어와, 같은 탄 flingy `172`를 쓰는 무기 19종 전체에 함께 걸리므로 필요 없으면 원판 값 `0`으로 되돌린다.
- **허용 대상은 감염된 테란과 스캐럽 두 종이다.** 벌처와 레이너 벌처는 애니메이션 13이 `end`를 실행해 본체 이미지를 지운다. 다른 종류에는 이 호출을 쓰지 않는다.
- **피아 판정이 다르다.** 감염된 테란 폭발(500)은 아군·적군을 가리지 않는다. 스캐럽 폭발(100~125)은 같은 플레이어의 비표적 유닛만 다치지 않고, 동맹 플레이어의 유닛은 정상으로 맞는다.
- **원격 발사 전에 스캐럽 상태를 맞춘다.** 보이는 목록으로 올라간 뒤여야 하고, Status Flags의 `0x80000`이 꺼진 멈춘 상태여야 하며, Order Queue Timer를 `0`으로 써야 한다.
