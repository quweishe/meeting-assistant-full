#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
声纹识别测试脚本
"""
import os
import sys
# ========== 在这里直接设置环境变量 ==========
# 请替换为您的真实配置
os.environ['XF_APPID'] = '974d77c2'  # 您的APPID
os.environ['XF_API_KEY'] = '5a88b5b38c908b7d714786c8ee69489a'  # 您的APIKey
os.environ['XF_API_SECRET'] = 'MjE0N2YzYTU2ZDNmZGI3OGYzOTQ0NDY3'  # 您的APISecret
os.environ['XF_VPR_API_KEY'] = '98eb25912ded7fc46663862596956225'  # 您的声纹APIKey（请填写完整）
# =========================================

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.xunfei_voiceprint import XunfeiVoiceprint

def test_recognition():
    print("=" * 60)
    print("声纹识别测试")
    print("=" * 60)
    
    vpr = XunfeiVoiceprint()
    
    # 1. 查看已注册的说话人
    print("\n📋 已注册的说话人:")
    speakers = vpr.get_speaker_list()
    if speakers:
        for s in speakers:
            print(f"   - {s}")
    else:
        print("   (空)")
        print("   请先运行注册脚本添加说话人")
        return
    
    # 2. 测试音频文件
    test_audio = "D:/1_16k_nosilence_norm.pcm"
    
    if not os.path.exists(test_audio):
        print(f"\n❌ 测试音频不存在: {test_audio}")
        print("   请修改 test_audio 路径")
        return
    
    print(f"\n🎤 测试音频: {test_audio}")
    
    # 3. 识别
    print("\n🔍 正在识别...")
    candidates = vpr.identify(test_audio, top_k=3)
    
    if candidates:
        print("\n✅ 识别结果:")
        for i, (name, score) in enumerate(candidates, 1):
            status = "✅ 匹配" if score > 0.5 else "⚠️ 低置信度"
            print(f"   {i}. {name} (置信度: {score:.4f}) {status}")
    else:
        print("\n❌ 未识别到任何说话人")
        print("   可能原因:")
        print("   - 声纹库为空")
        print("   - 音频质量太差")
        print("   - 说话人未注册")
    
    # 4. 如果识别结果置信度低，分析音频
    if candidates and candidates[0][1] < 0.5:
        print("\n💡 提示: 置信度较低，建议:")
        print("   - 使用更清晰的音频（减少背景噪音）")
        print("   - 确保注册和识别使用同一人的声音")
        print("   - 注册时使用更长（3-5秒）的音频")

if __name__ == "__main__":
    test_recognition()