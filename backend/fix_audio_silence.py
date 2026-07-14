#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
裁剪音频开头的静音
"""
import numpy as np
import os

def remove_leading_silence(pcm_path, output_path=None, threshold=100):
    """移除开头的静音"""
    
    if output_path is None:
        base = os.path.splitext(pcm_path)[0]
        output_path = f"{base}_nosilence.pcm"
    
    # 读取音频
    with open(pcm_path, 'rb') as f:
        audio_data = f.read()
    
    # 转换为int16数组
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    
    print(f"原始音频: {len(audio_array)} 采样点, 时长: {len(audio_array)/16000:.2f}秒")
    
    # 找到第一个超过阈值的采样点
    start_idx = 0
    for i, sample in enumerate(audio_array):
        if abs(sample) > threshold:
            start_idx = i
            break
    
    print(f"跳过开头静音: {start_idx} 个采样点 ({start_idx/16000:.3f}秒)")
    
    # 裁剪
    trimmed_array = audio_array[start_idx:]
    
    # 保存
    with open(output_path, 'wb') as f:
        f.write(trimmed_array.tobytes())
    
    print(f"裁剪后: {len(trimmed_array)} 采样点, 时长: {len(trimmed_array)/16000:.2f}秒")
    print(f"保存到: {output_path}")
    
    # 验证新文件开头
    with open(output_path, 'rb') as f:
        first_bytes = f.read(20)
    print(f"新文件前20字节: {first_bytes.hex()[:40]}...")
    
    return output_path

def normalize_audio(pcm_path, output_path=None):
    """归一化音频（增大音量）"""
    
    if output_path is None:
        base = os.path.splitext(pcm_path)[0]
        output_path = f"{base}_norm.pcm"
    
    with open(pcm_path, 'rb') as f:
        audio_data = f.read()
    
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    
    # 找到最大振幅
    max_amp = np.max(np.abs(audio_array))
    target_amp = 20000  # 目标振幅
    
    if max_amp > 0:
        gain = target_amp / max_amp
        gain = min(gain, 3)  # 最多放大3倍
        print(f"原始最大振幅: {max_amp}, 增益: {gain:.2f}x")
        
        # 应用增益
        normalized = (audio_array * gain).astype(np.int16)
        
        # 保存
        with open(output_path, 'wb') as f:
            f.write(normalized.tobytes())
        
        print(f"归一化后最大振幅: {np.max(np.abs(normalized))}")
        print(f"保存到: {output_path}")
        return output_path
    
    return pcm_path

if __name__ == "__main__":
    pcm_file = "D:/1_16k.pcm"
    
    print("=" * 50)
    print("音频修复工具")
    print("=" * 50)
    
    # 1. 移除开头静音
    print("\n步骤1: 移除开头静音...")
    nosilence_file = remove_leading_silence(pcm_file, threshold=100)
    
    # 2. 归一化音量
    print("\n步骤2: 归一化音量...")
    normalized_file = normalize_audio(nosilence_file)
    
    print("\n" + "=" * 50)
    print(f"✅ 修复完成!")
    print(f"修复后文件: {normalized_file}")
    print("\n请使用这个文件重新注册")