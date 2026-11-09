import os 
from pathlib import Path 

import requests
from flask import Flask, request, jsonify
from flask_cors import CORS 
from dotenv import load_dotenv


BASE_DIR = Path(__file__).parent
OLLAMA_URL= os.getenv("OLLAMA_URL","http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2.3b")
PORT = int(os.getenv("PORT", 5000))
MAX_HISTORY = 20

SYSTEM_PROMPT = (BASE_DIR / "adora_prompt.txt").read_text(encoding = "utf-8")


app = Flask(__name__)
CORS(app)

@app.get("/health")
def health():
    return jsonify({"status":"ok","model":MODEL})


if __name__ == "__main__":
    app.run("0.0.0.0", port=PORT,debug=True)