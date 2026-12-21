# 플레이어마다 다르게 보이는 유닛

## 영상 설명
P1과 P2 화면을 나란히 비교한다.

- 1막: 평소대로 싸운다. 두 화면 모두 적 마린이 보이고 P1 유닛이 쏜다.
- 2막: 적 마린이 P1 화면에서만 사라진다. P1 옵저버 바로 옆에 있는데도 보이지 않고 P1 유닛은 쏘지 않는데, P2 화면에서는 그대로 보인다. 연결을 끊으면 P1 화면에 다시 나타나 교전이 이어진다.
- 3막: 탐사하지 않은 검은 안개 속 적들이 모두 숨어 있다가, P1 화면에서만 대상 하나가 미니맵 점과 함께 드러난다. P2 화면은 끝까지 검은 안개다. 끄면 다시 안개 속으로 돌아간다.

## 개념
```
 ① 더미 준비      ── 시야 0타일 P8 공중 더미(카카루)를 구석에 만들고 보조 유닛 비트·1×1 크기를 켠다
        │
        ▼ 생성 순서
 ② 목록 꼬리에 두기 ── 대상을 더미보다 나중에 만들어 활성 목록에서 대상이 앞, 더미가 뒤에 오게 한다
        │
        ▼ 매 프레임 시야 갱신
 ③ 가시 마스크 복사 ── 더미의 Sub Unit에 대상을 이으면 더미가 선 1×1 타일의 시야가 대상의 가시 비트로 복사된다
        │
 ④ 샘플 타일 시야  ── 그 타일에 누구의 맵 리빌러를 두느냐로 누구에게 보일지 정한다
```

