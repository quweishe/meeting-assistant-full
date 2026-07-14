#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
声纹识别完整功能测试脚本
测试功能：注册说话人、查询说话人列表、识别说话人、删除说话人
"""
import os
import sys
import time



# ========== 在这里直接设置环境变量 ==========
# 请根据您的实际配置填写
os.environ['XF_APPID'] = '974d77c2'
os.environ['XF_API_KEY'] = '5a88b5b38c908b7d714786c8ee69489a'
os.environ['XF_API_SECRET'] = 'MjE0N2YzYTU2ZDNmZGI3OGYzOTQ0NDY3'
os.environ['XF_VPR_API_KEY'] = '98eb25912ded7fc46663862596956225'
# ===========================================
# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.xunfei_voiceprint import XunfeiVoiceprint
from app.core.audio_processor import AudioProcessor


def print_section(title):
    """打印分隔标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_query_speakers(vpr):
    """测试查询说话人列表"""
    print_section("1. 查询说话人列表")
    
    try:
        speakers = vpr.get_speaker_list()
        if speakers:
            print(f"✅ 当前声纹库中有 {len(speakers)} 个说话人:")
            for i, s in enumerate(speakers, 1):
                print(f"   {i}. {s}")
        else:
            print("⚠️ 当前声纹库为空")
        return speakers
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return []


def test_register_speaker(vpr, audio_path, speaker_name):
    """测试注册说话人"""
    print_section(f"2. 注册说话人: {speaker_name}")
    
    # 检查音频文件
    if not os.path.exists(audio_path):
        print(f"❌ 音频文件不存在: {audio_path}")
        return False
    
    print(f"📁 音频文件: {audio_path}")
    
    # 转换音频格式（如果不是PCM）
    processor = AudioProcessor()
    pcm_file = processor.convert_for_xunfei(audio_path)
    
    if not os.path.exists(pcm_file):
        print(f"❌ 音频转换失败")
        return False
    
    print(f"✅ 音频已准备: {pcm_file}")
    file_size = os.path.getsize(pcm_file)
    print(f"   文件大小: {file_size} 字节 ({file_size/32000:.2f}秒)")
    
    # 如果已存在，先删除
    existing = vpr.get_speaker_list()
    if speaker_name in existing:
        print(f"⚠️ 说话人 '{speaker_name}' 已存在，先删除...")
        features = vpr.get_speaker_list_with_id()
        for f in features:
            if f['name'] == speaker_name:
                vpr.delete_voiceprint(f['feature_id'])
                print(f"   已删除旧特征: {f['feature_id']}")
        time.sleep(1)
    
    # 注册
    print(f"🔐 正在注册...")
    success = vpr.add_voiceprint(pcm_file, speaker_name)
    
    if success:
        print(f"✅ 说话人 '{speaker_name}' 注册成功!")
        
        # 验证注册结果
        speakers = vpr.get_speaker_list()
        print(f"   当前声纹库: {speakers}")
        return True
    else:
        print(f"❌ 注册失败")
        return False


def test_identify_speaker(vpr, audio_path, expected_speaker=None):
    """测试识别说话人"""
    print_section("3. 识别说话人")
    
    if not os.path.exists(audio_path):
        print(f"❌ 音频文件不存在: {audio_path}")
        return None
    
    print(f"📁 识别音频: {audio_path}")
    
    # 转换音频格式
    processor = AudioProcessor()
    pcm_file = processor.convert_for_xunfei(audio_path)
    
    if not os.path.exists(pcm_file):
        print(f"❌ 音频转换失败")
        return None
    
    print(f"🔍 正在识别...")
    candidates = vpr.identify(pcm_file, top_k=3)
    
    if candidates:
        print(f"\n✅ 识别结果 (Top {len(candidates)}):")
        for i, (name, score) in enumerate(candidates, 1):
            if score > 0.5:
                status = "✅ 高置信度"
            elif score > 0:
                status = "⚠️ 低置信度"
            else:
                status = "❌ 不匹配"
            print(f"   {i}. 说话人: {name}")
            print(f"      置信度: {score:.4f} {status}")
        
        # 如果有预期说话人，进行匹配检查
        if expected_speaker:
            top_name, top_score = candidates[0]
            if top_name == expected_speaker and top_score > 0.5:
                print(f"\n🎉 识别正确！匹配到预期说话人: {expected_speaker}")
            elif top_name == expected_speaker and top_score <= 0.5:
                print(f"\n⚠️ 匹配到预期说话人但置信度较低: {top_score:.4f}")
            else:
                print(f"\n❌ 识别结果与预期不符: 预期={expected_speaker}, 实际={top_name}")
        
        return candidates
    else:
        print("❌ 未识别到任何说话人")
        return []


