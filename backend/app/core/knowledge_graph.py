"""
创新功能3：会议知识图谱构建
"""
from typing import List, Dict
import re
from collections import defaultdict

class KnowledgeGraph:
    """会议知识图谱"""
    
    def __init__(self):
        self.nodes = []
        self.relations = []
    
    def build(self, transcript: str, action_items: List[Dict], decisions: List[str]) -> Dict:
        """构建知识图谱"""
        self.nodes = []
        self.relations = []
        
        # 用于去重
        node_names = set()
        relation_keys = set()
        
        # 1. 提取说话人（人物节点）
        persons = self._extract_persons(transcript)
        for person in persons:
            if person and person not in node_names:
                node_names.add(person)
                self.nodes.append({
                    'id': f"person_{person}",
                    'type': 'person',
                    'name': person,
                    'properties': {}
                })
        
        # 2. 提取项目/任务节点
        projects = self._extract_projects(transcript)
        for project in projects:
            if project and project not in node_names:
                node_names.add(project)
                self.nodes.append({
                    'id': f"project_{project}",
                    'type': 'project',
                    'name': project,
                    'properties': {}
                })
        
        # 3. 从待办任务添加节点和关系
        for item in action_items:
            task_name = item.get('task', '')[:30]
            assignee = item.get('assignee', '')
            priority = item.get('priority', '中')
            
            if task_name and task_name not in node_names:
                node_names.add(task_name)
                self.nodes.append({
                    'id': f"task_{task_name}",
                    'type': 'task',
                    'name': task_name,
                    'properties': {'priority': priority}
                })
            
            if assignee and task_name:
                relation_key = f"{assignee}_负责_{task_name}"
                if relation_key not in relation_keys:
                    relation_keys.add(relation_key)
                    self.relations.append({
                        'source': assignee,
                        'target': task_name,
                        'relation': '负责',
                        'confidence': 0.9
                    })
        
        # 4. 从决策添加节点
        for decision in decisions:
            if len(decision) > 5:
                decision_name = decision[:20]
                if decision_name not in node_names:
                    node_names.add(decision_name)
                    self.nodes.append({
                        'id': f"decision_{decision_name}",
                        'type': 'decision',
                        'name': decision_name,
                        'properties': {'content': decision}
                    })
        
        return self.to_dict()
    
    def _extract_persons(self, text: str) -> List[str]:
        """提取说话人"""
        persons = set()
        # 匹配 "张三：" 或 "李四：" 格式
        pattern = r'([^：:\n]{1,4})[：:]'
        matches = re.findall(pattern, text)
        
        for match in matches:
            name = match.strip()
            # 过滤无效名称
            if name and len(name) >= 2 and len(name) <= 4:
                if not name.isdigit() and name not in ['哈哈', '呵呵', '好的', '是的', '那个']:
                    persons.add(name)
        
        return list(persons)
    
    def _extract_projects(self, text: str) -> List[str]:
        """提取项目名"""
        projects = set()
        patterns = [
            r'([^，,。！？\n]{2,10})项目',
            r'([^，,。！？\n]{2,10})计划',
            r'([^，,。！？\n]{2,10})任务',
            r'([^，,。！？\n]{2,10})方案',
            r'([^，,。！？\n]{2,10})迁移'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if match and len(match) >= 2:
                    projects.add(match.strip())
        
        return list(projects)[:5]
    
    def to_dict(self) -> Dict:
        """导出为字典"""
        return {
            'nodes': self.nodes,
            'relations': self.relations,
            'stats': {
                'total_nodes': len(self.nodes),
                'total_relations': len(self.relations)
            }
        }
    
    def to_mermaid(self) -> str:
        """生成Mermaid图表代码"""
        if not self.nodes:
            return "```mermaid\ngraph TD\n    暂无数据\n```"
        
        lines = ["```mermaid", "graph TD"]
        
        # 添加节点（限制数量）
        for node in self.nodes[:15]:
            node_id = node['id'].replace('-', '_').replace(' ', '_')
            lines.append(f'    {node_id}["{node["name"]}"]')
        
        # 添加关系
        for rel in self.relations[:15]:
            source = rel['source'].replace(' ', '_')
            target = rel['target'].replace(' ', '_')
            lines.append(f'    {source} -->|{rel["relation"]}| {target}')
        
        lines.append("```")
        return '\n'.join(lines)