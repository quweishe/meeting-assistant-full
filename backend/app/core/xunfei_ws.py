
#讯飞语音识别 - WebSocket版本（基于bg阈值判断）

import hashlib
import hmac
import base64
import json
import time
import threading
import websocket
from urllib.parse import quote
import os
import re

class XunfeiWSRecognizer:
    """讯飞语音识别 - WebSocket版本"""
    
    def __init__(self, app_id, api_key, api_secret):
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.result_text = ""
        self.recognized = False
        self.ws = None
        self.handshake_done = False
        self.final_results = {}
        print(f"初始化讯飞WebSocket识别器 - APPID: {app_id}")
    
    def transcribe(self, audio_path):
        """语音转文字"""
        print(f"开始识别音频: {audio_path}")
        
        base_url = "ws://rtasr.xfyun.cn/v1/ws"
        ts = str(int(time.time()))
        
        tt = (self.app_id + ts).encode('utf-8')
        md5 = hashlib.md5()
        md5.update(tt)
        baseString = md5.hexdigest()
        baseString = bytes(baseString, encoding='utf-8')
        
        apiKey = self.api_key.encode('utf-8')
        signa = hmac.new(apiKey, baseString, hashlib.sha1).digest()
        signa = base64.b64encode(signa)
        signa = str(signa, 'utf-8')
        
        url = (base_url + 
               "?appid=" + self.app_id + 
               "&ts=" + ts + 
               "&signa=" + quote(signa) +
               "&vad_eos=2000" +
               "&vad_mdn=2" +
               "&speech_noise=1" +
               "&engLangType=4")
        
        print(f"连接URL: {url}")
        
        try:
            self.ws = websocket.create_connection(url)
            print("WebSocket连接成功")
        except Exception as e:
            raise Exception(f"连接失败: {e}")
        
        self.result_text = ""
        self.recognized = False
        self.handshake_done = False
        self.final_results = {}
        trecv = threading.Thread(target=self._recv)
        trecv.daemon = True
        trecv.start()
        
        timeout = 5
        while not self.handshake_done and timeout > 0:
            time.sleep(0.5)
            timeout -= 0.5
        
        if not self.handshake_done:
            self.close()
            raise Exception("握手失败")
        
        try:
            self._send_audio(audio_path)
        except Exception as e:
            self.close()
            raise Exception(f"发送音频失败: {e}")
        
        timeout = 60
        no_progress_count = 0
        
        while not self.recognized and timeout > 0:
            time.sleep(1)
            timeout -= 1
            no_progress_count += 1
            if no_progress_count >= 10:
                print("10秒无新结果，识别结束")
                break
        
        self.close()
        
        if self.result_text:
            print(f" 识别成功，共 {len(self.result_text)} 字符")
            return self.result_text
        else:
            raise Exception("识别超时或失败")
    
    def _send_audio(self, file_path):
        """发送音频数据"""
        print(f"开始发送音频: {file_path}")
        
        with open(file_path, 'rb') as f:
            audio_data = f.read()
        
        total_bytes = len(audio_data)
        print(f"音频总大小: {total_bytes} 字节")
        
        chunk_size = 1280
        bytes_sent = 0
        for i in range(0, total_bytes, chunk_size):
            chunk = audio_data[i:i+chunk_size]
            self.ws.send(chunk, websocket.ABNF.OPCODE_BINARY)
            bytes_sent += len(chunk)
            time.sleep(0.04)
        
        print(f"音频数据发送完成，共发送 {bytes_sent} 字节")
        time.sleep(1)
        
        end_tag = "{\"end\": true}"
        self.ws.send(end_tag, websocket.ABNF.OPCODE_TEXT)
        print("结束标志发送完成")
    
    def _recv(self):
        """
        接收识别结果 - 基于bg阈值判断
        """
        try:
            print("接收线程启动 - 基于bg阈值判断")
            
            # 存储所有已完成的句子
            all_sentences = []
            # 当前正在构建的句子
            current_sentence = ""
            # 上一个句子的开始时间
            last_bg = None
            # bg变化阈值（毫秒），超过这个值才认为是新句子
            BG_THRESHOLD = 500  # 0.5秒
            
            while self.ws and self.ws.connected:
                result = self.ws.recv()
                if isinstance(result, bytes):
                    result = result.decode('utf-8')
                
                if not result:
                    break
                
                result_dict = json.loads(result)
                
                if result_dict.get("action") == "started":
                    self.handshake_done = True
                    continue
                
                if result_dict.get("action") == "result":
                    data_str = result_dict.get("data", "")
                    if not data_str:
                        continue
                    
                    try:
                        data_json = json.loads(data_str)
                        st_info = data_json.get('cn', {}).get('st', {})
                        result_type = st_info.get('type')
                        current_bg = st_info.get('bg')
                        
                        # 提取当前结果的所有文字
                        current_text_parts = []
                        for rt in st_info.get('rt', []):
                            for ws_item in rt.get('ws', []):
                                for cw in ws_item.get('cw', []):
                                    word = cw.get('w', '')
                                    if word:
                                        current_text_parts.append(word)
                        current_full_text = ''.join(current_text_parts)
                        
                        if not current_full_text:
                            continue
                        
                        # 只处理最终结果
                        if result_type == "0" and current_bg is not None:
                            # 判断是否为新句子
                            is_new_sentence = False
                            
                            if last_bg is None:
                                is_new_sentence = True
                            else:
                                # bg 变化超过阈值，认为是新句子
                                bg_diff = abs(int(current_bg) - int(last_bg))
                                if bg_diff > BG_THRESHOLD:
                                    is_new_sentence = True
                                    print(f"bg变化 {bg_diff}ms，触发新句子")
                            
                            if is_new_sentence:
                                # 保存上一个句子
                                if current_sentence:
                                    all_sentences.append(current_sentence)
                                    print(f"句子 {len(all_sentences)}: {current_sentence}")
                                
                                # 开始新句子
                                current_sentence = current_full_text
                                last_bg = current_bg
                            else:
                                # 同一个句子的更新，用更长的结果替换
                                if len(current_full_text) > len(current_sentence):
                                    current_sentence = current_full_text
                            
                            # 更新最终结果
                            self.result_text = ''.join(all_sentences) + current_sentence
                            # 只在内容变化时打印
                            if hasattr(self, '_last_print') and self._last_print != self.result_text:
                                print(f"当前结果: {self.result_text}")
                            self._last_print = self.result_text
                        
                    except Exception as e:
                        print(f"处理结果异常: {e}")
                
                elif result_dict.get("action") == "error":
                    print(f"错误: {result_dict}")
                    self.recognized = True
                    break
                
                elif result_dict.get("action") == "finish":
                    # 保存最后一个句子
                    if current_sentence:
                        all_sentences.append(current_sentence)
                        print(f"最后句子 {len(all_sentences)}: {current_sentence}")
                        self.result_text = ''.join(all_sentences)
                    self.recognized = True
                    break
                
        except websocket.WebSocketConnectionClosedException:
            pass
        except Exception as e:
            print(f"接收线程异常: {e}")
    
    def close(self):
        """关闭连接"""
        if self.ws:
            try:
                self.ws.close()
            except:
                pass