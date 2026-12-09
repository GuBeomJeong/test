"""지금 사이트의 기능을 지키는 기능 중심 테스트.

- 지키는 것은 「옳은 동작」이 아니라 「지금(2022년 원본) 동작」이다. 원본의 버그도 지킨다.
  원본 버그를 지키는 테스트는 설명 첫 줄에 【원본 버그】를 적었다. 고치지 않는다.
- 기대값은 tests/expected/*.json 이고, 원본(.venv의 Wagtail 2.16.3)이 실제로 낸 출력에서만 꺼냈다.
- 테스트 하나는 notes/keep.md의 한 줄이다. 이름의 앞부분(예: M1)이 그 줄을 가리키고, 설명에 줄 번호를 적었다.
- 확인은 유저가 보는 글 · 순서 · 링크로 한다. HTML의 세부는 건드리지 않는다.
- 원본 서버와 같은 예제 데이터(load_initial_data)를 테스트 DB에 넣고, 시각은 고정한다.
"""
import json
import re
from django.contrib.staticfiles import finders
from django.core import mail
from django.test import Client

from tests.support import (
    ExampleSiteTestCase, cards, digest, fixed_now, get_model, links, main_text, nav, norm, soup,
)

MENU_URLS = ['/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/']
POSTS = ['icelandic-baking', 'desserts-benefits', 'bread-circuses', 'joy-baking-soda', 'sliced-bread', 'wild-yeast']
LOCATIONS = ['akranes', 'hofn', 'london', 'new-york', 'reykjavik', 'wellington']
RESULT_LINK = re.compile(r'^/(blog|breads|locations)/[^/]+/$')


class Base(ExampleSiteTestCase):
    def page(self, url, client=None, **kwargs):
        response = (client or self.client).get(url, **kwargs)
        return response, soup(response)

    def results(self, s):
        return [[norm(a.get_text(' ')), a['href']] for a in s.find_all('a') if RESULT_LINK.match(a.get('href', ''))]


# ---------------------------------------------------------------- 1. 메뉴 (keep.md 13~20줄)
class MenuTests(Base):
    section = 'menu'

    def test_m1_logo_goes_home(self):
        """keep.md 13줄 — 로고가 홈으로 간다."""
        r, s = self.page('/')
        logo = s.find('a', class_='logo')
        self.expect('m1', {'status': r.status_code, 'logo': [norm(logo.get_text(' ')), logo['href']]})

    def test_m2_six_menu_links_open(self):
        """keep.md 14줄 — 위 메뉴 6개가 모두 열린다."""
        r, s = self.page('/')
        observed = []
        for text, href in links(nav(s, 'Primary site navigation')):
            observed.append([text, href, self.client.get(href).status_code])
        self.expect('m2', observed)

    def test_m3_menu_order(self):
        """keep.md 15줄 — 메뉴는 show_in_menus가 켜진 공개 페이지 순서대로 나온다."""
        r, s = self.page('/')
        self.expect('m3', links(nav(s, 'Primary site navigation')))

    def test_m4_narrow_screen_menu_is_collapsed_with_button(self):
        """keep.md 16줄 — 좁은 화면: 메뉴가 접혀 있고 ☰ 단추가 있다(첫 상태의 마크업만. 실제 너비는 브라우저가 필요하다)."""
        r, s = self.page('/')
        button = s.find('button', attrs={'aria-label': 'Mobile menu'})
        menu = nav(s, 'Primary site navigation')
        self.expect('m4', {
            'button_label': button['aria-label'],
            'button_expanded': button.get('aria-expanded'),
            'menu_collapsed_at_start': 'collapse' in menu.get('class', []),
        })

    def test_m5_button_is_wired_to_menu(self):
        """keep.md 17줄 — ☰ 단추가 메뉴를 여닫게 연결돼 있다(누르는 동작은 브라우저가 필요하다)."""
        r, s = self.page('/')
        button = s.find('button', attrs={'aria-label': 'Mobile menu'})
        target = button.get('data-target', '')
        menu = s.select_one(target) if target.startswith('#') else None
        self.expect('m5', {
            'toggle': button.get('data-toggle'),
            'target': target,
            'target_is_main_menu': bool(menu is not None and menu.get('aria-label') == 'Primary site navigation'),
        })

    def test_m6_wide_screen_menu_not_testable_by_markup(self):
        """keep.md 18줄 — 넓은 화면의 펼침은 CSS가 정한다. 마크업에는 달라지는 것이 없어 이 테스트가 지키는 것은
        「넓은 화면용으로 따로 쓰는 메뉴가 없다(메뉴 하나)」뿐이다. 실제 모양은 브라우저로 사람이 본다."""
        r, s = self.page('/')
        self.expect('m6', {'menus': len(s.find_all('nav', attrs={'aria-label': 'Primary site navigation'}))})

    def test_m7_menu_scripts_are_there(self):
        """keep.md 19줄 — ☰ 동작에 쓰는 스크립트(jQuery · Bootstrap)가 페이지에 있고 파일이 있다."""
        r, s = self.page('/')
        srcs = [x['src'] for x in s.find_all('script') if x.get('src')]
        self.expect('m7', {
            'scripts': srcs,
            'files_found': {src: bool(finders.find(src.replace('/static/', '', 1))) for src in srcs},
        })

    def test_m8_active_item_breadcrumb_footer(self):
        """keep.md 20줄 — 현재 메뉴 항목 표시 · 브레드크럼(홈에는 없음) · 푸터 문구."""
        observed = {}
        for url in ['/', '/blog/wild-yeast/', '/breads/bolani/', '/locations/reykjavik/', '/about/']:
            r, s = self.page(url)
            menu = nav(s, 'Primary site navigation')
            crumb = nav(s, 'breadcrumb')
            footer = s.find(attrs={'role': 'note'})
            observed[url] = {
                'status': r.status_code,
                'active': [norm(li.get_text(' ')) for li in menu.find_all('li') if 'active' in li.get('class', [])],
                'breadcrumb': (links(crumb), norm(crumb.get_text(' '))) if crumb else None,
                'footer': norm(footer.get_text(' ')) if footer else None,
            }
        self.expect('m8', observed)


