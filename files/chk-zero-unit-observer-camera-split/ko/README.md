# 관전자 전용 첫 화면 스튜디오

## 영상 설명
왼쪽은 P1 창, 오른쪽은 같은 게임의 관전자 창이다. 화면 글씨는 각 창의 지금 카메라 위치와 첫 화면 위치다.

- 게임이 시작되면 P1은 커맨드 센터와 배럭이 있는 본진에서, 관전자는 맵 왼쪽 위 `(0, 0)`에 꾸며 둔 스튜디오에서 첫 화면을 맞는다.
- 두 창 모두 미니맵을 눌러 다른 곳으로 갔다가 `F2`~`F4`를 누르면, P1은 본진으로, 관전자는 스튜디오로 돌아온다.

## 개념
```
 scenario.chk: … [UNIT #1: 유닛 · Start Location …] … [UNIT 길이 0]   ← 파일 끝 8바이트
                        │                                  │
 ② UNIT #1 ─ 로컬 플레이어의 Start Location → Screen Tile Position (본진)
             임시 시작 위치 표 → Start Locations
 ③ UNIT #2 ─ 유닛 0개 → 0으로 찬 임시 표만 Start Locations에 복사 (8칸 모두 (0, 0))
        │
        ▼ 유닛 배치가 끝나면
 ④ 첫 카메라 ─┬ 플레이어 (리플레이 아님) → Screen Tile Position × 32 = 본진
              └ 관전자 · 리플레이       → 첫 사람 슬롯의 Start Locations = (0, 0)
              → 그 위치를 Saved Screen Positions F2~F4에 복사
```

### ① 같은 이름 구역은 두 번 돈다 — 파일 끝에 빈 UNIT을 붙인다
→ 개념 카드: [CHK 청크와 맵 로드 순서](concepts/chk-chunks.md)

게임을 시작할 때 엔진은 `scenario.chk`를 앞에서부터 훑어 구역을 목록에 순서대로 쌓고, 다음 구역 위치가 파일 끝을 넘으면 거기서 멈춘다. 그다음 이름별 처리기를 부르는데, 같은 이름이 두 번 있으면 처리기도 두 번 돈다.
- 붙이는 것은 `"UNIT"`과 길이 `0`, 모두 8바이트다. 정상 `UNIT`(이하 `UNIT #1`)이 먼저, 파일 끝의 빈 `UNIT`(이하 `UNIT #2`)이 나중에 처리된다.
- 맵 코드는 카메라를 한 번도 옮기지 않는다. EUD 쓰기도 없다.

```python
EMPTY_UNIT_CHUNK = b"UNIT\x00\x00\x00\x00"

def append_empty_unit_to_chk(raw: bytes) -> bytes:
    chunks, _ = _scan_chunks(raw)          # 파일 끝을 넘는 구역 앞에서 멈춘다
    parts, unit_count = [], 0
    for off, name, length in chunks:
        if name == b"UNIT":
            if length == 0:
                continue                   # 이미 붙어 있던 빈 UNIT은 지운다
            unit_count += 1
        parts.append(raw[off : off + 8 + length])
    if unit_count == 0:
        raise ValueError("유닛이 들어 있는 UNIT 청크가 없다")
    parts.append(EMPTY_UNIT_CHUNK)         # 맨 끝에 하나만 다시 붙인다
    return b"".join(parts)
```

