# 날면서 유닛을 뽑는 캐리어

## 영상 설명
왼쪽은 육지 투하 지점, 오른쪽은 깊은 바다다. 캐리어 명령 카드 6~8번은 생산, 9번은 취소 버튼이다.

- `[J]`: 인터셉터 8기로 교전하며 나는 캐리어가 질럿, 포탑 달린 시즈 탱크, 배틀크루저를 차례로 뽑는다. 상태창에 원판 다섯 칸 아이콘과 진행 막대가 뜨고, 다 된 유닛은 캐리어가 지나온 자리에 내려앉는다. 배틀크루저는 바다 위에서도 나온다.
- `[K]`: 생산 중 취소하면 광물·가스가 다 돌아온다. 바다 위에서 시작한 지상 유닛은 캐리어가 육지로 날아와도 완성 때 자동으로 전액 환불된다.
- `[L]`: 시즈 탱크를 절반쯤 만들던 캐리어가 격추되자 숨어 있던 탱크와 포탑이 남김없이 정리된다.

## 개념
```
 ① 명령 카드      ── 캐리어 카드에 원판 생산·취소 버튼을 단다
        │ 버튼 클릭 = 표준 동기 생산 패킷
        ▼
 ② 요구 조건      ── 쓰지 않는 줄을 "현재 유닛이 캐리어"로 덮고 뽑을 유닛을 그 줄에 잇는다
        │ 통과하면 생산 대기열에 넣고 보조 오더 38
        ▼
 ③ 비건물 생산    ── 캐리어·리버 계열은 건물이 아니어도 숨은 자식 유닛을 만들며 진행
        │ 진행 중 작업 애니메이션 요청 → 캐리어 스크립트엔 없음
        ▼
 ④ 생성 괄호      ── 만들 때만 전체 스크립트 칸 0 → 요청이 바로 돌아가 바위가 안 생김
        │
        ▼
 ⑤ 시작 좌표 법칙 ── 완성 유닛은 생산을 시작한 자리 근처에 놓이고, 못 놓으면 환불
```

### ① 명령 카드 — 원판 생산·취소 버튼을 붙인다
→ 개념 카드: [명령 카드](concepts/button-set.md)

