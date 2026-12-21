# 하이 템플러의 스캐럽 직격 포격

## 영상 설명
- 1막: 하이 템플러가 `[T]` 사이오닉 스톰 버튼으로 파일런 벽 너머 적진을 찍자 그 자리에 스캐럽 폭발(100 피해)이 터진다.
- `[K]` 2막: 하이 템플러 쪽과 적진 양쪽에 디스럽션 웹이 깔려 있어도 포격이 나가고, 업그레이드가 붙어 125 피해가 들어간다.
- `[L]` 3막: 아군 질럿 2기와 적 마린 4기가 붙어 있는 땅을 찍는다. 마린만 쓰러지고 질럿은 멀쩡하다.

## 개념
```
 사이오닉 스톰 시전 (오더 142: 사거리 9타일 · 에너지 75 검사 통과)
        │  Orders.dat - Animation 232를 넘긴다
        ▼
 ① 확장 슬롯 232  ── 하이 템플러 스크립트의 이 자리는 useweapon 82 + sigorder 1뿐
        │             스캐럽 없이 찍은 좌표에 스캐럽 탄을 바로 만든다
        ▼
 ② 탄 생성        ── 디스럽션 웹 허용 목록 통과 · 스캐럽 피해 업그레이드 반영
        │
        ▼
 ③ 피아 판정과 복귀 ── 같은 플레이어 비표적은 안 맞음 · 단계 2에 남은 시전자를 풀어 준다
```

### ① 확장 슬롯 232 — 스톰 대신 스캐럽 탄
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md), [이미지와 iscript](concepts/iscript.md)
공통 주문 처리기는 오더 142([Use Ability (Psionic Storm)](reference.md#dat-orders-142))에서 사이오닉 스톰 사거리(9타일, 288px)와 기술 비용([Psionic Storm](reference.md#dat-techdata-19), 에너지 75)을 확인한 뒤 [Orders.dat - Animation](reference.md#eud-664d40)의 번호를 상한 검사 없이 iscript 애니메이션 번호로 넘긴다.
- 이 값을 원판 `7`에서 `232`로 바꾼다. 하이 템플러·태사다르·알다리스가 같이 쓰는 iscript `158`의 232번 자리는 프레임 전환이나 난수 호출 없이 `useweapon 82`와 `sigorder 1`만 실행하고 대기 반복으로 넘어간다.
- 그래서 스캐럽 유닛을 만들지 않고, 찍은 좌표([Order Target X](reference.md#cunit-58)·[Order Target Y](reference.md#cunit-5a))에 [Scarab](reference.md#dat-weapons-82) 탄을 바로 만든다. 탄 스크립트(`292`)는 7프레임 뒤 폭발 피해를 주고 8프레임 뒤 스스로 사라진다.
- 착탄 원형 표식은 원판에서 숨겨져 있다(보이지도 들리지도 않음). 스프라이트 `370`의 [Sprites.dat - Visible](reference.md#eud-665c48)을 `1`로 켜면 화면에 드러난다.

```eps
// 원판 2바이트를 백업해 두고 바꾼다
origOrd142Anim = bread(0x664D40 + 142);
origSpr370Vis  = bread(0x665C48 + 370);
bwrite(0x664D40 + 142, 232);  // Orders.dat - Animation: 스톰 → 스캐럽 직발 슬롯
bwrite(0x665C48 + 370, 1);    // Sprites.dat - Visible: 착탄 표식 보이기
```

### ② 탄 생성 — 웹을 뚫고 업그레이드를 먹는다
- 탄 생성기는 시전자가 디스럽션 웹 영향권([Status Flags](reference.md#cunit-dc)의 `0x8000`) 안에 있으면 허용 목록의 무기만 내보내는데, `82`가 이 목록에 들어 있다. 하이 템플러가 웹 안에 갇혀 있어도 포격이 나간다.
- 폭발 피해 계산은 무기에 연결된 업그레이드 [Scarab Damage](reference.md#dat-upgrades-35)를 그대로 읽는다. 기본 100이 1단계에서 125 일반 피해가 된다.

### ③ 피아 판정과 복귀 — 정밀 지원, 그리고 단계 2 풀기
→ 개념 카드: [현재 오더](concepts/current-order.md)
- 적 전용 범위 판정은 피격 유닛과 발사자의 플레이어 번호가 같고 직접 표적([Order Target Unit](reference.md#cunit-5c))이 아닐 때만 피해를 건너뛴다. 땅이나 적을 찍으면 붙어 있는 자기 질럿은 다치지 않는다.
- 232번 자리는 `sigorder 2`를 보내지 않아, 시전자는 발사 직후 오더 142 단계 2에 남는다. 이동·정지 명령을 주거나 45프레임 쿨다운 뒤 다시 시전하면 엔진이 공격 시작 플래그를 정리한다.
- 바로 풀려면 [Movement Flags](reference.md#cunit-20)의 `0x08`을 끄고, [Order Signal](reference.md#cunit-4f)에서 `0x01`을 빼고 `0x02`를 넣고, [Order Queue Timer](reference.md#cunit-85)를 `0`으로 쓴다. 다음 프레임에 오더 2([Guard (Normal)](reference.md#dat-orders-2))나 Shift로 예약한 오더로 넘어간다.

```eps
function releaseCasterIfDone(u) {
    if (bread(u + 0x4D) == 142 && bread(u + 0x4E) == 2) {  // 스톰 오더 단계 2에 남음
        var sig = bread(u + 0x4F);
        if ((sig & 1) != 0) {                              // 발사 뒤 sigorder 1
            bwrite(u + 0x20, bread(u + 0x20) & 0xF7);      // 공격 시작 플래그 해제
            bwrite(u + 0x4F, (sig & 0xFE) | 2);            // sigorder 2 주입
            bwrite(u + 0x85, 0);                           // 다음 프레임 바로 처리
            return 1;
        }
    }
    return 0;
}
```

## 주의 사항
- **두 칸 모두 맵 전체가 같이 쓴다.** Animation은 모든 플레이어의 사이오닉 스톰 시전에 걸린다. 스프라이트 `370`의 Visible `1`은 같은 탄 flingy `172`([White Circle (Invisible)](reference.md#dat-flingy-172))를 쓰는 무기 19종(스캐럽, 화염방사기, 워프 블레이드, 스파이더 마인, 디스럽션 웹, 스테이시스, 이레디에이트 등) 전체에 6프레임 원형 착탄 표식을 같이 보이게 한다. 원판 동작이 필요하면 백업한 값(`7`, `0`)으로 되돌리거나 표식만 끈다.
- **인페스티드 케리건은 막는다.** 원판에서 사이오닉 스톰 버튼을 가진 템플러 아닌 유일한 유닛인데, iscript `20`을 써서 232번이 유효 범위 밖으로 뛰어 게임이 꺼진다. 시전자를 하이 템플러(`67`)·태사다르(`79`)·알다리스(`87`)로 제한하고, 케리건이 나오는 맵이면 매 프레임 케리건이 오더 142에 들어가는 즉시 오더 2로 돌려 취소한다.
- **자기 유닛을 직접 찍거나 동맹 근처에 떨구면 맞는다.** 땅이나 적을 찍으면 붙어 있는 같은 플레이어의 비표적 유닛은 무사하다. 하지만 자기 유닛을 표적으로 찍거나 동맹 플레이어(P2 등) 유닛 근처에 떨구면 100~125 피해가 그대로 들어간다.
