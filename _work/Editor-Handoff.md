# ArTI Editor 独立对话交接记录

整理日期：2026-11-19。本文是历史需求及当前实现的摘要，不是逐字聊天导出。已核对当前安装目录的文件和主要逻辑；历史测试结果不代表本次重新运行过全部测试。

## 给新对话的任务说明

本对话专门维护 ArTI Editor，博客页面和样式的开发留在原对话。先读取本文，再检查 Editor 当前源码及适用的 AGENTS.md；无需重新实现已经完成的功能。当前没有新的待实现需求，读完介绍现状即可，等用户下一个要求。

## 位置和边界

- 当前正式源码及可执行文件：`D:\_Blog\Editor`。
- GUI 入口：`D:\_Blog\Editor\app.py`。
- 正式程序：`D:\_Blog\Editor\ArTIEditor.exe`。
- 博客输出项目：`D:\_Blog\ArTI-32-a.github.io`。
- 原对话的临时开发副本：博客内 `_work/EditorMigration`。
- 原对话的构建产物：博客内 `_work/EditorPythonRelease`、`_work/EditorPythonBuild`。
- 旧 JavaScript 后端：Editor 下 `archive-node`，仅归档参考，不再参与执行。
- 更新前备份：Editor 下 `archive-python/before-功能名-时间戳`。

新对话应以正式 Editor 源码为准，临时副本可能落后。博客源文件不是 Editor 的副本；不要顺带修改博客或文章。用户明确要求修复文章、更新链接等时才扩展范围。

## 用户习惯

- 中文交流，解释具体改动，不要只给计划。
- 明确要求修改时执行；说“代码发这里”“我来改”时只提供代码及分块解释。
- 不要改动无关内容，不提交或推送 Git。
- 功能改好后通常需要同步打包 exe，仅修改 Python 源码不算更新了用户正在使用的程序。
- 更新 exe 前检查程序是否运行；被占用就请用户关闭，不能直接强杀。确认关闭后继续，无需反复询问。
- 输出样式统一，不要每个处理函数各用一套格式。
- 用户只问文章 tags 时，读取新文章后给逗号分隔的建议，不自动写回文章。
- 目录权限以新对话实际配置为准。原对话的可写列表没有包含 Editor，因此正式安装需要工具审批；这不代表用户没有将其添加到界面。

## 已完成的界面

1. 顶部分类：格式化文档、批量处理数据、修复文档。
2. 格式化和批量处理显示第二行分区：WP、Note、Game、World；沿用源码现有文字，后三个未开放，只提示而不进入。
3. 进入有输出框的处理页后，两行分类仍保留，可直接切换；执行中禁用切换。
4. WP 内下拉框选择具体处理方式，CTF / DF 规则独立选择。
5. 输入父目录与博客输出目录分别选择，不再绑定于博客里的 CTF / DF _Prepare。
6. 右侧是贯穿界面高度的目录树，与左侧区域通过可拖动分隔线调整宽度。
7. 底部输入框在小窗口下也保留，日志区域收缩。

### 目录树和拖放

- 树从所选博客根目录开始，仅列文件夹；排除所有以 `.`、`_` 开头的目录，以及 node_modules、build、dist（不区分大小写）。跳过链接/联接目录。
- src、public 默认展开；其余按需加载。
- 双击是展开目录，并尽量把该目录滚到树的最上方，不再直接提交路径。
- 等待目录输入时，树下“确认”按钮把选中路径填入输入框并提交。
- 有“新建文件夹”按钮，校验名称和输出范围，不覆盖已有路径。
- 等待带前缀的路径提示时，自动展开前缀路径、递归展开其后代，并尽量将前缀置顶。例如下载目录提示定位到 public/Download/WpCTF。
- 输入父目录、博客输出目录支持拖入单个文件夹；任务中目录提示支持把文件夹拖到底部输入框，通过范围校验后自动发送。
- 输出目录必须处于当次提示的根目录下；不合法时继续等输入。

