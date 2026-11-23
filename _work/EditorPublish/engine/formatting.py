import base64
import datetime as dt
import html
import mimetypes
from pathlib import Path
import re
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen
import yaml
from .core import Cancelled, contained_path, read, split_document

TYPES = ('Misc', 'Crypto', 'Reverse', 'Web', 'PWN', 'Digit Safety', 'Osint')
CTF_TITLE = re.compile(r'(?:Reverse|Misc|Crypto|Pwn|PWN|Web|Digit Safety|Osint|\d+\.\d+\s+.+)(?: - [A-Za-z0-9]+)?')
DF_TITLE = re.compile(r'\d+ - [a-zA-Z\u4e00-\u9fa5_]+(?: - [a-zA-Z\u4e00-\u9fa5_]+)?')


def clean_details(text):
    def replace(match):
        inner = re.sub(r'<br\s*/?>', '\n', match[1], flags=re.I)
        inner = re.sub(r'</p>\s*<p[^>]*>', '\n', inner, flags=re.I)
        inner = re.sub(r'<[^>]*>', lambda m: '\n' + m[0] + '\n' if re.match(r'<img\b', m[0], re.I) else '', inner)
        return re.sub(r'\n{3,}', '\n\n', inner)
    return re.sub(r'<details[^>]*>(.*?)</details>', replace, text, flags=re.I | re.S)


def clean_fonts(text):
    text = re.sub(r'<font\b[^>]*>', lambda m: re.sub(r'\s+style="[^"]*color[^"]*"', '', m[0], flags=re.I), text, flags=re.I)
    return re.sub(r'<font\s*>(.*?)</font>', r'\1', text, flags=re.I | re.S)


def valid_date(value):
    if isinstance(value, dt.date):
        return value.date() if isinstance(value, dt.datetime) else value
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}[-.]\d{2}[-.]\d{2}', value.strip()):
        return None
    try:
        return dt.date.fromisoformat(value.strip().replace('.', '-'))
    except ValueError:
        return None


def select_option(value, options):
    if value.isascii() and value.isdigit():
        index = int(value) - 1
        return options[index] if 0 <= index < len(options) else None
    if len(value) == 1 and 'a' <= value.lower() <= 'z':
        index = ord(value.lower()) - 97
        if index < len(options):
            return options[index]
    return next((x for x in options if x.lower() == value.lower()), None)


def prompt_valid(ctx, prompt, parser):
    while True:
        value = parser(ctx.ask(prompt))
        if value is not None:
            return value
        ctx.log('警告', '格式不符，请重新输入。')


def metadata(ctx, file, collection):
    text = read(file)
    data, _, body = split_document(text)
    rule = CTF_TITLE if collection == 'CTF' else DF_TITLE
    if not isinstance(data.get('title'), str) or not rule.fullmatch(data['title']):
        hint = 'Reverse / Misc / Crypto / Pwn / PWN / Web / Digit Safety / Osint（可加 - Week1 等后缀）' if collection == 'CTF' else '数字 - 名字[ - 名字]'
        data['title'] = prompt_valid(ctx, 'title：' + hint, lambda v: v if rule.fullmatch(v) else None)
    if data.get('status') not in ('draft', 'published'):
        data['status'] = prompt_valid(ctx, 'status：1/a=draft，2/b=published', lambda v: select_option(v, ('draft', 'published')))
    date = valid_date(data.get('pubDate'))
    if date is None:
        date = dt.date.today()
        ctx.log('信息', f'pubDate 自动使用本地日期：{date.isoformat()}')
    data['pubDate'] = date
    if collection == 'CTF' and data.get('type') not in TYPES:
        data['type'] = prompt_valid(ctx, 'type：' + '，'.join(f'{i+1}/{chr(97+i)}={v}' for i, v in enumerate(TYPES)), lambda v: select_option(v, TYPES))
    if not isinstance(data.get('tags'), list) or not all(isinstance(v, str) for v in data['tags']):
        # 连字符是标签的一部分，不是分隔符。
        data['tags'] = [s.strip() for s in re.split(r'[,，.·\\/;；]+', ctx.ask('tags：逗号分隔；回车为空；保留标签中的 -')) if s.strip()]
    newline = '\r\n' if '\r\n' in text else '\n'
    frontmatter = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100000).replace('\n', newline)
    ctx.write(file, '---' + newline + frontmatter + '---' + newline + body)


