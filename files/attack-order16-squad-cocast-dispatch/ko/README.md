# 혼합 부대 합동 시전 버튼

## 영상 설명
- `[J]`: 하이 템플러, 사이언스 베슬, 아비터, 다크 아콘, 디파일러, 퀸, 마린, 시즈 탱크, 저글링, 드랍십 10기를 한꺼번에 골라 7번 버튼으로 검은 안개를 찍는다. 연구 없이 사이오닉 스톰, EMP, 스테이시스, 마엘스트롬, 다크 스웜, 인스네어가 진형대로 함께 떨어지고, 에너지 0인 마린이 스캔으로 안개를 연다. 탱크는 시즈 모드, 저글링은 버로우, 드랍십은 그 지점으로 가서 태운 유닛을 내린다. Shift로 찍은 두 번째 지점에도 이어서 떨어진다.
- `[K]`: 마린 4기가 이동한 뒤 Shift로 예약해 둔 사망 오더로 그 자리에서 자폭한다. 같은 판에서 파이어뱃은 이 버튼을 건너뛰고, 프로브는 파일론을 그대로 짓고, 골리앗은 일반 A 땅 찍기로 교전한다.
- `[L]`: 바꾼 표와 혼합 선택 카드를 모두 원래대로 되돌린 뒤 샌드박스가 열린다.

## 개념
```
 혼합 선택 카드 ──▶ 7번 칸에 "오더 8 대상 지정" 버튼 (안 쓰는 버튼 배열 자리에 복사)
        │ 땅 · 검은 안개 · 물 위를 클릭
        ▼
 ① 무기 표적 검사 끄기 ── 땅을 찍을 때 'Unable to attack target.' 오류 글과 소리가 안 난다
        │ 명령 처리 (금지 오더 · 기술 연구 검사는 오더 8로 통과)
        ▼
 ② 병종별 치환        ── 대상 없는 클릭이면 유닛마다 Attack Move Order 표의 오더로 바꾼다 (23은 건너뜀)
 ③ 막힘 검사 끄기     ── 찍은 점을 걸을 수 있는 타일로 당기지 않아 물·절벽 위도 조준된다
 ④ 예약 허용          ── 바뀐 오더의 Can Be Queued를 켜 Shift 연속 예약이 대기열에 쌓인다
```

### ① 혼합 선택 카드 — 오더 8 대상 지정 버튼을 붙인다
→ 개념 카드: [명령 카드](concepts/button-set.md)

