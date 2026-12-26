# 날아가는 길을 따라 터지는 EMP

## 영상 설명
북쪽 데크의 사이언스 베슬(EMP), 퀸(인스네어), 뮤탈리스크(글레이브 웜)가 우주 공허 너머 남쪽 데크를 향해 쏜다. 길목마다 무기를 뺀 P2 아콘(북쪽 데크), 스카웃(공허 위), 아콘(남쪽 데크)이 서 있다.

- 앞 장면(`[1/2]`): 원판 그대로면 남쪽에 떨어진 자리의 표적만 맞는다.
- 뒤 장면(`[2/2]`): 같은 세 발이 날아가는 길을 따라 데크 위에서는 화염 기둥이 줄지어 솟고, 공허 위에서는 끊겼다가 남쪽 데크에서 다시 이어진다. 북쪽 아콘, 공허 위 스카웃, 남쪽 아콘이 모두 EMP·인스네어·피해를 입는다.

## 개념
```
 탄 이미지 (EMP 554 · 인스네어 516 · 글레이브 웜 511)
   Images.dat - Use Full Iscript = 0     ← 먼저
   Images.dat - Iscript ID      = 395    ← 원판 럴커 가시 탄 스크립트
        │ 날아가는 동안 2프레임마다
        ├─▶ ② grdsprol 511 ── 걸을 수 있는 땅 위에서만 잔상 (→ 화염 기둥 332)
        └─▶ ② dogrddamage  ── 지형 검사 없이 지금 자리에 무기 효과, 탄은 그대로
                  │
                  ▼ 효과 종류
 ③ 2·3·5·8·10·24    → 탄의 지금 좌표에서 터져 길 전체에 깔린다
    11·12·13·17·22  → 마지막 표적 좌표만 써서 융단이 안 된다
```

