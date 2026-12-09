# 문제 기록 (초안)

목표: Wagtail 8.1 · Django 6 · Python 3.12 (`notes/request.md`)
재료: `notes/gap.md`(차이 분석) · `notes/keep.md`(유지할 기능 체크리스트)
상태: **초안.** 무엇을 올릴지는 사람이 고른다. 각 문제 제목 앞 `[ ]`에 표시한다.

읽는 법
- 문제 = gap.md에서 **올리기를 막는 줄**(A)과 **keep.md 기능을 깨뜨릴 수 있는 줄**(B)만 올렸다. 뺀 줄은 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 종류: **막음**(그대로는 설치·기동·마이그레이션이 안 된다) / **위험**(기동은 돼도 keep.md 기능이 달라질 수 있다)
- 근거 파일:줄 중 `8.1 …`로 시작하는 것은 이 저장소가 아니라 Wagtail 8.1.1 배포본 안의 위치다(gap.md와 같다).
- 확인 방법은 모두 화면(브라우저) 또는 주소 요청으로 사람이 해 볼 수 있는 것만 적었다. 새 버전이 뜨기 전에는 「원본」(지금 앱)으로 기준을 먼저 떠 둔다.
- 새 버전을 띄워 본 것은 아니다. 「위험」 문제는 코드와 8.1 소스를 읽은 추정이며, 실제로 깨지는지는 올린 뒤 확인으로 가려진다.

## 얽힘 한눈에 보기

| 묶음 | 문제 | 왜 함께 풀어야 하나 |
|---|---|---|
| 기동 묶음 | P01 · P02 · P03 · P04 · P05 · P06 | 하나라도 남으면 서버가 안 뜨거나 `migrate`가 죽는다. 어느 하나만 풀어서는 화면을 볼 수 없어서, 완료 확인은 묶음 전체가 끝난 뒤에야 가능하다 |
| 데이터 묶음 | P08 · P09 · P10 | 같은 `migrate` 한 번에서 일어나는 일이다. 순서와 방식을 같이 정해야 한다 |
| 데이터 → 기능 | P09 → P11 | 검색 인덱스가 본문 데이터 위에서 만들어진다 |
| 기동 → 모든 「위험」 | P01~P06 → P11~P15 | 새 버전이 떠야 「위험」 문제의 확인이 가능하다 |
| 마이그레이션 이력 | P02 ↔ P03 | 같은 `wagtail.core` 이름이 코드와 마이그레이션 양쪽에 있다. 코드만 고치면 `migrate`가 죽는다 |

---

## 막음

### [ ] P01 — 버전 고정이 목표와 충돌한다 (막음)
- **근거**: `requirements/base.txt:1` `Django>=4.0,<4.1` · `:3` `wagtail>=2.16,<2.17` · `runtime.txt:1` `python-3.10.2` · `Dockerfile:1` `python:3.9-slim`. 8.1.1은 Python ≥3.11, Django ≥5.2를 요구한다(8.1 `Requires-Python`, `Requires-Dist`).
- **완료 상태**: Python 3.12 가상환경에 Wagtail 8.1 · Django 6이 설치되고(`pip list`에서 확인), 앱이 import 단계에서 죽지 않는다. 세 파일(`runtime.txt` · `Dockerfile` · requirements)이 목표 버전과 같은 말을 한다.
- **직접 확인**: 새 가상환경에서 `python --version` → 3.12.x, `python -c "import wagtail, django; print(wagtail.__version__, django.__version__)"` → 8.1.x · 6.x. 그다음 `python manage.py check`가 오류 없이 끝나는지.
- **얽힘**: 기동 묶음. 다만 Django 6과의 호환은 이번에 확인하지 못했다(Django ≥5.2 요구까지만 봤다). 설치가 되는지부터가 확인 대상이다.

