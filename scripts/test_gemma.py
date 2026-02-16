import requests
from decouple import config

api_key = config('GEMINI_API_KEY')
model = "models/gemma-3-4b-it" 
url = f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent?key={api_key}"

payload = {"contents": [{"parts": [{"text": "Hola, responde brevemente"}]}]}
print(f"Probando {model}...")

try:
    response = requests.post(url, json=payload, timeout=10)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Respuesta: {response.json()['candidates'][0]['content']['parts'][0]['text']}")
    else:
        print(f"Response: {response.text}")
except Exception as e:
    print(f"Excepcion: {e}")
