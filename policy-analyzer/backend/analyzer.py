#!/usr/bin/env python3
"""
政策文件多维度分析引擎
包含: 关键词提取, 领域分类, 实体识别, 措施提取, 摘要生成, 图表分析
"""

import re
import json
from collections import Counter
from datetime import datetime
from typing import Dict, List, Tuple


class PolicyAnalyzer:
    """政策文件分析器"""
    
    POLICY_TYPES = {
        '法律': ['法', '法律'],
        '行政法规': ['条例', '规定'],
        '部门规章': ['办法', '规定', '细则', '规程'],
        '规范性文件': ['通知', '意见', '决定', '公告'],
        '党内法规': ['准则', '条例', '规则', '规定'],
        '其他': []
    }
    
    DOMAINS = {
        '经济发展': ['经济', '发展', '增长', 'GDP', '产业', '企业', '投资', '市场'],
        '财政税收': ['财政', '税收', '税务', '预算', '支出', '收入', '补贴', '减免'],
        '科技创新': ['科技', '创新', '研发', '技术', '专利', '成果', '高新'],
        '教育文化': ['教育', '学校', '培训', '文化', '教材', '教学', '师资'],
        '医疗卫生': ['医疗', '卫生', '健康', '医院', '医保', '药品', '防疫'],
        '社会保障': ['社保', '养老', '就业', '失业', '低保', '保障', '福利'],
        '环境保护': ['环保', '污染', '生态', '节能', '减排', '绿化', '环境'],
        '城市建设': ['城市', '建设', '规划', '住房', '地产', '建筑', '市政'],
        '交通运输': ['交通', '运输', '物流', '道路', '铁路', '航空', '港口'],
        '农业农村': ['农业', '农村', '农民', '土地', '粮食', '农产品', '乡村振兴'],
        '市场监管': ['市场', '监管', '质量', '安全', '标准', '检测', '执法'],
        '公共安全': ['安全', '应急', '消防', '治安', '维稳', '风险', '隐患'],
        '政务服务': ['政务', '服务', '审批', '办理', '便民', '一网通办'],
        '人才就业': ['人才', '就业', '招聘', '用工', '创业', '职业', '劳务']
    }
    
    MEASURE_KEYWORDS = [
        '应当', '必须', '要求', '禁止', '不得', '可以', '鼓励', '支持',
        '加强', '完善', '建立', '健全', '制定', '落实', '推进', '开展',
        '实施', '执行', '规范', '优化', '提升', '推动', '促进', '加快'
    ]
    
    RISK_INDICATORS = [
        '风险', '隐患', '问题', '困难', '挑战', '不足', '薄弱', '违规',
        '违法', '处罚', '责任', '追究', '禁止', '限制', '严格', '违规'
    ]
    
    def __init__(self):
        self.stopwords = set([
            '的', '了', '是', '在', '和', '与', '对', '为', '有', '等', '及', '或', '本', '其',
            '这', '那', '各', '该', '将', '已', '已经', '正在', '要', '会', '能', '可', '也',
            '都', '而', '但', '并', '不', '没', '没有', '无', '之', '于', '从', '被', '使',
            '由', '以', '及', '至', '关于', '对于', '由于', '随着', '通过', '按照', '根据'
        ])
    
    def analyze(self, text: str, source_info: Dict = None) -> Dict:
        """执行完整的多维度分析"""
        if not text or len(text) < 10:
            return self._empty_analysis()
        
        result = {
            'metadata': self._extract_metadata(text, source_info),
            'keywords': self._extract_keywords(text),
            'domains': self._classify_domains(text),
            'policy_type': self._classify_policy_type(text),
            'core_measures': self._extract_core_measures(text),
            'entities': self._extract_entities(text),
            'timeline': self._extract_timeline(text),
            'related_policies': self._extract_related_policies(text),
            'tables_data': self._extract_tables_data(text),
            'statistics': self._calculate_statistics(text),
            'summary': self._generate_summary(text),
            'sentiment': self._analyze_sentiment(text),
            'action_verbs': self._extract_action_verbs(text),
            'quantitative_indicators': self._extract_quantitative(text),
            'analyzed_at': datetime.now().isoformat()
        }
        
        return result
    
    def _empty_analysis(self) -> Dict:
        """返回空分析结果"""
        return {
            'metadata': {'title': '未知', 'date': '', 'source': ''},
            'keywords': [],
            'domains': [],
            'policy_type': '其他',
            'core_measures': [],
            'entities': {'departments': [], 'persons': [], 'organizations': []},
            'timeline': [],
            'related_policies': [],
            'tables_data': [],
            'statistics': {},
            'summary': '文本内容不足',
            'sentiment': '中性',
            'action_verbs': [],
            'quantitative_indicators': [],
            'analyzed_at': datetime.now().isoformat()
        }
    
    def _extract_metadata(self, text: str, source_info: Dict = None) -> Dict:
        """提取元数据"""
        metadata = {
            'title': '',
            'doc_number': '',
            'date': '',
            'source': '',
            'level': ''
        }
        
        lines = text.split('\n')[:20]
        
        for line in lines:
            line = line.strip()
            
            if not metadata['title'] and len(line) > 5 and len(line) < 100:
                for type_kw in ['通知', '意见', '办法', '规定', '决定', '公告', '批复', '函']:
                    if type_kw in line and ('关于' in line or len(line) < 50):
                        metadata['title'] = line
                        break
                if not metadata['title'] and 5 < len(line) < 30:
                    metadata['title'] = line
            
            if not metadata['date']:
                date_match = re.search(r'(\d{4})[年\-/](\d{1,2})[月\-/](\d{1,2})', line)
                if date_match:
                    metadata['date'] = f"{date_match.group(1)}-{date_match.group(2).zfill(2)}-{date_match.group(3).zfill(2)}"
            
            if not metadata['source']:
                for kw in ['发文机关', '发布单位', '发布机关', '印发单位', '主送', '抄送']:
                    if kw in line:
                        parts = re.split(r'[:：]', line, 1)
                        if len(parts) > 1:
                            metadata['source'] = parts[1].strip()
                            break
            
            if not metadata['doc_number']:
                doc_match = re.search(r'[\u4e00-\u9fa5]+[〔\[【]?\d{4}[】\]]?[‑\-]?\d+[号]?', line)
                if doc_match:
                    metadata['doc_number'] = doc_match.group()
        
        if source_info:
            metadata['source_file'] = source_info.get('filename', '')
            if source_info.get('source'):
                metadata['source'] = metadata['source'] or source_info['source']
        
        if not metadata['title']:
            metadata['title'] = source_info.get('filename', '政策文件') if source_info else '政策文件'
        
        metadata['level'] = self._infer_level(text)
        
        return metadata
    
    def _infer_level(self, text: str) -> str:
        """推断政策层级"""
        if '国务院' in text or '国务院办公厅' in text:
            return '国家级'
        elif any(kw in text for kw in ['教育部', '财政部', '发改委', '工信部', '科技部']):
            return '部委级'
        elif '省' in text and '人民政府' in text:
            return '省级'
        elif '市' in text and ('人民政府' in text or '政府办' in text):
            return '市级'
        elif '区' in text or '县' in text:
            return '区县级'
        return '其他'
    
    def _classify_policy_type(self, text: str) -> str:
        """分类政策类型"""
        scores = {}
        
        for ptype, keywords in self.POLICY_TYPES.items():
            if ptype == '其他':
                continue
            count = sum(text.count(kw) for kw in keywords)
            if count > 0:
                scores[ptype] = count
        
        if scores:
            return max(scores, key=scores.get)
        return '其他'
    
    def _extract_keywords(self, text: str, top_n: int = 30) -> List[Dict]:
        """提取关键词及权重"""
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', text)
        
        filtered = [w for w in words if w not in self.stopwords and len(w) >= 2]
        
        word_freq = Counter(filtered)
        
        total = sum(word_freq.values())
        
        keywords = []
        for word, freq in word_freq.most_common(top_n * 2):
            if len(word) >= 2:
                weight = freq / total * 10000
                keywords.append({
                    'word': word,
                    'freq': freq,
                    'weight': round(weight, 4)
                })
        
        keywords = [k for k in keywords if k['weight'] > 0.5][:top_n]
        
        return keywords
    
    def _classify_domains(self, text: str) -> List[Dict]:
        """分类政策涉及领域"""
        domain_scores = {}
        
        for domain, keywords in self.DOMAINS.items():
            score = sum(text.count(kw) for kw in keywords)
            if score > 0:
                domain_scores[domain] = score
        
        sorted_domains = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
        
        return [{'name': d[0], 'score': d[1]} for d in sorted_domains[:5]]
    
    def _extract_core_measures(self, text: str) -> List[Dict]:
        """提取核心政策措施"""
        measures = []
        lines = text.split('\n')
        
        current_section = ''
        for i, line in enumerate(lines):
            line = line.strip()
            
            if re.match(r'^[一二三四五六七八九十]+[、.．]', line) or re.match(r'^第[一二三四五六七八九十]+条', line):
                current_section = line[:20]
            
            if len(line) > 15 and len(line) < 300:
                has_keyword = any(kw in line for kw in self.MEASURE_KEYWORDS)
                
                if has_keyword:
                    measure_type = self._classify_measure_type(line)
                    
                    measures.append({
                        'text': line,
                        'type': measure_type,
                        'section': current_section
                    })
        
        seen = set()
        unique = []
        for m in measures:
            key = m['text'][:50]
            if key not in seen:
                seen.add(key)
                unique.append(m)
        
        return unique[:30]
    
    def _classify_measure_type(self, text: str) -> str:
        """分类措施类型"""
        types = {
            '禁止类': ['禁止', '不得', '严禁', '不准', '不许'],
            '义务类': ['应当', '必须', '要求', '需要'],
            '激励类': ['鼓励', '支持', '奖励', '补贴', '优惠'],
            '许可类': ['可以', '允许', '批准', '许可'],
            '监管类': ['监督', '检查', '考核', '评估', '监测'],
            '保障类': ['保障', '确保', '维护', '保护']
        }
        
        for mtype, keywords in types.items():
            if any(kw in text for kw in keywords):
                return mtype
        
        return '其他'
    
    def _extract_entities(self, text: str) -> Dict:
        """提取命名实体"""
        entities = {
            'departments': [],
            'organizations': [],
            'persons': []
        }
        
        dept_patterns = [
            r'([\u4e00-\u9fa5]{2,6}(?:部|委|局|厅|办|署|院|校|所|中心|委员会))',
            r'([\u4e00-\u9fa5]{2,10}(?:人民政府|政府办公厅))',
            r'([\u4e00-\u9fa5]{2,8}厅)',
            r'([\u4e00-\u9fa5]{2,6}局)',
        ]
        
        for pattern in dept_patterns:
            matches = re.findall(pattern, text)
            entities['departments'].extend(matches)
        
        entities['departments'] = list(set(entities['departments']))[:20]
        
        org_patterns = [
            r'([\u4e00-\u9fa5]{2,}(?:公司|企业|集团|协会|联盟|学会))',
            r'([\u4e00-\u9fa5]{2,}(?:银行|基金|机构))',
        ]
        
        for pattern in org_patterns:
            matches = re.findall(pattern, text)
            entities['organizations'].extend(matches)
        
        entities['organizations'] = list(set(entities['organizations']))[:15]
        
        return entities
    
    def _extract_timeline(self, text: str) -> List[Dict]:
        """提取时间线"""
        events = []
        
        date_pattern = r'(\d{4})[年\-/](\d{1,2})[月\-/](\d{1,2})?'
        matches = re.finditer(date_pattern, text)
        
        for match in matches:
            date_str = f"{match.group(1)}-{match.group(2).zfill(2)}"
            if match.group(3):
                date_str += f"-{match.group(3).zfill(2)}"
            
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 100)
            context = text[start:end].replace('\n', ' ').strip()
            
            events.append({
                'date': date_str,
                'description': context
            })
        
        events = events[:20]
        return events
    
    def _extract_related_policies(self, text: str) -> List[Dict]:
        """提取关联政策"""
        related = []
        
        policy_refs = re.findall(r'《([^》]+)》', text)
        for ref in set(policy_refs):
            related.append({
                'name': ref,
                'type': '引用'
            })
        
        law_refs = re.findall(r'第\s*[\d一二三四五六七八九十]+\s*条', text)
        if law_refs:
            related.append({
                'name': f"涉及法规条款 {len(set(law_refs))} 处",
                'type': '条款引用'
            })
        
        return related[:15]
    
    def _extract_tables_data(self, text: str) -> List[Dict]:
        """提取表格数据"""
        tables = []
        
        table_sections = re.findall(r'\[表格\d+\](.+?)(?=\[表格|\Z)', text, re.DOTALL)
        
        for i, section in enumerate(table_sections, 1):
            rows = [r.strip() for r in section.split('\n') if r.strip() and '|' in r]
            
            if rows:
                tables.append({
                    'index': i,
                    'rows': rows[:20],
                    'row_count': len(rows)
                })
        
        return tables
    
    def _calculate_statistics(self, text: str) -> Dict:
        """计算文本统计"""
        chars = len(text)
        words = len(re.findall(r'[\u4e00-\u9fa5]', text))
        sentences = len(re.findall(r'[。！？]', text))
        paragraphs = len([p for p in text.split('\n') if p.strip()])
        
        return {
            'char_count': chars,
            'chinese_char_count': words,
            'sentence_count': sentences,
            'paragraph_count': paragraphs,
            'avg_sentence_length': round(words / sentences, 1) if sentences > 0 else 0
        }
    
    def _generate_summary(self, text: str, max_len: int = 500) -> str:
        """生成摘要"""
        sentences = re.split(r'[。！？\n]', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 15]
        
        scored = []
        for i, sent in enumerate(sentences):
            score = 0
            for kw in self.MEASURE_KEYWORDS:
                if kw in sent:
                    score += 2
            if '关于' in sent or '为了' in sent:
                score += 3
            if i < 3:
                score += 1
            scored.append((sent, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        
        summary = ''
        for sent, _ in scored:
            if len(summary) + len(sent) <= max_len:
                summary += sent + '。'
            if len(summary) >= max_len * 0.8:
                break
        
        return summary.strip() if summary else text[:max_len] + '...'
    
    def _analyze_sentiment(self, text: str) -> str:
        """情感分析"""
        positive = ['鼓励', '支持', '促进', '推动', '加强', '完善', '优化', '提升', '奖励', '表彰']
        negative = ['禁止', '限制', '处罚', '严禁', '严肃', '追究', '责任', '风险', '隐患', '问题']
        
        pos_count = sum(text.count(w) for w in positive)
        neg_count = sum(text.count(w) for w in negative)
        
        if pos_count > neg_count * 1.5:
            return '积极'
        elif neg_count > pos_count * 1.5:
            return '审慎'
        else:
            return '中性'
    
    def _extract_action_verbs(self, text: str) -> Dict:
        """提取行为动词统计"""
        verb_stats = {}
        
        for verb in self.MEASURE_KEYWORDS:
            count = text.count(verb)
            if count > 0:
                verb_stats[verb] = count
        
        return dict(sorted(verb_stats.items(), key=lambda x: x[1], reverse=True))
    
    def _extract_quantitative(self, text: str) -> List[Dict]:
        """提取量化指标"""
        indicators = []
        
        patterns = [
            (r'(\d+(?:\.\d+)?)\s*(?:亿元|万元|元)', '金额'),
            (r'(\d+(?:\.\d+)?)\s*(?:万人|万人)', '人口'),
            (r'(\d+(?:\.\d+)?)\s*(?:%|[百千万亿]分之?\d+)', '比例'),
            (r'(\d+(?:\.\d+)?)\s*(?:年|个月|日)', '时间'),
            (r'(\d+(?:\.\d+)?)\s*(?:公里|米|平方米|公顷)', '面积'),
            (r'(\d+(?:\.\d+)?)\s*(?:吨|千克|万吨|亿)', '重量'),
        ]
        
        for pattern, unit_type in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                indicators.append({
                    'value': match if isinstance(match, str) else match[0] if isinstance(match, tuple) else str(match),
                    'type': unit_type,
                    'pattern': pattern
                })
        
        return indicators[:30]