### [ ] P02 — `wagtail.core`가 없어졌다 (막음)
- **근거**: `settings/base.py:60` · `urls.py:9` · `search/views.py:5` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/blocks.py:3` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8`. 8.1에는 `wagtail/core/` 폴더가 없다.
- **포함**: gap.md B13(`load_initial_data`로 새 DB 만들기). 같은 import 한 줄이 원인이라 따로 올리지 않았다.
- **완료 상태**: 저장소의 `.py`·템플릿 어디에도 `wagtail.core`가 남아 있지 않고, 서버가 기동한다. `python manage.py load_initial_data`가 새 DB에서 끝까지 돈다.
- **직접 확인**: 저장소에서 `wagtail.core` 검색 결과가 마이그레이션 파일(P03) 외에는 0건. 서버를 띄워 `/` 가 200. 빈 DB로 `load_initial_data`를 돌려 `/blog/` · `/breads/` 에 예제 글이 나오는지.
- **얽힘**: **P03과 함께 풀어야 한다**(마이그레이션이 같은 이름을 import한다). 기동 묶음.

### [ ] P03 — 이미 만든 마이그레이션이 `wagtail.core`를 import한다 (막음)
- **근거**: `base/migrations/0001_initial.py:8-9` · `0002_auto_20170329_0055.py` · `blog/migrations/0001_initial.py` · `0003_auto_20170329_0055.py` · `breads/migrations/0001_initial.py` · `0003_…` · `locations/migrations/0001_initial.py` · `0003_…` (8개 파일).
- **완료 상태**: 빈 DB에서 `migrate`가 처음부터 끝까지 오류 없이 돈다. 그리고 지금 작업본 DB(이미 `base 0006`까지 적용됨)에서도 `migrate`가 오류 없이 돈다. 두 경우 모두 되어야 한다.
- **직접 확인**: 빈 DB 하나, 작업본 DB 사본 하나로 각각 `python manage.py migrate`. 끝나면 `python manage.py showmigrations`에서 `[ ]`로 남은 줄이 없는지.
- **얽힘**: **P02와 함께**. 마이그레이션은 이력이라 고치는 방식(파일을 고칠지, 다른 방법을 쓸지)은 사람이 정할 일이다. P08과도 닿는다(같은 `migrate`).

### [ ] P04 — 패널 클래스가 없어졌다 (막음)
- **근거**: `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`: `base/models.py:60,129-130,253,261,265,320-321,356-357` · `blog/models.py:38,82-83,156` · `breads/models.py:127-128,174` · `locations/models.py:123,169-170`. import는 `wagtail.admin.edit_handlers` · `wagtail.images.edit_handlers` · `wagtail.snippets.edit_handlers`. 8.1에는 `wagtail/admin/edit_handlers.py`가 없고 `wagtail.admin.panels`에도 이 세 클래스가 없다.
- **완료 상태**: 위 세 클래스를 쓰는 곳이 없고 모델이 import된다. 편집 화면(`/admin/`)에서 페이지 편집 폼이 열리고 이미지·본문·저자 선택이 된다(화면에 안 보이는 결과는 아니지만 모델 로딩이 걸려 있다).
- **직접 확인**: `python manage.py check` 오류 0. `/admin/pages/<id>/edit/`에서 블로그 글 하나를 열어 이미지 선택·본문·저자 칸이 보이는지.
- **얽힘**: 기동 묶음. 이 문제는 유저 화면이 아니라 모델 정의가 원인이라, P02와 같은 파일을 건드린다(파일 충돌 주의).

### [ ] P05 — `wagtail.contrib.modeladmin`이 없어졌다 (막음)
- **근거**: `settings/base.py:57` · `base/wagtail_hooks.py:1-3`. 8.1의 `contrib/`에 없다. 대체로 `wagtail-modeladmin`(PyPI 2.5.0)이 있다.
- **완료 상태**: 앱이 로딩된다. 관리자 메뉴 「Bread Categories」「Bakery Misc」를 어떻게 할지(대체 패키지 / 스니펫으로 이동 / 없앰)를 사람이 정했고, 정한 대로 동작한다.
- **직접 확인**: 서버 기동 후 `/admin/`에 로그인해 왼쪽 메뉴에 위 두 메뉴가 정한 대로 있거나 없는지. 빵의 원산지·종류·재료, 저자(People), 푸터 문구를 편집할 수 있는지(유저 화면의 빵 상세 · 블로그 저자 · 푸터가 이 데이터에 의존한다).
- **얽힘**: 기동 묶음. **선택이 필요하다**: 이 메뉴는 관리자 화면이라 요청(유저 화면·API) 범위 밖이지만, 앱이 뜨려면 어떤 방식이든 정해야 한다.

