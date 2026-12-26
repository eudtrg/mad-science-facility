# 느린 보스에 발을 맞추는 컴퓨터 편대

## 영상 설명
파랑 컴퓨터의 보스 아콘, 벌처 6기, 사이언스 베슬이 오른쪽 빨강 기지로 진군한다. 트리거는 유닛마다 이동 명령을 주지 않는다.

- 보스 속도를 `420`으로 낮추면 앞서 나가던 벌처가 아콘 쪽으로 되돌아와 기다린다(`Tether` 수치). 사이언스 베슬은 은폐한 적이 없어도 편대를 따라다닌다(`Detector: ESCORT`).
- 왼쪽 집결선에는 시즈 탱크 4기가 출격하지 않고 서 있다(`Gate: SEALED`).
- `[K]`로 게이트를 열면(`Gate: OPEN`) 탱크들이 바로 출격해, 속도를 `1800`으로 올려 앞장선 아콘과 함께 빨강 기지를 친다.

## 개념
```
 ① AI 공격 부대 열기  ── 컴퓨터 슬롯과 10초 문턱을 열고, AI 꼬리 버퍼로 공격 부대를 짠다
        │                start_town · start_campaign · attack_add · attack_prepare · stop
        ▼ 공격 구역에 합류
 ② 기함과 보폭 테더   ── 가장 느린 지상 유닛이 기함이 되고, 128픽셀 넘게 앞선 호위병은 기함을 기다린다
 ③ 디텍터 자동 호위   ── 대기 오더가 Patrol (Computer)인 디텍터가 공격 준비 직후 편대에 붙는다
 ④ 1바이트 출격 게이트 ── AI 분류 비트 0x01이 켜진 병과는 집결선에서 멈추고, 지우면 다음 AI 틱에 출격한다
```

### ① AI 공격 부대 열기 — 컴퓨터 AI 엔진을 깨운다
→ 개념 카드: [AI 스크립트 버퍼와 동적 실행](concepts/aiscript-buf.md)

