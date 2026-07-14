"""
Full workflow test: Audio -> Speech Recognition -> All Innovation Features
"""
import sys
import os
import requests

sys.path.insert(0, os.path.dirname(__file__))

# Test audio file path (you need to prepare a real audio file)
AUDIO_FILE_PATH = "D:\\2.mp3"  # Change to your audio file path
API_URL = "http://localhost:8000/api/meeting/upload-audio"

def test_with_real_audio():
    """Test full workflow with real audio"""
    
    # 1. Check if audio file exists
    if not os.path.exists(AUDIO_FILE_PATH):
        print(f"[FAIL] Audio file not found: {AUDIO_FILE_PATH}")
        print("Please prepare a test audio file (.mp3 or .wav) and modify AUDIO_FILE_PATH")
        return
    
    # 2. Call API
    print("=" * 60)
    print("Starting full workflow test: Audio -> Speech Recognition -> Innovation Features")
    print("=" * 60)
    
    try:
        with open(AUDIO_FILE_PATH, 'rb') as f:
            files = {'file': (os.path.basename(AUDIO_FILE_PATH), f, 'audio/mpeg')}
            response = requests.post(API_URL, files=files)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                data = result['data']
                
                print("\n[OK] Speech recognition successful!")
                print(f"[PREVIEW] Transcript preview: {data['transcript'][:200]}...")
                
                # Display innovation feature results
                print("\n" + "=" * 60)
                print("Innovation 1: Multi-dimension Summary")
                print("=" * 60)
                multi = data.get('multi_dimension_summary', {})
                print("\n[EXECUTIVE] Executive Perspective:")
                print(multi.get('executive', 'N/A')[:300])
                
                print("\n" + "=" * 60)
                print("Innovation 2: Agenda Deviation Detection")
                print("=" * 60)
                print(data.get('deviation_report', 'N/A'))
                
                print("\n" + "=" * 60)
                print("Innovation 3: Knowledge Graph")
                print("=" * 60)
                kg = data.get('knowledge_graph', {})
                print(f"Node count: {kg.get('stats', {}).get('total_nodes', 0)}")
                print(f"Relation count: {kg.get('stats', {}).get('total_relations', 0)}")
                
                print("\n" + "=" * 60)
                print("Innovation 4: Efficiency Score")
                print("=" * 60)
                score = data.get('efficiency_score', {})
                print(f"Overall score: {score.get('overall', 0)} ({score.get('level', 'N/A')})")
                
            else:
                print(f"[FAIL] Processing failed: {result.get('message')}")
        else:
            print(f"[FAIL] API call failed: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to service, please start the service first:")
        print("   cd D:\\project\\backend\\app")
        print("   uvicorn main:app --reload --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"[FAIL] Error: {e}")

def test_with_text_api():
    """Test with text API (no audio needed)"""
    
    API_URL = "http://localhost:8000/api/meeting/upload-text"
    test_text = """
    Zhang San: Today we discuss Q3 project progress. Frontend development is 80% complete, expected delivery next Wednesday.
    Li Si: Backend API response time is slow, this is a risk, needs to be resolved ASAP.
    Zhang San: Decision: Frontend delivers next Wednesday, Li Si responsible for backend optimization.
    """
    
    print("=" * 60)
    print("Text API Test (Verify innovation features are integrated)")
    print("=" * 60)
    
    try:
        response = requests.post(API_URL, json={"text": test_text})
        
        if response.status_code == 200:
            result = response.json()
            data = result['data']
            
            # Check if innovation feature fields exist
            checks = [
                ('multi_dimension_summary', 'Multi-dimension Summary'),
                ('deviation_report', 'Agenda Deviation Detection'),
                ('knowledge_graph', 'Knowledge Graph'),
                ('efficiency_score', 'Efficiency Score')
            ]
            
            for field, name in checks:
                if field in data:
                    print(f"[OK] {name}: Integrated")
                else:
                    print(f"[FAIL] {name}: Not Integrated")
        else:
            print(f"[FAIL] API call failed: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to service, please start service first")

if __name__ == "__main__":
    print("\n[FULL] Full workflow test")
    print("=" * 60)
    
    # 1. Test text API first (verify innovation features are integrated)
    test_with_text_api()
    
    # 2. Then test with real audio (need to start service + prepare audio file)
    print("\n" + "=" * 60)
    test_with_real_audio()
