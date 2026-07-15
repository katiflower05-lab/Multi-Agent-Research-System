# test_api.py - CORRECT NVIDIA ENDPOINTS
import requests

API_KEY = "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"

# CORRECT NVIDIA API ENDPOINTS
endpoints = [
    # NVIDIA AI Foundation Models (Most common)
    "https://api.nvcf.nvidia.com/v2/nvcf/pexec/functions",
    
    # NVIDIA AI Playground
    "https://playground.api.nvidia.com/v1/chat/completions",
    
    # NVIDIA NGC Catalog
    "https://api.ngc.nvidia.com/v2/models/chat/completions",
    
    # Alternative NVIDIA endpoint
    "https://infer.api.nvidia.com/v1/chat/completions",
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "model": "meta/llama-3.1-8b-instruct",
    "messages": [{"role": "user", "content": "Say hello"}],
    "max_tokens": 10
}

print("\n🔍 Testing NVIDIA API endpoints...")
print("="*60)

working_url = None
working_model = None

for url in endpoints:
    print(f"\n🔄 Testing: {url}")
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ WORKS! 🎉")
            print(f"Response: {response.json()}")
            working_url = url
            break
        elif response.status_code == 400:
            print(f"⚠️  Bad Request - Might need different payload format")
            print(f"Response: {response.text[:200]}")
        else:
            print(f"❌ Failed: {response.text[:150]}")
    except Exception as e:
        print(f"❌ Error: {str(e)[:100]}")

if not working_url:
    print("\n" + "="*60)
    print("❌ No endpoints worked. Let's try a different approach.")
    print("\n📋 What you need to do:")
    print("1. Log into https://build.nvidia.com")
    print("2. Go to your API Keys section")
    print("3. Look for 'API Endpoint' or 'Base URL'")
    print("4. Copy that URL and replace in config.py")
    print("="*60)