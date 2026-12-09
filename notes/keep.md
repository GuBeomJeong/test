# 유지할 기능 체크리스트

목표: Wagtail 8.1 · Django 6 · Python 3.12로 올린 뒤에도 아래가 그대로여야 한다.
근거: 코드 읽기 + **원본 앱(Wagtail 2.16.3 · Django 4.0.10)을 실제로 띄워 확인**(2026-12-09).
표시: ✅ 실제 동작 확인 · 📖 코드로만 확인(실행 안 함) · ⚠️ 주의

확인 방법: 원본 앱 서버(127.0.0.1:8765, `bakerydemo.settings.dev`)에 curl로 요청하고, Chrome(헤드리스, CDP)으로 ☰ 단추를 실제로 눌렀다. 확인 중 쌓인 검색 기록·문의 제출은 작업본 DB를 시작 전 사본으로 되돌렸다.

---

## 1. 메뉴

- [ ] ✅ 로고(`/`)가 홈으로 간다
- [ ] ✅ 위 메뉴 6개가 모두 200: 빵 `/breads/` · 매장 `/locations/` · 블로그 `/blog/` · 갤러리 `/gallery/` · 문의 `/contact-us/` · 소개 `/about/`
- [ ] ✅ 메뉴는 `show_in_menus`가 켜진 공개 페이지 순서대로 나온다
- [ ] ✅ 좁은 화면(390px)에서 메뉴가 접혀 있고(높이 0), ☰ 단추(`.navbar-toggle`)가 보인다
- [ ] ✅ ☰ 단추를 누르면 메뉴가 열려(`collapse in`, `aria-expanded=true`) 6개 링크가 보인다
- [ ] ✅ 넓은 화면(1280px)에서는 ☰ 단추 없이 메뉴가 펼쳐져 있다
- [ ] ⚠️ ☰ 동작은 Bootstrap 3 JS(`bootstrap.min.js`)와 jQuery 1.12가 `data-toggle="collapse"`로 처리한다. 템플릿·정적 파일을 건드리면 단추가 조용히 죽을 수 있다
- [ ] 📖 현재 메뉴 항목 활성 표시 · 브레드크럼(홈에서는 없음) · 푸터 문구

## 2. 블로그

- [ ] ✅ 글 목록 순서(`date_published` 내림차순)가 아래와 같다
  1. The Great Icelandic Baking Show (2019-03-21)
  2. Desserts with Benefits (2019-02-24)
  3. Bread and Circuses (2019-02-14)
  4. The Joy of (Baking) Soda (2019-02-08)
  5. The Greatest Thing Since Sliced Bread (2019-02-02)
  6. Tracking Wild Yeast (2019-01-12)
- [ ] ✅ 태그 링크 8개가 나온다: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
- [ ] ✅ `/blog/tags/yeast/`를 누르면 그 태그의 글 3개만 남는다(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda). 화면에 "Viewing all blog posts by yeast"가 나온다
- [ ] ✅ 없는 태그 `/blog/tags/nope`는 `/blog/`로 돌아간다
- [ ] ⚠️ 목록 안의 태그 링크는 끝 슬래시가 없는 `/blog/tags/yeast`(301로 슬래시가 붙는다)이다. 이 301도 유지하거나, 바뀌면 일부러 바꾼 것이어야 한다
- [ ] 📖 글 상세: 부제 · 저자 · 태그 · 발행일

## 3. 빵

- [ ] ✅ 목록에 빵 11개가 한 페이지에 나온다(`/breads/`, 12개 단위로 나뉘므로 1페이지뿐)
- [ ] ✅ 빵 상세에 **원산지(Origin)** 와 **종류(Type)** 가 보인다. 예: `/breads/bolani/` → Afghanistan · Flatbread
- [ ] 📖 재료(Ingredients) · 페이지 나눔(12개) · 잘못된 `?page=` 처리

## 4. 매장

- [ ] ✅ 매장 6곳이 나온다: akranes · hofn · london · new-york · reykjavik · wellington
- [ ] ✅ 상세에 요일별 영업시간이 나온다. 예: reykjavik → MON 9 a.m.–6 p.m. … SUN Closed
- [ ] ✅ **영업 상태 문구**가 나온다: "This location is currently open"(확인 시각 07:46 UTC)
- [ ] ✅ 구글맵 스크립트와 좌표(`lat`)가 들어간다
- [ ] ⚠️ 영업 상태는 서버 시계(naive `datetime.now()`) 기준이다. 올린 뒤 같은 시각에 같은 문구가 나오는지 같은 시각대로 비교한다. 타임존을 고치면 문구가 바뀔 수 있다
- [ ] ⚠️ 구글맵 API 키가 설정 파일에 박혀 있다(코드 그대로 이어받을 것인지 결정 필요)

## 5. 검색 (`/search/?q=`)