### ① 395번 스크립트 — 날아가는 동안 2프레임마다 터진다
→ 개념 카드: [이미지와 iscript](concepts/iscript.md)
- 395번은 원판 럴커 가시 탄의 스크립트다. `Init`(애니 0)은 1프레임 뒤 `sigorder 1`로 비행을 시작하고, 그 뒤 2프레임마다 `grdsprol 511`과 `dogrddamage`를 끝없이 반복한다.
- 탄이 목표에 닿거나 수명이 다하면 엔진이 상태 5와 `Death`(애니 1)로 넘긴다. 마지막 폭발과 자식 이미지 530(20프레임 뒤 끝남)을 남기고 탄 칸을 정상적으로 돌려준다.
- 탄 이미지의 [Images.dat - Iscript ID](reference.md#eud-66ec48)를 `395`로 바꾸기 전에 [Images.dat - Use Full Iscript](reference.md#eud-66d4d8)를 먼저 `0`으로 쓴다. 원판 탄 이미지 554(EMP)·516(인스네어)·511(글레이브 웜)은 모두 `1`인데 395번에는 애니 0, 1, 2만 있다(튕김 애니 13은 없고, 14는 명령 중간을 가리킨다). `0`으로 두면 엔진이 `Init`과 `Death` 말고는 애니메이션 전환을 막아서, 튕김이나 비행 상태가 바뀔 때 고인돌이 생기거나 스크립트가 깨지지 않는다.
- 탄 이미지는 무기의 [Weapons.dat - Graphics](reference.md#eud-656ca8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) → [Sprites.dat - Image](reference.md#eud-666160) 순으로 찾는다. 날아가는 탄 동작(`0`, `1`, `7`, `8`, `9`)인 무기만 받는다.

```eps
function resolveSafeBulletImage(w) {
    if (w >= 130 || w == 109) return 0xFFFF;              // 럴커 무기 제외
    const beh = bread(WEP_BEHAVIOR + w);
    if (beh != 0 && beh != 1 && beh != 7 && beh != 8 && beh != 9) return 0xFFFF;
    const fid = dwread(WEP_FLINGY + w * 4);               // 무기 → flingy
    if (fid == 0 || fid > 208) return 0xFFFF;
    const sp = wread(FLINGY_SPRITE + fid * 2);            // flingy → 스프라이트
    if (sp > 516) return 0xFFFF;
    const img = wread(SPRITES_IMG + sp * 2);              // 스프라이트 → 이미지
    if (img == 0 || img > 998 || img == 523) return 0xFFFF; // 공용 이미지 제외
    return img;
}
```

### ② 지형 판정이 갈린 두 명령 — 화염은 땅에서만, 효과는 어디서나
- `grdsprol 511`은 지금 탄 좌표가 맵 경계, 타일과 8×8 미니타일의 보행 비트, 지형 윤곽 충돌 검사를 모두 통과할 때만 스프라이트 511 잔상을 만든다.
- `dogrddamage`는 일반 탄 피해 명령 `domissiledmg`와 같은 입구를 쓰는데, 지형 검사를 하지 않고 탄도 없애지 않는다.
- 그래서 우주 공허나 물 위를 지날 때는 화염 기둥만 멈추고, EMP·인스네어(구름 스프라이트 364 포함)·스플래시는 계속 터져 공허 위 공중 유닛에도 그대로 걸린다.
- 잔상 모양은 스프라이트 511의 [Sprites.dat - Image](reference.md#eud-666160)를 `332`(화염 기둥)로 바꿔 고른다.

### ③ 길 전체에 깔리는 효과 — 탄의 지금 좌표를 읽는 여섯 가지
→ 개념 카드: [무기 동작과 주문 오더 공격](concepts/spell-weapons.md)
- 폭발을 나눠 처리하는 곳에서 탄의 지금 이동 좌표를 읽는 [Weapons.dat - Effect](reference.md#eud-6566f8)는 `2`, `3`, `5`, `8`, `10`, `24` 여섯 가지뿐이다. 럴커 무기(`109`) 말고는 한 번 맞은 유닛을 빼는 규칙을 타지 않아, 2프레임마다 거듭 맞힌다.
- `11`(Plague), `12`(Stasis Field), `13`(Dark Swarm), `17`(Disruption Web), `22`(Maelstrom)는 고정된 마지막 표적 좌표만 써서 융단이 되지 않는다.
- EMP(무기 `33`)와 인스네어(무기 `58`)는 원래 범위 효과라 스크립트만 바꾸면 된다. 글레이브 웜(무기 `48`)처럼 한 대상만 치는 무기는 효과를 `3`(Splash (Enemy))으로 바꾸고 [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) `24`, [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) `40`, [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) `56`(4 이상), [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `15`를 준다. 이 피해가 2프레임마다 거듭 들어간다.
- 날아가는 중에 쏜 유닛이나 표적이 죽어도, 엔진이 쏜 유닛 포인터를 0으로 정리하고 표적의 마지막 좌표를 남기므로 세 처리 모두 게임이 꺼지지 않고 비행을 마친다.

```eps
function enableCarpetSplashWeapon(w, expType, dmg, inR, midR, outR) {
    const img = resolveSafeBulletImage(w);
    if (img == 0xFFFF || isSafeCarpetExplosion(expType) == 0) return 0; // 2, 3, 5, 8, 10, 24만
    bwrite(IMAGES_FULL_ISC + img, 0);                 // 전체 iscript 끄기가 먼저
    dwwrite(IMAGES_ISCRIPT + img * 4, 395);           // 2프레임 융단 루프
    bwrite(WEP_EXPLOSION + w, expType);
    wwrite(WEP_INNER_SPL + w * 2, inR);
    wwrite(WEP_MID_SPL + w * 2, midR);
    wwrite(WEP_OUTER_SPL + w * 2, outR);
    wwrite(WEP_DAMAGE + w * 2, dmg);
    return 1;
}
```

## 주의 사항
- **고친 표는 모든 플레이어와 같은 이미지를 쓰는 무기에 함께 걸린다.** 이미지 516은 퀸 주문 셋(패러사이트 `56`, 스폰 브루들링 `57`, 인스네어 `58`)이 같이 써서, 켜 둔 동안 패러사이트나 브루들링을 쓰면 첫 2프레임에 바로 터지고 잔상도 나온다. 이미지 511은 뮤탈리스크(`48`)와 쿠쿨자 뮤탈리스크(`49`)가 같이 쓰고, 554는 사이언스 베슬 EMP(`33`) 전용이다. 스프라이트 511을 `332`로 바꾸면 모든 플레이어의 럴커 가시 바닥 모양도 화염 기둥이 된다(럴커 피해는 그대로). 쓰는 칸이 모두 동기 전역 표이고 로컬 값으로 가르지 않으므로 멀티플레이에서도 그대로 쓸 수 있다.
- **아군도 맞는다.** EMP는 쏜 유닛, 보조 유닛, 스테이시스에 걸린 유닛을 빼고 모든 아군 유닛·건물의 보호막과 에너지를 0으로 만들고, 아군 환영을 즉사시킨다. 인스네어는 쏜 유닛 말고 아군 비건물 유닛을 느리게 한다. Splash (Enemy)는 같은 플레이어의 표적 아닌 유닛만 빼므로 다른 플레이어의 동맹 유닛은 맞는다.
- **395번은 탄 이미지에만 붙인다.** 탄을 갱신할 때가 아니면 활성 탄 포인터가 0이라, 유닛 이미지나 탄이 아닌 공용 이미지(근접 무기의 이미지 0, 탄이 아닌 스프라이트 369와 같이 쓰는 드라군 이미지 523)에 붙이면 바로 게임이 꺼진다.
- **쓸 수 없는 효과를 막는다.** `19`, `20`, `23`, 25 이상은 바로 오류로 꺼지고, `13`(다크 스웜)과 `17`(디스럽션 웹)은 2프레임마다 유닛을 잔뜩 만든다. `7`(스폰 브루들링)은 첫 번에 표적이 죽고 브루들링 둘이 나온 뒤로는 죽는 중인 표적에 다시 걸리지 않아 더 나오지 않는다.
- **켜고 끄는 순서를 지킨다.** 켤 때는 Use Full Iscript를 `0`으로 먼저 쓰고 Iscript ID를 바꾼다. 끌 때는 무기 값을 먼저 되돌리고, 같은 이미지를 쓰는 무기가 모두 풀리면 Iscript ID, Use Full Iscript 순으로 되돌린 뒤 마지막에 잔상 모양을 되돌린다. 잔상에는 저절로 끝나는 이미지(`332` 화염, `961` 원판 가시 등)만 넣는다.
