#!/usr/bin/env python3
"""
风险检测模块
识别政策中的潜在风险点、执行难点和合规风险
"""

import re
from typing import Dict, List


class RiskDetector:
    """政策风险检测器"""
    
    def __init__(self):
        self.risk_keywords = {
            '合规风险': ['违规', '违法', '处罚', '罚款', '刑事责任', '追究', '处分'],
            '执行风险': ['困难', '难度', '复杂', '协调', '落实难', '执行难'],
            '政策冲突': ['矛盾', '冲突', '不一致', '抵触', '重复'],
            '遗漏风险': ['漏洞', '空白', '缺失', '不足', '薄弱'],
            '实施风险': ['成本', '资源', '人力', '资金', '技术'],
            '社会风险': ['不稳定', '矛盾', '群体', '争议', '舆情']
        }
        
        self.measure_types = {
            '强制性措施': ['应当', '必须', '要求', '禁止', '不得'],
            '激励性措施': ['鼓励', '支持', '奖励', '补贴', '税收优惠'],
            '禁止性措施': ['禁止', '严禁', '不得', '不准', '不许'],
            '监管性措施': ['监督', '检查', '考核', '评估', '监测']
        }
    
    def detect(self, text: str, analysis: Dict = None) -> Dict:
        """执行风险检测"""
        risks = {
            'overall_level': '低',
            'risk_items': [],
            'compliance_risks': [],
            'implementation_difficulties': [],
            'conflict_warnings': [],
            'suggestions': []
        }
        
        risk_scores = []
        
        for risk_type, keywords in self.risk_keywords.items():
            count = sum(text.count(kw) for kw in keywords)
            if count > 0:
                risk_scores.append({
                    'type': risk_type,
                    'count': count,
                    'severity': self._calculate_severity(count)
                })
                
                items = self._extract_risk_items(text, keywords, risk_type)
                risks['risk_items'].extend(items)
        
        risks['risk_items'] = risks['risk_items'][:20]
        
        risks['compliance_risks'] = self._detect_compliance_risks(text, analysis)
        
        risks['implementation_difficulties'] = self._detect_implementation_difficulties(text, analysis)
        
        risks['conflict_warnings'] = self._detect_conflicts(text, analysis)
        
        risks['suggestions'] = self._generate_suggestions(risks, analysis)
        
        total_score = sum(r['count'] for r in risk_scores)
        if total_score > 20:
            risks['overall_level'] = '高'
        elif total_score > 10:
            risks['overall_level'] = '中'
        
        return risks
    
    def _calculate_severity(self, count: int) -> str:
        """计算风险严重程度"""
        if count > 10:
            return '高'
        elif count > 5:
            return '中'
        elif count > 2:
            return '低'
        return '轻微'
    
    def _extract_risk_items(self, text: str, keywords: List[str], risk_type: str) -> List[Dict]:
        """提取风险事项"""
        items = []
        
        sentences = re.split(r'[。！？\n]', text)
        
        for sent in sentences:
            sent = sent.strip()
            if len(sent) < 10 or len(sent) > 200:
                continue
            
            matched_kw = [kw for kw in keywords if kw in sent]
            if matched_kw:
                items.append({
                    'type': risk_type,
                    'keyword': matched_kw[0],
                    'description': sent,
                    'severity': self._calculate_severity(sum(text.count(kw) for kw in matched_kw))
                })
        
        return items
    
    def _detect_compliance_risks(self, text: str, analysis: Dict = None) -> List[Dict]:
        """检测合规风险"""
        risks = []
        
        mandatory_count = 0
        for kw in ['应当', '必须', '要求']:
            mandatory_count += text.count(kw)
        
        if mandatory_count > 30:
            risks.append({
                'title': '强制性条款较多',
                'description': f'文件包含 {mandatory_count} 处强制性条款，需确保执行能力',
                'level': '中'
            })
        
        penalty_patterns = ['处罚', '罚款', '没收', '吊销', '责令']
        if any(p in text for p in penalty_patterns):
            risks.append({
                'title': '涉及行政处罚',
                'description': '文件包含行政处罚条款，需明确执法主体和程序',
                'level': '高'
            })
        
        deadline_patterns = ['截止', '截止日期', '期限', '届时']
        if any(p in text for p in deadline_patterns):
            risks.append({
                'title': '涉及时限要求',
                'description': '需关注时间节点，确保按时完成',
                'level': '低'
            })
        
        return risks[:5]
    
    def _detect_implementation_difficulties(self, text: str, analysis: Dict = None) -> List[Dict]:
        """检测实施难点"""
        difficulties = []
        
        multi_dept_patterns = ['协调', '配合', '联动', '协作']
        if any(p in text for p in multi_dept_patterns):
            difficulties.append({
                'title': '多部门协调',
                'description': '政策执行需要多部门协调配合，存在协调成本',
                'mitigation': '建议建立联席机制'
            })
        
        resource_patterns = ['资金', '财政', '预算', '投入']
        if any(p in text for p in resource_patterns):
            difficulties.append({
                'title': '资金保障需求',
                'description': '政策实施需要财政资金支持',
                'mitigation': '需提前做好预算安排'
            })
        
        tech_patterns = ['技术', '专业', '人才', '能力']
        if any(p in text for p in tech_patterns):
            difficulties.append({
                'title': '技术能力要求',
                'description': '执行可能需要专业技术支持',
                'mitigation': '建议开展培训或引入第三方服务'
            })
        
        return difficulties[:5]
    
    def _detect_conflicts(self, text: str, analysis: Dict = None) -> List[Dict]:
        """检测政策冲突"""
        warnings = []
        
        related = analysis.get('related_policies', []) if analysis else []
        if len(related) > 10:
            warnings.append({
                'title': '关联政策较多',
                'description': f'涉及 {len(related)} 项关联政策，需注意协调一致',
                'action': '建议梳理政策体系'
            })
        
        contradiction_words = ['但是', '然而', '可是', '尽管', '虽然']
        for word in contradiction_words:
            if text.count(word) > 5:
                warnings.append({
                    'title': '转折表述较多',
                    'description': f'"{word}"出现 {text.count(word)} 次，可能存在政策调整或例外情况',
                    'action': '需仔细区分政策边界'
                })
        
        return warnings[:5]
    
    def _generate_suggestions(self, risks: Dict, analysis: Dict = None) -> List[Dict]:
        """生成建议"""
        suggestions = []
        
        if risks['overall_level'] in ['高', '中']:
            suggestions.append({
                'type': '风险防控',
                'content': '建议建立风险预警和应对机制，定期评估政策执行效果'
            })
        
        high_risk_types = [r['type'] for r in risks.get('risk_items', []) if r.get('severity') == '高']
        if '合规风险' in high_risk_types:
            suggestions.append({
                'type': '合规建议',
                'content': '建议开展合规性审查，确保政策执行依法依规'
            })
        
        if risks.get('implementation_difficulties'):
            suggestions.append({
                'type': '实施建议',
                'content': '建议制定实施细则，明确责任分工和时间节点'
            })
        
        if analysis and analysis.get('domains'):
            primary_domain = analysis['domains'][0].get('name', '')
            suggestions.append({
                'type': '专业建议',
                'content': f'重点关注{primary_domain}领域相关配套政策的衔接'
            })
        
        return suggestions[:5]