### [ ] P06 — 함께 고정된 부가 패키지가 새 Django를 받는지 알 수 없다 (막음 — 개발·화면 확인에 쓰는 것만)
- **근거**: `requirements/base.txt:2,4,5` — `django-dotenv==1.4.1` · `wagtailfontawesome<1.2` · `django-debug-toolbar<4`. 쓰는 곳: `manage.py:5,9` · `bakerydemo/wsgi.py:12,16`(`dotenv.read_dotenv`), `templates/includes/head.html:30`(`{% load wagtailfontawesome %}`), `urls.py:5,24` · `settings/base.py:66,78`(debug_toolbar). 원본 가상환경에서도 기동 때 `pkg_resources is deprecated` 경고가 난다. 새 버전은 있다(wagtailfontawesome 1.2.1 · django-debug-toolbar 9.0.0 · django-dotenv 1.4.2).
- **완료 상태**: 세 패키지가 Python 3.12 + Django 6에서 오류 없이 import되고 기동 시 `ModuleNotFoundError`가 없다. 공통 화면(`/`)이 200이고 아이콘(fontawesome)이 보인다.
- **직접 확인**: 서버 기동 로그에 `Traceback`이 없는지. `/` 를 브라우저로 열어 상단 메뉴·아이콘이 깨지지 않는지. `/__debug__/` 관련 오류로 서버가 안 뜨는 일이 없는지.
- **얽힘**: 기동 묶음. 어느 패키지가 실제로 막는지는 올려 봐야 안다(추정).

### [ ] P07 — 운영 설정이 오래된 검색 서버·배포 패키지에 묶여 있다 (막음 — 운영에서만)
- **근거**: `settings/production.py:51` `from elasticsearch import RequestsHttpConnection` · `:54` `wagtail.search.backends.elasticsearch5` · `requirements/production.txt:2` `elasticsearch==5.5.3`. 8.1의 `search/backends/`에는 `elasticsearch7·8·9` · `opensearch2·3` · `database`만 있다. 같은 파일 `:5-6` `dj_database_url` · `django_cache_url` import, `:36-37`, `:91` `whitenoise`. `production.txt:4-14`의 `dj-database-url==0.4.1` · `whitenoise<5.1` · `django-storages<1.9` · `django-redis==5.2.0` · `django_cache_url==2.0.0`, `Procfile`(`uwsgi`).
- **포함**: gap.md B12(운영 배포 설정). 같은 파일·같은 원인이라 합쳤다.
- **완료 상태**: `DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`으로 `python manage.py check`가 오류 없이 끝난다. `ELASTICSEARCH_ENDPOINT`를 쓰는 환경이라면 새 버전이 지원하는 백엔드로 바뀌어 있다.
- **직접 확인**: `ELASTICSEARCH_ENDPOINT`를 **설정하지 않고** production 설정으로 `check`. 설정하고 한 번 더. 운영에서 검색 서버를 쓰는지가 먼저 정해져야 한다.
- **얽힘**: 개발 쪽 기동 묶음과 독립이다. 개발 설정(`bakerydemo.settings.dev`)은 `database` 검색이라 이 문제의 영향이 없다. 요청의 범위(유저 화면·API)에서는 가장자리라 **올릴지 사람이 고른다**.

