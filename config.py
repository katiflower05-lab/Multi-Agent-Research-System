# config.py - NVIDIA NIM API CONFIGURATION
import os
from dotenv import load_dotenv

load_dotenv()  # reads .env in this folder into environment variables

# =============================================
# YOUR API KEY (now loaded from .env, not hardcoded)
# =============================================
NVIDIA_API_KEY = os.environ.get("NVIDIA_API_KEY")
if not NVIDIA_API_KEY:
    raise RuntimeError(
        "NVIDIA_API_KEY not found. Create a .env file in this folder with:\n"
        "NVIDIA_API_KEY=your-key-here"
    )

# =============================================
# NVIDIA API ENDPOINTS
# =============================================
BASE_URL = "https://integrate.api.nvidia.com/v1"
MODELS_URL = f"{BASE_URL}/models"
API_URL = f"{BASE_URL}/chat/completions"

# =============================================
# MODEL
# =============================================
MODEL = os.environ.get("NVIDIA_MODEL", "meta/llama-3.1-8b-instruct")

print("=" * 50)
print("NVIDIA API CONFIGURATION")
print("=" * 50)
print(f"API Key: {NVIDIA_API_KEY[:20]}... (hidden)")
print(f"Model: {MODEL}")
print(f"URL: {API_URL}")
print("=" * 50)