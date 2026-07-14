#实时语言转写 appid
import base64
import hashlib
import json
import time
import requests
import os

class XunfeiRecognizer:
    def __init__(self, app_id, api_key, api_secret):
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        print(f"讯飞实时语音转写APPID: {app_id}")
    
    def transcribe(self, audio_path):
        print(f"开始识别音频: {audio_path}")
        
        # 1. 检查文件是否存在
        if not os.path.exists(audio_path):
            raise Exception(f"音频文件不存在: {audio_path}")
        
        # 2. 读取音频文件
        with open(audio_path, 'rb') as f:
            audio_data = f.read()
        
        print(f"音频大小: {len(audio_data)} 字节")
        
        # 3. 构建请求参数 - 实时语音转写参数
        cur_time = str(int(time.time()))
        
        # 业务参数 - 根据实时语音转写文档
        param = {
            "language": "zh_cn",
            "accent": "mandarin",
            "domain": "iat",
            "vad_eos": 2000,
            "speech_noise_threshold": 0.8,
            "nbest": 1
        }
        
        # 参数base64编码
        param_str = json.dumps(param)
        param_base64 = base64.b64encode(param_str.encode('utf-8')).decode('utf-8')
        
        # 4. 计算签名
        signa = self._get_signature(cur_time, param_base64)
        
        # 5. 发送请求 - 使用实时语音转写地址
        url = "http://rtasr.xfyun.cn/v1/audio"
        headers = {
            "X-Appid": self.app_id,
            "X-CurTime": cur_time,
            "X-Param": param_base64,
            "X-CheckSum": signa,
            "Content-Type": "audio/mp3"
        }
        
        print(f"请求参数: {param}")
        print(f"签名: {signa}")
        
        response = requests.post(url, headers=headers, data=audio_data)
        
        # 6. 处理响应
        if response.status_code == 200:
            result = response.json()
            print(f"讯飞响应: {result}")
            
            if result.get('ok') == 0:
                return result.get('data', '')
            else:
                error_msg = result.get('err_msg', '未知错误')
                error_code = result.get('ok', -1)
                raise Exception(f"讯飞识别失败: {error_msg} (code: {error_code})")
        else:
            raise Exception(f"请求失败: HTTP {response.status_code}")
    
    def _get_signature(self, cur_time, param_base64):

        # 签名格式：md5(api_key + cur_time + param_base64)
        signa_str = self.api_key + cur_time + param_base64
        signa = hashlib.md5(signa_str.encode('utf-8')).hexdigest()
        return signa