### [ ] P08 — 기존 DB에서 올라가는 마이그레이션 길이 (막음)
- **근거**: 작업본 DB 기준 `wagtailcore 0066` · `wagtailimages 0023` · `wagtailsearch 0006` · `wagtailforms 0004` · `wagtailembeds 0009`. 8.1 배포본은 `wagtailcore 0098` · `images 0027` · `documents 0014` · `search 0010` · `forms 0005` · `admin 0006`까지 있다. 새 의존 패키지(`django-tasks` · `modelsearch` · `swapper`)가 추가된다.
- **완료 상태**: 작업본 DB 사본에서 `migrate`가 오류 없이 끝나고, `keep.md` §8의 건수(페이지 31 · 이미지 37)와 §2·§3·§4의 화면이 그대로 나온다.
- **직접 확인**: **원본 DB를 바꾸지 말고 사본으로** 한다(검색·문의 제출도 DB를 바꾼다는 것을 `keep.md` §8에서 확인했다). 사본에서 `migrate` → `/blog/` 글 순서가 `keep.md` §2와 같은지 → `/breads/` · `/locations/` 가 열리는지 → 페이지·이미지 건수.
- **얽힘**: **P03 · P09 · P10과 함께**(데이터 묶음). 한 번에 올릴지 단계를 거칠지는 실제로 돌려 봐야 안다(위 기록은 추정).

---

## 위험 (keep.md 기능이 달라질 수 있는 것)

### [ ] P09 — 본문(StreamField) 데이터가 새 형식에서 그대로 읽히는지 (위험 — keep.md §8, §2·§3·§4 본문)
- **근거**: 현재 DB는 본문을 `text` 열에 넣는다(`blog_blogpage.body text`). `StreamField(…)` 정의: `base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py`. 8.1은 JSON 필드 쪽이고 `use_json_field`는 「무시하지만 과거 마이그레이션용으로 남김」이다(8.1 `wagtail/fields.py:111-118`).
- **완료 상태**: 옮긴 뒤 모든 페이지의 본문 블록(제목 · 단락 · 이미지 · 인용 · 임베드)이 원본과 같은 순서·내용으로 나온다. 본문이 비어 보이거나 오류 화면이 뜨는 페이지가 없다.
- **직접 확인**: 원본과 새 앱에서 같은 페이지를 나란히 연다. 블로그 `/blog/wild-yeast/` 등 글 6개, 빵 상세 몇 개, `/locations/reykjavik/`, `/about/`. 이미지·인용·임베드 블록이 들어 있는 글을 골라 본다. (본문 블록이 어느 글에 있는지는 아직 정리하지 않았다.)
- **얽힘**: **P08 · P10과 같은 `migrate`**. 이 결과를 P11(검색)이 쓴다.

### [ ] P10 — 이미지·렌디션이 그대로 나오는지 (위험 — keep.md §8 이미지, 홈·빵·블로그 화면)
- **근거**: 이미지 마이그레이션이 `0023`에서 `0027`로 간다. 렌디션 크기 이름이 템플릿에 박혀 있다: `templates/base/home_page.html:7,31,49,87,112` · `templates/breads/bread_page.html:13` · `base/models.py:67`(`fill-50x50`).
- **완료 상태**: 홈 · 빵 목록·상세 · 블로그 목록·상세 · 갤러리의 이미지가 모두 보이고 깨진 이미지가 없다. 이미지 건수 37이 그대로다. 저자 아바타가 나온다.
- **직접 확인**: `/` · `/breads/` · `/blog/` · `/gallery/` 를 열어 이미지가 모두 뜨는지. 브라우저 개발자 도구 Network 탭에서 `/media/…` 이미지 요청이 404가 아닌지.
- **얽힘**: **P08 · P09와 함께**. 새 렌디션이 첫 요청에 만들어지는 방식이 바뀌었는지는 확인하지 못했다.

### [ ] P11 — 검색 결과와 조회 기록 (위험 — keep.md §5)
- **근거**: 8.1 `search/models.py:3`이 `modelsearch` 패키지를 import한다(검색 엔진 층 교체). 기존 인덱스 테이블 `wagtailsearch_indexentry…`는 새 마이그레이션이 다룬다. 이 저장소의 호출: `search/views.py:21,26,29,32`(`.search()`) · `:38,41`(`Query.get` · `add_hit`) — 이 호출들은 8.1에도 남아 있다.
- **완료 상태**: `keep.md` §5의 결과가 같다 — `baking` → 블로그 4 + 빵 1, `anpan` → 빵 1, `iceland` → 매장 Hof · Reykjavik, `london` → 결과 없음(원본도 같다), 검색어 없음 → 빈 결과 화면. 검색할 때마다 조회 횟수가 올라간다.
- **직접 확인**: 위 네 검색어로 `/search/?q=…` 를 열어 결과를 원본과 비교. 같은 검색어를 두 번 한 뒤 `/admin/` 의 검색 어휘 화면에서 횟수가 2가 되는지(원본도 같이 확인).
- **얽힘**: **P09 뒤에**. 인덱스를 다시 만들어야 할 수 있다(추정).

