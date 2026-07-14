#!/usr/bin/env python
# -*- coding: utf-8 -*-
import hashlib
import hmac
import base64
import json
import time
import requests
from datetime import datetime
import os
import re

class XunfeiVoiceprintFixed:
    """讯飞声纹识别API - 修复版"""
    
    def __init__(self):
        self.app_id = "974d77c2"
        self.api_key = "98eb25912ded7fc46663862596956225"
        self.api_secret = "MJE0N2YzYTU2ZDNmZGIGYzOTQ0NDY3"
        self.default_group = "meeting_assistant"
        self.base_url = "https://api.xf-yun.com/v1/private/s1aa729d0"
    
    def _build_url(self) -> str:
        """构建带签名的URL"""
        date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 解析URL
        from urllib.parse import urlparse, quote
        parsed = urlparse(self.base_url)
        host = parsed.netloc
        path = parsed.path
        
        # 构建签名
        signature_origin = f"host: {host}\ndate: {date}\nPOST {path} HTTP/1.1"
        
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature = base64.b64encode(signature_sha).decode('utf-8')
        
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        
        # 构建完整URL
        params = {
            "authorization": authorization,
            "host": host,
            "date": quote(date)
        }
        
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{self.base_url}?{query_string}"
    
    def add_voiceprint(self, audio_path: str, speaker_name: str) -> bool:
        """添加声纹特征 - 修复版"""
        
        # 读取音频
        with open(audio_path, 'rb') as f:
            audio_data = f.read()
        
        print(f"音频大小: {len(audio_data)} 字节")
        
        # 关键：确保使用 raw 编码
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "createFeature",
                    "groupId": self.default_group,
                    "featureId": speaker_name,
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
                    "encoding": "raw",      # 必须是 raw，不是 lame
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
        
        print(f"请求URL: {url[:100]}...")
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=30)
            result = response.json()
            print(f"响应: {result}")
            
            if result.get("header", {}).get("code") == 0:
                print(f"✅ 注册成功: {speaker_name}")
                return True
            else:
                error_code = result.get("header", {}).get("code")
                error_msg = result.get("header", {}).get("message")
                print(f"❌ 注册失败: code={error_code}, msg={error_msg}")
                return False
        except Exception as e:
            print(f"异常: {e}")
            return False
    
    def query_features(self):
        """查询声纹特征"""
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
            print(f"查询响应: {result}")
            return result
        except Exception as e:
            print(f"查询异常: {e}")
            return None

# 测试
if __name__ == "__main__":
    vpr = XunfeiVoiceprintFixed()
    
    # 测试查询
    print("测试查询声纹库...")
    vpr.query_features()
    
    # 测试注册
    print("\n测试注册...")
    pcm_file = "D:/1_16k_nosilence_norm.pcm"
    if os.path.exists(pcm_file):
        success = vpr.add_voiceprint(pcm_file, "张航")
        print(f"注册结果: {success}")
    else:
        print(f"文件不存在: {pcm_file}")