캐리어(`72`)와 간트리서(`82`)의 [s_button Offset](reference.md#eud-5187e8) 줄을 새 버튼 배열로 돌린다. 줄에는 버튼 수 `9`, 배열 주소, `0xFFFF`가 든다.
- 배열은 쓰지 않는 전역 메모리 자리(전역 메모리 안 고정 위치 `0x52F600`)에 20바이트 × 9칸으로 만든다. 프로브 기본 건설 메뉴 배열(`0x516D08`)을 덮지 않으려고 이 자리를 쓴다.
- 1~5번은 원래 캐리어의 이동·정지·공격·순찰·홀드, 6~8번은 원판 생산 버튼(SCV·질럿 버튼과 같은 보일 조건·누를 때 동작)으로 질럿·시즈 탱크·배틀크루저, 9번은 원판 생산 취소 버튼(값 `254`)이다. 자리 순서대로 오름차순으로 둔다.
- 원래 카드의 인터셉터 생산 버튼은 뺀다.
- 다 쓰면 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 카드를 다시 만든다.

```eps
writeVarButton(BUF_CARRIER_FACTORY + 100, 6, 65,  COND_TRAIN_REQ,    ACT_TRAIN_UNIT,   UID_ZEALOT,        UID_ZEALOT,        600, 0);
writeVarButton(BUF_CARRIER_FACTORY + 120, 7, 5,   COND_TRAIN_REQ,    ACT_TRAIN_UNIT,   UID_TANK,          UID_TANK,          591, 704);
writeVarButton(BUF_CARRIER_FACTORY + 140, 8, 12,  COND_TRAIN_REQ,    ACT_TRAIN_UNIT,   UID_BATTLECRUISER, UID_BATTLECRUISER, 596, 707);
writeVarButton(BUF_CARRIER_FACTORY + 160, 9, 236, COND_CANCEL_QUEUE, ACT_CANCEL_QUEUE, 0,                 254,               693, 0);
bindButtonSet(UID_CARRIER,    9, BUF_CARRIER_FACTORY);
bindButtonSet(UID_GANTRITHOR, 9, BUF_CARRIER_FACTORY);
flushCommandCard();  // Current Button Set = 0xFFFF
```

### ② 요구 조건 — 쓰지 않는 줄을 캐리어용으로 덮는다
→ 개념 카드: [요구 조건 표](concepts/unit-reqs.md)
- [Unit Reqs data](reference.md#eud-514178) 안에서 쓰이지 않는 러커(`103`) 줄, 171번째 워드부터 다섯 워드(전역 표 안 고정 위치 `0x5142CE`)를 `0xFF02 0x0048 0xFF01 0xFF02 0x0052`로 덮는다. "현재 유닛이 캐리어, 또는 현재 유닛이 간트리서"다. 원래 있던 `0xFF05` 조건은 이렇게 빠지고, 바로 뒤 176번째 워드의 끝 표시 `0xFFFF`는 그대로 둔다.
- 뽑을 다섯 종(질럿 `65`, 드라군 `66`, 시즈 탱크 `5`, 커세어 `60`, 배틀크루저 `12`)의 [Units.dat - Dat Requirement Offset](reference.md#eud-660a70)을 `171`로 둬 이 줄에 잇는다.
- 이 오프셋 표는 엔진이 처음 요구 조건을 볼 때 표 전체를 한꺼번에 채운다. 그 순간이 플레이어마다 다를 수 있으므로, 0프레임에 228종 전체를 모든 플레이어가 같은 값으로 미리 채워 둔 뒤 다섯 종만 바꾼다.

### ③ 비건물 생산 — 보조 오더 38이 캐리어를 공장으로 만든다
→ 개념 카드: [생산 대기열](concepts/build-queue.md)
- 표준 생산 패킷은 건물인지 보지 않는다. 요구 조건만 통과하면 [Build Queue 1](reference.md#cunit-98)~[Build Queue 5](reference.md#cunit-a0)에 유닛을 넣고 [Secondary Order ID](reference.md#cunit-a6)에 [Train (Normal)](reference.md#dat-orders-38)를 켠다.
- 이 보조 오더의 자식 생성 단계는 건물이 아닌 것 중 캐리어·리버 계열을 통과시킨다. 이 기법은 그중 캐리어 계열만 쓴다. 생성 단계는 숨은 자식 유닛을 만들어 [Unit beingBuilt](reference.md#cunit-ec)에 걸고, 시즈 탱크면 포탑 [Sub Unit](reference.md#cunit-70)도 같이 만든다.
- 캐리어는 프로토스 유닛으로 판정돼 파일런 전력 검사 없이 돈다. 캐리어 상태창도 생산 대기열이 비어 있지 않으면 원판 그대로 다섯 칸 아이콘과 진행 막대를 그린다.
- 모든 생산·취소는 표준 동기 패킷이라 싱글·멀티플레이·리플레이에서 똑같이 돈다.

### ④ 생성 괄호 — 없는 작업 애니메이션을 막는다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)

보조 오더 38은 생산을 시작하고 끝낼 때 작업 애니메이션(19, 20번)을 부르는데, 캐리어 스크립트에는 그 자리가 비어 있어 그대로 두면 바위(고인돌)가 생긴다.
- 주 이미지를 만드는 단계는 만드는 순간에만 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) 값을 유닛 이미지 안 플래그로 옮긴다.
- 그래서 캐리어 이미지([Carrier](reference.md#dat-images-112), `112`)의 값을 만들기 직전 `0`, 직후 `1`로 감싸 두면, 그 캐리어의 작업 애니메이션 요청은 일찍 돌아가 바위가 생기지 않는다. 초기화·죽음 애니메이션과 비행 물리(flingy 이동)는 그대로다.

```eps
function spawnFactoryCarrier(owner, loc) {
    if (owner >= 8) return 0;
    var prev = bread(IMAGES_USE_FULL_ISCRIPT + IMG_CARRIER);
    var u = dwread(NEXT_UNIT);                           // 다음에 만들 유닛
    bwrite(IMAGES_USE_FULL_ISCRIPT + IMG_CARRIER, 0);    // 만들기 직전 0
    CreateUnit(1, UID_CARRIER, loc, owner);
    bwrite(IMAGES_USE_FULL_ISCRIPT + IMG_CARRIER, prev); // 직후 되돌림
    if (dwread(NEXT_UNIT) == u) return 0;
    return u;
}
```

### ⑤ 시작 좌표 법칙 — 지나온 자리에 내려놓는다
생산 중에는 숨은 자식의 좌표가 바뀌지 않는다. 다 되면 엔진은 생산을 시작한 자리 기준 `256×256`픽셀 상자 안에서만 놓을 곳을 찾는다.
- 육지 위에서 시작하고 날아가면, 완성 유닛은 지나온 그 자리에 내려앉는다.
- 해안에서 128픽셀 넘게 떨어진 바다·우주 공허 위에서 시작한 지상 유닛은 완성 전에 육지로 날아와도 놓을 곳을 못 찾아 자동으로 전액 환불된다. 공중 유닛은 바다 위에서도 나온다.
- 취소, 격추, `GiveUnits`로 넘어갈 때도 엔진이 숨은 자식과 포탑, 보급을 알아서 정리한다.

## 주의 사항
- **바꾸는 자리는 모두 모든 플레이어가 같이 쓴다.** 요구 조건 표, 요구 조건 오프셋, 캐리어·간트리서의 명령 카드 줄, 캐리어 이미지의 전체 스크립트 칸이다. 시연 맵은 녹화 속도를 맞추려 [Units.dat - Build Time](reference.md#eud-660428)도 줄였지만 원리에는 필요 없다. 원래 값은 백업해 두고 한 번에 되돌린다.
- **맵에 미리 놓은 캐리어에는 쓸 수 없다.** 전체 스크립트 칸 `0`은 만드는 순간에만 먹는다. 공장 캐리어는 반드시 위 생성 괄호로 만든다.
- **리버(`81`, `83`)에는 쓰지 않는다.** 리버는 스크립트로 움직이고 공격해서, 이미지 값을 `0`으로 감싸 만들면 움직이지도 공격하지도 못한다. 캐리어(`72`)·간트리서(`82`)만 쓴다.
- **인터셉터 생산 버튼을 같은 카드에 섞지 않는다.** 격납고와 생산 대기열이 부딪힌다. 인터셉터는 미리 채우고 생산·취소 전용 카드를 쓴다.
- **다른 종족 유닛을 뽑으려면 그 종족 보급 건물이 있어야 한다.** 시즈 탱크·배틀크루저는 서플라이 디포, 질럿·커세어는 파일런이 필요하다.