## 最新完成：空 _Prepare 可拖入文章

这是原对话最后一次功能更新，已经打包安装。

- 格式化文档分类下的任务在 `_Prepare` 没有可处理 Markdown 时，进入专门的文章输入提示。
- 可以把一篇或多篇 `.md` 文件拖到底部输入框，自动提交；也可以手动输入单个文件路径，空输入跳过。
- 复制文章到所选输入父目录的 `_Prepare` 后继续原任务，拖入的源文件保留。
- 拒绝不存在的文件、非 .md、以 `_` 开头的文件名、同批重名、与目标已有文件冲突的情况。
- 仍要求输入父目录下已有 `_Prepare` 文件夹，不是缺目录时自动创建整个输入流程。
- `engine/core.py` 新增 `ArticlePrompt(str)`；`engine/tasks.py` 的 `import_articles` 校验并复制；`app.py` 根据等待提示类型区分文件拖入和文件夹拖入。
- 历史验证：26 个单元测试通过；真实 GUI 拖入含空格文件名的集成验证通过，复制后继续执行清理，源文件保持原样；exe 自检通过。

## 引擎结构

- `engine/core.py`：Context、统一日志、备份、受限路径、原子写入、停止、Markdown 文件筛选、DirectoryPrompt / ArticlePrompt。
- `engine/tasks.py`：任务清单、分类、阶段编排、导入文章、处理完成后移动文章。
- `engine/formatting.py`：正文标签清理、图片提取、元数据、下载链接、标题识别。
- `engine/data.py`：目录、题目、信息板数据生成。
- `engine/migrate_images.py`：已处理的 HTML 图片迁移。
- `engine/extract_base64.py`：Base64 文件提取及下载链接。
- `engine/fixing.py`：SVG、引号修复。
- `cli.py`：同一个 Python 引擎的命令行入口。
- `test_engine.py`：临时目录中的回归测试。

全部业务已改为 Python，不再通过 Python 调用 JS。

## 任务规则

### 输入和输出

- 格式化文章等任务读取“所选输入父目录/_Prepare”，不再自动读取博客 CTF、DF 的 _Prepare。
- 图片、附件和数据输出到另外选择的博客目录。
- 目录及题目缓存从博客正式 `src/content/CTF` 或 `DF` 完整重建。
- 所有 `_` 开头的文件和目录及其后代不应进入正式集合扫描。
- 目录数据完整同步现状，移除旧路径、已删除文章和被排除的旧记录，不能仅追加旧 data。
- 最新增加：`status: draft` 不进入目录，包括只有草稿的空目录；题目缓存仍保持原规则，不能扩大成删除所有草稿数据。判断位于 `engine/data.py` 组装目录树之前。
- 非法元数据不能导致整个集合旧缓存被清空覆盖。

### 元数据

- 发布时间自动读取本地时间，不再要求用户手动填写；具体对已有日期的保留规则以当前源码为准。
- tags 接受逗号分隔；标签内部连字符不拆分。
- CTF 类型包含 Misc、Crypto、Reverse、Web、PWN、Digit Safety、Osint。
- CTF title 支持可选的 ` - Week1` 等英文/数字后缀；不要改坏既有数字标题格式。

### 图片

- 图片提取生成 HTML：`<img src="..." alt="" style="max-width: 80%; height: auto;">`。
- 兼容语雀导出的转义 Markdown 图片，例如 `!\[](https://...)`。用户希望扩展识别格式，避免先全面清洗正文再识别。
- 提取及迁移的目录输入基准是 public/Picture/WpCTF，DF 对应 WpDF；不用重复输入集合前缀。
- 图片迁移是独立任务，仅迁移文章 HTML img 引用的本地图片，保留文件名、属性和子目录，不重新下载或编号。
- 同一图多次引用只迁移一次；先校验再复制、更新文章，最后删除没有其他受扫描文件引用的旧图。
- 同名相同内容复用，不同内容不覆盖；扫描范围外的引用无法保证检测。

