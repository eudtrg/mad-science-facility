# 마린 주위에 터지는 9발 폭발 링

## 영상 설명
왼쪽은 아무것도 하지 않는 대조용 마린, 오른쪽은 링을 터뜨리는 마린이다. 화면 글씨는 지금 외형과 쏜 횟수다.

- `[J]`를 누르면 오른쪽 마린의 중심과 둘레 8곳에 폭발이 차례로 9발 터진다.
- `[K]`를 누르면 외형이 야마토 폭발 → 리콜 소용돌이 → 스캐너 스윕 순으로 바뀐다. 터지는 도중에 눌러도 남은 폭발부터 새 외형으로 터진다.
- 링이 끝나면 마린은 평소처럼 대기 자세로 돌아온다.

## 개념
```
 ① 자기 자리 시전   ── 디스럽션 웹 오더를 검사 없이 자기 좌표로 시전시켜 애니메이션 번호를 그대로 넘긴다
        │
        ▼ 애니메이션 186
 ② 옆 스크립트로 넘어가기 ── 개수 검사가 없어서 마린 스크립트 밖, 스캐너 스윕의 Init 자리를 읽는다
        │
        ▼
 ③ 9발 링           ── 중심 1곳과 둘레 8곳에 sprol 380. 유닛·탄 슬롯은 쓰지 않는다
        │                매 발 Sprites.dat - Image를 새로 읽어 외형이 바로 바뀐다
        ▼
 ④ 대기로 돌아가기   ── 마린의 원래 애니메이션 12를 한 번 불러 Guard로 돌려보낸다
```

### ① 자기 자리 시전 — 디스럽션 웹 오더를 발사대로 쓴다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)

