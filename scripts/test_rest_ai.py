import requests
import json
import os
from decouple import config

def test_rest():
    api_key = config('GEMINI_API_KEY')
    # Usamos la URL de la API REST directamente
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    
    payload = {
        "contents": [{
            "parts": [{"text": "Responde 'REST OK'"}]
        }]
    }
    
    headers = {'Content-Type': 'application/json'}
    
    print(f"Probando REST API para gemini-1.5-flash...")
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=30)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✅ EXITO REST!")
            print(f"Respuesta: {response.json()['candidates'][0]['content']['parts'][0]['text']}")
        else:
            print(f"❌ FALLO REST: {response.text}")
    except Exception as e:
        print(f"❌ ERROR REST: {e}")

if __name__ == "__main__":
    test_rest()
