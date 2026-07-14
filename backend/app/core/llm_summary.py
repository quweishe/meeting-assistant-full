"""
使用讯飞星火大模型生成多维度摘要 - WebSocket版
"""
import websocket
import hashlib
import hmac
import base64
import json
from datetime import datetime
from urllib.parse import urlencode
import os
from typing import Dict, List


class SparkLLM:
    """讯飞星火大模型 - WebSocket版"""
    
    def __init__(self):
        self.app_id = os.getenv("XF_APPID")
        self.api_key = os.getenv("XF_VPR_API_KEY")
        self.api_secret = os.getenv("XF_API_SECRET")
        
        if not all([self.app_id, self.api_key, self.api_secret]):
            raise ValueError("缺少星火大模型配置")
        
        # X2 地址（根据文档）
        self.ws_url = "wss://spark-api.xf-yun.com/x2"
        self.domain = "spark-x"  # 文档规定：X2 使用 spark-x
    
    def _get_auth_url(self) -> str:
        """生成带签名的 WebSocket URL"""
        date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        host = "spark-api.xf-yun.com"
        path = "/x2"
        
        signature_origin = f"host: {host}\ndate: {date}\nGET {path} HTTP/1.1"
        
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature = base64.b64encode(signature_sha).decode('utf-8')
        
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        
        params = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        
        return f"wss://{host}{path}?{urlencode(params)}"
    
    def chat(self, messages: List[Dict], temperature: float = 0.5, max_tokens: int = 4096) -> str:
        """调用星火大模型"""
        result = ""
        
        def on_message(ws, message):
            nonlocal result
            data = json.loads(message)
            code = data['header']['code']
            if code != 0:
                print(f'错误码: {code}, 信息: {data}')
                ws.close()
            else:
                choices = data["payload"]["choices"]
                status = choices["status"]
                content = choices["text"][0]["content"]
                result += content
                if status == 2:  # 最后一个结果
                    ws.close()
        
        def on_error(ws, error):
            print(f"WebSocket错误: {error}")
        
        def on_close(ws, close_status_code, close_msg):
            pass
        
        def on_open(ws):
            body = {
                "header": {
                    "app_id": self.app_id,
                    "uid": "meeting_assistant"
                },
                "parameter": {
                    "chat": {
                        "domain": self.domain,  # spark-x
                        "temperature": temperature,
                        "max_tokens": max_tokens
                    }
                },
                "payload": {
                    "message": {
                        "text": messages
                    }
                }
            }
            ws.send(json.dumps(body))
        
        ws_url = self._get_auth_url()
        
        ws = websocket.WebSocketApp(
            ws_url,
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close
        )
        
        ws.run_forever()
        return result
    
    def generate_multi_perspective_summary(self, transcript: str) -> Dict:
        """生成三个视角的摘要"""
        prompts = {
            "executive": f"""
你是一个专业的会议纪要助手。请从【老板/管理层视角】总结以下会议内容。

会议内容：
{transcript}

请按以下格式输出：
## 核心决策
## 风险预警
## 关键成果
## 下一步行动

要求：简洁明了，每条不超过50字。
""",
            "executor": f"""
你是一个专业的会议纪要助手。请从【执行者视角】总结以下会议内容。

会议内容：
{transcript}

请输出待办任务清单，格式：任务 | 负责人 | 优先级 | 截止时间
""",
            "recorder": f"""
你是一个专业的会议纪要助手。请从【记录员视角】整理以下会议内容。

会议内容：
{transcript}

请输出：参会人员、讨论要点、形成的决议、待办事项。
"""
        }
        
        results = {}
        for perspective, prompt in prompts.items():
            try:
                messages = [{"role": "user", "content": prompt}]
                summary = self.chat(messages, temperature=0.3)
                results[perspective] = summary
            except Exception as e:
                print(f"{perspective} 生成失败: {e}")
                results[perspective] = f"生成失败: {e}"
        
        return results