### [ ] P12 — 문의 폼: 저장·메일·감사 화면 (위험 — keep.md §6)
- **근거**: `base/models.py:330-365`(`FormField` · `FormPage`) · `templates/base/form_page.html:27-37`. 폼 앱 마이그레이션이 `0004`에서 `0005`로 간다. 감사 문구는 DB의 `thank_you_text`(`base/models.py:351`)에서 온다.
- **완료 상태**: `keep.md` §6의 모든 줄 — 필드 5개, 빈 값 오류, 정상 제출 시 감사 문구, CSRF 없이 403 — 이 같다. 보낸 문의가 `/admin/`의 폼 제출 목록에 쌓이고, `to_address`로 메일이 나간다(개발 설정에서는 콘솔에 찍힌다).
- **직접 확인**: `/contact-us/`에서 정상 제출 → 감사 문구 확인 → 서버 콘솔에서 메일 출력 확인 → `/admin/`의 `Forms`에서 제출 1건 확인. (확인 뒤 DB 사본을 되돌린다.)
- **얽힘**: P08 뒤에. 폼 필드(`purpose` 선택지 3개 등)는 DB 데이터라 P08과 함께 본다.

### [ ] P13 — 외부 연동 API 응답이 같은지 (위험 — keep.md §7)
- **근거**: `api.py:13-15`는 그대로 남지만, 8.1 `Requires-Dist`에 `django-ninja` · `pydantic` · `djangorestframework`가 같이 있다. 직렬화 방식이 바뀌어 항목 키 · 값 · 오류 문구가 달라질 수 있다는 추정이다(실제로 달라지는지는 확인하지 못했다).
- **완료 상태**: `/api/v2/pages/` · `/images/` · `/documents/`가 200이고, 페이지 목록의 항목 키(`id` · `meta` · `title`)와 `meta` 키(`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`)가 원본과 같다. 전체 30건과 종류별 건수가 같다. 한도 20 초과 요청이 400 + `limit cannot be higher than 20`이다. 커스텀 필드(`date_published` 등)는 계속 나오지 않는다.
- **직접 확인**: 원본에서 저장한 기준 파일 `api-pages-before.json`과 새 앱의 같은 요청(`limit=20&offset=0`, `offset=20`)을 비교(diff). 기준 파일은 임시 폴더(scratchpad)에 있어서, 쓰려면 먼저 다른 곳에 복사해 둔다. `limit=100` · `fields=date_published` 도 한 번씩.
- **얽힘**: P08 뒤에. `detail_url` 호스트(`127.0.0.1:8000`)는 DB 사이트 설정 값이라 P08에서 DB가 그대로 넘어가면 같다.

### [ ] P14 — 영업 상태 문구 (위험 — keep.md §4)
- **근거**: `locations/models.py:185-186` `datetime.now()`(타임존 없는 시각)로 영업시간과 비교한다. `settings/base.py:154` `USE_TZ = True`와 어긋난 코드다. Django 6 · Python 3.12에서 같은 시각에 같은 문구가 나오는지를 따로 봐야 한다는 위험이다(깨진다는 증거는 아직 없다).
- **완료 상태**: 같은 시각에 원본과 새 앱이 같은 문구를 보인다 — 열림 「This location is currently open」, 닫힘 「Sorry, this location is currently closed」(`templates/locations/location_page.html:22-26`). 영업시간 줄(요일별 시각 · Closed)이 원본과 같다.
- **직접 확인**: 같은 매장(`/locations/reykjavik/`)을 같은 시각에 원본과 새 앱에서 연다. 평일 낮 / 일요일(`SUN Closed`) / 영업 종료 뒤, 세 시각에 한 번씩. 서버 시계 시간대(UTC)가 같은지도 확인.
- **얽힘**: 독립(P08의 데이터 정합만 필요). 타임존을 고치기로 하면 이 문구가 의도적으로 바뀐다 — **그 선택은 사람이 한다.**