# ---------------------------------------------------------------- 2. 블로그 (keep.md 24~35줄)
class BlogTests(Base):
    section = 'blog'

    def test_b1_post_order(self):
        """keep.md 24줄 — 글 목록의 순서(날짜 내림차순)."""
        r, s = self.page('/blog/')
        self.expect('b1', {'status': r.status_code, 'posts': cards(s, '/blog/', skip=['/blog/tags/'])})

    def test_b2_tag_links(self):
        """keep.md 31줄 — 태그 링크 8개."""
        r, s = self.page('/blog/')
        self.expect('b2', cards(s, '/blog/tags/'))

    def test_b3_tag_keeps_only_that_tags_posts(self):
        """keep.md 32줄 — 【원본 버그】 태그 화면은 날짜순이 아니라 등록 순서로 나오고(목록과 다르다),
        page 정보 없이 그려져 제목(h1)이 비고 메뉴 강조가 없다. 그대로 지킨다."""
        r, s = self.page('/blog/tags/yeast/')
        crumb = nav(s, 'breadcrumb')
        menu = nav(s, 'Primary site navigation')
        text = main_text(s)
        found = re.search(r'Viewing all blog posts by \w+', text)
        self.expect('b3', {
            'status': r.status_code,
            'posts': cards(s, '/blog/', skip=['/blog/tags/']),
            'heading': found.group(0) if found else None,
            'h1': [norm(h.get_text(' ')) for h in s.find_all('h1')],
            'active_menu': [norm(li.get_text(' ')) for li in menu.find_all('li') if 'active' in li.get('class', [])],
            'breadcrumb': links(crumb) if crumb else None,
        })

    def test_b4_unknown_tag_goes_back_to_blog(self):
        """keep.md 33줄 — 없는 태그는 블로그 목록으로 돌아가고 안내 글이 뜬다."""
        r = self.client.get('/blog/tags/nope', follow=True)
        s = soup(r)
        notice = re.search(r'There are no blog posts tagged with[^<]*?nope[^ ]*', main_text(s))
        self.expect('b4', {
            'redirects': [[url, code] for url, code in r.redirect_chain],
            'final_status': r.status_code,
            'notice': notice.group(0) if notice else None,
            'posts_shown': len(cards(s, '/blog/', skip=['/blog/tags/'])),
        })

    def test_b5_tag_links_have_no_trailing_slash_and_redirect(self):
        """keep.md 34줄 — 목록 안 태그 링크는 끝 슬래시가 없고, 누르면 301로 슬래시가 붙는다."""
        r, s = self.page('/blog/')
        href = cards(s, '/blog/tags/')[0][1]
        first = self.client.get(href)
        self.expect('b5', {'href': href, 'status': first.status_code, 'location': first.get('Location')})

    def test_b6_post_details(self):
        """keep.md 35줄 — 글 상세: 부제 · 저자 · 태그 · 발행일(글 6개 모두)."""
        observed = {}
        for slug in POSTS:
            r, s = self.page('/blog/%s/' % slug)
            observed[slug] = {
                'status': r.status_code,
                'h1': [norm(h.get_text(' ')) for h in s.find_all('h1')],
                'tags': cards(s, '/blog/tags/'),
                'text': digest(main_text(s)),
            }
        self.expect('b6', observed)


