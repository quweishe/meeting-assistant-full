import requests
import json

# 更新为8000端口
url = "http://localhost:8000/api/meeting/translate"
data = {
    "text": "会议主题是讨论项目进度",
    "source_lang": "zh",
    "target_lang": "en"
}

response = requests.post(url, json=data)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# Pretty print
if response.status_code == 200:
    result = response.json()
    print("\nParsed JSON:")
    print(f"  success: {result.get('success')}")
    print(f"  original: {result.get('original')}")
    print(f"  translated: {result.get('translated')}")
    print(f"  target_lang: {result.get('target_lang')}")