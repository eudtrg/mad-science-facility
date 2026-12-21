# 오더가 끊기지 않는 순간이동

## 영상 설명
원판 순간이동과 이 기법의 점멸을 세 막으로 비교한다. 시연에서는 P1의 야마토 포 연구만 켜 두고, 핵 사일로 재장전은 대기열 남은 시간을 줄여 처리했다.

- `[J]` 원판 `MoveUnit`: 야마토 포를 쏘러 다가가던 배틀크루저와 핵이 올라가는 중에 옮긴 고스트는 하던 일이 취소되고, Shift로 3단 예약한 마린은 예약 구간이 잘린다.
- `[K]` 점멸: 배틀크루저는 날아오는 유도탄을 피해 점멸한 뒤 그대로 야마토 포를 맞힌다. 고스트는 핵이 궤도에 숨은 뒤 파일런 방벽 너머로 점멸해도 빨간 조준점과 착탄이 끝까지 이어진다. 시즈모드 탱크는 사거리 안에서 옆으로 점멸해도 표적을 놓지 않고 바로 포격한다.
- `[L]` 3단 Shift 예약을 가진 마린 분대 3기가 포털 점멸을 지나서도 예약 구간을 잃지 않고 목적지까지 간다. 보급고로 사방이 막힌 곳으로 점멸시킨 골리앗은 제자리에 남아 하던 이동을 계속한다.

## 개념
```
 트리거 순간이동 (MoveUnit, 착지 건물이 아닌 유닛)
   ├─ 주변 유닛의 대상 참조 정리 · 날아오던 유도탄 추적 끊기
   ├─ 목적지 둘레 256×256에서 빈자리를 찾아 본체·포탑 함께 옮기기 · 선택 유지
   └─ 맨 끝: 완성 비트가 켜져 있으면 ──▶ 오더 초기화
                         ▲
 ① 이 프레임만 완성 비트를 끄고 직후 켠다 ── 오더 초기화만 빠진다
 ② 이동 오더는 단계 0으로 돌려 새 위치에서 다시 길찾기 (순찰은 큐가 있을 때만)
 ③ 고스트 핵 조준: 핵미사일이 숨은 뒤에만 점멸
 ④ 시즈 표적: 도착 지점이 사거리 안일 때만 점멸
```

### ① 완성 비트 잠깐 끄기 — 오더 초기화만 건너뛴다
→ 개념 카드: [현재 오더](concepts/current-order.md), [유닛 상태와 특성 플래그](concepts/unit-flags.md)