- [ ] ✅ 글 · 빵 · 매장이 함께 나온다. `baking` → 블로그 4 + 빵 1, `anpan` → 빵 1, `iceland` → 매장(Hof · Reykjavik)
- [ ] ✅ 매장은 제목뿐 아니라 주소/본문으로도 걸린다(`london` 매장의 제목은 "Vik"이라 `london` 검색에는 안 나온다. 이 결과도 원본 그대로)
- [ ] ✅ 검색어가 없으면 빈 결과 화면이 나온다
- [ ] 📖 10건 단위 페이지 나눔 · 검색할 때마다 조회 기록(`Query`)이 쌓인다 · 검색 백엔드는 `database`

## 6. 문의 (`/contact-us/`)

- [ ] ✅ 폼 필드: 제목(`subject`) · 이름(`your_name`) · 이메일(`your_email`) · 용도(`purpose`: Comment / Question / Feedback) · 내용(`body`)
- [ ] ✅ 빈 값으로 보내면 오류가 나고 감사 화면이 뜨지 않는다
- [ ] ✅ 올바르게 보내면 감사 화면이 뜬다: "Thanks! We've received your message and will get back to you shortly."
- [ ] ✅ CSRF 토큰이 없으면 403이다
- [ ] 📖 이메일은 개발 설정에서 콘솔로 나간다(`EMAIL_BACKEND=console`)
- [ ] ⚠️ 용도 값에 선택지에 없는 값을 보내면 감사 화면이 안 뜬다(검증이 동작한다는 뜻이며, 올린 뒤에도 같아야 한다)

## 7. 외부 연동 API (`/api/v2/`)

- [ ] ✅ `/api/v2/pages/` · `/images/` · `/documents/`가 모두 200이다
- [ ] ✅ **페이지 목록의 항목 이름이 그대로다.** 항목 키는 `id` · `meta` · `title`뿐이고, `meta` 키는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`뿐이다
- [ ] ✅ 전체 30건(`total_count: 30`)이고 종류별 건수가 같다: 빵 11 · 매장 6 · 블로그 6 · 홈 1 · 빵목록 1 · 매장목록 1 · 블로그목록 1 · 갤러리 1 · 문의 1 · 소개 1
- [ ] ✅ 한 번에 가져오는 개수 한도는 20이다(`limit=100`이면 400 + `"limit cannot be higher than 20"`)
- [ ] ✅ 상세(`/pages/62/`)에는 `meta`에 `show_in_menus` · `seo_title` · `search_description` · `alias_of` · `parent`가 더 붙는다
- [ ] ✅ 이미지는 37건이고 `meta.download_url`이 `/media/original_images/…`이다. 문서는 0건이다
- [ ] ✅ **블로그의 `date_published` · `tags` · `subtitle` 같은 커스텀 필드는 API에 안 나온다**(`fields=`로 요청하면 400 `unknown fields`). 이 모델에는 `api_fields`가 없으니, **올린 뒤에도 안 나오는 것이 "그대로"** 다. 필드를 노출하는 것은 기능 추가이므로 따로 정한다
- [ ] ⚠️ `detail_url` · `html_url`의 호스트가 `127.0.0.1:8000`이다. DB의 사이트 설정 값이고 코드 설정이 아니다. 올린 뒤에도 이 값이 같아야 한다
- [ ] 📖 비공개 페이지는 API에 안 나온다

> 비교용 기준 데이터: 페이지 목록 30건 전체를 `scratchpad/api-pages-before.json`에 저장했다. 올린 뒤 같은 요청을 해서 diff 한다. 다만 scratchpad는 임시 폴더라 영구 보관이 필요하면 옮겨야 한다.

## 8. 데이터

- [ ] ✅ 페이지 31건(루트 포함 `wagtailcore_page`) · 이미지 37건이다
- [ ] ✅ 작업본 DB(`bakerydemodb`)의 SHA-1은 `130c88b7ea71bce62995e55fc99e2fd3cf20bd80`이다. 이 확인 때문에 바뀐 DB는 위 값으로 되돌려 두었다
- [ ] ⚠️ DB를 실제로 올릴 때는 마이그레이션이 필요하다. 올린 뒤 위 건수와 블로그 순서·태그·API 응답을 다시 맞춰 본다. 가장 위험한 것은 본문(StreamField) 데이터가 새 버전에서도 읽히는지다
- [ ] ⚠️ 서버를 띄우기만 해도(검색·문의) DB가 바뀐다. 비교할 때는 사본 DB로 한다

---

## 확인하지 못한 것

- 갤러리 화면의 이미지 구성(이미지 태그 11개가 나오는 것만 봤다)
- 블로그·빵·매장 상세의 본문 블록(제목 · 이미지 · 인용 · 임베드)을 눈으로 대조하지 않았다
- 이메일 실제 발송, 문서 다운로드, 다국어(de · ar) 화면, 사이트맵 내용
- 관리자 화면(`/admin/`) — 요청 범위(유저 화면 · 외부 API) 밖이다

## 보고 규칙

- 위 항목의 "올린 뒤" 확인은 같은 요청·같은 값으로 한다. 결과가 다르면 고치기 전에 멈추고 알린다.
