"""
任务状态管理器 - 解决页面刷新状态丢失问题
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import uuid


class TaskManager:
    """任务状态管理器 - 持久化任务状态"""
    
    def __init__(self, data_dir="data/tasks"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def create_task(self, audio_filename: str) -> str:
        """创建新任务"""
        task_id = str(uuid.uuid4())[:8]
        task_data = {
            "task_id": task_id,
            "audio_filename": audio_filename,
            "status": "uploading",  # uploading, processing, completed, failed
            "progress": 0,
            "current_step": "上传音频",
            "steps": {},
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "result": None,
            "error": None
        }
        self._save_task(task_id, task_data)
        return task_id
    
    def update_task(self, task_id: str, **kwargs):
        """更新任务状态"""
        task_data = self.get_task(task_id)
        if task_data:
            task_data.update(kwargs)
            task_data["updated_at"] = datetime.now().isoformat()
            self._save_task(task_id, task_data)
    
    def update_step(self, task_id: str, step_name: str, status: str, result: Dict = None):
        """更新单个步骤状态"""
        task_data = self.get_task(task_id)
        if task_data:
            if "steps" not in task_data:
                task_data["steps"] = {}
            task_data["steps"][step_name] = {
                "status": status,  # pending, running, success, failed, skipped
                "result": result,
                "completed_at": datetime.now().isoformat() if status in ["success", "failed", "skipped"] else None
            }
            
            # 更新整体进度
            self._update_overall_progress(task_data)
            
            task_data["updated_at"] = datetime.now().isoformat()
            self._save_task(task_id, task_data)
    
    def _update_overall_progress(self, task_data: Dict):
        """更新整体进度"""
        steps = task_data.get("steps", {})
        if not steps:
            return
        
        total_steps = len(steps)
        completed_steps = sum(1 for s in steps.values() if s.get("status") in ["success", "failed", "skipped"])
        
        if total_steps > 0:
            task_data["progress"] = int(completed_steps / total_steps * 100)
    
    def get_task(self, task_id: str) -> Optional[Dict]:
        """获取任务状态"""
        task_file = self.data_dir / f"{task_id}.json"
        if task_file.exists():
            with open(task_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def _save_task(self, task_id: str, task_data: Dict):
        """保存任务"""
        task_file = self.data_dir / f"{task_id}.json"
        with open(task_file, 'w', encoding='utf-8') as f:
            json.dump(task_data, f, ensure_ascii=False, indent=2)
    
    def get_all_tasks(self, limit: int = 50) -> list:
        """获取所有任务列表"""
        tasks = []
        for task_file in sorted(self.data_dir.glob("*.json"), reverse=True):
            with open(task_file, 'r', encoding='utf-8') as f:
                task = json.load(f)
                tasks.append({
                    "task_id": task.get("task_id"),
                    "audio_filename": task.get("audio_filename"),
                    "status": task.get("status"),
                    "progress": task.get("progress", 0),
                    "created_at": task.get("created_at"),
                    "has_result": task.get("result") is not None
                })
            if len(tasks) >= limit:
                break
        return tasks
    
    def delete_task(self, task_id: str) -> bool:
        """删除任务"""
        task_file = self.data_dir / f"{task_id}.json"
        if task_file.exists():
            task_file.unlink()
            return True
        return False