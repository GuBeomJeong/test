# 검증 기준 — Wagtail 8.1 · Django 6 · Python 3.12 로 올리기

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「됐다」고 말하려면 갖춰야 할 것과, 고쳐도 되는 파일의 범위다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 차이 분석: `notes/gap.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본(올리기 전 코드: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)이 실제로 낸 출력**이다. 업무 규칙으로 계산한 값이 아니다. 올린 뒤 코드의 출력을 베끼지 않는다.
- 기대값 파일은 `tests/expected/`에 사람이 넣는다(CLAUDE.md 「폴더」: Claude는 고치지 않는다). 이 문서의 표는 그 값의 근거다. 값은 `notes/keep.md`의 ✅(2026-12-09에 원본 앱을 실제로 띄워 확인한 것)에서 옮겼다.

## 목표

- 이 저장소를 Wagtail 8.1 · Django 6 · Python 3.12 로 올린다.
- 올린 뒤에도 아래 「유지할 기능」이 원본과 같다. 중간 판을 거치지 않고 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」).
- 범위: 유저가 쓰는 화면과 외부 연동 API(`/api/v2/`). 관리자 화면(`/admin/`)은 범위 밖이다.

## 유지할 기능

값은 모두 원본이 낸 출력이다. 확인은 화면(브라우저)이나 주소 요청으로 한다. 테스트 칸은 3단계(기능 중심 테스트)에 채운다.

| 번호 | 기능 (사람이 읽는 이름) | 원본이 낸 출력 (기대값) | 확인 방법 | 테스트 |
|---|---|---|---|---|
| K1 | 메뉴로 모든 화면에 간다 | 로고는 `/`로 간다. 메뉴 6개가 모두 200: `/breads/` · `/locations/` · `/blog/` · `/gallery/` · `/contact-us/` · `/about/` | 각 주소를 연다 | |
| K2 | 좁은 화면에서 ☰ 단추로 메뉴가 열린다 | 390px: 메뉴가 접혀 있고(`collapse`) ☰ 단추가 보인다. 단추를 누르면 열려(`collapse in`, `aria-expanded=true`) 링크 6개가 보인다. 1280px: 단추 없이 메뉴가 펼쳐져 있다 | 브라우저 창 너비를 줄여 단추를 누른다 | |
| K3 | 블로그 글 목록의 순서 | ① The Great Icelandic Baking Show ② Desserts with Benefits ③ Bread and Circuses ④ The Joy of (Baking) Soda ⑤ The Greatest Thing Since Sliced Bread ⑥ Tracking Wild Yeast (`date_published` 내림차순) | `/blog/` | |
| K4 | 블로그 태그 링크 | 8개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast. 링크에 끝 슬래시가 없고(`/blog/tags/yeast`) 301로 슬래시가 붙는다 | `/blog/`의 태그 | |
| K5 | 태그를 누르면 그 태그의 글만 남는다 | `/blog/tags/yeast/` → 글 3개(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda), 화면에 「Viewing all blog posts by yeast」 | 태그를 누른다 | |
| K6 | 없는 태그는 블로그 목록으로 돌아간다 | `/blog/tags/nope` → `/blog/` | 주소창에 넣는다 | |
| K7 | 빵 목록 | 빵 11개가 한 페이지에 나온다(12개 단위라 1페이지뿐) | `/breads/` | |
| K8 | 빵마다 원산지와 종류가 보인다 | `/breads/bolani/` → 「Origin Afghanistan」 · 「Type Flatbread」 | 상세 화면 | |
| K9 | 매장 목록 | 6곳: akranes · hofn · london · new-york · reykjavik · wellington | `/locations/` | |
| K10 | 매장 영업시간 | `/locations/reykjavik/`: MON 9 a.m.–6 p.m. · TUES 9 a.m.–8 p.m. · WED 6 a.m.–6 p.m. · THUR 9 a.m.–10 p.m. · FRI 9 a.m.–6 p.m. · SAT 9 a.m.–1 p.m. · SUN Closed | 상세 화면 | |
| K11 | 매장 영업 상태 문구 | 영업 중이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」. 원본이 낸 값: 수요일 07:46 UTC에 「currently open」 | **같은 시각에** 원본과 새 앱을 나란히 본다(평일 낮 · 일요일 · 영업 종료 뒤) | |
| K12 | 검색 | `baking` → 블로그 4(bread-circuses · icelandic-baking · joy-baking-soda · wild-yeast) + 빵 1(bammy). `anpan` → 빵 1(`/breads/anpan/`). `iceland` → 매장 Hof · Reykjavik. `london` → 결과 없음. 검색어 없음 → 빈 결과 화면 | `/search/?q=…` | |
| K13 | 문의를 보내면 감사 화면이 뜬다 | 필드 5개(`subject` · `your_name` · `your_email` · `purpose`(Comment/Question/Feedback) · `body`). 빈 값은 오류이고 감사 화면이 안 뜬다. 정상 제출은 「Thanks! We've received your message and will get back to you shortly.」. CSRF 토큰이 없으면 403 | `/contact-us/` | |
| K14 | API 페이지 목록의 항목 이름 | 항목 키는 `id` · `meta` · `title`뿐. `meta` 키는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`뿐. 전체 30건: 빵 11 · 매장 6 · 블로그 6 · 홈 1 · 빵목록 1 · 매장목록 1 · 블로그목록 1 · 갤러리 1 · 문의 1 · 소개 1 | `/api/v2/pages/?limit=20&offset=0` · `offset=20` | |
| K15 | API 값과 오류 | 한 번에 가져오는 한도 20(`limit=100` → 400 「limit cannot be higher than 20」). 상세(`/api/v2/pages/62/`)의 `meta`에는 `show_in_menus` · `seo_title` · `search_description` · `alias_of` · `parent`가 더 붙는다. 블로그의 `date_published` · `tags` · `subtitle`은 나오지 않는다(`fields=` → 400 「unknown fields」). `detail_url` 호스트는 `127.0.0.1:8000` | 같은 요청을 보낸다 | |
| K16 | API 이미지·문서 | `/api/v2/images/` 37건, `meta.download_url`은 `/media/original_images/…`. `/api/v2/documents/` 0건. 모두 200 | 같은 요청을 보낸다 | |
| K17 | 데이터가 그대로다 | 페이지 31건(루트 포함) · 이미지 37건 | 사본 DB로 마이그레이션한 뒤 센다 | |

