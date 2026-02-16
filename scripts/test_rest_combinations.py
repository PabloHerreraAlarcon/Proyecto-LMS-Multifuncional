import requests
import json
from decouple import config

api_key = config('GEMINI_API_KEY')

tests = [
    ("v1beta", "models/gemini-1.5-flash"),
    ("v1beta", "models/gemini-flash-latest"),
    ("v1", "models/gemini-1.5-flash"),
    ("v1beta", "models/gemini-2.0-flash-lite"),
]

print("--- PROBANDO COMBINACIONES REST ---")

for version, model in tests:
    url = f"https://generativelanguage.googleapis.com/{version}/{model}:generateContent?key={api_key}"
    payload = {"contents": [{"parts": [{"text": "Hola"}]}]}
    headers = {'Content-Type': 'application/json'}
    
    print(f"\nProbando: {version} | {model}...")
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✅ EXITO!")
            print(f"Respuesta: {response.json()['candidates'][0]['content']['parts'][0]['text'][:50]}...")
        else:
            print(f"❌ ERROR: {response.json().get('error', {}).get('message', 'Desconocido')}")
    except Exception as e:
        print(f"❌ EXCEPCION: {e}")

print("\n--- FIN ---")
