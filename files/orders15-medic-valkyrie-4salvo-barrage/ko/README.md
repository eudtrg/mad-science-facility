# 메딕 옵티컬 플레어 4연발 포격

## 영상 설명
- 1막: 메딕이 평소처럼 치유를 마친 뒤 `[F]`로 9타일 밖 아콘을 찍자 시즈 쇼크 캐논이 4발 연달아 꽂혀 실드가 280 깎인다. 우클릭 이동 한 번에 다시 자동 치유로 돌아간다.
- `[K]` 2막: 40px 코앞의 아콘에도 최소 사거리와 상관없이 4발이 들어간다.
- `[L]` 3막: 무기를 야마토 포로 바꿔 공중 히페리온을 4발로 떨어뜨린다. 옆의 아군 마린은 다치지 않는다.

## 개념
```
 메딕 [F] 옵티컬 플레어 (오더 185: 에너지 75 차감)
        │  Orders.dat - Animation 161을 넘긴다
        ▼
 ① 숨은 4연발 구간 ── 메딕 스크립트 안의 공중 공격 구간: 공중 무기 발사 + 10프레임 대기 × 4
        │
        ▼
 ② 공중 무기 칸     ── Units.dat - Air Weapon을 그대로 쏜다: 최소 사거리·쿨다운 검사 없음
        │
        ▼
 ③ 평소 동작 보존   ── 공격 명령은 치유 이동으로 바뀌고, 포격 뒤 호버 대기는 명령 한 번에 풀린다
```

### ① 숨은 4연발 구간 — 메딕 스크립트 속 공중 공격
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md), [이미지와 iscript](concepts/iscript.md)
메딕이 `[F]`로 옵티컬 플레어(오더 185, [Use Ability (Optical Flare)](reference.md#dat-orders-185))를 시전하면 엔진은 에너지 75를 깎은 뒤 [Orders.dat - Animation](reference.md#eud-664d40)의 애니메이션 번호를 재생한다.
- 이 값을 원판 `7`에서 `161`로 바꾼다. 메딕 원판 스크립트(`360`) 안에 들어 있는 발키리식 4연발 공중 공격 구간이 그대로 돈다: `wait 1` → 차단 불가 시작 → 공중 무기 발사와 10프레임 대기 4번 → 차단 불가 끝 → 호버 반복. 포격은 모두 41프레임이다.
- 옵티컬 플레어([Optical Flare](reference.md#dat-techdata-30))는 브루드 워 기술 30이다. 쓸 플레이어에게 [BW Technologies Available (24-43)](reference.md#game-ff60)와 [BW Technologies Researched (24-43)](reference.md#game-10050) 두 표의 `플레이어 × 20 + 6` 칸을 모두 `1`로 쓴다.

```eps
function enableMedicBarrage(weaponId) {
    if (isSafeBarrageWeapon(weaponId) == 0) return 0;
    if (saved == 0) {                               // 원판 7, 130 백업
        origOrderAnim = bread(0x664D40 + 185);
        origAirWeapon = bread(0x6616E0 + 34);
        saved = 1;
    }
    bwrite(0x664D40 + 185, 161);       // Orders.dat - Animation: 4연발 구간
    bwrite(0x6616E0 + 34, weaponId);   // Units.dat - Air Weapon: 쏠 무기
    return 1;
}
```

### ② 공중 무기 칸 — 검사 없이 바로 쏜다
- 스크립트의 공중 무기 발사 명령은 메딕([Terran Medic](reference.md#dat-units-34))의 [Units.dat - Air Weapon](reference.md#eud-6616e0)(원판 `130`, 없음)에서 무기 번호를 읽어 곧장 탄 생성기로 넘긴다. 무기의 최소 사거리(시즈 쇼크 캐논 64px)나 재공격 대기(75프레임)를 보지 않는다.
- 발사마다 직전에 표적 포인터가 0인지 먼저 확인한다. 1~3발째에 적이 죽으면 남은 발은 게임이 꺼지거나 유령 탄이 생기지 않고 조용히 생략된다.
- 무기는 실행 중에 1바이트로 바꾼다: [Arclite Shock Cannon (Normal)](reference.md#dat-weapons-27) 70 × 4 = 280, [Arclite Shock Cannon (Edmund Duke)](reference.md#dat-weapons-28) 150 × 4 = 600, [Yamato Gun](reference.md#dat-weapons-30) 260 × 4 = 1,040(지상·공중 겸용, 한 대상만 맞혀 아군 오폭 없음).

### ③ 평소 동작 보존 — 치유병으로 남는다
→ 개념 카드: [현재 오더](concepts/current-order.md)
- 엔진의 명령 해석기는 메딕에게 들어오는 공격(오더 8, [Attack](reference.md#dat-orders-8))과 어택땅(오더 14, [Attack Move](reference.md#dat-orders-14))을 치유 이동(오더 177, [Move (Medic)](reference.md#dat-orders-177))으로 바꿔 넣는다. 그래서 평소 조작으로는 없는 공격 애니메이션에 들어가지 않는다.
- 41프레임 포격 뒤에는 완료 신호가 없어 0~2px 위아래로 흔들리는 호버 대기에 머문다. 이 흔들림은 동기 난수를 쓰므로 멀티플레이 동기는 유지된다.
- 이동·정지·치유·재시전 명령이 들어오면 엔진이 잠금을 풀고 평소 치유로 돌아간다.

## 주의 사항
- **두 칸은 모든 플레이어의 메딕이 같이 쓴다.** Animation과 Air Weapon은 전역 표라, 바꾼 동안에는 모든 플레이어의 모든 메딕과 옵티컬 플레어에 함께 걸린다. 원판으로 되돌리려면 백업한 `7`, `130`을 다시 쓴다.
- **[Weapons.dat - Behavior](reference.md#eud-656670)가 `5`인 무기는 쓰지 않는다.** 감염된 테란 자폭(`54`), 스캐럽(`82`) 같은 무기는 탄 생성기가 메딕 발밑에서 터뜨린다. 무기를 바꿀 때는 Behavior `5`를 거르고 허용 목록(`27`, `28`, `30`, `46`, `57`)만 쓴다.
- **무기마다 대공·범위 성질이 다르다.** 시즈 쇼크 캐논과 듀크 쇼크 캐논은 지상 전용이라 공중 표적에는 피해가 0이다. 방사형 범위라서 시전한 메딕은 빼지만 반경 40px 안의 다른 아군은 맞는다. 대공 포격이나 아군과 붙은 교전에서는 야마토 포를 쓴다.
- **트리거로 메딕에게 오더 10을 넣지 않는다.** 평소 조작은 안전하지만, [Attack Unit (Normal)](reference.md#dat-orders-10)을 억지로 넣으면 선언되지 않은 공중 공격 자리로 가서 바위가 생긴다.
- **포격 뒤에는 명령 한 번, 그리고 공중 위협 판정.** 41프레임 포격 직후에는 이동이나 정지 명령을 한 번 줘야 자동 치유로 돌아간다. Air Weapon이 `130`이 아닌 동안 적 공중 유닛은 메딕을 무장한 위협으로 보고, 메딕은 공중에서 맞아도 자동으로 도망가지 않는다.
