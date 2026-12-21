# 암석과 커맨드 센터 위에 지은 익스트랙터

## 영상 설명
왼쪽은 건설 불가 암석, 오른쪽은 아군 커맨드 센터다. 둘 다 근처에 베스핀 간헐천이 없다.

- `[J]` SCV 시야만 내리면 "그곳에는 지을 수 없습니다"로 실패한다. 아군 유닛 전체의 시야를 한 프레임 내리면 암석 위와 커맨드 센터 한가운데에 SCV가 익스트랙터를 짓기 시작하고, 다른 SCV들이 붙어 함께 완공한다.
- `[K]` 갓 완공한 익스트랙터는 가스가 0이다. 5000을 넣으면 커맨드 센터에 겹친 익스트랙터에서 SCV가 이동 거리 없이 8씩 캐 오고 가스가 오른다.
- `[L]` 암석 위 익스트랙터를 부수면 그 자리에 가스 5000이 그대로 남은 중립 베스핀 간헐천이 생긴다.

## 개념
```
 프레임 T (트리거)
   ② 시야 펄스: 이 플레이어와 시야를 주는 유닛 종류의 Sight Range = 12
               Fog of War Update Counter = 1
   ③ SCV: Build (SCV) 상태 1, 지을 건물 = 익스트랙터(149), 목표 = 4×2 중심
        │
        ▼ 프레임 T+1 맨 앞 (유닛 오더보다 먼저)
   안개 재계산 ── 탐험 비트는 두고 현재 시야만 지운다
   시야 공개   ── 시야 12 이상은 건너뛴다 → 목표 4×2 = "탐험됨 + 지금은 안개"
        │
        ▼
 ① 가스 건물 전용 검사 ── 탐험됨 + 안개 → 간헐천 찾기를 건너뛰고 바로 허용
 ③ 리파이너리가 아니면 ── 목표 중심에 새 건물을 바로 만들고 테란식으로 완공
        │   (트리거는 T+1 맨 앞에서 Sight Range 복원 · 카운터 = 1)
        ▼
 ④ 완공 익스트랙터 가스 0 ── Resource Count에 쓰면 +8 채취 · 부수면 그 자리에 중립 간헐천
```

