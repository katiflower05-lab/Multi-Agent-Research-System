# diagnose_nvidia_api.py
"""
Run this FIRST, before main.py, to confirm your key + model actually work.
It separates two possible causes of a 404 on chat/completions:
  1. The model ID is wrong/deprecated
  2. Your NVIDIA org is missing "Public API Endpoints" permission
     (known issue: /v1/models works, /v1/chat/completions 404s no matter what model)
"""
import requests
from config import NVIDIA_API_KEY, API_URL, MODELS_URL, MODEL

headers = {
    "Authorization": f"Bearer {NVIDIA_API_KEY}",
    "Content-Type": "application/json"
}

print("=" * 60)
print("STEP 1: Checking if your key can list models (/v1/models)")
print("=" * 60)
model_ids = []
try:
    r = requests.get(MODELS_URL, headers=headers, timeout=15)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        model_ids = [m["id"] for m in data.get("data", [])]
        print(f"Key is valid. {len(model_ids)} models available.")
        if MODEL in model_ids:
            print(f"'{MODEL}' IS in the catalog.")
        else:
            print(f"'{MODEL}' is NOT in the current catalog.")
            llama_matches = [m for m in model_ids if "llama" in m.lower()]
            print(f"   Llama models actually available: {llama_matches[:10]}")
    else:
        print(f"Could not list models: {r.text[:300]}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("STEP 2: Testing chat/completions")
print("=" * 60)
test_model = MODEL if MODEL in model_ids else (model_ids[0] if model_ids else MODEL)
payload = {
    "model": test_model,
    "messages": [{"role": "user", "content": "Say hello in 3 words."}],
    "max_tokens": 20
}
try:
    r = requests.post(API_URL, headers=headers, json=payload, timeout=15)
    print(f"Status: {r.status_code} (using model: {test_model})")
    if r.status_code == 200:
        print("Chat completions WORKS.")
        print(r.json()["choices"][0]["message"]["content"])
    elif r.status_code == 404:
        print("404 on chat/completions.")
        if test_model in model_ids:
            print("Model IS in the catalog, so this points to the known")
            print("'Public API Endpoints not enabled for personal org' issue.")
            print("Fix: check https://build.nvidia.com org settings, or ask on")
            print("https://forums.developer.nvidia.com to enable Public API Endpoints.")
        else:
            print("Model was not confirmed in catalog either - fix the MODEL first.")
    else:
        print(f"Other error: {r.text[:300]}")
except Exception as e:
    print(f"Error: {e}")
