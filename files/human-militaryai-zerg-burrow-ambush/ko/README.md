# 길목에 숨는 저그 매복대

## 영상 설명
- `[J]` 저글링·히드라리스크·감염된 테란·럴커 분대가 길목에 도착해 스스로 잠복하고, 등록하지 않은 저글링은 그냥 서 있다. 적이 다가오면 저글링과 히드라가 튀어나와 덮치고, 감염된 테란은 솟아올라 달려가 자폭하고, 럴커는 숨은 채 가시를 쏜다. 싸움이 끝나면 살아남은 유닛이 다시 잠복한다.
- `[K]` 두 번째 적 무리에도 다시 매복해 기습하고, 도망치는 적을 쫓다가 멈추고 원래 길목으로 돌아와 숨는다.
- `[L]` 럴커 2기가 잠복을 풀고 동쪽 새 길목으로 옮겨 가 다시 잠복한다.

## 개념
```
 ① 1틱 위장 결속 ── 프레임 T   : 잠복 안 한 저그를 다크 템플러로 바꾸고 26 24 예약 ("PB3F" 꼬리)
        │           프레임 T+1 : AI 단계가 군사 AI·길목 리전을 붙인다 → 트리거가 원래 종류로
        ▼
 ② 도착 후 잠복   ── 156 대기 중 잠복 검사 → 116
        ▼
 ③ 땅속 기습      ── 117에서 360도 탐색 → 공격 오더 예약 → 꺼낼 때 118이 맨 앞에 끼어든다
        │            감염된 테란은 134로 뛰쳐나가 자폭 · 럴커는 숨은 채 11
        ▼
 ④ 귀환과 재잠복  ── 싸움이 끝나면 156 → 14로 길목 복귀 → 다시 116
```

