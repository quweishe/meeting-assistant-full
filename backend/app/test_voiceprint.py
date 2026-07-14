"""
声纹识别功能测试脚本
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(__file__))
from core.xunfei_voiceprint import XunfeiVoiceprint

# 测试音频文件路径（请修改为你的实际路径）
TEST_AUDIO = "D:\\3.mp3"  # 改为你的测试音频路径

vpr = XunfeiVoiceprint()

print("=" * 50)
print("1. 创建声纹库")
print("=" * 50)
result = vpr.create_group()
print(f"创建结果: {'成功' if result else '失败'}")

print("\n" + "=" * 50)
print("2. 查询已有特征")
print("=" * 50)
features = vpr.query_features()
print(f"已有特征: {features}")

print("\n" + "=" * 50)
print("3. 注册说话人")
print("=" * 50)
result = vpr.add_voiceprint(TEST_AUDIO, "zhangsan_001")
print(f"注册结果: {'成功' if result else '失败'}")

print("\n" + "=" * 50)
print("4. 再次查询特征")
print("=" * 50)
features = vpr.query_features()
print(f"已有特征: {features}")

print("\n" + "=" * 50)
print("5. 识别说话人")
print("=" * 50)
result = vpr.identify(TEST_AUDIO)
print(f"识别结果: {result}")

print("\n测试完成!")