import json
import numpy as np
import pickle
import os
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
from openai import OpenAI
import os
api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=api_key) if api_key else None


import re

CRISIS_KEYWORDS = {
    "suicide",
    "kill myself",
    "end my life",
    "self harm",
    "want to die"
}

def safety_check(text):
    text = text.lower()
    for phrase in CRISIS_KEYWORDS:
        if re.search(rf"\b{re.escape(phrase)}\b", text):
            return True
    return False


# ================= PATHS =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INTENTS_PATH = os.path.join(BASE_DIR, "intents.json")
MODEL_PATH = os.path.join(BASE_DIR, "mental_health_model.h5")
TOKENIZER_PATH = os.path.join(BASE_DIR, "tokenizer.pkl")
LABEL_ENCODER_PATH = os.path.join(BASE_DIR, "label_encoder.pkl")

# ================= LOAD DATA =================
with open(INTENTS_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

model = load_model(MODEL_PATH)
tokenizer = pickle.load(open(TOKENIZER_PATH, "rb"))
label_encoder = pickle.load(open(LABEL_ENCODER_PATH, "rb"))

CONFIDENCE_THRESHOLD = 0.2 # SAFE threshold

last_emotion = None

# ================= RULE BASED =================
EMOTION_WORDS = {
    "lonely", "sad", "anxious", "stressed", "depressed",
    "worthless", "scared", "afraid", "tired",
    "happy", "okay", "fine", "good", "bad", "overwhelmed"
}

emotion_shortcuts = {
    "i am lonely": "sad_lonely",
    "i feel lonely": "sad_lonely",
    "i am sad": "sad_lonely",
    "i feel sad": "sad_lonely",
    "i am anxious": "anxiety",
    "i feel anxious": "anxiety",
    "i am stressed": "anxiety",
    "i feel stressed": "anxiety",
    "i am overwhelmed": "anxiety",
    "i feel overwhelmed": "anxiety",
}

def rule_based_reply(text):
    text = text.lower().strip()

    if text in {"hi", "hello", "hey", "good morning", "good evening"}:
        return "Hi 😊 I'm here to listen. How are you feeling today?"

    if text in {"good", "fine", "okay", "great"}:
        return "That’s nice to hear 💙 Want to tell me more?"

    if text in {"yes", "yeah", "ok", "okay"}:
        return "Take your time 💙 What would you like to talk about?"

    # Name detection
    if text.startswith("i am "):
        possible_name = text.replace("i am ", "").strip()

        if (
            possible_name in EMOTION_WORDS
            or len(possible_name.split()) > 2
            or "," in possible_name
            or "?" in possible_name
        ):
            return None

        return f"Nice to meet you, {possible_name.capitalize()} 💙 How are you feeling?"

    return None

# ================= INTENT PREDICTION =================
def predict_intent(text):
    seq = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=model.input_shape[1], padding="post")

    predictions = model.predict(padded, verbose=0)[0]
    confidence = float(np.max(predictions))
    intent_index = int(np.argmax(predictions))

    if confidence < CONFIDENCE_THRESHOLD:
        return "uncertain", confidence

    intent = label_encoder.inverse_transform([intent_index])[0]
    return intent, confidence

# ================= RESPONSE =================
def get_response(intent):
    for i in data["intents"]:
        if i["tag"] == intent:
            return np.random.choice(i["responses"])
    return "I'm here to listen. Tell me more."

# ================= WEB + API =================
def bot_reply(user_text):
    global last_emotion  # 🔑 MUST be first line inside function

    user_text = user_text.strip().lower()

    # 🔴 SAFETY FIRST
    if safety_check(user_text):
        return (
            "I'm really sorry you're feeling this way 💙 "
            "You are not alone. If you're in India, please consider "
            "calling Kiran (Mental Health Helpline): 1800-599-0019. "
            "If you want, you can also talk to me here."
        )

    # Rule-based replies
    rule_reply = rule_based_reply(user_text)
    if rule_reply:
        return rule_reply

    # Shortcut emotion mapping
    if user_text in emotion_shortcuts:
        last_emotion = emotion_shortcuts[user_text]
        return get_response(last_emotion)

    # ML intent detection
    intent, confidence = predict_intent(user_text)

    if intent == "uncertain":
     return openai_fallback(user_text)


    last_emotion = intent
    return get_response(intent)
def openai_fallback(user_text):
    if client is None:
     return (
        "I'm here with you 💙 "
        "Would you like to share a little more?"
    )

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a gentle, supportive mental health companion. "
                        "Be calm, empathetic, and non-judgmental. "
                        "Do not give medical advice. "
                        "Do not encourage self-harm. "
                        "Keep responses short, warm, and reassuring."
                    )
                },
                {
                    "role": "user",
                    "content": user_text
                }
            ],
            temperature=0.7,
            max_tokens=120
        )

        return response.choices[0].message.content.strip()

    except Exception:
        return (
            "I'm here with you 💙 "
            "Can you tell me a little more about what's on your mind?"
        )

