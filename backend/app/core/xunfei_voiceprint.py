"""
讯飞声纹识别API - 调用官方接口（使用独立的APIKey）
"""
import hashlib
import hmac
import base64
import json
import time
import urllib.parse
import tempfile
import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import os
import re


class XunfeiVoiceprint:
    """讯飞声纹识别API封装"""
    
    def __init__(self):
        # 声纹识别专用配置（与语音转写不同）
        self.app_id = os.getenv("XF_APPID")
        self.api_key = os.getenv("XF_VPR_API_KEY")
        self.api_secret = os.getenv("XF_API_SECRET")
        
        if not all([self.app_id, self.api_key, self.api_secret]):
            missing = []
            if not self.app_id: missing.append("XF_APPID")
            if not self.api_key: missing.append("XF_VPR_API_KEY")
            if not self.api_secret: missing.append("XF_API_SECRET")
            raise ValueError(f"缺少声纹识别配置: {', '.join(missing)}")
        
        # 声纹库名称
        self.default_group = "meeting_assistant"
        self.base_url = "https://api.xf-yun.com/v1/private/s1aa729d0"
    
    def _build_url(self) -> str:
        """构建带签名的URL - 官方推荐方法"""
        # 修复：使用 datetime.utcnow() 而不是 datetime.datetime.utcnow()
        date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 1. 解析URL，获取host和path
        parsed_url = urllib.parse.urlparse(self.base_url)
        host = parsed_url.netloc
        path = parsed_url.path
        
        # 2. 构建待签名字符串
        signature_origin = f"host: {host}\ndate: {date}\nPOST {path} HTTP/1.1"
        
        # 3. 使用 api_secret 进行 HMAC-SHA256 加密
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature = base64.b64encode(signature_sha).decode('utf-8')
        
        # 4. 构建 Authorization 头
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        
        # 5. 组装最终URL
        url = f"{self.base_url}?authorization={authorization}&host={host}&date={urllib.parse.quote(date)}"
        return url

    def create_group(self) -> bool:
        """创建声纹特征库"""
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "createGroup",
                    "groupId": self.default_group,
                    "groupName": "会议助手声纹库",
                    "groupInfo": "用于会议助手系统的声纹特征库",
                    "createGroupRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            }
        }
        
        headers = {"Content-Type": "application/json"}
        url = self._build_url()
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=10)
            result = response.json()
            print(f"创建声纹库响应: {result}")
            return result.get("header", {}).get("code") == 0
        except Exception as e:
            print(f"创建声纹库异常: {e}")
            return False
    
    def _sanitize_feature_id(self, name: str) -> str:
        """转换 featureId，只保留字母数字下划线"""
        feature_id = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        feature_id = feature_id.strip('_')
        if not feature_id:
            feature_id = f"speaker_{int(time.time())}"
        return feature_id
    
    def add_voiceprint(self, audio_path: str, speaker_name: str) -> bool:
        """添加声纹特征（注册说话人）"""
        self.create_group()
        
        feature_id = self._sanitize_feature_id(speaker_name)
        print(f"注册说话人: {speaker_name} -> featureId: {feature_id}")
        
        # 转换音频格式为讯飞要求的格式：16kHz, 单声道, 16bit PCM
        try:
            from pydub import AudioSegment
            
            audio = AudioSegment.from_file(audio_path)
            print(f"原始音频信息: {audio.frame_rate}Hz, {audio.channels}通道, {audio.sample_width*8}bit")
            
            # 转换为要求的格式
            audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            print(f"转换后音频信息: {audio.frame_rate}Hz, {audio.channels}通道, {audio.sample_width*8}bit")
            
            # 导出为 PCM 原始数据
            pcm_data = audio.raw_data
            print(f"PCM数据长度: {len(pcm_data)} 字节")
            
            audio_base64 = base64.b64encode(pcm_data).decode('utf-8')
            
        except Exception as e:
            print(f"音频转换失败: {e}")
            # 如果转换失败，尝试直接读取文件（用于已经是正确格式的PCM文件）
            try:
                with open(audio_path, 'rb') as f:
                    audio_data = f.read()
                audio_base64 = base64.b64encode(audio_data).decode('utf-8')
                print(f"直接读取文件，长度: {len(audio_data)} 字节")
            except:
                print(f"读取文件也失败")
                return False
        
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "createFeature",
                    "groupId": self.default_group,
                    "featureId": feature_id,
                    "featureInfo": speaker_name,
                    "createFeatureRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            },
            "payload": {
                "resource": {
                    "encoding": "raw",  # 必须是 raw，不能是 lame
                    "sample_rate": 16000,
                    "channels": 1,
                    "bit_depth": 16,
                    "status": 3,
                    "audio": audio_base64
                }
            }
        }
        
        headers = {"Content-Type": "application/json"}
        url = self._build_url()
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=30)
            result = response.json()
            print(f"Registration response: {result}")
            
            if result.get("header", {}).get("code") == 0:
                print(f"[OK] Speaker '{speaker_name}' registered successfully")
                return True
            else:
                print(f"[FAIL] Registration failed: {result}")
                # 打印更详细的错误信息
                if result.get("header", {}).get("message"):
                    print(f"错误信息: {result['header']['message']}")
                return False
        except Exception as e:
            print(f"Registration exception: {e}")
            return False
    
    def identify(self, audio_path: str, top_k: int = 3, top_n: int = None) -> List[Tuple[str, float]]:
        """特征比对1:N（识别说话人）"""
        if top_n is not None:
            top_k = top_n
        
        self.create_group()
        
        # 确保音频是PCM格式
        temp_pcm = None
        if not audio_path.endswith('.pcm'):
            print(f"转换音频格式: {audio_path}")
            from pydub import AudioSegment
            audio = AudioSegment.from_file(audio_path)
            audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            
            # 保存为临时PCM文件
            temp_pcm = tempfile.NamedTemporaryFile(suffix='.pcm', delete=False)
            audio.export(temp_pcm.name, format="raw")
            audio_path = temp_pcm.name
        
        with open(audio_path, "rb") as f:
            audio_bytes = f.read()
        
        # 验证音频数据有效性
        if len(audio_bytes) < 3200:
            print(f"警告: 音频片段太短 ({len(audio_bytes)} 字节)，可能无法识别")
            return []
        
        # 确保数据长度是偶数（16bit对齐）
        if len(audio_bytes) % 2 != 0:
            audio_bytes = audio_bytes[:-1]
        
        body = {
            "header": {
                "app_id": self.app_id,
                "status": 3
            },
            "parameter": {
                "s1aa729d0": {
                    "func": "searchFea",
                    "groupId": self.default_group,
                    "topK": top_k,
                    "searchFeaRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            },
            "payload": {
                "resource": {
                    "encoding": "raw",
                    "sample_rate": 16000,
                    "channels": 1,
                    "bit_depth": 16,
                    "status": 3,
                    "audio": str(base64.b64encode(audio_bytes), 'UTF-8')
                }
            }
        }
        
        headers = {"Content-Type": "application/json"}
        url = self._build_url()
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=30)
            result = response.json()
            print(f"识别响应: {result}")
            
            if result.get("header", {}).get("code") == 0:
                payload = result.get("payload", {})
                data = payload.get("searchFeaRes", {})
                if data:
                    text = data.get("text", "")
                    if text:
                        decoded = json.loads(base64.b64decode(text).decode('utf-8'))
                        candidates = []
                        for item in decoded.get("scoreList", []):
                            feature_id = item.get("featureId", "未知")
                            score = float(item.get("score", 0))
                            candidates.append((feature_id, score))
                        return candidates
            return []
        except Exception as e:
            print(f"识别异常: {e}")
            return []
        finally:
            # 清理临时文件
            if temp_pcm and os.path.exists(temp_pcm.name):
                try:
                    os.unlink(temp_pcm.name)
                except:
                    pass
    
    def query_features(self) -> List[str]:
        """查询声纹特征列表（返回 featureInfo，即原始中文名）"""
        items = self.get_speaker_list_with_id()
        return [item["name"] for item in items]
    
    def get_speaker_list_with_id(self) -> List[Dict]:
        """获取说话人列表（包含中文名和 featureId）"""
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "queryFeatureList",
                    "groupId": self.default_group,
                    "queryFeatureListRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            }
        }
        
        headers = {"Content-Type": "application/json"}
        url = self._build_url()
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=10)
            result = response.json()
            
            if result.get("header", {}).get("code") == 0:
                payload = result.get("payload", {})
                data = payload.get("queryFeatureListRes", {})
                if data:
                    text = data.get("text", "")
                    if text:
                        decoded = json.loads(base64.b64decode(text).decode('utf-8'))
                        return [
                            {
                                "name": item.get("featureInfo", ""),
                                "feature_id": item.get("featureId", "")
                            }
                            for item in decoded
                        ]
            return []
        except Exception as e:
            print(f"查询异常: {e}")
            return []

    def validate_audio_format(self, audio_path: str) -> bool:
        """验证音频是否符合讯飞要求"""
        try:
            from pydub import AudioSegment
            
            if not os.path.exists(audio_path):
                print(f"文件不存在: {audio_path}")
                return False
            
            audio = AudioSegment.from_file(audio_path)
            
            info = {
                "frame_rate": audio.frame_rate,
                "channels": audio.channels,
                "sample_width": audio.sample_width,
                "duration": len(audio) / 1000
            }
            print(f"Audio info: {info}")
            
            if audio.frame_rate != 16000:
                print(f"[FAIL] Sample rate error: {audio.frame_rate}Hz, need 16000Hz")
                return False
            
            if audio.channels != 1:
                print(f"[FAIL] Channel count error: {audio.channels}, need mono (1)")
                return False
            
            if audio.sample_width != 2:
                print(f"[FAIL] Bit depth error: {audio.sample_width*8}bit, need 16bit")
                return False
            
            print("[OK] Audio format validated")
            return True
            
        except Exception as e:
            print(f"验证失败: {e}")
            return False
    
    def get_speaker_list(self) -> List[str]:
        """获取说话人名称列表"""
        items = self.get_speaker_list_with_id()
        return [item["name"] for item in items]
    
    def delete_voiceprint(self, feature_id: str) -> bool:
        """删除声纹特征"""
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "deleteFeature",
                    "groupId": self.default_group,
                    "featureId": feature_id,
                    "deleteFeatureRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            }
        }
        
        headers = {"Content-Type": "application/json"}
        url = self._build_url()
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=10)
            result = response.json()
            return result.get("header", {}).get("code") == 0
        except Exception as e:
            print(f"删除异常: {e}")
            return False