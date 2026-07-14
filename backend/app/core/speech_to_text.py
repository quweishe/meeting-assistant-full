"""
语音识别模块 - 集成讯飞语音转写 + 讯飞声纹识别
"""
import os
import re
from typing import List, Dict, Tuple
import tempfile
import numpy as np
from pydub import AudioSegment


class SpeechRecognizer:
    """语音识别器（讯飞语音转写 + 讯飞声纹识别）"""
    
    def __init__(self, engine="xunfei"):
        self.engine = engine
        self.voiceprint = None
        self.vpr_enabled = False
        
        print(f"初始化语音识别引擎: {engine}")
        
        if engine == "xunfei":
            try:
                from .xunfei_ws import XunfeiWSRecognizer
                
                self.app_id = os.getenv("XF_APPID")
                self.api_key = os.getenv("XF_API_KEY")
                self.api_secret = os.getenv("XF_API_SECRET")
                
                if not all([self.app_id, self.api_key, self.api_secret]):
                    missing = [k for k in ['XF_APPID', 'XF_API_KEY', 'XF_API_SECRET'] if not os.getenv(k)]
                    raise ValueError(f"缺少讯飞配置: {', '.join(missing)}")
                
                self.recognizer = XunfeiWSRecognizer(
                    app_id=self.app_id,
                    api_key=self.api_key,
                    api_secret=self.api_secret
                )
                
                # 初始化讯飞声纹识别
                try:
                    from .xunfei_voiceprint import XunfeiVoiceprint
                    self.voiceprint = XunfeiVoiceprint()
                    self.vpr_enabled = True
                    print("[OK] Xunfei voiceprint module loaded")
                except Exception as e:
                    print(f"[WARN] Voiceprint module load failed: {e}")
                    self.vpr_enabled = False
                
            except ImportError:
                raise ImportError("无法导入讯飞模块")
            except Exception as e:
                raise Exception(f"初始化失败: {e}")
        else:
            raise ValueError(f"不支持的引擎: {engine}")
    
    def transcribe(self, audio_path: str, language: str = "zh") -> Dict:
        """
        语音转文字 + 声纹识别说话人
        
        Returns:
            {
                'text': 完整文本（带说话人标签），
                'segments': [{'start':0, 'end':5, 'text':'...', 'speaker':'张三'}, ...],
                'speakers': ['张三', '李四', ...]
            }
        """
        try:
            print(f"处理音频: {audio_path}")
            
            # 1. 转换音频格式
            from .audio_processor import AudioProcessor
            audio_processor = AudioProcessor()
            converted_path = audio_processor.convert_for_xunfei(audio_path)
            
            if converted_path != audio_path:
                print(f"使用转换后的文件: {converted_path}")
                audio_path = converted_path
            
            # 2. 讯飞语音转写
            result_text = self.recognizer.transcribe(audio_path)
            
            # 3. 分割成片段
            segments = self._split_into_segments(result_text)
            
            # 4. 声纹识别说话人
            if self.vpr_enabled and self.voiceprint:
                try:
                    segments = self._identify_speakers_by_voiceprint(audio_path, segments)
                except Exception as e:
                    print(f"声纹识别失败，降级为文本识别: {e}")
                    segments = self._identify_speakers_from_text(segments)
            else:
                # 降级：从文本识别说话人
                segments = self._identify_speakers_from_text(segments)
            
            # 5. 提取说话人列表
            speakers = list(set([seg.get('speaker', '未知') for seg in segments]))
            
            # 6. 构建完整文本（带说话人标签）
            full_text = '\n'.join([f"{seg.get('speaker', '未知')}：{seg['text']}" for seg in segments])
            
            # 7. 清理临时文件
            if converted_path != audio_path and os.path.exists(converted_path):
                os.remove(converted_path)
            
            return {
                'text': full_text,
                'segments': segments,
                'speakers': speakers,
                'language': language
            }
            
        except Exception as e:
            print(f"识别失败: {e}")
            raise Exception(f"语音识别失败: {e}")
    
    def _split_into_segments(self, text: str) -> List[Dict]:
        """将文本按句子分割成片段"""
        sentences = re.split(r'([。！？；\n])', text)
        
        segments = []
        current_text = ""
        current_start = 0
        
        for i, part in enumerate(sentences):
            current_text += part
            if part in ['。', '！', '？', '；', '\n'] or i == len(sentences) - 1:
                if current_text.strip():
                    segments.append({
                        'start': current_start,
                        'end': current_start + max(len(current_text) / 5, 1),
                        'text': current_text.strip()
                    })
                    current_start += max(len(current_text) / 5, 1)
                    current_text = ""
        
        return segments
    
    def _extract_audio_segment(self, audio_path: str, start: float, end: float) -> str:
        """提取音频片段 - 返回PCM格式临时文件路径"""
        try:
            # 计算时长
            duration = end - start
            if duration <= 0:
                duration = 2.0
            if duration < 0.5:
                duration = 0.5
            
            print(f"提取音频: start={start:.2f}s, duration={duration:.2f}s")
            
            # 判断是否为 PCM 文件
            if audio_path.endswith('.pcm'):
                # PCM 文件：16kHz, 16bit, 单声道 => 每秒 32000 字节
                sample_rate = 16000
                bytes_per_second = 32000
                start_byte = int(start * bytes_per_second)
                duration_bytes = int(duration * bytes_per_second)
                
                # 确保字节数是偶数（16bit 需要）
                if duration_bytes % 2 != 0:
                    duration_bytes += 1
                
                with open(audio_path, 'rb') as f:
                    f.seek(start_byte)
                    audio_data = f.read(duration_bytes)
                
                # 确保数据长度是偶数
                if len(audio_data) % 2 != 0:
                    audio_data = audio_data[:-1]
                
                if len(audio_data) == 0:
                    print(f"警告: 读取的音频数据为空")
                    return None
                
                # 转换为 numpy 数组
                audio_array = np.frombuffer(audio_data, dtype=np.int16)
                
                # 创建 AudioSegment
                segment = AudioSegment(
                    audio_array.tobytes(),
                    frame_rate=sample_rate,
                    sample_width=2,
                    channels=1
                )
            else:
                # 非 PCM 文件，正常加载
                audio = AudioSegment.from_file(audio_path)
                start_ms = int(start * 1000)
                end_ms = int((start + duration) * 1000)
                
                if end_ms > len(audio):
                    end_ms = len(audio)
                if start_ms >= len(audio):
                    print(f"警告: start 超出音频长度")
                    return None
                
                segment = audio[start_ms:end_ms]
                segment = segment.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            
            # 保存为 RAW PCM 格式
            temp_file = tempfile.NamedTemporaryFile(suffix='.pcm', delete=False)
            segment.export(temp_file.name, format="raw")
            temp_file.close()
            
            file_size = os.path.getsize(temp_file.name)
            print(f"临时音频已保存: {temp_file.name}, 大小: {file_size} 字节")
            
            return temp_file.name
            
        except Exception as e:
            print(f"提取音频片段失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _identify_speakers_by_voiceprint(self, audio_path: str, segments: List[Dict]) -> List[Dict]:
        """使用讯飞声纹API识别每个片段的说话人"""
        result = []
        last_speaker = None
        last_segment = None
        
        # 检查声纹库中是否有注册的说话人
        try:
            existing_speakers = self.voiceprint.get_speaker_list()
            print(f"当前声纹库中的说话人: {existing_speakers}")
            
            # 如果声纹库为空，自动注册第一个说话人
            if not existing_speakers and segments:
                print("[WARN] Voiceprint library is empty, auto-registering first speaker...")
                
                first_seg = segments[0]
                start = first_seg.get('start', 0)
                end = first_seg.get('end', start + 3)
                
                duration = end - start
                if duration < 2.0:
                    end = start + 2.0
                    print(f"Adjusted segment duration: {duration}s -> 2.0s")
                
                temp_audio = self._extract_audio_segment(audio_path, start, end)
                
                if temp_audio:
                    default_speaker = "Speaker1"
                    success = self.voiceprint.add_voiceprint(temp_audio, default_speaker)
                    
                    if os.path.exists(temp_audio):
                        try:
                            os.remove(temp_audio)
                        except:
                            pass
                    
                    if success:
                        print(f"[OK] Auto-registered speaker: {default_speaker}")
                    else:
                        print(f"[WARN] Auto-registration failed")
        except Exception as e:
            print(f"检查声纹库异常: {e}")
        
        # 逐个识别片段
        for i, seg in enumerate(segments):
            start = seg.get('start', 0)
            end = seg.get('end', start + 2)
            
            duration = end - start
            if duration < 0.5:
                duration = 0.5
                end = start + 0.5
            
            temp_audio = self._extract_audio_segment(audio_path, start, end)
            
            speaker_name = f"发言人{i+1}"
            confidence = 0
            
            if temp_audio:
                try:
                    candidates = self.voiceprint.identify(temp_audio, top_k=1)
                    if candidates:
                        candidate_name, score = candidates[0]
                        if score > 0.5:
                            speaker_name = candidate_name
                            confidence = score
                            print(f"[OK] Segment {i+1}: identified as {speaker_name} (confidence: {confidence:.2f})")
                        else:
                            if last_speaker:
                                speaker_name = last_speaker
                                print(f"[WARN] Segment {i+1}: low confidence ({score:.2f}), inheriting previous speaker: {speaker_name}")
                    else:
                        if last_speaker:
                            speaker_name = last_speaker
                            print(f"[WARN] Segment {i+1}: inheriting previous speaker: {speaker_name}")
                except Exception as e:
                    print(f"声纹识别失败: {e}")
                    if last_speaker:
                        speaker_name = last_speaker
                finally:
                    if os.path.exists(temp_audio):
                        os.remove(temp_audio)
            else:
                if last_speaker:
                    speaker_name = last_speaker
                    print(f"[WARN] Segment {i+1}: audio extraction failed, inheriting previous speaker: {speaker_name}")
            
            # 合并连续相同说话人的片段
            if last_speaker == speaker_name and last_segment:
                last_segment['end'] = end
                last_segment['text'] += seg['text']
            else:
                if last_segment:
                    result.append(last_segment)
                seg['speaker'] = speaker_name
                seg['confidence'] = confidence
                last_segment = seg.copy()
                last_speaker = speaker_name
        
        if last_segment:
            result.append(last_segment)
        
        return result
    
    def _identify_speakers_from_text(self, segments: List[Dict]) -> List[Dict]:
        """从文本中识别说话人（降级方案）"""
        current_speaker = "发言人"
        
        for seg in segments:
            text = seg['text']
            match = re.match(r'^([^：:]{1,6})[：:]', text)
            if match:
                current_speaker = match.group(1).strip()
                seg['text'] = re.sub(r'^[^：:]*[：:]', '', text).strip()
            seg['speaker'] = current_speaker
        
        return segments
    
    def register_speaker(self, name: str, audio_path: str, segment: Dict = None) -> bool:
        """注册说话人（训练声纹）"""
        if not self.vpr_enabled:
            print("声纹模块未启用")
            return False
        
        if segment:
            temp_audio = self._extract_audio_segment(
                audio_path, segment['start'], segment['end']
            )
            if temp_audio:
                result = self.voiceprint.add_voiceprint(temp_audio, name)
                os.remove(temp_audio)
                return result
        else:
            return self.voiceprint.add_voiceprint(audio_path, name)
        
        return False