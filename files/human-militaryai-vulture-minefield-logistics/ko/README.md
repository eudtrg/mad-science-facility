# 스스로 지뢰밭을 까는 공병 벌처

## 영상 설명
- `[J]` 마커 유닛이 없는 구역에는 지뢰가 한 발도 깔리지 않는다. A구역에 비컨이 켜지면 공병 벌처 2기가 이동 명령 없이 출격해 지뢰를 깔고, 다 쓰면 보급소로 돌아가 채운 뒤 다시 나간다.
- `[K]` 저글링 무리가 지뢰밭을 뚫고 지뢰를 터뜨리면, 공병 벌처가 빈 자리를 찾아가 다시 깐다.
- `[L]` 지뢰밭이 B구역으로 옮겨 가 새로 깔린다. 등록하지 않은 옆의 일반 벌처는 움직이지 않고, 공병 한 기가 맞아 죽어도 게임은 그대로 이어진다.

## 개념
```
 ① 꼬리 실행      ── AI 스크립트 꼬리에 짧은 루틴 3종 · "PB3F" 이름을 빌려 사람 슬롯에서 실행
        │
 ② 1틱 위장 부착  ── 프레임 T   : 벌처를 다크 템플러로 바꾸고 26 24 예약
        │            프레임 T+1 : AI 단계가 군사 AI·보급소 리전을 붙인다 → 트리거가 벌처로 되돌림
        ▼
 ③ 구역 지정      ── 프레임 T   : 2F 5C 2F 24  마커가 선 리전에 지뢰밭 표시
        │            프레임 T+1 : 2A 24        목표 리전 하나만 승격
        ▼
 ④ 자율 순환      ── 156 대기 → 132로 부설 → 탄창 0이면 14로 보급소 귀환 → 재장전 → 재출격
```