### ① 1틱 위장 결속 — 다크 템플러인 척 길목에 묶인다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md) · [유닛 종류 잠시 바꾸기](concepts/type-swap.md)
[AIScript pointer](reference.md#eud-68c104) 버퍼 꼬리에 `26 24`(move_dt + stop)를 적고, `PB3F` 시작 위치를 잠깐 꼬리로 바꿔 `RunAIScriptAt`을 부른 뒤 같은 틱에 되돌린다. [Player Type](reference.md#player-08)이 `2`인 사람 슬롯에서도 타운 없이 다음 프레임 AI 단계에서 실행된다. `26`은 다크 템플러에게만 군사 AI를 붙이므로 한 프레임 동안 종류를 바꿔 둔다.
- 프레임 T: 잠복하지 않은 저그(저글링 `37`, 히드라리스크 `38`, 감염된 테란 `50`, 럴커 `103`)를 무적으로 하고, [Main Order Timer](reference.md#cunit-54)·[Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)을 `15`로 묶은 뒤 [Unit Type](reference.md#cunit-64)을 다크 템플러(`61`)로 바꾸고, 매복 길목 로케이션으로 `26 24`를 예약한다. 잠복 기술(`11`)도 [SC Technologies Available (0-23)](reference.md#game-dd34)·[SC Technologies Researched (0-23)](reference.md#game-de54)에서 연다.
- 프레임 T+1 맨 앞 AI 단계: 엔진이 군사 AI를 붙이고 길목 리전을 묶은 뒤 [Attack Move (Computer)](reference.md#dat-orders-157)을 낸다.
- 프레임 T+1 트리거 첫머리: 원래 종류로 되돌리고 무적을 풀고 [Shield Points](reference.md#cunit-60)를 `0`으로 지운다. 그 뒤 잠복·기습·재잠복은 엔진이 하므로 트리거가 매 프레임 할 일이 없다.

```eps
// 프레임 T: 잠복 안 한 저그(주소 u)를 1틱 다크 템플러로 바꾸고 길목으로 26 24 예약
function beginBindAmbushUnit(u, ambushLoc) {
    if (isAmbushZergUid(wread(u + 0x64)) == 0) return 0;   // 37·38·50·103만
    if (isGroundUnburrowed(u) == 0) return 0;              // 잠복 중이면 거부
    var owner = bread(u + 0x4C);
    if (owner >= 8 || hasRealDtOrZeratul(owner) != 0) return 0;
    unlockBurrowTech(owner);
    dwwrite(u + 0xDC, dwread(u + 0xDC) | ST_INVINCIBLE);
    bwrite(u + 0x54, 15); bwrite(u + 0x55, 15); bwrite(u + 0x56, 15);
    wwrite(u + 0x64, UID_DT);                              // Unit Type: 61
    return launchMoveDtAt(owner, ambushLoc);
}
// 프레임 T+1 트리거 첫머리: 원래 종류로
function finishBindAmbushUnit(u, origUid) {
    wwrite(u + 0x64, origUid);
    dwwrite(u + 0xDC, dwread(u + 0xDC) & ST_CLEAR_INVINCIBLE);
    dwwrite(u + 0x60, 0);                                  // 보호막 잔여치 제거
    bwrite(u + 0x54, 0);
    return 1;
}
```

### ② 도착 후 잠복 — 플레이어 종류를 묻지 않는 대기 검사
길목 리전에 도착하면 [Script (Computer)](reference.md#dat-orders-156)으로 들어간다. 대기 중 잠복 검사는 [Player Type](reference.md#player-08)을 따지지 않고 잠복 기술만 보므로, [Burrow](reference.md#dat-orders-116)이 자동으로 나간다.

### ③ 땅속 기습 — 꺼내는 쪽이 잠복 해제를 끼워 넣는다
→ 개념 카드: [현재 오더](concepts/current-order.md)
저글링·히드라리스크·감염된 테란은 잠복을 마치면 [Idle (Burrowed)](reference.md#dat-orders-117)에 머물며 주기적으로 땅속에서 360도 적을 찾는다.
- 적이 시야에 들어오면 엔진이 각자의 공격 오더를 예약한다. 저글링·히드라는 [Attack Unit (Normal)](reference.md#dat-orders-10), 감염된 테란은 [Attack Unit (Infested Terran)](reference.md#dat-orders-134)이다.
- 예약 오더를 꺼내는 루틴이 잠복 상태를 보고 [Unburrow](reference.md#dat-orders-118)을 맨 앞에 끼워 넣는다. 그래서 솟아오르자마자 공격하고, 감염된 테란은 땅속에 묻힌 지뢰처럼 튀어나와 달려가 자폭한다.
- 럴커는 잠복을 마치면 잠복 비트(`0x10`)를 지닌 채 156으로 넘어간다. 무기 사거리(6타일, 192픽셀) 안 적에게는 [Attack In Range](reference.md#dat-orders-11)를 받아 잠복을 풀지 않고 가시를 쏜다.

### ④ 귀환과 재잠복 — 길목으로 돌아가 다시 숨는다
- 적을 다 잡거나 적이 도망가 공격 오더가 끝나면 156으로 돌아가고, 군사 AI가 묶인 리전 중심으로 [Attack Move](reference.md#dat-orders-14) 귀환을 낸다. 도착하면 ②가 다시 잠복시킨다.
- 이미 잠복한 유닛을 그대로 다크 템플러로 바꿔 `26 24`를 돌리면, 다음 프레임 AI 단계에서 되돌리기 전에 엔진이 118을 먼저 꺼내 스프라이트와 선택 원이 망가질 수 있다.
- 그래서 길목을 옮길 때는 일반 이동 명령으로 먼저 잠복을 풀고, 땅 위로 올라온 것을 확인한 프레임에 현재 오더가 이동 오더([Ignore (Normal)](reference.md#dat-orders-6))면 [Guard (Normal)](reference.md#dat-orders-2)로 정리한 뒤 새 로케이션으로 ①을 다시 한다. 기존 군사 AI는 안전하게 풀리고 새 리전에 묶여, 옮겨 간 뒤 다시 잠복한다.

## 주의 사항
- **꼬리 버퍼, `PB3F` 헤더, 잠복 기술 표는 모든 플레이어가 같이 쓴다.** 헤더는 부른 직후 같은 틱에 되돌리고, 모든 함수는 로컬 분기 밖에서 모든 클라이언트가 같은 프레임에 부른다. [AIScript pointer](reference.md#eud-68c104) 값은 오프셋 계산과 `0` 검사에만 쓴다.
- **드론과 디파일러는 빼고, 진짜 다크 템플러가 있으면 막는다.** 드론(`41`)은 엔진의 대기 잠복 검사에서 걸러지고 군사 AI 사망 경로가 위험하다. 디파일러(`46`)는 무기가 없어 기습 순환에 맞지 않는다. 소유자에게 일반 다크 템플러(`61`)나 영웅 다크 템플러(`74`)가 1기라도 있으면 같이 묶이므로 등록을 거부하고, P9~P12는 입구에서 막는다.
- **잠복한 유닛은 위장하지 않는다.** [Status Flags](reference.md#cunit-dc)의 `0x10`이 켜져 있거나 오더가 116·117·118인 유닛은 거부한다. 감염된 테란 자폭은 반경 60픽셀 안의 아군도 다치게 하므로 아군 분대와 60픽셀 넘게 떨어뜨려 둔다.
- **럴커는 시야 경계 구간에서 잠복을 푼다.** 군사 AI가 붙은 럴커는 탐색 반경이 시야(8타일, 256픽셀)까지 넓어진다. 무기 사거리(6타일) 밖, 시야 안쪽 경계에 적이 멈춰 있으면 11이 14로 바뀌며 잠복을 푼다. 사거리 안(6타일 이내)이나 시야 경계 바깥(9타일 이상)이면 잠복을 유지한다.
- **다 올라오기 전에 표적이 사라지면 순환에서 빠질 수 있다.** 118 도중 땅 위로 다 올라오기 전에 표적이 즉사하거나 지워져 대기열이 비면, 엔진이 [Guard (Player)](reference.md#dat-orders-3)로 돌릴 수 있다. 완전히 솟아오른 뒤 적이 떠나야 재잠복 순환으로 돌아간다.