# ---------------------------------------------------------------- 3. 빵 (keep.md 39~41줄)
class BreadTests(Base):
    section = 'breads'

    def test_br1_list(self):
        """keep.md 39줄 — 빵 목록 11개가 한 페이지에 나온다(빵 이름 · 원산지 · 종류와 링크)."""
        r, s = self.page('/breads/')
        self.expect('br1', {'status': r.status_code, 'breads': cards(s, '/breads/')})

    def test_br2_origin_and_type(self):
        """keep.md 40줄 — 빵 상세에 원산지와 종류가 보인다."""
        r, s = self.page('/breads/bolani/')
        text = main_text(s)
        origin = re.search(r'Origin (.+?) Type (.+?)$', text)
        self.expect('br2', {
            'status': r.status_code,
            'origin_type': [origin.group(1), origin.group(2)] if origin else None,
            'text': digest(text),
        })

    def test_br3_ingredients_paging_bad_page(self):
        """keep.md 41줄 — 【원본 버그】 빵이 11개(1쪽)뿐인데도 쪽 번호 영역(「previous 1 (current) next」)이 나온다
        (조건이 쪽 수가 아니라 개수를 본다). 그대로 지킨다. 재료 · 잘못된 ?page= 처리도 지킨다."""
        _, index = self.page('/breads/')
        slugs = [href for _, href in cards(index, '/breads/')]
        ingredients = {}
        for href in slugs:
            r, s = self.page(href)
            ingredients[href] = digest(main_text(s))
        paging = {}
        for query in ['', '?page=1', '?page=2', '?page=99', '?page=abc', '?page=0', '?page=-1']:
            r, s = self.page('/breads/' + query)
            pager = s.find('ul', class_='pagination')
            paging[query or '(없음)'] = {
                'status': r.status_code,
                'count': len(cards(s, '/breads/')),
                'first': (cards(s, '/breads/') or [[None, None]])[0][1],
                'pager': norm(pager.get_text(' ')) if pager else None,
            }
        self.expect('br3', {'ingredients': ingredients, 'paging': paging})


