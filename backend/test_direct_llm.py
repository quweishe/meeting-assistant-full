#!/usr/bin/env python
# -*- coding: utf-8 -*-
import hashlib
import hmac
import base64
import json
import requests
from datetime import datetime, timezone
import os
import urllib.parse

# ========== 配置信息（使用控制台原始值）==========
APPID = "974d77c2"
API_KEY = "98eb25912ded7fc46663862596956225"
API_SECRET = "MjE0N2YzYTU2ZDNmZGI3OGYzOTQ0NDY3"  # 控制台显示的原始值
# ===============================================

class VoiceprintTester:
    def __init__(self):
        self.app_id = APPID
        self.api_key = API_KEY
        self.api_secret = API_SECRET
        self.base_url = "https://api.xf-yun.com/v1/private/s1aa729d0"
    
    def build_url(self):
        """构建带签名的URL"""
        # 1. RFC1123格式的GMT时间
        now = datetime.now(timezone.utc)
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 2. 解析URL
        parsed = urllib.parse.urlparse(self.base_url)
        host = parsed.netloc
        path = parsed.path
        
        # 3. 待签名字符串
        signature_origin = f"host: {host}\ndate: {date}\nPOST {path} HTTP/1.1"
        
        # 4. HMAC-SHA256加密
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature = base64.b64encode(signature_sha).decode('utf-8')
        
        # 5. Authorization头
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        
        # 6. 组装URL
        url = f"{self.base_url}?authorization={authorization}&host={host}&date={urllib.parse.quote(date)}"
        return url
    
    def create_group(self):
        """创建声纹组"""
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "createGroup",
                    "groupId": "meeting_assistant",
                    "groupName": "会议助手",
                    "groupInfo": "用于会议语音识别的声纹库"
                }
            }
        }
        
        url = self.build_url()
        headers = {"Content-Type": "application/json"}
        
        print(f"创建组 - 请求Body: {json.dumps(body, ensure_ascii=False)}")
        
        response = requests.post(url, headers=headers, json=body, timeout=10)
        print(f"响应: {response.text}")
        return response.json()
    
    def query_groups(self):
        """查询声纹组列表"""
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "queryGroupList",
                    "queryGroupListRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            }
        }
        
        url = self.build_url()
        headers = {"Content-Type": "application/json"}
        
        response = requests.post(url, headers=headers, json=body, timeout=10)
        print(f"查询组响应: {response.text}")
        return response.json()
    
    def query_features(self):
        """查询声纹特征列表"""
        body = {
            "header": {"app_id": self.app_id, "status": 3},
            "parameter": {
                "s1aa729d0": {
                    "func": "queryFeatureList",
                    "groupId": "meeting_assistant",
                    "queryFeatureListRes": {
                        "encoding": "utf8",
                        "compress": "raw",
                        "format": "json"
                    }
                }
            }
        }
        
        url = self.build_url()
        headers = {"Content-Type": "application/json"}
        
        response = requests.post(url, headers=headers, json=body, timeout=10)
        print(f"查询特征响应: {response.text}")
        return response.json()
    
    def add_voiceprint(self, audio_path, speaker_name):
        """注册声纹 - 修正版"""
        # 读取音频
        with open(audio_path, 'rb') as f:
            audio_data = f.read()
        
        print(f"音频大小: {len(audio_data)} 字节")
        
        # Base64编码音频
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        
        # 根据讯飞文档，正确的请求格式
        body = {
            "header": {
                "app_id": self.app_id,
                "status": 3
            },
            "parameter": {
                "s1aa729d0": {
                    "func": "createFeature",
                    "groupId": "meeting_assistant",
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
                    "encoding": "raw",
                    "sample_rate": 16000,
                    "channels": 1,
                    "bit_depth": 16,
                    "status": 3,
                    "audio": audio_base64
                }
            }
        }
        
        url = self.build_url()
        headers = {"Content-Type": "application/json"}
        
        response = requests.post(url, headers=headers, json=body, timeout=30)
        print(f"注册响应: {response.text}")
        return response.json()

def main():
    print("=" * 60)
    print("讯飞声纹识别API测试")
    print("=" * 60)
    print(f"API_SECRET: {API_SECRET[:20]}...")
    
    tester = VoiceprintTester()
    
    # 1. 测试查询接口（最简单的测试，验证签名是否正确）
    print("\n1. 测试查询声纹组列表...")
    try:
        result = tester.query_groups()
        if result.get("header", {}).get("code") == 0:
            print("✅ 签名验证通过！API连接正常")
        else:
            print(f"⚠️ 响应: {result}")
    except Exception as e:
        print(f"❌ 异常: {e}")
    
    # 2. 创建组（如果不存在）
    print("\n2. 创建声纹组...")
    try:
        result = tester.create_group()
        if result.get("header", {}).get("code") == 0:
            print("✅ 创建组成功")
        elif result.get("header", {}).get("code") == 23004:
            print("⚠️ 组已存在")
        else:
            print(f"⚠️ 创建组响应: {result}")
    except Exception as e:
        print(f"❌ 异常: {e}")
    
    # 3. 查询现有特征
    print("\n3. 查询现有声纹特征...")
    try:
        result = tester.query_features()
        if result.get("header", {}).get("code") == 0:
            print("✅ 查询成功")
            # 解码返回的数据
            payload = result.get("payload", {})
            data = payload.get("queryFeatureListRes", {})
            if data.get("text"):
                decoded = json.loads(base64.b64decode(data["text"]).decode('utf-8'))
                print(f"   现有说话人: {decoded}")
        else:
            print(f"⚠️ 查询响应: {result}")
    except Exception as e:
        print(f"❌ 异常: {e}")
    
    # 4. 注册声纹
    print("\n4. 注册声纹...")
    audio_file = "D:/1_16k_nosilence_norm.pcm"
    if os.path.exists(audio_file):
        result = tester.add_voiceprint(audio_file, "zhang_hang")
        if result.get("header", {}).get("code") == 0:
            print("✅ 注册成功！")
        else:
            print(f"❌ 注册失败: {result}")
    else:
        print(f"❌ 音频文件不存在: {audio_file}")
        print("   请先运行音频转换生成PCM文件")

if __name__ == "__main__":
    candidates = vpr.identify("D:/1_16k_nosilence_norm.pcm", top_k=1)
    print(f"识别结果: {candidates}")
    main()