# 유충을 낳으며 걷는 모체

## 영상 설명
영상은 흐름을 위해 크립 확산, 두 번째 이후 유충의 산란 대기, 알 부화 시간을 줄였다.

- `[J]`: 해처리 없는 강 양쪽 크립에서 뮤탈리스크와 울트라리스크가 유충을 낳는다. 뮤탈리스크가 강 건너로 256픽셀 넘게 빠르게 옮겨 가자 유충이 넷 이상으로 늘고, 유충들이 강물 위를 건너 끝까지 따라간다.
- `[K]`: 저그 보급이 없는 테란 플레이어의 배틀크루저, 아콘, 아카데미가 유충을 낳는다. 저글링 변태는 처음엔 취소되지만, 오버로드부터 변태해 저그 보급을 연 뒤에는 저글링도 나온다.
- `[L]`: 크립 밖에 멈춘 모체 아래의 유충은 살아 있다. 크립 밖 모체와 크립 위 모체를 동시에 격추하면 크립 밖 유충은 바로 죽고 크립 위 유충은 주인 없이 살아남는다.

## 개념
```
 ① 보조 오더 78 한 바이트 ── Secondary Order ID ← 78. 종류도 건물 여부도 보지 않는다
        │ 9프레임마다
        ▼
    모체 둘레 256px 상자 안에 연결된 유충이 3기 미만? ── 타이머를 줄여 0이면 크립 가장자리에 유충 생성
        │ 모체가 256px 넘게 달아나면 옛 유충이 상자 밖으로 → 4기 이상도 낳는다
        │
 ② 부착 전 0틱 해처리 바꾸기 ── 종류별 공용 칸을 해처리일 때만 쓸 수 있어 잠깐 바꿔 0으로 초기화
 ③ 따라오는 유충            ── 충돌 없는 직선 이동으로 물도 건너고, 모체가 살아 있으면 크립 밖에서도 산다
 ④ 저그가 아닌 플레이어     ── 보급이 안 드는 오버로드부터 변태해 저그 보급을 연다
```