### 下载链接

- 仅 CTF，附件根目录 public/Download/WpCTF。
- 选择附件目录后，只列第一层文件，跳过文件夹；编号支持数字、字母，也可输入文件名。
- 对每个“题目”小节选择附件，生成带 download 属性的 a 标签，显示文字“文件”。
- 插入位置是该“题目”小节末尾、下一个同级或更高级标题之前，不能简单找“答案”标题。这样“提示”等新小节不会误吞附件。
- 对“题目”标题的特殊搜索支持 `###(任意空白)题目(任意后缀)`，其他标题识别规则不变。正常标题、加粗包装标题、代码块排除等沿用现有解析。

### Base64

- 独立任务，不自动加入完整处理。
- 从带 data URL 标记的 HTML/Markdown 引用中提取文件，不处理无标记的裸 Base64 文本。
- 输出相对于 public/ 的指定目录，图片和其他附件均生成 download 下载链接；不是生成 img。
- 保留可用的文件名，冲突时避免覆盖，非法 Base64 保留并报错。

### 完整处理及移动

- 完整处理依次清理 details、提图、清理 font、元数据，CTF 再插入下载链接。
- 最后询问是否把处理好的文章移到博客正式集合下指定目录，空输入跳过。
- 保留输入 _Prepare 内相对路径；目标已存在则拒绝，不覆盖；处理已有错误则不移动。
- 支持跨盘复制后删除源文件。此处删除的是用户同意移动的 _Prepare 文章，不是空 _Prepare 导入前的外部原稿。

### 日志和安全

- 日志统一 `[时:分:秒] [类型] 内容`；相邻处理阶段间空两行。
- 正常执行到末尾输出 `Complete！`，逐文件报错仍有错误统计；停止或异常中断不冒充正常完成。
- 默认覆盖前备份到博客 `_editor_backups/时间戳`，外部输入放 `_input` 中。停止不自动回滚。
- 不强制使用 process.exit 一类掩盖挂起原因；历史曾排查命令行结束挂起，现在正式版是 Python 引擎。

## 打包及验证参考

依赖见正式 requirements.txt：PyYAML、beautifulsoup4、Markdown、pyinstaller、tkinterdnd2。

在 Editor 目录运行测试：

```powershell
python -m unittest test_engine -v
```

原对话在博客临时副本打包的命令：

```powershell
python -m PyInstaller --noconfirm --onefile --windowed --name ArTIEditor --collect-all tkinterdnd2 --exclude-module lxml --exclude-module PIL --exclude-module html5lib --distpath _work/EditorPythonRelease --workpath _work/EditorPythonBuild --specpath _work/EditorPythonBuild _work/EditorMigration/app.py
```

新对话可以根据工作目录调整这些路径；不要把原对话的旧临时副本覆盖回正式新版本。

- 拖放打包必须带 tkinterdnd2 资源。
- `app.py` 已修复 TkinterDnD2 的 `Platform not supported`：在 Tk 初始化期间根据 sysconfig 平台补齐 PROCESSOR_ARCHITECTURE，初始化后恢复。不要删掉该兼容逻辑。
- 有 `--gui-self-test` 自检入口，运行 GUI 时使用隐藏窗口启动方式。
- 原受限执行环境运行 exe 自检前，曾将 TEMP/TMP 指向博客 `_work`，避免临时目录权限问题；是否需要取决于新环境。
- 更新前备份旧 exe 和被改动源码，确认正式 exe 未运行，再安装并报告改了哪里。

## 已知文档偏差

正式 README 部分旧段落仍写“处理后不会自动搬到博客”，但 tasks.py 已支持末尾询问后移动；应以当前源码和本文对应的新需求为准。本文只做交接，未顺带修改 README、Editor 源码或博客。
