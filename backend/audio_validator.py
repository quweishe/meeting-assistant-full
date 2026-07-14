#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
讯飞声纹API音频验证工具
使用方法: python audio_validator.py
"""

import os
import numpy as np

def validate_xunfei_audio(audio_path):
    """严格按照讯飞要求验证音频"""
    
    print(f"\n🔍 验证音频: {audio_path}")
    print("=" * 50)
    
    # 1. 检查文件
    if not os.path.exists(audio_path):
        print(f"   ❌ 文件不存在")
        return False
    
    file_size = os.path.getsize(audio_path)
    print(f"   文件大小: {file_size} 字节")
    
    # 2. 检查是否是PCM文件
    if not audio_path.endswith('.pcm'):
        print(f"   ⚠️ 文件扩展名不是.pcm，但继续分析...")
    
    # 3. 检查数据长度（必须是偶数，16bit）
    if file_size % 2 != 0:
        print(f"   ❌ 数据长度不是偶数（{file_size}），不是有效的16bit PCM")
        return False
    else:
        print(f"   ✅ 数据长度正确（偶数）")
    
    # 4. 计算时长（16kHz, 16bit = 32000字节/秒）
    duration = file_size / 32000
    print(f"   时长: {duration:.2f} 秒")
    
    if duration < 1.0:
        print(f"   ❌ 时长太短（需要至少1秒）")
        return False
    elif duration > 30:
        print(f"   ⚠️ 时长太长（建议3-10秒）")
    else:
        print(f"   ✅ 时长合适")
    
    # 5. 读取并分析音频数据
    with open(audio_path, 'rb') as f:
        audio_data = f.read()
    
    # 转换为int16数组
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    
    # 6. 统计信息
    max_amp = np.max(np.abs(audio_array))
    mean_amp = np.mean(np.abs(audio_array))
    rms = np.sqrt(np.mean(audio_array**2))
    
    print(f"\n   音量统计:")
    print(f"   最大振幅: {max_amp}")
    print(f"   平均振幅: {mean_amp:.0f}")
    print(f"   RMS: {rms:.0f}")
    
    # 7. 检查是否全是静音
    if max_amp == 0:
        print(f"   ❌ 完全静音")
        return False
    elif max_amp < 100:
        print(f"   ❌ 振幅太小（{max_amp}），可能是静音或音量极低")
        return False
    elif max_amp < 500:
        print(f"   ⚠️ 音量偏低，建议增大音量")
    elif max_amp < 1000:
        print(f"   ⚠️ 音量适中偏低")
    elif max_amp < 5000:
        print(f"   ✅ 音量正常")
    else:
        print(f"   ✅ 音量充足")
    
    # 8. 检查静音比例
    silence_threshold = 100
    silence_samples = np.sum(np.abs(audio_array) < silence_threshold)
    silence_ratio = silence_samples / len(audio_array)
    print(f"\n   静音统计:")
    print(f"   静音阈值: {silence_threshold}")
    print(f"   静音比例: {silence_ratio*100:.1f}%")
    
    if silence_ratio > 0.8:
        print(f"   ⚠️ 静音比例过高 (>80%)")
    elif silence_ratio > 0.5:
        print(f"   ⚠️ 静音比例偏高 (>50%)")
    else:
        print(f"   ✅ 静音比例正常")
    
    # 9. 检查过零率（判断是否有语音）
    zero_crossings = np.sum(np.abs(np.diff(np.sign(audio_array))) > 0)
    zcr = zero_crossings / len(audio_array)
    print(f"\n   语音特征:")
    print(f"   过零率: {zcr:.4f}")
    
    if zcr < 0.01:
        print(f"   ⚠️ 过零率过低，可能没有语音内容或只有纯音")
    elif zcr < 0.02:
        print(f"   ⚠️ 过零率偏低，可能是浊音较多")
    elif zcr < 0.1:
        print(f"   ✅ 过零率正常")
    else:
        print(f"   ✅ 过零率较高，可能有清音或噪声")
    
    # 10. 最终判断
    print("\n" + "=" * 50)
    print("最终判断:")
    
    issues = []
    if max_amp < 500:
        issues.append("音量过低")
    if duration < 1.0:
        issues.append("时长太短")
    if silence_ratio > 0.5:
        issues.append("静音过多")
    
    if issues:
        print(f"   ❌ 存在问题: {', '.join(issues)}")
        print(f"   建议: 重新录制清晰、音量适中的音频")
        return False
    else:
        print(f"   ✅ 音频格式符合要求")
        return True

def fix_audio_gain(pcm_path, output_path=None):
    """修复音频增益（增大音量）"""
    if output_path is None:
        base_name = os.path.splitext(pcm_path)[0]
        output_path = f"{base_name}_gain.pcm"
    
    print(f"\n🔧 修复音频增益...")
    
    with open(pcm_path, 'rb') as f:
        audio_data = f.read()
    
    audio_array = np.frombuffer(audio_data, dtype=np.int16)
    
    # 计算增益系数
    max_amp = np.max(np.abs(audio_array))
    if max_amp > 0 and max_amp < 1000:
        # 目标振幅: 3000
        gain = 3000 / max_amp
        gain = min(gain, 5)  # 最多放大5倍
        print(f"   原始最大振幅: {max_amp}")
        print(f"   应用增益: {gain:.1f}x")
        
        # 应用增益
        audio_array = (audio_array * gain).astype(np.int16)
        
        # 防止溢出
        audio_array = np.clip(audio_array, -32768, 32767)
        
        # 保存
        with open(output_path, 'wb') as f:
            f.write(audio_array.tobytes())
        
        print(f"   修复后最大振幅: {np.max(np.abs(audio_array))}")
        print(f"   保存到: {output_path}")
        return output_path
    else:
        print(f"   音量已足够，无需增益")
        return pcm_path

def main():
    print("=" * 60)
    print("讯飞声纹API音频验证工具")
    print("=" * 60)
    
    while True:
        print("\n请选择:")
        print("1. 验证音频文件")
        print("2. 退出")
        
        choice = input("\n请输入选项 (1/2): ").strip()
        
        if choice == "1":
            audio_path = input("请输入音频文件路径: ").strip()
            
            # 去除引号（如果复制路径时带了引号）
            audio_path = audio_path.strip('"').strip("'")
            
            if not os.path.exists(audio_path):
                print(f"❌ 文件不存在: {audio_path}")
                print("请检查路径是否正确")
                continue
            
            # 验证
            is_valid = validate_xunfei_audio(audio_path)
            
            # 如果不合格，询问是否修复
            if not is_valid and audio_path.endswith('.pcm'):
                print("\n是否尝试修复音频？(y/n): ", end="")
                fix_choice = input().strip().lower()
                if fix_choice == 'y':
                    fixed_file = fix_audio_gain(audio_path)
                    print("\n修复后重新验证:")
                    validate_xunfei_audio(fixed_file)
                    
                    print(f"\n修复后的文件: {fixed_file}")
                    print("可以使用这个文件重新注册")
        
        elif choice == "2":
            print("再见!")
            break
        else:
            print("无效选项")

def quick_test():
    """快速测试 - 直接指定文件路径"""
    # 在这里直接修改为您要测试的文件路径
    test_file = "D:/1_16k.pcm"  # <--- 修改这里
    
    if os.path.exists(test_file):
        print("快速测试模式")
        is_valid = validate_xunfei_audio(test_file)
        
        if not is_valid and test_file.endswith('.pcm'):
            print("\n尝试修复...")
            fixed_file = fix_audio_gain(test_file)
            print("\n修复后:")
            validate_xunfei_audio(fixed_file)
    else:
        print(f"文件不存在: {test_file}")
        print("请修改 quick_test() 函数中的文件路径")
        print("或使用主菜单模式")

if __name__ == "__main__":
    # 方式1: 快速测试（修改上面的路径）
    # quick_test()
    
    # 方式2: 交互模式（推荐）
    main()