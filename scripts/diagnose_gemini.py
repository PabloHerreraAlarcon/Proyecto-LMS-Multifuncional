import google.generativeai as genai
from decouple import config

# Load API Key from .env
api_key = config('GEMINI_API_KEY', default=None)

if not api_key:
    print("ERROR: GEMINI_API_KEY not found in .env")
else:
    genai.configure(api_key=api_key)
    print("Listing available models...")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"Model: {m.name} -> {m.display_name}")
    except Exception as e:
        print(f"Error listing models: {e}")
