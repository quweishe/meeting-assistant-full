import os
import subprocess

# 指定 ffprobe 的完整路径
FFPROBE_PATH = r"C:\ffmpeg\bin\ffprobe.exe"

audio_file = r"D:\xiangmuAAA\meeting-assistant-full\backend\data\uploads\20260303_084700_1_16k.wav"

# 检查文件是否存在
print(f"文件存在: {os.path.exists(audio_file)}")
print(f"文件大小: {os.path.getsize(audio_file)} 字节")
print(f"文件路径: {audio_file}")

# 用 ffprobe 查看详细信息
cmd = [FFPROBE_PATH, '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams', audio_file]
print(f"执行命令: {' '.join(cmd)}")

try:
    result = subprocess.run(cmd, capture_output=True, text=True)
    print("命令执行成功！")
    print("音频详细信息:")
    print(result.stdout)
except Exception as e:
    print(f"执行失败: {e}")
    