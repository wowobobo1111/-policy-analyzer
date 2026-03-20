# 政策文件分析系统

<div align="center">

[![Build Status](https://github.com/YOUR_USERNAME/policy-analyzer/actions/workflows/build.yml/badge.svg)](https://github.com/YOUR_USERNAME/policy-analyzer/actions)

**政策文件智能分析工具** - 支持多格式导入、多维度分析、文件比对、趋势分析、导出报告

[下载地址](#下载exe) | [使用说明](#使用说明) | [开发说明](#开发说明)

</div>

---

## 功能特性

| 功能 | 说明 |
|------|------|
| 📄 **多格式导入** | PDF、Word、Excel、图片(OCR)、网页链接 |
| 🔍 **智能分析** | 关键词提取、领域分类、核心措施识别、风险提示 |
| ⚖️ **文件比对** | 多文件相似内容检测、差异分析 |
| 📈 **趋势分析** | 时间线分析、领域热点演变 |
| 📊 **导出报告** | Word、PDF、Excel格式，支持预览后下载 |

## 下载exe

点击以下链接下载最新版本：

| 版本 | 类型 | 下载链接 |
|------|------|----------|
| v1.0.0 | 便携版(单文件) | 点击Actions → 构建 → 下载artifacts |

**或者直接下载：**

1. 进入本仓库的 **Actions** 页面
2. 点击左侧 **Build Windows Executable**
3. 点击右上角 **Run workflow**
4. 选择版本号后点击绿色按钮运行
5. 构建完成后点击 **Artifacts** 下载

---

## 使用说明

### 快速开始

1. 下载并解压exe文件
2. 双击运行 `PolicyAnalyzer.exe`
3. 自动打开浏览器访问 http://localhost:5000
4. 开始使用！

### 支持的文件格式

| 类型 | 格式 | 说明 |
|------|------|------|
| 文档 | `.pdf`, `.docx`, `.doc` | 政策文件 |
| 表格 | `.xlsx`, `.xls` | 数据表格 |
| 图片 | `.jpg`, `.png`, `.bmp`, `.tiff` | 扫描件支持OCR |
| 网页 | URL链接 | 自动抓取内容 |

### 分析维度

- **关键词提取** - TF-IDF算法提取核心词汇
- **领域分类** - 14个政策领域自动分类
- **核心措施** - 识别政策中的具体措施
- **风险提示** - 合规风险、实施难点检测
- **实体识别** - 机构、人名、时间识别
- **图表分析** - 表格数据解读

---

## 开发说明

### 本地运行

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/policy-analyzer.git
cd policy-analyzer

# 安装依赖
pip install -r requirements.txt

# 运行服务
python run.py
```

### 构建exe

```bash
pip install pyinstaller
python build.py
```

### 技术栈

- **后端**: Flask + Python
- **前端**: HTML5 + CSS3 + Vanilla JS
- **分析引擎**: 正则表达式 + NLP
- **OCR**: Tesseract

---

## License

MIT License