### ① 가스 건물 전용 검사 — 탐험했지만 지금은 안 보이는 땅
건물 배치 검사는 가스 건물(리파이너리 `110`, 익스트랙터 `149`, 어시밀레이터 `157`)을 만나면 프로토스 전력, 지형·건설 불가·크립, 기존 건물·유닛 점유 검사를 모두 건너뛰고 가스 전용 검사로 바로 간다.
- 가스 전용 검사는 사람 플레이어의 실제 착공 검증에서, 대상 4×2칸이 모두 탐험 완료이면서 지금 시야는 안개에 덮여 있으면 간헐천 찾기를 건너뛰고 그대로 허용한다.
- 그래서 남은 일은 목표 칸을 "탐험됨 + 지금은 안개" 상태로 만들어 SCV의 착공 판정에 넘기는 것이다. 사람 슬롯([Player Type](reference.md#player-08)이 `2`)인 P1~P8 SCV만 쓴다.

### ② 한 프레임 시야 펄스 — 목표 칸만 안개로 덮는다
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

[Fog of War Update Counter](reference.md#eud-51ce98)에 `1`을 쓰면 다음 프레임 맨 앞에서 안개 재계산이 탐험 비트는 그대로 두고 현재 시야만 안개로 되돌린다. 곧바로 시야 공개 처리가 유닛 오더보다 먼저 돈다.
- 시야 공개는 시야 값이 `12` 이상이면 표 범위 밖으로 보고 멈추지 않고 건너뛴다. 그래서 목표를 비추는 모든 유닛 종류의 [Units.dat - Sight Range](reference.md#eud-663238)를 한 프레임만 `12`로 내리면, 목표 4×2칸이 정확히 "탐험됨 + 지금은 안개"인 채로 SCV 건설 판정에 넘어간다.
- 대상은 활성 유닛 목록에서 SCV 주인의 유닛과, [Shared Vision (target-index / trigger-owner bits)](reference.md#game-fc)로 그 주인에게 시야를 주는 플레이어의 유닛이다. SCV와 익스트랙터를 포함해 서로 다른 종류를 최대 32종까지 등록한다.
- 다음 프레임 `T+1` 맨 앞에서 백업한 시야 값을 모두 되돌리고 카운터에 다시 `1`을 써서 시야를 바로 복구한다.

```eps
var u = dwread(0x628430);                       // 활성 유닛 목록 처음
while (u != 0) {
    const uOwner = bread(u + 0x4C);
    if (uOwner == owner || (dwread(0x57F1EC + uOwner * 4) & ownerBit) != 0)
        _disableSightForUid(wread(u + 0x64));   // 원래 값 저장 후 Sight Range = 12
    u = dwread(u + 0x04);
}
_disableSightForUid(7); _disableSightForUid(149); // SCV, 익스트랙터
dwwrite(0x51CE98, 1);                           // 다음 프레임 맨 앞에서 안개 재계산
_issueScvExtractorOrder(scv, targetX, targetY);
```

### ③ 익스트랙터 바로 세우기 — SCV 건설 오더를 직접 건다
→ 개념 카드: [현재 오더](concepts/current-order.md), [생산 대기열](concepts/build-queue.md)

SCV의 [Target Pos X](reference.md#cunit-10)·[Target Pos Y](reference.md#cunit-12)를 지금 위치와 같게 맞춰, [Build (SCV)](reference.md#dat-orders-30)의 상태 1이 도착한 것으로 보고 바로 착공 판정을 하게 한다.
- [Build Queue Slot](reference.md#cunit-a4)을 `0`, [Build Queue 1](reference.md#cunit-98)을 `149`로 두고, [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 4×2 중심, [Order Target Unit](reference.md#cunit-5c)에 `0`, [Main Order State](reference.md#cunit-4e)에 `1`, [Order Queue Timer](reference.md#cunit-85)에 `0`을 쓴 뒤 [Main Order ID](reference.md#cunit-4d)를 `30`으로 바꾼다.
- SCV 건설 오더는 리파이너리(`110`)일 때만 기존 간헐천을 찾아 바꾼다. 그 밖의 건물인 익스트랙터(`149`)는 충돌로 밀리는 일 없이 목표 중심에 새 건물을 바로 만들고, 테란 건설 방식([Building Is Constructed (Terran)](reference.md#dat-orders-44)과 SCV의 [Is Building (SCV)](reference.md#dat-orders-33))으로 완공한다.
- 다른 SCV는 [Order Target Unit](reference.md#cunit-5c)에 미완성 익스트랙터를 넣고 [Is Building (SCV)](reference.md#dat-orders-33) 상태 `7`로 함께 용접하게 할 수 있다.

### ④ 가스 넣기와 중립 간헐천 — 완공한 뒤
새로 지은 익스트랙터는 가스가 `0`이다. 완공 뒤 [Resource - Resource Count](reference.md#cunit-d0)에 가스량을 쓰면 정상 `+8` 채취가 열린다.
- SCV를 채취에 넣으려면 목표 좌표와 [Order Target Unit](reference.md#cunit-5c)을 익스트랙터로 두고 [Move to Harvest Gas](reference.md#dat-orders-81)를 건다. 이후 [Can Enter Gas Mine](reference.md#dat-orders-82), [Enter/Exit Gas Mine](reference.md#dat-orders-83), [Return Gas](reference.md#dat-orders-84)로 원판대로 이어진다. 커맨드 센터에 겹친 익스트랙터라면 오가는 거리가 0이라 아주 빠르게 반복한다.
- 완공된 익스트랙터를 부수면 엔진이 같은 유닛을 그 자리에서 P12 중립 [Vespene Geyser](reference.md#dat-units-188)로 바꾸고, [Resource - Resource Count](reference.md#cunit-d0) 값은 그대로 둔다.

## 주의 사항
- **시야 표와 안개 카운터는 모든 플레이어가 같이 쓴다.** 펄스 프레임 동안 바꾼 유닛 종류의 시야가 모든 플레이어에게서 잠깐 빠진다. 모든 클라이언트가 같은 프레임에 실행하고, 다음 프레임 `T+1`에 들어서자마자 반드시 되돌린다.
- **목표를 비추는 유닛은 전부 시야 12로 내려야 한다.** 4×2칸 중 한 칸이라도 다른 아군이나 시야 공유 유닛의 시야가 남아 있으면 간헐천 찾기로 넘어가 착공이 실패한다. 펄스에 등록할 수 있는 종류는 32종까지다.
- **Sight Range를 무시하는 유닛은 펄스 구역에 두지 않는다.** 미완성 지상 건물(고정 시야 4), 옵티컬 플레어로 실명한 유닛(고정 시야 2), 시야 업그레이드를 마친 고스트·오버로드·스카웃·옵저버(고정 시야 11)는 표 값을 바꿔도 시야가 남는다.
- **익스트랙터(`149`)만 쓴다.** 어시밀레이터(`157`)는 건설 진행 애니메이션이 비어 있어 스프라이트가 바위처럼 굳거나 게임이 멈출 수 있다.
- **자리와 비용 조건이 있다.** 대상 4×2칸은 이전 프레임에 이미 탐험되어 있어야 하고, SCV는 목표 중심에서 128픽셀 안에 둔다. 4×2의 왼쪽 위 칸이 SCV와 같은 보행 구역이어야 해서 건설 불가 암석·다리·커맨드 센터 안은 되지만 물이나 절벽은 안 된다. 착공에 광물 50이 든다.
- **커맨드 센터에 겹친 간헐천은 지우지 않는다.** 커맨드 센터가 살아 있는 동안 그 위 간헐천을 `RemoveUnit`으로 지우면 커맨드 센터 바닥의 칸 점유 비트까지 지워질 수 있다. 그대로 두거나 커맨드 센터를 먼저 없앤 뒤 정리한다.
