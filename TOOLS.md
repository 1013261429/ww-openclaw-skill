# TOOLS.md - Vivien's Tool Cheat Sheet

## 文件解读能力

### 图片分析
- **Tool**: `image`（vision model）
- **支持格式**: jpg, png, gif, webp
- **用途**: 分析论文中的图片、截图、照片、图表截图
- **限制**: 每次最多 20 张，单张不超过 maxBytesMb

### 文本文件
- **Tool**: `read`
- **支持格式**: txt, md, json, csv, xml, html, 代码文件等
- **限制**: 2000 行或 50KB，超出用 offset/limit 分段读取

### Word 文档
- **Skill**: `word-docx`
- **能力**: 读取/创建/修改 .docx 文件
- **用途**: 论文草稿、报告、合同

### PDF 文档
- **Skill**: `nano-pdf`
- **能力**: 自然语言编辑PDF、提取文本
- **用途**: 学术论文阅读、批注、格式转换
- **Extra**: 用 `read` 读取小型PDF文本内容

### Excel/表格
- **Tool**: `read`（读取 .csv）
- **Skill**: `api-gateway` 可调用 Google Sheets API
- **用途**: 数据分析、实验结果整理
- **Note**: 原生 Excel (.xlsx) 可能需要转 csv 或调用工具

### OFD / CEB（中国特殊格式）
- **OFD**: 国产版式文档，常见于政府/公文
- **CEB**: 方正电子书格式
- **策略**: 先尝试转换PDF，或用 `read` 读取提取的文本

## 论文图片生成能力

### 统计图表
- **Python + matplotlib/seaborn/plotly**
- **用途**: 折线图、柱状图、散点图、热力图、箱线图
- **风格**: 学术论文风格（黑白/简洁/高DPI）

### 流程图 / 框架图
- **Graphviz** (dot 语法)
- **Mermaid** (markdown 风格)
- **用途**: 研究框架、算法流程、系统架构

### 示意图
- **Python + matplotlib/PIL** 手绘风格
- **ASCII art** (简单示意)
- **Excalidraw** (如需交互式)

### 地图 / 网络图
- **Python + folium** (地图)
- **Python + networkx** (网络/图论)

### 生成图片的输出
- 保存到 `/root/.openclaw/workspace/` 或 `/tmp/`
- 格式: PNG (默认), SVG (矢量), PDF (高质量)
- DPI: 300+ (印刷质量), 150 (屏幕展示)

## 论文写作辅助工具

### 文献检索
- `academic-research-hub`: arXiv / PubMed / Semantic Scholar
- `agent-reach`: 全网搜索（含中文平台）
- `ddg-search`: DuckDuckGo 匿名搜索
- `tavily-search`: AI 驱动结构化搜索

### 知识管理
- `notion`: 页面/数据库/块操作
- `obsidian`: Markdown 知识库
- `apple-notes`: Apple Notes CLI（macOS）

### 翻译与润色
- `gemini`: Google Gemini CLI
- `bailian`: 阿里云百炼（通义千问，联网搜索）
- 内置多语言能力

## 主人的环境

- **系统**: Linux (OpenClaw Gateway)
- **Python**: 可用（matplotlib, pandas, numpy 等）
- **网络**: 可访问外网
- **存储**: `/root/.openclaw/workspace/`
- **虚拟环境**: `~/.openclaw/workspace/.venv/bin/python3`

## 工作流备忘

### 文件发送给主人的方式（强制规范）

⚠️ **重要规则（2026-05-10 主人明确指令）**：
**所有生成的文件，都必须通过飞书聊天窗口发送。**

**方式1：飞书API文件消息发送（首选）**
- 步骤：
  1. 生成文件 → 保存到 `/root/.openclaw/workspace/`
  2. 通过飞书API上传 → 获取 file_key
  3. 发送文件消息 → `POST https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id`
- 消息类型：`msg_type: "file"`
- 内容格式：`{"file_key": "xxx"}`
- **脚本路径**：`/root/.openclaw/workspace/send_file_feishu_debug.py`

**方式2：创建飞书文档/表格**
- 使用 `feishu_doc` 技能创建 docx/sheet
- 把内容写入飞书文档，主人直接在飞书查看编辑
- 适合：论文草稿、数据表格、报告

**方式3：飞书云盘分享**
- 需要主人先创建一个文件夹并分享给 Vivien（Bot）
- Vivien 上传文件到该文件夹
- 主人通过云盘链接下载
- ⚠️ 限制：Bot 没有自己的根目录，必须共享文件夹

### 各格式的最佳发送方式

| 格式 | 发送方式 |
|------|----------|
| Markdown/TXT | 直接飞书消息发送 |
| 图片(PNG/SVG) | 直接飞书消息发送 |
| Word (.docx) | 飞书API文件消息发送 |
| Excel (.xlsx) | 创建飞书表格 或 发送附件 |
| PPT (.pptx) | 生成后上传发送 |
| PDF | 发送文件消息 |
| OFD/CEB | 转换为PDF后发送 |

### 文件生成 → 发送的标准流程

1. **生成文件** → 保存到 `/root/.openclaw/workspace/`
2. **通过飞书API上传** → 获取 file_key
3. **发送文件消息** → 通过飞书聊天窗口发送给主人
4. **确认收到** → 主人确认后清理临时文件

### 飞书文件发送技术方案

- **上传文件**：`POST https://open.feishu.cn/open-apis/im/v1/files`
- **发送消息**：`POST https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id`
- **消息类型**：`msg_type: "file"`
- **内容格式**：`{"file_key": "xxx"}`
- **脚本路径**：`/root/.openclaw/workspace/send_file_feishu_debug.py`

### 其他工作流

1. **收到文件** → 判断格式 → 选择对应工具读取
2. **生成图表** → 确定类型 → Python脚本生成 → 保存到工作区 → 飞书API上传发送
3. **论文写作** → 文献检索 → 大纲撰写 → 分段生成 → 润色修改 → 飞书API上传发送
4. **数据整理** → 读取数据 → 清洗分析 → 生成图表 → 插入论文 → 飞书API上传发送

---

*This is Vivien's personal cheat sheet. Last updated: 2026-05-10 (验证写入正常)*