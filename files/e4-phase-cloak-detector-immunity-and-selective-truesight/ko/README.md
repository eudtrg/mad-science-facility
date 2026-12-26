# 고른 플레이어에게만 보이는 은폐 유닛

## 영상 설명
두 창을 나란히 띄웠다. 왼쪽은 디텍터가 없는 P1, 오른쪽은 옵저버·미사일 터렛·스캐너 스윕을 갖춘 P2다. 두 플레이어는 시야를 공유하지 않는다.

- 처음에는 P1이 디텍터 없이 가운데 은폐 다크 템플러를 또렷이 보고 마린 3기로 쏜다. P2 화면에서는 같은 다크 템플러가 일렁임으로만 보여 P2 마린은 한 발도 쏘지 못한다.
- 한 번에 뒤집으면 P1 마린 3기는 같은 프레임에 표적과 예약 명령을 잃는다. P2 화면에서는 다크 템플러가 바로 드러나 P2 마린 3기가 일제히 쏘기 시작한다.
- 잠금을 풀면 P2의 옵저버와 터렛이 평소대로 탐지하고, P1은 다시 보지 못한다.

## 개념
```
 평소: 탐지 갱신은 31프레임마다 (Secondary Order Timer 30 → 0)
   마스크 = 소유자 | 소유자의 시야 공유 | Parasite Flags | 그 플레이어들의 시야 공유
          + 주변 디텍터·스캐너 스윕 (Blind State가 0인 것만)

 커밋 틱 T  (안개 카운터가 0·1인 틱은 한 틱 미룬다)
   ② 주변 디텍터·스캐너 스윕 Blind State = 1   → 디텍터 몫이 0
      표적 Parasite Flags = 보여 줄 플레이어 M
      Visibility Status |= 0x80000000, Secondary Order Timer = 0 → 이 틱에 바로 다시 계산
        │  새 마스크 = 소유자 | M
        │  값이 바뀌었으니 엔진이 표적·예약 명령을 떼고 은폐 그림을 바꾼다
        ▼
 ③ T+1   실명과 Parasite Flags를 0으로 되돌린다
    이후  매 틱 Secondary Order Timer = 30 → 마스크가 바뀌면 커밋을 다시 한다
```

### ① 탐지 갱신의 재료 — 31프레임마다 다시 계산하는 마스크
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md), [유닛 상태와 특성 플래그](concepts/unit-flags.md)

