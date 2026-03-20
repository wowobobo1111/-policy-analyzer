#!/usr/bin/env python3
"""
趋势分析模块
分析政策趋势、领域热点、关键词演变等
"""

import re
from collections import Counter, defaultdict
from datetime import datetime
from typing import Dict, List


class TrendAnalyzer:
    """政策趋势分析器"""
    
    def __init__(self):
        self.monthly_keywords = {
            '1月': ['开局', '起步', '计划', '部署'],
            '2月': ['春节', '复工', '两会', '预算'],
            '3月': ['两会', '开局', '落实', '推进'],
            '4月': ['一季度', '总结', '督查'],
            '5月': ['五四', '青年', '中期'],
            '6月': ['半年', '总结', '二季度'],
            '7月': ['半年', '部署', '督查'],
            '8月': ['暑期', '调研'],
            '9月': ['开学', '三季度'],
            '10月': ['国庆', '总结', '规划'],
            '11月': ['调研', '计划'],
            '12月': ['年度', '总结', '收官', '明年']
        }
    
    def analyze(self, file_list: List[Dict]) -> Dict:
        """执行趋势分析"""
        if not file_list:
            return {'error': '没有可分析的文件'}
        
        result = {
            'overview': {},
            'domain_trends': {},
            'keyword_trends': {},
            'timeline': [],
            'heatmap': {},
            'insights': []
        }
        
        sorted_files = sorted(file_list, key=lambda x: self._parse_date(
            x.get('analysis', {}).get('metadata', {}).get('date', '')
        ))
        
        result['overview'] = self._analyze_overview(sorted_files)
        
        result['domain_trends'] = self._analyze_domain_trends(sorted_files)
        
        result['keyword_trends'] = self._analyze_keyword_trends(sorted_files)
        
        result['timeline'] = self._build_timeline(sorted_files)
        
        result['heatmap'] = self._generate_heatmap(sorted_files)
        
        result['insights'] = self._generate_insights(result)
        
        return result
    
    def _parse_date(self, date_str: str) -> datetime:
        """解析日期"""
        if not date_str:
            return datetime(1900, 1, 1)
        
        formats = ['%Y-%m-%d', '%Y年%m月%d日', '%Y-%m', '%Y年%m月']
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except:
                continue
        
        try:
            parts = re.findall(r'\d+', date_str)
            if len(parts) >= 3:
                return datetime(int(parts[0]), int(parts[1]), int(parts[2]))
            elif len(parts) >= 2:
                return datetime(int(parts[0]), int(parts[1]), 1)
            elif len(parts) >= 1:
                return datetime(int(parts[0]), 1, 1)
        except:
            pass
        
        return datetime(1900, 1, 1)
    
    def _analyze_overview(self, sorted_files: List[Dict]) -> Dict:
        """分析概览"""
        overview = {
            'total_count': len(sorted_files),
            'date_range': {
                'start': '',
                'end': ''
            },
            'domain_distribution': {},
            'avg_text_length': 0
        }
        
        if sorted_files:
            first_date = sorted_files[0].get('analysis', {}).get('metadata', {}).get('date', '')
            last_date = sorted_files[-1].get('analysis', {}).get('metadata', {}).get('date', '')
            overview['date_range'] = {'start': first_date, 'end': last_date}
            
            all_domains = []
            for f in sorted_files:
                domains = f.get('analysis', {}).get('domains', [])
                all_domains.extend([d['name'] for d in domains])
            
            if all_domains:
                domain_counts = Counter(all_domains)
                overview['domain_distribution'] = dict(domain_counts.most_common(5))
        
        text_lengths = [len(f.get('text', '')) for f in sorted_files]
        if text_lengths:
            overview['avg_text_length'] = sum(text_lengths) // len(text_lengths)
        
        return overview
    
    def _analyze_domain_trends(self, sorted_files: List[Dict]) -> Dict:
        """分析领域趋势"""
        domain_timeline = defaultdict(list)
        
        for i, f in enumerate(sorted_files):
            date = f.get('analysis', {}).get('metadata', {}).get('date', '')
            domains = f.get('analysis', {}).get('domains', [])
            
            for d in domains:
                domain_timeline[d['name']].append({
                    'index': i,
                    'date': date,
                    'score': d['score']
                })
        
        trends = {}
        for domain, entries in domain_timeline.items():
            if len(entries) >= 1:
                scores = [e['score'] for e in entries]
                trends[domain] = {
                    'count': len(entries),
                    'avg_score': sum(scores) / len(scores),
                    'trend': self._calculate_trend(scores),
                    'timeline': entries
                }
        
        return trends
    
    def _analyze_keyword_trends(self, sorted_files: List[Dict]) -> Dict:
        """分析关键词趋势"""
        keyword_timeline = defaultdict(list)
        
        for i, f in enumerate(sorted_files):
            date = f.get('analysis', {}).get('metadata', {}).get('date', '')
            keywords = f.get('analysis', {}).get('keywords', [])[:10]
            
            for kw in keywords:
                keyword_timeline[kw['word']].append({
                    'index': i,
                    'date': date,
                    'freq': kw['freq']
                })
        
        trends = {}
        for word, entries in keyword_timeline.items():
            if len(entries) >= 2:
                freqs = [e['freq'] for e in entries]
                trends[word] = {
                    'count': len(entries),
                    'total_freq': sum(freqs),
                    'trend': self._calculate_trend(freqs),
                    'timeline': entries
                }
        
        sorted_trends = sorted(trends.items(), key=lambda x: x[1]['count'], reverse=True)[:20]
        return dict(sorted_trends)
    
    def _calculate_trend(self, values: List[int]) -> str:
        """计算趋势方向"""
        if len(values) < 2:
            return '稳定'
        
        first_half = sum(values[:len(values)//2])
        second_half = sum(values[len(values)//2:])
        
        if second_half > first_half * 1.2:
            return '上升'
        elif second_half < first_half * 0.8:
            return '下降'
        return '稳定'
    
    def _build_timeline(self, sorted_files: List[Dict]) -> List[Dict]:
        """构建时间线"""
        timeline = []
        
        for f in sorted_files:
            analysis = f.get('analysis', {})
            metadata = analysis.get('metadata', {})
            
            timeline.append({
                'filename': f.get('filename', ''),
                'date': metadata.get('date', '未知'),
                'title': metadata.get('title', ''),
                'domains': [d['name'] for d in analysis.get('domains', [])[:3]],
                'keywords': [k['word'] for k in analysis.get('keywords', [])[:5]],
                'policy_type': analysis.get('policy_type', '其他'),
                'level': metadata.get('level', '')
            })
        
        return timeline
    
    def _generate_heatmap(self, sorted_files: List[Dict]) -> Dict:
        """生成热力图数据"""
        heatmap = {
            'domains': [],
            'time_periods': [],
            'data': []
        }
        
        all_domains = set()
        time_periods = set()
        
        for f in sorted_files:
            date = f.get('analysis', {}).get('metadata', {}).get('date', '')
            if date:
                time_periods.add(date[:7] if len(date) >= 7 else date)
            
            domains = f.get('analysis', {}).get('domains', [])
            all_domains.update([d['name'] for d in domains])
        
        heatmap['domains'] = list(all_domains)[:10]
        heatmap['time_periods'] = sorted(list(time_periods))
        
        for domain in heatmap['domains']:
            for period in heatmap['time_periods']:
                count = 0
                for f in sorted_files:
                    date = f.get('analysis', {}).get('metadata', {}).get('date', '')
                    if date and date[:7] == period:
                        domains = f.get('analysis', {}).get('domains', [])
                        if any(d['name'] == domain for d in domains):
                            count += 1
                
                if count > 0:
                    heatmap['data'].append({
                        'domain': domain,
                        'period': period,
                        'value': count
                    })
        
        return heatmap
    
    def _generate_insights(self, result: Dict) -> List[Dict]:
        """生成洞察"""
        insights = []
        
        overview = result.get('overview', {})
        if overview.get('domain_distribution'):
            top_domain = max(overview['domain_distribution'].items(), key=lambda x: x[1])
            insights.append({
                'type': '热点领域',
                'content': f"当前最热领域为'{top_domain[0]}', 涉及 {top_domain[1]} 个文件"
            })
        
        domain_trends = result.get('domain_trends', {})
        rising_domains = [(d, t['trend']) for d, t in domain_trends.items() if t['trend'] == '上升']
        if rising_domains:
            insights.append({
                'type': '上升趋势',
                'content': f"{', '.join([d[0] for d in rising_domains[:3]])}领域关注度呈上升趋势"
            })
        
        keyword_trends = result.get('keyword_trends', {})
        rising_keywords = [(w, t['trend']) for w, t in keyword_trends.items() if t['trend'] == '上升']
        if rising_keywords:
            insights.append({
                'type': '热词变化',
                'content': f"关键词 {', '.join([w[0] for w in rising_keywords[:5]])} 出现频率上升"
            })
        
        timeline = result.get('timeline', [])
        if len(timeline) >= 2:
            insights.append({
                'type': '时间跨度',
                'content': f"分析文件时间跨度: {timeline[0]['date']} 至 {timeline[-1]['date']}"
            })
        
        return insights
