#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys
import base64
import json
import requests
import hashlib
import hmac
from datetime import datetime

# 配置
os.environ['XF_APPID'] = '974d77c2'
os.environ['XF_VPR_API_KEY'] = '98eb25912ded7fc46663862596956225'  # 填写完整
os.environ['XF_API_SECRET'] = 'MjE0N2YzYTU2ZDNmZGI3OGYzOTQ0NDY3'

APPID = os.getenv('XF_APPID')
API_KEY = os.getenv('XF_VPR_API_KEY')
API_SECRET = os.getenv('XF_API_SECRET')

def test_direct_register(pcm_path):
    """直接测试注册"""
    
    print(f"测试文件: {pcm_path}")
    
    # 读取音频
    with open(pcm_path, 'rb') as f:
        audio_data = f.read()
    
    print(f"音频大小: {len(audio_data)} 字节")
    
    # 检查前几个字节
    print(f"前20字节(hex): {audio_data[:20].hex()}")
    
    # 检查振幅
    import numpy as np
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    print(f"最大振幅: {np.max(np.abs(audio_array))}")
    
    # 构建请求
    audio_base64 = base64.b64encode(audio_data).decode('utf-8')
    
    body = {
        "header": {"app_id": APPID, "status": 3},
        "parameter": {
            "s1aa729d0": {
                "func": "createFeature",
                "groupId": "meeting_assistant",
                "featureId": "test_user",
                "featureInfo": "测试",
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
    
    print("\n发送请求...")
    print(f"请求body大小: {len(json.dumps(body))} 字节")
    
    # 这里需要正确的URL构建
    # 临时输出配置供检查
    print(f"\n配置检查:")
    print(f"APPID: {APPID}")
    print(f"API_KEY: {API_KEY[:20]}...")
    print(f"API_SECRET: {API_SECRET[:20]}...")
    
    print("\n请确保上述配置正确")

if __name__ == "__main__":
    pcm_file = "D:/1_16k_nosilence_norm.pcm"
    if os.path.exists(pcm_file):
        test_direct_register(pcm_file)
    else:
        print(f"文件不存在: {pcm_file}")