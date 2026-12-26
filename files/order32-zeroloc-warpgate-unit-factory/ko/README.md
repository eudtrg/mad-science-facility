# 셔틀 곁 프로토스 유닛 워프인

## 영상 설명
- `[J]`: 셔틀 바로 옆에 질럿 2기와 드라군 1기가 파란 홀로그램과 흰 섬광을 거쳐 워프되고, 곧바로 적과 싸워 이긴다.
- `[K]`: 라자갈, 커세어, 캐리어가 차례로 워프된다. 커세어는 섬광 동안만 스카웃 모양이었다가 완성 뒤 제 모습으로 돌아온다.
- `[L]`: 워프 중인 드라군을 혼자 골라 `ESC`로 취소하면 125광물·50가스가 그대로 돌아온다. 워프 중에 공격받아 부서져도 문제가 없고, 움직이는 셔틀 곁에서도 워프된다.

## 개념
```
 T   ① 시전자에 건물 착공 오더 ── 셔틀에 오더 32를 걸면 자원·보급을 빼고 유닛을 만든다
          │                        새 유닛은 숨은 목록에 들어가고 주소가 시전자 칸에 남는다
          ▼
 T+1 ② 시전자 회수              ── 셔틀을 바로 기본 오더로 돌린다
     ③ 보이는 목록으로 올리기    ── 새 유닛에 오더 29 상태 3을 걸면 보이는 목록으로 옮겨진다
          │
          ▼
 T+2 ④ 워프 연출과 완공         ── 오더 48 상태 1로 홀로그램 20프레임 → 섬광 48프레임 → 완성
```

### ① 시전자에 건물 착공 오더 — 셔틀이 프로브처럼 유닛을 짓는다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [생산 대기열](concepts/build-queue.md)