def test_delete_all_speakers(vpr):
    """测试删除所有说话人"""
    print_section("4. 删除所有说话人")
    
    speakers = vpr.get_speaker_list()
    if not speakers:
        print("⚠️ 声纹库已为空")
        return True
    
    print(f"📋 将删除 {len(speakers)} 个说话人: {speakers}")
    
    features = vpr.get_speaker_list_with_id()
    for f in features:
        success = vpr.delete_voiceprint(f['feature_id'])
        if success:
            print(f"   ✅ 已删除: {f['name']} (ID: {f['feature_id']})")
        else:
            print(f"   ❌ 删除失败: {f['name']}")
        time.sleep(0.5)
    
    # 验证
    remaining = vpr.get_speaker_list()
    if not remaining:
        print("✅ 所有说话人已删除，声纹库为空")
        return True
    else:
        print(f"⚠️ 剩余说话人: {remaining}")
        return False


def test_identify_with_confidence_check(vpr, audio_path, expected_speaker, threshold=0.5):
    """测试识别并检查置信度"""
    print_section("5. 置信度检测")
    
    if not os.path.exists(audio_path):
        print(f"❌ 音频文件不存在: {audio_path}")
        return False
    
    processor = AudioProcessor()
    pcm_file = processor.convert_for_xunfei(audio_path)
    
    candidates = vpr.identify(pcm_file, top_k=1)
    
    if not candidates:
        print("❌ 未识别到说话人")
        return False
    
    name, score = candidates[0]
    print(f"   预期说话人: {expected_speaker}")
    print(f"   识别结果: {name}")
    print(f"   置信度: {score:.4f}")
    
    if name == expected_speaker and score >= threshold:
        print(f"   ✅ 置信度合格 ({score:.4f} >= {threshold})")
        return True
    elif name == expected_speaker and score < threshold:
        print(f"   ⚠️ 置信度偏低 ({score:.4f} < {threshold})")
        return False
    else:
        print(f"   ❌ 识别错误")
        return False


def main():
    """主测试流程"""
    print("=" * 60)
    print("  讯飞声纹识别 - 完整功能测试")
    print("=" * 60)
    
    # 配置测试参数
    test_audio = "D:/1_16k_nosilence_norm.pcm"  # 修复后的音频
    test_speaker = "zhang_hang"  # 使用拼音（避免中文）
    
    # 检查测试音频
    if not os.path.exists(test_audio):
        print(f"\n⚠️ 测试音频不存在: {test_audio}")
        print("   请先运行 audio_validator.py 准备测试音频")
        print("   或修改 test_audio 变量为正确的文件路径")
        return
    
    # 初始化
    try:
        vpr = XunfeiVoiceprint()
        print("\n✅ 声纹识别模块初始化成功")
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}")
        return
    
    # 显示菜单
    while True:
        print("\n" + "=" * 60)
        print("  请选择测试功能:")
        print("=" * 60)
        print("  1. 查询说话人列表")
        print("  2. 注册说话人")
        print("  3. 识别说话人")
        print("  4. 完整测试流程 (注册 -> 识别 -> 验证)")
        print("  5. 删除所有说话人")
        print("  6. 退出")
        print("=" * 60)
        
        choice = input("\n请输入选项 (1-6): ").strip()
        
        if choice == "1":
            test_query_speakers(vpr)
        
        elif choice == "2":
            name = input("请输入说话人姓名 (默认: zhang_hang): ").strip()
            if not name:
                name = "zhang_hang"
            audio = input(f"请输入音频文件路径 (默认: {test_audio}): ").strip()
            if not audio:
                audio = test_audio
            test_register_speaker(vpr, audio, name)
        
        elif choice == "3":
            audio = input(f"请输入音频文件路径 (默认: {test_audio}): ").strip()
            if not audio:
                audio = test_audio
            expected = input("请输入预期说话人 (可选，直接回车跳过): ").strip()
            if expected:
                test_identify_speaker(vpr, audio, expected)
            else:
                test_identify_speaker(vpr, audio)
        
        elif choice == "4":
            print_section("完整测试流程")
            print("步骤1: 清空声纹库")
            test_delete_all_speakers(vpr)
            
            print("\n步骤2: 注册说话人")
            success = test_register_speaker(vpr, test_audio, test_speaker)
            
            if success:
                print("\n步骤3: 验证注册结果")
                speakers = test_query_speakers(vpr)
                
                print("\n步骤4: 识别测试")
                test_identify_speaker(vpr, test_audio, test_speaker)
                
                print("\n步骤5: 置信度检测")
                test_identify_with_confidence_check(vpr, test_audio, test_speaker, threshold=0.5)
            
            print_section("测试完成")
        
        elif choice == "5":
            confirm = input("确认删除所有说话人？(y/n): ").strip().lower()
            if confirm == 'y':
                test_delete_all_speakers(vpr)
            else:
                print("已取消")
        
        elif choice == "6":
            print("\n再见!")
            break
        
        else:
            print("无效选项，请重新输入")


if __name__ == "__main__":
    main()