### [ ] P15 — 블로그 태그 필터 (위험 — keep.md §2)
- **근거**: `blog/models.py:12,183-199`(`RoutablePageMixin` · `@route` · `tag_archive`) · `ClusterTaggableManager`. 8.1은 `django-modelcluster` `<7,>=6.5`, `django-taggit` `<7,>=5`를 요구한다(8.1 `Requires-Dist`). 작업본 DB의 taggit 마이그레이션은 `0004`다. 추정이며 깨진다는 증거는 아직 없다.
- **완료 상태**: `keep.md` §2의 줄이 같다 — 태그 8개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast), `/blog/tags/yeast/` → 글 3개(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda), 없는 태그 → `/blog/`로 돌아감, 글 목록 순서 6개가 같다. 목록 안 태그 링크는 끝 슬래시가 없고 301으로 붙는 것도 같다.
- **직접 확인**: `/blog/` 를 열어 목록 순서와 태그 링크 8개를 세고, 태그를 눌러 글 개수를 센다. 주소창에 `/blog/tags/nope`를 넣어 `/blog/`로 오는지.
- **얽힘**: P09 뒤에(글 데이터가 읽혀야 한다).

---

## 올리지 않은 줄 (gap.md)

| 줄 | 이유 |
|---|---|
| B4 상단 메뉴·브레드크럼의 `self` 의존 (`navigation_tags.py:81`, `base.html:12`) | 8.1에도 `self`가 컨텍스트에 있다(8.1 `models/pages.py:1334`). 지금은 깨지지 않는다. 메뉴 항목·활성 표시·브레드크럼은 기동 묶음이 끝난 뒤 `keep.md` §1로 확인하면 된다. 앞으로 사라질 수 있다는 것은 이번 업그레이드의 문제가 아니다 |
| B9 날짜·숫자 표기 (`USE_L10N`, `settings/base.py:152`) | 설정이 이미 `True`였고 Django 5부터는 설정과 무관하게 항상 같은 동작이다. 값이 무시될 뿐 변하는 것이 없다. 영업시간 표기(9 a.m.)는 P14 확인에 들어 있다 |
| B10 구글맵 API 키가 설정 파일에 박혀 있음 (`settings/base.py:176`) | 업그레이드가 깨뜨리는 것이 아니다. 키 관리는 별개의 정리 거리다. 지도 표시 자체는 P14의 매장 화면 확인에서 같이 본다 |
| B11 `__debug__/` 주소가 조건 없이 열림 (`urls.py:24`) | 유지할 기능이 아니다. debug-toolbar의 새 버전 호환은 P06에서 다룬다 |
| B12 운영 배포 설정 | P07로 합쳤다(같은 파일 · 같은 원인) |
| B13 `load_initial_data`가 `wagtail.core`를 import | P02로 합쳤다(같은 import 한 줄) |

## 이 기록에서 알 수 없는 것

- 새 버전에서 실제로 서버를 띄우지 않았다. 「위험」 문제(P09~P15)는 실행으로 확인한 것이 아니다. 「막음」 문제(P01~P05)의 `없어졌다`는 8.1 배포본을 열어 본 결과다.
- Django 6과의 호환은 확인하지 못했다(8.1.1이 Django ≥5.2를 요구한다는 것까지만 봤다).
- `keep.md`의 「확인하지 못한 것」(갤러리 이미지 구성 · 본문 블록 대조 · 메일 실제 발송 · 문서 다운로드 · 다국어 · 사이트맵)은 문제로 올리지 않았다. 체크리스트 쪽에서 먼저 확인을 끝내야 문제가 되는지 알 수 있다.
