"""
创新功能4：会议效率评分
"""
from typing import List, Dict

class EfficiencyScorer:
    """会议效率评分器"""
    
    def __init__(self):
        self.weights = {
            'decision_rate': 0.35,
            'task_clear_rate': 0.30,
            'speaker_diversity': 0.20,
            'content_density': 0.15
        }
    
    def score(self, transcript: str, analysis: Dict, duration_minutes: float) -> Dict:
        """计算会议效率评分"""
        scores = {}
        
        # 1. 决策率 = 决策数 / 时长(小时) * 20（调整系数）
        decision_count = len(analysis.get('decisions', []))
        hours = max(duration_minutes / 60, 0.5)
        decision_rate = min(decision_count / hours * 15, 100)
        scores['decision_rate'] = round(decision_rate, 1)
        
        # 2. 任务明确率 = 有负责人的任务占比 * 100
        action_items = analysis.get('action_items', [])
        if action_items:
            clear_tasks = sum(1 for t in action_items if t.get('assignee') and len(t.get('assignee', '')) > 0)
            task_clear_rate = (clear_tasks / len(action_items)) * 100
        else:
            task_clear_rate = 50 if decision_count > 0 else 30
        scores['task_clear_rate'] = round(task_clear_rate, 1)
        
        # 3. 发言多样性
        speakers = analysis.get('speakers', [])
        lines = [l for l in transcript.split('\n') if '：' in l or ':' in l]
        speech_count = max(len(lines), 1)
        
        if len(speakers) > 0:
            # 理想情况：每人发言次数相近
            ideal_diversity = min(len(speakers) / speech_count * 100, 100)
            speaker_diversity = min(ideal_diversity * 2, 100)
        else:
            speaker_diversity = 40
        scores['speaker_diversity'] = round(speaker_diversity, 1)
        
        # 4. 内容密度
        words = re.findall(r'[\u4e00-\u9fa5]+', transcript)
        content_density = min(len(words) / max(duration_minutes * 30, 1) * 10, 100)
        scores['content_density'] = round(content_density, 1)
        
        # 5. 综合评分
        overall = sum(
            scores[key] * self.weights[key] 
            for key in self.weights.keys()
        )
        scores['overall'] = round(overall, 1)
        
        # 6. 生成建议
        suggestions = self._generate_suggestions(scores, decision_count, action_items)
        scores['suggestions'] = suggestions
        scores['level'] = self._get_level(overall)
        
        return scores
    
    def _generate_suggestions(self, scores: Dict, decision_count: int, action_items: List) -> List[str]:
        """生成改进建议"""
        suggestions = []
        
        if scores['decision_rate'] < 40:
            suggestions.append("决策效率偏低，建议提前明确会议目标，聚焦关键议题")
        elif scores['decision_rate'] < 60:
            suggestions.append("决策效率一般，可适当加快讨论节奏")
        
        if scores['task_clear_rate'] < 50:
            suggestions.append("任务明确度不足，建议为每个待办指定明确的负责人")
        
        if scores['speaker_diversity'] < 30:
            suggestions.append("发言分布不均，建议鼓励更多参会人员发表意见")
        
        if decision_count == 0:
            suggestions.append("本次会议未形成明确决策，建议会前准备更充分的方案")
        
        if not action_items:
            suggestions.append("未生成待办任务，建议会后明确下一步行动")
        
        if not suggestions:
            suggestions.append("会议效率良好，继续保持！")
        
        return suggestions
    
    def _get_level(self, score: float) -> str:
        if score >= 80:
            return "优秀"
        elif score >= 60:
            return "良好"
        elif score >= 40:
            return "一般"
        else:
            return "待改进"


# 添加 re 导入
import re