### ① 더미 준비 — 시야 0타일 공중 더미
더미는 [Kakaru (Twilight Critter)](reference.md#dat-units-94)를 쓴다. 순서가 중요하다.
- [Units.dat - Sight Range](reference.md#eud-663238)의 94번 칸을 `12`로 둔다. 엔진은 시야 값이 12 이상이면 시야 투사를 건너뛰므로 더미의 시야는 0타일이다.
- 보조 유닛 비트를 아직 켜지 않은 상태로, 구석 1타일 자리에 P8 더미 `d`를 만든다.
- 만든 직후 [Units.dat - Advanced Flags](reference.md#eud-664080) 94번에 `0x10`(보조 유닛)을 켜고, [Units.dat - Building Dimensions](reference.md#eud-662860) 94번을 `0x00010001`로 둬 1×1타일 시야만 읽게 한다.
- 더미가 돌아다니지 않게 [Main Order ID](reference.md#cunit-4d)를 `23`([Nothing 2 (Normal)](reference.md#dat-orders-23)), [Movement State](reference.md#cunit-97)를 `6`, [Flingy Top Speed](reference.md#cunit-34)를 `0`으로 묶고, [Status Flags](reference.md#cunit-dc)에 `0x04000000`(무적)을 켠다.

### ② 목록 꼬리에 두기 — 대상은 더미보다 나중에
→ 개념 카드: [유닛 연결 목록과 빈 목록](concepts/unit-lists.md)

- 맨 먼저 선두 센티넬, 곧 활성 목록 맨 앞 자리를 지키는 고정 유닛 1기(예: P1 [Protoss Observer](reference.md#dat-units-84))를 만든다.
- 새 유닛은 [First Unit Pointer](reference.md#eud-628430) 머리 바로 뒤에 끼워진다. 대상 `h`를 더미 `d`보다 나중에 만들면 목록에서 `h`가 앞, `d`가 뒤([Next Unit](reference.md#cunit-04) 쪽)에 놓인다.
- 그래서 매 프레임 `d`가 `h`의 가시 마스크를 마지막에 덮어쓴다. 새 유닛의 칸 주소는 만들기 직전 [First Empty Unit](reference.md#eud-628438)에서 읽는다.

### ③ 가시 마스크 복사 — 시야 갱신만 보조 유닛 비트를 보지 않는다
→ 개념 카드: [탑승 칸과 보조 유닛](concepts/transport-and-subunits.md)

유닛 그림의 플레이어별 8비트 가시 마스크([Visibility Flags](reference.md#csprite-0c))는 EUD로 직접 쓸 수 없다. 그런데 엔진의 시야 갱신 단계는 보조 유닛 비트를 검사하지 않고, 더미가 선 1×1타일의 시야 마스크를 더미의 [Sub Unit](reference.md#cunit-70)이 가리키는 유닛의 Visibility Flags에 그대로 복사한다.
- 반면 이동 맞춤, 오더, 애니메이션 단계는 `0x10`이 켜진 더미의 Sub Unit을 건너뛴다.
- 그래서 `d`는 구석에 선 채 `h`의 위치나 전투에 끼어들지 않고, 가시 마스크를 쓰는 화면 그리기·미니맵 점·자동 표적만 플레이어별로 갈라 놓는다.

```eps
// 매 프레임 (하이퍼 트리거)
if (bread(d + 0x4D) != 23) { bwrite(d + 0x4D, 23); bwrite(d + 0x97, 6); }
if (d != 0 && h != 0 && wread(d + 0x64) == 94
    && bread(h + 0x4D) != 0 && dwread(h + 0x08) != 0 && dwread(h + 0x0C) != 0)
    dwwrite(d + 0x70, h);      // Sub Unit = 대상: 가시 마스크 복사
else if (d != 0)
    dwwrite(d + 0x70, 0);      // 대상이 죽었으면 바로 끊기
```

### ④ 샘플 타일 시야 — 맵 리빌러로 보일 플레이어를 고른다
→ 개념 카드: [시야 공유와 안개·은폐 탐지](concepts/vision-fog.md)

더미가 선 구석 1타일에, 대상을 보여 주고 싶은 플레이어의 [Map Revealer](reference.md#dat-units-101)만 둔다.
- P2 리빌러만 두면 P1에게서 대상이 사라진다. 디텍터 바로 옆에 있어도 은폐 일렁임 없이 화면과 미니맵에서 빠지고, P1 유닛의 자동 공격 대상에서도 빠진다.
- P1 리빌러만 두면 P1에게 검은 안개 투시가 된다. 탐사하지 않은 검은 안개는 어두운 채로 남고, 대상 1기만 미니맵 점과 함께 그 위에 드러난다.
- 연결을 끊으면 다음 프레임에 원래 시야 상태로 돌아온다.

## 주의 사항
- **사망 가드를 매 프레임 돌린다.** 대상이 죽거나 그림을 잃은 채([Main Order ID](reference.md#cunit-4d)·[HP](reference.md#cunit-08)·[Sprite](reference.md#cunit-0c) 중 하나가 `0`) 연결이 한 프레임이라도 남으면 게임이 꺼진다. 하이퍼 트리거([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`)와 함께 쓴다.
- **더미 주인은 P8로 한다.** `CreateUnit`은 P1~P8만 만든다. P9~P12로 만들면 생성이 건너뛰어져 미리 읽어 둔 칸 주소가 엇갈린다. 더미가 공격받지 않게 P8은 양쪽과 동맹([Player Alliances](reference.md#game-e544))으로 둔다.
- **생성 순서와 비트를 켜는 때를 지킨다.** 센티넬 → 보조 유닛 비트 없이 더미 → 비트·크기 켜기 → 대상 순서다. 대상이 더미보다 먼저 만들어지면 마지막에 덮어쓰는 쪽이 바뀐다.
- **검은 안개 투시는 건물·자원이 아닌 유닛에만 쓴다.** 건물과 자원은 안개 잔상 그림이 새로 생긴다. HD에서는 검은 안개 조명이 유닛 본체를 어둡게 눌러 미니맵 점과 팀 색 윤곽 위주로 보일 수 있다.
- **더미 하나에 대상 하나다.** 여러 대상을 다루려면 같은 구석 타일에 더미를 대상 수만큼 겹쳐 둔다. 카카루의 Units.dat 값은 맵 전체에서 바뀌므로 맵에서 카카루를 따로 쓰지 않는다.