### ① 꼬리 실행 — 사람 슬롯에서 AI 명령을 돌린다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)
[AIScript pointer](reference.md#eud-68c104)가 가리키는 버퍼 꼬리에 `26 24`, `2F 5C 2F 24`, `2A 24` 세 루틴을 적어 두고, 사람 슬롯에 등록된 `PB3F`의 시작 위치를 잠깐 꼬리로 바꿔 `RunAIScriptAt`을 부른다. 시작 위치는 같은 흐름에서 바로 되돌린다.
- `PB3F`는 슬롯 종류 검사보다 먼저 통과하므로, [Player Type](reference.md#player-08)이 `2`(사람)인 슬롯도 AI 타운을 만들지 않고 꼬리를 실행한다.
- 게임이 시작되면 엔진은 P1~P8 모두에게 지역 AI 표를 만든다. 컴퓨터 전용 주기 갱신은 사람 슬롯에서 돌지 않으므로, 한 번 정한 지뢰밭 구역 상태가 시간이 지나도 줄어들지 않는다.
- 꼬리를 쓰기 전에 그 플레이어의 스파이더 마인 기술(`3`)을 [SC Technologies Available (0-23)](reference.md#game-dd34)와 [SC Technologies Researched (0-23)](reference.md#game-de54)에서 연다.

### ② 1틱 위장 부착 — 다크 템플러인 척 군사 AI를 받는다
→ 개념 카드: [유닛 종류 잠시 바꾸기](concepts/type-swap.md)
`26`(move_dt)은 실행 플레이어의 다크 템플러에게 군사 AI를 붙이고 지정한 리전에 묶는 명령이다. `RunAIScriptAt`은 트리거 단계에서 스레드만 예약하고, 바이트코드는 다음 프레임(T+1) 맨 앞 AI 단계에서 해석된다. 그래서 같은 프레임 안에서 되돌리는 보통 패턴과 달리, 종류를 한 프레임 동안 바꿔 둔다.
- 프레임 T: 벌처를 무적([Status Flags](reference.md#cunit-dc) `0x04000000`)으로 하고, [Main Order Timer](reference.md#cunit-54)·[Ground Weapon Cooldown](reference.md#cunit-55)·[Air Weapon Cooldown](reference.md#cunit-56)을 `15`로 묶은 뒤 [Unit Type](reference.md#cunit-64)을 다크 템플러(`61`)로 바꾸고, 보급소 로케이션으로 `26 24`를 예약한다.
- 프레임 T+1 맨 앞: 엔진이 이 "다크 템플러"에 정식 군사 AI를 붙이고 보급소 리전을 묶은 뒤, `stop`(`24`)으로 스레드를 반납한다.
- 프레임 T+1 트리거 첫머리: 벌처(`2`)로 되돌리고 무적을 풀고, 다크 템플러 보호막 재생 잔여치를 [Shield Points](reference.md#cunit-60) `0`으로 지우고, 탄창 [Vulture - Spider Mines](reference.md#cunit-c0)을 `3`으로 채운다. 위장한 한 프레임은 무적과 쿨다운에 묶여 있어 모습이 바뀌거나 잘못 쏘는 일이 없다.

```eps
// 프레임 T: 벌처(주소 v)를 1틱 다크 템플러로 바꾸고 26 24 예약
function beginRegisterEngineerVulture(v, depotLoc) {
    var owner = bread(v + 0x4C);
    if (owner >= 8) return 0;
    if (hasRealDtOrZeratul(owner) != 0) return 0;          // 진짜 다크 템플러(61·74)가 있으면 거부
    unlockSpiderMines(owner);
    dwwrite(v + 0xDC, dwread(v + 0xDC) | ST_INVINCIBLE);   // 무적
    bwrite(v + 0x54, 15); bwrite(v + 0x55, 15); bwrite(v + 0x56, 15);
    wwrite(v + 0x64, UID_DT);                              // Unit Type: 61
    return launchTailAt(owner, offMoveDt, depotLoc);
}
// 프레임 T+1 트리거 첫머리: 벌처로 되돌리고 탄창 지급
function finishRegisterEngineerVulture(v) {
    wwrite(v + 0x64, UID_VULTURE);                         // Unit Type: 2
    dwwrite(v + 0xDC, dwread(v + 0xDC) & ST_CLEAR_INVINCIBLE);
    dwwrite(v + 0x60, 0);                                  // 보호막 잔여치 제거
    bwrite(v + 0xC0, 3);                                   // 스파이더 마인 3발
    bwrite(v + 0x54, 0);
    return 1;
}
```

### ③ 구역 지정 — 두 프레임에 걸쳐 지뢰밭을 찍는다
벌처 AI의 지뢰 자리 탐색은 지역 상태가 `4`나 `5`이고 표시 비트 `0x01`이나 `0x40`이 켜진 리전만 후보로 본다. 유즈맵에서 `5C`는 상태가 `0`이나 `4`이면서 지금 아군 유닛이 서 있는 리전에만 `0x01`을 찍는다.
- 프레임 T, `2F 5C 2F 24`(`Anywhere`): 앞 `2F`가 기존 구역 상태를 모두 `0`으로 내려 `5C`가 다시 찍을 수 있게 하고, `5C`가 마커가 선 리전에 표시를 찍고, 뒤 `2F`가 이 표시는 남긴 채 상태를 다시 `0`으로 정리한다. 목표 구역에 아군 마커 유닛이 1기 이상 서 있어야 한다.
- 프레임 T+1, `2A 24`(목표 구역 로케이션): 그 로케이션 중심 리전 하나만 상태 `5`로 올린다.
- 같은 두 단계를 다른 구역에 하면 A구역 지뢰밭이 B구역으로 깔끔하게 옮겨 간다.

### ④ 자율 순환 — 깔고, 돌아가고, 채우고, 다시 나간다
→ 개념 카드: [현재 오더](concepts/current-order.md)
군사 AI가 붙은 벌처는 쉴 때 [Script (Computer)](reference.md#dat-orders-156)으로 들어간다.
- 기술이 열려 있고 [Vulture - Spider Mines](reference.md#cunit-c0)이 남아 있으면, 지뢰밭 중심 ±256픽셀 안 통행 지형 중 아군 지뢰와 ±96픽셀 넘게 떨어진 곳에 [Place Spider Mine](reference.md#dat-orders-132)을 거듭 낸다. 적이 지뢰를 터뜨려 빈 구간이 생기면 그 자리도 다시 메운다.
- 탄창이 `0`이 되면 군사 AI가 묶인 보급소 리전 중심으로 [Attack Move](reference.md#dat-orders-14) 귀환 명령을 낸다.
- 재장전은 트리거가 한다. 매 프레임 탄창 0인 공병 벌처가 보급소 반경(예: 128픽셀) 안에 있으면 탄창에 `3`을 쓴다. 그러면 156이 다시 부설을 시작한다.
- 싸우다 죽거나 제거되면 엔진의 AI 해제 루틴이 군사 AI 칸을 [빈 목록](concepts/unit-lists.md)에 정식으로 돌려준다.

## 주의 사항
- **꼬리 버퍼, `PB3F` 헤더, 기술 표는 모든 플레이어가 같이 쓴다.** 헤더 4바이트는 부른 직후 같은 흐름에서 되돌리고, 모든 함수는 로컬 분기 밖에서 모든 클라이언트가 같은 프레임에 부른다. [AIScript pointer](reference.md#eud-68c104) 값은 클라이언트마다 다를 수 있으므로 오프셋 계산과 `0` 검사에만 쓴다.
- **소유자에게 진짜 다크 템플러가 있으면 등록하지 않는다.** `26 24`는 소유자의 일반 다크 템플러(`61`)와 영웅 다크 템플러(`74`) 모두에게 군사 AI를 붙인다. 한 기라도 있으면 등록을 거부한다. 플레이어 번호 8 이상(P9~P12)은 AI 스크립트 해석기가 치명적 오류를 내므로 입구에서 막는다.
- **`5C`는 맵 리빌러도 마커로 센다.** 실행 플레이어의 모든 유닛(리빌러 포함)이 서 있는 리전에 표시를 찍는다. 마커 없는 구역을 비활성으로 두려면 리빌러를 옆 리전에 둬 목표 리전을 비운다.
- **보급소 안에서 탄창이 비면 귀환 명령이 나오지 않는다.** 이미 보급소 리전 안이면 14 대신 제자리에 서서 대기 오더(2, 3, 156 등)에 머문다. 재장전 검사는 오더 종류를 따지지 말고(부설 중인 132만 빼고) 반경 안의 탄창 0 벌처를 채워야 멈춰 서지 않는다.
