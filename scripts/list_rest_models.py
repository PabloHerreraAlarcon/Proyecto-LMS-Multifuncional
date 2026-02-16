import requests
from decouple import config

api_key = config('GEMINI_API_KEY')
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"

print(f"Listando modelos disponibles para la key...")
try:
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        models = response.json().get('models', [])
        for m in models:
            print(f"- {m['name']} ({m.get('displayName')})")
            print(f"  Methods: {m.get('supportedGenerationMethods')}")
    else:
        print(f"Error ({response.status_code}): {response.text}")
except Exception as e:
    print(f"Excepcion: {e}")
