import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from engine.core import Context, Cancelled, read, split_document
from engine.publishing import PublishPrompt
from engine.tasks import run_task, workflow_steps


class PublishTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.logs, self.prompts, self.stages = [], [], []
        self.answer = '[]'
        self.ctx = Context(self.root, self.logs.append, self.ask,
                           stage=lambda title, errors: self.stages.append(title))
        (self.root / 'src/content/CTF').mkdir(parents=True)

    def file(self, name, status='draft'):
        file = self.root / 'src/content' / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(f'---\r\ntitle: 示例\r\nstatus: {status}\r\npubDate: 2001-01-01\r\ntags: [one, two]\r\n---\r\n正文  \r\n### 题目\r\n'.encode())
        return file

    def ask(self, prompt):
        self.assertIsInstance(prompt, PublishPrompt)
        self.prompts.append(prompt)
        return self.answer

    def test_scope_selection_date_body_and_backup(self):
        first = self.file('CTF/比赛/a.md')
        original = read(first)
        other = self.file('CTF/比赛/b.md')
        published = self.file('CTF/p.md', 'published')
        hidden = self.file('CTF/_Prepare/h.md')
        hidden_file = self.file('CTF/_hidden.md')
        df = self.file('DF/df.md')
        untouched = {file: file.read_bytes() for file in (other, published, hidden, hidden_file, df)}
        self.answer = json.dumps(['比赛/a.md'])
        run_task(self.ctx, '发布')
        self.assertEqual([name for name, title in self.prompts[0].articles], ['比赛/a.md', '比赛/b.md'])
        data, _, body = split_document(read(first))
        self.assertEqual(data['status'], 'published')
        self.assertEqual(data['pubDate'], dt.date.today())
        self.assertEqual(body, split_document(original)[2])
        self.assertEqual(data['tags'], ['one', 'two'])
        self.assertEqual(read(self.ctx.backup_root / 'src/content/CTF/比赛/a.md'), original)
        for file, content in untouched.items():
            self.assertEqual(file.read_bytes(), content)
        self.assertEqual(self.stages, workflow_steps('发布', 'CTF'))

    def test_cancel_and_empty_selection_do_not_write_or_generate(self):
        file = self.file('CTF/a.md')
        before = file.read_bytes()
        for answer in ('', '[]'):
            self.answer = answer
            with patch('engine.tasks.article_data') as generate:
                run_task(self.ctx, '发布', {'auto_data': True, 'data': ('catalog',)})
                generate.assert_not_called()
            self.assertEqual(file.read_bytes(), before)

    def test_generation_uses_shared_selection_and_sees_published_article(self):
        file = self.file('CTF/a.md')
        self.answer = '["a.md"]'
        options = {'auto_data': True, 'data': ('catalog',)}
        run_task(self.ctx, '发布', options)
        catalog = self.root / 'public/data/CTF/catalog.json'
        self.assertEqual(json.loads(read(catalog))[0]['data']['status'], 'published')
        self.assertFalse((catalog.parent / 'questions.json').exists())
        self.assertEqual(self.stages, workflow_steps('发布', 'CTF', options))

    def test_df_collection(self):
        ctf = self.file('CTF/a.md')
        df = self.file('DF/a.md')
        self.ctx.collection = 'DF'
        self.answer = '["a.md"]'
        run_task(self.ctx, '发布')
        self.assertEqual(split_document(read(df))[0]['status'], 'published')
        self.assertEqual(split_document(read(ctf))[0]['status'], 'draft')
        self.assertEqual(self.prompts[0].collection, 'DF')

    def test_stale_selection_is_not_overwritten(self):
        file = self.file('CTF/a.md')
        def changed(prompt):
            file.write_text('changed while selecting', encoding='utf-8')
            return '["a.md"]'
        self.ctx.input = changed
        run_task(self.ctx, '发布')
        self.assertEqual(read(file), 'changed while selecting')
        self.assertEqual(self.ctx.errors, 1)

    def test_rejects_paths_outside_selection(self):
        file = self.file('CTF/a.md')
        original = file.read_bytes()
        self.answer = '["../DF/a.md"]'
        with self.assertRaises(ValueError):
            run_task(self.ctx, '发布')
        self.assertEqual(file.read_bytes(), original)

    def test_stop_while_selecting_does_not_write(self):
        file = self.file('CTF/a.md')
        original = file.read_bytes()
        def cancel(prompt):
            self.ctx.cancelled.set()
            return '["a.md"]'
        self.ctx.input = cancel
        with self.assertRaises(Cancelled):
            run_task(self.ctx, '发布')
        self.assertEqual(file.read_bytes(), original)
