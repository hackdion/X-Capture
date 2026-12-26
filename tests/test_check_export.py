"""Synthetic fixtures only. Run with python3 -B tests/test_check_export.py."""
import base64
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

from check_export import check_export, InvalidExport


def jpeg(value):
    buf = io.BytesIO()
    Image.new('RGB', (3, 2), (value, 0, 0)).save(buf, format='JPEG')
    return buf.getvalue()


def inline(ident, payload=None):
    data = jpeg(ident * 20) if payload is None else payload
    encoded = base64.b64encode(data).decode()
    return f'<img alt="图片 {ident}" src="data:image/jpeg;base64,{encoded}">'


def post(label, ids):
    items = [{'id': '99', 'url': 'https://video.example.invalid/clip'}]
    items.extend({'id': str(i), 'url': f'https://pbs.twimg.com/example/{i}'} for i in ids)
    return {'text': '正文 ' + label, 'url': 'https://example.invalid/' + label,
            'media': {'all': items}}


class ExportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.source = self.folder / 'source.json'
        self.note = self.folder / 'note.md'
        self.copy = self.folder / 'copy.md'

    def sample(self, ids, quote=None, legacy=False):
        def section(item, numbers):
            tags = [f'![图片](X-{i}.jpg)' if legacy else inline(i) for i in numbers]
            return '\n'.join([item['url'], item['text'], *tags])

        main = post('main', ids)
        text = section(main, ids)
        if quote is not None:
            main['quote'] = post('quote', quote)
            text += '\n## 引用帖' + ('子' if legacy else ' · 示例') + '\n'
            text += section(main['quote'], quote)
        self.source.write_text(json.dumps({'tweet': main}))
        self.note.write_text(text)
        return text

    def test_link_identity_and_quoted_text(self):
        original = self.sample([], [1])
        for changed in (original.replace('/main', '/main0'),
                        original.replace('正文 quote', 'different'),
                        original.split('## 引用帖')[0]):
            self.note.write_text(changed)
            with self.assertRaises(InvalidExport):
                check_export(self.source, self.note)

    def test_generated_link_syntax(self):
        original = self.sample([1])
        url = post('main', [])['url']
        self.note.write_text(original.replace(url, f'[查看原帖]({url})'))
        self.assertEqual(check_export(self.source, self.note), 1)

    def test_no_images(self):
        self.sample([])
        self.assertEqual(check_export(self.source, self.note), 0)

    def test_inline_and_second_copy(self):
        text = self.sample([1, 2, 3, 4], [5, 6, 7])
        self.copy.write_text(text)
        self.assertEqual(check_export(self.source, self.note, compare=self.copy), 7)
        self.copy.write_text(text + '\n')
        with self.assertRaises(InvalidExport):
            check_export(self.source, self.note, compare=self.copy)

    def test_missing_reordered_duplicate_and_moved_between_posts(self):
        original = self.sample([1, 2], [3])
        for altered in (original.replace(inline(1), ''),
                        original.replace('图片 1', '图片 0').replace('图片 2', '图片 1').replace('图片 0', '图片 2'),
                        original.replace(inline(1), inline(2)),
                        original.replace(inline(2), '').replace(inline(3), inline(2) + inline(3)),
                        original.replace('正文 quote', ''),
                        original.replace('https://example.invalid/main', ''),
                        original.split('## 引用帖')[0]):
            self.note.write_text(altered)
            with self.assertRaises(InvalidExport):
                check_export(self.source, self.note)

    def test_bad_embedded_data(self):
        text = self.sample([1])
        for altered in (inline(1, b'wrong\xff\xd9'), inline(1, jpeg(20)[:-1]),
                        inline(1).replace('base64,', 'base64,?'), '![图片](X-1.jpg)'):
            self.note.write_text(text.replace(inline(1), altered))
            with self.assertRaises((OSError, ValueError)):
                check_export(self.source, self.note)

    def test_legacy_companions(self):
        self.sample([1], [2], legacy=True)
        (self.folder / 'X-1.jpg').write_bytes(jpeg(60))
        with self.assertRaises(FileNotFoundError):
            check_export(self.source, self.note, legacy=True)
        (self.folder / 'X-2.jpg').write_bytes(jpeg(80))
        self.assertEqual(check_export(self.source, self.note, legacy=True), 2)
        with self.assertRaises(InvalidExport):
            check_export(self.source, self.note)

    def test_legacy_path_and_symlink(self):
        text = self.sample([1], legacy=True)
        other = self.folder / 'original.jpg'
        other.write_bytes(jpeg(60))
        for path in ('../X-1.jpg', str(other), 'https://example.invalid/X-1.jpg', 'sub/X-1.jpg'):
            self.note.write_text(text.replace('X-1.jpg', path))
            with self.assertRaises(InvalidExport):
                check_export(self.source, self.note, legacy=True)
        self.note.write_text(text)
        (self.folder / 'X-1.jpg').symlink_to(other)
        with self.assertRaises(OSError):
            check_export(self.source, self.note, legacy=True)

    def test_cli_private_failure(self):
        self.sample([1], legacy=True)
        result = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('check_export.py')),
                                 self.source, self.note, '--legacy'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('FAIL', result.stderr)
        self.assertNotIn(str(self.folder), result.stderr + result.stdout)
        self.assertNotIn('Traceback', result.stderr)


if __name__ == '__main__':
    unittest.main()
