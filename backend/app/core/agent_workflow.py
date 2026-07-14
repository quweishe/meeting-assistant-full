"""
Agent 工作流引擎 - 后端实现
"""
import asyncio
import time
import os
import json
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import traceback


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class TaskResult:
    """任务执行结果"""
    task_name: str
    status: TaskStatus
    result: Any = None
    error: str = None
    duration: float = 0
    details: Dict = field(default_factory=dict)


@dataclass
class WorkflowContext:
    """工作流上下文"""
    audio_path: str = ""
    converted_audio_path: str = ""
    transcript: str = ""
    segments: List[Dict] = field(default_factory=list)
    speakers: List[str] = field(default_factory=list)
    analysis: Dict = field(default_factory=dict)
    action_items: List[Dict] = field(default_factory=list)
    decisions: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    multi_summary: Dict = field(default_factory=dict)
    knowledge_graph: Dict = field(default_factory=dict)
    efficiency_score: Dict = field(default_factory=dict)
    deviation_report: str = ""
    audit_result: Dict = field(default_factory=dict)
    chat_context: Dict = field(default_factory=dict)
    metadata: Dict = field(default_factory=dict)


class AgentWorkflow:
    """Agent 工作流引擎"""
    
    def __init__(self, verbose: bool = True):
        self.tasks = []
        self.results = []
        self.context = WorkflowContext()
        self.verbose = verbose
        self.skipped_tasks = set()
    
    def log(self, message: str, level: str = "INFO"):
        """日志输出"""
        if self.verbose:
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            print(f"[{timestamp}] [{level}] {message}")
    
    async def run(self, audio_path: str, options: Dict = None, task_id: str = None) -> Dict:
        """
        执行完整工作流
        
        Args:
            audio_path: 音频文件路径
            options: 可选配置
            task_id: 任务ID（用于状态持久化）
        """
        options = options or {}
        self.context = WorkflowContext(audio_path=audio_path)
        self.results = []
        self.skipped_tasks = set(options.get("skipped_tasks", []))
        
        # 初始化任务管理器
        from .task_manager import TaskManager
        task_manager = TaskManager()
        
        start_time = time.time()
        
        self.log("[START] Agent workflow started")
        
        # 更新任务状态
        if task_id:
            task_manager.update_task(task_id, status="processing", progress=0)
        
        # 定义任务列表
        tasks = [
            ("音频预处理", self._task_preprocess),
            ("语音转写", self._task_speech_to_text),
            ("声纹识别", self._task_voiceprint),
            ("文本分析", self._task_text_analysis),
            ("多维度摘要", self._task_multi_summary),
            ("议题偏离检测", self._task_deviation_detection),
            ("知识图谱构建", self._task_knowledge_graph),
            ("效率评分", self._task_efficiency_score),
            ("安全审计", self._task_security_audit),
            ("AI问答准备", self._task_chat_prepare),
        ]
        
        total_tasks = len(tasks)
        completed = 0
        
        for task_name, task_func in tasks:
            # 更新当前步骤
            if task_id:
                task_manager.update_step(task_id, task_name, "running")
            
            if task_name in self.skipped_tasks:
                self._add_result(task_name, TaskStatus.SKIPPED, result="User skipped")
                self.log(f"[SKIP] {task_name}")
                
                if task_id:
                    task_manager.update_step(task_id, task_name, "skipped")
                    task_manager.update_task(task_id, progress=int((completed + 1) / total_tasks * 100))
                completed += 1
                continue
            
            self.log(f"[EXEC] Executing: {task_name}")
            task_start = time.time()
            
            try:
                result = await task_func()
                duration = time.time() - task_start
                
                if result.get("success"):
                    self._add_result(task_name, TaskStatus.SUCCESS, 
                                result=result.get("message", "Success"),
                                details=result.get("details", {}),
                                duration=duration)
                    self.log(f"[OK] {task_name} completed ({duration:.2f}s)")
                    
                    if task_id:
                        task_manager.update_step(task_id, task_name, "success", result.get("details"))
                else:
                    error_msg = result.get("error", "未知错误")
                    self._add_result(task_name, TaskStatus.FAILED, 
                                error=error_msg,
                                duration=duration)
                    self.log(f"[FAIL] {task_name} failed: {error_msg}", "ERROR")
                    
                    if task_id:
                        task_manager.update_step(task_id, task_name, "failed", {"error": error_msg})
                    
            except Exception as e:
                duration = time.time() - task_start
                error_msg = str(e)
                self._add_result(task_name, TaskStatus.FAILED, 
                            error=error_msg,
                            duration=duration)
                self.log(f"[ERROR] {task_name} exception: {error_msg}", "ERROR")
                
                if task_id:
                    task_manager.update_step(task_id, task_name, "failed", {"error": error_msg})
            
            completed += 1
            if task_id:
                task_manager.update_task(task_id, progress=int(completed / total_tasks * 100))
        
        total_duration = time.time() - start_time
        
        # 构建最终结果
        final_result = self._build_response(total_duration)
        
        # 保存结果
        if task_id:
            task_manager.update_task(
                task_id, 
                status="completed", 
                progress=100,
                result=final_result.get("data")
            )
        
        return final_result
    
    async def _task_preprocess(self) -> Dict:
        """任务1: 音频预处理"""
        try:
            from .audio_processor import AudioProcessor
            processor = AudioProcessor()
            converted_path = processor.convert_for_xunfei(self.context.audio_path)
            
            self.context.converted_audio_path = converted_path
            
            # 获取音频信息
            audio_info = processor.get_audio_info(converted_path)
            
            return {
                "success": True,
                "message": "音频预处理完成",
                "details": {
                    "original_path": self.context.audio_path,
                    "converted_path": converted_path,
                    "duration": audio_info.get("duration", 0),
                    "sample_rate": audio_info.get("frame_rate", 16000)
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_speech_to_text(self) -> Dict:
        """任务2: 语音转写"""
        try:
            from .speech_to_text import SpeechRecognizer
            recognizer = SpeechRecognizer()
            result = recognizer.transcribe(self.context.converted_audio_path)
            
            self.context.transcript = result.get('text', '')
            self.context.segments = result.get('segments', [])
            self.context.speakers = result.get('speakers', [])
            
            return {
                "success": True,
                "message": f"语音转写完成，共 {len(self.context.transcript)} 字符",
                "details": {
                    "length": len(self.context.transcript),
                    "segments": len(self.context.segments),
                    "speakers": self.context.speakers
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_voiceprint(self) -> Dict:
        """任务3: 声纹识别"""
        try:
            from .xunfei_voiceprint import XunfeiVoiceprint
            vpr = XunfeiVoiceprint()
            
            # 检查是否需要注册说话人
            existing_speakers = vpr.get_speaker_list()
            if not existing_speakers:
                print("⚠️ 声纹库为空，跳过识别")
                return {
                    "success": True,
                    "message": "声纹库为空，请先注册说话人",
                    "details": {"identified_speakers": []}
                }
            
            # 进行识别
            candidates = vpr.identify(self.context.converted_audio_path, top_k=3)
            
            identified_speakers = [name for name, score in candidates if score > 0.5]
            
            return {
                "success": True,
                "message": f"声纹识别完成，识别到 {len(identified_speakers)} 位说话人",
                "details": {
                    "identified_speakers": identified_speakers,
                    "candidates": candidates
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_text_analysis(self) -> Dict:
        """任务4: 文本分析"""
        try:
            from .text_analyzer import TextAnalyzer
            analyzer = TextAnalyzer()
            analysis = analyzer.analyze(self.context.transcript)
            
            self.context.analysis = analysis
            self.context.action_items = analysis.get('action_items', [])
            self.context.decisions = analysis.get('decisions', [])
            self.context.keywords = analysis.get('keywords', [])
            
            # 如果没有识别到说话人，使用分析结果
            if not self.context.speakers and analysis.get('speakers'):
                self.context.speakers = analysis['speakers']
            
            return {
                "success": True,
                "message": f"文本分析完成，提取 {len(self.context.action_items)} 个待办、{len(self.context.decisions)} 个决策",
                "details": {
                    "action_count": len(self.context.action_items),
                    "decision_count": len(self.context.decisions),
                    "keyword_count": len(self.context.keywords)
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_multi_summary(self) -> Dict:
        """任务5: 多维度摘要（优先使用大模型）"""
        try:
            from .text_analyzer import TextAnalyzer
            analyzer = TextAnalyzer()
            
            # 优先使用大模型生成摘要
            try:
                self.context.multi_summary = analyzer.generate_multi_dimension_summary_with_llm(self.context.transcript)
                print("[OK] Using LLM to generate multi-dimension summary in workflow")
            except Exception as e:
                print(f"LLM summary failed, falling back to rule-based method: {e}")
                self.context.multi_summary = analyzer.generate_multi_dimension_summary(self.context.transcript)
            
            return {
                "success": True,
                "message": "多维度摘要生成完成",
                "details": {
                    "executive_len": len(self.context.multi_summary.get('executive', '')),
                    "executor_len": len(self.context.multi_summary.get('executor', '')),
                    "recorder_len": len(self.context.multi_summary.get('recorder', ''))
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_deviation_detection(self) -> Dict:
        """任务6: 议题偏离检测"""
        try:
            from .agenda_tracker import AgendaTracker
            tracker = AgendaTracker()
            tracker.set_agenda(["项目进度", "技术方案", "问题讨论", "下一步计划"])
            
            segments = [{'text': line, 'start': i*10} for i, line in enumerate(self.context.transcript.split('\n')) if line.strip()]
            deviations = tracker.check_deviation(segments)
            self.context.deviation_report = tracker.generate_deviation_report(deviations)
            
            return {
                "success": True,
                "message": f"议题偏离检测完成，发现 {len(deviations)} 处偏离",
                "details": {
                    "deviation_count": len(deviations),
                    "deviations": deviations[:5]  # 只返回前5条
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_knowledge_graph(self) -> Dict:
        """任务7: 知识图谱构建"""
        try:
            from .knowledge_graph import KnowledgeGraph
            kg = KnowledgeGraph()
            self.context.knowledge_graph = kg.build(
                self.context.transcript,
                self.context.action_items,
                self.context.decisions
            )
            
            node_count = self.context.knowledge_graph.get('stats', {}).get('total_nodes', 0)
            relation_count = self.context.knowledge_graph.get('stats', {}).get('total_relations', 0)
            
            return {
                "success": True,
                "message": f"知识图谱构建完成，{node_count} 个节点，{relation_count} 条关系",
                "details": {
                    "nodes": node_count,
                    "relations": relation_count
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_efficiency_score(self) -> Dict:
        """任务8: 效率评分"""
        try:
            from .efficiency_scorer import EfficiencyScorer
            scorer = EfficiencyScorer()
            duration_minutes = 30  # 可从音频信息获取
            self.context.efficiency_score = scorer.score(
                self.context.transcript,
                self.context.analysis,
                duration_minutes
            )
            
            return {
                "success": True,
                "message": f"效率评分完成，综合得分: {self.context.efficiency_score.get('overall', 0)} 分",
                "details": self.context.efficiency_score
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_security_audit(self) -> Dict:
        """任务9: 安全审计"""
        try:
            # 敏感词库
            sensitive_words = [
                {"word": "机密", "level": "high"},
                {"word": "泄露", "level": "high"},
                {"word": "投诉", "level": "medium"},
                {"word": "违规", "level": "high"},
                {"word": "保密", "level": "medium"},
                {"word": "内幕", "level": "high"},
            ]
            
            violations = []
            for sw in sensitive_words:
                if sw["word"] in self.context.transcript:
                    violations.append(sw)
            
            # 风险评估
            if any(v["level"] == "high" for v in violations):
                risk_level = "high"
            elif any(v["level"] == "medium" for v in violations):
                risk_level = "medium"
            else:
                risk_level = "low"
            
            self.context.audit_result = {
                "is_compliant": len(violations) == 0,
                "risk_level": risk_level,
                "violations": violations,
                "suggestion": self._generate_audit_suggestion(risk_level, violations)
            }
            
            return {
                "success": True,
                "message": f"安全审计完成，{'合规' if self.context.audit_result['is_compliant'] else f'发现 {len(violations)} 处敏感词'}",
                "details": self.context.audit_result
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_chat_prepare(self) -> Dict:
        """任务10: AI问答准备"""
        try:
            self.context.chat_context = {
                "transcript": self.context.transcript[:3000],  # 取前3000字符作为上下文
                "summary": self.context.multi_summary.get("executive", ""),
                "action_items": self.context.action_items[:10],
                "decisions": self.context.decisions[:10],
                "keywords": self.context.keywords[:20]
            }
            
            return {
                "success": True,
                "message": "AI问答上下文已就绪",
                "details": {
                    "context_length": len(self.context.chat_context.get("transcript", ""))
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_translate(self, target_lang: str = "en") -> Dict:
        """任务11: 多语种翻译（可选）"""
        try:
            # 简化实现，实际应调用翻译API
            translated = f"[Translated to {target_lang}] {self.context.multi_summary.get('executive', '')[:200]}..."
            
            return {
                "success": True,
                "message": f"翻译完成（{target_lang}）",
                "details": {
                    "target_lang": target_lang,
                    "translated_length": len(translated)
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_export(self, format_type: str = "markdown") -> Dict:
        """任务12: 导出纪要（可选）"""
        try:
            filename = f"minutes_{int(time.time())}.{format_type}"
            filepath = os.path.join("data", "exports", filename)
            
            # 确保目录存在
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            # 生成内容
            content = self._generate_export_content(format_type)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                "success": True,
                "message": f"导出成功: {filename}",
                "details": {
                    "filename": filename,
                    "format": format_type,
                    "path": filepath
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _task_sync(self, tool: str = "feishu") -> Dict:
        """任务13: 同步协作（可选）"""
        try:
            # 简化实现，实际应调用各平台API
            tool_names = {
                "feishu": "飞书",
                "dingtalk": "钉钉",
                "wework": "企业微信"
            }
            
            return {
                "success": True,
                "message": f"已同步到{tool_names.get(tool, tool)}",
                "details": {
                    "tool": tool,
                    "timestamp": time.time()
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _add_result(self, task_name: str, status: TaskStatus, 
                    result: Any = None, error: str = None, 
                    duration: float = 0, details: Dict = None):
        """添加任务结果"""
        self.results.append({
            "task": task_name,
            "status": status.value,
            "result": result,
            "error": error,
            "duration": round(duration, 3),
            "details": details or {}
        })
    
    def _generate_audit_suggestion(self, risk_level: str, violations: list) -> str:
        """生成审计建议"""
        if risk_level == "low":
            return "未发现敏感内容，会议内容合规"
        elif risk_level == "medium":
            return f"发现 {len(violations)} 处中风险内容，建议复核"
        else:
            return f"发现 {len(violations)} 处高风险内容，请立即处理并上报"
    
    def _generate_export_content(self, format_type: str) -> str:
        """生成导出内容"""
        if format_type == "markdown":
            content = f"""# 会议纪要

## 基本信息
- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 音频时长: {self.context.metadata.get('duration', 0)}秒

## 会议摘要
{self.context.multi_summary.get('executive', '无')}

## 待办任务
"""
            for item in self.context.action_items:
                content += f"- {item.get('task', '')} (负责人: {item.get('assignee', '待定')}, 优先级: {item.get('priority', '中')})\n"
            
            content += "\n## 会议决策\n"
            for decision in self.context.decisions:
                content += f"- {decision}\n"
            
            return content
        else:
            return json.dumps({
                "title": "会议纪要",
                "time": datetime.now().isoformat(),
                "summary": self.context.multi_summary.get('executive', ''),
                "action_items": self.context.action_items,
                "decisions": self.context.decisions
            }, ensure_ascii=False, indent=2)
    
    def _build_response(self, total_duration: float) -> Dict:
        """构建最终响应"""
        success_count = sum(1 for r in self.results if r["status"] == "success")
        failed_count = sum(1 for r in self.results if r["status"] == "failed")
        skipped_count = sum(1 for r in self.results if r["status"] == "skipped")
        
        # 生成执行报告
        report_lines = []
        report_lines.append("+======================================================================+")
        report_lines.append("+                    Agent Workflow Execution Report                   +")
        report_lines.append("+======================================================================+")
        report_lines.append(f"+  Total tasks: {len(self.results)}                                              +")
        report_lines.append(f"+  [OK] Success: {success_count}                                              +")
        report_lines.append(f"+  [FAIL] Failed: {failed_count}                                              +")
        report_lines.append(f"+  [SKIP] Skipped: {skipped_count}                                              +")
        report_lines.append(f"+  Total duration: {total_duration:.2f} seconds                                +")
        report_lines.append("+======================================================================+")
        report_lines.append("+  Task Details:                                                      +")
        
        for r in self.results:
            status_icon = "[OK]" if r["status"] == "success" else "[FAIL]" if r["status"] == "failed" else "[SKIP]"
            report_lines.append(f"+  {status_icon} {r['task']:<18} {r['duration']}s")
        
        report_lines.append("+======================================================================+")
        
        return {
            "success": failed_count == 0,
            "context": {
                "transcript_length": len(self.context.transcript),
                "speakers": self.context.speakers,
                "action_count": len(self.context.action_items),
                "decision_count": len(self.context.decisions),
                "efficiency_score": self.context.efficiency_score.get("overall", 0) if self.context.efficiency_score else 0,
                "is_compliant": self.context.audit_result.get("is_compliant", True) if self.context.audit_result else True,
                "has_summary": bool(self.context.multi_summary),
                "has_graph": bool(self.context.knowledge_graph)
            },
            "execution_report": "\n".join(report_lines),
            "results": self.results,
            "data": {
                "transcript": self.context.transcript,
                "action_items": self.context.action_items,
                "decisions": self.context.decisions,
                "keywords": self.context.keywords,
                "multi_dimension_summary": self.context.multi_summary,
                "knowledge_graph": self.context.knowledge_graph,
                "efficiency_score": self.context.efficiency_score,
                "deviation_report": self.context.deviation_report,
                "audit_result": self.context.audit_result
            },
            "stats": {
                "total_tasks": len(self.results),
                "success_count": success_count,
                "failed_count": failed_count,
                "skipped_count": skipped_count,
                "total_duration": round(total_duration, 2)
            }
        }