from pathlib import Path
s = Path('../EditorPublish/verify_gui.py').read_text(encoding='utf-8')
s = s.replace('status: draft', 'status: published')
s = s.replace('len(app.task_buttons) == len(app.config_buttons) == 2', 'len(app.task_buttons) == 2 and len(app.config_buttons) == 3')
s = s.replace("app.select_task('发布')", "app.toggle_publication(); assert app.reverse_publish; assert app.task_buttons['发布'].cget('text') == '取消发布'")
s = s.replace("save('publish-preview.png')", "save('unpublish-preview.png')")
s = s.replace('GUI publish selection', 'GUI unpublish selection')
s = s.replace("assert app.auto_publish_data", "assert app.auto_publish_data\n        app.toggle_publication()\n        assert not app.reverse_publish and app.auto_publish_data\n        app.toggle_publication()\n        assert app.reverse_publish and app.auto_publish_data")
Path('verify_gui.py').write_text(s, encoding='utf-8')