컴퓨터 AI 메인 루프는 그 플레이어의 [Player Type](reference.md#player-08)이 `1`(컴퓨터)이고 `start_town`(`0x03`)이 켜는 플래그가 있어야 돈다. 공격 부대를 뽑는 단계는 [Elapsed Time](reference.md#game-e608)이 10초 이상일 때부터 돈다.
- [Player Type](reference.md#player-08)은 플레이어 표 안에서 플레이어마다 36바이트씩 떨어진 칸이다. 대상 플레이어(P1~P8) 칸에 `1`을 쓰고, 경과 시간이 문턱보다 작으면 `12`처럼 바로 넘긴다.
- [AIScript pointer](reference.md#eud-68c104)가 가리키는 버퍼의 꼬리에 바이트코드를 적고 `PB3F`의 시작 위치를 잠깐 빌려 `RunAIScriptAt`으로 실행한 뒤, 같은 흐름에서 원래 위치를 되돌린다.
- `start_campaign`(`0x38`)은 캠페인식 기함 선정 경로를, `attack_prepare`(`0x0D`)는 디텍터 자동 호위 경로를 연다. 기함과 호위병은 `attack_add`(`0x0C`, 수, 2바이트 유닛 종류)로 넣는다.

```eps
function launchFormationWave1(player, bossUid, escortUid, escortCnt, x, y) {
    pc = tailBase + 0x00;
    emitB(OP_START_TOWN);                // 0x03
    emitB(OP_START_CAMPAIGN);            // 0x38: 기함 선정 경로
    emitB(OP_ATTACK_CLEAR);              // 0x0B
    emitAttackAdd(1, bossUid);           // 0x0C: 보스 1기
    emitAttackAdd(escortCnt, escortUid); // 0x0C: 호위병 N기
    emitB(OP_ATTACK_PREPARE);            // 0x0D: 디텍터 호위 경로
    emitB(OP_STOP);                      // 0x24
    return runTailScriptAt(player, 0x00, x, y);
}
```

### ② 기함과 보폭 테더 — 빠른 호위병이 느린 보스를 기다린다
→ 개념 카드: [flingy](concepts/flingy.md)

공격 구역에 군사 유닛이 합류하면 엔진은 모든 멤버의 [Flingy Top Speed](reference.md#cunit-34)를 읽어 가장 느린 지상 유닛을 구역 기함으로 고른다.
- 진군 오더 [Move (Harass)](reference.md#dat-orders-158) 중 18프레임마다, 기함이 아닌 호위병이 아래 조건을 모두 만족하면 이동 대상 [Target Unit](reference.md#cunit-14)이 기함으로 바뀌어 기함 쪽으로 돌아온다.
  - 보스가 있는 구역이 개활지(60타일 이상)다.
  - 보스와 128픽셀 넘게 떨어져 있다.
  - 목표 구역 중심과 384픽셀 넘게 떨어져 있다.
- 시연의 아콘은 원판 `1280`, 벌처는 `1707`이다. 진군 직후 아콘을 `420`으로 낮추면 벌처가 계속 아콘을 기다린다.
- 진군 중에 보스의 값을 호위병보다 높이면(시연은 `1800`) 보스가 기함인 채 선두로 나선다. 보스는 256~384픽셀 떨어진 호위병이 있으면 멈춰 기다린다. 값은 게임 중에 언제든 바꿀 수 있다.

### ③ 디텍터 자동 호위 — 대기 오더 하나로 편대를 따라간다
→ 개념 카드: [현재 오더](concepts/current-order.md)

옵저버와 오버로드는 원판부터 [Units.dat - Computer Init Action](reference.md#eud-662ea0)이 `159`([Patrol (Computer)](reference.md#dat-orders-159)), [Units.dat - Computer AI Unit Type](reference.md#eud-660178)이 `3`이다. 사이언스 베슬(`9`) 같은 다른 디텍터도 이 두 값으로 맞추면 같은 호위를 받는다.
- 은폐한 적이 없어도 공격 준비 직후 첫 활성 공격 구역에 붙어 [Main Order State](reference.md#cunit-4e)가 `1`이 된다.
- 그 구역 반경 352픽셀 안을 따라다니고, 편대가 다음 구역으로 넘어가면 따라갈 대상도 엔진이 넘겨준다.

```eps
function enableAutoEscortDetector(uid) {
    bwrite(UNITS_COMP_IDLE + uid, 159); // Computer Init Action: Patrol (Computer)
    bwrite(UNITS_AI_TYPE + uid, 3);     // Computer AI Unit Type: 디텍터
    return 1;
}
```

### ④ 1바이트 출격 게이트 — 정예 부대를 집결선에 묶었다 푼다
[Units.dat - Computer AI Unit Type](reference.md#eud-660178)의 비트 `0x01`이 켜진 병과는 집결지(상태 8)로 모이더라도 모인 수로 세어지지 않아 늘 모자란 상태로 남는다. 그래서 출격 조건을 채우지 못해 집결선에서 멈춰 서며, 봉인한 동안 같은 병과가 다른 지역이나 경비에 더 있거나 생산 건물이 있으면 적어 둔 수보다 더 데려오거나 추가로 뽑는다.
- 이 비트 하나만 0으로 지우면 다음 AI 틱에 새 스크립트나 오더 없이 바로 총공격으로 넘어간다.
- 시연은 시즈 탱크(`5`)의 비트를 처음부터 켜 두고, 1파가 진군한 뒤 탱크 4기를 같은 방식으로 공격 부대에 넣는다.

```eps
function setWaveGate(uid, sealed) {
    const cur = bread(UNITS_AI_TYPE + uid);
    if (sealed != 0) bwrite(UNITS_AI_TYPE + uid, cur | 0x01); // 봉인
    else bwrite(UNITS_AI_TYPE + uid, cur & 0xFE);             // 해금 (0x02는 그대로)
    return 1;
}
```

## 주의 사항
- **쓰는 표는 맵 전체가 같이 쓴다.** [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Units.dat - Computer AI Unit Type](reference.md#eud-660178), [Elapsed Time](reference.md#game-e608), AI 꼬리 버퍼는 모든 플레이어가 공유한다. AI 분류를 바꾼 병과는 맵 안 모든 컴퓨터 플레이어의 공격 집계에 같이 영향을 받으므로, 게이트용 병과는 전용 정예 유닛으로 따로 두거나 해금 시점을 맞춰 쓴다.
- **AI 분류의 비트 `0x02`는 절대 건드리지 않는다.** 건물과 일꾼은 원판에서 이 비트가 켜져 있어 경비 AI가 붙지 않는다. 끄면 타운 없이 경비 AI가 붙어 죽거나 맞을 때 게임이 튕긴다. 게이트는 비트 `0x01`만 켜고 끈다.
- **iscript로 움직이는 유닛은 기함 자리를 가로챌 수 있다.** 아콘(원판 `1280`)·벌처(원판 `1707`)는 [Flingy Top Speed](reference.md#cunit-34)가 실제 이동 속도와 기함 순위를 함께 정한다. 시즈 탱크·마린처럼 iscript로 움직이는 유닛은 Flingy.dat 값이 `1`이지만 생성 때 걷기 애니메이션의 평균 속도(`1024`)가 이 칸에 들어가므로, 같은 구역에 섞이면 아콘보다 먼저 기함이 된다. 기함을 아콘으로 두려면 그런 유닛의 값을 `1707` 이상으로 맞춘다. 실제 이동 속도는 바뀌지 않는다.
- **출발지와 목표지 사이에 경유 구역이 있어야 편대가 출발한다.** 컴퓨터 쪽에 건물이 없으면 유닛이 있는 모든 구역이 출발지가 된다. 출발지와 목표지 사이에 빈 경유 구역이 1개 이상 있어야 집결 구역이 열린다.
- **컴퓨터 AI와 `RunAIScriptAt`은 P1~P8에서만 쓴다.** 플레이어 번호 8 이상은 부르기 전에 걸러낸다. 집결선에 묶어 둔 부대도 캠페인 기준 180초가 지나면 시간 초과로 저절로 출격할 수 있다.