원판 `MoveUnit` 액션은 착지 건물이 아닌 유닛(지상·공중 유닛)을 이렇게 옮긴다.
- 먼저 주변 유닛이 이 유닛을 노리던 대상 참조를 정리하고, 날아오던 유도탄의 추적을 끊는다.
- 목적지 둘레 256×256픽셀 안에서 충돌 없는 자리를 찾아 유닛과 포탑 보조 유닛의 좌표를 함께 옮긴다. 선택은 풀지 않는다.
- 이 정리가 모두 끝난 맨 마지막에서만 [Status Flags](reference.md#cunit-dc)의 비트 0(완성)을 보고, 켜져 있으면 오더를 초기화한다.

원판대로 두면 야마토 포 접근(단계 1)처럼 중단할 수 있는 구간의 오더가 그 자리에서 취소되고, Shift로 예약한 이동 구간도 한 칸씩 잘린다. 야마토 포 발사 단계(단계 2)나 핵 조준처럼 중단 금지 표시가 붙은 오더는 즉시 교체되지 않는다.

그래서 순간이동 직전에 비트 0만 끄고 직후에 무조건 다시 켜면, 앞의 안전 배치·유도탄 회피·선택 유지는 다 받고 마지막 오더 초기화만 빠진다. 끄고 켜는 일이 같은 프레임 안에서 끝나므로 다른 처리에는 미완성 상태가 보이지 않는다. 전역 자료는 한 바이트도 고치지 않는다.

옮길 유닛 하나만 고르도록 그 유닛 좌표에 반지름 2픽셀짜리 로케이션을 두고, [Location Table](reference.md#game-eb70)의 고도 플래그로 공중·지상을 나눈 뒤 소유자의 `MoveUnit`을 1기만 실행한다.

```eps
function blinkPreserveOrderRaw(u, dstX, dstY, srcLoc, dstLoc) {
    if (canBlinkUnit(u) == 0) return 0;
    const origX = wread(u + 0x28);
    const origY = wread(u + 0x2A);
    const owner = bread(u + 0x4C);
    const origFlags = dwread(u + 0xDC);
    const isAir = ((origFlags & FLAG_IN_AIR) != 0) ? 1 : 0;

    dwwrite(u + 0xDC, origFlags & MASK_CLEAR_COMPLETED);   // 완성 비트 끄기
    _execRawMoveUnit(u, owner, isAir, dstX, dstY, srcLoc, dstLoc);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_COMPLETED); // 배치에 실패해도 무조건 복원

    var moved = 0;
    if (wread(u + 0x28) != origX || wread(u + 0x2A) != origY) moved = 1;
    if (moved == 1 && canRepathAfterBlink(u) == 1) bwrite(u + 0x4E, 0);
    return moved;
}
```

### ② 이동 오더 다시 잇기 — 새 위치에서 원래 목적지로
`MoveUnit`은 좌표를 옮기면서 유닛이 지금 향하던 이동 지점도 도착 좌표로 덮어쓴다. 그래서 이동 오더는 점멸 직후 [Main Order State](reference.md#cunit-4e)를 `0`으로 써서 첫 단계부터 다시 돌린다. 그러면 새 위치에서 원래 목적지로 길을 다시 찾는다.
- 이동(오더 6, [Ignore (Normal)](reference.md#dat-orders-6))과 [Attack Move](reference.md#dat-orders-14)는 항상 되돌린다. Shift 예약은 오더 대기열에 그대로 있어서 예약 구간도 잃지 않는다.
- 순찰([Patrol (Normal)](reference.md#dat-orders-152))은 단계 0에 들어갈 때 왕복용 예약 지점이 아직 없으면 지금 좌표, 곧 점멸 도착 지점을 왕복 거점으로 덮어쓴다. 그래서 왕복 지점이 이미 대기열에 들어간 상태(단계 1, [Order Queue Count](reference.md#cunit-84) 1 이상)일 때만 `0`을 쓴다.
- 그 밖의 오더(야마토 포, 핵 조준, 시즈 표적 등)는 단계를 건드리지 않는다.

### ③ 고스트 핵 조준 — 핵미사일이 숨은 뒤에만 점멸한다
`MoveUnit`의 대상 참조 정리는 보이는 활성 유닛 목록을 훑으며, 옮겨지는 유닛을 가리키는 [Connected Unit](reference.md#cunit-80)을 비운다.
- 핵미사일은 발사 뒤 올라가는 동안([Attack (Nuke)](reference.md#dat-orders-125) 단계 0~2) 이 목록에 있다. 이때 고스트를 옮기면 핵미사일이 고스트를 가리키던 연결이 끊겨, 다음 프레임에 핵이 스스로 취소된다. 원판 순간이동에서 핵이 사라지는 까닭이 이것이다.
- 다 올라간 뒤(단계 3부터)에는 핵미사일이 숨은 유닛 목록으로 옮겨져 정리가 닿지 않는다. 이때는 고스트를 방벽 뒤로 옮겨도 빨간 조준점과 착탄 폭발이 끝까지 이어진다.
- 그래서 고스트가 [Nuke Track (Ghost)](reference.md#dat-orders-129) 중이면, [Connected Unit](reference.md#cunit-80)의 핵미사일이 [Attack (Nuke)](reference.md#dat-orders-125) 단계 3 이상일 때만 점멸을 허락한다.

### ④ 시즈 탱크 표적 — 사거리 안으로만 점멸한다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

시즈모드 탱크(종류 30)는 본체의 [Watch Target](reference.md#dat-orders-100)과 포탑 보조 유닛의 [Attack (Subunit)](reference.md#dat-orders-22)이 함께 명시 표적(자동 표적 비트가 꺼진 상태)을 붙잡는다. `MoveUnit`이 포탑 좌표까지 같이 옮기므로 조준은 유지된다. 다만 도착 지점이 시즈 포 사거리 64~384픽셀 밖이면 다음 틱의 사거리 검사에서 표적이 풀린다.
- 본체 오더가 [Watch Target](reference.md#dat-orders-100)이나 [Attack Unit (Normal)](reference.md#dat-orders-10)이면 표적을 찾는다. 본체 [Order Target Unit](reference.md#cunit-5c)이 비어 있으면 [Sub Unit](reference.md#cunit-70) 포탑의 [Order Target Unit](reference.md#cunit-5c)을 본다.
- 목적지에 둔 탱크와 표적의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 상자 경계 거리가 64~384픽셀 안일 때만 점멸한다.

## 주의 사항
- **착지 건물이 아닌 완성 유닛만 쓴다.** 착지 건물([Status Flags](reference.md#cunit-dc) 비트 1)은 다른 건물 이동 경로를 탄다. 미완성 유닛, 벙커·수송선에 탄 유닛, 핵미사일 자체(종류 14), P1~P8이 아닌 유닛은 거른다.
- **배치에 실패해도 완성 비트는 같은 프레임에 되돌린다.** 목적지 둘레 256×256픽셀이 완전히 막혀 옮기지 못해도 복원해야 한다. 안 그러면 다음 프레임에 유닛이 미완성 상태로 남는다. 이때 함수는 `0`을 돌려준다.
- **핵미사일이 숨기 전(단계 2 이하)에는 고스트를 점멸하지 않는다.** 가드를 건너뛰면 핵미사일이 바로 취소된다.
- **왕복 지점이 없는 순찰 유닛은 단계를 `0`으로 쓰지 않는다.** 점멸 도착 지점이 새 왕복 거점이 된다.
- **시즈모드 탱크는 사거리 가드를 거친다.** 목적지가 표적에서 64~384픽셀 밖이면 다음 틱에 표적 고정이 풀린다.
