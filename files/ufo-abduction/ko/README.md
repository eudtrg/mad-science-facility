# 지상 유닛을 납치해 나르는 전투기

## 영상 설명
- `[Q]`: 레이스가 가운데 땅의 중립 카이다린 크리스탈 위를 스치며 낚아채 오른쪽 하늘로 나른다. 크리스탈은 땅에서 사라지고 레이스 밑에 매달려 같이 난다.
- `[W]`: 배틀크루저가 적 메딕을 같은 식으로 납치한다.
- `[E]`: 오른쪽 골리앗의 대공 사격에 전투기가 격추되면, 납치된 크리스탈과 메딕이 격추된 바로 그 지점에 살아서 내려온다.

## 개념
```
 ① 일꾼 비트   ── 전투기 종류에 일꾼 특성 0x08을 켜면 파워업을 주워 나르는 운반자가 된다
 ② 납치 오더   ── 대상에 파워업 대기 오더를 걸면 24픽셀 안의 일꾼을 찾아 스스로 들려 간다
        │         대상은 숨겨지고, 전투기 밑에 운반 그림이 매달린다
        ▼ 전투기가 격추되면
 ③ 격추 생환   ── 사망 정리가 나르던 것을 격추 지점에 내려놓고 다시 파워업 대기 오더를 준다
        │         대기 타이머로 숨김이 풀리길 기다린 뒤 보통 오더로 돌린다
 ④ 비상 정리   ── 대상이 먼저 죽으면 엔진이 운반자 칸을 안 비우므로 트리거가 비운다
```

### ① 일꾼 비트 — 전투기를 파워업 운반자로 만든다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md) · [이미지와 iscript](concepts/iscript.md)

