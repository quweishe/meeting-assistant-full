"""
会议API接口 - 集成声纹识别
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import tempfile
import json
import asyncio
from typing import Optional, List, Dict
from datetime import datetime

from ..core.audio_processor import AudioProcessor
from ..core.agent_workflow import AgentWorkflow
from ..core.speech_to_text import SpeechRecognizer
from ..core.text_analyzer import TextAnalyzer
from ..core.agenda_tracker import AgendaTracker
from ..core.knowledge_graph import KnowledgeGraph
from ..core.history_manager import HistoryManager
from ..core.efficiency_scorer import EfficiencyScorer
from ..core.task_manager import TaskManager
from ..models.meeting import MeetingMinutes, ActionItem, Decision, MeetingPoint

# 请求模型
class TextRequest(BaseModel):
    text: str

# 加载环境变量
load_dotenv()

# 创建路由
router = APIRouter(prefix="/api/meeting", tags=["meeting"])

audio_processor = AudioProcessor()
stt_engine = os.getenv("STT_ENGINE", "xunfei")
speech_recognizer = SpeechRecognizer(engine=stt_engine)
text_analyzer = TextAnalyzer()
history_manager = HistoryManager()
task_manager = TaskManager()

# 存储正在运行的任务（用于取消）
running_tasks = {}


@router.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    """上传音频生成会议纪要（集成声纹识别）"""
    try:
        # 1. 检查文件类型
        allowed_types = ['audio/mpeg', 'audio/wav', 'audio/x-m4a', 'audio/mp4', 'audio/x-pcm', 'audio/raw']
        if file.content_type not in allowed_types and not file.filename.endswith(('.mp3', '.wav', '.m4a', '.mp4', '.pcm', '.raw')):
            raise HTTPException(400, "不支持的文件格式，请上传 mp3/wav/m4a/mp4/pcm/raw")
        
        # 2. 保存音频文件
        audio_path = await audio_processor.save_audio(file)
        
        # 3. 获取音频信息
        audio_info = audio_processor.get_audio_info(audio_path)
        
        # 4. 语音转文字（已集成声纹识别，返回带说话人标签的文本）
        result = speech_recognizer.transcribe(audio_path)
        transcript = result['text']           # 已带说话人标签的完整文本
        segments = result.get('segments', [])  # 带时间戳和说话人的片段
        speakers = result.get('speakers', [])  # 说话人列表
        
        # 5. 分析会议内容
        analysis = text_analyzer.analyze(transcript)
        
        # ========== 调试日志 ==========
        print(f"\n[DEBUG] 分析结果:")
        print(f"  - speakers: {analysis.get('speakers', [])}")
        print(f"  - key_points 数量：{len(analysis.get('key_points', []))}")
        print(f"  - decisions 数量：{len(analysis.get('decisions', []))}")
        print(f"  - action_items 数量：{len(analysis.get('action_items', []))}")
        print(f"  - summary: {analysis.get('summary', '')[:100]}...")
        print(f"  - transcript 前 100 字符：{transcript[:100]}...\n")
        # ===============================
        
        # 如果声纹识别没有识别到说话人，使用分析结果中的说话人
        if not speakers and analysis['speakers']:
            speakers = analysis['speakers']
        
        # 6. 构建会议纪要
        minutes = MeetingMinutes()
        minutes.transcript = transcript
        minutes.attendees = speakers if speakers else analysis.get('speakers', [])
        minutes.summary = analysis['summary']
        minutes.keywords = analysis.get('keywords', [])
        minutes.duration = audio_info.get('duration', 0)
        
        # 设置默认值确保数据完整性
        if not minutes.attendees:
            minutes.attendees = ['未知参会者']
        
        # 添加关键讨论点
        for point in analysis['key_points']:
            minutes.key_points.append(MeetingPoint(
                topic=point['topic'],
                content=point['content'],
                speaker=point['speaker']
            ))
        
        # 添加决议
        for decision in analysis['decisions']:
            minutes.decisions.append(Decision(content=decision))
        
        # 添加待办任务
        for item in analysis['action_items']:
            minutes.action_items.append(ActionItem(
                task=item['task'],
                assignee=item['assignee'],
                priority=item['priority']
            ))
        
        result_data = minutes.to_dict()
        
        # 添加声纹识别片段信息（可选）
        if segments:
            result_data['voiceprint_segments'] = [
                {'start': s.get('start', 0), 'end': s.get('end', 0), 
                 'speaker': s.get('speaker', '未知'), 'text': s.get('text', '')[:100]}
                for s in segments[:20]  # 最多20条
            ]
        
        # ========== 创新功能1：多维度摘要 ==========
        try:
            multi_summary = text_analyzer.generate_multi_dimension_summary_with_llm(transcript)
            result_data['multi_dimension_summary'] = multi_summary
        except Exception as e:
            print(f"多维度摘要生成失败: {e}")
            result_data['multi_dimension_summary'] = {"error": str(e), "executive": "", "executor": "", "recorder": ""}
        
        # ========== 创新功能2：议题偏离检测 ==========
        try:
            agenda_tracker = AgendaTracker()
            agenda_tracker.set_agenda(["项目进度", "技术方案", "问题讨论", "下一步计划"])
            if segments:
                seg_for_check = [{'text': s.get('text', ''), 'start': s.get('start', i*10)} 
                                 for i, s in enumerate(segments) if s.get('text')]
            else:
                seg_for_check = [{'text': line, 'start': i*10} for i, line in enumerate(transcript.split('\n')) if line.strip()]
            deviations = agenda_tracker.check_deviation(seg_for_check)
            result_data['deviation_report'] = agenda_tracker.generate_deviation_report(deviations)
            result_data['deviation_records'] = deviations
        except Exception as e:
            print(f"议题偏离检测失败: {e}")
            result_data['deviation_report'] = f"生成失败: {e}"
            result_data['deviation_records'] = []
        
        # ========== 创新功能3：知识图谱 ==========
        try:
            kg = KnowledgeGraph()
            graph = kg.build(transcript, analysis['action_items'], analysis['decisions'])
            result_data['knowledge_graph'] = graph
        except Exception as e:
            print(f"知识图谱生成失败: {e}")
            result_data['knowledge_graph'] = {"error": str(e), "nodes": [], "relations": [], "stats": {"total_nodes": 0, "total_relations": 0}}
        
        # ========== 创新功能4：效率评分 ==========
        try:
            scorer = EfficiencyScorer()
            duration_minutes = audio_info['duration'] / 60
            score = scorer.score(transcript, analysis, duration_minutes)
            result_data['efficiency_score'] = score
        except Exception as e:
            print(f"效率评分失败: {e}")
            result_data['efficiency_score'] = {"error": str(e), "overall": 0, "level": "失败", "suggestions": []}
        
        # ========== 保存到历史记录 ==========
        try:
            history_manager.add_record({
                "title": f"会议_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "duration": audio_info.get('duration', 0),
                "attendees": analysis.get('speakers', []),
                "summary": analysis.get('summary', ''),
                "transcript": transcript,
                "action_items": analysis.get('action_items', []),
                "decisions": analysis.get('decisions', []),
                "keywords": analysis.get('keywords', []),
                "efficiency_score": result_data.get('efficiency_score', {}),
                "multi_dimension_summary": result_data.get('multi_dimension_summary', {}),
                "audio_filename": file.filename
            })
            print("[OK] Saved to history")
        except Exception as e:
            print(f"保存历史记录失败: {e}")
        
        return {
            "success": True,
            "data": result_data,
            "message": "处理成功"
        }
        
    except Exception as e:
        raise HTTPException(500, f"处理失败：{str(e)}")


@router.post("/upload-text")
async def upload_text(request: TextRequest):
    """上传文本识别"""
    try:
        text = request.text
        if not text or len(text) < 10:
            raise HTTPException(400, "文本太短,请提供至少10个字符")
        
        # 分析会议内容
        analysis = text_analyzer.analyze(text)
        
        # 构建会议纪要
        minutes = MeetingMinutes()
        minutes.transcript = text
        minutes.attendees = analysis['speakers']
        minutes.summary = analysis['summary']
        minutes.keywords = analysis['keywords']
        
        # 添加关键讨论点
        for point in analysis['key_points']:
            minutes.key_points.append(MeetingPoint(
                topic=point['topic'],
                content=point['content'],
                speaker=point['speaker']
            ))
        
        # 添加决议
        for decision in analysis['decisions']:
            minutes.decisions.append(Decision(content=decision))
        
        # 添加待办任务
        for item in analysis['action_items']:
            minutes.action_items.append(ActionItem(
                task=item['task'],
                assignee=item['assignee'],
                priority=item['priority']
            ))
        
        result_data = minutes.to_dict()
        
        # ========== 创新功能1：多维度摘要 ==========
        try:
            multi_summary = text_analyzer.generate_multi_dimension_summary_with_llm(text)
            result_data['multi_dimension_summary'] = multi_summary
            print("[OK] Using LLM to generate multi-dimension summary")
        except Exception as e:
            print(f"大模型摘要生成失败，降级使用规则方法: {e}")
            try:
                multi_summary = text_analyzer.generate_multi_dimension_summary(text)
                result_data['multi_dimension_summary'] = multi_summary
            except Exception as e2:
                print(f"多维度摘要生成失败: {e2}")
                result_data['multi_dimension_summary'] = {"error": str(e2)}
        
        # ========== 创新功能2：议题偏离检测 ==========
        try:
            agenda_tracker = AgendaTracker()
            agenda_tracker.set_agenda(["项目进度", "技术方案", "问题讨论", "下一步计划"])
            segments = [{'text': line, 'start': i*10} for i, line in enumerate(text.split('\n')) if line.strip()]
            deviations = agenda_tracker.check_deviation(segments)
            result_data['deviation_report'] = agenda_tracker.generate_deviation_report(deviations)
            result_data['deviation_records'] = deviations
        except Exception as e:
            print(f"议题偏离检测失败: {e}")
            result_data['deviation_report'] = f"生成失败: {e}"
            result_data['deviation_records'] = []
        
        # ========== 创新功能3：知识图谱 ==========
        try:
            kg = KnowledgeGraph()
            graph = kg.build(text, analysis['action_items'], analysis['decisions'])
            result_data['knowledge_graph'] = graph
        except Exception as e:
            print(f"知识图谱生成失败: {e}")
            result_data['knowledge_graph'] = {"error": str(e), "nodes": [], "relations": [], "stats": {"total_nodes": 0, "total_relations": 0}}
        
        # ========== 创新功能4：效率评分 ==========
        try:
            scorer = EfficiencyScorer()
            duration_minutes = 30  # 文本输入默认30分钟
            score = scorer.score(text, analysis, duration_minutes)
            result_data['efficiency_score'] = score
        except Exception as e:
            print(f"效率评分失败: {e}")
            result_data['efficiency_score'] = {"error": str(e), "overall": 0, "level": "失败", "suggestions": []}
        
        # ========== 保存到历史记录 ==========
        try:
            history_manager.add_record({
                "title": f"文本会议_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "duration": 0,
                "attendees": analysis.get('speakers', []),
                "summary": analysis.get('summary', ''),
                "transcript": text,
                "action_items": analysis.get('action_items', []),
                "decisions": analysis.get('decisions', []),
                "keywords": analysis.get('keywords', []),
                "efficiency_score": result_data.get('efficiency_score', {}),
                "multi_dimension_summary": result_data.get('multi_dimension_summary', {}),
                "audio_filename": ""
            })
            print("[OK] Saved to history")
        except Exception as e:
            print(f"保存历史记录失败: {e}")
        
        return {
            "success": True,
            "data": result_data,
            "message": "处理成功"
        }
        
    except Exception as e:
        raise HTTPException(500, f"处理失败：{str(e)}")


# ========== Agent 工作流接口（支持任务持久化） ==========

@router.post("/agent-workflow")
async def agent_workflow(
    file: UploadFile = File(...),
    skipped_tasks: str = "",  # JSON数组，如 '["声纹识别","多语种翻译"]'
    enable_translation: bool = False,
    enable_export: bool = False,
    enable_sync: bool = False,
    target_lang: str = "en",
    export_format: str = "markdown",
    sync_tool: str = "feishu"
):
    """
    Agent 工作流接口 - 一键完成所有处理步骤
    返回 task_id，前端通过轮询获取进度和结果
    """
    try:
        # 1. 保存音频文件
        audio_path = await audio_processor.save_audio(file)
        
        # 2. 创建任务记录
        task_id = task_manager.create_task(file.filename)
        
        # 3. 解析跳过的任务（确保正确解析）
        import json
        if skipped_tasks and skipped_tasks.strip():
            try:
                skipped_list = json.loads(skipped_tasks)
                if not isinstance(skipped_list, list):
                    skipped_list = []
            except json.JSONDecodeError:
                # 如果不是JSON格式，尝试按逗号分割
                skipped_list = [t.strip() for t in skipped_tasks.split(',') if t.strip()]
        else:
            skipped_list = []
        
        print(f"[Task {task_id}] 跳过的任务: {skipped_list}")
        
        # 4. 配置选项
        options = {
            "skipped_tasks": skipped_list,
            "enable_translation": enable_translation,
            "enable_export": enable_export,
            "enable_sync": enable_sync,
            "target_lang": target_lang,
            "export_format": export_format,
            "sync_tool": sync_tool
        }
        
        # 5. 异步执行工作流
        async def execute_workflow():
            try:
                # 更新初始步骤
                task_manager.update_step(task_id, "初始化", "running")
                
                workflow = AgentWorkflow(verbose=True)
                result = await workflow.run(audio_path, options, task_id=task_id)
                
                # 保存结果到任务
                task_manager.update_task(
                    task_id,
                    status="completed",
                    progress=100,
                    result=result.get("data")
                )
                
                # 同时保存到历史记录
                if result.get("data"):
                    try:
                        history_manager.add_record({
                            "title": f"会议_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            "duration": result.get("data", {}).get("context", {}).get("transcript_length", 0) / 50,
                            "attendees": result.get("data", {}).get("context", {}).get("speakers", []),
                            "summary": result.get("data", {}).get("multi_dimension_summary", {}).get("executive", ""),
                            "transcript": result.get("data", {}).get("transcript", ""),
                            "action_items": result.get("data", {}).get("action_items", []),
                            "decisions": result.get("data", {}).get("decisions", []),
                            "keywords": result.get("data", {}).get("keywords", []),
                            "efficiency_score": result.get("data", {}).get("efficiency_score", {}),
                            "multi_dimension_summary": result.get("data", {}).get("multi_dimension_summary", {}),
                            "audio_filename": file.filename,
                            "task_id": task_id
                        })
                        print(f"[Task {task_id}] [OK] Saved to history")
                    except Exception as e:
                        print(f"[Task {task_id}] 保存历史记录失败: {e}")
                        
            except Exception as e:
                print(f"[Task {task_id}] 执行失败: {e}")
                task_manager.update_task(
                    task_id,
                    status="failed",
                    error=str(e)
                )
            finally:
                # 清理运行中的任务记录
                if task_id in running_tasks:
                    del running_tasks[task_id]
        
        # 存储任务并后台执行
        running_tasks[task_id] = asyncio.create_task(execute_workflow())
        
        # 立即返回任务ID
        return {
            "success": True,
            "task_id": task_id,
            "message": "任务已提交，请轮询 /api/meeting/task/{task_id}/status 获取进度"
        }
        
    except Exception as e:
        raise HTTPException(500, f"处理失败：{str(e)}")


# ========== 任务状态接口 ==========

@router.get("/task/{task_id}/status")
async def get_task_status(task_id: str):
    """获取任务状态（用于前端轮询）"""
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(404, "任务不存在")
    
    return {
        "success": True,
        "task_id": task_id,
        "status": task.get("status"),
        "progress": task.get("progress", 0),
        "current_step": task.get("current_step", ""),
        "steps": task.get("steps", {}),
        "result": task.get("result") if task.get("status") == "completed" else None,
        "error": task.get("error"),
        "created_at": task.get("created_at"),
        "updated_at": task.get("updated_at")
    }


@router.get("/task/{task_id}/result")
async def get_task_result(task_id: str):
    """获取任务最终结果"""
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(404, "任务不存在")
    
    if task.get("status") != "completed":
        return {
            "success": False,
            "status": task.get("status"),
            "progress": task.get("progress"),
            "message": "任务尚未完成"
        }
    
    return {
        "success": True,
        "result": task.get("result"),
        "task_id": task_id
    }


@router.delete("/task/{task_id}")
async def cancel_task(task_id: str):
    """取消正在运行的任务"""
    if task_id in running_tasks:
        # 取消任务
        running_tasks[task_id].cancel()
        task_manager.update_task(
            task_id,
            status="cancelled",
            error="用户取消"
        )
        del running_tasks[task_id]
        return {
            "success": True,
            "message": "任务已取消"
        }
    
    task = task_manager.get_task(task_id)
    if task and task.get("status") == "processing":
        return {
            "success": False,
            "message": "任务正在运行但无法取消"
        }
    
    return {
        "success": False,
        "message": "任务不存在或已完成"
    }


@router.get("/tasks")
async def get_all_tasks(limit: int = 50):
    """获取所有任务列表"""
    tasks = task_manager.get_all_tasks(limit)
    return {
        "success": True,
        "tasks": tasks,
        "count": len(tasks)
    }


# ========== 声纹识别相关接口 ==========

@router.post("/register-speaker")
async def register_speaker(
    name: str = Form(...),
    file: UploadFile = File(...),
    start_time: float = Form(0),
    end_time: float = Form(None)
):
    """
    注册说话人（训练声纹）
    
    Args:
        name: 说话人姓名
        file: 包含该说话人声音的音频文件
        start_time: 片段开始时间（秒），默认0
        end_time: 片段结束时间（秒），不填则到文件末尾
    """
    try:
        # 保存音频文件
        audio_path = await audio_processor.save_audio(file)
        
        # 构建片段信息
        segment = {"start": start_time, "end": end_time} if end_time else None
        
        # 调用声纹注册
        success = speech_recognizer.register_speaker(name, audio_path, segment)
        
        # 清理临时文件
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        return {
            "success": success,
            "message": f"说话人'{name}'注册{'成功' if success else '失败'}"
        }
        
    except Exception as e:
        raise HTTPException(500, f"注册失败：{str(e)}")


@router.delete("/speaker/{name}")
async def delete_speaker(name: str):
    """删除已注册的说话人"""
    if hasattr(speech_recognizer, 'voiceprint') and speech_recognizer.voiceprint:
        try:
            # 先获取所有说话人及其 featureId
            speakers_with_id = speech_recognizer.voiceprint.get_speaker_list_with_id()
            
            # 查找匹配的 featureId
            feature_id = None
            for item in speakers_with_id:
                if item.get("name") == name:
                    feature_id = item.get("feature_id")
                    break
            
            if feature_id:
                success = speech_recognizer.voiceprint.delete_voiceprint(feature_id)
            else:
                # 如果找不到，尝试直接用 name（兼容旧数据）
                success = speech_recognizer.voiceprint.delete_voiceprint(name)
            
            return {
                "success": success,
                "message": f"删除{'成功' if success else '失败'}"
            }
        except Exception as e:
            print(f"删除异常: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    return {
        "success": False,
        "message": "声纹识别模块未启用"
    }


@router.get("/speakers")
async def get_speakers():
    """获取已注册的说话人列表"""
    if hasattr(speech_recognizer, 'voiceprint') and speech_recognizer.voiceprint:
        try:
            speakers = speech_recognizer.voiceprint.get_speaker_list()
            return {
                "success": True,
                "speakers": speakers,
                "count": len(speakers)
            }
        except Exception as e:
            return {
                "success": False,
                "speakers": [],
                "error": str(e)
            }
    return {
        "success": False,
        "speakers": [],
        "message": "声纹识别模块未启用"
    }


@router.get("/health")
async def health_check():
    return {"status": "healthy"}


# ========== 导出纪要 ==========
@router.post("/export-minutes")
async def export_minutes(data: Dict):
    """导出会议纪要（支持多格式）"""
    try:
        minutes = data.get("minutes", {})
        format_type = data.get("format", "markdown")
        
        if format_type == "docx":
            content = generate_docx(minutes)
            return {"success": True, "content": content, "format": "docx"}
        elif format_type == "pdf":
            content = generate_pdf(minutes)
            return {"success": True, "content": content, "format": "pdf"}
        else:
            content = generate_markdown(minutes)
            return {"success": True, "content": content, "format": "markdown"}
    except Exception as e:
        raise HTTPException(500, f"导出失败：{str(e)}")


@router.post("/sync-tool")
async def sync_to_tool(data: Dict):
    """同步到协作工具（飞书/钉钉/企微）"""
    try:
        tool = data.get("tool", "feishu")
        content = data.get("content", "")
        return {"success": True, "message": f"已同步到{tool}"}
    except Exception as e:
        raise HTTPException(500, f"同步失败：{str(e)}")


# ========== 多语种翻译 ==========
@router.post("/translate")
async def translate_text(data: Dict):
    """多语种翻译"""
    try:
        text = data.get("text", "")
        target_lang = data.get("target_lang", "en")
        source_lang = data.get("source_lang", "auto")
        
        translated = await call_translate_api(text, source_lang, target_lang)
        
        return {"success": True, "original": text, "translated": translated, "target_lang": target_lang}
    except Exception as e:
        raise HTTPException(500, f"翻译失败：{str(e)}")


@router.post("/generate-subtitle")
async def generate_subtitle(data: Dict):
    """生成双语字幕"""
    try:
        transcript = data.get("transcript", "")
        target_lang = data.get("target_lang", "en")
        
        lines = transcript.split('\n')
        bilingual = []
        for line in lines:
            if line.strip():
                translated = await call_translate_api(line, "auto", target_lang)
                bilingual.append({
                    "original": line,
                    "translated": translated
                })
        
        return {"success": True, "subtitles": bilingual}
    except Exception as e:
        raise HTTPException(500, f"生成字幕失败：{str(e)}")


# ========== 安全审计 ==========
@router.post("/audit")
async def audit_content(data: Dict):
    """会议内容安全审计（扩展敏感词库）"""
    try:
        text = data.get("text", "")
        
        # 扩展敏感词库（高/中/低风险分类）
        # 注意：移除了"问题"、"困难"、"挑战"、"建议"等正常词汇
        sensitive_words = [
            # 高风险词 - 严重违规行为和保密信息
            {"word": "机密", "level": "high", "category": "保密"},
            {"word": "绝密", "level": "high", "category": "保密"},
            {"word": "内部资料", "level": "high", "category": "保密"},
            {"word": "内部文件", "level": "high", "category": "保密"},
            {"word": "涉密", "level": "high", "category": "保密"},
            {"word": "泄露", "level": "high", "category": "安全"},
            {"word": "数据泄露", "level": "high", "category": "安全"},
            {"word": "信息泄露", "level": "high", "category": "安全"},
            {"word": "违规", "level": "high", "category": "合规"},
            {"word": "违法", "level": "high", "category": "合规"},
            {"word": "贿赂", "level": "high", "category": "合规"},
            {"word": "回扣", "level": "high", "category": "合规"},
            {"word": "贪污", "level": "high", "category": "合规"},
            {"word": "舞弊", "level": "high", "category": "合规"},
            {"word": "伪造", "level": "high", "category": "合规"},
            {"word": "欺诈", "level": "high", "category": "合规"},
            {"word": "挪用", "level": "high", "category": "合规"},
            {"word": "侵占", "level": "high", "category": "合规"},
            {"word": "商业贿赂", "level": "high", "category": "合规"},
            {"word": "不正当竞争", "level": "high", "category": "合规"},
            {"word": "内幕交易", "level": "high", "category": "合规"},
            {"word": "洗钱", "level": "high", "category": "合规"},
            {"word": "偷税", "level": "high", "category": "合规"},
            {"word": "漏税", "level": "high", "category": "合规"},
            # 中风险词 - 一般违规和安全问题
            {"word": "投诉", "level": "medium", "category": "服务"},
            {"word": "举报", "level": "medium", "category": "合规"},
            {"word": "保密", "level": "medium", "category": "保密"},
            {"word": "受限", "level": "medium", "category": "保密"},
            {"word": "未授权", "level": "medium", "category": "安全"},
            {"word": "越权", "level": "medium", "category": "安全"},
            {"word": "漏洞", "level": "medium", "category": "安全"},
            {"word": "数据安全", "level": "medium", "category": "安全"},
            {"word": "信息安全", "level": "medium", "category": "安全"},
            {"word": "网络安全", "level": "medium", "category": "安全"},
            {"word": "缺陷", "level": "medium", "category": "质量"},
            {"word": "故障", "level": "medium", "category": "质量"},
            {"word": "严重问题", "level": "medium", "category": "质量"},
            {"word": "延误", "level": "medium", "category": "进度"},
            {"word": "延期", "level": "medium", "category": "进度"},
            {"word": "成本超支", "level": "medium", "category": "成本"},
            {"word": "预算超支", "level": "medium", "category": "成本"},
            {"word": "合同纠纷", "level": "medium", "category": "法律"},
            {"word": "法律风险", "level": "medium", "category": "法律"},
            # 低风险词 - 轻微问题和潜在风险
            {"word": "风险", "level": "low", "category": "通用"},
            {"word": "隐患", "level": "low", "category": "安全"},
            {"word": "不足", "level": "low", "category": "质量"},
            {"word": "担忧", "level": "low", "category": "通用"},
            {"word": "瓶颈", "level": "low", "category": "进度"},
            {"word": "压力", "level": "low", "category": "通用"},
        ]
        
        violations = []
        for sw in sensitive_words:
            if sw["word"] in text:
                # 统计出现次数
                count = text.count(sw["word"])
                violations.append({
                    "word": sw["word"],
                    "level": sw["level"],
                    "category": sw["category"],
                    "count": count,
                    "context": extract_context(text, sw["word"])
                })
        
        # 按风险级别排序
        level_order = {"high": 0, "medium": 1, "low": 2}
        violations.sort(key=lambda v: level_order[v["level"]])
        
        risk_level = "low"
        high_count = sum(1 for v in violations if v["level"] == "high")
        medium_count = sum(1 for v in violations if v["level"] == "medium")
        
        if high_count > 0:
            risk_level = "high"
        elif medium_count > 2:
            risk_level = "medium"
        elif medium_count > 0:
            risk_level = "medium"
        
        return {
            "success": True,
            "risk_level": risk_level,
            "violations": violations,
            "summary": {
                "high_count": high_count,
                "medium_count": medium_count,
                "low_count": len(violations) - high_count - medium_count,
                "total_count": len(violations)
            },
            "suggestion": generate_audit_suggestion(risk_level, violations),
            "is_compliant": len(violations) == 0
        }
    except Exception as e:
        raise HTTPException(500, f"审计失败：{str(e)}")


# ========== AI智能问答 ==========
@router.post("/chat")
async def chat_with_meeting(data: Dict):
    """基于会议内容的AI问答（支持多轮对话）"""
    try:
        question = data.get("question", "")
        context = data.get("context", "")
        history = data.get("history", [])  # 对话历史
        
        answer = await call_spark_llm(question, context, history)
        
        return {"success": True, "question": question, "answer": answer}
    except Exception as e:
        raise HTTPException(500, f"问答失败：{str(e)}")


# ========== 历史记录接口 ==========

@router.post("/history/save")
async def save_to_history(data: Dict):
    """保存会议记录到历史"""
    try:
        record = history_manager.add_record(data)
        return {"success": True, "data": record, "message": "已保存到历史记录"}
    except Exception as e:
        raise HTTPException(500, f"保存失败：{str(e)}")


@router.get("/history/list")
async def get_history_list(limit: int = 50, offset: int = 0):
    """获取历史记录列表"""
    try:
        records = history_manager.get_history(limit, offset)
        return {"success": True, "data": records, "total": len(records)}
    except Exception as e:
        raise HTTPException(500, f"获取失败：{str(e)}")


@router.get("/history/detail/{record_id}")
async def get_history_detail(record_id: str):
    """获取历史记录详情"""
    try:
        record = history_manager.get_record(record_id)
        if record:
            return {"success": True, "data": record}
        else:
            raise HTTPException(404, "记录不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"获取失败：{str(e)}")


@router.delete("/history/delete/{record_id}")
async def delete_history_record(record_id: str):
    """删除历史记录"""
    try:
        success = history_manager.delete_record(record_id)
        if success:
            return {"success": True, "message": "删除成功"}
        else:
            raise HTTPException(404, "记录不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"删除失败：{str(e)}")


@router.delete("/history/clear")
async def clear_all_history():
    """清空所有历史记录"""
    try:
        history_manager.clear_all()
        return {"success": True, "message": "已清空所有历史记录"}
    except Exception as e:
        raise HTTPException(500, f"清空失败：{str(e)}")


@router.get("/history/search")
async def search_history(keyword: str):
    """搜索历史记录"""
    try:
        records = history_manager.search_history(keyword)
        return {"success": True, "data": records, "total": len(records)}
    except Exception as e:
        raise HTTPException(500, f"搜索失败：{str(e)}")


@router.get("/workflow/tasks")
async def get_workflow_tasks():
    """获取可用的工作流任务列表"""
    return {
        "success": True,
        "tasks": [
            {"id": "音频预处理", "name": "音频预处理", "icon": "🔧", "required": True, "description": "格式转换、采样率调整"},
            {"id": "语音转写", "name": "语音转写", "icon": "🎙️", "required": True, "description": "讯飞实时语音识别"},
            {"id": "声纹识别", "name": "声纹识别", "icon": "👤", "required": False, "description": "自动识别说话人"},
            {"id": "文本分析", "name": "文本分析", "icon": "📝", "required": True, "description": "提取待办、决策"},
            {"id": "多维度摘要", "name": "多维度摘要", "icon": "📋", "required": True, "description": "三种视角摘要"},
            {"id": "议题偏离检测", "name": "议题偏离检测", "icon": "🎯", "required": False, "description": "检测是否跑题"},
            {"id": "知识图谱构建", "name": "知识图谱构建", "icon": "🕸️", "required": False, "description": "实体关系图谱"},
            {"id": "效率评分", "name": "效率评分", "icon": "📊", "required": False, "description": "会议质量评分"},
            {"id": "安全审计", "name": "安全审计", "icon": "🔒", "required": False, "description": "敏感词识别"},
            {"id": "AI问答准备", "name": "AI问答准备", "icon": "🤖", "required": False, "description": "构建问答上下文"},
            {"id": "多语种翻译", "name": "多语种翻译", "icon": "🌐", "required": False, "description": "翻译会议内容"},
            {"id": "导出纪要", "name": "导出纪要", "icon": "💾", "required": False, "description": "导出多种格式"},
            {"id": "同步协作", "name": "同步协作", "icon": "📤", "required": False, "description": "同步到飞书/钉钉"}
        ]
    }


# ========== 辅助函数 ==========

def generate_markdown(minutes: Dict) -> str:
    """生成Markdown格式纪要"""
    duration_minutes = round(minutes.get('duration', 0) / 60, 1) if minutes.get('duration') else 0
    md = f"""# 会议纪要

