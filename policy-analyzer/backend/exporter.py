#!/usr/bin/env python3
"""
报告导出模块
支持Word、PDF、Excel格式导出
"""

import os
import json
from datetime import datetime
from typing import List, Dict
from io import BytesIO


class ReportExporter:
    """报告导出器"""
    
    def __init__(self):
        self.template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    
    def export(self, analysis_results: List[Dict], output_path: str, format: str = 'word') -> str:
        """导出报告"""
        if format == 'word':
            return self._export_word(analysis_results, output_path)
        elif format == 'pdf':
            return self._export_pdf(analysis_results, output_path)
        elif format == 'excel':
            return self._export_excel(analysis_results, output_path)
        elif format == 'html':
            return self._export_html(analysis_results, output_path)
        else:
            raise ValueError(f"不支持的格式: {format}")
    
    def _export_word(self, results: List[Dict], output_path: str) -> str:
        """导出Word文档"""
        try:
            from docx import Document
            from docx.shared import Pt, Inches, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.enum.table import WD_TABLE_ALIGNMENT
            
            doc = Document()
            
            title = doc.add_heading('政策文件分析报告', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            doc.add_paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            doc.add_paragraph(f"分析文件数: {len(results)}")
            doc.add_paragraph()
            
            for i, result in enumerate(results, 1):
                self._add_analysis_to_doc(doc, result, i)
            
            doc.save(output_path)
            return output_path
        
        except ImportError:
            return self._export_html(results, output_path.replace('.docx', '.html'))
    
    def _add_analysis_to_doc(self, doc, result: Dict, index: int):
        """添加分析结果到Word文档"""
        metadata = result.get('metadata', {})
        analysis = result
        
        doc.add_heading(f'{index}. {metadata.get("title", "政策文件")}', 1)
        
        doc.add_heading('基本信息', 2)
        table = doc.add_table(rows=5, cols=2)
        table.style = 'Light Grid Accent 1'
        
        fields = [
            ('文件名称', metadata.get('title', 'N/A')),
            ('发布日期', metadata.get('date', 'N/A')),
            ('发文机关', metadata.get('source', 'N/A')),
            ('政策类型', analysis.get('policy_type', 'N/A')),
            ('政策层级', metadata.get('level', 'N/A'))
        ]
        
        for i, (label, value) in enumerate(fields):
            table.rows[i].cells[0].text = label
            table.rows[i].cells[1].text = str(value)
        
        doc.add_paragraph()
        
        doc.add_heading('摘要', 2)
        doc.add_paragraph(analysis.get('summary', '暂无摘要'))
        
        doc.add_heading('涉及领域', 2)
        domains = analysis.get('domains', [])
        if domains:
            for d in domains:
                doc.add_paragraph(f"• {d.get('name', '')} (相关度: {d.get('score', 0)})")
        else:
            doc.add_paragraph('暂无')
        
        doc.add_heading('关键词', 2)
        keywords = analysis.get('keywords', [])[:15]
        if keywords:
            kw_text = ', '.join([k.get('word', '') for k in keywords])
            doc.add_paragraph(kw_text)
        else:
            doc.add_paragraph('暂无')
        
        doc.add_heading('核心措施', 2)
        measures = analysis.get('core_measures', [])[:10]
        if measures:
            for m in measures:
                doc.add_paragraph(f"• [{m.get('type', '其他')}] {m.get('text', '')[:100]}")
        else:
            doc.add_paragraph('暂无')
        
        if analysis.get('risks'):
            doc.add_heading('风险提示', 2)
            risks = analysis['risks']
            doc.add_paragraph(f"整体风险等级: {risks.get('overall_level', '低')}")
            
            for suggestion in risks.get('suggestions', [])[:3]:
                doc.add_paragraph(f"• {suggestion.get('content', '')}")
        
        doc.add_heading('关键主体', 2)
        entities = analysis.get('entities', {})
        depts = entities.get('departments', [])[:10]
        if depts:
            doc.add_paragraph(', '.join(depts))
        else:
            doc.add_paragraph('暂无')
        
        doc.add_page_break()
    
    def _export_pdf(self, results: List[Dict], output_path: str) -> str:
        """导出PDF文档"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
            from reportlab.lib import colors
            
            doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm)
            styles = getSampleStyleSheet()
            story = []
            
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=18, spaceAfter=20, alignment=1)
            story.append(Paragraph('政策文件分析报告', title_style))
            story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
            story.append(Paragraph(f"分析文件数: {len(results)}", styles['Normal']))
            story.append(Spacer(1, 20))
            
            for i, result in enumerate(results, 1):
                metadata = result.get('metadata', {})
                
                story.append(Paragraph(f"{i}. {metadata.get('title', '政策文件')}", styles['Heading2']))
                
                info_data = [
                    ['发布日期', metadata.get('date', 'N/A')],
                    ['发文机关', metadata.get('source', 'N/A')],
                    ['政策类型', result.get('policy_type', 'N/A')],
                ]
                info_table = Table(info_data, colWidths=[3*cm, 12*cm])
                info_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTNAME', (0, 0), (0, -1), 'HeiseiMin-W3'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                ]))
                story.append(info_table)
                story.append(Spacer(1, 10))
                
                story.append(Paragraph(f"<b>摘要:</b> {result.get('summary', '暂无')[:200]}...", styles['Normal']))
                story.append(Spacer(1, 10))
                
                domains = result.get('domains', [])
                if domains:
                    domain_text = ', '.join([d.get('name', '') for d in domains[:5]])
                    story.append(Paragraph(f"<b>涉及领域:</b> {domain_text}", styles['Normal']))
                
                if i < len(results):
                    story.append(PageBreak())
            
            doc.build(story)
            return output_path
        
        except ImportError:
            return self._export_html(results, output_path.replace('.pdf', '.html'))
    
    def _export_excel(self, results: List[Dict], output_path: str) -> str:
        """导出Excel文档"""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill
            from openpyxl.utils import get_column_letter
            
            wb = Workbook()
            
            wb.remove(wb.active)
            
            ws_summary = wb.create_sheet('分析概览')
            self._add_summary_sheet(ws_summary, results)
            
            ws_keywords = wb.create_sheet('关键词分析')
            self._add_keywords_sheet(ws_keywords, results)
            
            ws_domains = wb.create_sheet('领域分布')
            self._add_domains_sheet(ws_domains, results)
            
            ws_measures = wb.create_sheet('核心措施')
            self._add_measures_sheet(ws_measures, results)
            
            ws_risks = wb.create_sheet('风险提示')
            self._add_risks_sheet(ws_risks, results)
            
            wb.save(output_path)
            return output_path
        
        except ImportError:
            return self._export_html(results, output_path.replace('.xlsx', '.html'))
    
    def _add_summary_sheet(self, ws, results: List[Dict]):
        """添加概览工作表"""
        headers = ['序号', '文件名称', '发布日期', '发文机关', '政策类型', '政策层级', '涉及领域数', '关键词数', '措施数', '风险等级']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color='CCE5FF', end_color='CCE5FF', fill_type='solid')
        
        for row, result in enumerate(results, 2):
            metadata = result.get('metadata', {})
            analysis = result
            
            ws.cell(row=row, column=1, value=row-1)
            ws.cell(row=row, column=2, value=metadata.get('title', 'N/A'))
            ws.cell(row=row, column=3, value=metadata.get('date', 'N/A'))
            ws.cell(row=row, column=4, value=metadata.get('source', 'N/A'))
            ws.cell(row=row, column=5, value=analysis.get('policy_type', 'N/A'))
            ws.cell(row=row, column=6, value=metadata.get('level', 'N/A'))
            ws.cell(row=row, column=7, value=len(analysis.get('domains', [])))
            ws.cell(row=row, column=8, value=len(analysis.get('keywords', [])))
            ws.cell(row=row, column=9, value=len(analysis.get('core_measures', [])))
            ws.cell(row=row, column=10, value=analysis.get('risks', {}).get('overall_level', '低'))
        
        for col in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(col)].width = 15
    
    def _add_keywords_sheet(self, ws, results: List[Dict]):
        """添加关键词工作表"""
        headers = ['文件', '序号', '关键词', '出现频次', '权重']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color='CCE5FF', end_color='CCE5FF', fill_type='solid')
        
        row = 2
        for result in results:
            metadata = result.get('metadata', {})
            filename = metadata.get('title', 'N/A')
            keywords = result.get('keywords', [])[:20]
            
            for i, kw in enumerate(keywords, 1):
                ws.cell(row=row, column=1, value=filename)
                ws.cell(row=row, column=2, value=i)
                ws.cell(row=row, column=3, value=kw.get('word', ''))
                ws.cell(row=row, column=4, value=kw.get('freq', 0))
                ws.cell(row=row, column=5, value=kw.get('weight', 0))
                row += 1
        
        for col in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(col)].width = 15
    
    def _add_domains_sheet(self, ws, results: List[Dict]):
        """添加领域分布工作表"""
        headers = ['文件', '领域', '相关度得分']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color='CCE5FF', end_color='CCE5FF', fill_type='solid')
        
        row = 2
        for result in results:
            metadata = result.get('metadata', {})
            filename = metadata.get('title', 'N/A')
            domains = result.get('domains', [])
            
            for d in domains:
                ws.cell(row=row, column=1, value=filename)
                ws.cell(row=row, column=2, value=d.get('name', ''))
                ws.cell(row=row, column=3, value=d.get('score', 0))
                row += 1
        
        for col in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(col)].width = 20
    
    def _add_measures_sheet(self, ws, results: List[Dict]):
        """添加核心措施工作表"""
        headers = ['文件', '序号', '措施类型', '措施内容', '所属章节']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color='CCE5FF', end_color='CCE5FF', fill_type='solid')
        
        row = 2
        for result in results:
            metadata = result.get('metadata', {})
            filename = metadata.get('title', 'N/A')
            measures = result.get('core_measures', [])[:20]
            
            for i, m in enumerate(measures, 1):
                ws.cell(row=row, column=1, value=filename)
                ws.cell(row=row, column=2, value=i)
                ws.cell(row=row, column=3, value=m.get('type', '其他'))
                ws.cell(row=row, column=4, value=m.get('text', '')[:100])
                ws.cell(row=row, column=5, value=m.get('section', '')[:50])
                row += 1
        
        for col in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(col)].width = 25
    
    def _add_risks_sheet(self, ws, results: List[Dict]):
        """添加风险提示工作表"""
        headers = ['文件', '风险类型', '严重程度', '描述']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color='CCE5FF', end_color='CCE5FF', fill_type='solid')
        
        row = 2
        for result in results:
            metadata = result.get('metadata', {})
            filename = metadata.get('title', 'N/A')
            risks = result.get('risks', {})
            risk_items = risks.get('risk_items', [])[:10]
            
            for r in risk_items:
                ws.cell(row=row, column=1, value=filename)
                ws.cell(row=row, column=2, value=r.get('type', ''))
                ws.cell(row=row, column=3, value=r.get('severity', ''))
                ws.cell(row=row, column=4, value=r.get('description', '')[:100])
                row += 1
        
        for col in range(1, len(headers)+1):
            ws.column_dimensions[get_column_letter(col)].width = 25
    
    def _export_html(self, results: List[Dict], output_path: str) -> str:
        """导出HTML文档"""
        html = self.generate_preview(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return output_path
    
    def generate_preview(self, results: List[Dict]) -> str:
        """生成HTML预览"""
        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>政策分析报告预览</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, "Microsoft YaHei", sans-serif; background: #f0f2f5; padding: 20px; }
        .header { background: linear-gradient(135deg, #1890ff, #096dd9); color: white; padding: 30px; border-radius: 12px; margin-bottom: 20px; }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .header .meta { opacity: 0.9; font-size: 14px; }
        .card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
        .card h2 { color: #1890ff; font-size: 18px; margin-bottom: 15px; border-bottom: 2px solid #e8e8e8; padding-bottom: 10px; }
        .meta-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .meta-item { background: #f5f5f5; padding: 12px; border-radius: 8px; }
        .meta-item .label { color: #8c8c8c; font-size: 12px; margin-bottom: 4px; }
        .meta-item .value { color: #333; font-size: 14px; font-weight: 500; }
        .section { margin: 20px 0; }
        .section h3 { font-size: 14px; color: #595959; margin-bottom: 10px; border-left: 3px solid #1890ff; padding-left: 10px; }
        .tags { display: flex; flex-wrap: wrap; gap: 8px; }
        .tag { background: #e6f7ff; color: #1890ff; padding: 4px 12px; border-radius: 12px; font-size: 13px; }
        .tag.warning { background: #fff7e6; color: #fa8c16; }
        .tag.danger { background: #fff1f0; color: #f5222d; }
        .tag.success { background: #f6ffed; color: #52c41a; }
        .measures { list-style: none; }
        .measures li { padding: 10px 0; border-bottom: 1px dashed #f0f0f0; }
        .measures li:last-child { border-bottom: none; }
        .measures li::before { content: '•'; color: #1890ff; font-weight: bold; margin-right: 8px; }
        .risk-high { border-left: 3px solid #f5222d; padding-left: 10px; margin: 10px 0; }
        .risk-medium { border-left: 3px solid #fa8c16; padding-left: 10px; margin: 10px 0; }
        .chart-placeholder { background: #fafafa; padding: 40px; text-align: center; color: #8c8c8c; border-radius: 8px; }
        .stats { display: flex; gap: 20px; justify-content: center; margin: 20px 0; }
        .stat { text-align: center; }
        .stat .num { font-size: 32px; color: #1890ff; font-weight: bold; }
        .stat .label { color: #8c8c8c; font-size: 12px; }
        .footer { text-align: center; color: #8c8c8c; padding: 20px; font-size: 12px; }
        @media print { body { background: white; } .card { box-shadow: none; border: 1px solid #ddd; } }
    </style>
</head>
<body>
    <div class="header">
        <h1>政策文件分析报告</h1>
        <div class="meta">
            <span>分析文件数: """ + str(len(results)) + """</span> |
            <span>生成时间: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</span>
        </div>
    </div>
"""
        
        for i, result in enumerate(results, 1):
            metadata = result.get('metadata', {})
            domains = result.get('domains', [])
            keywords = result.get('keywords', [])[:15]
            measures = result.get('core_measures', [])[:8]
            risks = result.get('risks', {})
            entities = result.get('entities', {})
            
            html += f"""
    <div class="card">
        <h2>{i}. {metadata.get('title', '政策文件')}</h2>
        
        <div class="meta-grid">
            <div class="meta-item">
                <div class="label">发布日期</div>
                <div class="value">{metadata.get('date', 'N/A')}</div>
            </div>
            <div class="meta-item">
                <div class="label">发文机关</div>
                <div class="value">{metadata.get('source', 'N/A')}</div>
            </div>
            <div class="meta-item">
                <div class="label">政策类型</div>
                <div class="value">{result.get('policy_type', 'N/A')}</div>
            </div>
            <div class="meta-item">
                <div class="label">政策层级</div>
                <div class="value">{metadata.get('level', 'N/A')}</div>
            </div>
        </div>
        
        <div class="section">
            <h3>摘要</h3>
            <p style="color: #595959; line-height: 1.8;">{result.get('summary', '暂无摘要')}</p>
        </div>
        
        <div class="section">
            <h3>涉及领域</h3>
            <div class="tags">
"""
            for d in domains[:5]:
                html += f'<span class="tag">{d.get("name", "")} ({d.get("score", 0)})</span>'
            
            html += """
            </div>
        </div>
        
        <div class="section">
            <h3>关键词</h3>
            <div class="tags">
"""
            for k in keywords:
                html += f'<span class="tag">{k.get("word", "")}</span>'
            
            html += """
            </div>
        </div>
        
        <div class="section">
            <h3>核心措施</h3>
            <ul class="measures">
"""
            for m in measures:
                mtype = m.get('type', '其他')
                tag_class = 'warning' if mtype in ['禁止类', '义务类'] else ''
                html += f'<li><span class="tag {tag_class}">{mtype}</span> {m.get("text", "")[:80]}...</li>'
            
            html += """
            </ul>
        </div>
        
        <div class="section">
            <h3>风险提示</h3>
"""
            if risks.get('overall_level') == '高':
                html += '<p class="risk-high">整体风险等级: 高 - 需重点关注</p>'
            elif risks.get('overall_level') == '中':
                html += '<p class="risk-medium">整体风险等级: 中 - 需适当关注</p>'
            else:
                html += '<p>整体风险等级: 低</p>'
            
            for r in risks.get('suggestions', [])[:3]:
                html += f'<p>• {r.get("content", "")}</p>'
            
            html += """
        </div>
        
        <div class="section">
            <h3>关键主体</h3>
            <p style="color: #595959;">""" + '、'.join(entities.get('departments', [])[:10]) + """</p>
        </div>
    </div>
"""
        
        html += """
    <div class="footer">
        <p>政策文件分析报告 · 自动生成</p>
    </div>
</body>
</html>
"""
        
        return html
