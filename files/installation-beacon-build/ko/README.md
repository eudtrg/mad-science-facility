# 실내 복도에 짓는 비콘 포탑

## 영상 설명
인스톨레이션 실내 복도에 프로브 두 기가 있다. 왼쪽은 전력 요구를 없앤 원판 포톤 캐논을, 오른쪽은 비콘 칸으로 만든 캐논을 짓는다. 화면 글씨는 양쪽 캐논 수와 처치 수다.

- `[J]`를 누르면 왼쪽 원판 캐논은 매번 막히고, 오른쪽 비콘 캐논은 워프인을 거쳐 완공되며 미네랄이 150씩 빠진다.
- `[K]`로 저글링 무리를 보내면 완공된 비콘 캐논이 알아서 쏴서 잡는다.

## 개념
```
 ① 실내 바닥 비트   ── 인스톨레이션 실내 바닥 타일에만 건설 예외 비트가 실려 있다
        │
        ▼ 건물 배치 검사
 ② 비콘 예외       ── 짓는 종류가 비콘(194~199)이고 그 비트가 켜진 타일이면 지형 오류를 건너뛴다
        │               점유·유닛 겹침·자원·전력 검사는 그대로 한다
        ▼
 ③ 비콘을 건물로   ── 비콘 196에 포톤 캐논 외형·무기·비용·요구 조건을 싣는다
        │
        ▼
 ④ 프로브 건설 오더 ── 지을 종류와 좌표를 넣고 프로브에 건설 오더를 건다
```

