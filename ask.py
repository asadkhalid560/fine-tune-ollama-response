"""Fine-tuned model se haath se sawal poochhein:  python ask.py"""
import json
import time

import requests

from schema import build_messages

catalog = json.load(open("catalog.json", encoding="utf-8"))


def ask(question):
    body = {"model": "toolhoo-ft", "messages": build_messages(question, catalog), "stream": False,
            # num_ctx zaroori hai, warna Ollama lamba prompt chupke se kaat deta hai
            "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 300}}
    r = requests.post("http://localhost:11434/api/chat", json=body, timeout=600)
    r.raise_for_status()
    return r.json()["message"]["content"]


while True:
    question = input("\nSawal (band karne ke liye Enter): ").strip()
    if not question:
        break
    start = time.time()
    print(ask(question))
    print(f"({time.time() - start:.1f} seconds)")
