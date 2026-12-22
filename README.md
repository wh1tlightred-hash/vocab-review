# TEM4 与考研英语一 · 复习工作台

从现有词汇复习站继续开发。保留原词库与 210 道自测题，新增 75 道原创语法题和 21 道原创专项补练，首页「语法专项」可直接查阅 16 章应试知识点；另有专题与 45 套练习的查阅页码索引。

## 本地预览

在项目根目录运行 `python -m http.server 8000`，用浏览器打开 `http://localhost:8000/`。不要直接双击 HTML：词库及题库通过同源的 HTTP 路径加载。原词库构建方式为 `python _build/build_compendium.py`，生成中文文件名的 HTML 和 Markdown，不覆盖新首页。

## 自用登录与同步

GitHub Pages 只托管前端，不会把公开仓库或已公开的旧站内容变为私有。只在配置了 Supabase、关闭公开注册并启用仓库提供的仅所有者数据策略后开启同步。未配置时不要把本地预览当成正式私有环境。具体配置见 [Supabase 私人同步设置](supabase/README.md)。已公开词库不因登录而被重新声明为私有。

不要把真实错题、作答记录、个人资料、私有题库、密码或服务端密钥放进任何 Git 提交、静态文件或公开分支。可以发布 Supabase 项目 URL 和 publishable key；依赖的是数据库访问策略，不是隐藏这个 key。私有题库只在确认来源和权利后从所有者界面导入。商用题库没有作为新数据随项目分发。

## 后续更新

- 原站题库变更后，运行 `python _build/build_legacy_quiz.py` 重新生成训练索引，保持原有题目 ID。
- 原创语法源文件是 `_build/grammar/source.txt`。从仓库根目录运行 `(cd _build/grammar && node build.cjs && node validate.cjs grammar.json grammar.js) && cp _build/grammar/grammar.js app/grammar.js`。保持原题 ID，避免让错题记录失去关联。
- 页码索引和补练由原创建议包及页码表合成：`python _build/build_supplement.py <original-pack.json> <page-index.md>`。部署产物是 `app/supplement.js`，只含原创题和索引，不含参考 PDF 或书中题干。
- 可在「我的」里导入同一 JSON 格式的私人题包；重复题干与选项会跳过。「训练」支持随机、专项及按顺序组成的练习卷，不将练习卷标为真题。
- `CHROMIUM_PATH=/path/to/chromium python tests/test_vocab.py --export /tmp/vocab-index.json` 可生成全词库结构化检查结果（实际参数见测试脚本帮助）。人工增补维护在 `app/vocab.js`。

## 回归检查

- `python _build/validate_data.py`：校验原始词库构建数据。
- `python tests/check_legacy_inventory.py`：核对旧站词卡、辨析、短语、勘误和 210 道练习的数量及题目 ID。
- `CHROMIUM_PATH=/path/to/chromium python tests/test_legacy_quiz.py`：对照旧站真实按钮、题目 ID、答错、重置及重练。
- 发布前用桌面和手机宽度打开首页，测试词库、随机/专项/套题、即时/交卷、错题重练与统计。
- 在配置好的测试项目中，验证所有者可以在两个浏览器同步，未登录和其他账号不能读取或写入工作台记录，再启用正式地址。

语法知识库的原创整理位于 `_build/grammar/knowledge.json`（内容按《专四语法与词汇1000题》目录组织，参考《专四语法总结技巧解答》）。运行 `python _build/build_knowledge.py` 生成站点资源，运行带 `--check` 的同一命令检查同步。

### 专四词汇辨析题来源

「专四词汇辨析 · 新题」是原创练习，参考华研外语《专四语法与词汇1000题》词汇章（PDF 105–129）和[王丽霞的历年专四词汇题分析](https://m.fx361.com/news/2023/0530/21949218.html)。标有年份的是参考考点，不是当年原题。旧题保留编号并补全文译与 A–D 解析。

修改 `_build/vocab-practice/` 后运行 `python _build/build_vocab_practice.py`。

### 讲题复盘

首页「讲题复盘」按 Test 1–8 及专四标准模拟（124–125、128–129 页） 查看可迁移的语法和词汇要点，支持中英文搜索、分套巩固，并链接到已有语法知识库。练习重新编写题干和选项，答完显示句译与 A–D 理由，可沿用原来的错题和复习流程。网页不收录私人讲题聊天、作答记录或教辅原卷。

修改 `_build/transfer-review/` 下的源资料后运行 `python _build/build_transfer_review.py` 生成网站数据。