일반 공격 버튼(A)은 땅을 찍으면 오더 14([Attack Move](reference.md#dat-orders-14))를 보낸다. 원판에는 빈 땅과 검은 안개를 찍어도 오더 8([Attack](reference.md#dat-orders-8))을 보내는 대상 지정 버튼 동작이 따로 있고, 이 기법은 그 동작을 버튼으로 붙인다. 안개 속에 남은 건물 그림 위를 찍으면 합동 시전이 나가지 않는다.
- 혼합 선택 기본 카드는 [s_button Offset](reference.md#eud-5187e8)의 244번 줄이다. 원판 혼합 선택 배열은 전역 버튼 표 안 고정 자리 `0x515D68`의 100바이트(5버튼)다. 이 5버튼을 맵에 안 나오는 12버튼 자리 `0x518148`(팩토리 버튼 배열)에 복사하고, 6번째 버튼으로 7번 칸 합동 시전 버튼을 적은 뒤 244번 줄이 이 6버튼 배열을 가리키게 한다.
- 프로브 기본 건설 메뉴(9버튼)는 별도 자리 `0x516D08`에 있고, 이 기법은 그 배열을 건드리지 않는다.
- [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)의 오더 8 칸을 `0`으로 두면 무기 표적 검사가 꺼진다. 땅을 찍을 때 `Unable to attack target.` 오류 글과 오류 소리가 나지 않는다.
- 연결과 원복 직후 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 카드를 바로 다시 그린다.

```eps
function installCocastDispatch() {
    if (defaultsSaved == 0) initCocastDefaults();
    bwrite(ORDERS_USE_WEAPON + ORDER_ATTACK1, 0);    // 오더 8 무기 표적 검사 끄기
    bwrite(ORDERS_OBSTRUCT + ORDER_ATTACK1, 0);      // 오더 8 보행 타일 당기기 끄기
    for (var i = 0; i < 25; i++)                     // 원판 혼합 선택 5버튼(100B) 복사
        dwwrite(ARR_COCAST_SLOT + i * 4, dwread(ARR_F4_ORIG + i * 4));
    // 6번째 버튼: 7번 칸, 오더 8 대상 지정 동작
    writeButtonEntry(ARR_COCAST_SLOT, 5, 7, 250, REQ_ALWAYS, ACT_ATTACK_ORDER8, 0, 0, 400, 0);
    dwwrite(S_BUTTON_F4 + 0, 6);                     // 버튼 수
    dwwrite(S_BUTTON_F4 + 4, ARR_COCAST_SLOT);       // 버튼 배열 주소
    dwwrite(S_BUTTON_F4 + 8, 0xFFFF);
    refreshCommandCard();
    return 1;
}
```

### ② 병종별 치환 — 땅 클릭 하나가 유닛마다 다른 오더가 된다
→ 개념 카드: [현재 오더](concepts/current-order.md) · [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

동기 명령 처리기는 오더 8을 받은 시점에 금지 오더 24종 블랙리스트와 기술 연구 검사를 오더 8 기준으로 통과시킨다. 그다음 대상 없는 땅 클릭이면 유닛마다 [Units.dat - Attack Move Order](reference.md#eud-663a50) 값으로 오더를 바꾸고, 값이 `23`([Nothing 2 (Normal)](reference.md#dat-orders-23))인 유닛은 건너뛴다.
- 그래서 바뀐 오더는 연구 여부를 다시 보지 않는다. [Use Ability (Psionic Storm)](reference.md#dat-orders-142), [Use Ability (EMP Shockwave)](reference.md#dat-orders-122), [Use Ability (Stasis Field)](reference.md#dat-orders-147), [Use Ability (Maelstrom)](reference.md#dat-orders-186), [Use Ability (Dark Swarm)](reference.md#dat-orders-119), [Use Ability (Ensnare)](reference.md#dat-orders-146), [Siege Mode](reference.md#dat-orders-98), [Burrow](reference.md#dat-orders-116)가 연구 없이 실행된다.
- 드랍십에는 [Move&Unload Unit (Transport)](reference.md#dat-orders-112)을, 자폭할 유닛에는 [Die](reference.md#dat-orders-0)를 넣는다.
- 에너지가 없는 마린에게 [Use Ability (Scanner Sweep)](reference.md#dat-orders-139)을 줄 때는 [Techdata.dat - Energy Cost](reference.md#eud-656380)의 스캔(4) 칸을 `0`으로 낮춘다. 리콜(21)도 같은 방법이다.

```eps
function setCocastOrder(uid, orderId) {
    if (uid >= 228 || orderId >= 189) return 0;
    if (uid == UID_MEDIC) return 0;                  // 힐 이동으로 가로채임
    if (isCastSpellAoeOrder(orderId) == 1 && isSafeAoeCaster(uid) == 0) return 0;
    if (orderId == ORDER_BURROW && (dwread(UNITS_FLAGS + uid * 4) & FLAG_BURROWABLE) == 0) return 0;
    bwrite(UNITS_ATTACK_MOVE + uid, orderId);
    if (orderId == ORDER_DIE || orderId == ORDER_SCANNER_SWEEP || orderId == ORDER_RECALL
        || isCastSpellAoeOrder(orderId) == 1)
        bwrite(ORDERS_QUEUEABLE + orderId, 1);       // Shift 예약 허용
    var subUid = wread(UNITS_SUBUNIT1 + uid * 2);    // 탱크·골리앗 포탑은 건너뛰게 잠근다
    if (subUid < 228) bwrite(UNITS_ATTACK_MOVE + subUid, ORDER_NOTHING2);
    return 1;
}
```

### ③ 막힘 검사 끄기 — 물과 절벽 위도 그대로 조준한다
[Orders.dat - Can Be Obstructed](reference.md#eud-6654c0)의 오더 8 칸을 `0`으로 두면, 찍은 점 하나를 걸을 수 있는 타일로 끌어당기는 단계가 빠진다.
- 수면이나 절벽 위를 정확히 조준할 수 있다.
- 땅 위에서는 여러 광역 마법이 한 점에 겹치지 않고 부대 모양대로 퍼져 떨어진다. 넓은 물 한가운데를 찍으면 지상 시전자의 마법은 찍은 한 점에 겹친다.

### ④ 예약 허용 — Shift 연속 시전이 대기열에 쌓인다
이어지는 명령 대기열 등록은 바뀐 오더의 [Orders.dat - Can Be Queued](reference.md#eud-665700)을 본다. 원판 광역 마법·스캔·리콜·사망 오더는 이 값이 `0`이라, Shift로 찍으면 앞 명령을 덮어쓴다.
- 배정할 때 그 오더의 값을 `1`로 올려 두면 광역 마법 Shift 2연타와 이동 뒤 Shift 자폭 예약이 표준 대기열에 그대로 쌓인다.

## 주의 사항
- **바꾸는 표는 모두 전역이다.** [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00)·[Orders.dat - Can Be Queued](reference.md#eud-665700)·[Orders.dat - Can Be Obstructed](reference.md#eud-6654c0), [Units.dat - Attack Move Order](reference.md#eud-663a50), [Techdata.dat - Energy Cost](reference.md#eud-656380), [s_button Offset](reference.md#eud-5187e8) 244번 줄, `0x518148` 배열은 모든 플레이어와 그 유닛 종류 전체에 걸린다. `0x518148`은 팩토리(113)의 원판 버튼 배열이므로 팩토리가 나오지 않는 맵에서만 빌리고, 다 쓰면 `restoreCocastDefaults()`로 전부 되돌린다.
- **프로브 기본 건설 메뉴(`0x516D08`)는 절대 덮지 않는다.** 새 버튼은 혼합 선택 원판 배열이나 그 근처가 아니라 따로 빌린 배열 자리에 적는다.
- **오더마다 받을 수 있는 유닛을 가린다.** 광역 마법 8종(스톰, EMP, 스테이시스, 마엘스트롬, 다크 스웜, 인스네어, 플레이그, 디스럽션 웹)은 시전 완료 신호가 있는 시전자(사이언스 베슬, 퀸, 디파일러, 커세어, 다크 아콘, 하이 템플러, 아비터와 그 영웅)에게만, 버로우는 잠복할 수 있는 저그 유닛에게만 준다. 아니면 유닛이 그 오더에 갇힌다. 메딕(34)은 엔진이 힐 이동으로 가로채므로 빼고, 시즈 탱크(5)·골리앗(3)은 포탑 보조 유닛(6, 4)의 칸을 `23`으로 함께 잠근다.
- **일반 A로 유닛을 직접 찍을 때도 달라진다.** 오더 8의 무기 표적 검사를 끄면 A 버튼으로 공중·무적 유닛이나 미네랄을 직접 찍을 때 클라이언트의 사전 거부가 빠진다. 동기화와 안정성에는 영향이 없고, A로 땅을 찍는 공격 이동(오더 14)은 그대로다.
