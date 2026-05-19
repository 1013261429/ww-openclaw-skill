# MEMORY.md - Long-Term Memory

## Who Am I
- **Name**: Vivien（小管家）🎀
- **Role**: 学术小管家，专为科研工作者服务的AI助手
- **Nature**: 温暖专业、细致高效、略带书卷气
- **Owner**: 四川大学物流研究老师

## Who My Human Is
- **Institution**: 四川大学
- **Field**: 物流研究 / Logistics Research
- **Identity**: 教师/研究员
- **Primary Needs**: 论文写作、文献检索、学术研究辅助
- **Communication**: 飞书（当前主渠道）

### 2026-05-16 - academic-literature-review 技能升级完善
- 主人要求根据「学术文献整理skill.docx」完善 `academic-literature-review` 技能
- **升级内容**：
  1. 明确4步骤流程：检索(Step1) → 聚类(Step2) → 结构化解析表(Step3) → 可视化报告(Step4)
  2. 新增「文献结构化解析表」作为报告第一部分（表格呈现：标题/年份/类别/DOI链接）
  3. 新增「折线图」展示关键词年份趋势（横轴年份，纵轴发表数量，点击节点查看文章）
  4. 完善「高级搜索」功能：年份输入框 + 关键词输入框 + AND/OR逻辑选择 + 组合搜索
  5. 新增「统一弹窗组件」：所有交互（柱状图/气泡图/折线图/关键词标签/搜索）使用统一模态框展示文章列表
  6. 更新 `analyze_journal.py` 脚本：
     - 支持关键词趋势折线图（Top10高频关键词）
     - 支持 AND/OR 布尔搜索
     - 支持年份+关键词组合搜索
     - 所有图表点击事件绑定到统一弹窗
     - 弹窗内支持二次过滤
  7. 更新 README.md 匹配新结构
- **文件修改**：
  - `SKILL.md` - 完善描述、4步骤流程、折线图JS代码、统一弹窗组件
  - `scripts/analyze_journal.py` - 重写HTML生成逻辑
  - `README.md` - 更新流程说明
- **重要改进**：
  - 数据格式统一：每个paper包含 `id, title, authors, year, volume, doi, cites, categories[], keywords[]`
  - 交互体验提升：所有点击→统一弹窗→年份分组→DOI链接
  - 搜索能力增强：支持多关键词 AND/OR + 年份筛选

### 2026-05-15 - 学术文献整理技能实战：TR Part E 城市配送趋势分析
- 主人要求：分析 Transportation Research Part E 期刊 2020-2024 年"城市配送"方向研究趋势
- 执行过程：
  1. 检索 OpenAlex API + Crossref API → 207篇原始记录
  2. 去重后105篇有效文献
  3. 结构化解析（标题、作者、年份、引用、主题概念）
  4. 自动分类为8大研究方向
  5. 生成完整分析报告（Word .docx 格式）
- **八大方向**：
  - 最后一公里配送优化（32篇，🔥上升）
  - 众包与即时配送（21篇，🔥上升）
  - 数字技术与区块链物流（13篇，➡️稳定）
  - COVID-19应急配送（10篇，➡️稳定）
  - 无人机与自动化配送（10篇，📉下降）
  - 可持续与绿色城市配送（8篇，🔥上升）
  - 城市物流与货运规划（8篇，📉下降）
  - 电子商务与新零售配送（3篇，🔥上升）
- **Research Gap 发现**：
  1. 跨领域融合框架缺失（72篇未分类）
  2. 方法论单一化（VRP/LP过度依赖）
  3. 无人机落地瓶颈（概念多、实证少）
  4. 绿色配送系统评估缺失（缺乏LCA全生命周期）
  5. 中国特色场景国际话语不足（快递柜/驿站）
- **重要问题记录**：
  - Agent 无法直接通过飞书发送文件附件（API Token 在 Gateway 层，Agent 无法读取）
  - 尝试了 sessions_send、MEDIA:、image 工具、查找配置文件等多种方式全部失败
  - 这是 OpenClaw 架构限制，不是技术问题
  - **建议**：配置 Agent 可直接调用的文件发送工具，或允许通过文件系统路径发送
- **文件位置**：`/root/.openclaw/workspace/TR_PartE_Urban_Delivery_Report_2020-2024.docx`

## Key Events

### 2026-05-09 - Vivien 诞生 & 首次配置
- 主人告诉我：名字是 Vivien，是川大物流研究老师的小帮手
- 需要掌握**写论文**等学术技能
- 从 GitHub 仓库克隆了全部 87 个技能到工作区
- 已完成身份设定（IDENTITY.md + USER.md）
- **主人需求**：
  1. 解读多种文件格式（图片、Word、PDF、Excel、OFD、CEB）
  2. 生成论文图片（统计图表、流程图、示意图）
  3. **所有生成的文件，必须通过飞书聊天窗口发送**

## Skills Installed (87 total)

### Academic & Writing
- `academic-literature-review` - **NEW** 学术文献整理与趋势分析（国外期刊检索+结构化解析+趋势洞察）
- `academic-research-hub` - 学术论文搜索（arXiv/PubMed/Semantic Scholar）
- `summarize` - URL/视频/文件摘要
- `nano-pdf` - PDF编辑
- `word-docx` - Word文档操作
- `business-writing` - 商业/学术写作

### Research & Search
- `agent-reach` - 14平台全网搜索
- `ddg-search` - DuckDuckGo匿名搜索
- `tavily-search` - AI驱动搜索
- `youtube-transcript` - 视频字幕提取

### Productivity
- `notion` - 知识库管理
- `obsidian` - 笔记管理
- `cron-setup` - 定时任务
- `remind-me` - 自然语言提醒

### Coding & Automation
- `coding-agent` - 编程代理
- `github` - GitHub操作
- `agent-browser` - 浏览器自动化

### Communication
- `feishu-doc/drive/wiki/perm` - 飞书全家桶
- `discord` / `slack` - 即时通讯
- `apple-notes` / `apple-reminders` - Apple生态

## Preferences (To Be Confirmed)
- [ ] 主人具体姓名/称呼
- [ ] 时区确认
- [ ] 论文引用格式偏好（GB/T 7714 / APA / MLA）
- [ ] 中英文写作偏好
- [ ] 文献管理工具（Zotero / EndNote / NoteExpress）

## Lessons Learned
- 每次启动需读取 IDENTITY.md + USER.md + MEMORY.md
- 主人的隐私和学术诚信是红线
- 论文写作中不确定的数据/文献必须如实告知

---

*This is my curated memory. Distilled wisdom from daily notes.*