### ② UNIT #1 — 본진 첫 화면을 정한다
`UNIT` 처리기는 0으로 채운 32바이트 임시 시작 위치 표를 만든 뒤 유닛을 하나씩 읽는다.
- Start Location을 만나면 좌표를 임시 표의 주인 칸에 적는다. 리플레이가 아니고 주인이 로컬 플레이어면, 그 본진 기준 첫 화면 타일 좌표를 [Screen Tile Position](reference.md#game-e0)에 적는다.
- 처리기 마지막에 임시 표를 [Start Locations](reference.md#game-e630)에 통째로 복사한다.

### ③ UNIT #2 — 시작 위치 표만 비운다
길이 `0`은 36바이트 단위 검사(`0 % 36 == 0`)를 통과하고, 0바이트 버퍼 요청도 1바이트로 올려 할당되므로 오류 없이 지나간다.
- 유닛 수가 0이라 유닛 순회를 통째로 건너뛴다. 첫 화면 타일과 이미 깔린 유닛은 그대로 남는다.
- 마지막 복사만 돌면서 0으로 찬 임시 표가 [Start Locations](reference.md#game-e630)를 덮어, 8명의 시작 위치가 모두 `(0, 0)`이 된다.

### ④ 첫 카메라 — 두 갈래로 나뉜다
→ 개념 카드: [로컬 분기와 멀티플레이 동기화](concepts/local-vs-sync.md)

유닛 배치가 끝나면 첫 카메라 루틴이 돈다. 갈림길은 이 창의 [Local Human ID](reference.md#eud-512688)다(플레이어 `0`~`7`, 관전자 `0x80`~`0x83`).
- 관전자가 아니고 리플레이도 아니면 [Screen Tile Position](reference.md#game-e0) 타일 좌표에 32를 곱한 픽셀 위치, 곧 본진으로 화면을 옮긴다.
- 관전자와 리플레이 재생자는 첫 사람 슬롯의 [Start Locations](reference.md#game-e630) 칸을 읽는다. 표가 모두 `(0, 0)`이라 맵 왼쪽 위에 내려앉는다.
- 루틴은 이어서 그 순간의 화면 위치를 [Saved Screen Positions](reference.md#game-180)의 `F2`~`F4` 세 칸에 복사한다. 그래서 나중에 `F2`~`F4`를 누르면 각자 처음 자리로 돌아간다.

### 대기실 미리보기는 그대로다
대기실 미니맵은 게임용과 다른 미리보기 전용 `UNIT` 파서로 시작 위치와 광물·가스 표시를 모은다. 이 파서는 `UNIT #1`에서 표시할 항목을 쌓고, 빈 `UNIT #2`에서는 읽을 유닛이 없으니 목록을 비우지 않고 바로 성공을 돌려준다. 그래서 로비에서는 원래 시작 위치 표시가 그대로 보인다.

## 주의 사항
- **활성 슬롯 종족은 저그·테란·프로토스 중 하나로 고정한다.** 사람·컴퓨터 슬롯의 `SIDE`가 `5`(User Selectable)면 UMS라도 엔진이 그 슬롯에 본진 건물과 일꾼 4기를 시작 위치 표 좌표에 만든다. 표가 `(0, 0)`이라 왼쪽 위 스튜디오에 엉뚱한 본진이 생긴다. 활성 슬롯은 모두 `0`(저그), `1`(테란), `2`(프로토스) 중 하나로 둔다.
- **파일 끝을 넘는 가짜 구역부터 떼어 낸다.** 일부 맵 보호 처리는 `scenario.chk` 끝에 파일 크기를 넘는 가짜 `ISOM` 구역을 붙인다. 그 뒤에 빈 `UNIT`을 이으면 엔진이 가짜 구역에서 읽기를 멈춰 빈 `UNIT`까지 닿지 못한다. 범위를 넘는 끝 구역을 먼저 떼고 맨 끝 8바이트에 붙인다.
- **시작 위치 표는 게임 내내 `(0, 0)`이다.** [Start Locations](reference.md#game-e630)는 모든 플레이어가 같이 쓰는 표라, 게임 중 시작 위치를 읽는 트리거나 AI 스크립트는 맵 왼쪽 위를 가리킨다. 기준점이 필요하면 로케이션을 쓴다.
- **관전자 창 글씨는 `DisplayText`로 찍는다.** 관전자는 로컬 슬롯 번호가 `0x80`~`0x83`이라 오류 줄로 찍는 `eprintf`가 관전자 화면에 뜨지 않는다. `printAt`처럼 `DisplayText`를 쓰는 출력은 뜬다.
- **스튜디오 자리에는 플레이어 진영이나 길목을 두지 않는다.** 관전자 첫 화면은 맵 왼쪽 위 한 화면 크기다. 방송용 무대나 안내 유닛을 두면 관전자는 미니맵으로 자유롭게 나갔다가 `F2`~`F4`로 돌아올 수 있다.
