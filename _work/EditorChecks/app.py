"""Native Python GUI and processing engine. No Node.js dependency."""
import json
import datetime as dt
import os
from os.path import isreserved
from pathlib import Path
import queue
import sys
import sysconfig
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk
from tkinter import font as tkfont
from tkinterdnd2 import TkinterDnD, DND_FILES, COPY, REFUSE_DROP

ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
SETTINGS = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'ArTIEditor' / 'settings.json'
from engine.core import Context, Cancelled, ArticlePrompt, DirectoryPrompt, contained_path
from engine.publishing import PublishPrompt
from engine.tasks import TASKS, CATEGORIES, PROCESS_OPTIONS, DATA_OPTIONS, process_selection, data_selection, run_task, workflow_steps
REGIONS = ('WP', 'Note', 'Game', 'World')
UI_TASKS = dict(CATEGORIES, **{'格式化文档': (
    '处理文章（图片、元数据、附件）', '提取 Base64 文件', '迁移图片'), '批量处理数据': ('生成数据（目录、题目、信息板）', '发布')})
TASK_LABELS = {'处理文章（图片、元数据、附件）': '处理文章', '迁移图片': '迁移文件',
               '生成数据（目录、题目、信息板）': '生成数据',
               '只生成目录数据': '目录数据', '只生成题目数据': '题目数据', '只生成信息板数据': '信息板数据'}


