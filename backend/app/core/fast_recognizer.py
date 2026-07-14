# backend/app/core/fast_recognizer.py
"""
讯飞极速语音转写 WebAPI
接口地址：
- 小文件上传: https://upload-ost-api.xfyun.cn/file/upload
- 创建任务: https://ost-api.xfyun.cn/v2/ost/pro_create
- 查询任务: https://ost-api.xfyun.cn/v2/ost/query
"""
import hashlib
import hmac
import base64
import json
import time
import os
import requests
from datetime import datetime
from typing import Optional, Dict, List
from urllib.parse import urlparse


class FastRecognizer:
    """极速语音转写 - WebAPI模式"""
    
    UPLOAD_URL = "https://upload-ost-api.xfyun.cn/file/upload"
    CREATE_URL = "https://ost-api.xfyun.cn/v2/ost/pro_create"
    QUERY_URL = "https://ost-api.xfyun.cn/v2/ost/query"
    
    def __init__(self, app_id: str = None, api_key: str = None, api_secret: str = None):
        """初始化，优先使用传入参数，其次从环境变量读取"""
        self.app_id = app_id or os.getenv("XF_APPID")
        self.api_key = api_key or os.getenv("XF_API_KEY")
        self.api_secret = api_secret or os.getenv("XF_API_SECRET")
        
        if not all([self.app_id, self.api_key, self.api_secret]):
            missing = []
            if not self.app_id: missing.append("XF_APPID")
            if not self.api_key: missing.append("XF_API_KEY")
            if not self.api_secret: missing.append("XF_API_SECRET")
            raise ValueError(f"缺少讯飞配置: {', '.join(missing)}")
        
        print(f"[FastRecognizer] 初始化 - AppID: {self.app_id}")
    
    def _get_rfc1123_date(self) -> str:
        """获取RFC1123格式的UTC时间"""
        dt = datetime.utcnow()
        weekday = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][dt.weekday()]
        month = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                 "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][dt.month - 1]
        return f"{weekday}, {dt.day:02d} {month} {dt.year} {dt.hour:02d}:{dt.minute:02d}:{dt.second:02d} GMT"
    
    def _build_digest(self, body: str = "") -> str:
        """计算body的SHA256摘要"""
        sha256 = hashlib.sha256(body.encode('utf-8')).digest()
        return f"SHA-256={base64.b64encode(sha256).decode('utf-8')}"
    
    def _build_signature(self, host: str, date: str, http_method: str,
                         request_uri: str, digest: str) -> str:
        """构建HMAC-SHA256签名"""
        signature_origin = (
            f"host: {host}\n"
            f"date: {date}\n"
            f"{http_method} {request_uri} HTTP/1.1\n"
            f"digest: {digest}"
        )
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        return base64.b64encode(signature_sha).decode('utf-8')
    
    def _build_authorization(self, host: str, date: str,
                             request_uri: str, digest: str) -> str:
        """构建Authorization头"""
        signature = self._build_signature(host, date, "POST", request_uri, digest)
        return (
            f'api_key="{self.api_key}", '
            f'algorithm="hmac-sha256", '
            f'headers="host date request-line digest", '
            f'signature="{signature}"'
        )
    
    def _build_headers(self, url: str, body: str = "") -> Dict:
        """构建完整的请求头"""
        parsed = urlparse(url)
        host = parsed.netloc
        path = parsed.path
        date = self._get_rfc1123_date()
        digest = self._build_digest(body)
        authorization = self._build_authorization(host, date, path, digest)
        
        return {
            "Host": host,
            "Date": date,
            "Digest": digest,
            "Authorization": authorization,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    def upload_file(self, file_path: str) -> Optional[str]:
        """上传音频文件，获取audio_url"""
        print(f"[FastRecognizer] 上传文件: {file_path}")
        
        if not os.path.exists(file_path):
            print(f"[ERROR] 文件不存在: {file_path}")
            return None
        
        try:
            parsed = urlparse(self.UPLOAD_URL)
            host = parsed.netloc
            path = parsed.path
            date = self._get_rfc1123_date()
            empty_body = ""
            digest = self._build_digest(empty_body)
            authorization = self._build_authorization(host, date, path, digest)
            
            headers = {
                "Host": host,
                "Date": date,
                "Digest": digest,
                "Authorization": authorization,
            }
            
            with open(file_path, 'rb') as f:
                files = {
                    'data': (os.path.basename(file_path), f, 'audio/wav'),
                }
                data = {
                    'app_id': self.app_id,
                    'request_id': str(int(time.time() * 1000))
                }
                
                response = requests.post(
                    self.UPLOAD_URL,
                    files=files,
                    data=data,
                    headers=headers,
                    timeout=60
                )
            
            result = response.json()
            print(f"[FastRecognizer] 上传响应: code={result.get('code')}")
            
            if result.get("code") == 0:
                audio_url = result.get("data", {}).get("url")
                print(f"[FastRecognizer] 上传成功")
                return audio_url
            else:
                print(f"[ERROR] 上传失败: {result.get('message')}")
                return None
                
        except Exception as e:
            print(f"[ERROR] 上传异常: {e}")
            return None
    
    def create_task(self, audio_url: str, **kwargs) -> Optional[str]:
        """创建转写任务"""
        print(f"[FastRecognizer] 创建任务")
        
        business = {
            "request_id": str(int(time.time() * 1000)),
            "language": kwargs.get("language", "zh_cn"),
            "domain": "pro_ost_ed",
            "accent": kwargs.get("accent", "mandarin"),
        }
        
        if kwargs.get("speaker_num"):
            business["speaker_num"] = kwargs["speaker_num"]
        
        body_dict = {
            "common": {"app_id": self.app_id},
            "business": business,
            "data": {
                "audio_url": audio_url,
                "audio_src": "http",
                "format": "audio/L16;rate=16000",
                "encoding": "raw"
            }
        }
        
        body = json.dumps(body_dict)
        headers = self._build_headers(self.CREATE_URL, body)
        
        try:
            response = requests.post(self.CREATE_URL, data=body, headers=headers, timeout=30)
            result = response.json()
            
            if result.get("code") == 0:
                task_id = result.get("data", {}).get("task_id")
                print(f"[FastRecognizer] 任务创建成功: {task_id}")
                return task_id
            else:
                print(f"[ERROR] 创建任务失败: {result.get('message')}")
                return None
        except Exception as e:
            print(f"[ERROR] 创建任务异常: {e}")
            return None
    
    def query_task(self, task_id: str) -> Optional[Dict]:
        """查询任务状态和结果"""
        body_dict = {
            "common": {"app_id": self.app_id},
            "business": {"task_id": task_id}
        }
        
        body = json.dumps(body_dict)
        headers = self._build_headers(self.QUERY_URL, body)
        
        try:
            response = requests.post(self.QUERY_URL, data=body, headers=headers, timeout=30)
            result = response.json()
            
            if result.get("code") == 0:
                return result.get("data", {})
            else:
                print(f"[ERROR] 查询失败: {result.get('message')}")
                return None
        except Exception as e:
            print(f"[ERROR] 查询异常: {e}")
            return None
    
    def parse_result(self, result_data: Dict) -> str:
        """解析转写结果，提取完整文本"""
        if not result_data:
            return ""
        
        result = result_data.get("result", {})
        lattice = result.get("lattice", [])
        
        transcript_parts = []
        for segment in lattice:
            json_1best = segment.get("json_1best", {})
            st = json_1best.get("st", {})
            rt_list = st.get("rt", [])
            
            for rt in rt_list:
                ws_list = rt.get("ws", [])
                for ws in ws_list:
                    cw_list = ws.get("cw", [])
                    for cw in cw_list:
                        word = cw.get("w", "")
                        if word:
                            transcript_parts.append(word)
        
        return "".join(transcript_parts)
    
    def parse_result_with_segments(self, result_data: Dict) -> List[Dict]:
        """解析带时间戳和说话人的分段结果"""
        if not result_data:
            return []
        
        result = result_data.get("result", {})
        lattice = result.get("lattice", [])
        
        segments = []
        for segment in lattice:
            speaker = segment.get("spk", "未知")
            begin = int(segment.get("begin", 0))
            end = int(segment.get("end", 0))
            
            json_1best = segment.get("json_1best", {})
            st = json_1best.get("st", {})
            rt_list = st.get("rt", [])
            
            text_parts = []
            for rt in rt_list:
                ws_list = rt.get("ws", [])
                for ws in ws_list:
                    cw_list = ws.get("cw", [])
                    for cw in cw_list:
                        word = cw.get("w", "")
                        wp = cw.get("wp", "")
                        if wp not in ["p", "g"] and word:
                            text_parts.append(word)
            
            segments.append({
                "speaker": speaker,
                "start": begin,
                "end": end,
                "text": "".join(text_parts)
            })
        
        return segments
    
    def transcribe(self, audio_path: str, wait: bool = True,
                   poll_interval: float = 1.0, max_wait: int = 300) -> Dict:
        """完整转写流程"""
        print(f"\n{'='*50}")
        print(f"[FastRecognizer] 开始转写: {audio_path}")
        
        # 1. 上传
        audio_url = self.upload_file(audio_path)
        if not audio_url:
            return {"success": False, "error": "文件上传失败"}
        
        # 2. 创建任务
        task_id = self.create_task(audio_url)
        if not task_id:
            return {"success": False, "error": "创建任务失败"}
        
        if not wait:
            return {"success": True, "task_id": task_id, "message": "任务已创建"}
        
        # 3. 轮询等待
        print(f"[FastRecognizer] 等待转写完成...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            result_data = self.query_task(task_id)
            
            if result_data is None:
                return {"success": False, "error": "查询任务失败"}
            
            task_status = result_data.get("task_status", "1")
            
            if task_status in ["3", "4"]:
                text = self.parse_result(result_data)
                segments = self.parse_result_with_segments(result_data)
                
                print(f"[FastRecognizer] 转写完成! 文本长度: {len(text)}")
                return {
                    "success": True,
                    "text": text,
                    "segments": segments,
                    "task_id": task_id
                }
            elif task_status in ["1", "2"]:
                elapsed = int(time.time() - start_time)
                if elapsed % 5 == 0:
                    print(f"  处理中... (已等待 {elapsed}s)")
                time.sleep(poll_interval)
        
        return {"success": False, "error": f"转写超时 ({max_wait}s)"}
    
    def get_result_by_task_id(self, task_id: str) -> Dict:
        """通过task_id获取转写结果"""
        result_data = self.query_task(task_id)
        
        if result_data is None:
            return {"success": False, "error": "查询失败"}
        
        task_status = result_data.get("task_status", "1")
        
        if task_status in ["3", "4"]:
            text = self.parse_result(result_data)
            segments = self.parse_result_with_segments(result_data)
            return {
                "success": True,
                "text": text,
                "segments": segments,
                "task_id": task_id,
                "status": "completed"
            }
        else:
            status_map = {"1": "待处理", "2": "处理中"}
            return {
                "success": True,
                "task_id": task_id,
                "status": "processing",
                "task_status_desc": status_map.get(task_status, task_status)
            }