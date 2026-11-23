"""Explicit, collection-scoped publication of selected drafts."""
import datetime as dt
import json
import yaml
from .core import contained_path, read, split_document


class PublishPrompt(str):
    def __new__(cls, collection, articles):
        prompt = super().__new__(cls, f'选择需要发布的 {collection} 草稿；默认不选择任何文章。')
        prompt.collection = collection
        prompt.articles = articles
        return prompt


def publish_articles(ctx):
    root = contained_path(ctx.project, f'src/content/{ctx.collection}')
    if not root.is_dir():
        raise ValueError('集合目录不存在：' + str(root))
    drafts = {}

    def scan(directory):
        for file in sorted(directory.iterdir(), key=lambda p: p.name.casefold()):
            ctx.check()
            if file.name.startswith('_') or file.is_symlink() or file.is_junction():
                continue
            if file.is_dir():
                scan(file)
            elif file.suffix.lower() == '.md':
                try:
                    text = read(file)
                    data, _, _ = split_document(text)
                    if data.get('status') == 'draft':
                        drafts[file.relative_to(root).as_posix()] = (file, text, str(data.get('title') or file.stem))
                except Exception as error:
                    ctx.errors += 1
                    ctx.log('错误', f'{file.relative_to(root)}：无法读取元数据 · {error}')
    scan(root)
    if not drafts:
        ctx.log('跳过', '当前集合没有可发布的草稿。')
        return 0
    answer = ctx.ask(PublishPrompt(ctx.collection, [(name, record[2]) for name, record in drafts.items()]))
    if not answer:
        ctx.log('跳过', '已取消发布。')
        return 0
    selected = json.loads(answer)
    if not isinstance(selected, list) or any(not isinstance(name, str) or name not in drafts for name in selected):
        raise ValueError('发布选择无效；只能选择本次列出的草稿。')
    selected = list(dict.fromkeys(selected))
    if not selected:
        ctx.log('跳过', '未勾选文章，没有发布。')
        return 0
    today = dt.date.today()
    published = 0

    def publish(name):
        nonlocal published
        file, original, _ = drafts[name]
        if file.is_symlink() or file.resolve() != contained_path(root, name) or not file.resolve().is_relative_to(root):
            raise ValueError('文章路径已变更，请重新选择。')
        current = read(file)
        if current != original:
            raise ValueError('文章在选择期间已被修改，请重新选择。')
        data, _, body = split_document(current)
        if data.get('status') != 'draft':
            raise ValueError('文章已经不是草稿。')
        data['status'] = 'published'
        data['pubDate'] = today
        newline = '\r\n' if '\r\n' in current else '\n'
        front = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100000).replace('\n', newline)
        ctx.write(file, ('\ufeff' if current.startswith('\ufeff') else '') + '---' + newline + front + '---' + newline + body)
        published += 1
    for name in selected:
        ctx.check()
        try:
            publish(name)
        except Exception as error:
            from .core import Cancelled
            if isinstance(error, Cancelled):
                raise
            ctx.errors += 1
            ctx.log('错误', f'{name}：{error}')
    ctx.log('信息', f'已发布 {published} 篇文章，发布日期：{today.isoformat()}')
    return published