운반자 종류의 [Units.dat - Advanced Flags](reference.md#eud-664080)에 일꾼 비트 `0x08`을 켠다. 맵 시작 때 한 번이면 된다.
- 운반 그림 위치를 맞출 때 엔진은 운반자 주 이미지의 특수 오버레이 좌표 표([Images.dat - Special Overlay](reference.md#eud-667b00))를 NULL 검사 없이 읽는다. 원판 일꾼, 자원 건물, 혼자 조작할 수 없는 포탑을 빼면 이 표가 있는 운반자는 15종뿐이다.
- 공중 9종: 레이스(`8`, `21`), 사이언스 베슬(`9`, `22`), 배틀크루저(`12`, `27`, `28`, `29`, `102`). 지상 6종: 골리앗(`3`, `17`), 시즈 탱크(`5`, `23`, `25`, `30`). 그 밖의 유닛에 일꾼 비트를 켜고 줍게 하면 게임이 바로 꺼진다.

납치되는 쪽의 운반 그림은 그 종류 번호 `+ 177`번 이미지다(`128`은 `958`, `129`는 `959`). 이 이미지의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 두면 운반자의 이동·공격 애니메이션이 그림에 번지지 않는다.

일꾼은 대기 중 맞으면 도망친다. 막으려면 [Orders.dat - Can Flee When Attacked](reference.md#eud-664c80)에서 [Guard (Normal)](reference.md#dat-orders-2)·[Guard (Player)](reference.md#dat-orders-3) 두 오더의 값을 `0`으로 둔다.

### ② 납치 오더 — 대상이 스스로 들려 간다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

[Idle (Power-Up)](reference.md#dat-orders-97)은 대상의 [Order Queue Timer](reference.md#cunit-85)가 `0`일 때, 사각 반경 24픽셀 안에서 다음 조건을 갖춘 일꾼([Units.dat - Advanced Flags](reference.md#eud-664080)의 `0x08`)을 소유자 가리지 않고 찾는다(깃발 `215`는 빼고).
- 완성 상태, 잠복 아님, 환상 아님, 운반 칸([Vulture - Spider Mines](reference.md#cunit-c0) 자리)이 비어 있음.
- 찾으면 대상을 숨김 목록으로 옮기고 [Nothing 2 (Normal)](reference.md#dat-orders-23)을 준다. 운반자의 운반 칸에 대상을, 대상의 [Silo - Ready](reference.md#cunit-d4) 자리에 운반자를 적고, 운반자 [Resource Type](reference.md#cunit-e0)에 `0x04`를 켠 뒤 운반자 스프라이트에 운반 그림을 붙인다.

트리거는 전투기가 대상 22픽셀 안(엔진의 24픽셀보다 안쪽 여유)에 들어오면 오더를 건다. 그 전에 착지할 수 없는 곳(절벽·물 위)에서 격추될 때 내려놓을 지상 좌표를 대상의 [Resource - Resource Count](reference.md#cunit-d0) 자리에 쓴다. 이 칸은 파워업 종류일 때만 쓸 수 있으므로, 파워업이 아닌 대상은 같은 트리거 안에서 종류를 카이다린 크리스탈(`219`)로 잠깐 바꿨다가 되돌린다.

```eps
function triggerAbduction(carrier, vic, retX, retY) {
    if (isInAbductRange(carrier, vic) == 0) return 0;      // 22픽셀 안인지
    const orig = wread(vic + 0x64);
    const isPwr = dwread(0x664080 + orig * 4) & 0x800;     // 원래 파워업인지
    if (isPwr == 0) wwrite(vic + 0x64, 219);               // Unit Type: 잠깐 크리스탈로
    dwwrite(vic + 0xD0, (retX & 0xFFFF) | ((retY & 0xFFFF) << 16)); // 내려놓을 좌표
    if (isPwr == 0) wwrite(vic + 0x64, orig);              // 되돌리기
    bwrite(vic + 0x4E, 0);                                 // Main Order State
    bwrite(vic + 0x85, 0);                                 // Order Queue Timer: 바로 찾기
    bwrite(vic + 0x4D, 97);                                // Main Order ID: Idle (Power-Up)
    return 1;
}
```

### ③ 격추 생환 — 떨어진 자리에 살아서 내려온다
→ 개념 카드: [현재 오더](concepts/current-order.md)

운반자가 격추되거나 `RemoveUnit`으로 지워지면, 사망 정리가 운반 칸의 대상을 격추 지점(착지할 수 없는 지형이면 미리 적어 둔 좌표)으로 옮기고 다시 [Idle (Power-Up)](reference.md#dat-orders-97)을 준 뒤 운반자의 [Resource Type](reference.md#cunit-e0)과 운반 칸을 비운다.
- 나르는 동안에는 매 프레임 대상의 [Order Queue Timer](reference.md#cunit-85)를 `8`로 써 둔다.
- 오더가 바뀐 직후 이 타이머는 `0`으로 초기화된다. 감시 트리거는 `0`을 보면 `8`로 다시 채워 다음 납치를 늦춘다. 내려오는 순간에는 이 타이머가 듣지 않아, 사방 24픽셀 안에 다른 운반자의 충돌 상자가 걸쳐 있으면 바로 다시 실린다.
- 숨김 유닛 처리에서 오더가 숨김을 푸는 동안 `8`은 줄지 않다가, 보이는 목록에 들어간 첫 프레임에 `7`이 된다. 이 값을 보고 생환이 끝났다고 판단한다.
- 그 뒤 [Order Target X](reference.md#cunit-58)·[Y](reference.md#cunit-5a)를 현재 위치로, [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 쓰고 [Guard (Player)](reference.md#dat-orders-3)이나 [Hold Position (Normal)](reference.md#dat-orders-107)을 걸어 보통 유닛으로 돌린다.

### ④ 비상 정리 — 대상이 먼저 죽었을 때
파워업이 아닌 대상이 나르는 중에 먼저 죽거나 지워지면, 엔진은 운반자의 운반 칸을 비우지 않는다. 그 뒤 운반자가 죽으면 죽은 유닛을 읽어 게임이 꺼진다.
- 매 프레임 운반 칸의 대상이 살아 있는지 보고, 죽었으면 운반자 쪽을 직접 비운다.
- EUD에서 [Resource Type](reference.md#cunit-e0)을 쓰면 바로 뒤 [Visibility Status](reference.md#cunit-e4)까지 덮어쓴다. 그래서 시야 칸을 먼저 백업하고, 운반 표시를 지우고, 시야 칸을 되돌린 뒤 운반 칸을 비운다.
- 대상 쪽에서 운반자를 읽을 때([Silo - Ready](reference.md#cunit-d4) 자리)도 파워업이 아니면 종류를 잠깐 `219`로 바꿔 읽는다.

```eps
function abortAbduction(carrier) {
    const vis = dwread(carrier + 0xE4); // Visibility Status 백업
    dwwrite(carrier + 0xE0, 0);         // Resource Type: 운반 표시 지우기
    dwwrite(carrier + 0xE4, vis);       // 덮인 시야 칸 되돌리기
    dwwrite(carrier + 0xC0, 0);         // 운반 칸 비우기
}
```

## 주의 사항
- **바꾸는 세 표는 모든 플레이어가 같이 쓴다.** 일꾼 비트를 켠 전투기는 모든 플레이어 쪽에서 맞으면 도망치고, 주변 아군이 맞아도 응사하지 않으며, AI 일꾼 집계에 들어간다. 레이스와 배틀크루저는 [Units.dat - Right-click Action](reference.md#eud-662098)이 `1`이라 자원을 우클릭해도 캐지는 않는다. [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)는 이미지마다 공유되므로 원판 건물이 쓰는 이미지와 겹치는 대상은 피하고, 도망 억제는 SCV·드론·프로브를 포함한 모든 플레이어 일꾼에 같이 걸린다.
- **운반자는 특수 오버레이가 있는 15종만 쓴다.** 드랍십(`11`)이나 셔틀(`69`)처럼 그 표가 없는 유닛은 줍는 순간 게임이 꺼지므로 걸러야 한다.
- **납치 대상도 거른다.** 죽을 때 공용 칸을 다른 뜻으로 읽는 종류(고스트 계열 `1`, `16`, `99`, `100`, `104`, 핵 사일로 `108`, 해처리 계열 `131`~`133`, 나이더스 커널 `134`, 파일런 `156`), 건물(`0x01`), 공중(`0x04`), 일꾼(`0x08`), 보조 유닛(`0x10`), 자원(`0x2000`), 수송선([Units.dat - Transport Space Provided](reference.md#eud-660988) > 0), 잠복 중([Status Flags](reference.md#cunit-dc)의 `0x10`)은 빼야 한다. 파워업이 아닌 대상의 운반 그림은 격추 때 미리 지워지지 않고 `Death` 애니메이션을 직접 받으므로, 그 자리가 없는 에그(`36`), 저글링(`37`), 히드라리스크(`38`), 헌터 킬러(`53`)도 뺀다.
- **비상 정리는 매 프레임 돌린다.** 한 번의 `RemoveUnitAt`에 운반자와 대상이 같이 걸리지 않게 조건을 나눈다.
- **표는 나르는 중이 아닐 때 되돌린다.** 감시 트리거는 일꾼 비트로 운반자를 알아보므로, 그 종류의 운반자가 납치 비행 중일 때 비트를 되돌리면 운반 칸을 지키지 못한다. 세 표 모두 나르는 운반자가 없을 때 원래 값으로 돌린다.
