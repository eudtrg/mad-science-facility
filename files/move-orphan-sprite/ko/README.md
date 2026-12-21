# 궤도를 도는 주인 잃은 드론 그림

## 영상 설명
- [1/2] 왼쪽 일반 드론과 가운데 드론 5기를 같이 죽인다. 왼쪽은 터져 사라지고 가운데 5기는 그림만 남는다. 화면 글씨의 사용 중인 유닛 수가 7에서 1(조종용 오버로드)로 줄어든다.
- 오버로드 1기가 남은 드론 그림 5개를 타원 궤도로 돌린다. 오버로드 자신은 제자리에서 0픽셀도 밀리지 않는다.
- [2/2] 그림이 18프레임 간격으로 하나씩 회수되어 5개에서 0개로 줄고, 남은 그림은 비대칭 궤도로 계속 돈다. 다 회수한 뒤에도 유닛 수와 표 값이 깨끗하다.

## 개념
```
 ① 멈춘 스크립트로 만들기 ── 만드는 순간만 이미지 표를 무한 대기 스크립트로 바꿨다가 바로 되돌린다
        │
        ▼ KillUnit
 ② 사망 다음 틱 분리     ── 죽는 처리가 끝난 다음 프레임에 유닛의 스프라이트 칸을 0으로 비운다
        │                   유닛 칸만 빈 목록으로 돌아가고 그림은 화면에 남는다
        ▼
 ③ 조종기로 옮기기       ── 조종기 1기의 스프라이트 칸에 남은 그림을 꽂고 MoveUnit, 끝나면 원래 그림으로 되돌린다
        │
        ▼ 다 쓰면
 ④ 파일런으로 회수       ── 더미 파일런의 오라 칸에 그림을 걸고 같은 틱에 지우면 함께 정리된다
```

### ① 멈춘 스크립트로 만들기 — 이 유닛만 무한 대기 그림을 갖는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

