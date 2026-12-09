"""기능 중심 테스트의 공통 부품.

지키는 것은 「옳은 동작」이 아니라 「지금(2022년 원본) 동작」이다.
기대값은 원본(.venv의 Wagtail 2.16.3 · Django 4.0.10)이 실제로 낸 출력에서만 꺼낸다.
"""
import contextlib
import datetime
import io
import json
import os
import re
import shutil
import tempfile
from unittest import mock

from bs4 import BeautifulSoup
from django.core.management import call_command
from django.test import TestCase, override_settings

HERE = os.path.dirname(os.path.abspath(__file__))
# 기대값을 읽는 곳. 기본은 tests/expected/. 다른 곳에서 읽을 때만 환경 변수로 바꾼다.
EXPECTED_DIR = os.environ.get('EXPECTED_DIR') or os.path.join(HERE, 'expected')
# 기대값을 새로 뽑을 때만 쓴다(사람이 정한 폴더를 명시한다. 기본값은 없다).
RECORD_DIR = os.environ.get('EXPECTED_RECORD_DIR')


def digest(text, head=400):
    """긴 글은 앞부분 · 길이 · 해시로 줄여서 기록한다."""
    import hashlib
    text = norm(text)
    return {'head': text[:head], 'len': len(text), 'sha1': hashlib.sha1(text.encode('utf-8')).hexdigest()}


def norm(text):
    """화면 글자의 공백을 하나로 모은다."""
    return re.sub(r'\s+', ' ', text or '').strip()


def soup(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def main_text(s):
    """메뉴 · 바닥글 · 스크립트를 뺀, 유저가 보는 본문 글자."""
    s = BeautifulSoup(str(s), 'html.parser')
    for tag in s(['script', 'style', 'noscript', 'nav', 'footer', 'button']):
        tag.decompose()
    return norm(s.get_text(' '))


def cards(s, prefix, skip=()):
    """prefix 아래 링크의 [보이는 글자, 주소] 목록(자기 자신 주소와 skip은 뺀다)."""
    out = []
    for a in s.find_all('a'):
        href = a.get('href', '')
        if href.startswith(prefix) and href != prefix and not href.startswith(tuple(skip)):
            out.append([norm(a.get_text(' ')), href])
    return out


def nav(s, label):
    return s.find('nav', attrs={'aria-label': label})


def get_model(*paths):
    """원본과 목표 판에서 import 경로가 다른 클래스를 같은 이름으로 가져온다."""
    import importlib
    last = None
    for path in paths:
        module, name = path.rsplit('.', 1)
        try:
            return getattr(importlib.import_module(module), name)
        except (ImportError, AttributeError) as e:
            last = e
    raise last


def links(root):
    """(보이는 글자, 주소) 목록."""
    return [[norm(a.get_text(' ')), a.get('href', '')] for a in root.find_all('a')]


@contextlib.contextmanager
def fixed_now(year, month, day, hour, minute, second=0):
    """원본 코드의 datetime.now()(시각 없는 서버 시계)를 고정한다. 앱 코드는 고치지 않는다."""
    fixed = datetime.datetime(year, month, day, hour, minute, second)

    class FixedDatetime(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    with mock.patch('bakerydemo.locations.models.datetime', FixedDatetime):
        yield fixed


class ExampleSiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data)를 테스트 DB에 넣는다.

    업로드 파일은 임시 폴더에만 쓴다(실제 media 폴더를 바꾸지 않는다).
    """
    section = None  # 기대값 파일 이름(기능 묶음)

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix='bakery-media-')
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        cls._recorded = {}
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command('load_initial_data')

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)
        if RECORD_DIR and cls._recorded:
            os.makedirs(RECORD_DIR, exist_ok=True)
            path = os.path.join(RECORD_DIR, cls.section + '.json')
            old = {}
            if os.path.exists(path):
                with open(path, encoding='utf-8') as f:
                    old = json.load(f)
            old.update(cls._recorded)
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(old, f, ensure_ascii=False, indent=1, sort_keys=True)
                f.write('\n')

    def expect(self, key, observed):
        """원본이 낸 출력(기대값)과 지금 출력을 견준다. 기대값을 뽑는 모드면 기록만 한다."""
        observed = json.loads(json.dumps(observed, ensure_ascii=False))
        if RECORD_DIR:
            type(self)._recorded[key] = observed
            return
        path = os.path.join(EXPECTED_DIR, self.section + '.json')
        with open(path, encoding='utf-8') as f:
            expected = json.load(f)
        self.assertIn(key, expected, '기대값 파일에 %s가 없다' % key)
        self.assertEqual(expected[key], observed)