# ---------------------------------------------------------------- 4. 매장 (keep.md 45~50줄)
class LocationTests(Base):
    section = 'locations'

    def status_text(self, slug):
        r, s = self.page('/locations/%s/' % slug)
        found = re.search(r'This location is currently open|Sorry, this location is currently closed', main_text(s))
        return found.group(0) if found else None

    def test_l1_list(self):
        """keep.md 45줄 — 매장 6곳(이름 · 주소 · 지도 단추 링크)."""
        r, s = self.page('/locations/')
        self.expect('l1', {
            'status': r.status_code,
            'locations': cards(s, '/locations/'),
            'map_links': [a['href'] for a in s.find_all('a') if 'google.com/maps' in a.get('href', '')],
        })

    def test_l2_opening_hours(self):
        """keep.md 46줄 — 요일별 영업시간(매장 6곳 모두)."""
        observed = {}
        for slug in LOCATIONS:
            r, s = self.page('/locations/%s/' % slug)
            observed[slug] = [norm(t.get_text(' ')) for t in s.find_all('time')]
        self.expect('l2', observed)

    def test_l3_open_status_at_known_time(self):
        """keep.md 47줄 — 영업 상태 문구. 원본이 문구를 낸 시각(수요일 07:46)으로 시각을 고정한다."""
        with fixed_now(2026, 12, 9, 7, 46):
            observed = {slug: self.status_text(slug) for slug in LOCATIONS}
        self.expect('l3', observed)

    def test_l4_map_script_and_coordinates(self):
        """keep.md 48줄 — 구글맵 스크립트와 좌표(매장 6곳)."""
        observed = {}
        for slug in LOCATIONS:
            r, s = self.page('/locations/%s/' % slug)
            src = [x['src'] for x in s.find_all('script') if 'maps.googleapis.com' in x.get('src', '')]
            code = ' '.join(str(x) for x in s.find_all('script') if 'google.maps.Map' in str(x))
            observed[slug] = {
                'maps_src': [re.sub(r'key=[^&]+', 'key=<KEY>', u) for u in src],
                'lat': re.findall(r'lat:\s*([-0-9.]+)', code),
                'lng': re.findall(r'lng:\s*([-0-9.]+)', code),
            }
        self.expect('l4', observed)

    def test_l5_open_status_by_time(self):
        """keep.md 49줄 — 【원본 버그】 영업 상태를 서버 시계(시각대 없는 now)의 요일 이름(TUE · THU)으로 찾는데
        저장된 요일 이름은 TUES · THUR라서, 화요일 · 목요일에는 영업시간 안에도 늘 「closed」로 나온다.
        시각을 고정해 요일 · 경계 시각마다 문구를 그대로 지킨다(2026-12-07 월 ~ 12-13 일).
        경계는 시작 · 종료 정각을 모두 영업 중으로 센다."""
        grid = [
            (7, 8, 59), (7, 9, 0), (7, 18, 0), (7, 18, 1), (8, 12, 0), (9, 5, 59), (9, 6, 0),
            (10, 21, 59), (10, 22, 0), (10, 22, 1), (11, 12, 0), (12, 12, 59), (12, 13, 0), (12, 13, 1), (13, 12, 0),
        ]
        observed = {}
        for day, hour, minute in grid:
            with fixed_now(2026, 12, day, hour, minute):
                observed['12-%02d %02d:%02d reykjavik' % (day, hour, minute)] = self.status_text('reykjavik')
        for day in (7, 8, 10, 13):
            with fixed_now(2026, 12, day, 12, 0):
                for slug in LOCATIONS:
                    observed['12-%02d 12:00 %s' % (day, slug)] = self.status_text(slug)
        self.expect('l5', observed)

    def test_l6_map_key_is_hardcoded_setting(self):
        """keep.md 50줄 — 구글맵 API 키가 설정 파일에 박힌 값으로 페이지에 들어간다."""
        from django.conf import settings
        r, s = self.page('/locations/reykjavik/')
        src = [x['src'] for x in s.find_all('script') if 'maps.googleapis.com' in x.get('src', '')][0]
        self.expect('l6', {'key_is_setting': ('key=' + settings.GOOGLE_MAP_API_KEY) in src,
                           'key': settings.GOOGLE_MAP_API_KEY})


