# backend/app/core/voiceprint.py
import numpy as np
import chromadb 
from resemblyzer import VoiceEncoder, preprocess_wav
from datetime import datetime


class VoiceprintManager:
    """声纹管理器"""
    
    def __init__(self):
        self.encoder = VoiceEncoder()  # 声纹编码器
        self.vector_db = chromadb.Client()  # 向量数据库
        self.speaker_profiles = {}  # 说话人档案
    
    def extract_voiceprint(self, audio_path: str, speaker_segments: list) -> np.ndarray:
        """从音频中提取声纹特征"""
        wav = preprocess_wav(audio_path)
        # 对每个说话片段提取声纹
        embeddings = []
        for seg in speaker_segments:
            segment = wav[int(seg['start']*16000):int(seg['end']*16000)]
            embedding = self.encoder.embed_utterance(segment)
            embeddings.append(embedding)
        # 取平均作为该说话人的声纹
        return np.mean(embeddings, axis=0)
    
    def register_speaker(self, speaker_name: str, voiceprint: np.ndarray, context: dict):
        """注册说话人"""
        self.speaker_profiles[speaker_name] = {
            'voiceprint': voiceprint,
            'history': [context],
            'first_seen': datetime.now(),
            'meetings': []
        }
        # 存入向量数据库
        self.vector_db.add(
            ids=[speaker_name],
            embeddings=[voiceprint.tolist()],
            metadatas=[context]
        )
    
    def identify_speaker(self, voiceprint: np.ndarray, threshold=0.75) -> str:
        """识别说话人"""
        # 在向量数据库中搜索最相似的声纹
        results = self.vector_db.query(
            query_embeddings=[voiceprint.tolist()],
            n_results=1
        )
        if results['distances'][0][0] < (1 - threshold):
            return results['ids'][0][0]
        return None
    
    def get_speaker_context(self, speaker_name: str) -> dict:
        """获取说话人的历史上下文"""
        profile = self.speaker_profiles.get(speaker_name, {})
        return {
            'name': speaker_name,
            'history_tasks': profile.get('history', []),
            'total_meetings': len(profile.get('meetings', [])),
            'last_seen': profile.get('last_seen')
        }
    # 在生成会议纪要时，自动关联历史上下文
    def enhance_with_history(transcript: str, speaker_name: str) -> str:
        context = voiceprint_manager.get_speaker_context(speaker_name)
        if context.get('history_tasks'):
            prompt = f"""
            以下是{speaker_name}在本次会议中的发言。
            他之前负责的任务有：{context['history_tasks']}
            
            请分析：
            1. 他本次发言是否与之前任务相关？
            2. 如果有，是什么关系？（进度更新/问题反馈/完成汇报）
            
            发言内容：{transcript}
            """
            return call_llm(prompt)
        return transcript