def find_images(text):
    patterns = (
        r'!\\*\[([^\]\r\n]*?)\\*\]\\*\(\s*\[[^\]\r\n]*\]\((https?://[^)\s]+)\)\s*\\*\)',
        r'!\\*\[([^\]\r\n]*?)\\*\]\\*\((https?://[^)\r\n]+|data:image/[^)\r\n]+)\)',
    )
    found, occupied = [], []
    for pattern in patterns:
        for match in re.finditer(pattern, text):
            if any(a <= match.start() < b for a, b in occupied):
                continue
            found.append((match[0], match[2].rstrip('\\'), match[1], True, match.start()))
            occupied.append(match.span())
    for match in re.finditer(r'<img\b[^>]*>', text, re.I):
        src = re.search(r'\bsrc\s*=\s*([\'"])(.*?)\1', match[0], re.S | re.I)
        if not src or not re.match(r'https?://|data:image/', html.unescape(src[2])):
            continue
        alt = re.search(r'\balt\s*=\s*([\'"])(.*?)\1', match[0], re.S | re.I)
        found.append((match[0], html.unescape(src[2]), html.unescape(alt[2]) if alt else '', False, match.start()))
    # 相同源地址只下载一次；各个引用的 alt / HTML 属性仍分别处理。
    return sorted(found, key=lambda x: x[4])


def download_image(src):
    if src.startswith('data:'):
        header, encoded = src.split(',', 1)
        if ';base64' not in header:
            raise ValueError('仅支持 base64 图片 data URL')
        mime = header[5:].split(';')[0]
        data = base64.b64decode(encoded, validate=True)
    else:
        request = Request(src, headers={'User-Agent': 'Mozilla/5.0 ArTIEditor'})
        with urlopen(request, timeout=30) as response:
            mime = response.headers.get_content_type()
            data = response.read()
    extension = {'image/jpeg': '.jpg', 'image/svg+xml': '.svg'}.get(mime) or mimetypes.guess_extension(mime)
    if not extension:
        extension = Path(urlsplit(src).path).suffix or '.png'
    if not re.fullmatch(r'\.[A-Za-z0-9]+', extension):
        raise ValueError('无效图片扩展名')
    return data, extension


def image_html(full, href, alt, markdown):
    href = html.escape(href, quote=True)
    if markdown:
        return f'<img src="{href}" alt="{html.escape(alt, quote=True)}" style="max-width: 80%; height: auto;">'
    result = re.sub(r'(\bsrc\s*=\s*)([\'"])(.*?)\2', lambda m: m[1] + '"' + href + '"', full, count=1, flags=re.S | re.I)
    def style(match):
        remaining = re.sub(r'(?:^|;)\s*(?:max-width|height)\s*:[^;]*', '', match[2], flags=re.I).strip().rstrip(';')
        return f'style={match[1]}' + (remaining + '; ' if remaining else '') + f'max-width: 80%; height: auto;{match[1]}'
    if re.search(r'\bstyle\s*=', result, re.I):
        result = re.sub(r'\bstyle\s*=\s*([\'"])(.*?)\1', style, result, count=1, flags=re.S | re.I)
    else:
        result = re.sub(r'\s*(/?>)$', r' style="max-width: 80%; height: auto;"\1', result)
    return result


def images(ctx, file):
    original = read(file)
    _, front, body = split_document(original)
    found = find_images(body)
    if not found:
        ctx.log('跳过', '未发现待提取的远程或内嵌图片')
        return
    ctx.log('信息', f'发现 {len(found)} 处图片引用')
    base = ctx.project / 'public' / 'Picture' / ('WpCTF' if ctx.collection == 'CTF' else 'WpDF')
    directory = ctx.ask_directory(f'图片目录：{base.relative_to(ctx.project).as_posix()}/ 下的相对路径；回车跳过本文', base)
    if directory is None:
        ctx.log('跳过', '未选择图片目录')
        return
    downloaded = {}
    for full, src, alt, is_md, _ in found:
        ctx.check()
        if src not in downloaded:
            try:
                buffer, extension = download_image(src)
                number = len(downloaded) + 1
                destination = directory / f'{number}{extension}'
                while destination.exists():
                    number += 1
                    destination = directory / f'{number}{extension}'
                ctx.write(destination, buffer)
                downloaded[src] = '/' + '/'.join(quote(s, safe='') for s in destination.relative_to(ctx.project / 'public').parts)
            except Cancelled:
                raise
            except Exception as error:
                ctx.errors += 1
                ctx.log('错误', f'图片下载失败，保留原引用：{src[:100]} · {error}')
                continue
        body = body.replace(full, image_html(full, downloaded[src], alt, is_md))
    ctx.write(file, front + body)


