# 표적 주위를 도는 화염 쌍고리

## 영상 설명
드라군이 울트라리스크에게 딱 한 발만 쏜다. 앞은 원판 그대로, 뒤는 이 기법을 쓴 채다.

- 원판 한 발은 울트라리스크만 맞히고, 옆의 저글링 8기는 그대로 산다.
- 기법을 쓴 한 발은 화염 탄 두 개가 되어 울트라리스크를 시계·반시계 방향으로 돈다. 드라군은 쏘자마자 뒤로 빠지고, 몰려오는 저글링 무리는 고리에 닿는 대로 쓰러진다.
- 울트라리스크가 좌우로 움직여도 고리가 그대로 따라간다. 화면 글씨는 쏜 횟수, 처치한 저글링 수, 공전한 프레임 수다.

## 개념
```
 ① 쌍발 발사      ── Damage Factor 2로 탄 두 개, Launch Spin 64로 +90°·-90° 갈라져 나간다
        │
        ▼
 ② 원 궤도        ── 유도 미사일 대역 밖 flingy는 회전이 조여지지 않아 같은 반경의 원을 그린다
        │
        ▼
 ③ 튕김 추적      ── Behavior 7은 수명을 세지 않고 매 프레임 표적 좌표를 목적지로 다시 잡는다
        │
        ▼
 ④ 2프레임 타격   ── 탄 스프라이트의 iscript가 2프레임마다 지면 잔상과 범위 피해를 되풀이한다
```

