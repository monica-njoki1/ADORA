import os 
from pathlib import Path 

import requests
from flask import Flask, request, jsonify
from flask_cors import CORS 
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
OLLAMA_URL= os.getenv("OLLAMA_URL","http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
PORT = int(os.getenv("PORT", 5000))
MAX_HISTORY = 20

SYSTEM_PROMPT = (BASE_DIR / "adora_prompt.txt").read_text(encoding = "utf-8")


app = Flask(__name__)
CORS(app)

@app.get("/health")
def health():
    return jsonify({"status":"ok","model":MODEL})

@app.post("/chat")
def chat():
    data = request.get_json(silent = True) or {}
    messages = data.get("messages", [])
    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "message must be a non-empty list"}), 400
    # return jsonify({"reply": f"I got{len(messages)} message(s)"})

    clean = []
    for m in messages:
        if isinstance(m, dict) and m.get("role") in ("user", "assistant") and m.get("content"):
            clean.append({"role": m["role"], "content": str(m["content"])})

    clean = clean[-MAX_HISTORY:]
    
    # return jsonify({"reply": f"I kept {len(clean)} message(s)"})
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + clean,
        "stream": False
    }
    try:
        r = requests.post(f"{OLLAMA_URL}/api/chat", json = payload, timeout = 120)
        r.raise_for_status()
        reply = r.json()["message"]["content"]
        return jsonify({"reply": reply})
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "can't reach ollama. Is it running?"}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run("0.0.0.0", port=PORT,debug=True)