def markdown_headings(text):
    """保留字符偏移，排除 frontmatter、注释和围栏代码中的伪标题。"""
    _, front, _ = split_document(text)
    masked = re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\r\n]', ' ', m[0]), text, flags=re.S)
    fence, length, offset = None, 0, 0
    result, code_ranges = [], []
    code_start = None
    for line in masked.splitlines(keepends=True):
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)', line.rstrip('\r\n'))
        if offset < len(front):
            pass
        elif marker:
            if fence is None:
                fence, length, code_start = marker[1][0], len(marker[1]), offset
            elif marker[1][0] == fence and len(marker[1]) >= length and not marker[2].strip():
                code_ranges.append((code_start, offset + len(line)))
                fence, code_start = None, None
        elif fence is None:
            value = re.sub(r'^\*\*(.*?)\*\*$', r'\1', line.strip())
            match = re.fullmatch(r'(#{1,6})\s+(.+?)\s*#*\s*', value)
            if match is None:
                match = re.fullmatch(r'(#{1,6})[^\S\r\n]*(题目.*)', value)
            if match:
                result.append((offset, offset + len(line), len(match[1]), match[2]))
        offset += len(line)
    if code_start is not None:
        code_ranges.append((code_start, len(text)))
    return result, code_ranges


def download_sections(text):
    headings, _ = markdown_headings(text)
    sections = []
    for index, (start, content_start, depth, label) in enumerate(headings):
        if not label.startswith('题目'):
            continue
        following = headings[index + 1:]
        end = next((h[0] for h in following if h[2] <= depth), len(text))
        problem_end = next((h[0] for h in following if h[2] < depth or (h[2] == depth and h[3].startswith('题目'))), len(text))
        title = next((h[3] for h in reversed(headings[:index]) if h[2] < depth), '未命名题目')
        sections.append((content_start, end, problem_end, title))
    return sections


def question_positions(text):
    return [(end, title) for _, end, _, title in download_sections(text)]


def letters(index):
    result = ''
    index += 1
    while index:
        index, rem = divmod(index - 1, 26)
        result = chr(97 + rem) + result
    return result


def downloads(ctx, file):
    original = read(file)
    positions = question_positions(original)
    if not positions:
        ctx.log('跳过', '没有找到题目标题')
        return
    root = ctx.project / 'public/Download/WpCTF'
    while True:
        directory = ctx.ask_directory('附件目录：public/Download/WpCTF/ 下的路径；回车跳过本文', root)
        if directory is None:
            return
        try:
            files = sorted((p for p in directory.iterdir() if p.is_file() and not p.is_symlink()), key=lambda p: p.name.casefold())
            if not files:
                raise ValueError('目录中没有文件，子目录不计入')
            break
        except (OSError, ValueError) as error:
            ctx.log('警告', str(error))
    for index, attachment in enumerate(files):
        ctx.log('选项', f'{index+1}/{letters(index)} · {attachment.name}')
    newline = '\r\n' if '\r\n' in original else '\n'
    inserts = []
    for number, (offset, title) in enumerate(positions, 1):
        while True:
            answer = ctx.ask(f'{number}/{len(positions)} · {title}：数字 / 字母 / 文件名；回车跳过')
            if not answer:
                break
            selected = next((p for p in files if p.name == answer), None)
            if selected is None:
                selected = next((p for i, p in enumerate(files) if answer == str(i+1) or answer.lower() == letters(i)), None)
            if selected is None:
                ctx.log('警告', '找不到对应文件')
                continue
            href = '/' + '/'.join(quote(p, safe='') for p in selected.relative_to(ctx.project / 'public').parts)
            section_start = positions[number-2][0] if number > 1 else 0
            if f'href="{href}"' in original[section_start:offset]:
                ctx.log('跳过', '本题已有相同附件链接')
                break
            inserts.append((offset, newline + f'<a href="{href}" download>' + newline + '    文件' + newline + '</a>' + newline * 2))
            break
    for offset, value in reversed(inserts):
        original = original[:offset] + value + original[offset:]
    ctx.write(file, original)