### ① 실내 바닥 비트 — 인스톨레이션에만 있는 표시
맵을 불러올 때 엔진은 타일셋 CV5([CV5 Pointer](reference.md#eud-6d5ec8)) 그룹 플래그의 비트 15(`0x8000`)를 [Tile Flags Pointer](reference.md#eud-6d1260)가 가리키는 런타임 타일 플래그의 최상위 비트(`0x80000000`)로 옮겨 적는다.
- 원판 8개 타일셋을 모두 보면 이 비트는 인스톨레이션([Tileset](reference.md#game-ec) 값 `2`)의 실내 바닥 153개 그룹에만 있고, 나머지 7개 타일셋에는 하나도 없다.
- 이 비트는 맵을 불러올 때 타일셋에서 옮겨 오는 값이다. 게임 중에 아무 타일에나 칠해서 건설 예외를 새로 만들 수는 없다.

### ② 비콘 예외 — 지형 오류만 건너뛴다
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)

배치 고스트 화면, 배치 명령 패킷, 일꾼 건설 오더([Build (SCV)](reference.md#dat-orders-30), [Build (Probe)](reference.md#dat-orders-31), 드론의 [Drone Mutate](reference.md#dat-orders-26)), 테란 건물 착륙([Land (Building)](reference.md#dat-orders-71))은 모두 같은 타일 배치 검사를 부른다.
- 이 검사는 건설 불가(`Unbuildable`, `0x00800000`)·절벽·크립 오류가 날 자리에서, 짓는 종류가 비콘 6종([Zerg Beacon](reference.md#dat-units-194)~[Protoss Flag Beacon](reference.md#dat-units-199), `194`~`199`)이고 그 타일의 최상위 비트가 켜져 있으면 지형 오류를 건너뛰고 배치를 허용한다.
- 뒤에 이어지는 검사는 그대로다. 이미 놓인 건물의 타일 점유(`Occupied`, `0x08000000`), 유닛 겹침, 자원, 전력 요구(`RequiresPsi`)는 정상으로 본다.
- 예외는 종류 번호로 걸린다. 그래서 원판 [Protoss Photon Cannon](reference.md#dat-units-162)은 전력 요구를 지워도 같은 바닥에서 계속 막힌다.

### ③ 비콘을 건물로 — 비콘 196에 포톤 캐논을 싣는다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)

원판 [Protoss Beacon](reference.md#dat-units-196)은 그대로 지으면 세 군데서 걸린다. 요구 조건 표에 항목이 없어 첫 검사에서 거부되고, 기본 가스 비용이 `100`이며, 원판 iscript에 워프인 애니메이션이 없어 워프인할 때 고인돌이 생긴다. 아래 값을 `onPluginStart()`에서 한 번 쓴다.
- 외형: [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)를 `60`(포톤 캐논 flingy)으로 둔다. 워프인·공격·죽음 애니메이션이 다 있어 고인돌이 안 생긴다.
- 특성: [Units.dat - Advanced Flags](reference.md#eud-664080)를 `0x54008001`(건물·디텍터·자동 공격·기계, 전력 요구 없음)로, [Units.dat - Size Class](reference.md#eud-662180)를 `3`(대형)으로 둔다. 원판 크기 `0`(무관)이면 무엇에 맞아도 0.5씩만 깎인다.
- 크기와 비용: [Units.dat - Building Dimensions](reference.md#eud-662860) 폭 `64`·높이 `64`(64×64픽셀, 2×2타일), [Units.dat - Mineral Cost](reference.md#eud-663888) `150`, [Units.dat - Gas Cost](reference.md#eud-65fd00) `0`.
- 전투: [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0)에 포톤 캐논 무기 `80`·`81`, 태어날 때와 대기 오더는 [Guard (Building)](reference.md#dat-orders-18), [Units.dat - Attack Unit Order](reference.md#eud-663320)는 [Attack (Building)](reference.md#dat-orders-19)으로 둔다.
- 가용성: [Player Units available](reference.md#game-18c)는 전역 표 안에 플레이어마다 228칸씩 이어진 고정 항목이다. 표 시작 `0x57F27C`에서 `플레이어×228 + 196` 떨어진 칸에 `1`을 쓴다. P1이면 `0x57F340`이다.
- 요구 조건: [Unit Reqs data](reference.md#eud-514178)의 534번 칸을 `196`으로, 537번 칸을 `0xFFFF`로 바꾸고 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)을 `535`로 직접 잇는다. 원래 `[171, 0xFF02, 64, 0x009B, 0xFFFF]`이던 항목이 `[196, 0xFF02, 64, 0xFFFF]`가 되어 프로브가 선행 건물 없이 지을 수 있다.

### ④ 프로브 건설 오더 — 트리거로 일꾼에게 짓게 한다
→ 개념 카드: [현재 오더](concepts/current-order.md)

프로브의 [Build Queue Slot](reference.md#cunit-a4)이 가리키는 [Build Queue 1](reference.md#cunit-98) 칸에 지을 종류를 넣고, [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 32픽셀 타일 경계로 맞춘 좌표를 쓴 뒤 [Main Order ID](reference.md#cunit-4d)를 `31`([Build (Probe)](reference.md#dat-orders-31))로 바꾼다. 프로브는 그 자리로 걸어가 정상 차감과 워프인을 거쳐 건물을 세운다.

```eps
function orderProbeBuild(probe, uid, x, y) {
    const slot = bread(probe + 0xA4);          // Build Queue Slot
    if (slot >= 5) return 0;
    wwrite(probe + 0x98 + slot * 2, uid);      // 지을 종류
    wwrite(probe + 0x58, x & 0xFFE0);          // Order Target X (32픽셀 정렬)
    wwrite(probe + 0x5A, y & 0xFFE0);          // Order Target Y
    dwwrite(probe + 0x5C, 0);                  // Order Target Unit
    bwrite(probe + 0x4E, 0);                   // Main Order State
    bwrite(probe + 0x4D, 31);                  // Build (Probe)
    return 1;
}
```

## 주의 사항
- **인스톨레이션 실내 바닥에서만 된다.** 야외 7개 타일셋에는 이 비트가 하나도 없어 물·절벽·우주 공허 위 건설은 이 방법으로 풀 수 없다. 인스톨레이션 안에서도 벽·피트·경사로·두다드 447개 그룹은 비트가 없어 계속 막힌다.
- **바꾸는 자료는 맵 전체가 같이 쓴다.** 비콘 196의 Units.dat 값과 요구 조건 표 534번 칸은 모든 플레이어에게 똑같이 바뀐다. 534번 칸은 원판 171번 건물([Protoss Robotics Support Bay](reference.md#dat-units-171))의 항목 자리이므로, 그 건물이 필요한 맵이면 다른 자리를 쓴다. 첫 요구 조건 조회 전에 쓰도록 `onPluginStart()`에서 패치한다.
- **비콘이라서 따라오는 특성이 있다.** `194`~`199`는 태어나자마자 엔진이 [Status Flags](reference.md#cunit-dc) 비트 21(충돌 없음)을 켠다. 길을 막는 벽으로 쓰려면 완공 뒤 이 비트를 끈다. 이 건물을 우클릭하면 공격 대신 이동이 되고 어택땅으로는 정상 공격한다. 컴퓨터 AI는 다음에 칠 지역을 고를 때만 이 건물을 빼고, 가까이 온 AI 유닛은 이 건물도 쏜다.
- **점유 검사는 남아 있다.** 이미 놓인 건물 위에 겹쳐 지을 수는 없다.
- **크기 상한을 지킨다.** 배치 크기는 6×8타일 이하, [Units.dat - Sight Range](reference.md#eud-663238)는 `11` 이하로 둔다.
