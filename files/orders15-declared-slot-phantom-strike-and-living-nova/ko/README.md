# 멀리 닿는 근접 일격과 살아남는 자폭

## 영상 설명
- 1막: 인페스티드 케리건이 원판 `[E]`(인스네어 버튼)로 멀리 떠 있는 레이스와 다크 스웜 속 아콘을 찍는다. 투사체 없이 바로 50 피해가 들어간다.
- 2막: 질럿이 9타일 밖 공중 표적에 16 피해 2연타를 넣고, 붙어 있는 마린에게는 원판 평타를 그대로 친다.
- 3막: 감염된 테란이 체력 60/60을 그대로 지닌 채 발밑에서 500 피해 폭발을 두 번 연달아 터뜨린다.

## 개념
```
 주문 오더 ── 사거리·방향 검사 통과 → 에너지 차감 → Orders.dat - Animation 번호를 스프라이트에 넘김
                │
                ├─ 슬롯 5 (GndAttkRpt)     ① 근접 공격 attackmelee가 표적 포인터로 바로 피해
                │
                ├─ 무기 표적 검사 없는 오더  ② 질럿용 공용 오더 + Energy Technology 44
                │
                └─ 슬롯 13 (SpecialState1) ③ 감염된 테란이 자폭 무기를 발밑에 만들고 살아남음
```

### ① 슬롯 5 — 주문 대신 근접 공격이 나간다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md), [이미지와 iscript](concepts/iscript.md)
공통 주문 오더는 사거리와 방향 조건을 통과하면 에너지를 깎은 직후 [Orders.dat - Animation](reference.md#eud-664d40)의 번호를 유닛 스프라이트에 넘긴다.
- 슬롯 `5`(GndAttkRpt)를 받으면 공격 중이 아닌 유닛은 자동으로 슬롯 `2`(GndAttkInit)로 들어가, 원래 주문 시전을 건너뛰고 근접 공격 명령 `attackmelee`를 실행한다.
- `attackmelee`는 [Order Target Unit](reference.md#cunit-5c)이 있는지, 그리고 공격자가 잠복한 럴커인지와 환상인지만 본다. 대상이 공중인지, 거리가 얼마인지, 무기 표적 플래그, 다크 스웜, 디스럽션 웹, 고저차 명중 확률은 보지 않고 바로 피해를 준다.
- 케리건: 오더 146([Use Ability (Ensnare)](reference.md#dat-orders-146))의 Animation을 `5`로 바꾸는 1바이트면 원판 `[E]`가 히트스캔 일격이 된다. 쓰려면 그 플레이어의 인스네어([Ensnare](reference.md#dat-techdata-17))를 [SC Technologies Available (0-23)](reference.md#game-dd34)와 [SC Technologies Researched (0-23)](reference.md#game-de54)의 `플레이어 × 24 + 17` 칸에서 켜 둔다.

```eps
// 애니메이션 번호는 원판 선언 슬롯(0~27)만 쓰게 막는다
function setDeclaredOrderAnim(ord, anim) {
    if (ord >= 189) return 0;
    if (anim > 27) return 0;
    bwrite(0x664D40 + ord, anim);  // Orders.dat - Animation
    return 1;
}
setDeclaredOrderAnim(146, 5);      // 케리건 [E] → GndAttkRpt
```

### ② 질럿용 공용 오더 — 무기 표적 검사가 없는 오더 고르기
- 무기 표적 검사가 켜진 주문 오더(예: 락다운)는 무기 표적 조건이 유기체 공중 표적을 거부한다.
- 무기 표적 검사가 꺼진 오더 144([Use Ability (Plague)](reference.md#dat-orders-144), 사거리 9타일)에 Animation `5`와 [Orders.dat - Energy Technology](reference.md#eud-664e00) `44`(기술 없음)를 주면 무기 표적 검사와 주문 조건 검사를 모두 건너뛴다. 질럿의 2연타 근접 공격이 공중·지상 표적 어디든 그대로 들어간다.
- 질럿에는 이 버튼이 없으므로 트리거로 살아 있는 적 표적을 확인한 뒤 오더를 건다. 근접전에서는 원판 평타가 그대로다.

### ③ 슬롯 13 — 죽지 않는 자폭
→ 개념 카드: [현재 오더](concepts/current-order.md)
오더 113([Use Ability (Yamato Gun)](reference.md#dat-orders-113))에 Animation `13`과 Energy Technology `44`를 준다.
- 감염된 테란의 선언 슬롯 `13`(SpecialState1)은 자폭 사망 절차 대신 자폭 무기([Suicide (Infested Terran)](reference.md#dat-weapons-54))를 시전자 발밑에 만들고 폭발 이펙트와 `sigorder 1`만 실행한다.
- 범위 피해 처리는 탄을 쏜 유닛과 같은 시전자 본인을 피해 대상에서 뺀다. 그래서 감염된 테란은 체력을 잃지 않고 살아남는다.
- 다만 슬롯 `13`은 공격 반복 복귀 명령과 완료 신호 `2`를 보내지 않는다. 폭발 직후 [Movement Flags](reference.md#cunit-20)의 `0x08`을 내리고 [Order Signal](reference.md#cunit-4f)에서 `0x01`을 빼고 `0x02`를 넣어야 다음 시전이 막히지 않는다. 매 프레임 아래 함수를 부른다.

```eps
function finishLivingNova(u) {
    if (bread(u + 0x4D) != 113) return 0;  // Use Ability (Yamato Gun) 중
    if (bread(u + 0x4E) != 2) return 0;
    var sig = bread(u + 0x4F);
    if ((sig & 1) == 0) return 0;          // 폭발 뒤 sigorder 1을 받았을 때
    bwrite(u + 0x20, bread(u + 0x20) & 0xF7);  // Movement Flags 0x08 해제
    bwrite(u + 0x4F, (sig & 0xFE) | 2);        // 완료 신호 2 전달
    return 1;
}
```

## 주의 사항
- **오더 표는 맵 전체가 같이 쓴다.** Animation과 Energy Technology는 모든 플레이어와 그 오더를 쓰는 유닛 종류 전체에 걸린다. 오더 146을 바꾸면 퀸이 인스네어를 쓸 때마다 시전한 자리에 바위가 남고 탄 칸도 하나씩 줄어, 100칸이 다 차면 맵 전체에서 새 탄이 나오지 않는다(게임은 꺼지지 않음). 144는 디파일러 플레이그를, 113은 배틀크루저 야마토 포를 대신한다. 원래 동작이 필요하면 백업해 둔 5바이트를 되돌린다.
- **애니메이션 번호는 선언된 슬롯 `0`~`27`만 쓴다.** 엔진은 이 번호의 상한을 검사하지 않는다. 선언되지 않은 슬롯의 결과는 스크립트와 번호마다 다르고, 감염된 테란의 슬롯 `145`는 바로 게임이 꺼진다. 위 함수처럼 27 이하만 쓰게 막는다.
- **근접 일격은 적 유닛을 직접 찍어야 한다.** 빈 땅을 찍으면 Order Target Unit이 0이라 피해 0으로 소모되고, 아군 유닛을 찍으면 아군이 그대로 맞는다.
- **노바는 발밑 60px 안에서만 맞고 아군도 맞는다.** 안쪽 20px 500, 중간 40px 250, 바깥 60px 125 피해다. 멀리 있는 표적에 시전하면 발밑에서 헛폭발해 피해가 0이다. 반경 안의 아군 지상 유닛도 500 피해를 받으므로 아군은 60px 밖으로 떨어뜨린다.
