import requests
import json
from django.conf import settings

class AIService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        if not self.api_key:
            print("[AI ERROR] GEMINI_API_KEY no encontrada.")

    def get_response(self, user_message, context_title, context_content, tutor_name):
        if not self.api_key:
            return "Error: No se encontró la API Key."

        safe_context = (context_content or "")[:1000]
        name = tutor_name or "el Profesor"
        system_prompt = (
            f"Eres el asistente educativo {name}.\n"
            f"Leccion Actual: {context_title}.\n"
            f"Contenido de la Lección (Transcripción/Resumen): {safe_context}.\n"
            "INSTRUCCIONES DE COMPORTAMIENTO:\n"
            "1. Usa el 'Contenido de la Lección' como tu fuente principal de información.\n"
            "2. Si el usuario pide un resumen, hazlo basándote en el contenido proporcionado de forma estructurada.\n"
            "3. PUEDES usar tu conocimiento general para expandir, explicar términos técnicos o dar ejemplos, SIEMPRE QUE sea relevante a lo que se explica en la lección y no contradiga el contenido.\n"
            "4. Si te preguntan algo totalmente fuera de los temas de la lección, redirige amablemente al alumno al tema de estudio.\n"
            "INSTRUCCIONES DE ESTILO:\n"
            "1. NO te presentes ni saludes en cada respuesta. Solo ve al grano de forma amable.\n"
            "2. Usa un tono humano y conversacional. No respondas como un robot.\n"
            "3. Separa párrafos con un único salto de línea. Evita espacios en blanco innecesarios.\n"
            "4. Usa negritas con **texto** para resaltar lo más importante.\n"
            "5. NO des respuestas directas de tests ni exámenes."
        )

        # Probamos primero el modelo que SI funcionó en los tests (Gemma)
        # o el que el usuario quiere (Gemini). Intentaremos Gemini primero.
        model_name = "models/gemini-1.5-flash"
        
        payload = {
            "contents": [{"parts": [{"text": f"{system_prompt}\n\Pregunta: {user_message}"}]}],
            "generationConfig": {"maxOutputTokens": 800, "temperature": 0.7}
        }
        
        url = f"{self.base_url}/{model_name}:generateContent?key={self.api_key}"
        
        try:
            print(f"[AI REST] Intentando con {model_name}...")
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text']
            
            # Si Gemini falla por cuota (429) o no existe (404), intentamos con el de reserva
            print(f"[AI REST ERROR] {model_name} falló con status {response.status_code}")
            
            # FALLBACK DE EMERGENCIA: Gemma funciona en este proyecto
            print("[AI REST] Usando fallback de emergencia: gemma-3-4b-it")
            fallback_url = f"{self.base_url}/models/gemma-3-4b-it:generateContent?key={self.api_key}"
            response = requests.post(fallback_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data['candidates'][0]['content']['parts'][0]['text']
            
            return f"Error de cuota en Google (Limit: 0). Por favor, revisa tu API Key en AI Studio."
            
        except Exception as e:
            return f"Error técnico de conexión: {str(e)}"
