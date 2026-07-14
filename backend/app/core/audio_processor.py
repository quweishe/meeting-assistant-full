"""
音频处理 - 讯飞API格式转换
"""
import os
import subprocess
from pathlib import Path
from datetime import datetime
from pydub import AudioSegment

# 直接指定 ffmpeg 路径
FFMPEG_PATH = r"C:\\ffmpeg\bin\\ffmpeg.exe"

AudioSegment.converter = FFMPEG_PATH


class AudioProcessor:
    """音频处理器 - 专为讯飞API优化"""
    
    def __init__(self, upload_dir="data/uploads"):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self._check_ffmpeg()
    
    def _check_ffmpeg(self):
        """检查 ffmpeg 是否可用"""
        try:
            if os.path.exists(FFMPEG_PATH):
                result = subprocess.run([FFMPEG_PATH, '-version'], 
                                      capture_output=True, 
                                      text=True)
                if result.returncode == 0:
                    print(f"[OK] ffmpeg found: {FFMPEG_PATH}")
                else:
                    print("[FAIL] ffmpeg execution failed")
            else:
                print(f"[FAIL] ffmpeg not found: {FFMPEG_PATH}")
        except Exception as e:
            print(f"[FAIL] ffmpeg check failed: {e}")
    
    async def save_audio(self, file) -> str:
        """保存上传的音频"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{file.filename}"
        file_path = self.upload_dir / filename
        
        content = await file.read()
        with open(file_path, 'wb') as f:
            f.write(content)
        
        print(f"[SAVE] File saved: {file_path}")
        
        if filename.endswith('.pcm'):
            print("[INFO] PCM file, skipping conversion")
            return str(file_path)
        
        return str(file_path)
    
    def convert_for_xunfei(self, audio_path):
        """转换为讯飞要求的格式 - 优化版"""
        try:
            print(f"[CONVERT] Starting audio conversion: {audio_path}")
            
            # 如果是 PCM 文件，直接返回
            if audio_path.endswith('.pcm'):
                print("[INFO] PCM file, no conversion needed")
                return audio_path
            
            # 检查文件是否存在
            if not os.path.exists(audio_path):
                raise Exception(f"文件不存在: {audio_path}")
            
            # 生成输出文件路径
            output_path = audio_path.rsplit('.', 1)[0] + '_16k.pcm'
            
            # 使用 ffmpeg 转换 - 严格按照讯飞要求
            cmd = [
                FFMPEG_PATH, '-y',
                '-i', audio_path,
                '-acodec', 'pcm_s16le',     # 16bit PCM
                '-ar', '16000',              # 16kHz采样率
                '-ac', '1',                  # 单声道
                '-f', 's16le',               # raw PCM格式
                '-map', '0:a',               # 只取音频流
                '-vn',                       # 不要视频
                output_path
            ]
            
            print(f"执行命令: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                file_size = os.path.getsize(output_path)
                duration = file_size / 32000
                print(f"[OK] Conversion successful: {output_path}")
                print(f"   File size: {file_size} bytes")
                print(f"   Audio duration: {duration:.2f} seconds")
                
                # 验证音频质量
                self._validate_pcm(output_path)
                
                return output_path
            else:
                print(f"[FAIL] Conversion failed: {result.stderr}")
                return audio_path
                
        except Exception as e:
            print(f"[FAIL] Conversion failed: {e}")
            return audio_path
    
    def _validate_pcm(self, pcm_path: str):
        """验证PCM文件质量"""
        try:
            import numpy as np
            
            with open(pcm_path, 'rb') as f:
                audio_data = f.read()
            
            # 检查数据长度
            if len(audio_data) % 2 != 0:
                print(f"   [WARN] Data length is not even")
                return
            
            # 转换为numpy数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            max_amp = np.max(np.abs(audio_array))
            avg_amp = np.mean(np.abs(audio_array))
            
            print(f"   Max amplitude: {max_amp}")
            print(f"   Avg amplitude: {avg_amp:.0f}")
            
            if max_amp < 100:
                print(f"   [ERROR] Audio amplitude too low, possibly silent")
            elif max_amp < 1000:
                print(f"   [WARN] Audio volume is low")
            else:
                print(f"   [OK] Audio quality is good")
                
        except Exception as e:
            print(f"   验证失败: {e}")
    
    def get_audio_info(self, audio_path: str) -> dict:
        """获取音频信息"""
        try:
            if not os.path.exists(audio_path):
                raise Exception(f"文件不存在: {audio_path}")
            
            # 使用 ffmpeg 获取音频信息
            cmd = [FFMPEG_PATH, '-i', audio_path]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # 解析时长
            import re
            duration_match = re.search(r"Duration: (\d{2}):(\d{2}):(\d{2}\.\d+)", result.stderr)
            if duration_match:
                hours = int(duration_match.group(1))
                minutes = int(duration_match.group(2))
                seconds = float(duration_match.group(3))
                duration = hours * 3600 + minutes * 60 + seconds
            else:
                duration = 0
            
            return {
                'duration': duration,
                'channels': 1,
                'frame_rate': 16000
            }
            
        except Exception as e:
            print(f"获取音频信息失败: {e}")
            return {
                'duration': 0,
                'channels': 0,
                'frame_rate': 0
            }