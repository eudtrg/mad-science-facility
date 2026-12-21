# 달리는 유닛 뒤에 남는 잔상

## 영상 설명
위쪽에 대조용 질럿 하나가 그냥 달린다. 아래에는 질럿, 울트라리스크, 드라군이 나란히 좌우로 달린다.

- 질럿 뒤에는 파란 잔상, 울트라리스크 뒤에는 초록 실루엣, 드라군 뒤에는 검은 그림자 잔상이 포즈째로 멈춘 채 늘어서고, 꼬리 쪽부터 지워지며 따라온다.
- 화면 글씨의 유닛 수 변화는 계속 `+0`이다. 잔상이 늘어도 유닛은 늘지 않는다.
- 마지막에는 모든 잔상이 1프레임 만에 한꺼번에 사라진다.

## 개념
```
 ① 더미 슬롯 잠그기   ── 트랩·도어 종류 203~210의 배치 크기를 0으로, 무기와 기본 오더는 막아 둔다
        │
        ▼ 찍는 프레임 T
 ② 1프레임 종류 바꾸기 ── 유닛 종류를 더미 슬롯으로, 그 이미지의 그리기 방식을 잔상 색으로
        │                 시야 검사가 0칸이 되어 '방금 안개에 가려진 건물'로 보고 그림을 복제한다
        ▼ T+1
 ③ 원복과 링 버퍼     ── 종류와 그리기 방식을 되돌리고 다음 슬롯으로 넘긴다
                          꼬리 슬롯만 32×32로 열면 그 슬롯 잔상이 1프레임 만에 지워진다
```

