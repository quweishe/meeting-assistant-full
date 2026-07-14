#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
录制用于声纹注册的高质量音频
"""

import pyaudio
import wave
import numpy as np
import os

def record_for_voiceprint(duration=3, filename="voiceprint_sample.wav"):
    """录制符合讯飞声纹API要求的音频"""
    
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    
    p = pyaudio.PyAudio()
    
    print("=" * 50)
    print("声纹注册音频录制")
    print("=" * 50)
    print(f"要求: {duration}秒清晰语音，环境安静")
    print("请用正常音量说话，不要太大或太小")
    input("\n按 Enter 开始录音...")
    
    stream = p.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)
    
    print("[RECORDING] Recording... Please speak")
    frames = []
    
    for i in range(0, int(RATE / CHUNK * duration)):
        data = stream.read(CHUNK)
        frames.append(data)
        # 显示进度
        if i % 10 == 0:
            print(".", end="", flush=True)
    
    print("\n✅ 录音完成")
    
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    # 保存为WAV文件
    wf = wave.open(filename, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(frames))
    wf.close()
    
    file_size = os.path.getsize(filename)
    print(f"\n已保存: {filename}")
    print(f"文件大小: {file_size} 字节 ({file_size/32000:.2f}秒)")
    
    return filename

def convert_to_pcm(wav_path):
    """转换为纯净PCM格式"""
    from pydub import AudioSegment
    
    # 加载并标准化
    audio = AudioSegment.from_wav(wav_path)
    audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
    
    # 增加音量（如果太轻）
    if audio.dBFS < -20:
        audio = audio.apply_gain(10)
        print("音量较低，已自动增益")
    
    # 导出为raw PCM
    pcm_path = wav_path.replace('.wav', '.pcm')
    audio.export(pcm_path, format="raw")
    
    print(f"已转换为PCM: {pcm_path}")
    print(f"PCM大小: {os.path.getsize(pcm_path)} 字节")
    
    return pcm_path

if __name__ == "__main__":
    # 录制3秒音频
    wav_file = record_for_voiceprint(duration=3, filename="zhanghang_voiceprint.wav")
    
    # 转换为PCM
    pcm_file = convert_to_pcm(wav_file)
    
    print(f"\n✅ 准备就绪!")
    print(f"PCM文件: {pcm_file}")
    print("\n现在可以使用这个文件注册:")
    print(f"  python test_direct_llm.py --audio {pcm_file}")