#文本分析模块
import re
from typing import List, Dict
import jieba

class TextAnalyzer:
   
    def __init__(self):
        # 动作词库
        self.action_verbs = [
            '需要', '应该', '务必', '记得', '别忘了',
            '负责', '安排', '准备', '完成', '处理',
            '跟进', '协调', '解决', '优化', '修复',
            '更新', '修改', '调整', '测试', '部署'
        ]
        
        # 决策词库
        self.decision_words = [
            '决定', '同意', '通过', '批准', '确定',
            '就这么定', '可以', '没问题', '行'
        ]
        
        # 停用词
        self.stopwords = set(['的', '了', '在', '是', '和', '与', '这', '那'])
    
    def analyze(self, text: str) -> Dict:
        
       # 综合分析文本
       
        return {
            'action_items': self.extract_action_items(text),
            'decisions': self.extract_decisions(text),
            'key_points': self.extract_key_points(text),
            'keywords': self.extract_keywords(text),
            'speakers': self.extract_speakers(text),
            'summary': self.generate_summary(text)
        }
    
    def extract_speakers(self, text: str) -> List[str]:
        #提取说话人角色
        speakers = set()
        pattern = r'([^：:]{1,10})[：:]'
        matches = re.findall(pattern, text)
        
        for match in matches:
            name = match.strip()
            if name and len(name) <= 5 and not name.isdigit():
                speakers.add(name)
        
        return list(speakers)
    
    def extract_action_items(self, text: str) -> List[Dict]:
        """提取待办事项 - 优化版"""
        actions = []
        
        # 按行分割
        lines = text.split('\n')
        
        # 更精准的动作词（只提取明确的执行动作）
        action_verbs = [
            '负责', '安排', '准备', '完成', '处理', '跟进', '协调',
            '解决', '优化', '修复', '更新', '修改', '调整', '测试', '部署',
            '写', '做', '改', '发', '提交', '创建', '设计', '开发'
        ]
        
        # 需要过滤的词语（不是真正的待办）
        skip_words = ['我们', '大家', '咱们', '一起', '讨论', '商量', '决定']
        
        for line in lines:
            # 跳过过短的行
            if len(line) < 10:
                continue
            
            # 提取纯文本内容（去掉说话人前缀）
            content = re.sub(r'^[^：:]*[：:]', '', line).strip()
            
            # 跳过包含过滤词的行
            if any(skip in content for skip in skip_words):
                continue
            
            # 检查是否包含动作词
            matched_verb = None
            for verb in action_verbs:
                if verb in content:
                    matched_verb = verb
                    break
            
            if not matched_verb:
                continue
            
            # 限制任务长度（真正的任务通常较短）
            if len(content) > 80:
                # 尝试按标点分割
                sentences = re.split(r'[，,。！？]', content)
                for sent in sentences:
                    if len(sent) > 5 and len(sent) < 60:
                        if any(v in sent for v in action_verbs):
                            content = sent.strip()
                            break
                else:
                    continue
            
            # 提取负责人
            assignee = self._extract_assignee(content)
            
            # 评估优先级
            priority = self._estimate_priority(content)
            
            actions.append({
                'task': content[:60],
                'assignee': assignee,
                'priority': priority,
                'status': '待处理'
            })
        
        # 去重（按任务内容）
        seen = set()
        unique_actions = []
        for action in actions:
            key = action['task'][:30]
            if key not in seen:
                seen.add(key)
                unique_actions.append(action)
        
        return unique_actions[:10]  # 最多10条
    
    def _extract_task(self, line: str) -> str:
        # 去掉说话人前缀
        line = re.sub(r'^[^：:]*[：:]', '', line)
        return line.strip()
    
    def _extract_assignee(self, text: str) -> str:
        """提取负责人"""
        patterns = [
            r'([^，,]+?)负责',
            r'由([^，,]+?)来',
            r'让([^，,]+?)去',
            r'([^，,]+?)处理',
            r'([^，,]+?)跟进',
            r'([^，,]+?)安排',
            r'([^，,]+?)完成'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                assignee = match.group(1).strip()
                # 过滤掉非人名的词
                if len(assignee) <= 4 and assignee not in ['我', '你', '他', '她', '我们', '你们']:
                    return assignee
        
        return ''
    
    def _estimate_priority(self, text: str) -> str:
        """优先级评估"""
        high_keywords = ['紧急', '立即', '马上', '尽快', '必须', '务必', '今晚', '明天']
        medium_keywords = ['需要', '应该', '最好', '安排', '准备']
        
        for kw in high_keywords:
            if kw in text:
                return '高'
        
        for kw in medium_keywords:
            if kw in text:
                return '中'
        
        return '低'
    
    def extract_decisions(self, text: str) -> List[str]:
        #评估决策
        decisions = []
        lines = text.split('\n')
        
        for line in lines:
            for word in self.decision_words:
                if word in line:
                    # 去掉说话人前缀
                    clean_line = re.sub(r'^[^：:]*[：:]', '', line)
                    decisions.append(clean_line.strip())
                    break
        
        return decisions
    
    def extract_key_points(self, text: str) -> List[Dict]:
        #提取讨论关键点
        points = []
        lines = text.split('\n')
        
        for line in lines:
            if '：' in line or ':' in line:
                # 这是某人说的话
                if len(line) > 20:  # 只取较长的发言
                    speaker, content = line.split('：', 1) if '：' in line else line.split(':', 1)
                    points.append({
                        'topic': f"{speaker}的发言",
                        'content': content.strip(),
                        'speaker': speaker.strip()
                    })
        
        return points[:10]  # 最多10条
    
    def extract_keywords(self, text: str, top_k=10) -> List[str]:
        #关键词提取
        # 分词
        words = jieba.cut(text)
        
        # 统计词频
        word_count = {}
        for word in words:
            word = word.strip()
            if len(word) <= 1 or word in self.stopwords:
                continue
            word_count[word] = word_count.get(word, 0) + 1
        
        # 按频率排序
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)
        
        return [word for word, count in sorted_words[:top_k]]
    
    def generate_summary(self, text: str) -> str:
        #摘要生成
        # 取前3条非空发言作为摘要
        lines = [l for l in text.split('\n') if l.strip() and ('：' in l or ':' in l)]
        summary_lines = lines[:3]
        
        summary = '\n'.join(summary_lines)
        return summary if summary else "无摘要"
    
    # ========== 创新功能1：多维度角色分离摘要 ==========
    
    def generate_multi_dimension_summary(self, text: str) -> Dict:
        """
        生成多维度摘要：老板视角、执行者视角、记录员视角
        """
        base_analysis = self.analyze(text)
        
        executive = self._generate_executive_summary(text, base_analysis)
        executor = self._generate_executor_summary(base_analysis)
        recorder = self._generate_recorder_summary(text, base_analysis)
        
        return {
            'executive': executive,
            'executor': executor,
            'recorder': recorder
        }
    
    def _generate_executive_summary(self, text: str, analysis: Dict) -> str:
        """老板视角：决策、风险、成果"""
        parts = []
        
        # 核心决策
        if analysis['decisions']:
            parts.append("[DECISIONS] Core Decisions:")
            for d in analysis['decisions'][:5]:
                parts.append(f"  - {d}")
            parts.append("")
        
        # 风险预警
        risk_keywords = ['风险', '问题', '困难', '延迟', '阻塞', '慢', '紧急']
        risks = []
        for line in text.split('\n'):
            for kw in risk_keywords:
                if kw in line:
                    clean_line = re.sub(r'^[^：:]*[：:]', '', line)
                    if len(clean_line) > 5:
                        risks.append(clean_line.strip())
                        break
        
        if risks:
            parts.append("【风险预警】")
            for r in risks[:3]:
                parts.append(f"  • {r[:60]}")
            parts.append("")
        
        # 关键成果
        achievement_keywords = ['完成', '达成', '上线', '交付', '通过', '准备好']
        achievements = []
        for line in text.split('\n'):
            for kw in achievement_keywords:
                if kw in line:
                    clean_line = re.sub(r'^[^：:]*[：:]', '', line)
                    if len(clean_line) > 5:
                        achievements.append(clean_line.strip())
                        break
        
        if achievements:
            parts.append("【关键成果】")
            for a in achievements[:3]:
                parts.append(f"  • {a[:60]}")
            parts.append("")
        
        # 紧急待办
        high_tasks = [t for t in analysis['action_items'] if t.get('priority') == '高']
        if high_tasks:
            parts.append("【紧急待办】")
            for t in high_tasks:
                assignee = f"（负责人：{t['assignee']}）" if t['assignee'] else ""
                parts.append(f"  • {t['task'][:50]}{assignee}")
            parts.append("")
        
        # 会议总结
        parts.append("【会议总结】")
        parts.append(f"  {analysis['summary'][:100]}")
        
        return '\n'.join(parts)
    
    def _generate_executor_summary(self, analysis: Dict) -> str:
        """执行者视角：待办任务清单"""
        parts = ["【待办任务清单】\n"]
        
        if not analysis['action_items']:
            parts.append("  暂无待办任务")
        else:
            high = [t for t in analysis['action_items'] if t.get('priority') == '高']
            medium = [t for t in analysis['action_items'] if t.get('priority') == '中']
            low = [t for t in analysis['action_items'] if t.get('priority') == '低']
            
            if high:
                parts.append(" 高优先级（紧急处理）")
                for t in high:
                    assignee = f" @{t['assignee']}" if t['assignee'] else ""
                    parts.append(f"  • {t['task'][:60]}{assignee}")
                parts.append("")
            
            if medium:
                parts.append(" 中优先级（按计划执行）")
                for t in medium:
                    assignee = f" @{t['assignee']}" if t['assignee'] else ""
                    parts.append(f"  • {t['task'][:60]}{assignee}")
                parts.append("")
            
            if low:
                parts.append(" 低优先级（可稍后处理）")
                for t in low:
                    assignee = f" @{t['assignee']}" if t['assignee'] else ""
                    parts.append(f"  • {t['task'][:60]}{assignee}")
                parts.append("")
        
        parts.append(f"\n 任务统计：共 {len(analysis['action_items'])} 个任务")
        return '\n'.join(parts)
    
    def _generate_recorder_summary(self, text: str, analysis: Dict) -> str:
        """记录员视角：完整会议记录"""
        parts = [" 【会议记录】\n"]
        
        # 参会人员
        if analysis['speakers']:
            parts.append(f" 参会人员：{', '.join(analysis['speakers'])}\n")
        
        # 关键词
        if analysis['keywords']:
            parts.append(f" 关键词：{'、'.join(analysis['keywords'][:8])}\n")
        
        # 讨论要点
        parts.append(" 【讨论要点】")
        for i, point in enumerate(analysis['key_points'][:5], 1):
            parts.append(f"\n  {i}. {point['topic']}")
            parts.append(f"     {point['content'][:100]}")
        
        # 决策记录
        if analysis['decisions']:
            parts.append("\n 【决策记录】")
            for d in analysis['decisions'][:3]:
                parts.append(f"  • {d[:80]}")
        
        return '\n'.join(parts)
    # 在 TextAnalyzer 类中添加新方法

    def generate_multi_dimension_summary_with_llm(self, text: str) -> Dict:
        """
        使用大模型生成多维度摘要（老板/执行者/记录员视角）
        """
        try:
            from .llm_summary import SparkLLM
            llm = SparkLLM()
            
            # 老板视角提示词
            executive_prompt = f"""
    你是一个专业的会议纪要助手。请从【老板/管理层视角】总结以下会议内容。

    会议内容：
    {text}

    请按以下格式输出（不要有多余解释）：
    ## 核心决策
    （列出本次会议做出的关键决策，每条一行，如果没有则写"无"）

    ## 风险预警
    （列出需要关注的风险点，每条一行，如果没有则写"无"）

    ## 关键成果
    （列出已完成的里程碑或成果，如果没有则写"无"）

    ## 下一步行动
    （列出需要立即跟进的事项，每条一行）

    要求：简洁明了，每条不超过50字，最多各5条。
    """
            
            # 执行者视角提示词
            executor_prompt = f"""
    你是一个专业的会议纪要助手。请从【执行者视角】总结以下会议内容。

    会议内容：
    {text}

    请输出待办任务清单，格式如下（不要有多余解释）：
    ## 待办任务清单
    | 任务 | 负责人 | 优先级 | 截止时间 |
    |------|--------|--------|----------|
    | xxx | xxx | 高/中/低 | xxx |

    要求：
    1. 只提取需要执行的具体任务
    2. 如果原文中没有明确负责人，写"待定"
    3. 如果原文中没有明确时间，写"待定"
    4. 按优先级排序
    """
            
            # 记录员视角提示词
            recorder_prompt = f"""
    你是一个专业的会议纪要助手。请从【记录员视角】整理以下会议内容。

    会议内容：
    {text}

    请按以下格式输出：
    ## 会议基本信息
    - 时间：[当前时间]
    - 参会人员：[从文中提取]

    ## 讨论要点
    （按发言顺序列出关键讨论内容，每条标注发言人）

    ## 形成的决议
    （列出所有达成的共识和决定）

    ## 待办事项
    （列出所有需要跟进的任务）

    要求：完整、准确、条理清晰。
    """
            
            # 调用大模型
            executive = llm.chat([{"role": "user", "content": executive_prompt}], temperature=0.3)
            executor = llm.chat([{"role": "user", "content": executor_prompt}], temperature=0.3)
            recorder = llm.chat([{"role": "user", "content": recorder_prompt}], temperature=0.3)
            
            return {
                'executive': executive,
                'executor': executor,
                'recorder': recorder
            }
            
        except Exception as e:
            print(f"大模型摘要生成失败，降级使用规则方法: {e}")
            # 降级使用原来的规则方法
            return self.generate_multi_dimension_summary(text)