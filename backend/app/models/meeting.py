"""
会议数据模型
"""
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict
from datetime import datetime
import json

@dataclass
class ActionItem:
    """待办任务"""
    task: str
    assignee: str = ""
    priority: str = "中"
    status: str = "待处理"
    deadline: str = ""


@dataclass
class Decision:
    """决议事项"""
    content: str
    consensus: bool = True


@dataclass
class MeetingPoint:
    """讨论点"""
    topic: str
    content: str
    speaker: str = ""



@dataclass
class MultiDimensionSummary:
    """多维度摘要"""
    executive: str = ""      # 老板视角：决策、风险、成果
    executor: str = ""       # 执行者视角：待办任务清单
    recorder: str = ""       # 记录员视角：完整会议记录



@dataclass
class DeviationRecord:
    """议题偏离记录"""
    timestamp: float = 0
    expected_topic: str = ""
    actual_content: str = ""
    deviation_score: float = 0.0
    severity: str = "中"



@dataclass
class KnowledgeNode:
    """知识图谱节点"""
    id: str = ""
    type: str = ""   # person, project, task, decision
    name: str = ""
    properties: Dict = None
    
    def __post_init__(self):
        if self.properties is None:
            self.properties = {}


@dataclass
class KnowledgeRelation:
    """知识图谱关系"""
    source: str = ""
    target: str = ""
    relation: str = ""   # 负责, 涉及, 产生, 依赖
    confidence: float = 0.0


@dataclass
class KnowledgeGraphData:
    """知识图谱数据"""
    nodes: List[KnowledgeNode] = None
    relations: List[KnowledgeRelation] = None
    stats: Dict = None
    
    def __post_init__(self):
        if self.nodes is None:
            self.nodes = []
        if self.relations is None:
            self.relations = []
        if self.stats is None:
            self.stats = {'total_nodes': 0, 'total_relations': 0}


# ========== 创新功能4：效率评分 ==========
@dataclass
class EfficiencyScore:
    """会议效率评分"""
    overall: float = 0.0          # 综合评分 0-100
    level: str = "待改进"          # 优秀/良好/一般/待改进
    decision_rate: float = 0.0    # 决策率
    task_clear_rate: float = 0.0  # 任务明确率
    speaker_diversity: float = 0.0 # 发言多样性
    content_density: float = 0.0   # 内容密度
    suggestions: List[str] = None  # 改进建议
    
    def __post_init__(self):
        if self.suggestions is None:
            self.suggestions = []


# ========== 主数据模型 ==========
@dataclass
class MeetingMinutes:
    """会议纪要"""
    # 基本信息
    title: str = ""
    date: str = ""
    duration: float = 0
    attendees: List[str] = None
    
    # 会议内容
    summary: str = ""
    transcript: str = ""
    key_points: List[MeetingPoint] = None
    decisions: List[Decision] = None
    action_items: List[ActionItem] = None
    
    # 分析结果
    keywords: List[str] = None
    sentiment: Dict = None
    
    # ========== 创新功能字段 ==========
    multi_dimension_summary: MultiDimensionSummary = None      # 创新1
    deviation_records: List[DeviationRecord] = None            # 创新2
    deviation_report: str = ""                                 # 创新2报告
    knowledge_graph: KnowledgeGraphData = None                 # 创新3
    efficiency_score: EfficiencyScore = None                   # 创新4
    
    def __post_init__(self):
        if self.attendees is None:
            self.attendees = []
        if self.key_points is None:
            self.key_points = []
        if self.decisions is None:
            self.decisions = []
        if self.action_items is None:
            self.action_items = []
        if self.keywords is None:
            self.keywords = []
        if self.sentiment is None:
            self.sentiment = {'positive': 0.3, 'neutral': 0.5, 'negative': 0.2}
        
        # 初始化创新功能字段
        if self.multi_dimension_summary is None:
            self.multi_dimension_summary = MultiDimensionSummary()
        if self.deviation_records is None:
            self.deviation_records = []
        if self.knowledge_graph is None:
            self.knowledge_graph = KnowledgeGraphData()
        if self.efficiency_score is None:
            self.efficiency_score = EfficiencyScore()
    
    def to_dict(self):
        """转换为字典"""
        result = {
            'title': self.title,
            'date': self.date or datetime.now().strftime('%Y-%m-%d %H:%M'),
            'duration': self.duration,
            'attendees': self.attendees,
            'summary': self.summary,
            'transcript': self.transcript[:500] + '...' if len(self.transcript) > 500 else self.transcript,
            'keywords': self.keywords,
            'sentiment': self.sentiment
        }
        
        # 处理列表对象
        result['key_points'] = [
            {'topic': p.topic, 'content': p.content, 'speaker': p.speaker}
            for p in self.key_points
        ]
        
        result['decisions'] = [
            {'content': d.content, 'consensus': d.consensus}
            for d in self.decisions
        ]
        
        result['action_items'] = [
            {
                'task': a.task,
                'assignee': a.assignee,
                'priority': a.priority,
                'status': a.status,
                'deadline': a.deadline
            }
            for a in self.action_items
        ]
            
        # 1. 多维度摘要
        result['multi_dimension_summary'] = {
            'executive': self.multi_dimension_summary.executive,
            'executor': self.multi_dimension_summary.executor,
            'recorder': self.multi_dimension_summary.recorder
        }
        
        # 2. 议题偏离报告
        result['deviation_report'] = self.deviation_report
        result['deviation_records'] = [
            {
                'timestamp': d.timestamp,
                'expected_topic': d.expected_topic,
                'actual_content': d.actual_content,
                'deviation_score': d.deviation_score,
                'severity': d.severity
            }
            for d in self.deviation_records
        ]
        
        # 3. 知识图谱
        result['knowledge_graph'] = {
            'nodes': [
                {'id': n.id, 'type': n.type, 'name': n.name, 'properties': n.properties}
                for n in self.knowledge_graph.nodes
            ],
            'relations': [
                {'source': r.source, 'target': r.target, 'relation': r.relation, 'confidence': r.confidence}
                for r in self.knowledge_graph.relations
            ],
            'stats': self.knowledge_graph.stats
        }
        
        # 4. 效率评分
        result['efficiency_score'] = {
            'overall': self.efficiency_score.overall,
            'level': self.efficiency_score.level,
            'decision_rate': self.efficiency_score.decision_rate,
            'task_clear_rate': self.efficiency_score.task_clear_rate,
            'speaker_diversity': self.efficiency_score.speaker_diversity,
            'content_density': self.efficiency_score.content_density,
            'suggestions': self.efficiency_score.suggestions
        }
        
        return result