# ---------------------------------------------------------------- 5. 검색 (keep.md 54~57줄)
class SearchTests(Base):
    section = 'search'

    def test_s1_results_by_type(self):
        """keep.md 54줄 — 글 · 빵 · 매장이 함께 나온다."""
        observed = {}
        for q in ['baking', 'anpan', 'iceland', 'bread']:
            r, s = self.page('/search/?q=' + q)
            observed[q] = {'status': r.status_code, 'results': self.results(s)}
        self.expect('s1', observed)

    def test_s2_matches_address_and_body_not_only_title(self):
        """keep.md 55줄 — 매장은 제목뿐 아니라 주소 · 본문으로도 걸린다. 【원본 그대로】 london 매장의 제목은 「Vik」이라
        london 검색에는 안 나온다."""
        observed = {}
        for q in ['london', 'Vik', 'Laugavegur', 'Reykjavik', 'Iceland', 'Wellington']:
            r, s = self.page('/search/?q=' + q)
            observed[q] = self.results(s)
        self.expect('s2', observed)

    def test_s3_empty_search(self):
        """keep.md 56줄 — 검색어가 없으면 빈 결과 화면이 나온다."""
        observed = {}
        for query in ['/search/', '/search/?q=', '/search/?q=zzzzzz']:
            r, s = self.page(query)
            observed[query] = {'status': r.status_code, 'results': self.results(s), 'text': main_text(s)}
        self.expect('s3', observed)

    def test_s4_paging_hit_record_backend(self):
        """keep.md 57줄 — 10건 단위 쪽 나눔 · 검색 기록(Query) · 검색 백엔드(database).
        예제 데이터의 검색은 8건이 최대라 쪽이 안 나뉜다. 쪽 나눔은 이 테스트가 빵 12개를 더해서 지킨다."""
        from django.conf import settings
        Query = get_model('wagtail.search.models.Query')
        BreadsIndexPage = get_model('bakerydemo.breads.models.BreadsIndexPage')
        BreadPage = get_model('bakerydemo.breads.models.BreadPage')
        index = BreadsIndexPage.objects.get()
        for n in range(12):
            index.add_child(instance=BreadPage(title='Pagetest %02d' % n, slug='pagetest-%02d' % n))
        paging = {}
        for q in ['pagetest', 'pie']:
            paging[q] = {}
            for page in ['', '&page=1', '&page=2', '&page=3', '&page=99', '&page=abc', '&page=0']:
                r, s = self.page('/search/?q=%s%s' % (q, page))
                paging[q][page or '(없음)'] = {
                    'status': r.status_code,
                    'results': [href for _, href in self.results(s)],
                    'page_links': [a['href'] for a in s.find_all('a') if 'page=' in a.get('href', '')],
                }
        self.client.get('/search/?q=hitcount')
        self.client.get('/search/?q=hitcount')
        self.expect('s4', {
            'paging': paging,
            'hits_after_two_searches': Query.get('hitcount').hits,
            'backend': settings.WAGTAILSEARCH_BACKENDS['default']['BACKEND'],
        })


