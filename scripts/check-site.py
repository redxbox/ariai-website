"""Dependency-free checks for published routes, metadata and download contracts."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.structured_data = []
        self.ld_buffer = None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.ld_buffer = ''

    def handle_data(self, data):
        if self.ld_buffer is not None:
            self.ld_buffer += data

    def handle_endtag(self, tag):
        if tag == 'script' and self.ld_buffer is not None:
            self.structured_data.append(json.loads(self.ld_buffer))
            self.ld_buffer = None


class SiteChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.name: Page(p) for p in ROOT.glob('*.html')}

    def test_local_destinations_and_fragments_exist(self):
        for name, page in self.pages.items():
            for tag, attrs in page.tags:
                for attr in ('href', 'src'):
                    value = attrs.get(attr)
                    if not value:
                        continue
                    url = urlsplit(value)
                    if url.scheme or url.netloc:
                        continue
                    dest = url.path.lstrip('/') or (name if value.startswith('#') else 'index.html')
                    target = ROOT / dest
                    self.assertTrue(target.is_file(), (name, value))
                    if url.fragment:
                        target_page = self.pages[dest]
                        ids = [a.get('id') for _, a in target_page.tags]
                        self.assertIn(url.fragment, ids, (name, value))

    def test_metadata_and_content_landmarks(self):
        for name, page in self.pages.items():
            document = next(attrs for tag, attrs in page.tags if tag == 'html')
            self.assertEqual((document.get('lang'), document.get('dir')), ('en', 'ltr'), name)
            switch = next(attrs for tag, attrs in page.tags if tag == 'button' and attrs.get('class') == 'language')
            self.assertEqual((switch.get('lang'), switch.get('dir')), ('fa', 'rtl'), name)
            self.assertIn('فارسی', switch.get('aria-label', ''), name)
            self.assertEqual(sum(tag == 'h1' for tag, _ in page.tags), 1, name)
            self.assertEqual(sum(tag == 'main' for tag, _ in page.tags), 1, name)
            if name != '404.html':
                canonical = [a['href'] for tag, a in page.tags if tag == 'link' and a.get('rel') == 'canonical']
                self.assertEqual(canonical, ['https://ariai.codes/' + ('' if name == 'index.html' else name)])
                self.assertTrue(page.structured_data, name)
            self.assertTrue(any(a.get('data-fa') for _, a in page.tags), name)

    def test_download_is_real_and_stores_are_not_linked(self):
        page = self.pages['download.html']
        links = [a['href'] for tag, a in page.tags if tag == 'a']
        self.assertIn('https://github.com/redxbox/ariai/releases', links)
        for link in links:
            self.assertFalse(any(store in link for store in ('cafebazaar', 'myket', 'play.google')), link)
        coming = [a for _, a in page.tags if a.get('class') == 'coming']
        self.assertEqual(len(coming), 3)
        self.assertFalse(any(urlsplit(link).scheme not in ('', 'https') for link in links))

    def test_no_credentials_or_chat_forms(self):
        for name, page in self.pages.items():
            self.assertFalse(any(tag in ('form', 'input', 'textarea', 'iframe') for tag, _ in page.tags), name)
            for tag, attrs in page.tags:
                if tag == 'script' and 'src' in attrs:
                    self.assertEqual(attrs['src'], '/site.js', name)


if __name__ == '__main__':
    unittest.main()
