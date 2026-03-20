#!/usr/bin/env python3
"""
政策文件比对模块
支持多文件相似内容检测、差异分析、趋势比对
"""

import re
from typing import List, Dict, Tuple
from collections import Counter


class PolicyComparer:
    """政策文件比对器"""
    
    def __init__(self, similarity_threshold: float = 0.6):
        self.similarity_threshold = similarity_threshold
    
    def compare(self, file_list: List[Dict]) -> Dict:
        """执行完整比对分析"""
        if len(file_list) < 2:
            return {'error': '至少需要2个文件'}
        
        result = {
            'documents': [],
            'commonalities': {
                'keywords': [],
                'domains': [],
                'entities': []
            },
            'differences': [],
            'similar_passages': [],
            'trend_comparison': {},
            'summary': ''
        }
        
        for file_data in file_list:
            doc_info = {
                'id': file_data.get('id', ''),
                'filename': file_data.get('filename', '未知'),
                'analysis': file_data.get('analysis', {}),
                'text_length': len(file_data.get('text', ''))
            }
            
            analysis = file_data.get('analysis', {})
            metadata = analysis.get('metadata', {})
            doc_info['title'] = metadata.get('title', '')
            doc_info['date'] = metadata.get('date', '')
            doc_info['domains'] = [d['name'] for d in analysis.get('domains', [])]
            doc_info['keywords'] = [k['word'] for k in analysis.get('keywords', [])[:15]]
            doc_info['core_measures'] = analysis.get('core_measures', [])
            
            result['documents'].append(doc_info)
        
        keywords_list = [set(doc['keywords']) for doc in result['documents']]
        common_keywords = set.intersection(*keywords_list) if keywords_list else set()
        result['commonalities']['keywords'] = list(common_keywords)
        
        domains_list = [set(doc['domains']) for doc in result['documents']]
        common_domains = set.intersection(*domains_list) if domains_list else set()
        result['commonalities']['domains'] = list(common_domains)
        
        result['similar_passages'] = self._find_similar_passages(file_list)
        
        result['differences'] = self._analyze_differences(result['documents'])
        
        result['trend_comparison'] = self._analyze_trends(file_list)
        
        result['summary'] = self._generate_comparison_summary(result)
        
        return result
    
    def _find_similar_passages(self, file_list: List[Dict], top_n: int = 10) -> List[Dict]:
        """查找相似段落"""
        similar = []
        
        for i in range(len(file_list)):
            for j in range(i + 1, len(file_list)):
                text1 = file_list[i].get('text', '')
                text2 = file_list[j].get('text', '')
                
                sents1 = self._split_sentences(text1)
                sents2 = self._split_sentences(text2)
                
                for s1 in sents1:
                    if len(s1) < 30:
                        continue
                    
                    for s2 in sents2:
                        if len(s2) < 30:
                            continue
                        
                        sim = self._calculate_similarity(s1, s2)
                        
                        if sim >= self.similarity_threshold:
                            similar.append({
                                'file1': file_list[i].get('filename', ''),
                                'file2': file_list[j].get('filename', ''),
                                'passage1': s1[:150] + ('...' if len(s1) > 150 else ''),
                                'passage2': s2[:150] + ('...' if len(s2) > 150 else ''),
                                'similarity': round(sim, 2)
                            })
        
        similar.sort(key=lambda x: x['similarity'], reverse=True)
        return similar[:top_n]
    
    def _split_sentences(self, text: str) -> List[str]:
        """分割句子"""
        sentences = re.split(r'[。！？\n]', text)
        return [s.strip() for s in sentences if len(s.strip()) > 10]
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        words1 = set(self._extract_words(text1))
        words2 = set(self._extract_words(text2))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union)
    
    def _extract_words(self, text: str) -> List[str]:
        """提取词语"""
        return re.findall(r'[\u4e00-\u9fa5]{2,}', text)
    
    def _analyze_differences(self, documents: List[Dict]) -> List[Dict]:
        """分析差异"""
        differences = []
        
        dates = [doc.get('date', '') for doc in documents]
        dates = [d for d in dates if d]
        if len(set(dates)) > 1:
            differences.append({
                'type': '时间差异',
                'description': f'不同文件的发布时间不同: {", ".join(dates)}',
                'impact': '发布时间差异可能影响政策的时效性和关联性'
            })
        
        levels = list(set(doc.get('analysis', {}).get('metadata', {}).get('level', '') for doc in documents))
        if len(levels) > 1:
            differences.append({
                'type': '层级差异',
                'description': f'涉及不同政策层级: {", ".join(levels)}',
                'impact': '不同层级的政策执行力度和范围可能有差异'
            })
        
        all_domains = []
        for doc in documents:
            all_domains.extend(doc.get('domains', []))
        domain_counts = Counter(all_domains)
        
        unique_domains = [d for d, c in domain_counts.items() if c == 1]
        if unique_domains:
            differences.append({
                'type': '领域差异',
                'description': f'各文件独有领域: {", ".join(unique_domains[:5])}',
                'impact': '不同文件关注的领域重点有所不同'
            })
        
        measures_by_doc = {}
        for doc in documents:
            measures = doc.get('core_measures', [])
            measure_types = set(m.get('type', '') for m in measures)
            measures_by_doc[doc.get('filename', '')] = measure_types
        
        all_types = set()
        for types in measures_by_doc.values():
            all_types.update(types)
        
        for doc_name, types in measures_by_doc.items():
            missing = all_types - types
            if missing:
                differences.append({
                    'type': '措施类型差异',
                    'description': f'{doc_name} 缺少: {", ".join(missing)}',
                    'impact': '可能影响政策的完整性和执行效果'
                })
        
        return differences
    
    def _analyze_trends(self, file_list: List[Dict]) -> Dict:
        """分析趋势"""
        trends = {
            'time_order': [],
            'domain_evolution': {},
            'keyword_evolution': {},
            'measure_evolution': []
        }
        
        sorted_files = sorted(file_list, key=lambda x: x.get('analysis', {}).get('metadata', {}).get('date', ''))
        
        for f in sorted_files:
            analysis = f.get('analysis', {})
            metadata = analysis.get('metadata', {})
            
            trends['time_order'].append({
                'filename': f.get('filename', ''),
                'date': metadata.get('date', '未知'),
                'domains': [d['name'] for d in analysis.get('domains', [])[:3]],
                'keyword_count': len(analysis.get('keywords', [])),
                'measure_count': len(analysis.get('core_measures', []))
            })
        
        for i, f in enumerate(sorted_files):
            analysis = f.get('analysis', {})
            for kw in analysis.get('keywords', [])[:5]:
                word = kw.get('word', '')
                if word not in trends['keyword_evolution']:
                    trends['keyword_evolution'][word] = []
                trends['keyword_evolution'][word].append({
                    'file_index': i,
                    'filename': f.get('filename', ''),
                    'freq': kw.get('freq', 0)
                })
        
        for i, f in enumerate(sorted_files):
            analysis = f.get('analysis', {})
            verb_stats = analysis.get('action_verbs', {})
            
            for verb, count in verb_stats.items():
                trends['measure_evolution'].append({
                    'verb': verb,
                    'count': count,
                    'file_index': i,
                    'filename': f.get('filename', '')
                })
        
        return trends
    
    def _generate_comparison_summary(self, result: Dict) -> str:
        """生成比对摘要"""
        doc_count = len(result['documents'])
        
        summary_parts = [
            f"本次比对共分析 {doc_count} 个政策文件。"
        ]
        
        common_keywords = result['commonalities']['keywords']
        if common_keywords:
            summary_parts.append(f"共同关键词: {', '.join(common_keywords[:5])}。")
        
        common_domains = result['commonalities']['domains']
        if common_domains:
            summary_parts.append(f"共同涉及领域: {', '.join(common_domains)}。")
        
        similar_count = len(result['similar_passages'])
        if similar_count > 0:
            summary_parts.append(f"发现 {similar_count} 处相似内容。")
        
        diff_count = len(result['differences'])
        if diff_count > 0:
            summary_parts.append(f"存在 {diff_count} 处明显差异。")
        
        return ' '.join(summary_parts)
    
    def export_comparison_report(self, comparison: Dict, format: str = 'html') -> str:
        """导出比对报告"""
        if format == 'html':
            return self._generate_comparison_html(comparison)
        elif format == 'json':
            import json
            return json.dumps(comparison, ensure_ascii=False, indent=2)
        else:
            return str(comparison)
    
    def _generate_comparison_html(self, comparison: Dict) -> str:
        """生成HTML比对报告"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>政策文件比对报告</title>
            <style>
                body {{ font-family: Microsoft YaHei, sans-serif; padding: 20px; line-height: 1.8; }}
                h1 {{ color: #1890ff; border-bottom: 2px solid #1890ff; padding-bottom: 10px; }}
                h2 {{ color: #333; margin-top: 30px; }}
                .summary {{ background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                .doc-card {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 8px; }}
                .tag {{ display: inline-block; background: #e6f4ff; color: #1890ff; padding: 2px 10px; border-radius: 10px; margin: 2px; }}
                .similar {{ background: #fff7e6; padding: 10px; margin: 5px 0; border-left: 3px solid #fa8c16; }}
                .diff {{ background: #fff2f0; padding: 10px; margin: 5px 0; border-left: 3px solid #ff4d4f; }}
            </style>
        </head>
        <body>
            <h1>政策文件比对报告</h1>
            <div class="summary">
                <h3>比对摘要</h3>
                <p>{comparison.get('summary', '')}</p>
            </div>
            
            <h2>文件概览</h2>
        """
        
        for doc in comparison.get('documents', []):
            html += f"""
            <div class="doc-card">
                <h3>{doc.get('filename', '')}</h3>
                <p>标题: {doc.get('title', 'N/A')}</p>
                <p>日期: {doc.get('date', 'N/A')}</p>
                <p>领域: {' '.join(f'<span class="tag">{d}</span>' for d in doc.get('domains', []))}</p>
                <p>关键词: {' '.join(f'<span class="tag">{k}</span>' for k in doc.get('keywords', [])[:10])}</p>
            </div>
            """
        
        html += "<h2>相似内容</h2>"
        for sim in comparison.get('similar_passages', [])[:5]:
            html += f"""
            <div class="similar">
                <p><strong>{sim.get('file1', '')}</strong> ↔ <strong>{sim.get('file2', '')}</strong> (相似度: {sim.get('similarity', 0)})</p>
                <p>{sim.get('passage1', '')}</p>
                <p>{sim.get('passage2', '')}</p>
            </div>
            """
        
        html += "<h2>差异分析</h2>"
        for diff in comparison.get('differences', []):
            html += f"""
            <div class="diff">
                <p><strong>{diff.get('type', '')}</strong></p>
                <p>{diff.get('description', '')}</p>
                <p><em>{diff.get('impact', '')}</em></p>
            </div>
            """
        
        html += "</body></html>"
        return html