### ① 쌍발 발사 — 한 발이 좌우로 갈라진 두 발이 된다
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)
- [Weapons.dat - Damage Factor](reference.md#eud-6564e0)를 `2`로 두면 같은 프레임에 탄을 두 번 만든다.
- [Weapons.dat - Launch Spin](reference.md#eud-657888)을 `64`로 두면, 탄을 만들 때 직전 발사자와 같은 유닛이면 부호를 뒤집어 +90°와 -90°를 번갈아 더한다. 그래서 두 탄이 시계 방향과 반시계 방향으로 갈라져 궤도에 들어간다.
- 무기의 투사체는 [Weapons.dat - Graphics](reference.md#eud-656ca8)로 flingy `173`에 잇는다. [Weapons.dat - Target Flags](reference.md#eud-657998) `3`으로 지상·공중 모두 쏘게 하고, [Weapons.dat - Minimum Range](reference.md#eud-656a18) `64`로 너무 가까워서 바로 도착 판정이 나는 것을 막고, [Weapons.dat - Maximum Range](reference.md#eud-657470) `160`으로 공전 반경과 비슷한 거리에서 궤도에 들어가게 한다.

```eps
// 무기 w를 쌍고리로 바꾸는 핵심 칸
dwwrite(0x656CA8 + w * 4, fid);  // Weapons.dat - Graphics: 비미사일 flingy
bwrite(0x656670 + w, 7);         // Behavior: 튕김 (수명 없음, 표적 좌표 추적)
bwrite(0x6566F8 + w, 3);         // Effect: Splash (Enemy)
bwrite(0x6564E0 + w, 2);         // Damage Factor: 같은 프레임에 두 발
bwrite(0x657888 + w, 64);        // Launch Spin: +90°/-90° 번갈아
```

### ② 원 궤도 — 조여지지 않는 flingy
→ 개념 카드: [flingy](concepts/flingy.md)
- 유도 미사일용 flingy(`141`~`171`, `201`~`206`)는 매 프레임 회전 값이 1씩 늘어나 결국 표적 한가운데로 꽂힌다. 이 대역 밖의 flingy `173`은 이 조이기 단계를 건너뛴다.
- [Flingy.dat - Movement Control](reference.md#eud-6c9858)을 `1`로 두면 멈출 때의 감속도 생략하고 flingy 값대로 등속으로 움직인다. 프레임당 회전각(Turn Radius ÷ 2)과 [Flingy.dat - Top Speed](reference.md#eud-6c9ef8)가 둘 다 고정이라 같은 반경의 원을 계속 그린다.
- 공전 반경은 `R ≈ Top Speed ÷ (2π × (Turn Radius ÷ 2))`다. 기본값 Top Speed `3072`(프레임당 12픽셀)와 [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `8`이면 반경 약 122픽셀, 한 바퀴 64프레임이다. [Flingy.dat - Acceleration](reference.md#eud-6c9c78)도 `3072`로 두어 쏘자마자 최고 속도에 닿게 한다.
- 탄 모습은 [Flingy.dat - Sprite](reference.md#eud-6ca318)를 `510`([Subterranean Spines Hit](reference.md#dat-sprites-510))으로 둔다.

### ③ 튕김 추적 — 수명이 없는 탄
[Weapons.dat - Behavior](reference.md#eud-656670) `7`(튕김)인 탄은 첫 신호 뒤 튕김 추적 상태로 들어간다. 이 상태에서는 탄 수명을 줄이지도, 만료를 검사하지도 않고 매 프레임 표적 좌표를 목적지로 새로 잡는다.
- 그래서 쏜 유닛이 물러나도, 표적이 움직여도 트리거 계산 없이 엔진 탄 처리만으로 궤도와 추종이 이어진다.
- 표적이나 쏜 유닛이 죽으면 엔진이 마지막 좌표를 남기고 유닛 연결을 0으로 정리한다. 탄은 게임을 끄지 않고 그 자리를 계속 돌며, 소유 플레이어 기준으로 범위 피해를 이어 간다.

### ④ 2프레임 타격 — 가시 타격 스프라이트의 반복
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)
스프라이트 `510`의 주 이미지 `985`는 원판 iscript가 2프레임마다 지면 잔상(스프라이트 `511`)과 지면 범위 타격을 되풀이한다.
- 이미지 `985`의 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 `0`으로 두면 이동·튕김 애니메이션 요청(Anim 2, Anim 13)을 무시해서 반복이 끊기지 않고 바위도 생기지 않는다.
- 피해는 [Weapons.dat - Effect](reference.md#eud-6566f8) `3`(Splash (Enemy)), 반경은 [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) `28`·[Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) `32`·[Weapons.dat - Splash Outer Radius](reference.md#eud-657780) `36`, 한 번 타격의 기본 피해는 [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `15`다. [Weapons.dat - Cooldown](reference.md#eud-656fb8)은 `240`으로 길게 두어 한 발로 소환하는 용도로 쓴다.
- 무기 번호가 러커 가시(`109`)가 아니어야 한 번 맞은 유닛은 다시 안 맞는 경로를 피해서 2프레임마다 거듭 맞힌다.
- 화염 연출이 필요하면 스프라이트 `511`의 [Sprites.dat - Image](reference.md#eud-666160)를 `332`([Explosion2 (Small)](reference.md#dat-images-332))로 바꾼다. 지면 잔상이 18프레임짜리 화염 폭발로 바뀐다.

## 주의 사항
- **무기·flingy·스프라이트 표는 맵 전체가 같이 쓴다.** 시연의 드라군 무기(`66`)를 바꾸면 모든 플레이어의 같은 무기 유닛이 쌍고리를 쏜다. flingy `173`은 원판 문 장식(Left Upper Level Door)과 같은 칸이라, 그 장식을 두는 맵이면 안 쓰는 비미사일 flingy(`106`, `87`)를 쓴다. 스프라이트 `511`을 바꾸면 맵의 모든 러커 가시 겉모습도 화염 폭발이 된다(러커 피해는 그대로, 안 바꾸면 원판 겉모습).
- **Turn Radius는 `2` 이상으로 둔다.** `0`이면 가까워질 때 0으로 나누어 게임이 꺼지고, `1`이면 회전각이 0이라 탄이 곧게 날아가 버린다.
- **Effect는 처리되는 값만 쓰고 무기 `109`는 뺀다.** `19`·`20`·`23`이나 25 이상이면 게임이 꺼진다. `109`는 한 번만 맞히는 경로를 탄다. Splash (Enemy)는 쏜 플레이어의 유닛만 빼므로 다른 플레이어의 동맹 유닛도 맞는다.
- **탄 칸을 계속 차지한다.** 수명이 없어서 한 번 쏠 때마다 탄 칸 100개 중 2개를 계속 쓴다. 표적이 반경보다 멀리 한 방향으로 곧게 달려 탄과 도착 거리(Top Speed ÷ 256) 안으로 겹치면 일찍 도착 판정이 나서 사라질 수 있다. 지면 잔상은 걸을 수 있는 지형 위에만 그려지지만 범위 피해는 지형과 상관없이 들어간다.
- **이미지 `985`의 Use Full Iscript는 `0`으로 유지한다.** 바꾸면 공전 중에 바위가 생긴다. 지면 잔상 이미지를 바꿀 때는 Anim 0이 `end`로 끝나는 이미지(`332`, `961` 등)만 쓴다.
