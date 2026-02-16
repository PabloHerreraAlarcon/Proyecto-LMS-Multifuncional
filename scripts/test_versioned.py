import requests
from decouple import config

api_key = config('GEMINI_API_KEY')
model = "models/gemini-1.5-flash-001" # Versionado explicito
url = f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent?key={api_key}"

payload = {"contents": [{"parts": [{"text": "Hola"}]}]}
print(f"Probando {model}...")

try:
    response = requests.post(url, json=payload, timeout=10)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Excepcion: {e}")