시전자에게 [Create Building (Probe)](reference.md#dat-orders-32)를 걸면 그 자리에서 [Build (Probe)](reference.md#dat-orders-31)의 상태 2를 바로 실행한다. 이 단계가 플레이어의 [Player Minerals](reference.md#game-00)·[Player Gas](reference.md#game-30)·프로토스 보급([Protoss Psi Available](reference.md#game-3174)·[Protoss Psi Used](reference.md#game-31a4)·[Protoss Psi Max](reference.md#game-31d4))을 확인하고 빼낸 뒤, [Build Queue 1](reference.md#cunit-98)에 적힌 종류의 유닛을 만들어 그 주소를 시전자의 [Order Target Unit](reference.md#cunit-5c)에 남긴다.
- 지을 종류는 [Build Queue 1](reference.md#cunit-98)에, 위치는 [Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a)에 쓰고 [Build Queue Slot](reference.md#cunit-a4)은 `0`으로 둔다.
- 시전자가 움직이는 중이면 상태 2에 머물며 멈출 때까지 기다렸다가 짓는다. 같은 프레임에 바로 짓도록 [Target Pos X](reference.md#cunit-10)·[Next Movement Waypoint X](reference.md#cunit-18)·[Next Target Waypoint X](reference.md#cunit-1c)를 현재 위치로 맞추고 [Movement Flags](reference.md#cunit-20)를 `0xF9`로 마스킹해 이동 중 비트를 지운다.
- [Order Queue Timer](reference.md#cunit-85)를 `0`으로 두면 다음 오더로 넘어가는 지연이 생기지 않는다. [Order Target Unit](reference.md#cunit-5c)은 미리 `0`으로 비워 두면, 다음 프레임에 여전히 0일 때 생성 실패로 알아챌 수 있다.
- 배치 상자가 32픽셀보다 작은 6종(프로브 `64`, 질럿 `65`, 하이 템플러 `67`, 페닉스 질럿 `77`, 태사다르 `79`, 알다리스 `87`)은 타일 검사 반복이 한 번도 돌지 않아 지상 유닛이 선 자리에서도 통과한다. 나머지 15종은 건설 가능하고 탐사가 끝났으며 지상 유닛이 없는 1×1 타일이 필요하다(캐리어 `72`·간트리서 `82`는 2×2).

```eps
// T 틱: 시전자(caster)에 착공 오더를 건다
wwrite(caster + 0x98, uid);   // Build Queue 1: 소환할 유닛 종류
bwrite(caster + 0xA4, 0);     // Build Queue Slot
wwrite(caster + 0x58, tx);    // Order Target X
wwrite(caster + 0x5A, ty);    // Order Target Y
dwwrite(caster + 0x5C, 0);    // Order Target Unit: 실패 감지용으로 비움
bwrite(caster + 0x85, 0);     // Order Queue Timer
bwrite(caster + 0x4D, 32);    // Main Order ID: Create Building (Probe)
```

### ② 시전자 회수 — 다음 프레임에 바로 돌려놓는다
`T+1`에 시전자의 [Order Target Unit](reference.md#cunit-5c)에서 새 유닛 주소를 읽는다. 목록을 뒤질 필요가 없다. 읽은 뒤에는 그 칸을 비우고 시전자의 [Main Order ID](reference.md#cunit-4d)를 그 종류의 [Units.dat - Human Init Action](reference.md#eud-662268)(0이면 Guard `2`)으로 돌려놓는다.
- 그대로 두면 시전자가 [Build (Probe)](reference.md#dat-orders-31) 상태 3에서 애니메이션 12를 요청한다. 이 동작이 없는 시전자에서는 바위 모양 고인돌이 생길 수 있다.

### ③ 보이는 목록으로 올리기 — 숨은 유닛을 꺼낸다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

착공 오더가 만든 유닛은 건물이 아니어서 숨은 유닛 목록에 꿰인다. 숨은 목록에 있는 동안은 워프 오더가 돌지 않는다.
- `T+1`에 새 유닛에 [Infest (Queen)](reference.md#dat-orders-29) 상태 `3`을 걸고 [Remaining Build Time](reference.md#cunit-ac)을 `0`으로 쓴다. 숨은 유닛 처리가 목표 주소를 따라가지 않고 이 유닛을 보이는 목록으로 옮긴 뒤 기본 대기 오더로 바꾼다.
- 막힌 지형에서는 이 승격이 실패하고 오더 29가 그대로 남는다. 다음 단계에 들어가기 전에 [Main Order ID](reference.md#cunit-4d)가 29가 아닌지 꼭 본다.

### ④ 워프 연출과 완공 — 엔진이 알아서 마무리한다
승격이 확인되면 `T+2`에 [Building Is Constructed (Protoss)](reference.md#dat-orders-48) 상태 `1`을 걸고 [Order Signal](reference.md#cunit-4f)에 `1` 비트를 더하고 [Remaining Build Time](reference.md#cunit-ac)을 `1`로 쓴다. 엔진이 20프레임 파란 홀로그램과 원판 워프 애니메이션의 48프레임 흰 섬광을 이어서 재생하고 유닛을 완성한다.
- 상태 1·2는 건설 시간을 줄이는 단계를 건너뛰므로 `1`이 완성 순간까지 남는다. 그래서 완성 처리가 체력과 실드를 100%로 채운다.
- 워프 중인 유닛은 취소 버튼 세트를 가진다. 혼자 골라 `ESC`로 취소하면 건물이 아닌 유닛의 환불 처리를 거쳐 자원을 전부 돌려받고 깔끔하게 사라진다. 워프 중에 공격받아 부서지는 것도 원판 규칙대로다.

```eps
// T+2: 승격이 끝난 유닛(v)에 워프 연출을 건다
if (bread(v + 0x4D) != 29) {            // 오더 29가 남아 있으면 승격 실패
    bwrite(v + 0x4D, 48);               // Building Is Constructed (Protoss)
    bwrite(v + 0x4E, 1);                // 상태 1: 홀로그램 단계
    bwrite(v + 0x4F, bread(v + 0x4F) | 1); // Order Signal: 바로 시작
    wwrite(v + 0xAC, 1);                // 완성 때 체력·실드 100%
}
```

## 주의 사항
- **광물·가스와 프로토스 보급이 미리 있어야 한다.** 착공 단계가 시전자 소유자의 자원과 보급을 확인하고 뺀다. 보급이 드는 11종은 파일런이나 넥서스로 보급을 확보해 둬야 생성된다. 전역 데이터는 하나도 바꾸지 않으므로 다른 플레이어나 유닛에 미치는 부작용은 없다.
- **쓸 수 있는 종류는 21종뿐이다.** `60, 64, 65, 66, 67, 69, 70, 71, 72, 77, 78, 79, 80, 81, 82, 83, 84, 86, 87, 88, 98`만 허용한다. `61, 63, 68, 73, 75, 76, 85`와 어시밀레이터 `157`은 처음부터 거부한다.
- **시전자는 반드시 다음 프레임에 회수한다.** 회수하지 않으면 애니메이션 12를 요청해 그 동작이 없는 시전자에서 고인돌이 생길 수 있다.
- **목표 좌표는 시전자에서 68픽셀 안으로 잡는다.** 엔진 한계는 70픽셀이지만 함수는 2픽셀 여유를 두고 68픽셀을 기준으로 삼는다. 넘으면 `clampMode`가 0일 때 거부하고, 그 밖에는 좌표를 반경 안으로 당긴다.
- **시전자는 공중 유닛(셔틀 `69`)이나 건물(파일런 `156`)을 권한다.** 지상 시전자는 지상 영역 검사와 지상 점유 충돌에 걸리기 쉽다.
