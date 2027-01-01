from http.server import BaseHTTPRequestHandler
import json
import os
import requests

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

def preguntar_a_gemini except Exception as e:
        return f"Error de Gemini: {str(e)}"
    headers = {"Content-Type": "application/json"}
    prompt = f"Responde de forma breve, clara, natural y conversacional en español, ideal para ser leído en voz alta por un altavoz inteligente (máximo 2 o 3 oraciones). Pregunta: {texto_usuario}"
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    try:
        r = requests.post(GEMINI_URL, headers=headers, json=data, timeout=7)
        r.raise_for_status()
        respuesta = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        return respuesta.replace("*", "").replace("#", "").strip()
    except Exception:
        return "Tuve un problema conectando con Gemini. Inténtalo de nuevo."

def respuesta_alexa(texto, terminar=False, reprompt="¿Algo más?"):
    return {
        "version": "1.0",
        "response": {
            "outputSpeech": {"type": "PlainText", "text": texto},
            "reprompt": {"outputSpeech": {"type": "PlainText", "text": reprompt}},
            "shouldEndSession": terminar,
        },
    }

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_length))
        req = body.get("request", {})
        req_type = req.get("type")

        if req_type == "LaunchRequest":
            res = respuesta_alexa("Hola, estoy conectado a Gemini. ¿Qué necesitas saber?")
        elif req_type == "IntentRequest":
            intent = req.get("intent", {})
            name = intent.get("name")
            if name == "GeminiIntent":
                consulta = intent.get("slots", {}).get("consulta", {}).get("value", "")
                if consulta:
                    res = respuesta_alexa(preguntar_a_gemini(consulta))
                else:
                    res = respuesta_alexa("No te escuché bien, ¿qué querías preguntar?")
            elif name in ("AMAZON.StopIntent", "AMAZON.CancelIntent"):
                res = respuesta_alexa("Hasta luego.", terminar=True)
            elif name == "AMAZON.HelpIntent":
                res = respuesta_alexa("Puedes preguntarme cualquier cosa y te responderé usando Gemini.")
            else:
                res = respuesta_alexa("No entendí eso. Intenta hacerme la pregunta de nuevo.")
        elif req_type == "SessionEndedRequest":
            res = {"version": "1.0", "response": {}}
        else:
            res = respuesta_alexa("Listo.", terminar=True)

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(res).encode("utf-8"))
