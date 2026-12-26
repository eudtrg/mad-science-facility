# 스캐럽을 연사하는 캐리어

## 영상 설명
- **앞부분**: 인터셉터를 40기 실은 캐리어가 적 공중 유닛에게 인터셉터를 계속 내보낸다. 화면 글씨의 출격 수가 6 → 13 → 19로 늘어난다.
- **뒷부분**: 스캐럽 30기를 실은 캐리어가 지상 부대에 유도 스캐럽을 잇달아 쏜다. 발사 수가 늘면서 적이 줄어든다.

## 개념
```
 ① 요구 조건 표      ── 격납 수 상한(인터셉터 8, 스캐럽 10) 검사를 늘 통과하게 바꾼다
        │
        ▼
 ② 유닛 종류 잠깐 바꾸기 ── 같은 틱에 캐리어를 리버로 바꿔 스캐럽을 싣고 바로 되돌린다
        │
        ▼ 교전하면
 ③ 출격 오더 바꾸기  ── 캐리어가 꺼낸 자식에게 인터셉터 공격 대신 스캐럽 공격 오더를 준다
        │
        ▼ 캐리어가 죽으면
 ④ 정리              ── 인터셉터와 스캐럽을 종류별로 따로 치운다
```

### ① 요구 조건 표 — 격납 상한을 푼다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)
- `ModifyUnitHangarCount`의 8기·10기 상한은 전역 [Unit Reqs data](reference.md#eud-514178) 표 안의 조건 하나(`0xFF0E`)로만 검사한다. 이 표의 인터셉터(`73`)·스캐럽(`85`) 고정 항목에서 그 조건을 늘 참인 `0xFF0B`로 바꾼다.
- 격납 수 칸 [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)·[Out Hangar Count](reference.md#cunit-c9)는 1바이트라 0~255까지 세고 256에서 0으로 돌아간다.

```eps
// 전역 Unit Reqs data(0x514178) 표 안의 고정 항목
function unlockHangarCaps() {
    wwrite(0x514330, 0xFF0B); // 인터셉터(73) 상한 검사(+0x1B8): 0xFF0E -> 0xFF0B
    wwrite(0x51434A, 0xFF0B); // 스캐럽(85) 상한 검사(+0x1D2): 0xFF0E -> 0xFF0B
}
```

### ② 유닛 종류 잠깐 바꾸기 — 캐리어에 스캐럽을 싣는다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)
- 캐리어의 [Unit Type](reference.md#cunit-64)을 리버(`83`)로 바꾸고, `ModifyUnitHangarCount`로 리버 격납물(스캐럽) 30기를 넣은 뒤, 같은 틱에 캐리어(`72`)로 되돌린다.
- 캐리어를 만들기 직전에 [First Empty Unit](reference.md#eud-628438)을 읽어 두면 그 캐리어의 주소가 된다.

```eps
function loadScarabsIntoCarrier(carrier, count, owner, loc) {
    var origUid = wread(carrier + 0x64);
    wwrite(carrier + 0x64, 83);                      // 리버(83)로 위장
    ModifyUnitHangarCount(count, 1, 83, owner, loc); // loc은 캐리어 위치
    wwrite(carrier + 0x64, origUid);                 // 같은 틱에 복원
}
```

### ③ 출격 오더 바꾸기 — 꺼낸 자식이 스캐럽 공격을 한다
캐리어의 교전 오더 [Attack Unit (Carrier)](reference.md#dat-orders-56)는 동시 출격 상한 없이 9프레임마다 격납고에서 하나를 꺼내, 인터셉터 종류의 [Units.dat - Attack Unit Order](reference.md#eud-663320) 오더를 준다.
- 인터셉터(`73`) 줄을 [Move&Attack (Interceptor)](reference.md#dat-orders-64)에서 [Move&Attack (Scarab)](reference.md#dat-orders-65)로 바꾼다. 꺼낸 스캐럽이 스캐럽 공격을 한다.

### ④ 정리 — 섞여 있어도 깨끗이 치운다
캐리어가 죽을 때의 정리는 인터셉터와 스캐럽을 종류별로 나눠 처리한다. 두 종류가 섞여 있어도 남는 것 없이 사라진다.

### 스캐럽 다시 채우기
스캐럽은 인터셉터처럼 돌아오지 않고 터져 사라진다. 캐리어의 생산 버튼은 인터셉터만 만든다. [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8)로 남은 수를 보고, 떨어지면 ②를 다시 한다.

## 주의 사항
- **[Unit Reqs data](reference.md#eud-514178)와 [Units.dat - Attack Unit Order](reference.md#eud-663320)는 맵 전체에 적용된다.** 인터셉터 줄이 스캐럽 공격인 동안 일반 인터셉터 캐리어가 교전하면, 인터셉터에 없는 애니메이션이 불려 맵에 바위(고인돌)가 영구로 생긴다. 일반 캐리어는 인터셉터를 모두 거둔 뒤 500픽셀 밖에 두고, 다시 교전하기 전에 인터셉터 줄을 [Move&Attack (Interceptor)](reference.md#dat-orders-64)로 되돌린다.
- **발사 뒤 90프레임 안에 닿아야 터진다.** 캐리어가 쏜 스캐럽은 공중으로 움직여 유닛과 지형에 막히지 않고 표적으로 곧게 간다. 90프레임 안에 닿지 못하면 피해 없이 사라진다.
- **격납고의 자식도 유닛 칸을 하나씩 쓴다.** 맵 전체 유닛 1700칸 안에서 센다.
