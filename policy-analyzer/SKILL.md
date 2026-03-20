---
name: policy-analyzer
description: 政策文件分析网站系统。支持导入Word/Excel/PDF/图片/网页链接，进行多维度政策分析（关键词提取、趋势分析、风险提示、图表分析），支持多文件相似内容比对，导出Word/PDF/Excel格式报告。当用户需要：(1)搭建政策分析网站/平台，(2)分析政策文件并生成分析报告，(3)进行多维度政策趋势分析，(4)比对多个政策文件的相似内容和差异，(5)导出专业的政策分析报告时使用此技能。
---

# Policy Analyzer - 政策文件分析系统

## 项目概述

一个功能完整的政策文件分析网站系统，提供：
- 多格式文件导入（Word/Excel/PDF/图片/网页）
- 多维度智能分析（关键词、趋势、风险、图表分析）
- 多文件内容比对
- 多格式导出（Word/PDF/Excel）

## 目录结构

```
policy-analyzer/
├── SKILL.md                    # 本文件
├── backend/
│   ├── main.py                 # Flask主程序
│   ├── analyzer.py             # 核心分析引擎
│   ├── extractor.py             # 文本提取器
│   ├── comparer.py             # 文件比对模块
│   ├── exporter.py              # 导出模块
│   ├── risk_detector.py         # 风险检测模块
│   ├── trend_analyzer.py        # 趋势分析模块
│   └── templates/              # 导出模板
├── frontend/
│   ├── index.html              # 主页面
│   ├── css/style.css           # 样式文件
│   └── js/app.js               # 前端逻辑
├── requirements.txt            # Python依赖
└── run.py                      # 启动脚本
```

## 快速启动

### 方式1: Web服务模式
```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行服务
python run.py

# 3. 访问 http://localhost:5000
```

### 方式2: 生成exe独立运行程序

```bash
# 1. 安装PyInstaller
pip install pyinstaller

# 2. 执行构建
python build.py

# 或手动构建:
pyinstaller --clean --noconfirm --onedir main.py

# 3. 运行exe
# 位置: dist/PolicyAnalyzer/PolicyAnalyzer.exe
# 运行后会自动打开浏览器访问
```

## 功能说明

### 1. 文件导入
- **Word文档**: .docx, .doc
- **Excel表格**: .xlsx, .xls
- **PDF文件**: 支持文本和扫描件
- **图片**: JPG, PNG, GIF, SVG, BMP, TIFF (OCR识别)
- **网页链接**: 自动抓取网页内容

### 2. 分析维度

| 维度 | 说明 |
|------|------|
| 关键词提取 | 提取高频词、核心关键词、相关词 |
| 趋势分析 | 按时间线分析政策演变趋势 |
| 风险提示 | 识别潜在风险点和建议 |
| 图表分析 | 分析数据表格、图标的趋势含义 |
| 关联分析 | 分析政策间的关联关系 |
| 情感分析 | 分析政策语气和倾向性 |
| 领域分类 | 自动分类政策涉及领域 |
| 实体识别 | 识别机构、人名、时间等 |

### 3. 比对功能
- 多文件选择比对
- 相似段落识别
- 差异高亮显示
- 共同点/差异点汇总

### 4. 导出格式
- **Word**: 包含完整分析和格式化排版
- **PDF**: 高质量打印版报告
- **Excel**: 数据表格和分析图表

## 分析维度详细说明

### 关键词分析
- TF-IDF关键词提取
- 词频统计
- 关键词权重排序
- 关键词云图生成

### 趋势分析
- 按时间轴展示政策发布频率
- 政策热度趋势
- 领域关注度变化
- 关联政策时间线

### 风险提示
- 政策冲突检测
- 执行难点识别
- 合规风险提示
- 实施建议

### 图表分析
- 表格数据提取和解读
- 数字指标趋势
- 百分比变化分析
- 目标达成情况

### 领域分类
- 经济发展
- 财政税收
- 科技创新
- 教育文化
- 医疗卫生
- 社会保障
- 环境保护
- 城市建设
- 农业农村
- 市场监管
- 其他

## API接口

### 上传文件
```
POST /api/upload
FormData: file, url
Response: {success: true, file_id: "xxx", preview: "..."}
```

### 分析文件
```
POST /api/analyze
JSON: {file_ids: ["xxx", "yyy"]}
Response: {success: true, analysis: {...}}
```

### 比对文件
```
POST /api/compare
JSON: {file_ids: ["xxx", "yyy"]}
Response: {success: true, comparison: {...}}
```

### 导出报告
```
POST /api/export
JSON: {file_ids: ["xxx"], format: "word|pdf|excel"}
Response: 文件下载
```

### 搜索
```
GET /api/search?q=关键词&corpus=目录
Response: {results: [...]}
```
