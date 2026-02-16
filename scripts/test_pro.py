import google.generativeai as genai
from decouple import config
import time

api_key = config('GEMINI_API_KEY')
genai.configure(api_key=api_key)

models = ['gemini-1.5-pro', 'gemini-2.0-flash-lite', 'gemini-1.5-flash']

for m_name in models:
    print(f"\nProbando: {m_name}")
    start = time.time()
    try:
        model = genai.GenerativeModel(m_name)
        response = model.generate_content("Responde 'OK'")
        print(f"✅ EXITO ({time.time()-start:.2f}s): {response.text}")
    except Exception as e:
         print(f"❌ ERROR ({time.time()-start:.2f}s): {e}")
