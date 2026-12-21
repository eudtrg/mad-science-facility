# 기함에 올라타 빼앗는 다크 템플러

## 영상 설명
P1 다크 템플러 한 기와 P2 기함 두 척(왼쪽 HP 450/500, 오른쪽 HP 200/500), P2 마린 호위가 있다. 다크 템플러 명령 카드에는 감염 버튼이 있다.

- HP가 절반 넘게 남은 왼쪽 기함은 감염을 받지 않는다. 다크 템플러는 오른쪽 기함으로 달려가 안으로 들어가 사라진다.
- 기함이 그 자리에서 저그 촉수를 덮은 P1 기함으로 바뀌고, HP가 500까지 차고, 레이저로 옛 호위 마린을 쏘기 시작한다. 잠시 뒤 다크 템플러가 살아서 기함 밖으로 나온다.
- `[J]`는 남은 기함 HP를 40%로 내리고 호위를 다시 세운 2라운드, `[K]`는 두 기함 HP를 40%와 90% 사이로 바꾼다.

## 개념
```
 다크 템플러 카드 ── 퀸 버튼 배열 앞 6칸을 가리킨다 (6번째가 감염)
        │ HP 50% 아래 기함을 찍으면
        ▼
 ① 접근·잠입 오더 ── Use Ability (Infest 1) → Infest (Queen)
        │            시전자 종류를 보지 않는다 · 시전자 제한은 요구 조건 한 줄뿐
        ▼
 ② 대상 검사     ── 완성? 번호 106? HP < 최대 HP의 50%?
        │            건물인지, 공중인지는 묻지 않는다
        ▼
 ③ 형 변환       ── 번호를 130으로, 소유자를 시전자 쪽으로 · 스프라이트는 그대로
        │            촉수 덧그림, HP, 무기, 기본 오더는 130번 칸에서 온다
        ▼
 ④ 60프레임 뒤   ── 다크 템플러를 주변 빈자리로 다시 꺼낸다
```

### ① 버튼과 요구 조건 — 퀸의 감염을 다크 템플러에게 준다
→ 개념 카드: [명령 카드](concepts/button-set.md) · [요구 조건 표](concepts/unit-reqs.md)

