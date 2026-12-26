# 크기가 바뀌는 선택원과 체력바

## 영상 설명
왼쪽 마린·울트라리스크·배틀크루저는 크기를 바꾸는 쪽, 오른쪽 같은 3기는 원판이다. 6기를 함께 드래그 선택해 둔다.

- `[J]`: 왼쪽 마린·배틀크루저는 젤나가 사원 크기 선택원과 148픽셀 체력바를, 울트라리스크는 커맨드센터 크기 선택원과 109픽셀 체력바를 단다. 생김새와 종류는 그대로이고, 선택을 풀었다가 다시 골라도 유지된다. 화면 글씨의 150/110은 표에 적힌 설정값이다.
- `[K]`: 세 기 모두 저글링·인터셉터 크기(19픽셀)로 줄어, 커다란 울트라리스크·배틀크루저 밑에 작은 고리와 막대만 붙는다.
- `[L]`: 원판 크기(19·52·73픽셀)로 돌아온다.

## 개념
```
 ① 막힌 길            ── 선택원·체력바 크기 표는 읽기 전용, 스프라이트 번호를 직접 써도 다시 만들지 않는다
        │
        ▼ 대신
 ② flingy 1틱 바꾸기   ── 그 유닛 flingy의 스프라이트 번호를 목표 스프라이트로 잠깐 바꾼다
        │
        ▼ 같은 틱
 ③ 언버로우 상태 2 직행 ── 애니메이션·고도·충돌은 건너뛰고 선택원·체력바만 새 스프라이트 기준으로 다시 만든다
        │
        ▼ 다음 프레임
 ④ 원복과 보정         ── flingy를 되돌리고, 150프레임 타이머 재분배에 걸리면 다시 맞춘다
```