# ---------------------------------------------------------------- 6. 문의 (keep.md 61~66줄)
class ContactTests(Base):
    section = 'contact'
    VALID = {'subject': 'Hello', 'your_name': 'Tester', 'your_email': 't@example.com',
             'purpose': 'Question', 'body': 'hi there'}

    def post(self, data):
        # 쿠키 · CSRF 토큰을 받은 뒤 보낸다(실제 브라우저처럼).
        r = self.client.get('/contact-us/')
        token = self.client.cookies['csrftoken'].value
        return self.client.post('/contact-us/', dict(data, csrfmiddlewaretoken=token))

    def test_c1_form_fields(self):
        """keep.md 61줄 — 폼 필드: 제목 · 이름 · 이메일 · 용도 · 내용."""
        r, s = self.page('/contact-us/')
        form = [f for f in s.find_all('form') if f.get('method', '').lower() == 'post'][0]
        observed = []
        for field in form.find_all(['input', 'select', 'textarea']):
            name = field.get('name')
            if name in (None, 'csrfmiddlewaretoken'):
                continue
            label = form.find('label', attrs={'for': field.get('id')})
            observed.append({
                'name': name,
                'label': norm(label.get_text(' ')) if label else None,
                'type': field.get('type') or field.name,
                'required': field.has_attr('required'),
                'options': [o.get('value') for o in field.find_all('option')],
                'default': field.get('value'),
            })
        self.expect('c1', {'status': r.status_code, 'fields': observed})

    def test_c2_empty_submit_shows_errors(self):
        """keep.md 62줄 — 빈 값으로 보내면 감사 화면이 뜨지 않는다. 【원본 버그】 오류 글은 제목(subject) 칸에
        대해서만 나온다(다른 칸이 비어도 글 없이 폼으로 돌아온다). 그대로 지킨다."""
        FormSubmission = get_model('wagtail.contrib.forms.models.FormSubmission')
        before = FormSubmission.objects.count()
        cases = {
            'all_empty': {},
            'only_subject_empty': dict(self.VALID, subject=''),
            'only_body_empty': dict(self.VALID, body=''),
            'only_name_empty': dict(self.VALID, your_name=''),
        }
        observed = {}
        for name, data in cases.items():
            r = self.post(data)
            text = main_text(soup(r))
            observed[name] = {
                'status': r.status_code,
                'thanks_shown': 'Thanks!' in text,
                'required_messages': text.count('This field is required.'),
            }
        observed['saved_new'] = FormSubmission.objects.count() - before
        observed['mails'] = len(mail.outbox)
        self.expect('c2', observed)

    def test_c3_valid_submit_shows_thanks(self):
        """keep.md 63줄 — 올바르게 보내면 감사 화면이 뜬다."""
        r = self.post(self.VALID)
        text = main_text(soup(r))
        found = re.search(r"Thanks! We've received your message and will get back to you shortly\.", text)
        self.expect('c3', {'status': r.status_code, 'thanks': found.group(0) if found else None})

    def test_c4_missing_csrf_is_403(self):
        """keep.md 64줄 — CSRF 토큰이 없으면 403이다."""
        client = Client(enforce_csrf_checks=True)
        r = client.post('/contact-us/', self.VALID)
        self.expect('c4', {'status': r.status_code})

    def test_c5_submission_is_saved_and_mailed(self):
        """keep.md 65줄 — 보낸 문의가 저장되고 메일이 나간다(화면 뒤의 결과. 개발 설정은 콘솔로 보낸다)."""
        FormSubmission = get_model('wagtail.contrib.forms.models.FormSubmission')
        self.post(self.VALID)
        saved = []
        for sub in FormSubmission.objects.all():
            data = sub.form_data
            data = json.loads(data) if isinstance(data, str) else data
            saved.append(data)
        self.expect('c5', {
            'saved': saved,
            'mails': [{'subject': m.subject, 'from': m.from_email, 'to': m.to, 'body': m.body} for m in mail.outbox],
        })

    def test_c6_invalid_purpose_is_rejected(self):
        """keep.md 66줄 — 용도에 선택지에 없는 값을 보내면 감사 화면이 안 뜬다. 【원본 버그】 왜 안 됐는지
        알려 주는 글은 나오지 않는다(C2와 같은 이유). 그대로 지킨다."""
        r = self.post(dict(self.VALID, purpose='Other'))
        text = main_text(soup(r))
        found = re.search(r'Select a valid choice[^.]*\.', text)
        self.expect('c6', {
            'status': r.status_code,
            'thanks_shown': 'Thanks!' in text,
            'message': found.group(0) if found else None,
            'submissions': get_model('wagtail.contrib.forms.models.FormSubmission').objects.count(),
        })


