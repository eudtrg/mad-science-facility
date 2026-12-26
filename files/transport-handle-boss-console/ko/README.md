# 안개 속 보스를 불러오는 보급고 콘솔

## 영상 설명
- 서쪽 보급고를 고르면 아래 상태창에 동쪽 검은 안개 속 무적 적 보스 8기(울트라리스크 2, 리버 2, 아콘 2, 다크 아콘 1, 시즈 탱크 1)의 그림과 체력 색이 뜬다. P1은 그쪽을 한 번도 밝힌 적이 없다.
- `[U]`를 누르면 8기가 같은 순간 가운데 파일런 주위로 순간이동한다. 시즈 탱크는 포탑까지 같이 온다.
- `[J]`로 다시 안개 속에 흩어 놓고 `[U]`를 누르면 또 끌려온다. 몇 번이고 반복된다.
- `[K]`로 보급고를 부수면 무적인 보스 8기가 같은 프레임에 모두 죽는다.

## 개념
```
 ① 보급고에 벙커 화면 ── 수용량 8, 벙커의 상태창 줄과 버튼 줄을 보급고 줄에 복사한다
 ② 핸들 심기         ── 더미 마린 8기를 정식 탑승시킨 뒤 탑승 비트만 끄고 지운다
        │               보급고의 탑승 칸 8개에 (유닛 칸 번호 + 세대) 핸들이 남는다
        ▼ 같은 트리거 틱에
 ③ 빈 칸에 보스 넣기  ── 빈 목록은 나중에 돌려받은 칸부터 내주므로 방금 비운 8칸에 보스가 들어간다
        │               생성 때 +1된 세대 번호를 −1로 되돌리면 핸들과 맞는다
        ▼
 ④ 건물 하차 경로    ── [U]: 8칸을 한 틱에 돌며 각 보스의 앵커 건물 주위로 순간이동
                       보급고 파괴: 8칸의 살아 있는 보스를 무적 검사 없이 즉사
```

### ① 보급고에 벙커 화면 — 상태창과 하차 버튼을 옮겨 붙인다
→ 개념 카드: [명령 카드](concepts/button-set.md)