- 기준 파일: `/api/v2/pages/` 30건 전체를 원본에서 저장한 `api-pages-before.json`이 임시 폴더(scratchpad)에 있다. 임시 폴더라 쓰기 전에 다른 곳으로 옮겨 둔다.
- `notes/keep.md`에는 있고 위 표에 안 옮긴 것(「확인하지 못한 것」)은 이 검증 기준에서도 확인하지 못한 것이다: 갤러리 이미지 구성 · 상세 화면의 본문 블록 · 메일 실제 발송 · 문서 다운로드 · 다국어 · 사이트맵.

## 완료 기준

「됐다」는 아래를 **실행한 출력과 함께** 보여 줄 때만 쓴다. 확인하지 못한 것은 「추측」이라고 쓴다.

| 번호 | 기준 | 확인하는 것 |
|---|---|---|
| D1 | 유지할 기능 K1~K17이 모두 원본 출력과 같다 | 기능마다 테스트 출력이나 사람이 화면에서 본 결과. 테스트가 없는 기능은 사람이 화면에서 확인한 것으로만 인정하고 보고에 적는다 |
| D2 | 테스트가 **1개 이상 실행되고** 실패 · 오류가 0이다 | `<앱 Python> manage.py test`의 출력(CLAUDE.md 「실행 환경」). 「Ran 0 tests」는 통과가 아니다(지금 저장소는 0개를 `OK`로 낸다) |
| D3 | 앱이 기동하고 마이그레이션이 맞다 | 목표 판 환경에서 서버가 뜨고(`runserver 8040`), 사본 DB에서 `migrate`가 처음부터 끝까지 오류 없이 돌며, 빈 DB에서도 돈다 |
| D4 | 데이터가 그대로다 | 사본 DB의 페이지 31 · 이미지 37, K3 · K5의 글 순서와 건수. 원본 작업본 DB(`bakerydemodb`)의 SHA-1이 `130c88b7ea71bce62995e55fc99e2fd3cf20bd80` 그대로다 |
| D5 | 범위 밖을 건드리지 않았다 | `git diff`의 바뀐 파일이 아래 「고칠 파일」 안에만 있다. `tests/expected/`는 바뀐 것이 없다. 원본 가상환경(`.venv`)은 그대로다(Wagtail 2.16.3 · Django 4.0.10) |
| D6 | 테스트와 기대값을 고쳐서 통과시킨 흔적이 없다 | `git diff`에서 테스트 · `tests/expected/`가 기대값에 맞춰 바뀌지 않았다. 다른 눈의 리뷰(`review-diff`)의 「필수 수정」이 0이다 |
| D7 | 커밋에 설정이 끼지 않았다 | `git status`에 `.venv` · DB 파일 · `settings.local.json`이 없다. 커밋과 태그는 사람이 한다 |

