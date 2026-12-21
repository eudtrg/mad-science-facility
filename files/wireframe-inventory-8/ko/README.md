# 영웅 상태창의 8칸 클릭 인벤토리

## 영상 설명
마린 영웅 하나의 상태창에 시즈 탱크(2×2), 벌처(1×2), 메딕·파이어뱃(1×1) 모양의 칸이 들어 있다.

- 저글링과 히드라리스크가 다가오면 칸을 눌러 처치하고, 메딕 칸으로 영웅 체력을 채운다. 칸을 눌러도 영웅 옆에 내려오지 않고 상태창 칸에 그대로 남는다.
- 칸을 짧은 간격으로 여러 번 눌러도 매번 바로 반응한다.
- 칸 유닛의 체력이 줄면 칸 색이 초록 → 노랑 → 빨강으로 바로 바뀐다.

## 개념
```
 ① 수송 상태창   ── 영웅 상태창이 수송선처럼 탑승 칸 8개를 그린다
 ② 태우기         ── 아이템 역할을 할 유닛 4기가 영웅에 탄다
        │
        ▼ 다 타면
 ③ 소속 돌리기    ── 4기의 소속을 구석에 둔 벙커로 바꾼다
        │
        ▼ 칸을 누르면
    하차가 벙커 쪽 길로 가서, 영웅의 칸은 그대로 두고 그 유닛의 소속만 0이 된다
        │
        ▼ 다음 프레임
 ④ 되돌리기       ── 소속 0을 보고 다시 벙커 소속으로 되돌린 뒤 칸 효과를 낸다
 ⑤ 칸 색          ── 칸 유닛의 체력이 칸 색이 된다
```

### ① 수송 상태창 — 영웅에게 탑승 칸을 그리게 한다
- [Unit Information](reference.md#eud-5193a0)에서 드롭십(`11`) 줄의 상태창 검사·표시 값을 영웅 줄에 그대로 옮긴다. 이 두 칸에는 원판 유닛이 쓰는 값만 먹힌다.
- 영웅의 [Units.dat - Transport Space Provided](reference.md#eud-660988)를 `8`로 두면 칸 8개가 열린다.
- 아이템 유닛들의 [Units.dat - Transport Space Required](reference.md#eud-664410)로 칸 크기를 정한다: `4`는 2×2, `2`는 1×2, `1`은 1×1. 합이 8이 되게 고른다.

```eps
// 전역 Unit Information 표(종류마다 12바이트)와 Units.dat 표에서 영웅 종류 줄을 고친다
function enableHeroTransportUi(heroUid) {
    const info = 0x5193A0;
    dwwrite(info + heroUid * 12 + 4, dwread(info + 11 * 12 + 4)); // 드롭십(11)의 상태창 검사
    dwwrite(info + heroUid * 12 + 8, dwread(info + 11 * 12 + 8)); // 드롭십(11)의 상태창 표시
    bwrite(0x660988 + heroUid, 8); // Transport Space Provided: 칸 8개
}
```

### ② 태우기 — 아이템 유닛을 영웅에 싣는다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)
- 아이템 유닛마다 [Order Target Unit](reference.md#cunit-5c)에 영웅을 넣고 [Move/Enter Transport](reference.md#dat-orders-92) 오더를 준다.
- 네 기 모두 [Connected Unit](reference.md#cunit-80)이 영웅이 되면 다 탄 것이다. 이때 영웅의 [Loaded Unit Index 1](reference.md#cunit-b0)부터 탑승 칸이 채워진다.

### ③ 소속 돌리기 — 영웅 슬롯은 유지한 채 클릭만 남긴다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)
상태창은 영웅의 탑승 칸만 보고 그리고, 칸을 눌렀을 때의 하차 처리는 그 유닛의 [Connected Unit](reference.md#cunit-80), 탑승 중 비트, 소유자를 본다.
- 다 탄 뒤 네 기의 [Connected Unit](reference.md#cunit-80)을 맵 구석의 벙커로 바꾼다. 이 벙커의 [Units.dat - Transport Space Provided](reference.md#eud-660988)는 `0`이다.
- 칸을 누르면 하차가 벙커 쪽 길로 간다. 지상 건물 하차라서 수송선의 15프레임 하차 대기를 건너뛰고, 벙커 공간이 `0`이라 벙커의 칸을 찾는 단계도 건너뛴다.
- 첫 클릭 때 대리 유닛은 구석 벙커 옆에 내려오지만 영웅의 탑승 칸 표시는 지워지지 않고, 그 유닛의 [Connected Unit](reference.md#cunit-80)만 `0`이 된다. 하차 명령은 모든 플레이어에게 같이 전해지므로 이 `0`이 곧 같은 클릭 신호다.

### ④ 되돌리기 — 누를 때마다 바로 다시 쓸 수 있게 한다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)
매 프레임 영웅이 살아 있을 때 네 기의 [Connected Unit](reference.md#cunit-80)을 본다. `0`이 된 유닛이 있으면:
- [Connected Unit](reference.md#cunit-80)을 다시 벙커로, [Status Flags](reference.md#cunit-dc)에 탑승 중 비트 `0x40`을 켜고, [Main Order ID](reference.md#cunit-4d)를 [Nothing 2 (Normal)](reference.md#dat-orders-23), [Main Order State](reference.md#cunit-4e)를 `0`으로 되돌린 뒤 그 칸의 효과를 낸다.

```eps
// 매 프레임 아이템 유닛마다 부른다. 1이면 그 칸이 눌린 것이다
function pollAndRearmSlot(hero, pad, item) {
    if (bread(hero + 0x4D) == 0) return 0;  // 영웅이 죽었으면 건너뜀
    if (dwread(item + 0x80) != 0) return 0; // 아직 안 눌림
    dwwrite(item + 0x80, pad);                        // Connected Unit: 다시 벙커
    dwwrite(item + 0xDC, dwread(item + 0xDC) | 0x40); // Status Flags: 탑승 중
    bwrite(item + 0x4D, 23);                          // Main Order ID: Nothing 2
    bwrite(item + 0x4E, 0);                           // Main Order State
    return 1;
}
```

### ⑤ 칸 색 — 아이템 상태를 색으로 보인다
칸의 색은 그 유닛의 [HP](reference.md#cunit-08) 비율이다. 체력을 바꾼 뒤 [Selection Status Refresh Flag](reference.md#eud-59723c)에 `1`을 쓰면 상태창이 바로 다시 그려진다.

## 주의 사항
- **구석 벙커의 [Units.dat - Transport Space Provided](reference.md#eud-660988)는 꼭 `0`이어야 한다.** 빠지면 하차 단계가 벙커 칸을 찾다 범위를 넘어 옆 메모리를 덮어쓴다.
- **벙커 둘레를 비워 두고 적이 못 오게 막는다.** 아이템 유닛이 그 자리에 잠깐 내려놓일 빈 땅이 있어야 한다.
- **되돌리기 전에 영웅이 살아 있는지 본다.** 영웅이 죽으면 엔진이 탑승 칸의 유닛도 같이 정리한다. 영웅의 [Main Order ID](reference.md#cunit-4d)가 `0`이 아닐 때만 돌린다.
- **영웅·벙커·아이템 유닛의 종류는 일반 유닛과 따로 쓴다.** 유닛 자료와 [Unit Information](reference.md#eud-5193a0)은 그 종류 전체에 적용된다.
