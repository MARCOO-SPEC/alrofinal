import os
import datetime
import random
import platform
import webbrowser
import requests
from flask import Flask, render_template, request, jsonify
import re

# Optional imports
try:
    import psutil
except ImportError:
    psutil = None

try:
    import wikipedia
except ImportError:
    wikipedia = None

try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None

app = Flask(__name__, static_folder="static", template_folder="templates")

WOLFRAM_APPID = "3H5JG6QH52"

def norm(s: str) -> str:
    return (s or "").strip().lower()

# Intent system
INTENTS = {
    "self_introduction": {
        "patterns": [
            r"\bwho are you\b", r"\btell me about yourself\b", r"\bwhat are you\b",
            r"\bintroduce yourself\b", r"\babout you\b", r"\bwho is arlo\b"
        ],
        "responses": [
            "I am A.R.L.O — Artificial Reasoning and Learning Operator. I can assist with calculations, web searches, system info, and more.",
            "Hello! I'm ARLO, your AI assistant — here to make your digital life easier.",
            "I'm A.R.L.O., an intelligent AI built to help you with information, logic, and reasoning."
        ]
    },
    "greeting": {
        "patterns": [r"^(hello|hi|hey)\b", r"what'?s up", r"sup arlo"],
        "responses": [
            "Hello Sir — ARLO online and ready to assist.",
            "Hi there! ARLO at your service. How may I help you today?",
            "Greetings Sir — systems operational and awaiting your command."
        ]
    },
    "capabilities": {
        "patterns": [r"what can you do", r"your capabilities", r"help me"],
        "responses": [
            "I can handle: calculations, open apps (YouTube, Google, Gmail), show system info, tell jokes, give time/date, take screenshots, and more!"
        ]
    },
    "time": {
        "patterns": [r"what time", r"time is it", r"current time"],
        "reply_func": lambda q: f"The current time is {datetime.datetime.now().strftime('%I:%M:%S %p')}"
    },
    "date": {
        "patterns": [r"what date", r"today", r"date is it"],
        "reply_func": lambda q: f"Today's date is {datetime.date.today().strftime('%B %d, %Y')}"
    },
    "battery": {
        "patterns": [r"battery", r"battery status"],
        "reply_func": lambda q: f"Battery is at {psutil.sensors_battery().percent}%" if psutil and psutil.sensors_battery() else "Battery information not available."
    },
    "system_info": {
        "patterns": [r"system info", r"pc info", r"ram usage"],
        "reply_func": lambda q: f"System: {platform.system()} {platform.release()}. CPU: {psutil.cpu_percent(0.5) if psutil else 'N/A'}%. RAM: {psutil.virtual_memory().percent if psutil else 'N/A'}%."
    },
    "open_youtube": {
        "patterns": [r"open youtube"],
        "reply_func": lambda q: (webbrowser.open("https://youtube.com"), "Opening YouTube for you.")[1]
    },
    "open_google": {
        "patterns": [r"open google"],
        "reply_func": lambda q: (webbrowser.open("https://google.com"), "Opening Google Search.")[1]
    },
    "open_gmail": {
        "patterns": [r"open gmail"],
        "reply_func": lambda q: (webbrowser.open("https://mail.google.com"), "Opening Gmail for you.")[1]
    },
    "joke": {
        "patterns": [r"joke", r"make me laugh"],
        "responses": [
            "Why did the AI go to therapy? It had deep learning issues!",
            "I told my computer I needed a break — it went to sleep mode.",
            "Why don’t robots have brothers? Because they all share the same motherboard!"
        ]
    },
}

def match_intent(query: str):
    q = query.lower().strip()
    for name, data in INTENTS.items():
        for pattern in data.get("patterns", []):
            if re.search(pattern, q):
                return name, data
    return None, None

def wolfram_query(query_text: str):
    try:
        response = requests.get(
            "https://api.wolframalpha.com/v1/result",
            params={"appid": WOLFRAM_APPID, "i": query_text},
            timeout=6
        )
        return response.text if response.status_code == 200 else None
    except Exception:
        return None

def wikipedia_query(query_text: str):
    if not wikipedia: return None
    try:
        clean_query = re.sub(r'\b(tell me about|about)\b', '', query_text, flags=re.I).strip()
        return wikipedia.summary(clean_query, sentences=2)
    except Exception:
        return None

def process_query(text: str):
    if not text.strip():
        return "I didn't catch that. Could you repeat?"
    intent_name, data = match_intent(text)
    if data:
        if "responses" in data:
            return random.choice(data["responses"])
        elif "reply_func" in data:
            try:
                return data["reply_func"](text)
            except Exception:
                return "Sorry, there was an internal error."
    wolfram_res = wolfram_query(text)
    if wolfram_res: return wolfram_res
    wiki_res = wikipedia_query(text)
    if wiki_res: return wiki_res
    return "I’m not sure about that yet — but I can assist with info, system tasks, and more."

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/query", methods=["POST"])
def query():
    data = request.get_json()
    user_input = data.get("message", "")
    response = process_query(user_input)
    return jsonify({"response": response})

if __name__ == "__main__":
    print("🤖 ARLO is running at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
