import json
import os
import tempfile

from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.management.base import BaseCommand
from django.core.management import call_command

from wagtail.models import Site, Page


MODEL_RENAMES = {
    'wagtailsearch.query': 'wagtailsearchpromotions.query',
    'wagtailsearch.querydailyhits': 'wagtailsearchpromotions.querydailyhits',
}


class Command(BaseCommand):
    def _copy_files(self, local_storage, path):
        """
        Recursively copy files from local_storage to default_storage. Used
        to automatically bootstrap the media directory (both locally and on
        cloud providers) with the images linked from the initial data (and
        included in MEDIA_ROOT).
        """
        directories, file_names = local_storage.listdir(path)
        for directory in directories:
            self._copy_files(local_storage, path + directory + '/')
        for file_name in file_names:
            with local_storage.open(path + file_name) as file_:
                default_storage.save(path + file_name, file_)

    def handle(self, **options):
        fixtures_dir = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
        fixture_file = os.path.join(fixtures_dir, 'bakerydemo.json')

        print("Copying media files to configured storage...")
        local_storage = FileSystemStorage(os.path.join(fixtures_dir, 'media'))
        self._copy_files(local_storage, '')  # file storage paths are relative

        # Wagtail creates default Site and Page instances during install, but we already have
        # them in the data load. Remove the auto-generated ones.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()

        # 예제 데이터는 Wagtail 2.16 의 모델 이름으로 적혀 있다. 파일은 그대로 두고, 읽을 때만
        # 8.1 의 이름으로 바꾼 임시 파일을 만들어 넣는다.
        with open(fixture_file, encoding='utf-8') as f:
            objects = json.load(f)
        for obj in objects:
            obj['model'] = MODEL_RENAMES.get(obj['model'], obj['model'])
            if obj['model'] == 'wagtailcore.grouppagepermission':
                # permission_type('add' · 'edit' …) 이 auth 권한(permission) 외래키로 바뀌었다.
                kind = obj['fields'].pop('permission_type')
                kind = 'change' if kind == 'edit' else kind
                obj['fields']['permission'] = [kind + '_page', 'wagtailcore', 'page']
        with tempfile.TemporaryDirectory() as tmp:
            converted = os.path.join(tmp, 'bakerydemo.json')
            with open(converted, 'w', encoding='utf-8') as f:
                json.dump(objects, f)
            call_command('loaddata', converted, verbosity=0)
        call_command('update_index', verbosity=0)

        print("Awesome. Your data is loaded! The bakery's doors are almost ready to open...")
