import json
from pathlib import Path
import tempfile
import threading
import time
from tkinter import ttk
from PIL import ImageGrab
from app import Editor
from engine.core import read, split_document


with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    folder = root / 'src/content/CTF/示例比赛'
    folder.mkdir(parents=True)
    for name in ('第一篇', '第二篇'):
        (folder / (name + '.md')).write_text('---\ntitle: 示例草稿\nstatus: published\n---\n正文保持原样\n', encoding='utf-8')
    app = Editor(visible=False)
    try:
        app.project.set(str(root))
        app.choose_category('批量处理数据')
        app.choose_region('WP')
        assert len(app.task_buttons) == 2 and len(app.config_buttons) == 3
        app.toggle_publication(); assert app.reverse_publish; assert app.task_buttons['发布'].cget('text') == '取消发布'
        app.deiconify()
        app.update()
        app.busy = True
        app.reset_workflow()
        thread = threading.Thread(target=app.run, args=(root, root, 'CTF', '发布', True, app.selected_options()))
        thread.start()
        deadline = time.monotonic() + 10
        while app.publish_dialog is None and time.monotonic() < deadline:
            app.update()
            time.sleep(0.01)
        assert app.publish_dialog is not None
        assert not app.publish_selected
        app.update()
        tree = app.publish_tree
        leaf = tree.get_children(tree.get_children(tree.get_children()[0])[0])[0]
        x, y, width, height = tree.bbox(leaf)
        tree.event_generate('<Button-1>', x=x + 40, y=y + height//2)
        app.update()
        assert len(app.publish_selected) == 1
        ImageGrab.grab(window=app.publish_dialog.winfo_id()).save('unpublish-preview.png')
        footer = app.publish_dialog.winfo_children()[0].winfo_children()[-1]
        next(button for button in footer.winfo_children() if button.cget('text') == '确认').invoke()
        while app.busy and time.monotonic() < deadline:
            app.update()
            time.sleep(0.01)
        thread.join(timeout=2)
        assert not thread.is_alive() and not app.busy
        states = [split_document(read(file))[0]['status'] for file in sorted(folder.glob('*.md'))]
        assert sorted(states) == ['draft', 'published']
        assert app.publish_dialog is None and str(app.input.cget('state')) == 'normal'
        app.configure_process('发布')
        app.update()
        dialog = app.winfo_children()[-1]
        body = dialog.winfo_children()[0]
        checks = [child for child in body.winfo_children() if isinstance(child, ttk.Checkbutton)]
        assert len(checks) == 1
        checks[0].invoke()
        next(child for child in body.winfo_children() if isinstance(child, ttk.Button) and child.cget('text') == '确定').invoke()
        assert app.auto_publish_data
        app.toggle_publication()
        assert not app.reverse_publish and app.auto_publish_data
        app.toggle_publication()
        assert app.reverse_publish and app.auto_publish_data
        app.data_options = ('questions',)
        assert app.selected_options()['data'] == ('questions',)
        # Closing the draft picker and stopping both release the worker/input.
        from engine.publishing import PublishPrompt
        app.show_publish_dialog(PublishPrompt('DF', [('目录/草稿.md', '草稿')]))
        app.stop()
        assert app.publish_dialog is None and app.cancelled.is_set()
        print('GUI unpublish selection, worker completion, shared config and stop passed')
    finally:
        app.destroy()