### ① 보조 오더 78 — 종류를 보지 않는 유충 산란
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Secondary Order ID](reference.md#cunit-a6)가 [Is Spawning Larva](reference.md#dat-orders-78)이면, 이 처리는 유닛 종류나 건물 비트를 보지 않는다. [Order Queue Timer](reference.md#cunit-85)가 0이 되는 9프레임마다 돌고, 중립 P12만 뺀다.
- 모체 중심에서 사방 256픽셀 상자 안에 [Connected Unit](reference.md#cunit-80)이 모체인 유충이 3기 미만이면 [Building - Larva Spawn Timer](reference.md#cunit-ca)를 줄이고, 0이 되면 크립 가장자리에 모체의 [Player ID](reference.md#cunit-4c) 소유 유충을 만든다.
- 유충이 모체를 쫓는 속도는 프레임당 2픽셀(초당 약 48픽셀)이다. 이보다 빠른 모체가 256픽셀 넘게 옮겨 가면 옛 유충이 상자 밖으로 빠지므로, 모체 하나가 해처리의 3기 제한을 넘어 넷 이상을 거느린다.
- 한 번 쓰면 지속 트리거 없이 엔진이 계속 낳는다. 멈추려면 [Secondary Order ID](reference.md#cunit-a6)에 [Nothing 2 (Normal)](reference.md#dat-orders-23)인 `23`을 쓴다.

### ② 부착 전 0틱 해처리 바꾸기 — 공용 칸을 안전하게 비운다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

산란 대기 [Building - Larva Spawn Timer](reference.md#cunit-ca)와 네 방향 산란 가중치([Resource - Resource Count](reference.md#cunit-d0)·[Silo - Ready](reference.md#cunit-d4) 자리)는 종류마다 뜻이 다른 공용 칸이다. 일반 유닛에 그냥 쓰면 종류 검사에 걸려 쓰기가 조용히 무시된다.
- 부착 직전 같은 틱 안에서만 [Unit Type](reference.md#cunit-64)을 해처리(`131`)로 바꾸고, 세 칸을 0으로 맞춘 뒤 바로 원래 종류로 되돌린다. 비건물과 생산하지 않는 건물도 첫 유충을 곧바로 낳는다.

```eps
function attachBroodMother(u) {
    if (canAttachBroodMother(u) == 0) return 0;  // 일꾼·격납고·생산 건물 등 차단
    const origUid = wread(u + 0x64);
    wwrite(u + 0x64, 131);       // Unit Type: 잠깐 해처리
    bwrite(u + 0xCA, 0);         // 산란 대기
    dwwrite(u + 0xD0, 0);        // 왼쪽·위 가중치
    dwwrite(u + 0xD4, 0);        // 오른쪽·아래 가중치
    wwrite(u + 0x64, origUid);   // 같은 틱에 원래 종류로
    bwrite(u + 0xA6, 78);        // Secondary Order ID: Is Spawning Larva
    return 1;
}
```

### ③ 따라오는 유충 — 물을 건너고 크립 밖에서도 산다
유충(`35`)은 충돌 없음 플래그와 스크립트 직선 이동을 쓴다. 지형 보행 검사와 지상 길찾기를 건너뛰므로 강물 위도 곧장 건넌다.
- 유충의 기본 오더 [Idle (Larva)](reference.md#dat-orders-77)는 모체와 10픽셀 넘게 떨어지면 [Target Unit](reference.md#cunit-14)에 모체를 적고 쫓아간다.
- 크립 밖 자살 검사는 [Connected Unit](reference.md#cunit-80)이 0이거나 [Target Unit](reference.md#cunit-14)이 [Connected Unit](reference.md#cunit-80)과 다를 때만 돈다. 충돌 없는 이동은 크립 밖에 멈춘 모체에 닿아도 [Target Unit](reference.md#cunit-14)을 비우지 않으므로, 모체가 살아 있는 한 크립 밖에 멈춰 있어도 산다.
- 모체가 격추되면 엔진이 두 칸을 0으로 정리한다. 그 순간 다음 9프레임 틱에 크립 밖 유충만 죽고, 크립 위 유충은 살아남는다.

### ④ 저그가 아닌 플레이어 — 오버로드부터 변태한다
변태 오더 [Unit Morph](reference.md#dat-orders-42)는 소유자의 저그 보급([Zerg Control Available](reference.md#game-3054)·[Zerg Control Used](reference.md#game-3084))을 확인하므로, 저그 보급이 0인 테란·프로토스는 저글링 변태가 취소된다.
- [Units.dat - Supply Used](reference.md#eud-663ce8)가 0인 오버로드(`42`)는 이 검사를 건너뛰고 바로 알이 되며, 부화하면 저그 보급 8을 준다. 그 뒤로는 다른 저그 유닛 변태가 모두 열린다.
- 유충에 [Build Queue 1](reference.md#cunit-98)로 목표(오버로드 `42`, 저글링 `37`)를 적고 [Main Order ID](reference.md#cunit-4d)에 `42`를 써서 변태시킨다.

## 주의 사항
- **일꾼과 격납고 유닛은 절대 모체로 쓰지 않는다.** SCV(`7`)·드론(`41`)·프로브(`64`)는 산란 대기와 같은 자리를 살아 있는 자원 포인터로 쓰고, 인터셉터·스캐럽은 같은 격납고의 앞 유닛 포인터로 쓴다. 보조 오더 78이 산란 대기를 1씩 줄이면 포인터가 깨져 튕긴다. 캐리어·리버 본체도 막는다.
- **생산 건물과 특수 건물도 막는다.** 배럭·게이트웨이 같은 생산 건물 12종은 [Train (Normal)](reference.md#dat-orders-38) 보조 오더와 랠리 처리가 부딪친다. 사일로·나이더스·파일런·자원·파워업은 공용 칸에 포인터나 원점 좌표를 담고 있다.
- **저그가 아닌 건물은 크기가 맞아야 유충을 낳는다.** 이런 건물은 크립 밖에 놓이므로, 산란 위치 검사(충돌 경계에서 10픽셀과 32픽셀 바깥)가 옆 크립 타일에 닿으려면 충돌 반경에 10픽셀을 더한 값이 건물 타일 반경보다 커야 한다. 아카데미(`112`)는 네 면 모두 넘어서 크립 가장자리에서 안정적으로 낳고, 벙커(`125`)는 북쪽 한 면만 넘는다.
- **은폐·잠복·탑승·행동 불가·중립 유닛은 거른다.** 은폐에 들어가면 엔진이 보조 오더를 [Cloak](reference.md#dat-orders-109)으로 덮어쓰고, 중립 P12는 산란 처리 첫머리에서 바로 돌아간다. [Status Flags](reference.md#cunit-dc)와 [Lockdown Timer](reference.md#cunit-117)·[Stasis Timer](reference.md#cunit-119)·[Maelstrom Timer](reference.md#cunit-124)로 걸러 낸다.
- **크립 경계 10픽셀 안에 모체를 걸쳐 두지 않는다.** 유충의 무작위 배회가 이동 대상을 지워 크립 밖 유충이 죽을 수 있다. 전역 데이터는 하나도 쓰지 않는다.