class Editor(TkinterDnD.Tk):
    def __init__(self, visible=True):
        # Render at the screen's native DPI instead of letting Windows stretch a bitmap.
        if sys.platform == 'win32':
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except (AttributeError, OSError):
                ctypes.windll.user32.SetProcessDPIAware()
        # tkdnd relies on this variable, which can be absent in launcher environments.
        architecture = os.environ.get('PROCESSOR_ARCHITECTURE')
        if sys.platform == 'win32':
            os.environ['PROCESSOR_ARCHITECTURE'] = {
                'win-amd64': 'AMD64', 'win-arm64': 'ARM64', 'win32': 'x86'
            }[sysconfig.get_platform()]
        try:
            super().__init__()
        finally:
            if architecture is None:
                os.environ.pop('PROCESSOR_ARCHITECTURE', None)
            else:
                os.environ['PROCESSOR_ARCHITECTURE'] = architecture
        if not visible:
            self.withdraw()
        self.ui_scale = self.winfo_fpixels('1i') / 96
        # Tk's Windows defaults can fall back to small bitmap Chinese glyphs.
        for name in ('TkDefaultFont', 'TkTextFont', 'TkMenuFont', 'TkHeadingFont',
                     'TkCaptionFont', 'TkSmallCaptionFont', 'TkIconFont', 'TkTooltipFont', 'TkFixedFont'):
            tkfont.nametofont(name).configure(family='Microsoft YaHei UI', size=10)
        self.option_add('*Font', 'TkDefaultFont')
        style = ttk.Style(self)
        style.theme_use('clam')
        self.configure(background='#161b22')
        self.option_add('*Background', '#161b22')
        self.option_add('*Foreground', '#e6edf3')
        self.option_add('*selectBackground', '#264f78')
        self.option_add('*selectForeground', '#ffffff')
        self.option_add('*insertBackground', '#e6edf3')
        self.option_add('*Listbox.background', '#21262d')
        self.option_add('*Listbox.foreground', '#e6edf3')
        style.configure('.', font='TkDefaultFont', background='#161b22', foreground='#e6edf3',
                        fieldbackground='#0d1117', bordercolor='#394452', lightcolor='#394452', darkcolor='#161b22')
        style.configure('TButton', background='#21262d', padding=6)
        style.map('TButton', background=[('disabled', '#1b2028'), ('pressed', '#264f78'), ('active', '#303b49')],
                  foreground=[('disabled', '#758190')])
        style.map('TCheckbutton', background=[('active', '#21262d')], foreground=[('disabled', '#758190')])
        self.checkbox_images = self.make_checkbox_images()
        off, on, disabled_off, disabled_on = self.checkbox_images
        style.element_create('Large.Checkbutton.indicator', 'image', off,
                             ('disabled', 'selected', disabled_on), ('disabled', disabled_off), ('selected', on))
        def large_indicator(layout):
            return [('Large.Checkbutton.indicator' if name == 'Checkbutton.indicator' else name,
                     dict(options, **({'children': large_indicator(options['children'])} if 'children' in options else {})))
                    for name, options in layout]
        style.layout('TCheckbutton', large_indicator(style.layout('TCheckbutton')))
        style.map('TCombobox', fieldbackground=[('readonly', '#0d1117')], foreground=[('readonly', '#e6edf3')])
        style.configure('Treeview', background='#0d1117', fieldbackground='#0d1117', foreground='#e6edf3')
        style.map('Treeview', background=[('selected', '#264f78')], foreground=[('selected', '#ffffff')])
        style.configure('Horizontal.TScrollbar', background='#394452', troughcolor='#161b22', arrowcolor='#e6edf3')
        style.configure('Vertical.TScrollbar', background='#394452', troughcolor='#161b22', arrowcolor='#e6edf3')
        style.configure('Treeview', rowheight=round(25 * self.ui_scale))
        self.title('ArTI 博客编辑工具')
        self.geometry(f'{round(1250 * self.ui_scale)}x{round(800 * self.ui_scale)}')
        self.minsize(round(760 * self.ui_scale), round(500 * self.ui_scale))
        self.answers = queue.Queue()
        self.waiting_for_input = False
        self.article_prompt = False
        self.directory_root = None
        self.busy = False
        self.cancelled = threading.Event()
        self.events = queue.Queue()
        self.category = None
        self.region = None
        self.page = 'categories'
        self.steps = []
        self.active_step = None
        self.selected_step = None
        self.stage_errors = 0
        self.process_options = tuple(PROCESS_OPTIONS)
        self.data_options = tuple(DATA_OPTIONS)
        self.auto_publish_data = False
        self.reverse_publish = False
        self.publish_dialog = None
        self.config_buttons = []
        self.task_buttons = {}
        settings = {}
        try:
            settings = json.loads(SETTINGS.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            pass
        home = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else ROOT
        default = home.parent / 'ArTI-32-a.github.io'
        self.project = tk.StringVar(value=settings.get('project', str(default)))
        self.source = tk.StringVar(value=settings.get('source', ''))
        self.collection = tk.StringVar(value=settings.get('collection', 'CTF'))
        self.task = tk.StringVar(value=next(iter(TASKS)))
        self.status = tk.StringVar(value='就绪：选择博客目录和操作，再开始。')
        self.backup = tk.BooleanVar(value=True)
        panes = ttk.Panedwindow(self, orient='horizontal')
        panes.pack(fill='both', expand=True)
        content = ttk.Frame(panes)
        sidebar = ttk.Frame(panes, padding=(8, 12, 12, 12), width=280)
        panes.add(content, weight=4)
        panes.add(sidebar, weight=1)
        # Set the initial split once; subsequent dragging stays under user control.
        def initial_split(event):
            if event.width > 1:
                panes.sashpos(0, round(event.width * 0.82))
                panes.unbind('<Configure>')
        panes.bind('<Configure>', initial_split)
        route = ttk.Frame(content, padding=12)
        route.pack(fill='x')
        self.back_button = ttk.Button(route, text='← 返回', command=self.go_back)
        self.back_button.pack(side='left')
        self.breadcrumb = tk.StringVar(value='选择大类')
        ttk.Label(route, textvariable=self.breadcrumb, font=('Microsoft YaHei UI', 13)).pack(side='left', padx=15)
        self.navigation = ttk.Frame(content, padding=(12, 0, 12, 6))
        self.navigation_buttons = []
        self.workspace = ttk.Frame(content)
        top = ttk.Frame(self.workspace, padding=12)
        top.pack(fill='x')
        ttk.Label(top, text='博客输出目录').grid(row=0, column=0, padx=5)
        self.project_input = ttk.Entry(top, textvariable=self.project)
        self.project_input.grid(row=0, column=1, sticky='ew')
        ttk.Button(top, text='选择目录', command=self.choose_project).grid(row=0, column=2, padx=5)
        ttk.Label(top, text='输入父目录').grid(row=1, column=0, padx=5)
        self.source_input = ttk.Entry(top, textvariable=self.source)
        self.source_input.grid(row=1, column=1, sticky='ew', pady=5)
        ttk.Button(top, text='选择输入目录', command=self.choose_source).grid(row=1, column=2)
        ttk.Label(top, text='文章处理读取 _Prepare；目录和题目数据读取博客正式集合，排除 _ 开头的内容。').grid(row=2, column=1, sticky='w')
        ttk.Label(top, text='处理规则').grid(row=3, column=0)
        self.collection_selector = ttk.Combobox(top, textvariable=self.collection, values=('CTF', 'DF'), state='readonly', width=10)
        self.collection_selector.grid(row=3, column=1, sticky='w', pady=5)
        self.task_cards = ttk.Frame(top)
        self.task_cards.grid(row=4, column=0, columnspan=3, sticky='ew', pady=10)
        ttk.Checkbutton(top, text='写入前备份被修改文件（含图片）', variable=self.backup).grid(row=5, column=1, sticky='w')
        top.columnconfigure(1, weight=1)
        output = ttk.Frame(self.workspace)
        workflow = ttk.Frame(output)
        workflow.pack(fill='x')
        ttk.Label(workflow, text='执行流程 · 点击步骤查看独立输出').pack(side='left')
        ttk.Button(workflow, text='查看当前步骤', command=self.follow_step).pack(side='right')
        self.flow = tk.Canvas(output, height=round(82 * self.ui_scale), background='#161b22', highlightthickness=0)
        self.flow.pack(fill='x', pady=(5, 0))
        flow_scroll = ttk.Scrollbar(output, orient='horizontal', command=self.flow.xview)
        flow_scroll.pack(fill='x')
        self.flow.configure(xscrollcommand=flow_scroll.set)
        self.log_title = tk.StringVar(value='步骤输出')
        ttk.Label(output, textvariable=self.log_title).pack(anchor='w', pady=(6, 4))
        self.log = scrolledtext.ScrolledText(output, wrap='word', font=('Microsoft YaHei UI', 10), background='#0d1117', foreground='#e6edf3', insertbackground='#e6edf3', selectbackground='#264f78', state='disabled')
        self.log.vbar.destroy()
        self.log.vbar = ttk.Scrollbar(self.log.frame, orient='vertical', command=self.log.yview)
        self.log.vbar.pack(side='right', fill='y')
        self.log.configure(yscrollcommand=self.log.vbar.set)
        bottom = ttk.Frame(self.workspace, padding=12)
        bottom.pack(side='bottom', fill='x')
        ttk.Label(bottom, text='回车发送；留空跳过。目录提示时可拖入一个文件夹，验证通过后自动提交。').pack(anchor='w')
        row = ttk.Frame(bottom)
        row.pack(fill='x', pady=5)
        self.input = ttk.Entry(row)
        self.input.pack(side='left', fill='x', expand=True)
        self.input.bind('<Return>', lambda _: self.send())
        for widget, field in ((self.input, 'answer'), (self.project_input, 'project'), (self.source_input, 'source')):
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind('<<Drop>>', lambda event, target=field: self.drop_directory(event, target))
        ttk.Button(row, text='选择路径', command=self.choose_input).pack(side='left', padx=4)
        ttk.Button(row, text='发送', command=self.send).pack(side='left')
        self.start_button = ttk.Button(row, text='开始', command=self.toggle_run)
        self.start_button.pack(side='left', padx=4)
        ttk.Label(bottom, textvariable=self.status).pack(anchor='w')
        output.pack(fill='both', expand=True, padx=12)
        ttk.Label(sidebar, text='目录树').pack(anchor='w', pady=(0, 6))
        self.directory_confirm = ttk.Button(sidebar, text='确认', command=self.submit_tree_directory, state='disabled')
        self.directory_confirm.pack(side='bottom', fill='x', pady=(5, 0))
        self.directory_create = ttk.Button(sidebar, text='新建文件夹', command=self.create_tree_directory, state='disabled')
        self.directory_create.pack(side='bottom', fill='x', pady=(5, 0))
        self.directory_tree = ttk.Treeview(sidebar, columns=('path',), displaycolumns=(), show='tree', selectmode='browse')
        self.directory_tree.column('#0', width=260)
        scrollbar = ttk.Scrollbar(sidebar, orient='vertical', command=self.directory_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.directory_tree.configure(yscrollcommand=scrollbar.set)
        self.directory_tree.pack(side='left', fill='both', expand=True)
        self.directory_tree.bind('<<TreeviewOpen>>', self.expand_tree_directory)
        self.directory_tree.bind('<<TreeviewSelect>>', self.update_directory_confirm)
        self.directory_tree.bind('<Double-1>', self.open_tree_directory)
        self.project.trace_add('write', self.refresh_directory_tree)
        self.task.trace_add('write', self.preview_workflow)
        self.collection.trace_add('write', self.preview_workflow)
        self.refresh_directory_tree()
        self.log.pack(side='left', fill='both', expand=True)
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.show_categories()
        self.after(40, self.poll)

    def make_checkbox_images(self):
        """DPI-scaled checkbox artwork independent of font fallback glyphs."""
        scale = self.ui_scale
        size, gap = round(20 * scale), round(4 * scale)
        stroke = max(1, round(2 * scale))
        images = []
        for disabled in (False, True):
            color = '#758190' if disabled else '#ffffff'
            for checked in (False, True):
                icon = tk.PhotoImage(master=self, width=size + gap, height=size + gap)
                icon.put(color, to=(0, 0, size, stroke))
                icon.put(color, to=(0, size-stroke, size, size))
                icon.put(color, to=(0, 0, stroke, size))
                icon.put(color, to=(size-stroke, 0, size, size))
                if checked:
                    points = [(round(x * size), round(y * size)) for x, y in ((.23, .49), (.43, .69), (.78, .28))]
                    for (x1, y1), (x2, y2) in zip(points, points[1:]):
                        count = max(abs(x2-x1), abs(y2-y1))
                        for index in range(count + 1):
                            x, y = round(x1+(x2-x1)*index/count), round(y1+(y2-y1)*index/count)
                            icon.put(color, to=(x, y, x+stroke, y+stroke))
                images.append(icon)
        return images

    def navigation_page(self, title):
        self.workspace.pack_forget()
        self.navigation.pack(fill='x')
        self.navigation_buttons.clear()
        for widget in self.navigation.winfo_children():
            widget.destroy()
        self.breadcrumb.set(title)
        self.back_button.configure(state='normal')

    def show_categories(self):
        if self.busy:
            return
        self.category = None
        self.region = None
        self.page = 'categories'
        self.navigation_page('选择大类')
        self.back_button.configure(state='disabled')
        self.show_category_row()

    def show_category_row(self, *, compact=False):
        if not compact:
            ttk.Label(self.navigation, text='选择要进行的操作', font=('Microsoft YaHei UI', 19)).pack(pady=(30, 20))
        row = ttk.Frame(self.navigation)
        row.pack(fill='x')
        for column, category in enumerate(CATEGORIES):
            row.columnconfigure(column, weight=1, uniform='category')
            button = ttk.Button(row, text=category,
                command=lambda value=category: self.choose_category(value))
            button.grid(row=0, column=column, sticky='ew', padx=4, ipady=10)
            self.navigation_buttons.append(button)
            if category == self.category:
                button.state(['pressed'])

    def choose_category(self, category):
        if self.busy or category not in CATEGORIES:
            return
        in_workspace = self.page == 'workspace'
        if in_workspace and category == self.category:
            return
        self.category = category
        self.region = None
        if category == '修复文档':
            self.show_workspace()
        elif in_workspace:
            self.choose_region('WP')
        else:
            self.show_regions()

    def show_regions(self):
        self.page = 'regions'
        self.region = None
        self.navigation_page(self.category + ' / 选择区域')
        self.show_category_row()
        self.show_region_row()
        ttk.Label(self.navigation, text='选择处理区域', font=('Microsoft YaHei UI', 19)).pack(pady=(30, 10))
        ttk.Label(self.navigation, text='目前仅开放 WP，其余区域暂为空。').pack(pady=10)

    def show_region_row(self):
        ttk.Separator(self.navigation, orient='horizontal').pack(fill='x', pady=5)
        row = ttk.Frame(self.navigation)
        row.pack(fill='x')
        for column, region in enumerate(REGIONS):
            row.columnconfigure(column, weight=1, uniform='region')
            text = region if region == 'WP' else region + '（暂未开放）'
            button = ttk.Button(row, text=text,
                command=lambda value=region: self.choose_region(value))
            button.grid(row=0, column=column, sticky='ew', padx=4, ipady=3)
            self.navigation_buttons.append(button)
            if region == self.region:
                button.state(['pressed'])

    def choose_region(self, region):
        if self.busy or self.category not in ('格式化文档', '批量处理数据'):
            return
        if region != 'WP':
            messagebox.showinfo('暂无内容', region + ' 区域暂未开放。', parent=self)
            return
        if self.page == 'workspace' and self.region == region:
            return
        self.region = region
        self.show_workspace()

    def show_workspace(self):
        self.page = 'workspace'
        parts = [self.category]
        if self.region:
            parts.append(self.region)
        self.navigation_page(' / '.join(parts))
        self.show_category_row(compact=True)
        if self.region:
            self.show_region_row()
        self.workspace.pack(fill='both', expand=True)
        tasks = UI_TASKS[self.category]
        self.show_task_buttons(tasks)
        self.task.set(tasks[0])
        self.status.set('选择处理方式后开始；尚未执行任何文件操作。')
        self.back_button.configure(state='normal')

    def go_back(self):
        if self.busy:
            return
        if self.page == 'workspace' and self.category != '修复文档':
            self.show_regions()
        else:
            self.show_categories()

    def show_task_buttons(self, tasks):
        self.config_buttons = []
        for child in self.task_cards.winfo_children():
            child.destroy()
        for column in range(self.task_cards.grid_size()[0]):
            self.task_cards.columnconfigure(column, weight=0, uniform='')
        self.task_buttons = {}
        for column, task in enumerate(tasks):
            self.task_cards.columnconfigure(column, weight=1, uniform='task')
            card = ttk.Frame(self.task_cards)
            card.grid(row=0, column=column, sticky='nsew', padx=4)
            button = ttk.Button(card, text=('取消发布' if self.reverse_publish and TASKS[task] == 'publish' else TASK_LABELS.get(task, task)),
                                command=lambda value=task: self.select_task(value))
            button.pack(fill='both', expand=True, ipady=14)
            self.task_buttons[task] = button
            if TASKS[task] in ('process', 'data', 'publish'):
                self.config_button = ttk.Button(card, text='配置', width=6, command=lambda value=task: self.configure_process(value))
                self.config_button.place(relx=1, rely=1, anchor='se', x=-4, y=-4)
                self.config_buttons.append(self.config_button)
            if TASKS[task] == 'publish':
                reverse_button = ttk.Button(card, text='逆', width=3, command=self.toggle_publication)
                reverse_button.place(relx=0, rely=1, anchor='sw', x=4, y=-4)
                self.config_buttons.append(reverse_button)

    def toggle_publication(self):
        if self.busy:
            return
        self.reverse_publish = not self.reverse_publish
        self.task_buttons['发布'].configure(text='取消发布' if self.reverse_publish else '发布')
        self.select_task('发布')

    def select_task(self, task):
        if not self.busy and task in UI_TASKS.get(self.category, ()):
            self.task.set(task)

    def configure_process(self, task=None):
        if self.busy:
            return
        operation = TASKS[task or self.task.get()]
        if operation == 'publish':
            return self.configure_publication()
        is_data = operation == 'data'
        available = DATA_OPTIONS if is_data else PROCESS_OPTIONS
        current = self.data_options if is_data else self.process_options
        dialog = tk.Toplevel(self)
        dialog.withdraw()
        dialog.title(('生成数据' if is_data else '处理文章') + ' · 配置')
        dialog.transient(self)
        dialog.resizable(False, False)
        body = ttk.Frame(dialog, padding=20)
        body.pack(fill='both', expand=True)
        ttk.Label(body, text='选择需要执行的功能，按下列顺序处理：').pack(anchor='w', pady=(0, 10))
        choices = {}
        for key, label in available.items():
            variable = tk.BooleanVar(value=key in current)
            choices[key] = variable
            check = ttk.Checkbutton(body, text=label, variable=variable)
            check.pack(anchor='w', pady=4)
            if key == 'downloads' and self.collection.get() != 'CTF':
                check.state(['disabled'])
        footer = ttk.Frame(body)
        footer.pack(fill='x', pady=(15, 0))
        def save():
            selected = tuple(key for key, variable in choices.items() if variable.get())
            try:
                data_selection(selected) if is_data else process_selection(selected, self.collection.get())
            except ValueError as error:
                messagebox.showwarning('请选择功能', str(error), parent=dialog)
                return
            if is_data:
                self.data_options = selected
            else:
                self.process_options = selected
            self.preview_workflow()
            dialog.destroy()
        ttk.Button(footer, text='全选', command=lambda: [value.set(True) for value in choices.values()]).pack(side='left')
        ttk.Button(footer, text='取消', command=dialog.destroy).pack(side='right')
        ttk.Button(footer, text='确定', command=save).pack(side='right', padx=6)
        dialog.bind('<Escape>', lambda _: dialog.destroy())
        dialog.update_idletasks()
        width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
        dialog.geometry(f'{width}x{height}+{max(0, (dialog.winfo_screenwidth()-width)//2)}+{max(0, (dialog.winfo_screenheight()-height)//2)}')
        dialog.deiconify()
        dialog.grab_set()

    def configure_publication(self):
        dialog = tk.Toplevel(self)
        dialog.withdraw()
        dialog.title(('取消发布' if self.reverse_publish else '发布') + ' · 配置')
        dialog.transient(self)
        body = ttk.Frame(dialog, padding=20)
        body.pack(fill='both', expand=True)
        auto = tk.BooleanVar(value=self.auto_publish_data)
        ttk.Checkbutton(body, text=('取消发布后' if self.reverse_publish else '发布后') + '自动生成数据', variable=auto).pack(anchor='w')
        ttk.Label(body, text='沿用旁边“生成数据”的配置，不在这里单独设置。').pack(anchor='w', pady=12)
        def save():
            self.auto_publish_data = auto.get()
            self.preview_workflow()
            dialog.destroy()
        ttk.Button(body, text='确定', command=save).pack(side='left')
        ttk.Button(body, text='取消', command=dialog.destroy).pack(side='right')
        self.center_dialog(dialog)
        dialog.grab_set()

    def center_dialog(self, dialog):
        dialog.update_idletasks()
        width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
        dialog.geometry(f'{width}x{height}+{max(0, (dialog.winfo_screenwidth()-width)//2)}+{max(0, (dialog.winfo_screenheight()-height)//2)}')
        dialog.deiconify()

    def selected_options(self):
        operation = TASKS[self.task.get()]
        if operation == 'publish':
            return {'auto_data': self.auto_publish_data, 'data': tuple(self.data_options), 'reverse': self.reverse_publish}
        return tuple(self.data_options if operation == 'data' else self.process_options)

    def show_publish_dialog(self, prompt):
        dialog = tk.Toplevel(self)
        self.publish_dialog = dialog
        dialog.withdraw()
        dialog.title(prompt.collection + (' · 选择已发布文章取消发布' if prompt.reverse else ' · 选择草稿发布'))
        dialog.transient(self)
        body = ttk.Frame(dialog, padding=16)
        body.pack(fill='both', expand=True)
        ttk.Label(body, text=('勾选需要取消发布的文章，确认后变为草稿，原日期保留。' if prompt.reverse else '勾选需要发布的文章，确认后状态与发布日期会一起更新。')).pack(anchor='w', pady=(0, 10))
        area = ttk.Frame(body)
        area.pack(fill='both', expand=True)
        tree = ttk.Treeview(area, show='tree', selectmode='browse', height=14)
        tree.tag_configure('folder', foreground='#939da9')
        tree.tag_configure('article', foreground='#ffffff')
        tree.column('#0', width=round(540 * self.ui_scale))
        scroll = ttk.Scrollbar(area, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        tree.pack(fill='both', expand=True)
        folders = {(): tree.insert('', 'end', text=prompt.collection, open=True, tags=('folder',))}
        leaves, selected = {}, set()
        for name, title in prompt.articles:
            parts = Path(name).parts
            for depth in range(1, len(parts)):
                key = parts[:depth]
                if key not in folders:
                    folders[key] = tree.insert(folders[key[:-1]], 'end', text=parts[depth-1], open=True, tags=('folder',))
            item = tree.insert(folders[parts[:-1]], 'end', text=parts[-1], image=self.checkbox_images[0], tags=('article',))
            leaves[item] = name
        self.publish_tree = tree
        self.publish_selected = selected
        def toggle(item):
            if item in leaves:
                name = leaves[item]
                selected.remove(name) if name in selected else selected.add(name)
                tree.item(item, image=self.checkbox_images[1 if name in selected else 0])
        tree.bind('<Button-1>', lambda event: toggle(tree.identify_row(event.y)))
        tree.bind('<space>', lambda _: (toggle(tree.focus()), 'break')[-1])
        footer = ttk.Frame(body)
        footer.pack(fill='x', pady=(12, 0))
        def submit(confirm):
            self.answers.put(json.dumps([name for name, _ in prompt.articles if name in selected], ensure_ascii=False) if confirm else '')
            self.waiting_for_input = False
            self.publish_dialog = None
            self.input.configure(state='normal')
            if self.active_step is not None:
                self.steps[self.active_step]['state'] = '运行中'
                self.select_step(self.selected_step)
            dialog.destroy()
        ttk.Button(footer, text='确认', command=lambda: submit(True)).pack(side='left')
        ttk.Button(footer, text='取消', command=lambda: submit(False)).pack(side='right')
        dialog.protocol('WM_DELETE_WINDOW', lambda: submit(False))
        dialog.bind('<Escape>', lambda _: submit(False))
        self.input.configure(state='disabled')
        self.center_dialog(dialog)
        dialog.grab_set()

    def write(self, text):
        self.log.configure(state='normal')
        self.log.insert('end', text)
        self.log.see('end')
        self.log.configure(state='disabled')

    def preview_workflow(self, *_):
        if not self.busy:
            for task, button in self.task_buttons.items():
                button.state(['pressed'] if task == self.task.get() else ['!pressed'])
            try:
                self.reset_workflow()
            except ValueError:
                self.steps = []
                self.active_step = None
                self.selected_step = None
                self.flow.delete('all')
                self.log_title.set('请配置当前规则下需要执行的功能')
                self.log.configure(state='normal')
                self.log.delete('1.0', 'end')
                self.log.configure(state='disabled')

    def reset_workflow(self):
        self.steps = [dict(title=title, state='等待', logs=[]) for title in workflow_steps(self.task.get(), self.collection.get(), self.selected_options())]
        self.active_step = None
        self.selected_step = 0
        self.stage_errors = 0
        self.select_step(0)

    def draw_workflow(self):
        self.flow.delete('all')
        scale = self.ui_scale
        colors = {'等待': '#8c959f', '运行中': '#58a6ff', '等待输入': '#e3b341',
                  '完成': '#3fb950', '有错误': '#ff7b72', '失败': '#ff7b72', '已停止': '#e3b341', '未执行': '#8c959f'}
        for index, step in enumerate(self.steps):
            x = 8 + index * 182
            color = colors[step['state']]
            if index:
                self.flow.create_line(x - 20, 40, x - 3, 40, fill='#afb8c1', arrow='last')
            tag = f'step{index}'
            self.flow.create_rectangle(x, 8, x + 160, 72, fill='#21262d',
                outline=color if index == self.selected_step else '#394452',
                width=2 if index == self.selected_step else 1, tags=tag)
            title = step['title'].split(' / ')[-1]
            if '完整重建' in title:
                title = '重建目录与题目' if TASKS[self.task.get()] == 'data' else '重建集合数据'
            self.flow.create_text(x + 10, 24, text=f'{index + 1}  {title}', anchor='w', fill='#e6edf3',
                                  width=144, font=('Microsoft YaHei UI', 10), tags=tag)
            self.flow.create_text(x + 10, 54, text='● ' + step['state'], anchor='w', fill=color,
                                  font=('Microsoft YaHei UI', 10), tags=tag)
            self.flow.tag_bind(tag, '<Button-1>', lambda _, i=index: self.select_step(i))
        # Canvas coordinates are pixels; fonts use points and already follow DPI.
        self.flow.scale('all', 0, 0, scale, scale)
        for item in self.flow.find_all():
            if self.flow.type(item) == 'text':
                self.flow.itemconfigure(item, width=144 * scale)
        self.flow.configure(scrollregion=(0, 0, max(1, len(self.steps) * 182 * scale), 80 * scale))

    def select_step(self, index):
        self.selected_step = index
        step = self.steps[index]
        self.log_title.set(step['title'] + ' · ' + step['state'])
        self.log.configure(state='normal')
        self.log.delete('1.0', 'end')
        self.log.configure(state='disabled')
        self.write(''.join(step['logs']))
        self.draw_workflow()

    def follow_step(self):
        if self.active_step is not None:
            self.select_step(self.active_step)
            total = max(1, len(self.steps) * 182 * self.ui_scale)
            self.flow.xview_moveto(max(0, (self.active_step * 182 * self.ui_scale - self.flow.winfo_width() / 2 + 90 * self.ui_scale) / total))

    def begin_step(self, title, errors):
        following = self.active_step is None or self.selected_step == self.active_step
        if self.active_step is not None:
            self.steps[self.active_step]['state'] = '有错误' if errors > self.stage_errors else '完成'
        self.active_step = next(i for i, step in enumerate(self.steps) if step['title'] == title)
        self.stage_errors = errors
        self.steps[self.active_step]['state'] = '运行中'
        if following:
            self.follow_step()
        else:
            self.select_step(self.selected_step)

    def append_step_log(self, text):
        if self.active_step is not None:
            self.steps[self.active_step]['logs'].append(text)
            if self.selected_step == self.active_step:
                self.write(text)

    def finish_workflow(self, outcome, errors):
        if self.active_step is not None:
            self.steps[self.active_step]['state'] = (
                outcome if outcome != '完成' else ('有错误' if errors > self.stage_errors else '完成'))
        for step in self.steps:
            if step['state'] == '等待':
                step['state'] = '未执行'
        self.select_step(self.selected_step)

    def refresh_directory_tree(self, *_):
        tree = self.directory_tree
        tree.delete(*tree.get_children())
        if self.project.get().strip():
            try:
                root = Path(self.project.get()).resolve()
                if root.is_dir():
                    item = tree.insert('', 'end', text=root.name or str(root), values=(str(root),), open=True)
                    self.load_tree_directories(item, root)
                    for child in tree.get_children(item):
                        if tree.item(child, 'text') in ('src', 'public'):
                            self.open_tree_node(child)
            except (OSError, ValueError, RuntimeError):
                pass
        self.update_directory_confirm()

    def load_tree_directories(self, item, directory):
        tree = self.directory_tree
        try:
            children = sorted(directory.iterdir(), key=lambda child: child.name.casefold())
            for child in children:
                if child.name.startswith(('.', '_')) or child.name.casefold() in ('node_modules', 'build', 'dist'):
                    continue
                if child.is_dir() and not child.is_symlink() and not child.is_junction():
                    node = tree.insert(item, 'end', text=child.name, values=(str(child),))
                    tree.insert(node, 'end')
        except OSError:
            return

    def expand_tree_directory(self, _):
        item = self.directory_tree.focus()
        if item:
            self.open_tree_node(item)

    def open_tree_node(self, item):
        tree = self.directory_tree
        values = tree.item(item, 'values')
        if not values:
            return
        children = tree.get_children(item)
        if len(children) == 1 and not tree.item(children[0], 'values'):
            tree.delete(children[0])
            self.load_tree_directories(item, Path(values[0]))
        tree.item(item, open=True)

    def tree_selection(self):
        selected = self.directory_tree.selection()
        values = self.directory_tree.item(selected[0], 'values') if selected else ()
        return values[0] if values else None

    def selected_tree_directory(self):
        if not self.busy or not self.waiting_for_input or self.directory_root is None:
            return None
        return self.tree_selection()

    def update_directory_confirm(self, *_):
        self.directory_confirm.configure(state='normal' if self.selected_tree_directory() else 'disabled')
        can_create = self.tree_selection() and (not self.busy or self.selected_tree_directory())
        self.directory_create.configure(state='normal' if can_create else 'disabled')

    def create_tree_directory(self):
        selected = self.tree_selection()
        if selected is None or (self.busy and not self.selected_tree_directory()):
            return
        name = simpledialog.askstring('新建文件夹', '输入文件夹名称：', parent=self)
        if name is None:
            return
        name = name.strip()
        try:
            if not name or Path(name).name != name or isreserved(name):
                raise ValueError('请输入单个有效的文件夹名称。')
            if name.startswith(('.', '_')) or name.casefold() in ('node_modules', 'build', 'dist'):
                raise ValueError('该名称会被目录树隐藏，请使用其他名称。')
            root = self.directory_root if self.busy else Path(self.project.get())
            parent = contained_path(root, selected)
            target = parent / name
            target.mkdir()
        except (OSError, ValueError) as error:
            messagebox.showerror('无法新建文件夹', str(error), parent=self)
            return

        tree = self.directory_tree
        item = tree.selection()[0]
        tree.delete(*tree.get_children(item))
        self.load_tree_directories(item, parent)
        tree.item(item, open=True)
        for child in tree.get_children(item):
            if tree.item(child, 'values') == (str(target),):
                tree.selection_set(child)
                tree.focus(child)
                tree.see(child)
                break
        self.update_directory_confirm()

    def open_tree_directory(self, event):
        tree = self.directory_tree
        item = tree.identify_row(event.y)
        if not item or not tree.item(item, 'values'):
            return
        self.open_tree_node(item)
        self.scroll_tree_to_top(item)
        return 'break'

    def scroll_tree_to_top(self, item):
        tree = self.directory_tree
        tree.see(item)
        tree.update_idletasks()
        bounds = tree.bbox(item)
        if bounds:
            _, y, _, height = bounds
            tree.yview_scroll(y // height, 'units')

    def reveal_directory_prompt(self, root):
        tree = self.directory_tree
        try:
            relative = Path(root).resolve().relative_to(Path(self.project.get()).resolve())
        except (ValueError, OSError, RuntimeError):
            return
        roots = tree.get_children()
        if not roots:
            return
        item = roots[0]
        for name in relative.parts:
            self.open_tree_node(item)
            item = next((child for child in tree.get_children(item)
                         if tree.item(child, 'text').casefold() == name.casefold()), None)
            if item is None:
                return
        pending = [item]
        while pending:
            node = pending.pop()
            self.open_tree_node(node)
            pending.extend(tree.get_children(node))
        tree.selection_set(item)
        tree.focus(item)
        self.scroll_tree_to_top(item)

    def submit_tree_directory(self):
        selected = self.selected_tree_directory()
        if selected is None or not self.validate_directory(selected):
            return
        self.input.delete(0, 'end')
        self.input.insert(0, selected)
        self.send()

    def choose_project(self):
        selected = filedialog.askdirectory(title='选择博客根目录')
        if selected:
            self.project.set(selected)

    def choose_source(self):
        selected = filedialog.askdirectory(title='选择输入父目录（其中应包含 _Prepare）')
        if selected:
            self.source.set(selected)

    def choose_input(self):
        selected = filedialog.askdirectory(title='选择要输入的目录')
        if selected:
            if self.directory_root is not None and not self.validate_directory(selected):
                return
            self.input.delete(0, 'end')
            self.input.insert(0, selected)

    def validate_directory(self, value):
        try:
            directory = contained_path(self.directory_root, value)
            if not directory.is_dir():
                raise ValueError('拖入的路径不是现有文件夹')
            return True
        except (OSError, ValueError) as error:
            self.status.set('目录无效，请重新拖入或输入。')
            self.write(f'[{dt.datetime.now():%H:%M:%S}] [提示] {error}；请重新拖入或输入。\n')
            return False

    def drop_directory(self, event, field='answer'):
        try:
            paths = self.tk.splitlist(event.data)
            if field == 'answer' and self.busy and self.waiting_for_input and self.article_prompt:
                if not paths or any(not Path(p).is_file() or Path(p).suffix.lower() != '.md' for p in paths):
                    raise ValueError('请拖入 .md 文章文件')
                self.input.delete(0, 'end')
                self.input.insert(0, json.dumps(list(paths), ensure_ascii=False))
                self.send()
                return COPY
            if len(paths) != 1 or not Path(paths[0]).is_dir():
                raise ValueError('请一次拖入一个文件夹')
            selected = str(Path(paths[0]).resolve())
            if field != 'answer':
                if self.busy:
                    raise ValueError('执行期间不能更换输入或输出目录')
                getattr(self, field).set(selected)
            else:
                if not self.waiting_for_input or self.directory_root is None:
                    raise ValueError('请在出现目录输入提示后再拖入文件夹')
                if not self.validate_directory(selected):
                    return REFUSE_DROP
                self.input.delete(0, 'end')
                self.input.insert(0, selected)
                self.send()
            return COPY
        except (ValueError, OSError, tk.TclError) as error:
            self.status.set(str(error))
            return REFUSE_DROP

    def toggle_run(self):
        if self.busy:
            self.stop()
        else:
            self.start()

    def start(self):
        if self.busy:
            return
        if (
            self.page != 'workspace' or self.category not in CATEGORIES
            or self.task.get() not in UI_TASKS[self.category]
            or (self.category != '修复文档' and self.region != 'WP')
        ):
            return
        project = Path(self.project.get()).resolve()
        if not (project / 'package.json').is_file() or not (project / 'src').is_dir():
            messagebox.showerror('目录不正确', '请选择含 package.json 和 src 的博客根目录。')
            return
        needs_prepare = TASKS[self.task.get()] not in ('publish', 'test', 'catalog', 'questions') and not (TASKS[self.task.get()] == 'data' and 'boards' not in self.data_options)
        if TASKS[self.task.get()] == 'publish' and self.auto_publish_data and 'boards' in self.data_options:
            needs_prepare = True
        if needs_prepare and not self.source.get().strip():
            messagebox.showerror('输入目录为空', '请选择包含 _Prepare 子目录的输入父目录。')
            return
        source = Path(self.source.get()).resolve() if self.source.get().strip() else project
        if needs_prepare and not (source / '_Prepare').is_dir():
            messagebox.showerror('输入目录不正确', '所选目录下没有 _Prepare 子目录。')
            return
        if not (source / '_Prepare').resolve().is_relative_to(source):
            messagebox.showerror('输入目录不正确', '_Prepare 不能链接到输入父目录之外。')
            return
        collection = self.collection.get()
        if collection not in ('CTF', 'DF'):
            messagebox.showerror('处理规则不正确', '请选择 CTF 或 DF。')
            return
        task, backup = self.task.get(), self.backup.get()
        options = self.selected_options()
        if TASKS[task] in ('process', 'data'):
            try:
                data_selection(options) if TASKS[task] == 'data' else process_selection(options, collection)
            except ValueError as error:
                messagebox.showwarning('请选择功能', str(error), parent=self)
                return
        try:
            SETTINGS.parent.mkdir(parents=True, exist_ok=True)
            SETTINGS.write_text(json.dumps({'project': str(project), 'source': str(source), 'collection': collection}), encoding='utf-8')
        except Exception as error:
            messagebox.showerror('无法启动', str(error))
            return
        self.start_button.configure(text='终止', state='normal')
        self.back_button.configure(state='disabled')
        for button in self.task_buttons.values():
            button.state(['disabled'])
        if self.category in ('格式化文档', '批量处理数据'):
            for button in self.config_buttons:
                button.state(['disabled'])
        self.collection_selector.configure(state='disabled')
        self.busy = True
        for button in self.navigation_buttons:
            button.state(['disabled'])
        self.cancelled.clear()
        self.reset_workflow()
        while not self.answers.empty():
            self.answers.get_nowait()
        self.status.set('执行中；若出现输入提示，请在下方输入后发送。')
        threading.Thread(target=self.run, args=(project, source, collection, task, backup, options), daemon=True).start()

    def ask(self, message):
        self.events.put(('prompt', message))
        while not self.cancelled.is_set():
            try:
                return self.answers.get(timeout=0.1)
            except queue.Empty:
                pass
        raise Cancelled()

    def run(self, project, source, collection, task, backup, options=None):
        ctx = Context(project, lambda text: self.events.put(('text', text)),
                      self.ask, self.cancelled, backup, source=source, collection=collection,
                      stage=lambda title, errors: self.events.put(('stage', (title, errors))))
        outcome = '完成'
        try:
            run_task(ctx, task, options)
            status = '处理完成' if not ctx.errors else f'处理完成，存在 {ctx.errors} 项错误，请检查日志'
        except Cancelled:
            outcome = '已停止'
            ctx.log('停止', '已停止；已写入的文件不会自动回滚。')
            status = '已停止'
        except Exception as error:
            outcome = '失败'
            ctx.log('错误', str(error))
            status = '处理失败，请检查日志'
        self.events.put(('done', (status, outcome, ctx.errors)))

    def send(self):
        if self.publish_dialog is not None:
            return
        if self.busy and self.waiting_for_input:
            value = self.input.get()
            self.waiting_for_input = False
            self.article_prompt = False
            self.directory_root = None
            self.answers.put(value)
            if self.active_step is not None:
                self.steps[self.active_step]['state'] = '运行中'
                self.select_step(self.selected_step)
            self.input.delete(0, 'end')
            self.status.set('执行中；下一次输入提示会显示在这里。')
            self.update_directory_confirm()

    def poll(self):
        for _ in range(10000):
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == 'text':
                self.append_step_log(value)
            elif kind == 'stage':
                self.begin_step(*value)
            elif kind == 'prompt':
                self.waiting_for_input = True
                if self.active_step is not None:
                    self.steps[self.active_step]['state'] = '等待输入'
                    self.follow_step()
                self.article_prompt = isinstance(value, ArticlePrompt)
                self.directory_root = value.root if isinstance(value, DirectoryPrompt) else None
                if self.directory_root is not None:
                    self.reveal_directory_prompt(self.directory_root)
                self.status.set('等待输入：' + value)
                if isinstance(value, PublishPrompt):
                    self.show_publish_dialog(value)
                else:
                    self.input.focus_set()
            else:
                status, outcome, errors = value
                self.finish_workflow(outcome, errors)
                self.waiting_for_input = False
                self.article_prompt = False
                self.directory_root = None
                self.busy = False
                for button in self.navigation_buttons:
                    button.state(['!disabled'])
                self.status.set(status)
                self.start_button.configure(text='开始', state='normal')
                self.back_button.configure(state='normal')
                for button in self.task_buttons.values():
                    button.state(['!disabled'])
                if self.category in ('格式化文档', '批量处理数据'):
                    for button in self.config_buttons:
                        button.state(['!disabled'])
                self.collection_selector.configure(state='readonly')
        self.update_directory_confirm()
        self.after(40, self.poll)

    def stop(self):
        self.cancelled.set()
        if self.publish_dialog is not None:
            self.publish_dialog.destroy()
            self.publish_dialog = None
            self.input.configure(state='normal')
        self.waiting_for_input = False
        self.article_prompt = False
        self.directory_root = None
        self.update_directory_confirm()
        if self.busy:
            self.start_button.configure(text='开始', state='disabled')
            self.status.set('已请求停止；网络下载最多等待当前请求超时。')

    def close(self):
        if self.busy:
            if not messagebox.askyesno('任务尚未结束', '停止正在执行的任务并关闭窗口？'):
                return
            self.stop()
        self.destroy()


if __name__ == '__main__':
    if '--gui-self-test' in sys.argv:
        app = Editor(visible=False)
        try:
            assert app.page == 'categories'
            assert len(CATEGORIES) == 3
            for category in ('格式化文档', '批量处理数据'):
                app.choose_category(category)
                assert app.page == 'regions'
                assert len(REGIONS) == 4
                notices = []
                original_showinfo = messagebox.showinfo
                messagebox.showinfo = lambda *args, **kwargs: notices.append(args)
                try:
                    for region in REGIONS[1:]:
                        app.choose_region(region)
                        assert app.page == 'regions' and app.region is None
                    assert len(notices) == 3
                finally:
                    messagebox.showinfo = original_showinfo
                app.choose_region('WP')
                assert app.page == 'workspace' and app.region == 'WP'
                assert tuple(app.task_buttons) == UI_TASKS[category]
                app.busy = True
                app.go_back()
                assert app.page == 'workspace'
                app.busy = False
                app.go_back()
                assert app.page == 'regions'
                app.go_back()
                assert app.page == 'categories'
            app.choose_category('修复文档')
            assert app.page == 'workspace' and app.region is None
            assert tuple(app.task_buttons) == UI_TASKS['修复文档']
            # Logs belong to their stage even when several stages arrive in one poll.
            app.task.set('修复 SVG')
            app.reset_workflow()
            app.events.put(('stage', ('准备', 0)))
            app.events.put(('text', 'prepare-only\n'))
            app.events.put(('stage', ('CTF / 修复 SVG', 0)))
            app.events.put(('text', 'svg-only\n'))
            app.events.put(('prompt', 'test prompt'))
            app.poll()
            assert app.steps[1]['state'] == '等待输入'
            assert 'svg-only' in app.log.get('1.0', 'end')
            assert 'prepare-only' not in app.log.get('1.0', 'end')
            app.select_step(0)
            assert 'prepare-only' in app.log.get('1.0', 'end')
            assert 'svg-only' not in app.log.get('1.0', 'end')
            app.begin_step('完成汇总', 1)
            assert app.selected_step == 0 and app.steps[1]['state'] == '有错误'
            app.finish_workflow('完成', 1)
            app.reset_workflow()
            app.begin_step('准备', 0)
            app.finish_workflow('已停止', 0)
            assert app.steps[0]['state'] == '已停止'
            assert app.steps[1]['state'] == '未执行'
            app.waiting_for_input = False
            # Reserve the input bar before allocating the remaining space to logs.
            app.geometry('760x500+10000+10000')
            app.deiconify()
            app.update()
            assert app.input.winfo_ismapped()
            assert app.input.winfo_rooty() >= app.winfo_rooty()
            assert app.input.winfo_rooty() + app.input.winfo_height() <= app.winfo_rooty() + app.winfo_height()
            # Exercise the same drop callback used by Explorer, including Tcl paths with spaces.
            import tempfile
            from types import SimpleNamespace
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary) / 'public'
                child = root / '中文 空格'
                child.mkdir(parents=True)
                app.busy = True
                app.waiting_for_input = True
                app.directory_root = root
                outside = SimpleNamespace(data=app.tk.call('list', temporary))
                assert app.drop_directory(outside) == REFUSE_DROP
                assert app.waiting_for_input and app.answers.empty()
                accepted = SimpleNamespace(data=app.tk.call('list', str(child)))
                assert app.drop_directory(accepted) == COPY
                assert app.answers.get_nowait() == str(child.resolve())
                assert not app.waiting_for_input
                app.busy = False
        finally:
            app.destroy()
    elif '--self-test' in sys.argv:
        assert TASKS and CATEGORIES
        assert callable(run_task)
        from engine.data import questions, parse_board
        from engine.formatting import find_images
        assert questions('### A\n```\n## hidden\n```\n### B') == ['A', 'B']
        assert parse_board('<h2>QQ</h2>')[0]['text'] == 'QQ'
        assert len(find_images('!\\[](https://example.com/a.png)')) == 1
    else:
        Editor().mainloop()
