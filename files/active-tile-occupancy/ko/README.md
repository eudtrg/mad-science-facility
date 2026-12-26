# 짓지 못하는 빈 땅과 겹쳐 지은 건물

## 영상 설명
- 왼쪽: 빈 땅 2×2 칸에 점유만 칠한다. 화면에 유닛은 없고, 질럿은 그 칸을 그대로 지나가지만 프로브의 건설 명령은 거절된다.
- 오른쪽: 넥서스 위에 파일런을 지으라고 하면 처음에는 거절된다. 넥서스 아래 4×4 점유를 지운 뒤 다시 명령하면 넥서스 위에서 파일런 워프가 시작되고 광물이 500에서 400으로 준다.
- 시연 맵은 짧은 영상 안에 완공까지 보이도록 파일런의 [Units.dat - Build Time](reference.md#eud-660428)을 72프레임으로 줄여 두었다.

## 개념
```
 칠하기 (빈 땅에 결계)                       지우기 (기존 건물 아래)
 ① 배치 크기 = 칠할 크기 → CreateUnit       ① 배치 크기 = 0 → CreateUnit
    만들면서 칸 점유가 켜진다                     검사·등록이 0회라 건물 위에서도 통과
 ② 배치 크기 = 0 → RemoveUnitAt             ② 배치 크기 = 지울 크기 → RemoveUnitAt
    해제가 0회라 켠 칸이 남는다                   없애면서 기존 건물 칸까지 꺼진다
        │                                            │
        └──────── 같은 트리거 안에서 원래 크기로 복원 ────┘
                  더미는 한 프레임도 화면에 안 남는다
                          │
                          ▼
 ③ 점유가 켜진 칸   ── 건설·착륙·크립 확산은 막고 지상 길찾기는 안 본다
 ④ 점유가 꺼진 칸   ── 기존 지상 건물을 건너뛰고 그 위에 새 건물을 착공한다
```

### ① 만들 때와 없앨 때 크기 엇갈리기 — 점유 칸을 켜고 끄는 원리
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

지상 건물을 맵에 등록하고 해제하는 처리는 부를 때마다 [Units.dat - Building Dimensions](reference.md#eud-662860)를 새로 읽는다. 그 픽셀 크기를 32픽셀 타일 수로 바꿔, 등록할 때는 그만큼 칸의 점유 비트(`0x08000000`, [Active Tile Buffer](reference.md#legacy-6d0e84)의 칸마다 있는 비트)를 켜고 해제할 때는 끈다.
- 폭이나 높이가 `0`이면 배치 검사 반복과 비트 갱신 반복이 모두 0회로 끝난다. 그래서 `0` 크기로 만들면 기존 건물 위에서도 통과하고, `0` 크기로 없애면 방금 켠 칸을 건드리지 않는다.
- 칠하기는 칠할 크기로 만들고 `0`으로 없앤다. 지우기는 `0`으로 만들고 지울 크기로 없앤다. 크기 값은 아래 16비트가 폭, 위 16비트가 높이인 픽셀이라 `(tw << 5) | (th << 21)`로 넣는다.

```eps
// 칠하기 핵심: 칠할 크기로 만들고, 0 크기로 없앤 뒤 원래 값으로 되돌린다
const boxAddr = 0x662860 + dummyUid * 4;   // Building Dimensions
const orig = dwread(boxAddr);
const u = dwread(0x628438);                // First Empty Unit: 만들어질 유닛 자리
dwwrite(boxAddr, (tw << 5) | (th << 21));
CreateUnit(1, dummyUid, loc, owner);       // 등록: 칸 점유가 켜진다
if (dwread(0x628438) == u) { dwwrite(boxAddr, orig); return 0; } // 생성 실패
const dx = wread(u + 0x28); const dy = wread(u + 0x2A);
setloc(loc, dx - 2, dy - 2, dx + 2, dy + 2); // 실제로 놓인 자리로 좁힌다
dwwrite(boxAddr, 0);
RemoveUnitAt(1, dummyUid, loc, owner);     // 해제가 0회라 켠 칸이 남는다
dwwrite(boxAddr, orig);
```

### ② 한 트리거 안에서 끝내기 — 더미가 화면에 남지 않는다
`CreateUnit`과 `RemoveUnitAt`은 둘 다 액션을 실행하는 도중에 건물 등록과 해제를 끝낸다.
- `RemoveUnitAt`은 칸 해제 직후 더미 스프라이트의 [Draw Flags](reference.md#csprite-0e)에 숨김 비트(`0x20`)를 켜고 [Die](reference.md#dat-orders-0) 오더를 걸어 둔다. 다음 프레임 회수는 두 번째 해제를 건너뛰고 유닛·스프라이트 자리만 돌려준다.
- 그래서 크기 바꾸기, 만들기, 크기 전환, 없애기, 원래 크기 복원이 한 틱에 다 끝나고, 더미는 한 프레임도 보이지 않는다.
- 만들기 전에 [First Empty Unit](reference.md#eud-628438)(다음에 만들 유닛 자리를 가리키는 전역 값)을 읽어 두고, 만든 뒤 이 값이 바뀌지 않았으면 지형이나 점유에 막혀 실패한 것으로 보고 바로 원래 크기로 되돌린다. 성공했으면 그 유닛의 실제 좌표(격자에 맞춰 옮겨진 자리)로 로케이션을 좁혀서 없앤다.

### ③ 점유가 켜진 칸 — 보이지 않는 건설 결계
프로브 건설 오더 [Build (Probe)](reference.md#dat-orders-31)의 배치 검사는 칸의 점유 비트부터 본다. 비트가 켜져 있으면 건물 건설, 테란 건물 착륙, 크립 확산을 바로 막는다.
- 지상 길찾기는 이 비트를 보지 않는다. 그래서 보병과 일꾼은 결계를 그냥 지나간다.

### ④ 점유가 꺼진 칸 — 기존 건물 위에 겹쳐 짓기
→ 개념 카드: [현재 오더](concepts/current-order.md), [생산 대기열](concepts/build-queue.md)

점유 비트가 `0`이면 이어지는 유닛 겹침 검사가 기존 지상 건물을 건너뛰게 되어 있다. 그래서 넥서스 아래 점유를 지우면 그 위에 파일런이 정상으로 착공된다.
- 프로브에게 건설 명령을 줄 때는 지금 맨 앞 칸의 [Build Queue 1](reference.md#cunit-98)~5 자리에 지을 건물 번호를 쓰고, [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 목표 중심, [Order Target Unit](reference.md#cunit-5c)에 `0`, [Main Order State](reference.md#cunit-4e)에 `0`을 쓴 뒤 [Main Order ID](reference.md#cunit-4d)를 `31`로 바꾼다.

```eps
function orderProbeBuild(probe, buildingUid, x, y) {
    const slot = bread(probe + 0xA4);            // Build Queue Slot (맨 앞 칸)
    if (buildingUid >= 228 || slot >= 5) return 0;
    wwrite(probe + 0x98 + slot * 2, buildingUid); // 지을 건물
    wwrite(probe + 0x58, x); wwrite(probe + 0x5A, y);
    dwwrite(probe + 0x5C, 0);                     // 땅 좌표 기준 건설
    bwrite(probe + 0x4E, 0);                      // 접근 단계부터 시작
    bwrite(probe + 0x4D, 31);                     // Build (Probe)
    return 1;
}
```

### 더미 건물 고르기
더미는 지상 건물이면서 비행·애드온·자원이 아니고, 보조 유닛이 없고([Units.dat - Subunit 1](reference.md#eud-6607c0)이 `228`), 트리거로 만들 수 있는([Units.dat - Staredit Availability Flags](reference.md#eud-661518)에 `0x02`) 종류만 쓴다. 특성은 [Units.dat - Advanced Flags](reference.md#eud-664080)로 본다. [Terran Nuclear Silo](reference.md#dat-units-108), [Zerg Nydus Canal](reference.md#dat-units-134), [Protoss Pylon](reference.md#dat-units-156)처럼 다른 것과 이어지는 건물은 뺀다. 만들 자리는 더미의 [Units.dat - Unit Dimensions](reference.md#eud-6617c8) 여백까지 [MapSize](reference.md#game-e4) 안에 들어오는지 먼저 확인한다.

## 주의 사항
- **배치 크기 표는 모든 플레이어가 같이 쓴다.** 그 종류의 모든 건물에 적용되므로 반드시 같은 틱에 원래 값으로 되돌린다. 그래야 안개 속 외형 판정과 배치 미리보기가 오염되지 않는다. 더미는 대상 칸에 서 있는 건물과 다른 전용 종류로 골라야 `RemoveUnitAt`이 기존 건물을 지우지 않는다.
- **보급 건물 더미는 1프레임 동안 보급이 흔들린다.** [Terran Supply Depot](reference.md#dat-units-109)은 회수 전 한 프레임 동안 보급 최대치가 잠깐 오른다. 보급 변동까지 막으려면 보급이 없는 [Terran Engineering Bay](reference.md#dat-units-122)를 쓴다.
- **칠하기는 한 번에 6×8칸까지만 한다.** `CreateUnit`의 배치 검사가 6×8칸(48바이트) 고정 격자에 상한 검사 없이 쓰고, 바로 뒤 애드온용 48칸 너머에 배치 미리보기 종류 번호와 스프라이트 포인터가 있어 `(세로 − 1) × 6 + 가로`가 100을 넘으면 거기까지 덮는다. 더 넓은 구역은 나눠서 칠한다.
- **맵 경계와 크기 부호를 미리 막는다.** 엔진의 칸 비트 쓰기·지우기는 맵 네 변 경계를 보지 않고, 폭·높이를 부호 있는 16비트로 다룬다. 맵 안쪽 좌표와 충돌 상자 여백을 먼저 검사하고, `0x8000` 이상(음수) 크기는 절대 쓰지 않는다.
- **점유 비트는 세는 값이 아니라 비트 하나다.** 겹쳐 지은 건물 중 하나가 부서지면 남은 건물은 멀쩡하지만 공유하던 칸의 점유는 `0`으로 꺼진다.
- **프로브는 목표 중심에서 70픽셀 안에 들어와야 착공한다.** 큰 건물 위에 겹쳐 지을 때는 기존 건물 충돌 외곽에서 70픽셀 안에 닿는 좌표를 목표로 준다.
- **점유 비트는 멀티플레이 동기화 검사에 들어간다.** 모든 클라이언트에서 같은 동기 프레임에 호출하고, 소유자는 P1~P8(`0~7`)만 쓴다.
