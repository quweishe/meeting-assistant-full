"""
历史记录管理模块
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path


class HistoryManager:
    """会议历史记录管理器"""
    
    def __init__(self, data_dir="data/history"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.history_file = self.data_dir / "meetings.json"
        self._ensure_file()
    
    def _ensure_file(self):
        """确保历史记录文件存在"""
        if not self.history_file.exists():
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
    
    def _load_history(self) -> List[Dict]:
        """加载历史记录"""
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def _save_history(self, history: List[Dict]):
        """保存历史记录"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    
    def add_record(self, record: Dict) -> Dict:
        """添加一条历史记录"""
        history = self._load_history()
        
        new_record = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "title": record.get("title", f"会议_{datetime.now().strftime('%Y%m%d_%H%M%S')}"),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "duration": record.get("duration", 0),
            "attendees": record.get("attendees", []),
            "summary": record.get("summary", "")[:200],
            "transcript": record.get("transcript", ""),
            "action_items": record.get("action_items", []),
            "decisions": record.get("decisions", []),
            "keywords": record.get("keywords", []),
            "efficiency_score": record.get("efficiency_score", {}),
            "multi_dimension_summary": record.get("multi_dimension_summary", {}),
            "audio_filename": record.get("audio_filename", "")
        }
        
        history.insert(0, new_record)  # 最新的在前面
        self._save_history(history)
        
        return new_record
    
    def get_history(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """获取历史记录列表"""
        history = self._load_history()
        return history[offset:offset + limit]
    
    def get_record(self, record_id: str) -> Optional[Dict]:
        """获取单条历史记录详情"""
        history = self._load_history()
        for record in history:
            if record.get("id") == record_id:
                return record
        return None
    
    def delete_record(self, record_id: str) -> bool:
        """删除历史记录"""
        history = self._load_history()
        new_history = [r for r in history if r.get("id") != record_id]
        if len(new_history) != len(history):
            self._save_history(new_history)
            return True
        return False
    
    def clear_all(self) -> bool:
        """清空所有历史记录"""
        self._save_history([])
        return True
    
    def search_history(self, keyword: str) -> List[Dict]:
        """搜索历史记录"""
        history = self._load_history()
        keyword_lower = keyword.lower()
        results = []
        for record in history:
            if (keyword_lower in record.get("title", "").lower() or
                keyword_lower in record.get("summary", "").lower() or
                keyword_lower in " ".join(record.get("keywords", [])).lower()):
                results.append(record)
        return results