감염 접근 오더 [Use Ability (Infest 1)](reference.md#dat-orders-27)와 잠입 오더 [Infest (Queen)](reference.md#dat-orders-29)는 시전자가 퀸인지 보지 않고, 시전 애니메이션도 틀지 않는다. 퀸 제한은 요구 조건에 적힌 `현재 유닛이 퀸(45) 또는 현재 유닛이 마트리아크(49)` 한 줄뿐이다.
- [Tech Use Req Data](reference.md#eud-514a48)의 기술 12(감염) 항목과 [Order Req Data](reference.md#eud-514cf8)의 오더 27·28([Use Ability (Infest 2)](reference.md#dat-orders-28))·29 항목에서 이 줄의 마지막 `49`를 `61`(다크 템플러)로 바꾼다. 위치를 박아 두지 말고 표를 훑어 `0xFF02 45 0xFF01 0xFF02 49` 꼴을 찾아 고친다. 이러면 버튼 보일 조건과 명령 검증을 둘 다 통과한다.
- 다크 템플러(61)의 [s_button Offset](reference.md#eud-5187e8) 줄을 버튼 수 `6`과 퀸 버튼 배열로 바꾼다. 앞 5칸(이동·정지·공격·순찰·위치 고수)은 그대로고 6번째에 감염이 붙는다. 기함(106)과 빼앗은 기함(130)은 배틀크루저 배열 앞 5칸을 쓴다. 바꾼 뒤 [Current Button Set](reference.md#eud-68c14c)에 `0xFFFF`를 써서 지금 카드를 다시 그린다.
- 감염을 쓸 플레이어의 [SC Technologies Available (0-23)](reference.md#game-dd34)과 [SC Technologies Researched (0-23)](reference.md#game-de54)의 `플레이어 × 24 + 12` 칸에 `1`을 쓴다.

```eps
// 요구 조건 [머리, 현재 유닛=퀸, 또는, 현재 유닛=마트리아크]의 마지막 칸을 다크 템플러로
for (var p = start; p < end; p += 2) {
    if (wread(p) == head && wread(p + 2) == 0xFF02 && wread(p + 4) == 45
        && wread(p + 6) == 0xFF01 && wread(p + 8) == 0xFF02) {
        const w = wread(p + 10);
        if (w == 49 || w == 61) { wwrite(p + 10, 61); return p + 10; }
    }
}
```

### ② 기함 만들기 — 감염 대상 칸을 비행 유닛으로 바꾼다
→ 개념 카드: [유닛 상태와 특성 플래그](concepts/unit-flags.md)

감염 대상 검사는 대상이 완성됐는지, 번호가 106(커맨드 센터)인지, 지금 HP가 [Units.dat - Max HP](reference.md#eud-662350) [106]의 50% 아래인지만 본다. 건물인지, 떠 있는지는 묻지 않는다.
- 106번 칸의 Max HP를 `128000`(500)으로, [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8)와 [Units.dat - Elevation Level](reference.md#eud-663150)을 배틀크루저 값(`70`, `16`)으로 바꾼다.
- [Units.dat - Advanced Flags](reference.md#eud-664080)에서 건물, 떠다니는 건물, 자원 반납, 유닛 생산 비트를 끄고 `0x4`(공중)를 켠다. 이제 106번은 배틀크루저 모습의 비행 기함으로 태어난다.
- HP 500 기준이라 450은 감염을 거부하고 200은 통과한다.

### ③ 형 변환 — 번호와 소유자만 바뀌고 몸체는 남는다
→ 개념 카드: [현재 오더](concepts/current-order.md)

다크 템플러가 기함에 닿으면 잠입 오더가 다크 템플러를 숨기고 기함에 [Building Is Being Infested](reference.md#dat-orders-15)를 건다. 이 오더는 카운터를 `3`으로 둔 뒤 네 번째 처리 때 변환한다.
- 변환은 [Units.dat - Infestation Unit](reference.md#eud-664980)에서 새 번호를 읽어 [Unit Type](reference.md#cunit-64)을 바꾸고 시전자 쪽 플레이어로 넘긴다. 이 표는 106번부터 시작하는 2바이트 표라 첫 칸에 `130`을 쓴다.
- 스프라이트는 바꾸지 않으므로 배틀크루저 몸체가 그대로 남는다. [Units.dat - Construction Animation](reference.md#eud-6610b0) [130]의 이미지 `101`(감염 촉수)이 자식 덧그림으로 붙고, [HP](reference.md#cunit-08)는 Max HP [130]인 `128000`으로 찬다.
- 변환이 끝나면 130번 칸의 기본 오더로 들어가 130번 칸 무기로 바로 적을 쏜다. 그래서 130번 칸에 배틀크루저 값을 옮긴다: [Units.dat - Ground Weapon](reference.md#eud-6636b8)·[Units.dat - Air Weapon](reference.md#eud-6616e0)(레이저), [Units.dat - Max Hits (Ground)](reference.md#eud-6645e0)·[Units.dat - Max Hits (Air)](reference.md#eud-65fc18), flingy, 높이, [Units.dat - Computer Init Action](reference.md#eud-662ea0)·[Units.dat - Human Init Action](reference.md#eud-662268)·[Units.dat - Idle Order](reference.md#eud-664898)·[Units.dat - Attack Unit Order](reference.md#eud-663320)·[Units.dat - Attack Move Order](reference.md#eud-663a50), [Units.dat - Seek Range](reference.md#eud-662db8)·[Units.dat - Sight Range](reference.md#eud-663238)·[Units.dat - Right-click Action](reference.md#eud-662098).
- 130번 칸의 Advanced Flags는 건물·떠다니는 건물 비트를 끄고 `0x4`(공중), `0x08000000`(피격 반응), `0x10000000`(자동 공격)을 켠다.

```eps
// 감염된 커맨드 센터(130) 칸을 레이저 무장 비행 기함으로
dwwrite(UNITS_OVERLAY + 130 * 4, 101);       // Construction Animation: 촉수 덧그림
dwwrite(UNITS_MAXHP   + 130 * 4, 128000);    // Max HP 500
const f = UNITS_FLAGS + 130 * 4;
dwwrite(f, (dwread(f) & 0xFFFFFFDE) | 0x4 | 0x08000000 | 0x10000000);
bwrite(UNITS_GND_WPN + 130, bread(UNITS_GND_WPN + 12)); // 배틀크루저(12) 값 복사
bwrite(UNITS_AIR_WPN + 130, bread(UNITS_AIR_WPN + 12));
bwrite(UNITS_AI_HUMAN + 130, bread(UNITS_AI_HUMAN + 12));
```

### ④ 60프레임 뒤 — 다크 템플러가 살아서 나온다
잠입 오더는 대기 타이머 60을 센 뒤 시전자 주변의 빈자리를 찾아 다크 템플러를 다시 꺼내 보이게 하고 대기로 돌려보낸다. 다크 템플러는 기함 안에서 죽지 않고, 기함을 빼앗은 쪽 병력으로 돌아온다.

## 주의 사항
- **106·130번 칸은 모든 플레이어의 커맨드 센터 칸이다.** 초기화 뒤 만들어지는 커맨드 센터는 전부 건설·생산·자원 반납을 못 하는 비행 기함이 되고, 감염된 커맨드 센터도 레이저를 단 비행 유닛이 된다. 커맨드 센터를 정상 건물로 쓰는 맵에는 그대로 넣을 수 없다.
- **다크 템플러 카드도 맵 전체가 같이 쓴다.** 모든 다크 템플러가 감염 버튼을 갖는 대신 원래 카드의 아콘 합체 버튼이 사라진다. 감염 기술은 지정한 플레이어만 받는다.
- **기함과 다크 템플러를 만들기 전에 초기화한다.** 플래그·flingy·높이는 유닛이 생길 때 읽히므로, 먼저 만든 커맨드 센터는 건물로 남는다.
- **고인돌은 생기지 않는다.** 형 변환은 생길 때 지상 건물 비트가 없던 유닛에서 작업 끝 애니메이션을 건너뛰고, 촉수 덧그림은 전체 iscript를 쓰지 않아 사격 애니메이션을 받지 않으며, 배틀크루저 본체 iscript에는 지상·공중 공격 애니메이션이 다 있다.
- **사거리를 생각해 배치한다.** 빼앗은 기함은 변환 직후 사거리 안의 적 공중 유닛도 쏜다. 감염을 거부해야 할 기함은 레이저 사거리 밖에 둔다. 충돌 상자는 커맨드 센터 크기 그대로라 실제 사거리가 몸체보다 넓게 잡힌다.
