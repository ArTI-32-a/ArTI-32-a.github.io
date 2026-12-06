from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
from html import escape, unescape
import re
import json
import yaml

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'src/content/CTF'
TAG = re.compile(r'<(?:img|a)\b(?:[^>"\x27]|"[^"]*"|\x27[^\x27]*\x27)*>', re.I)
ATTR = re.compile(r'''(?<![\w:-])(src|href)\s*=\s*(["'])(.*?)\2''', re.I | re.S)
MD_IMAGE = re.compile(r'!\[([^\]\n]*)\]\((/Picture/[^\s)]+)\)')


def protected_spans(body):
    spans = []
    opened = None
    offset = 0
    for line in body.splitlines(keepends=True):
        fence = re.match(r' {0,3}(`{3,}|~{3,})(.*)', line)
        if opened:
            if fence and fence[1][0] == opened[0] and len(fence[1]) >= opened[1] and not fence[2].strip():
                spans.append((opened[2], offset + len(line)))
                opened = None
        elif fence:
            opened = (fence[1][0], len(fence[1]), offset)
        offset += len(line)
    if opened:
        spans.append((opened[2], len(body)))
    spans.extend(m.span() for m in re.finditer(r'<!--[\s\S]*?-->', body))
    spans.extend(m.span() for m in re.finditer(r'(`+)[^`\n]*?\1', body))
    return spans


class TagInfo(HTMLParser):
    def handle_starttag(self, tag, attrs):
        self.tag, self.attrs = tag, dict(attrs)


def references(body):
    protected = protected_spans(body)
    result = []
    for match in TAG.finditer(body):
        if any(a <= match.start() < b for a, b in protected):
            continue
        info = TagInfo()
        info.feed(match[0])
        for attr in ATTR.finditer(match[0]):
            key, _, url = attr.groups()
            kind = 'imageDir' if info.tag == 'img' and key.lower() == 'src' else 'downloadDir' if info.tag == 'a' and key.lower() == 'href' and 'download' in info.attrs else None
            if kind and url.startswith('/Picture/' if kind == 'imageDir' else '/Download/'):
                result.append((kind, url, match.start() + attr.start(3), match.start() + attr.end(3), False))
    for match in MD_IMAGE.finditer(body):
        if not any(a <= match.start() < b for a, b in protected):
            result.append(('imageDir', match[2], match.start(), match.end(), match[1]))
    return result


def make_plan(path):
    original = path.read_bytes()
    text = original.decode('utf-8-sig')
    fm = re.match(r'\A---\r?\n([\s\S]*?)\r?\n---(?=\r?\n|$)', text)
    assert fm, path
    data = yaml.safe_load(fm[1])
    body = text[fm.end():]
    refs = references(body)
    dirs = {}
    for kind in ('imageDir', 'downloadDir'):
        candidates = {url.rsplit('/', 1)[0] for k, url, *_ in refs if k == kind}
        assert len(candidates) <= 1, (path, candidates)
        if candidates:
            dirs[kind] = candidates.pop()
    # All existing image-free/download-free articles still receive explicit directories.
    if 'imageDir' not in dirs:
        assert path.stem == 'POsintW4', path
        dirs['imageDir'] = '/Picture/WpCTF/Comp/P26W4/Os'
    dirs.setdefault('downloadDir', dirs['imageDir'].replace('/Picture/', '/Download/', 1))
    edits = []
    missing = []
    for kind, url, start, end, markdown_alt in refs:
        relative = url[len(dirs[kind]) + 1:]
        assert relative and not relative.startswith('/')
        assert dirs[kind] + '/' + relative == url
        from urllib.parse import unquote, urlsplit
        target = ROOT / 'public' / unquote(urlsplit(unescape(url)).path).lstrip('/')
        if not target.is_file():
            missing.append(url)
        replacement = relative if markdown_alt is False else f'<img src="{escape(relative, quote=True)}" alt="{escape(markdown_alt, quote=True)}" style="max-width: 80%; height: auto;">'
        edits.append((start, end, replacement))
    for start, end, replacement in sorted(edits, reverse=True):
        body = body[:start] + replacement + body[end:]
    newline = '\r\n' if '\r\n' in text else '\n'
    front = fm[1]
    for key, value in dirs.items():
        if key in data:
            assert data[key] == value, (path, key)
        else:
            front += newline + f'{key}: {value}'
    updated = '---' + newline + front + newline + '---' + body
    new_data = yaml.safe_load(front)
    assert {k: v for k, v in new_data.items() if k not in dirs} == {k: v for k, v in data.items() if k not in dirs}
    assert all(new_data[k] == v for k, v in dirs.items())
    assert not references(body), path
    output = (b'\xef\xbb\xbf' if original.startswith(b'\xef\xbb\xbf') else b'') + updated.encode('utf-8')
    return path, original, output, dict(file=path.relative_to(ROOT).as_posix(), **dirs, images=sum(k == 'imageDir' for k, *_ in refs), downloads=sum(k == 'downloadDir' for k, *_ in refs), missing=missing)


if __name__ == '__main__':
    plans = [make_plan(p) for p in sorted(CONTENT.rglob('*.md'))]
    backup = ROOT / '_work' / ('ctf-resource-backup-' + datetime.now().strftime('%Y%m%d-%H%M%S'))
    for path, original, output, report in plans:
        destination = backup / path.relative_to(CONTENT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(original)
        path.write_bytes(output)
    reports = [p[3] for p in plans]
    (backup / 'report.json').write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(dict(articles=len(plans), images=sum(r['images'] for r in reports), downloads=sum(r['downloads'] for r in reports), missing=[(r['file'], u) for r in reports for u in r['missing']], backup=str(backup)), ensure_ascii=False, indent=2))