### ① 더미 슬롯 잠그기 — 잔상을 담을 종류 8개
→ 개념 카드: [유닛 충돌 상자와 건물 배치 크기](concepts/collision-box.md)
- 트랩·도어 종류 `203`~`210` 여덟 개의 [Units.dat - Building Dimensions](reference.md#eud-662860)을 `0`으로 둔다.
- 이 슬롯들은 원래 [Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Human Init Action](reference.md#eud-662268)·[Units.dat - Idle Order](reference.md#eud-664898)가 [Idle (Trap)](reference.md#dat-orders-167)(`203`, `209`, `210`)이나 [Nothing 2 (Normal)](reference.md#dat-orders-23)(`204`~`208`)이다. 세 칸을 모두 `2`([Guard (Normal)](reference.md#dat-orders-2))로, [Units.dat - Ground Weapon](reference.md#eud-6636b8)을 `130`(무기 없음)으로 막는다.
- 막지 않으면 종류를 바꾼 프레임에 대기 오더로 돌아가면서 높이 0으로 가라앉고, [Attack (Trap)](reference.md#dat-orders-171) 고인돌(없는 애니메이션을 불렀을 때 생기는 바위)이 생기거나 이동이 멈춘다.

### ② 1프레임 종류 바꾸기 — 안개 잔상을 일부러 만든다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)

매 프레임 시야 갱신은 각 유닛의 [Unit Type](reference.md#cunit-64)에 맞는 Building Dimensions의 너비·높이만큼 타일을 돌며 보이는지 계산한다.
- 찍는 프레임 T에 대상 이미지의 [Images.dat - Drawing Function](reference.md#eud-669e28)을 잔상 색(`16` 파랑, `13` 초록, `10` 그림자 등 `0`~`17`)으로 바꾸고, 대상의 Unit Type을 이번 차례 더미 슬롯으로 바꾼다.
- 배치 크기가 0이라 타일 검사가 한 번도 돌지 않고, 스프라이트의 [Visibility Flags](reference.md#csprite-0c) 보이는 비트가 내려간다. 엔진은 이것을 로컬 시야에서 방금 사라진 건물·트랩 계열(`203`~`213`)로 보고 안개 잔상을 만든다.
- 안개 잔상은 유닛을 하나도 쓰지 않고 본체 스프라이트의 이미지를 그림 객체 풀에 복제한다. 복제 순간의 그리기 방식과 본체의 방향·프레임·좌우 반전이 그대로 굳는다. 그래서 달리는 포즈가 다른 색으로 멈춘 채 남는다.

```eps
// 0x669E28: 전역 Images.dat - Drawing Function 표, 이미지마다 1바이트
function stampUnit(u, imgId, shader) {                  // 프레임 T
    bwrite(0x669E28 + imgId, shader);                   // 잔상 색(0~17)
    wwrite(u + 0x64, 203 + (ringSlot & 7));             // Unit Type: 이번 차례 더미 슬롯
}
function restoreUnit(u, origUid, imgId, origShader) {   // 프레임 T+1
    bwrite(0x669E28 + imgId, origShader);               // 그리기 방식은 무조건 되돌린다
    if (isAliveUnit(u) && wread(u + 0x64) == 203 + (ringSlot & 7)) {
        wwrite(u + 0x64, origUid);
    }
}
```

### ③ 원복과 링 버퍼 — 슬롯 8개를 돌려 쓰며 꼬리부터 지운다
- T+1에 그리기 방식을 원래 값으로 되돌리고, 대상이 살아 있고 아직 같은 더미 슬롯일 때만 Unit Type을 원래 종류로 되돌린다. 대상이 T 도중 죽었더라도 그리기 방식은 무조건 되돌린다.
- 안개 잔상은 매 프레임 저장된 슬롯 번호(`203`~`210`)의 현재 Building Dimensions를 다시 본다. 크기가 0인 동안에는 밝은 시야 안에서도 계속 남고, 그 슬롯을 `0x00200020`(32×32 = 타일 1칸)으로 여는 순간 시야 안의 그 슬롯 잔상만 1프레임 만에 회수된다.
- 그래서 8개 슬롯을 차례로 돌려 쓰며 찍을 때마다 가장 오래된 꼬리 슬롯만 잠깐 열면, 6포즈 길이의 잔상 띠가 유지된다. 찍은 뒤에는 모든 슬롯을 다시 0으로 닫는다.
- 8개 슬롯을 모두 열면 시야 안의 잔상 전체가 1프레임 만에 지워진다. 다시 찍을 때는 모든 슬롯을 닫고 시작한다.

```eps
// 0x662860: 전역 Units.dat - Building Dimensions 표, 종류마다 4바이트
function prepareRingSlot(keepCount) {                   // 프레임 T, keepCount 예: 6
    const s = ringSlot & 7;
    const old = (s + 8 - keepCount) & 7;
    dwwrite(0x662860 + (203 + old) * 4, 0x00200020);    // 꼬리 슬롯만 32×32로 연다
    dwwrite(0x662860 + (203 + s) * 4, 0);               // 이번 슬롯은 0으로 잠근다
}
function finishRingStep() {                             // 프레임 T+1 마지막
    for (var k = 203; k <= 210; k++) {
        dwwrite(0x662860 + k * 4, 0);                   // 모든 슬롯을 다시 닫는다
    }
    ringSlot = (ringSlot + 1) & 7;
}
```

### ④ 난수 가드 — Init에 waitrand가 있는 유닛
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

안개 잔상을 만들 때 엔진은 복제 직전 임시 이미지에 원본 주 이미지의 Init 0틱을 돌린다. 이 호출은 동기 난수가 켜진 구간에서 로컬 시야 분기를 거쳐 일어난다. Init 0틱에 `waitrand`가 든 68종(드라군, 마린, 히드라리스크, 하이 템플러, 셔틀 등)은 시야가 열린 플레이어만 동기 난수를 쓰게 된다.
- 이런 유닛은 T 동안만 그 이미지의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 난수 없는 스크립트 `340`(`playfram 0; wait 125`)으로 바꾸고, T+1에 되돌린다.
- 살아 있는 본체는 이미지에 붙어 있는 스크립트 위치를 계속 쓰므로 애니메이션이 끊기지 않는다.
- Init에 난수가 없는 158종(질럿, 울트라리스크, 다크 템플러, 저글링, 벌처 등)은 이 가드 없이 찍어도 된다.

## 주의 사항
- **바꾸는 표는 모든 플레이어가 같이 쓴다.** 슬롯 `203`~`210`의 Building Dimensions·기본 오더 세 칸·Ground Weapon, 이미지의 Drawing Function·Iscript ID는 그 유닛·이미지 종류 전체에 걸린다. 맵에 트랩·도어를 실제로 깔았다면 안 쓰는 슬롯만 링 버퍼에 쓰고, 바꾸는 프레임 T에는 같은 이미지를 쓰는 다른 유닛을 새로 만들지 않는다.
- **Init에 `waitrand`가 있는 유닛은 반드시 난수 가드를 쓴다.** 잔상 복제는 시야가 열린 플레이어에게서만 일어나므로, 가드 없이 바꾸면 시야가 서로 다른 멀티플레이에서 방이 갈린다. 가드를 써도 그림 객체 풀은 시야가 열린 쪽에서만 줄어드므로 링 버퍼로 잔상 수를 묶어 풀 여유를 남긴다.
- **찍는 프레임에 대상 선택이 풀린다.** 보이는 비트가 내려가면서 로컬 선택이 해제된다. `MoveUnit`은 이동 오더를 끊고 시야를 초기화하므로 같이 쓰지 않는다.
- **포탑 보조 유닛은 복제되지 않는다.** 시즈 탱크·골리앗은 본체만 잔상으로 남는다.