`CreateUnit`은 끝나기 전에 주 이미지를 바로 만든다. 이때 [Images.dat - Iscript ID](reference.md#eud-66ec48)의 스크립트 번호로 찾은 스크립트 머리 위치와 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) 값을 이미지 안에 복사해 둔다.
- 만들기 직전에 드론 이미지의 Iscript ID를 `289`, Use Full Iscript를 `0`으로 쓰고, `CreateUnit` 바로 뒤 같은 트리거 틱에 두 값을 되돌린다. 방금 만든 유닛만 스크립트 289와 Init·Death 전용 표시를 계속 갖고, 다른 유닛에는 한 프레임도 번지지 않는다.
- 스크립트 289는 선택원 스크립트다. Init·Death 모두 `wait 125`에서 되돌아가는 무한 반복이고 `end`, 난수, 자식 이미지 생성이 없다.
- 고르는 종류는 [Units.dat - Subunit 1](reference.md#eud-6607c0)이 `228`(포탑 없음)이고 [Units.dat - Advanced Flags](reference.md#eud-664080)의 건물 비트(`0x1`)가 꺼진 유닛이다. 만들기 전 [First Empty Unit](reference.md#eud-628438)을 읽어 두고, 만든 뒤 이 값이 바뀌었는지와 [Sprite](reference.md#cunit-0c)가 정상인지 보고 그 스프라이트 주소를 저장한다.

### ② 사망 다음 틱 분리 — 유닛 칸만 돌려보내고 그림은 남긴다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

`KillUnit`으로 죽이면 그 프레임의 오더 처리가 [Die](reference.md#dat-orders-0) 오더에서 [Main Order State](reference.md#cunit-4e)에 `1`을 쓰고 Death 애니메이션(여기서는 무한 대기)을 튼다. 그리고 스프라이트는 풀지 않은 채 선택원과 위치 색인만 떼고 유닛을 사망 목록으로 옮긴다.
- 다음 프레임에 [Main Order ID](reference.md#cunit-4d) `0`과 상태 `1`을 확인하고 [Sprite](reference.md#cunit-0c)에 `0`을 쓴다.
- 사망 목록 정리는 이 칸이 0인 걸 보고 스프라이트 해제를 건너뛴 채 유닛 칸만 빈 목록으로 돌려보내고 [Unit Pool In-Use Count](reference.md#eud-6283f0)를 1 줄인다.
- 떨어져 나온 그림은 타일 줄 그리기 목록에 남아 평소처럼 그려진다. 스크립트는 무한 대기라 매 프레임 드는 비용도 거의 없다.

```eps
// KillUnit 다음 프레임부터 매 프레임 확인한다
function tryDetachOrphan(u, expectedSprite, expectedUid) {
    if (bread(u + 0x4D) != 0) return 0;               // Main Order ID: Die
    if (bread(u + 0x4E) != 1) return 0;               // Main Order State 1: 죽는 처리 끝
    if (wread(u + 0x64) != expectedUid) return 0;     // Unit Type
    if (dwread(u + 0x0C) != expectedSprite) return 0; // Sprite
    dwwrite(u + 0x0C, 0);                             // 유닛 칸만 반납되고 그림은 남는다
    return 1;
}
```

### ③ 조종기로 옮기기 — 스프라이트 칸만 잠깐 바꿔 끼운다
`MoveUnit`은 유닛을 옮기기 전에 위치 색인에서 먼저 빼고, 그 유닛의 [Sprite](reference.md#cunit-0c)가 가리키는 스프라이트의 좌표와 타일 줄 목록을 옮긴 뒤, 새 좌표로 위치 색인에 다시 넣는다.
- 소유자당 1기뿐인 공중 유닛(예: 오버로드)을 조종기로 둔다. 조종기가 살아 있고 [Player ID](reference.md#cunit-4c)·[Unit Type](reference.md#cunit-64)이 맞는지 본 뒤, 조종기의 [Sprite](reference.md#cunit-0c)에 남은 그림의 주소를 쓰고 출발 로케이션을 `Anywhere`로 둔 `MoveUnit`으로 목적지에 옮긴다.
- 같은 틱 안에서 그림 수만큼 되풀이한 뒤, 끝에 조종기의 원래 스프라이트 주소를 되돌려 쓰고 제자리로 `MoveUnit`을 한 번 준다. 조종기의 좌표, 위치 색인 상자, [Pathing Flags](reference.md#cunit-105)의 공중·지상 비트까지 하나도 어긋나지 않고 돌아온다.

```eps
// 조종기(ctrl)의 Sprite 칸에 남은 그림을 꽂고 옮긴다
function moveOrphanStep(ctrl, ctrlUid, owner, anywhereLoc, tmpLoc, orphanSprite, dstX, dstY) {
    dwwrite(ctrl + 0x0C, orphanSprite);
    setloc(tmpLoc, dstX, dstY);
    MoveUnit(1, ctrlUid, owner, anywhereLoc, tmpLoc);
}
// 같은 틱 끝: 원래 그림을 되돌려 꽂고 제자리로 한 번 더 옮긴다
function finishOrphanMove(ctrl, ctrlSprite, ctrlUid, owner, anywhereLoc, tmpLoc, homeX, homeY) {
    dwwrite(ctrl + 0x0C, ctrlSprite);
    setloc(tmpLoc, homeX, homeY);
    MoveUnit(1, ctrlUid, owner, anywhereLoc, tmpLoc);
}
```

### ④ 파일런으로 회수 — 다른 유닛 제거 길에 그림을 얹는다
더미 프로토스 파일런(`156`)은 만든 직후 [Resource - Resource Count](reference.md#cunit-d0) 칸(파일런에선 오라 그림 칸)이 `0`이고, 실제 오라는 그 프레임 [Script (PSI Provider)](reference.md#dat-orders-164) 오더에서 만들어진다.
- 2x2 파일런을 놓을 수 있는 빈 평지에 파일런을 만들고, 같은 틱에 이 칸에 남은 그림의 주소를 쓴다.
- 방금 만든 파일런의 실제 좌표 둘레 ±16픽셀만 `RemoveUnitAt`으로 지운다. 오더 164가 바로 숨김 사망([Die](reference.md#dat-orders-0))으로 덮여 자기 오라는 만들지 않는다.
- 파일런을 지우는 과정이 이 칸의 그림과 그 아래 이미지를 타일 줄에서 떼어 반납하고, 파일런 자신의 스프라이트와 유닛 칸까지 정리한다. 새는 칸이 남지 않는다.

## 주의 사항
- **이미지 표 두 칸은 모든 플레이어가 같이 쓴다.** 그 이미지를 쓰는 모든 플레이어의 같은 종류 유닛에 적용되므로 `CreateUnit` 바로 뒤 같은 틱에 되돌리고, 생성이 실패하는 등 중간에 빠지는 경로에서도 반드시 되돌린다.
- **너무 일찍 떼면 게임이 꺼진다.** 살아 있을 때나 `KillUnit`과 같은 틱(상태 `0`)에 [Sprite](reference.md#cunit-0c)를 0으로 쓰면 숨김 검사나 제거 과정이 빈 스프라이트를 읽다가 꺼진다. 오더 `0`과 상태 `1`을 함께 확인한 다음 프레임에만 뗀다.
- **Use Full Iscript `0`을 꼭 같이 새긴다.** 스크립트 289에는 Init(0)·Death(1)만 있고, 애니메이션 2는 바위(고인돌)를 만드는 길로, 11·12는 범위 밖 위치로 튄다. 생성 순간에 `0`을 같이 새겨야 죽이기 전에 유닛이 움직이거나 멈춰도 없는 애니메이션으로 들어가지 않는다.
- **조종기는 1기만 두고, 옮기기가 끝날 때마다 원래 그림으로 돌려놓는다.** 되돌리기를 빠뜨리면 조종기가 남의 그림을 달고 다닌다. 조종기가 죽었으면 옮기기를 시작하지 않는다.
- **회수에 성공하면 들고 있던 그림 주소를 바로 비운다.** 그대로 두면 같은 그림을 두 번 풀게 된다. 막힌 타일이라 파일런이 안 만들어져 실패하면 주소를 그대로 들고 있다가 다시 시도한다. 회수할 때 파일런용 스프라이트 1칸이 잠깐 필요하므로 2,500칸 스프라이트 풀에 늘 여유를 남긴다.
