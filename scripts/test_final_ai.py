import os
import google.generativeai as genai
from decouple import config
import time

# Cargar API Key
try:
    api_key = config('GEMINI_API_KEY')
    genai.configure(api_key=api_key)
    print(f"API Key cargada correctamente: {api_key[:5]}...{api_key[-5:]}")
except Exception as e:
    print(f"Error cargando API Key: {e}")
    exit()

models_to_test = [
    'gemini-1.5-flash',
    'gemini-1.5-flash-latest',
    'gemini-flash-latest',
    'gemini-1.5-pro',
    'gemini-2.0-flash-lite',
    'gemini-2.0-flash'
]

print("\n--- INICIANDO PRUEBAS DE MODELOS ---")

for model_name in models_to_test:
    print(f"\nProbando: {model_name}...")
    start_time = time.time()
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Hola, ¿puedes responder brevemente?")
        duration = time.time() - start_time
        if response and response.text:
            print(f"✅ EXITO! Tiempo: {duration:.2f}s")
            print(f"Respuesta: {response.text[:50]}...")
        else:
            print(f"❌ FALLO: Respuesta vacía")
    except Exception as e:
        duration = time.time() - start_time
        print(f"❌ ERROR en {duration:.2f}s: {e}")

print("\n--- PRUEBAS FINALIZADAS ---")
