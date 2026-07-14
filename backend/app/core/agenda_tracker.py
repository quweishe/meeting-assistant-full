"""
创新功能2：实时议题偏离检测
"""
import re
from typing import List, Dict
from collections import Counter

class AgendaTracker:
    """议题偏离检测器"""
    
    def __init__(self):
        self.agenda = []
        self.keyword_cache = {}
    
    def set_agenda(self, agenda_items: List[str]):
        """设置会议议程"""
        self.agenda = agenda_items
        self.keyword_cache = {}
        for item in agenda_items:
            self.keyword_cache[item] = self._extract_keywords(item)
    
    def check_deviation(self, transcript_segments: List[Dict]) -> List[Dict]:
        """检测讨论是否偏离议程"""
        deviations = []
        
        # 如果没有设置议程，返回空
        if not self.agenda:
            return []
        
        for segment in transcript_segments:
            text = segment.get('text', '')
            start_time = segment.get('start', 0)
            
            if not text or len(text) < 10:
                continue
            
            # 提取当前句子的关键词
            current_keywords = self._extract_keywords(text)
            
            best_match = None
            best_score = 0
            
            for agenda_item, agenda_keywords in self.keyword_cache.items():
                score = self._calculate_keyword_overlap(current_keywords, agenda_keywords)
                if score > best_score:
                    best_score = score
                    best_match = agenda_item
            
            # 相似度低于阈值，判定为偏离
            if best_score < 0.2 and best_match:
                deviations.append({
                    'timestamp': start_time,
                    'expected_topic': best_match,
                    'actual_content': text[:80],
                    'deviation_score': round(1 - best_score, 2),
                    'severity': '高' if best_score < 0.1 else '中'
                })
        
        return deviations
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 去除说话人前缀
        clean_text = re.sub(r'^[^：:]*[：:]', '', text)
        
        # 提取中文词汇
        words = re.findall(r'[\u4e00-\u9fa5]{2,}', clean_text)
        
        # 停用词
        stopwords = {'的', '了', '是', '在', '和', '与', '有', '我', '他', '她', 
                     '它', '这', '那', '也', '就', '都', '说', '到', '去', '我们', 
                     '你们', '他们', '这个', '那个', '可以', '已经', '还是', '或者'}
        
        # 过滤
        words = [w for w in words if w not in stopwords and len(w) >= 2]
        
        # 取前5个
        return list(set(words))[:5]
    
    def _calculate_keyword_overlap(self, keywords1: List[str], keywords2: List[str]) -> float:
        """计算关键词重叠度"""
        if not keywords1 or not keywords2:
            return 0.0
        
        set1 = set(keywords1)
        set2 = set(keywords2)
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def generate_deviation_report(self, deviations: List[Dict]) -> str:
        """生成偏离报告"""
        if not deviations:
            return "[OK] No agenda deviation detected in meeting discussion"
        
        report = ["[WARN] Agenda Deviation Detection Report\n"]
        report.append(f"Found {len(deviations)} deviations:\n")
        
        for i, d in enumerate(deviations[:5], 1):
            report.append(f"{i}. Time {d['timestamp']:.0f}s:")
            report.append(f"   Expected topic: {d['expected_topic']}")
            report.append(f"   Actual content: {d['actual_content']}...")
            report.append(f"   Severity: {d['severity']}\n")
        
        if len(deviations) > 5:
            report.append(f"... 还有 {len(deviations)-5} 处偏离未显示")
        
        return '\n'.join(report)