모두 맵 시작 때 한 번 쓰는 전역 표다.
- 보급고(`109`)의 [Units.dat - Transport Space Provided](reference.md#eud-660988)를 `8`로 둔다.
- 벙커(`125`)의 [Unit Information](reference.md#eud-5193a0) 12바이트 줄(상태창 검사·그리기)을 보급고 줄에 복사하면 보급고 아래에 8칸 수송 그림 상태창이 뜬다.
- 벙커의 [s_button Offset](reference.md#eud-5187e8) 줄을 보급고 줄에 복사하면 명령 카드에 `[U]` 전체 하차 버튼이 생긴다. [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써 지금 카드를 바로 다시 그린다.
- 묶을 보스 종류(울트라리스크 `39`, 리버 `83`, 아콘 `68`, 다크 아콘 `63`, 시즈 탱크 `5`)의 [Units.dat - Transport Space Required](reference.md#eud-664410)를 원판 `4`에서 `1`로 낮춘다. 여덟 칸 합이 8을 넘지 않게 하기 위해서다.

```eps
bwrite(0x660988 + 109, 8);               // Transport Space Provided: 보급고 8칸
bwrite(0x664410 + 39, 1);                // Transport Space Required: 울트라리스크 1칸 (다른 보스도 같게)
const uiDst = 0x5193A0 + 109 * 12;       // 전역 Unit Information 표의 보급고 줄
const uiSrc = 0x5193A0 + 125 * 12;       // 벙커 줄
dwwrite(uiDst, dwread(uiSrc)); dwwrite(uiDst + 4, dwread(uiSrc + 4)); dwwrite(uiDst + 8, dwread(uiSrc + 8));
const btDst = 0x5187E8 + 109 * 12;       // 전역 s_button Offset 표의 보급고 줄
const btSrc = 0x5187E8 + 125 * 12;       // 벙커 줄
dwwrite(btDst, dwread(btSrc)); dwwrite(btDst + 4, dwread(btSrc + 4)); dwwrite(btDst + 8, dwread(btSrc + 8));
SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF); // Current Button Set: 카드 다시 그리기
```

### ② 핸들 심기 — 정식 탑승으로 탑승 칸을 채우고 남겨 둔다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

EUD로는 [Loaded Unit Index 1](reference.md#cunit-b0)부터의 탑승 칸을 직접 읽거나 쓸 수 없다. 대신 엔진이 채우게 한다.
- 더미 마린 8기의 [Order Target Unit](reference.md#cunit-5c)에 보급고를 넣고, [Main Order State](reference.md#cunit-4e)를 `0`으로, [Main Order ID](reference.md#cunit-4d)를 [Move/Enter Transport](reference.md#dat-orders-92)로 쓴다. 정식 탑승 경로라 보급고의 탑승 칸 8개에 핸들(유닛 칸 번호 + 5비트 세대 번호)이 찬다.
- 8기 모두 [Status Flags](reference.md#cunit-dc)에 `0x40`(수송선에 탐)이 켜지면, 그 비트만 끄고 `RemoveUnit`으로 지운다.
- 지울 때 하차 정리는 이 비트를 보고 바로 돌아가므로 보급고 쪽 핸들 8개는 그대로 남는다.

```eps
function detachDummyKeepHandle(dummy) {
    const st = dwread(dummy + 0xDC);       // Status Flags
    if ((st & 0x40) == 0) return 0;        // 아직 안 탔으면 기다린다
    dwwrite(dummy + 0xDC, st & 0xFFFFFFBF); // 탑승 비트만 끄기
    return 1;                              // 이어서 RemoveUnit
}
```

### ③ 빈 칸에 보스 넣기 — 같은 칸, 같은 세대로 맞춘다
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

지운 더미의 칸 8개는 [First Empty Unit](reference.md#eud-628438) 빈 목록으로 돌아간다. 8칸이 모두 비었는지([Sprite](reference.md#cunit-0c)가 `0`) 확인한 뒤, 한 트리거 틱 안에서 다음을 한다.
- 버림 유닛 1기를 먼저 만들어 지금 머리 칸을 꺼낸다. 그 뒤 보스 8기를 잇달아 만들면, 빈 목록이 나중에 돌려받은 칸부터 내주므로 방금 비운 8칸에 정확히 들어간다.
- 엔진은 생성할 때 [Uniqueness Identifier](reference.md#cunit-a5)를 `+1 (mod 32)` 올린다. 같은 틱에 `−1 (mod 32)`로 되돌리면 보급고의 핸들 8개가 살아 있는 보스 8기와 맞는다.
- 각 보스의 [Connected Unit](reference.md#cunit-80)에 순간이동 목적지가 될 앵커 건물(개활지의 파일런 `156`)을 쓴다. 앵커는 [Status Flags](reference.md#cunit-dc)의 `0x02`가 켜진 지상 건물이어야 한다. 무적으로 만들려면 `0x04000000`도 켠다.

```eps
function bindBossToConsoleSlot(boss, anchor, makeInvincible) {
    if (anchor != 0 && (dwread(anchor + 0xDC) & 0x2) == 0) return 0; // 지상 건물 앵커만
    const curSerial = bread(boss + 0xA5);
    bwrite(boss + 0xA5, (curSerial + 31) & 0x1F); // Uniqueness Identifier −1 (mod 32)
    dwwrite(boss + 0x80, anchor);                  // Connected Unit: 순간이동 목적지
    if (makeInvincible != 0) dwwrite(boss + 0xDC, dwread(boss + 0xDC) | 0x04000000);
    return 1;
}
```

### ④ 건물 하차 경로 — 한 틱에 끌어오고, 부서지면 같이 죽는다
보급고는 벙커가 아닌 건물이다([Unit Type](reference.md#cunit-64) ≠ `125`). 그래서 `[U]`로 [Unload Unit (Transport)](reference.md#dat-orders-111)을 받으면 한 기씩 내리는 수송선 경로가 아니라, 칸 `0~7`을 한 틱에 모두 도는 건물 경로를 탄다.
- 이 경로는 수송체가 아니라 각 보스의 [Connected Unit](reference.md#cunit-80) 앵커 건물 주위 좌표를 계산해, 본체와 포탑 보조 유닛을 같이 순간이동시킨다.
- 보스들은 `0x40`이 꺼져 있어서 내린 뒤에도 핸들이 지워지지 않는다. 보급고는 [Nothing 2 (Normal)](reference.md#dat-orders-23)으로 돌아가고, 다음 `[U]`에 또 끌어온다.
- 트리거로 하차를 걸 때는 보급고의 [Main Order State](reference.md#cunit-4e)와 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 쓴 뒤 오더 번호를 쓴다.
- 보급고가 죽으면 벙커 아닌 건물의 사망 정리가 칸 `0~7`의 살아 있는 유닛에게 무적을 보지 않는 즉사 처리를 직접 부른다. 무적 보스 8기가 한 틱에 모두 죽는다.
- 보스가 먼저 죽으면 하차·사망 정리가 사망 상태를 먼저 보고 그 핸들을 건너뛴다. 그 칸이 다른 유닛에게 다시 쓰이면 세대 번호가 바뀌어 핸들과 맞지 않는다.

## 주의 사항
- **탑승 공간 합은 8 이하로 둔다.** 8칸 상태창은 1칸짜리가 섞인 채 [Units.dat - Transport Space Required](reference.md#eud-664410) 합이 8을 넘으면 다른 화면 칸을 덮어쓴다. 묶을 종류는 모두 `1`로 둔다.
- **포탑 딸린 유닛은 마지막 칸에 둔다.** 시즈 탱크(`5`)는 포탑(`6`)까지 빈 칸 두 개를 쓰므로 8기 중 마지막(`7`)에 만들어야 여덟 칸이 정확히 맞고 포탑도 같이 순간이동한다.
- **세대 번호 보정은 `CreateUnit`과 같은 트리거 틱에 한다.** 틱을 넘기면 다른 생성이 끼어 칸과 세대가 어긋난다.
- **대부분의 공중 유닛은 상태창 그림이 비어 보인다.** 배틀크루저·캐리어도 공간을 1로 두면 순간이동과 즉사는 똑같이 되지만, 원판 수송 그림 파일에서 공중 유닛은 발키리(`58`)와 디바우러(`62`)만 제 그림이 있고 나머지는 `"BLANK"`로 나온다. 지상 쪽에서도 포탑, 알, 스캐럽, 시즈 모드의 에드먼드 듀크(`25`), 알다리스(`87`)는 `"BLANK"`다. 상태창까지 깔끔하게 쓰려면 그림이 있는 지상 유닛이나 발키리·디바우러를 쓴다.
- **바꾸는 표는 모든 플레이어가 같이 쓴다.** 수송 공간, 상태창 줄, 버튼 줄이 모든 플레이어의 보급고·보스 종류에 함께 걸린다. 탑승 칸·세대 번호·연결 칸은 공유 게임 상태지만 [Current Button Set](reference.md#eud-68c14c) 다시 그리기는 로컬 화면 칸이므로, 멀티플레이에서 쓸 때는 따로 확인한다.
