"""Offline checks for X Capture's two Markdown export formats. Never fetch a URL."""
import argparse
import base64
import io
import json
import os
from pathlib import Path
import re
import stat
import sys

from PIL import Image


# Match the generator's exact image formats. Never open a path provided by Markdown.
INLINE = re.compile(r'<img alt="图片 ([0-9]{1,24})" src="data:image/jpeg;base64,([A-Za-z0-9+/=]+)">')
LOCAL = re.compile(r'!\[图片\]\(X-([0-9]{1,24})\.jpg\)')
IMAGE_START = re.compile(r'<img\b|!\[', re.I)


class InvalidExport(ValueError):
    pass


def read_regular(path):
    # Explicit input files and sibling attachments must be ordinary local files.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise InvalidExport('需要普通文件')
        return stream.read()


def photo_ids(post):
    media = post.get('media')
    if media is None:
        return []
    items = media['all']
    if not isinstance(items, list):
        raise InvalidExport('参考媒体清单不完整')
    result = []
    for item in items:
        # Follow src/build.py. Video URLs and article blocks are not image inputs.
        if re.fullmatch(r'https://pbs\.twimg\.com/\S+', item['url'], re.I):
            ident = str(item['id'])
            if not re.fullmatch(r'[0-9]{1,24}', ident):
                raise InvalidExport('参考图片编号无效')
            result.append(ident)
    return result


def check_jpeg(data):
    if not data.endswith(b'\xff\xd9'):
        raise InvalidExport('JPEG 未完整结束')
    with Image.open(io.BytesIO(data), formats=['JPEG']) as image:
        image.load()


def check_section(section, post, folder, legacy):
    url, text = post['url'], post['text']
    if not isinstance(url, str) or not url or not isinstance(text, str):
        raise InvalidExport('参考正文或链接无效')
    # A prefix match would accept a different post with a longer numeric ID.
    link = re.compile(r'(?<!\S)' + re.escape(url) + r'(?=\s|$)|\]\(' + re.escape(url) + r'\)')
    if not link.search(section) or text not in section:
        raise InvalidExport('正文或原帖链接不匹配')
    pattern = LOCAL if legacy else INLINE
    matches = list(pattern.finditer(section))
    if [m.start() for m in matches] != [m.start() for m in IMAGE_START.finditer(section)]:
        raise InvalidExport('发现不符合当前格式的图片或路径')
    if [m.group(1) for m in matches] != photo_ids(post):
        raise InvalidExport('图片编号、顺序或数量不匹配')
    for match in matches:
        if legacy:
            data = read_regular(folder / ('X-' + match.group(1) + '.jpg'))
        else:
            data = base64.b64decode(match.group(2), validate=True)
        check_jpeg(data)
    return len(matches)


def check_export(source, note, *, legacy=False, compare=None):
    post = json.loads(read_regular(source))['tweet']
    posts = [post]
    if post.get('quote') is not None:
        posts.append(post['quote'])
    raw = read_regular(note)
    sections = re.split(r'^## 引用帖子?\b', raw.decode('utf-8-sig'), flags=re.M)
    if len(sections) != len(posts):
        raise InvalidExport('主帖或引用帖缺失、重复')
    count = sum(check_section(section, item, note.parent, legacy)
                for section, item in zip(sections, posts))
    if compare is not None:
        if legacy:
            raise InvalidExport('仅内嵌格式支持双份文件比对')
        if raw != read_regular(compare):
            raise InvalidExport('两份导出文件内容不一致')
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='同一帖子的本地接口 JSON')
    parser.add_argument('note', type=Path, help='导出的 Markdown')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--legacy', action='store_true', help='检查 v1.2 同级 JPEG 附件')
    mode.add_argument('--compare', type=Path, help='逐字节比对另一份内嵌 Markdown')
    args = parser.parse_args()
    try:
        count = check_export(**vars(args))
    except InvalidExport as exc:
        print('FAIL', exc, file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, AttributeError, TypeError, SyntaxError,
            Image.DecompressionBombError):
        # Do not echo exception text, file paths, API fields or user content.
        print('FAIL 文件、参考数据或 JPEG 无法读取', file=sys.stderr)
        return 1
    print('PASS', count, 'JPEG')
    return 0


if __name__ == '__main__':
    sys.exit(main())