# ---------------------------------------------------------------- 7. 외부 연동 API (keep.md 70~78줄)
class ApiTests(Base):
    section = 'api'

    def api(self, path):
        r = self.client.get('/api/v2/' + path)
        return r, json.loads(r.content.decode('utf-8'))

    def all_pages(self):
        items = []
        for offset in (0, 20):
            r, data = self.api('pages/?limit=20&offset=%d' % offset)
            items += data['items']
        return items

    def test_a1_endpoints_open(self):
        """keep.md 70줄 — /pages/ · /images/ · /documents/가 모두 열린다."""
        observed = {}
        for ep in ['pages/', 'images/', 'documents/']:
            r, _ = self.api(ep)
            observed[ep] = {'status': r.status_code, 'type': r['Content-Type']}
        self.expect('a1', observed)

    def test_a2_item_names_and_values(self):
        """keep.md 71줄 — 페이지 목록의 항목 이름과 값(30건 전부)이 그대로다."""
        items = self.all_pages()
        self.expect('a2', {
            'item_keys': sorted({k for i in items for k in i}),
            'meta_keys': sorted({k for i in items for k in i['meta']}),
            'items': items,
        })

    def test_a3_total_and_counts_by_type(self):
        """keep.md 72줄 — 전체 30건과 종류별 건수."""
        r, data = self.api('pages/')
        counts = {}
        for i in self.all_pages():
            counts[i['meta']['type']] = counts.get(i['meta']['type'], 0) + 1
        self.expect('a3', {'total_count': data['meta']['total_count'], 'by_type': counts})

    def test_a4_limit_over_20_is_rejected(self):
        """keep.md 73줄 — 한 번에 가져오는 개수 한도는 20이다."""
        r, data = self.api('pages/?limit=100')
        self.expect('a4', {'status': r.status_code, 'body': data})

    def test_a5_detail(self):
        """keep.md 74줄 — 상세에는 meta에 show_in_menus · seo_title · search_description · alias_of · parent가 더 붙는다."""
        ids = {i['meta']['slug']: i['id'] for i in self.all_pages()}
        r, data = self.api('pages/%d/' % ids['wild-yeast'])
        self.expect('a5', {'status': r.status_code, 'body': data})

    def test_a6_images_and_documents(self):
        """keep.md 75줄 — 이미지 37건(download_url)과 문서 0건."""
        r, images = self.api('images/?limit=20&offset=0')
        r2, images2 = self.api('images/?limit=20&offset=20')
        r3, docs = self.api('documents/')
        every = images['items'] + images2['items']
        self.expect('a6', {
            'images_total': images['meta']['total_count'],
            'images_listed': len(every),
            'first_image': images['items'][0],
            'download_urls': sorted(i['meta']['download_url'] for i in every),
            'documents': docs,
        })

    def test_a7_custom_fields_are_not_exposed(self):
        """keep.md 76줄 — 블로그의 date_published · tags · subtitle 같은 커스텀 필드는 API에 안 나온다."""
        observed = {}
        for fields in ['date_published', 'tags', 'subtitle', 'date_published,tags,subtitle', 'title']:
            r, data = self.api('pages/?type=blog.BlogPage&fields=%s&limit=1' % fields)
            observed[fields] = {'status': r.status_code, 'body': data}
        self.expect('a7', observed)

    def test_a8_urls_use_site_host(self):
        """keep.md 77줄 — detail_url · html_url의 호스트는 사이트 설정 값(127.0.0.1:8000)이다."""
        from urllib.parse import urlparse
        hosts = set()
        for i in self.all_pages():
            hosts.add(urlparse(i['meta']['detail_url']).netloc)
            hosts.add(urlparse(i['meta']['html_url']).netloc)
        self.expect('a8', sorted(hosts))

    def test_a9_unpublished_page_is_not_exposed(self):
        """keep.md 78줄 — 비공개 페이지는 API에 안 나온다."""
        Page = get_model('wagtail.models.Page', 'wagtail.core.models.Page')
        before = {i['meta']['slug']: i['id'] for i in self.all_pages()}
        Page.objects.get(slug='wild-yeast').unpublish()
        r, data = self.api('pages/?limit=20&offset=0')
        r2, data2 = self.api('pages/?limit=20&offset=20')
        slugs = [i['meta']['slug'] for i in data['items'] + data2['items']]
        detail, _ = self.api('pages/%d/' % before['wild-yeast'])
        self.expect('a9', {
            'total_count': data['meta']['total_count'],
            'still_listed': 'wild-yeast' in slugs,
            'detail_status': detail.status_code,
        })


# ---------------------------------------------------------------- 8. 데이터 (keep.md 84~86줄)
class DataTests(Base):
    section = 'data'

    def test_d1_page_and_image_counts(self):
        """keep.md 84줄 — 페이지 31건(루트 포함) · 이미지 37건."""
        Page = get_model('wagtail.models.Page', 'wagtail.core.models.Page')
        Image = get_model('wagtail.images.models.Image')
        self.expect('d1', {'pages': Page.objects.count(), 'images': Image.objects.count()})

    def test_d2_page_bodies_are_readable(self):
        """keep.md 86줄 — 본문(StreamField) 데이터가 읽힌다: 페이지마다 본문 블록 종류와 화면에 나오는 글."""
        Page = get_model('wagtail.models.Page', 'wagtail.core.models.Page')
        observed = {}
        for page in Page.objects.live().specific().order_by('path'):
            body = getattr(page, 'body', None)
            if body is None or page.depth < 2:
                continue
            r, s = self.page(page.url)
            observed[page.slug] = {
                'blocks': [b.block_type for b in body],
                'status': r.status_code,
                'text': digest(main_text(s)),
            }
        self.expect('d2', observed)