### ① 막힌 길 — 표도 번호도 직접은 안 된다
- 선택원·체력바 크기를 정하는 [Sprites.dat - HP Bar Length](reference.md#eud-665e50), [Sprites.dat - Selection Circle](reference.md#eud-665ac0), [Sprites.dat - Selection Vertical Offset](reference.md#eud-665fd8) 세 칸은 모두 읽기 전용이라 써도 무시된다.
- [Sprite ID](reference.md#csprite-08)에 직접 쓰면 `228` 이상의 번호(마린 `235`, 커맨드센터 `252`, 젤나가 사원 `497` 등 테란·건물·브루드워 112종)는 무시되고, 선택원·체력바 이미지도 다시 만들지 않는다.
- HD 화면은 지금 표의 폭과 생성 때 기록한 폭 중 작은 값을 쓰므로, 작은 유닛의 체력바는 이 방법으로 절대 넓어지지 않는다.

### ② flingy 1틱 바꾸기 — 엔진이 읽어 갈 번호를 바꿔 둔다
→ 개념 카드: [flingy](concepts/flingy.md)

언버로우 오더의 상태 2는 [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318)를 따라가 스프라이트 번호를 읽고, 엔진의 선택원·체력바 재생성을 부른다. Flingy.dat - Sprite는 2바이트 전 범위에 쓸 수 있다.
- 그 유닛 flingy의 Sprite 칸에 목표 스프라이트 번호(`130`~`516` 중 체력바 폭이 0이 아닌 것)를 써 둔다.
- 같은 flingy를 쓰는 유닛 여러 기를 같은 목표로 바꿀 때는 참조 수를 세어 마지막에 한 번만 되돌린다. 같은 flingy에 서로 다른 목표가 동시에 들어오면 대기열에 넣고 되돌린 직후 차례로 처리한다.
- 대표 목표: 사원 `497`·`220`(설정값 150, 생성 폭 148픽셀), 커맨드센터·넥서스 `252`·`211`(설정값 110, 생성 폭 109픽셀), 배틀크루저 `225`(73픽셀), 저글링·인터셉터 `159`·`193`(19픽셀).

### ③ 언버로우 상태 2 직행 — 고리와 막대만 다시 만든다
→ 개념 카드: [현재 오더](concepts/current-order.md)

[Status Flags](reference.md#cunit-dc)에 `0x1000`(이 오더를 끊지 못하게)을 켜고 `0x2000`을 꺼서 공격 중에도 1틱에 끝나게 한다. 그다음 [Main Order State](reference.md#cunit-4e) `2`, [Order Signal](reference.md#cunit-4f)에 `4`, [Order Queue Timer](reference.md#cunit-85) `0`을 쓰고 [Main Order ID](reference.md#cunit-4d)에 `118`([Unburrow](reference.md#dat-orders-118))을 쓴다.
- 상태 2로 바로 들어가면 상태 0의 일(언버로우 애니메이션 26, 고도, 충돌, 소리)을 통째로 건너뛴다.
- 주 이미지·애니메이션, [Unit Type](reference.md#cunit-64), 공중 여부는 건드리지 않고 [Sprite ID](reference.md#csprite-08)와 SD·HD 선택원·체력바·점선 고리만 새 스프라이트 기준으로 바로 다시 만든다. 체력바 폭은 생성 때 보정되어 설정값보다 1~2픽셀 좁게 나온다.
- 상태 3에서도 [Order Queue Timer](reference.md#cunit-85)를 `0`으로 써야 다음 프레임에 기본 대기 오더로(그 1틱 사이 사용자가 내린 명령이 있으면 그 명령으로) 돌아가고, 안 쓰면 9프레임 뒤에 돌아간다. 경로가 초기화되며 0이 된 [Movement State](reference.md#cunit-97)도 다음 틱에 지상·공중·건물·방어 포탑에 맞게 저절로 돌아온다.
- 애니메이션을 바꾸지 않으므로 바위(고인돌)가 생기지 않는다. 한 번 기록된 Sprite ID는 flingy를 되돌린 뒤에도 이동·공격·선택 해제 후 재선택까지 계속 남는다.

```eps
// 같은 틱에 ② flingy 바꾸기와 ③ 상태 2 직행 (1기, 참조 수 세기는 뺀 형태)
function morphRing(u, targetSprite) {
    const fid = bread(0x6644F8 + wread(u + 0x64)); // 전역 Units.dat - Graphics (Flingy ID) 표
    fidOrig[fid] = wread(0x6CA318 + fid * 2);      // 전역 Flingy.dat - Sprite 표 안 그 flingy 칸
    wwrite(0x6CA318 + fid * 2, targetSprite);      // 130~516 중 체력바 폭이 있는 번호
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFFFDFFF) | 0x1000); // Status Flags: 0x2000 끔, 0x1000 켬
    bwrite(u + 0x4E, 2);                           // Main Order State 2
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);         // Order Signal 4
    bwrite(u + 0x85, 0);                           // Order Queue Timer
    bwrite(u + 0x4D, 118);                         // Unburrow
}
```

### ④ 원복과 보정 — 150프레임 재분배를 넘긴다
엔진은 150프레임마다 모든 유닛의 [Order Queue Timer](reference.md#cunit-85)를 `0`~`7`로 다시 나눈다.
- 매 프레임 오더가 아직 `118`이고 상태가 `2`나 `3`이면 Order Queue Timer를 `0`으로 맞춘다.
- 상태 `3`으로 넘어갔거나 도중에 죽은 것을 확인하면 참조 수를 줄이고, 0이 되면 [Flingy.dat - Sprite](reference.md#eud-6ca318)를 원래 값으로 되돌린다.

## 주의 사항
- **번호는 `130`~`516` 안에서, 체력바 폭이 있는 것만 쓴다.** 선택원·체력바 생성은 Sprite ID에서 130을 뺀 값을 범위 검사 없이 쓰므로 범위 밖이면 엉뚱한 값이 체력바 폭과 선택원 번호가 되고, `517` 이상은 그 사이 새로 만들어지는 유닛이 없는 이미지 번호를 받아 위험하다. [Sprites.dat - HP Bar Length](reference.md#eud-665e50)가 0인 스프라이트 210개는 HD 체력바가 안 보이고, 장식물 `387`~`479`와 `1`~`128`은 관전자·리플레이 화면의 안개 처리에서도 예외가 생긴다.
- **위험한 상태의 유닛은 미리 거른다.** 잠복하지 않은 유닛에 [Matrix Timer](reference.md#cunit-114)·[Ensnare Timer](reference.md#cunit-116)·[Lockdown Timer](reference.md#cunit-117)·[Irradiate Timer](reference.md#cunit-118)·[Stasis Timer](reference.md#cunit-119)·[Plague Timer](reference.md#cunit-11a)·[Maelstrom Timer](reference.md#cunit-124)·[Acid Spore Count](reference.md#cunit-126) 중 하나라도 켜진 채 실행하면 기존 덧그림을 지우지 않고 새로 겹쳐 만들어 이미지 풀이 샌다([상태이상 타이머와 행동 불가 조건](concepts/status-timers.md)). 특수 스프라이트 4종(`140`, `194`, `239`, `489`)은 건물 43종과 저그 알 3종(`36`, `59`, `97`)에서 없는 애니메이션을 부른다. 잠복·탑승·미완성·행동 불가·포탑 보조 유닛·생산이나 업그레이드 중인 건물도 뺀다.
- **바꿔 둔 flingy 칸은 모든 플레이어가 같이 쓴다.** 바뀐 1프레임(150프레임 재분배와 겹치면 최대 2프레임) 동안 같은 flingy를 쓰는 유닛(마린 `0`과 레이너 마린 `20`, 배틀크루저 `12`와 영웅 4종 등)이 새로 만들어지거나 [Unit Morph](reference.md#dat-orders-42)로 변신하면 임시 스프라이트로 만들어질 수 있다. 이미 필드에 있는 유닛과 이동 물리는 영향이 없다.
- **은폐장 안에서도 깜빡이지 않는다.** 상태 2가 무료 은폐 비트를 끄지만 아비터 은폐장 안의 유닛은 그대로 은폐된 채이고(직접 켠 은폐도 유지), 그동안 고스트·레이스가 한 프레임 몫의 에너지를 쓸 뿐이다. 바꾼 직후 1틱 동안 이동 경로도 초기화된다.
- **엔진이 스프라이트를 다시 정하면 원판 크기로 돌아간다.** 저그 잠복·해제, 시즈 모드 전환, Unit Morph 변신, 저그 건물 변태 같은 일이 생기면 다시 걸어야 한다.
