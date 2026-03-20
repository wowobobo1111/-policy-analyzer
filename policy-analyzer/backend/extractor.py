#!/usr/bin/env python3
"""
政策文件文本提取器
支持: PDF, Word, Excel, 图片(OCR), 网页URL, 纯文本
"""

import os
import re
from pathlib import Path
from urllib.parse import urlparse
import tempfile


class TextExtractor:
    """统一文本提取器"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.doc', '.xlsx', '.xls', '.txt', '.md', 
                                   '.jpg', '.jpeg', '.png', '.gif', '.svg', '.bmp', '.tiff', '.tif']
    
    def extract(self, filepath: str) -> str:
        """根据文件类型提取文本"""
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext == '.pdf':
            return self._extract_pdf(filepath)
        elif ext in ['.docx', '.doc']:
            return self._extract_word(filepath)
        elif ext in ['.xlsx', '.xls']:
            return self._extract_excel(filepath)
        elif ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']:
            return self._extract_image(filepath)
        elif ext == '.gif':
            return self._extract_image(filepath)
        elif ext == '.svg':
            return self._extract_svg(filepath)
        elif ext in ['.txt', '.md']:
            return self._extract_text(filepath)
        else:
            return f"[错误] 不支持的文件格式: {ext}"
    
    def _extract_pdf(self, filepath: str) -> str:
        """提取PDF文本"""
        try:
            import fitz
            doc = fitz.open(filepath)
            text_parts = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"[第{page_num+1}页]\n{text}")
                else:
                    text_parts.append(f"[第{page_num+1}页 - 需要OCR识别]")
            
            doc.close()
            
            if any('需要OCR识别' in t for t in text_parts):
                try:
                    ocr_text = self._extract_pdf_ocr(filepath)
                    if ocr_text:
                        return ocr_text
                except:
                    pass
            
            return '\n\n'.join(text_parts)
        
        except ImportError:
            return "[错误] 请安装PyMuPDF: pip install pymupdf"
        except Exception as e:
            return f"[错误] PDF提取失败: {str(e)}"
    
    def _extract_pdf_ocr(self, filepath: str) -> str:
        """OCR提取扫描版PDF"""
        try:
            import fitz
            from PIL import Image
            import pytesseract
            
            doc = fitz.open(filepath)
            text_parts = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                
                if not text.strip():
                    pix = page.get_pixmap(dpi=200)
                    img_data = pix.tobytes("png")
                    
                    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                        tmp.write(img_data)
                        tmp_path = tmp.name
                    
                    try:
                        img = Image.open(tmp_path)
                        ocr_text = pytesseract.image_to_string(img, lang='chi_sim')
                        text_parts.append(f"[第{page_num+1}页-OCR]\n{ocr_text}")
                    finally:
                        os.unlink(tmp_path)
                else:
                    text_parts.append(f"[第{page_num+1}页]\n{text}")
            
            doc.close()
            return '\n\n'.join(text_parts)
        
        except Exception as e:
            return None
    
    def _extract_word(self, filepath: str) -> str:
        """提取Word文档"""
        try:
            from docx import Document
            
            doc = Document(filepath)
            paragraphs = []
            
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            tables_text = []
            for i, table in enumerate(doc.tables):
                table_text = [f"[表格{i+1}]"]
                for row in table.rows:
                    cells = [cell.text.strip() for cell in row.cells]
                    if any(cells):
                        table_text.append(' | '.join(cells))
                tables_text.append('\n'.join(table_text))
            
            result = '\n\n'.join(paragraphs)
            if tables_text:
                result += '\n\n' + '\n\n'.join(tables_text)
            
            return result
        
        except ImportError:
            return "[错误] 请安装python-docx: pip install python-docx"
        except Exception as e:
            return f"[错误] Word提取失败: {str(e)}"
    
    def _extract_excel(self, filepath: str) -> str:
        """提取Excel表格"""
        try:
            import openpyxl
            
            wb = openpyxl.load_workbook(filepath, data_only=True)
            sheets_text = []
            
            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                sheet_text = [f"[工作表: {sheet_name}]"]
                
                for row in sheet.iter_rows(values_only=True):
                    cells = [str(cell) if cell is not None else '' for cell in row]
                    if any(cells):
                        sheet_text.append(' | '.join(cells))
                
                sheets_text.append('\n'.join(sheet_text))
            
            return '\n\n'.join(sheets_text)
        
        except ImportError:
            return "[错误] 请安装openpyxl: pip install openpyxl"
        except Exception as e:
            return f"[错误] Excel提取失败: {str(e)}"
    
    def _extract_image(self, filepath: str) -> str:
        """OCR提取图片文字"""
        try:
            from PIL import Image
            import pytesseract
            
            img = Image.open(filepath)
            
            lang = 'chi_sim+eng'
            
            text = pytesseract.image_to_string(img, lang=lang)
            
            return text.strip() if text.strip() else "[警告] 未识别到文字内容"
        
        except ImportError:
            return "[错误] 请安装tesseract和pytesseract: pip install pytesseract"
        except Exception as e:
            return f"[错误] 图片OCR失败: {str(e)}"
    
    def _extract_svg(self, filepath: str) -> str:
        """提取SVG文本内容"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            text_parts = []
            
            text_tags = re.findall(r'<text[^>]*>([^<]+)</text>', content, re.DOTALL)
            text_parts.extend(text_tags)
            
            title_tags = re.findall(r'<title>([^<]+)</title>', content)
            text_parts.extend(title_tags)
            
            desc_tags = re.findall(r'<desc>([^<]+)</desc>', content)
            text_parts.extend(desc_tags)
            
            if not text_parts:
                return "[信息] SVG文件不包含可提取的文本"
            
            return '\n'.join(text_parts)
        
        except Exception as e:
            return f"[错误] SVG提取失败: {str(e)}"
    
    def _extract_text(self, filepath: str) -> str:
        """提取纯文本"""
        try:
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
            
            for encoding in encodings:
                try:
                    with open(filepath, 'r', encoding=encoding) as f:
                        return f.read()
                except:
                    continue
            
            return "[错误] 无法识别文件编码"
        
        except Exception as e:
            return f"[错误] 文本提取失败: {str(e)}"
    
    def extract_from_url(self, url: str) -> str:
        """从网页URL提取内容"""
        try:
            import requests
            from html.parser import HTMLParser
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.encoding = response.apparent_encoding or 'utf-8'
            
            class TextExtractorHTML(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text = []
                    self.skip = False
                    self.skip_tags = {'script', 'style', 'nav', 'header', 'footer', 'noscript'}
                    self.current_tag = None
                    self.paragraph_tags = {'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'div'}
                
                def handle_starttag(self, tag, attrs):
                    self.current_tag = tag
                    if tag in self.skip_tags:
                        self.skip = True
                
                def handle_endtag(self, tag):
                    if tag in self.skip_tags:
                        self.skip = False
                    if tag == self.current_tag:
                        self.current_tag = None
                    if tag in self.paragraph_tags and not self.skip:
                        self.text.append('\n')
                
                def handle_data(self, data):
                    if not self.skip and data.strip():
                        self.text.append(data.strip())
            
            parser = TextExtractorHTML()
            parser.feed(response.text)
            
            text = ' '.join(parser.text)
            text = re.sub(r'\n\s*\n', '\n\n', text)
            text = re.sub(r' +', ' ', text)
            
            return text.strip()
        
        except ImportError:
            return "[错误] 请安装requests: pip install requests"
        except Exception as e:
            return f"[错误] URL抓取失败: {str(e)}"
