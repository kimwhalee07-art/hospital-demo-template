# 병원 1페이지 홈페이지 데모 템플릿

동네 의원(내과·치과·한의원)용 **1페이지 반응형 홈페이지** 시안 템플릿입니다.
390px 모바일 기준으로 설계했고, 데스크톱에서는 같은 구조가 넓게 펼쳐집니다.
병원 1곳 = JSON 1개. 정보만 갈아끼우면 10분 안에 새 시안이 나옵니다.

- 데모: `/sample-01` (내과·네이비틸), `/sample-02` (치과·블루), `/sample-03` (한의원·올리브)
- 스택: 정적 HTML/CSS/JS (프레임워크 없음) + Cloudflare Pages Functions (만료 미들웨어)
- 원칙: **없는 정보는 지어내지 않습니다.** 의료진·실적·연락처는 `등록 대기 중`으로 표시됩니다.

---

## 1. 폴더 구조

```
clinic-demo/
├─ config/hospitals/sample-01.json   # 병원 1곳 = JSON 1개
├─ src/
│  ├─ styles.css                     # 디자인 토큰(테마 3종) + 전체 레이아웃
│  └─ app.js                         # 상태 배지·잠금 모달·이벤트 트래킹
├─ scripts/
│  ├─ build.py                       # JSON → dist/{slug}/index.html
│  └─ prepare_assets.py              # 사진 크롭/압축 + 정적 지도 생성
├─ functions/
│  ├─ _middleware.js                 # /sample-* 48시간 만료 → 410
│  ├─ _samples.generated.js          # build.py가 자동 생성
│  └─ api/event.js                   # 방문 이벤트 로그 (GA4 보조)
├─ public/img/                       # 원본/가공 이미지
└─ dist/                             # 빌드 결과 (이 폴더를 그대로 배포)
```

## 2. 10분 갈아끼우기

1. **정보 5개 수집** — 상호, 주소, 전화, 진료시간(요일별·점심), 진료과목. (플레이스/전화 확인)
2. `config/hospitals/sample-01.json`을 복사해 `{slug}.json`으로 저장하고 값만 수정.
   - `slug`: URL이 됩니다 → `/sample-04/`
   - `theme`: `internal` | `dental` | `hanbang`
   - `phoneReal`·`booking`: **계약 전에는 `null`로 둡니다** (HTML에 실제 번호가 내려가지 않게)
   - `preview.expiresAt`: 시안 만료 시각 (기본 48시간)
3. 사진 교체 — `public/img/`에 넣고 `scripts/prepare_assets.py` 실행(크롭·압축).
4. 빌드 — `python3 scripts/build.py --hospital {slug}`
5. 배포 — `dist/` 커밋 후 푸시 (Cloudflare Pages가 output directory `dist`를 그대로 서빙)

> 빌드 커맨드는 필요 없습니다. `dist/`가 저장소에 들어 있고, Pages는 이 폴더를 정적 자산으로 올립니다.

## 3. 도용방지 4장치

| # | 장치 | 위치 |
|---|---|---|
| ① | 상단 고정 워터마크 바 + 히어로 워터마크 | `.wm-bar`, `.hero-watermark` |
| ② | 전화·예약·길찾기 버튼 잠금 모달 ("정식 오픈 시 활성화되는 버튼입니다") | `[data-lock]` + `#lock-modal` |
| ③ | `/sample-*` 만료 → 410 + 만료 안내 화면 (`?expired=1`로 미리 확인) | `functions/_middleware.js` |
| ④ | GA4/방문 이벤트 훅 (`sample_view`, `cta_locked_click`, `scroll_75`, `time_30s`, `contact_click`) | `src/app.js` → `/api/event` |

실제 번호·예약 URL은 JSON의 `phoneReal`/`booking`에만 두고, 계약 후 KV(`SAMPLES_KV`)나
`functions/api/unlock.js`로 내려주는 구조를 권장합니다. 데모 HTML에는 포함되지 않습니다.

## 4. 만료 운영

- 기본: `config`의 `preview.expiresAt` (빌드 시점에 `_samples.generated.js`로 생성)
- KV를 붙이면 재배포 없이 연장/차단: `SAMPLES_KV` 바인딩 후
  `sample:sample-01` = `2026-12-20T00:00:00+09:00` (또는 `0`이면 즉시 만료)
- 만료 화면: `410 Gone`, `no-store`, `noindex`

## 5. 의료법 체크 (제56·57조)

넣지 않은 것: 치료 후기·체험담, 전후 사진, 비급여 할인·면제, 최고·최상·1위 표현,
다른 병원 비교, 부작용 없음 표현, 상담 폼의 민감정보.
푸터 고정 고지: `본 페이지는 홈페이지 제작 시안이며 실제 의료기관의 광고가 아닙니다.`

## 6. 정보가 비어 있을 때 (중요)

이 템플릿은 **없는 사람·실적·자격을 만들지 않습니다.**

- 의료진: 이름·자격·약력·사진 → `의료진 정보 등록 대기 중` 카드
- 실적 숫자: `○○년` / `○○명` + `등록 대기 중` 배지
- 전화·예약·길찾기: 잠금 (실제 값은 JSON에 넣지 않음)
- 비급여: 항목만 두고 금액은 예시 표기, 게시일 `게시 예정`

자료를 받은 뒤 JSON 값만 채우면 그대로 실제 값이 됩니다.

---

© 컷포인트 · 내부용 템플릿
