# 올리기 막는 것 · 깨질 수 있는 기능 (gap)

목표: Wagtail 8.1 · Django 6 · Python 3.12 (2026-12-09 기준, 코드는 고치지 않고 읽기만 함)

기준: Wagtail 8.1.1 배포 파일(wheel)을 임시 폴더에 받아 소스와 메타데이터를 직접 확인했다.
- 확인함: 8.1.1 요구 조건(Python ≥3.11, Django ≥5.2), 사라진 모듈, 남아 있는 모듈
- 못 함: 새 버전에서 앱 실행, Django 6과의 호환 확인(Django ≥5.2 요구까지만 확인), 부가 패키지 최신 버전끼리의 호환

---

## A. 올리기를 막는 것 (그대로는 설치·기동·마이그레이션이 안 된다)

| # | 막는 것 | 근거 | 8.1에서의 상태 |
|---|---|---|---|
| A1 | 버전 고정이 목표와 충돌한다 | `requirements/base.txt:1` `Django>=4.0,<4.1`, `:3` `wagtail>=2.16,<2.17`, `runtime.txt:1` `python-3.10.2`, `Dockerfile:1` `python:3.9-slim` | 설치 자체가 안 된다. Wagtail 8.1.1은 Python 3.11 이상, Django 5.2 이상이 필요하다 |
| A2 | `wagtail.core`가 없어졌다 | `settings/base.py:60`, `urls.py:9`, `search/views.py:5`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8` | `wagtail/core/` 폴더가 없다. 앱 이름과 import를 `wagtail`로 바꿔야 한다. 하나라도 남으면 기동이 안 된다 |
| A3 | 이미 만든 마이그레이션이 `wagtail.core`를 import한다 | `base/migrations/0001_initial.py:8-9`, `0002_auto_20170329_0055.py`, `blog/migrations/0001_initial.py`, `0003_…`, `breads/migrations/0001·0003`, `locations/migrations/0001·0003` (총 8개 파일) | A2와 같은 이유로 `migrate`가 import 단계에서 죽는다. 마이그레이션은 건드리면 안 되는 이력이라, 고치는 방식을 따로 정해야 한다 |
| A4 | 패널 클래스가 없어졌다 | `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`: `base/models.py:60,129-130,253,261,265,320-321,356-357`, `blog/models.py:38,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170`. import는 `wagtail.admin.edit_handlers`·`wagtail.images.edit_handlers`·`wagtail.snippets.edit_handlers` | 8.1에는 `wagtail/admin/edit_handlers.py`가 없고, `wagtail.admin.panels`에도 이 세 클래스가 없다. 모두 `FieldPanel`로 바꿔야 한다. `FieldPanel`·`MultiFieldPanel`·`InlinePanel`·`FieldRowPanel`·`PageChooserPanel`은 `wagtail.admin.panels`에 남아 있다 |
| A5 | `wagtail.contrib.modeladmin`이 없어졌다 | `settings/base.py:57`, `base/wagtail_hooks.py:1-3` | 8.1의 `contrib/`에 없다. 별도 패키지 `wagtail-modeladmin`(PyPI 2.5.0)으로 가거나 스니펫으로 옮겨야 한다. 안 하면 앱 로딩이 실패한다. 이 메뉴는 관리자 화면 기능이다 |
| A6 | 같이 고정된 부가 패키지가 새 Django를 못 받는다 | `requirements/base.txt:2,4,5` (`django-dotenv==1.4.1`, `wagtailfontawesome<1.2`, `django-debug-toolbar<4`), `production.txt:4,7,10,13,14` (`dj-database-url==0.4.1`, `whitenoise<5.1`, `django-storages<1.9`, `django-redis==5.2.0`, `django_cache_url==2.0.0`) | 최신 버전은 있다(wagtailfontawesome 1.2.1, django-debug-toolbar 9.0.0, whitenoise 6.12.0, dj-database-url 3.1.2). 새 Django와 맞는지는 올려 봐야 안다. 원본 가상환경은 기동 때 `pkg_resources is deprecated` 경고를 낸다(`wagtailfontawesome`과 `dotenv.py` 쪽). Python 3.12에는 setuptools가 기본 포함이 아니라서 막힐 수 있다 |
| A7 | Elasticsearch 5 백엔드와 오래된 클라이언트 | `settings/production.py:54` `wagtail.search.backends.elasticsearch5`, `:51` `from elasticsearch import RequestsHttpConnection`, `requirements/production.txt:2` `elasticsearch==5.5.3` | 8.1의 `search/backends/`에는 `elasticsearch7·8·9`, `opensearch2·3`, `database`만 있다. 운영에서 `ELASTICSEARCH_ENDPOINT`를 켜면 기동이 실패한다. 개발 설정은 `database` 백엔드라서 영향이 없다 |
| A8 | 기존 DB에서 올라가는 마이그레이션 길이 | 작업본 DB 기준 `wagtailcore`은 `0066`, `wagtailimages`는 `0023`, `wagtailsearch`는 `0006`, `wagtailforms`는 `0004`, `wagtailembeds`는 `0009`. 8.1 배포본은 `wagtailcore 0098`, `images 0027`, `documents 0014`, `search 0010`, `forms 0005`, `admin 0006`까지 있다 | 2.16에서 8.1로 한 번에 올리는 길은 실제로 돌려 봐야 안다. 새 의존 패키지(`django-tasks`, `modelsearch`, `swapper`)가 늘어나는 것도 같이 본다 |

## B. 올리면 깨질 수 있는 기능 (기동은 돼도 화면·결과가 달라질 수 있다)

`keep.md` 항목과 연결해서 적었다.

| # | 기능 | 위험 | 근거 | 확인할 것 |
|---|---|---|---|---|
| B1 | 영업 상태 문구(매장) | 서버 로컬 시각(naive `datetime.now()`)으로 비교한다. `USE_TZ=True`와 어긋난 코드라서, Django 6·Python 3.12에서 같은 시각에 같은 문구가 나오는지 따로 봐야 한다 | `locations/models.py:185-186`, `settings/base.py:154` | 같은 시각에 열림·닫힘 문구 비교. 시각을 바꿔 가며도 확인 |
| B2 | 본문(StreamField) 데이터 읽기 | 현재 DB는 본문을 `text` 열에 넣는다(`blog_blogpage.body text`). 8.1은 JSON 필드 쪽이고 `use_json_field`는 "무시하지만 과거 마이그레이션용으로 남김"이다. 열 형식 변환이 들어간다 | `blog/models.py`·`base/models.py` 등의 `StreamField(…)` 정의, 8.1 `wagtail/fields.py:111-118` | 변환 뒤 페이지 본문 블록(제목·이미지·인용·임베드)이 그대로 나오는지. `keep.md`의 "DB의 페이지와 이미지가 그대로다" |
| B3 | 검색 | 검색 엔진 층이 `modelsearch` 패키지로 바뀌었다(8.1 `search/models.py`가 `modelsearch`를 import). 기존 인덱스 테이블(`wagtailsearch_indexentry…`)은 새 마이그레이션이 다룬다. `Page.objects.live().search()`와 `Query.get().add_hit()` 호출은 8.1에도 남아 있다 | `search/views.py:21,26,29,32,38,41` | 같은 검색어 결과(블로그 4+빵 1 등)와 조회 횟수 증가. 인덱스를 다시 만들어야 할 수 있다 |
| B4 | 상단 메뉴·브레드크럼 | 템플릿이 컨텍스트 변수 `self`에 기대고 있다. 8.1에도 `self`가 있다(`models/pages.py:1334`)지만, 이 변수는 오래전부터 쓰지 말라고 안내해 온 것이라 앞으로 없어질 수 있다 | `base/templatetags/navigation_tags.py:81`, `templates/base.html:12`(`calling_page=self`), 템플릿 17곳이 `self.`를 씀 | 메뉴 활성 표시, 브레드크럼, 이미지 히어로 |
| B5 | 블로그 태그 화면 | 라우팅(`RoutablePageMixin`)과 태그(`ClusterTaggableManager`)가 `django-modelcluster`·`django-taggit` 새 버전에 맞물린다. 8.1은 `modelcluster<7,>=6.5`, `taggit<7,>=5`를 요구하는데 현재 DB의 taggit 최신은 0004다 | `blog/models.py:12,183-199`, 8.1 `Requires-Dist` | `/blog/tags/<태그>/` 목록, 없는 태그의 리다이렉트, 목록 안 태그 링크(끝 슬래시 없음 → 301) |
| B6 | 문의 폼 | 폼 필드가 `wagtailforms`에 저장돼 있고, 마이그레이션이 `0004→0005`로 간다. 제출 저장·메일·감사 화면이 모두 이 앱에 의존한다 | `base/models.py:330-365`, `templates/base/form_page.html:27-37` | 제출 저장, 메일 발송(`to_address`), 감사 화면, CSRF 403 |
| B7 | 외부 연동 API 응답 | API 코드(`api.py`)는 그대로 남지만 Wagtail 쪽 직렬화가 `djangorestframework`에서 `django-ninja`·`pydantic`을 함께 쓰는 쪽으로 바뀌었다(8.1 `Requires-Dist`). 항목 키·값·오류 문구가 달라질 수 있다 | `api.py:13-15`, 8.1 `Requires-Dist: django-ninja, pydantic, djangorestframework` | `keep.md` §7의 `api-pages-before.json` diff, `limit=100`의 오류 문구(`limit cannot be higher than 20`), `detail_url` 호스트(`127.0.0.1:8000`) |
| B8 | 홈 추천 섹션·빵 목록 | 이미지 렌디션 이름이 템플릿에 박혀 있다. 이미지 모델 마이그레이션(`0023→0027`)과 렌디션 저장 방식 변경에 영향을 받을 수 있다 | `templates/base/home_page.html:7,31,49,87,112`, `templates/breads/bread_page.html:13`, `base/models.py:67` | 홈·빵·블로그 목록의 이미지가 나오는지, 첫 요청에서 렌디션이 만들어지는지 |
| B9 | 날짜·숫자 표기 | `USE_L10N`은 Django 5에서 없어졌다. 지금 설정에는 남아 있지만 무시된다. 날짜 형식은 언어 설정 쪽에서 정해진다 | `settings/base.py:152` | 블로그 발행일, 영업시간 표기(9 a.m. 형식) |
| B10 | 구글맵 | 코드 문제는 아니지만 API 키가 설정 파일에 박혀 있다. 올려도 그대로 가져갈지 정해야 한다 | `settings/base.py:176`, `templates/locations/location_page.html:109` | 상세의 지도 표시 |
| B11 | 개발 도구 주소 | `urls.py`가 `__debug__/`를 조건 없이 포함한다. debug-toolbar를 새 버전으로 올리면 설정 방식이 달라질 수 있다 | `urls.py:5,24`, `settings/base.py:66,78` | 운영에서 주소가 노출되는지(유지할 기능은 아님) |
| B12 | 운영 배포 설정 | 앱 서버·DB·메일·정적 파일 쪽 패키지가 줄줄이 오래됐다. `dj-database-url`·`django-cache-url`·`whitenoise`가 새 Django를 받는지는 실행해 봐야 안다 | `Procfile`(`uwsgi`), `requirements/production.txt:5-14`, `settings/production.py:5-6,36-37,91` | 이번 요청(유저 화면·API)의 직접 범위는 아니다 |
| B13 | 새 DB 만들기(`load_initial_data`) | 이 명령이 `wagtail.core`를 import하고 `Site`·`Page`를 직접 지운다. 이 명령도 A2를 같이 고쳐야 돈다 | `base/management/commands/load_initial_data.py:8` | 새 환경에서 예제 데이터 로드 |

## 작업 순서 메모

- A2·A3·A4·A5는 코드를 바꿔야 기동이 되는 것이므로 먼저 방식을 정한다.
- B2·B3·B7은 올리기 전에 기준 데이터(`keep.md` §7·§8)를 확보해 둔다.