오더 181([Use Ability (Disruption Web)](reference.md#dat-orders-181))은 9프레임마다 도는 느린 오더지만, [Order Queue Timer](reference.md#cunit-85)를 `0`으로 두면 다음 프레임에 바로 공통 주문 처리로 들어간다.
- 처음 한 번, 오더 181의 [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)을 `0`, [Orders.dat - Energy Technology](reference.md#eud-664e00)를 `44`(기술 없음, 에너지 0)로 둔다. 무기 표적·기술·에너지 검사를 모두 통과한다. [Orders.dat - Targeting](reference.md#eud-665880)은 원판 `101`(사거리 0~288)을 그대로 둔다.
- 쏠 때는 오더 181의 [Orders.dat - Animation](reference.md#eud-664d40)을 `186`으로 두고, 마린의 [Target Pos X](reference.md#cunit-10)·[Y](reference.md#cunit-12), [Next Target Waypoint X](reference.md#cunit-1c)·[Y](reference.md#cunit-1e), [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)를 모두 자기 [Position X](reference.md#cunit-28)·[Y](reference.md#cunit-2a)로 맞춘다. [Order Target Unit](reference.md#cunit-5c)는 `0`이다.
- [Movement Flags](reference.md#cunit-20)에서 이동 중 `0x02`와 시전 잠금 `0x08`을 끄고, [Main Order State](reference.md#cunit-4e) `0`, [Order Signal](reference.md#cunit-4f)의 `0x02` 끔, [Spell Cooldown](reference.md#cunit-57) `0`, Order Queue Timer `0`을 쓴 뒤 [Main Order ID](reference.md#cunit-4d)를 `181`로 둔다.
- 자기 좌표 지점 시전이라 시야·사거리·회전 검사를 0프레임 만에 통과하고, Animation의 8비트 값(0~255)이 그대로 애니메이션 처리로 넘어간다.

```eps
function fireOrderAnim(u, anim) {
    bwrite(0x664D40 + 181, anim);             // 전역 Orders.dat - Animation의 오더 181 칸
    const pos = dwread(u + 0x28);             // Position X·Y (4바이트 한 번에)
    dwwrite(u + 0x10, pos);                   // Target Pos X·Y
    dwwrite(u + 0x1C, pos);                   // Next Target Waypoint X·Y
    dwwrite(u + 0x58, pos);                   // Order Target X·Y
    dwwrite(u + 0x5C, 0);                     // Order Target Unit
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5); // Movement Flags: 0x02·0x08 끔
    bwrite(u + 0x4E, 0);                      // Main Order State
    bwrite(u + 0x4F, bread(u + 0x4F) & 0xFD); // Order Signal: 0x02 끔
    bwrite(u + 0x57, 0);                      // Spell Cooldown
    bwrite(u + 0x85, 0);                      // Order Queue Timer: 다음 프레임 바로
    bwrite(u + 0x4D, 181);                    // Main Order ID
}
```
- 쏘기 전에 마린이 살아 있는지([HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c)), [Unit Type](reference.md#cunit-64)이 `0`이나 `20`인지, 락다운·스테이시스·마엘스트롬 같은 행동 불가 상태가 아닌지 확인한다.

### ② 옆 스크립트로 넘어가기 — 마린 스크립트 밖을 읽는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

애니메이션 처리는 스크립트 머리에 적힌 애니메이션 개수를 확인하지 않고, `[스크립트 버퍼 시작 + 머리 위치 + 8 + 2 × 애니메이션 번호]`의 2바이트를 그대로 실행 위치로 쓴다.
- 마린 스크립트(`78`, 머리 위치 `28872`, 애니메이션 0~12만 있음)에서 `186`을 부르면 `28872 + 8 + 372 = 29252`를 읽는다.
- 이 자리는 바로 옆 스캐너 스윕 스크립트(`81`, 머리 위치 `29244`)의 Init 자리(`29244 + 8 = 29252`)와 정확히 같다. 마린이 스캐너 스윕의 Init을 돈다.
- 마린 그림자(이미지 `240`)는 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)이 원래 `0`이라 Init·Death 밖의 애니메이션을 건너뛴다. 그래서 본체(이미지 `239`)만 `186`을 실행한다.

### ③ 9발 링 — 장식 스프라이트만 뿌린다
스캐너 스윕 Init은 30프레임 동안 중심 1곳과, 중심에서 약 45~48픽셀 떨어진 둘레 8곳에 모두 9번 `sprol 380`을 실행한다.
- `sprol`은 유닛이나 탄을 만들지 않고 시전자보다 한 단계 높은 곳에 효과 스프라이트만 만든다. 유닛 슬롯과 탄 슬롯이 하나도 줄지 않는다.
- 9번 각각 실행하는 순간 스프라이트 `380`의 [Sprites.dat - Image](reference.md#eud-666160)를 읽는다. 그래서 터지는 도중에도 야마토 `544`(28프레임 뒤 끝), 리콜 `391`(30프레임 뒤 끝), 원판 스캐너 `546`(17프레임 뒤 끝)으로 외형을 바꿀 수 있다. HD 화면에도 바로 반영된다.

```eps
// 전역 Sprites.dat - Image 표의 스프라이트 380 칸. 남은 폭발부터 새 외형으로 터진다
function setRingSkin(imgId) {
    if (imgId >= 999) return 0;
    wwrite(0x666160 + 380 * 2, imgId); // 544 야마토, 391 리콜, 546 스캐너
    return 1;
}
```

### ④ 대기로 돌아가기 — 원래 애니메이션으로 빠져나온다
9발을 뿜은 뒤 스캐너 스윕 스크립트는 긴 대기 루프에 머문다. 34프레임째에 오더 181의 Animation을 `12`로 바꿔 같은 방법으로 한 번 더 시전시키면, 마린의 정상 애니메이션 `12`(`WalkingToIdle`)가 불린다. 이어서 현재 오더를 3([Guard (Player)](reference.md#dat-orders-3))으로, [Movement State](reference.md#cunit-97)를 `0x0A`로 돌려 평소 대기로 복귀시킨다.
- 엔진은 150프레임마다 모든 유닛의 Order Queue Timer를 다시 나눠 준다. 그 틱과 겹치면 1~2프레임 늦어질 수 있으므로, Main Order State가 `2`가 될 때까지 Order Queue Timer `0`을 계속 써 준다.

## 주의 사항
- **쓰는 자료는 맵 전체가 같이 쓴다.** 오더 181의 세 칸과 스프라이트 `380`의 이미지는 모든 플레이어와 유닛 종류에 걸린다. 되돌리기 전까지 원판 커세어의 디스럽션 웹 시전과 스캐너 스윕 외형도 함께 바뀐다. 모든 플레이어 트리거에서 같은 프레임에 실행하고, 필요하면 원래 값으로 되돌린다.
- **마린과 짐 레이너(마린)에만 쓴다.** `186`이 스캐너 스윕 Init과 맞는 것은 스크립트 `78`을 쓰는 테란 마린(`0`)과 짐 레이너 마린(`20`)뿐이다. 다른 유닛에 같은 번호를 부르면 엉뚱한 명령이나 `0` 위치를 읽어 바위(고인돌)나 그래픽 깨짐이 생긴다.
- **행동할 수 없는 마린은 거른다.** 죽는 중이거나 [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)가 도는 마린에는 쓰지 않는다.
- **외형 이미지는 `999` 미만이고 Init이 `end`로 끝나는 효과만 쓴다.** Sprites.dat - Image는 `999` 미만 번호만 실제로 기록된다. 끝나지 않는 이미지를 넣으면 스프라이트가 반납되지 않고 쌓인다.
- **시전자 자리에 시야가 있어야 한다.** 오더 181은 시전자가 선 타일이 보여야 발동한다.