## 변경 범위

### 고칠 파일 (이 파일만 고친다 — 경로와 이유)

| 파일 | 이유 (`notes/problems.md`) |
|---|---|
| `requirements/base.txt` · `runtime.txt` · `Dockerfile` | 버전 고정을 목표에 맞춘다(P01). `requirements/`는 묻고 고친다 |
| `bakerydemo/settings/base.py` | `wagtail.core` 앱 이름(P02), `modeladmin` 처리(P05) |
| `bakerydemo/urls.py` · `bakerydemo/search/views.py` | `wagtail.core` import(P02) |
| `bakerydemo/base/models.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` | `wagtail.core` import(P02), 패널 클래스(P04) |
| `bakerydemo/base/blocks.py` · `bakerydemo/base/templatetags/navigation_tags.py` | `wagtail.core` import(P02) |
| `bakerydemo/base/management/commands/load_initial_data.py` | `wagtail.core` import(P02) |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin` 처리(P05) — **방식을 사람이 정한 뒤** |

### 범위 밖이거나 사람이 정한 뒤에만 (아직 정하지 않았다)

| 파일 | 왜 정해야 하나 |
|---|---|
| `bakerydemo/*/migrations/*.py`(8개: base 0001·0002, blog 0001·0003, breads 0001·0003, locations 0001·0003) | `wagtail.core`를 import한다(P03). 이력 파일이라 고치는 방식을 사람이 정한다 |
| `requirements/production.txt` · `bakerydemo/settings/production.py` · `Procfile` | 운영에서만 막힌다(P07). 이번에 올릴지 사람이 정한다 |
| 새 가상환경의 경로 | CLAUDE.md의 앱 Python이 원본 `.venv`를 가리킨다. 새 환경을 어디에 둘지 정해지지 않았다 |
| 사본 DB를 쓰는 방법 | 설정이 DB 경로를 고정한다(`bakerydemo/settings/base.py:116-119`). 사본으로 확인하려면 방법을 정해야 한다 |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 원본 출력의 기록이다(CLAUDE.md 「폴더」) |
| `bakerydemo/templates/**` · `bakerydemo/static/**` | 화면이 그대로여야 한다. 템플릿을 고쳐야 할 것 같으면 먼저 묻는다 |
| `bakerydemo/base/fixtures/**` · `bakerydemo/media/**` | 예제 데이터와 업로드 파일 |
| `bakerydemodb` | 원본 작업본 DB. 바꾸는 확인은 사본으로 한다 |
| `.venv/` | 원본 가상환경. 기대값의 기준이 된 환경이다 |
| `notes/request.md` · `notes/keep.md` | 요청과 지킬 기능의 근거다. 더하는 것은 사람과 상의한다 |
| `.claude/` · `CLAUDE.md` | 묻고 고친다(CLAUDE.md 「폴더」) |