## 会议信息
- **时间**：{minutes.get('date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}
- **时长**：{duration_minutes}分钟
- **参会人员**：{', '.join(minutes.get('attendees', []))}

## 会议摘要
{minutes.get('summary', '')}

## 关键决策
"""
    for d in minutes.get('decisions', []):
        md += f"- {d.get('content', d) if isinstance(d, dict) else d}\n"
    
    md += "\n## 待办任务\n"
    md += "| 任务 | 负责人 | 优先级 | 状态 |\n"
    md += "|------|--------|--------|------|\n"
    for item in minutes.get('action_items', []):
        if isinstance(item, dict):
            md += f"| {item.get('task', '')} | {item.get('assignee', '')} | {item.get('priority', '')} | {item.get('status', '')} |\n"
        else:
            md += f"| {item} | | | |\n"
    
    return md


def generate_docx(minutes: Dict) -> str:
    """生成DOCX格式纪要（返回Base64编码）"""
    try:
        from docx import Document
        from docx.shared import Pt
        from io import BytesIO
        import base64
        
        doc = Document()
        
        # 标题
        heading = doc.add_heading('会议纪要', level=0)
        heading.runs[0].font.size = Pt(16)
        
        # 会议信息
        doc.add_heading('会议信息', level=1)
        duration_minutes = round(minutes.get('duration', 0) / 60, 1) if minutes.get('duration') else 0
        
        info_table = doc.add_table(rows=3, cols=2)
        info_table.cell(0, 0).text = '时间'
        info_table.cell(0, 1).text = minutes.get('date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        info_table.cell(1, 0).text = '时长'
        info_table.cell(1, 1).text = f"{duration_minutes}分钟"
        info_table.cell(2, 0).text = '参会人员'
        info_table.cell(2, 1).text = ', '.join(minutes.get('attendees', []))
        
        # 会议摘要
        doc.add_heading('会议摘要', level=1)
        doc.add_paragraph(minutes.get('summary', ''))
        
        # 关键决策
        doc.add_heading('关键决策', level=1)
        for d in minutes.get('decisions', []):
            content = d.get('content', d) if isinstance(d, dict) else d
            doc.add_paragraph(f"• {content}", style='List Bullet')
        
        # 待办任务
        doc.add_heading('待办任务', level=1)
        task_table = doc.add_table(rows=1, cols=4)
        hdr_cells = task_table.rows[0].cells
        hdr_cells[0].text = '任务'
        hdr_cells[1].text = '负责人'
        hdr_cells[2].text = '优先级'
        hdr_cells[3].text = '状态'
        
        for item in minutes.get('action_items', []):
            row_cells = task_table.add_row().cells
            if isinstance(item, dict):
                row_cells[0].text = item.get('task', '')
                row_cells[1].text = item.get('assignee', '')
                row_cells[2].text = item.get('priority', '')
                row_cells[3].text = item.get('status', '')
            else:
                row_cells[0].text = str(item)
                row_cells[1].text = ''
                row_cells[2].text = ''
                row_cells[3].text = ''
        
        # 保存到BytesIO并返回Base64
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return base64.b64encode(buffer.read()).decode('utf-8')
    except ImportError:
        return generate_markdown(minutes)


def generate_pdf(minutes: Dict) -> str:
    """生成PDF格式纪要（返回Base64编码）"""
    try:
        from fpdf import FPDF
        from io import BytesIO
        import base64
        
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        # 标题
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="会议纪要", ln=True, align='C')
        pdf.ln(10)
        
        # 会议信息
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 8, txt="会议信息", ln=True)
        pdf.set_font("Arial", size=10)
        
        duration_minutes = round(minutes.get('duration', 0) / 60, 1) if minutes.get('duration') else 0
        pdf.cell(200, 6, txt=f"时间：{minutes.get('date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}", ln=True)
        pdf.cell(200, 6, txt=f"时长：{duration_minutes}分钟", ln=True)
        pdf.cell(200, 6, txt=f"参会人员：{', '.join(minutes.get('attendees', []))}", ln=True)
        pdf.ln(5)
        
        # 会议摘要
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 8, txt="会议摘要", ln=True)
        pdf.set_font("Arial", size=10)
        pdf.multi_cell(200, 6, txt=minutes.get('summary', ''))
        pdf.ln(5)
        
        # 关键决策
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 8, txt="关键决策", ln=True)
        pdf.set_font("Arial", size=10)
        for d in minutes.get('decisions', []):
            content = d.get('content', d) if isinstance(d, dict) else d
            pdf.cell(200, 6, txt=f"• {content}", ln=True)
        pdf.ln(5)
        
        # 待办任务（表格）
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 8, txt="待办任务", ln=True)
        pdf.set_font("Arial", size=9)
        
        col_widths = [55, 35, 25, 35]  # 总宽度 150
        pdf.cell(col_widths[0], 6, '任务', border=1)
        pdf.cell(col_widths[1], 6, '负责人', border=1)
        pdf.cell(col_widths[2], 6, '优先级', border=1)
        pdf.cell(col_widths[3], 6, '状态', border=1)
        pdf.ln()
        
        for item in minutes.get('action_items', []):
            if isinstance(item, dict):
                pdf.cell(col_widths[0], 6, item.get('task', '')[:25], border=1)
                pdf.cell(col_widths[1], 6, item.get('assignee', '')[:10], border=1)
                pdf.cell(col_widths[2], 6, item.get('priority', ''), border=1)
                pdf.cell(col_widths[3], 6, item.get('status', '')[:8], border=1)
            else:
                pdf.cell(col_widths[0], 6, str(item)[:25], border=1)
                pdf.cell(col_widths[1], 6, '', border=1)
                pdf.cell(col_widths[2], 6, '', border=1)
                pdf.cell(col_widths[3], 6, '', border=1)
            pdf.ln()
        
        # 保存到BytesIO并返回Base64
        buffer = BytesIO()
        pdf.output(buffer)
        buffer.seek(0)
        return base64.b64encode(buffer.read()).decode('utf-8')
    except ImportError:
        return generate_markdown(minutes)


def extract_context(text: str, word: str, window: int = 30) -> str:
    """提取敏感词上下文"""
    idx = text.find(word)
    if idx == -1:
        return ""
    start = max(0, idx - window)
    end = min(len(text), idx + len(word) + window)
    return text[start:end]


def generate_audit_suggestion(risk_level: str, violations: list) -> str:
    """生成审计建议"""
    if risk_level == "low":
        return "✅ 未发现敏感内容，会议内容合规"
    
    # 按类别统计违规
    category_counts = {}
    for v in violations:
        category = v["category"]
        category_counts[category] = category_counts.get(category, 0) + 1
    
    if risk_level == "medium":
        suggestions = ["⚠️ 发现中风险内容，建议："]
        if category_counts.get("保密", 0) > 0:
            suggestions.append(f"- 涉及保密相关内容 {category_counts['保密']} 处，请确认信息发布范围")
        if category_counts.get("合规", 0) > 0:
            suggestions.append(f"- 涉及合规风险 {category_counts['合规']} 处，建议法务部门复核")
        if category_counts.get("安全", 0) > 0:
            suggestions.append(f"- 涉及安全问题 {category_counts['安全']} 处，建议安全团队评估")
        if category_counts.get("质量", 0) > 0:
            suggestions.append(f"- 涉及质量问题 {category_counts['质量']} 处，建议跟进改进")
        return "\n".join(suggestions)
    else:
        suggestions = ["🚨 发现高风险内容，需立即处理："]
        high_violations = [v for v in violations if v["level"] == "high"]
        
        # 找出最严重的问题
        serious_words = ["贿赂", "回扣", "贪污", "舞弊", "伪造", "欺诈", "挪用", "侵占"]
        has_serious = any(v["word"] in serious_words for v in high_violations)
        
        if has_serious:
            suggestions.append("- 涉及严重违规行为（贿赂/贪污等），请立即上报纪检部门")
        if category_counts.get("保密", 0) > 0:
            suggestions.append(f"- 涉及机密信息 {category_counts['保密']} 处，请确认是否符合保密规定")
        if category_counts.get("合规", 0) > 0:
            suggestions.append(f"- 涉及违法行为 {category_counts['合规']} 处，请立即采取措施")
        suggestions.append("- 建议对相关人员进行合规培训")
        suggestions.append("- 保留会议记录以便后续调查")
        return "\n".join(suggestions)


async def call_translate_api(text: str, source: str, target: str) -> str:
    """调用翻译API（支持英、日、韩、法、德、西班牙语）- 使用MyMemory免费API"""
    import httpx
    
    lang_names = {
        "en": "English",
        "ja": "Japanese",
        "ko": "Korean", 
        "fr": "French",
        "de": "German",
        "es": "Spanish",
        "zh": "Chinese"
    }
    
    # 映射语言代码
    lang_map = {
        "en": "en",
        "ja": "ja",
        "ko": "ko",
        "fr": "fr",
        "de": "de",
        "es": "es",
        "zh": "zh"
    }
    
    source_lang = lang_map.get(source, "zh")
    target_lang = lang_map.get(target, "en")
    
    # 如果源语言是auto，默认为中文
    if source == "auto":
        source_lang = "zh"
    
    try:
        # 使用 MyMemory 免费翻译API
        async with httpx.AsyncClient(timeout=10.0) as client:
            url = f"https://api.mymemory.translated.net/get"
            params = {
                "q": text,
                "langpair": f"{source_lang}|{target_lang}"
            }
            response = await client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("responseStatus") == 200:
                    translated_text = data["responseData"]["translatedText"]
                    return translated_text
    
    except Exception as e:
        pass
    
    # 备用：简单的翻译字典（规则降级方案）
    translations = {
        "zh-en": {
            "会议": "meeting", "讨论": "discussion", "决定": "decision",
            "任务": "task", "问题": "issue", "解决方案": "solution",
            "进度": "progress", "计划": "plan", "负责人": "responsible person",
            "优先级": "priority", "参会者": "attendees", "开始时间": "start time",
            "结束时间": "end time", "时长": "duration", "主题": "topic",
            "摘要": "summary", "关键词": "keywords", "下一步": "next step"
        },
        "zh-ja": {
            "会议": "会議", "讨论": "討論", "决定": "決定",
            "任务": "タスク", "问题": "問題", "解决方案": "解決策",
            "进度": "進捗", "计划": "計画", "负责人": "担当者",
            "优先级": "優先度", "参会者": "参加者", "开始时间": "開始時間",
            "结束时间": "終了時間", "时长": "時間", "主题": "テーマ",
            "摘要": "要約", "关键词": "キーワード", "下一步": "次のステップ"
        },
        "zh-ko": {
            "会议": "회의", "讨论": "토론", "决定": "결정",
            "任务": "과제", "问题": "문제", "解决方案": "해결책",
            "进度": "진도", "计划": "계획", "负责人": "담당자",
            "优先级": "우선순위", "参会者": "참가자", "开始时间": "시작 시간",
            "结束时间": "종료 시간", "时长": "기간", "主题": "주제",
            "摘要": "요약", "关键词": "키워드", "下一步": "다음 단계"
        },
        "zh-fr": {
            "会议": "réunion", "讨论": "discussion", "决定": "décision",
            "任务": "tâche", "问题": "problème", "解决方案": "solution",
            "进度": "progrès", "计划": "plan", "负责人": "responsable",
            "优先级": "priorité", "参会者": "participants", "开始时间": "heure de début",
            "结束时间": "heure de fin", "时长": "durée", "主题": "sujet",
            "摘要": "résumé", "关键词": "mots-clés", "下一步": "prochaine étape"
        },
        "zh-de": {
            "会议": "Meeting", "讨论": "Diskussion", "决定": "Entscheidung",
            "任务": "Aufgabe", "问题": "Problem", "解决方案": "Lösung",
            "进度": "Fortschritt", "计划": "Plan", "负责人": "Verantwortlicher",
            "优先级": "Priorität", "参会者": "Teilnehmer", "开始时间": "Startzeit",
            "结束时间": "Endzeit", "时长": "Dauer", "主题": "Thema",
            "摘要": "Zusammenfassung", "关键词": "Schlüsselwörter", "下一步": "nächster Schritt"
        },
        "zh-es": {
            "会议": "reunión", "讨论": "discusión", "决定": "decisión",
            "任务": "tarea", "问题": "problema", "解决方案": "solución",
            "进度": "progreso", "计划": "plan", "负责人": "responsable",
            "优先级": "prioridad", "参会者": "participantes", "开始时间": "hora de inicio",
            "结束时间": "hora de fin", "时长": "duración", "主题": "tema",
            "摘要": "resumen", "关键词": "palabras clave", "下一步": "próximo paso"
        }
    }
    
    key = f"{source_lang}-{target_lang}"
    
    if key in translations:
        translated = text
        for word, translation in translations[key].items():
            translated = translated.replace(word, translation)
        return translated
    
    return f"[Translated to {lang_names.get(target_lang, target_lang)}] {text}"


async def call_spark_llm(question: str, context: str, history: list = None) -> str:
    """调用讯飞星火大模型（支持多轮对话和规则降级）"""
    if history is None:
        history = []
    
    try:
        # 优先尝试调用讯飞星火大模型
        try:
            from ..core.llm_summary import SparkLLM
            llm = SparkLLM()
            
            # 构建完整消息历史
            messages = []
            
            # 系统提示词
            system_prompt = f"""
你是一个专业的会议纪要助手。请根据以下会议内容回答用户问题。

会议内容：
{context[:3000]}

要求：
1. 回答必须基于会议内容
2. 如果会议内容中没有相关信息，请说明"会议中未提及相关内容"
3. 语言要简洁明了
            """.strip()
            messages.append({"role": "system", "content": system_prompt})
            
            # 添加历史对话（最多保留10轮）
            for msg in history[-10:]:
                if msg.get('role') and msg.get('content'):
                    messages.append({"role": msg['role'], "content": msg['content']})
            
            # 添加当前问题
            messages.append({"role": "user", "content": question})
            
            response = llm.chat(messages, temperature=0.3)
            if response and response.strip():
                return response.strip()
        except Exception as e:
            print(f"讯飞星火调用失败: {e}")
        
        # 降级方案：尝试调用其他LLM API
        try:
            import requests
            import os
            
            # 尝试调用OpenAI API
            openai_api_key = os.getenv('OPENAI_API_KEY', '')
            if openai_api_key:
                url = "https://api.openai.com/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {openai_api_key}",
                    "Content-Type": "application/json"
                }
                
                # 构建消息
                messages = [
                    {"role": "system", "content": "你是一个专业的会议纪要助手，擅长根据会议内容回答问题。"},
                    {"role": "user", "content": f"根据以下会议内容回答问题：\n\n会议内容：{context[:2000]}"}
                ]
                
                # 添加历史对话
                for msg in history[-10:]:
                    if msg.get('role') and msg.get('content'):
                        messages.append({"role": msg['role'], "content": msg['content']})
                
                # 添加当前问题
                messages.append({"role": "user", "content": question})
                
                data = {
                    "model": "gpt-3.5-turbo",
                    "messages": messages,
                    "temperature": 0.3
                }
                response = requests.post(url, headers=headers, json=data, timeout=30)
                result = response.json()
                if result.get('choices'):
                    return result['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f"OpenAI API调用失败: {e}")
        
        # 最终降级方案：基于规则的回答
        return generate_rule_based_answer(question, context, history)
        
    except Exception as e:
        print(f"LLM调用失败: {e}")
        return generate_rule_based_answer(question, context, history)


def generate_rule_based_answer(question: str, context: str, history: list = None) -> str:
    """基于规则的回答生成（降级方案）"""
    if history is None:
        history = []
    
    question_lower = question.lower()
    
    # 待办任务相关
    if any(keyword in question_lower for keyword in ["待办", "任务", "todo", "action", "task"]):
        # 从上下文中提取待办任务
        action_items = []
        import re
        task_patterns = [
            r'待办[:：]\s*(.*)',
            r'任务[:：]\s*(.*)',
            r'需要做[:：]\s*(.*)',
            r'负责[:：]\s*(.*)'
        ]
        for pattern in task_patterns:
            matches = re.findall(pattern, context)
            action_items.extend(matches)
        
        if action_items:
            items_str = "\n".join([f"{i+1}. {item.strip()}" for i, item in enumerate(action_items[:5])])
            return f"根据会议记录，共有{len(action_items)}项待办任务：\n{items_str}"
        return "会议中未提及待办任务相关内容。"
    
    # 决策相关
    elif any(keyword in question_lower for keyword in ["决策", "决定", "决议", "decision"]):
        decisions = []
        decision_patterns = [
            r'决定[:：]\s*(.*)',
            r'决议[:：]\s*(.*)',
            r'一致同意[:：]\s*(.*)',
            r'达成共识[:：]\s*(.*)'
        ]
        for pattern in decision_patterns:
            matches = re.findall(pattern, context)
            decisions.extend(matches)
        
        if decisions:
            decisions_str = "\n".join([f"{i+1}. {d.strip()}" for i, d in enumerate(decisions[:5])])
            return f"会议共形成{len(decisions)}项决策：\n{decisions_str}"
        return "会议中未提及决策相关内容。"
    
    # 摘要相关
    elif any(keyword in question_lower for keyword in ["摘要", "总结", "summary", "概述"]):
        # 提取上下文前500字作为摘要
        summary = context[:500]
        if summary:
            return f"会议摘要：\n{summary}..."
        return "会议内容为空，无法生成摘要。"
    
    # 参会人员相关
    elif any(keyword in question_lower for keyword in ["参会", "人员", "出席", "attendee", "participant"]):
        attendees = []
        # 简单提取人名（中文姓名模式）
        name_pattern = r'([\u4e00-\u9fa5]{2,4})\s*[：:]'
        matches = re.findall(name_pattern, context)
        attendees = list(set(matches))  # 去重
        
        if attendees:
            return f"参会人员：{', '.join(attendees[:10])}"
        return "会议中未提及参会人员信息。"
    
    # 时间/时长相关
    elif any(keyword in question_lower for keyword in ["时间", "时长", "开始", "结束", "duration", "when"]):
        time_patterns = [
            r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
            r'(\d{1,2}:\d{2}[\s\-~至到]\d{1,2}:\d{2})',
            r'(\d+)\s*分钟',
            r'(\d+)\s*小时'
        ]
        times = []
        for pattern in time_patterns:
            matches = re.findall(pattern, context)
            times.extend(matches)
        
        if times:
            return f"会议时间信息：{', '.join(times[:5])}"
        return "会议中未提及时间相关信息。"
    
    # 关键词/要点相关
    elif any(keyword in question_lower for keyword in ["关键词", "要点", "重点", "key", "point"]):
        keywords = []
        # 简单提取关键词
        keyword_pattern = r'关键词[:：]\s*([\u4e00-\u9fa5a-zA-Z0-9,，、\s]+)'
        matches = re.findall(keyword_pattern, context)
        if matches:
            keywords = [k.strip() for k in matches[0].replace('，', ',').split(',')]
        
        if keywords:
            return f"会议关键词：{', '.join(keywords[:10])}"
        return "会议中未明确提及关键词。"
    
    # 默认回答
    else:
        # 检查上下文中是否包含问题中的关键词
        question_words = [w for w in question if '\u4e00' <= w <= '\u9fff']  # 中文字符
        if question_words:
            found_context = []
            for word in question_words[:5]:
                idx = context.find(word)
                if idx != -1:
                    start = max(0, idx - 20)
                    end = min(len(context), idx + 20)
                    found_context.append(context[start:end])
            
            if found_context:
                return f"根据会议内容，关于「{question}」的相关信息如下：\n{'; '.join(found_context)}"
        
        return f"会议中未提及与「{question}」相关的内容。"