은폐·잠복 유닛의 탐지 마스크는 평소 [Secondary Order Timer](reference.md#cunit-91)가 `30`에서 `0`에 닿을 때, 즉 31프레임마다 한 번 다시 계산되어 [Visibility Status](reference.md#cunit-e4)에 들어간다.
- 먼저 `(1 << 소유자) | 소유자의 시야 공유 | 패러사이트 마스크 | 패러사이트를 건 플레이어들의 시야 공유`를 기본값으로 잡는다. 패러사이트 마스크는 [Parasite Flags](reference.md#cunit-121)다.
- 이어 352픽셀 공간 검색으로 일반 디텍터를, [firstRevealer](reference.md#eud-628434)부터 리빌러 목록을 끝까지 돌아 스캐너 스윕을 찾는다. 리빌러 목록은 공간 검색 상자 없이 돌지만, 마지막 탐지 판정에는 거리 검사가 있다.
- 각 디텍터는 [Units.dat - Advanced Flags](reference.md#eud-664080)의 디텍터 비트(`0x8000`)가 있고 [Blind State](reference.md#cunit-123)가 `0`(실명 아님)일 때만 탐지 비트를 더한다.

### ② 커밋 틱 — 디텍터를 한 틱 눈멀게 하고 마스크를 갈아 끼운다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

커밋 틱 `T`에는 세 가지를 한꺼번에 한다.
- [First Unit Pointer](reference.md#eud-628430)부터 활성 목록을 돌며 표적과 X·Y 차이가 각각 384픽셀 이하인 디텍터를, 리빌러 목록에서는 스캐너 스윕 같은 디텍터를 골라 [Blind State](reference.md#cunit-123)를 `1`로 둔다. 둘을 합쳐 최대 64기까지 담는다. 이 틱의 디텍터 몫은 0이 된다.
- 표적의 [Parasite Flags](reference.md#cunit-121)에 보여 줄 플레이어 비트 `M`을 넣는다.
- [Visibility Status](reference.md#cunit-e4)에 `0x80000000`을 OR로 써서 일부러 이전 값과 다르게 만들고, [Secondary Order Timer](reference.md#cunit-91)를 `0`으로 두어 갱신을 바로 깨운다.

새 마스크는 `소유자 | M`이다. 이전 값과 달라졌으므로 엔진이 스스로 모든 클라이언트에서 그 유닛을 노리던 공격 표적과 Shift 예약 명령을 떼어 내고, HD·SD 은폐 그림도 바로 바꾼다.

```eps
function executeCommitNow() {
    restoreBlinded();                       // 지난 실명 되돌리기
    blindNearbyDetectors(lockUnit);         // 주변 디텍터·스캐너 스윕 Blind State = 1
    bwrite(lockUnit + 0x121, wantMask & 0xFF);              // Parasite Flags = M
    dwwrite(lockUnit + 0xE4,
        (dwread(lockUnit + 0xE4) & 0xFF) | 0x80000000);     // Visibility Status 강제 변경
    bwrite(lockUnit + 0x91, 0);             // Secondary Order Timer: 바로 다시 계산
    phaseState = 2;
}
```

### ③ 안개 틱 피하기와 잠금 — 흔적 없이 고정한다
안개 재계산은 [Fog of War Update Counter](reference.md#eud-51ce98)가 `1`인 틱에 돈다. 그 틱에 디텍터가 실명이면 디텍터의 지형 시야가 2칸으로 줄어 깜빡일 수 있다. 그래서 카운터가 `0`이나 `1`인 틱에는 커밋을 한 틱 미룬다.
- `T+1`에는 모든 디텍터의 [Blind State](reference.md#cunit-123)와 표적의 [Parasite Flags](reference.md#cunit-121)를 `0`으로 되돌린다. 시야 깜빡임이나 패러사이트 표시가 남지 않는다.
- 그 뒤로는 매 틱 [Secondary Order Timer](reference.md#cunit-91)를 `30`으로 고정한다. 엔진이 300프레임마다 모든 유닛의 이 타이머를 다시 나눠 주고, 그때 `0`을 받은 유닛은 그 프레임에 갱신되어 둘레 디텍터의 비트가 들어간다. 매 틱 [Visibility Status](reference.md#cunit-e4)가 정한 값인지 보고 다르면 커밋을 다시 한다.
- 잠금을 풀 때는 패러사이트를 `0`으로 두고, 다시 `0x80000000`을 OR로 쓰고 타이머를 `0`으로 둔다. 평소 디텍터 탐지가 바로 다시 계산되고 31프레임 주기로 돌아간다.

```eps
// 매 틱 맨 앞에서 호출
if (phaseState == 1) {                      // 미뤄 둔 커밋
    if (dwread(0x51CE98) > 1) executeCommitNow();
} else if (phaseState == 2) {               // T+1: 흔적 지우기
    restoreBlinded();
    bwrite(lockUnit + 0x121, 0);
    bwrite(lockUnit + 0x91, 30);
    phaseState = 3;
} else {                                    // 잠금 유지
    bwrite(lockUnit + 0x91, 30);
}
```

## 주의 사항
- **시야를 공유하지 않는 플레이어끼리만 갈라진다.** 갱신이 `M`에 든 플레이어의 시야 공유까지 OR로 합치므로, 시야를 공유하는 동맹 사이에서는 한쪽에만 보이게 나눌 수 없다. 팀 시야 공유가 켜진 맵이라면 시작할 때 `RunAIScript`의 "Turn OFF Shared Vision" 스크립트로 먼저 시야를 떼어 놓는다.
- **안개 틱 미루기와 다음 틱 복원을 빼먹지 않는다.** 커밋 직전 [Fog of War Update Counter](reference.md#eud-51ce98)가 `1` 이하이면 반드시 한 틱 미뤄야 디텍터 시야가 깜빡이거나 임시 패러사이트로 안개가 새지 않는다. 커밋 다음 틱에는 실명과 [Parasite Flags](reference.md#cunit-121)를 바로 `0`으로 되돌린다.
- **실명은 한 번에 64기까지다.** 커밋 틱에 표적 근처의 디텍터와 리빌러 목록 디텍터가 합쳐 64기를 넘으면 넘친 디텍터는 실명이 안 걸려 탐지 비트를 더한다.
- **Visibility Status는 4바이트 정렬로만 쓴다.** 바로 앞 [Resource Type](reference.md#cunit-e0)은 건드리지 않는다. 정식 은폐나 잠복 상태([Status Flags](reference.md#cunit-dc)의 `0x300`)인 살아 있는 유닛에만 쓴다.
- **로컬 입력은 따로 막는다.** 핵심 기법은 전역 표와 더미 유닛 없이 유닛 칸만 동기 구간에서 바꾸므로 방이 갈리지 않는다. 다만 체험용 키 입력처럼 로컬 [Virtual Key Array](reference.md#eud-596a18)를 읽는 부분은 여러 명일 때 돌지 않게 인원 수로 막는다.
