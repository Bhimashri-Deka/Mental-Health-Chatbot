from flask import Flask, render_template, request, jsonify
import json
import numpy as np
import pickle
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

app = Flask(__name__)

# ========== LOAD FILES ==========
with open("intents.json", "r", encoding="utf-8") as f:
    data = json.load(f)

model = load_model("mental_health_model.h5")
tokenizer = pickle.load(open("tokenizer.pkl", "rb"))
label_encoder = pickle.load(open("label_encoder.pkl", "rb"))

CONFIDENCE_THRESHOLD = 0.25

# ========== INTENT PREDICTION ==========
def predict_intent(text):
    seq = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=model.input_shape[1], padding="post")

    preds = model.predict(padded, verbose=0)[0]
    confidence = np.max(preds)
    intent_index = np.argmax(preds)

    if confidence < CONFIDENCE_THRESHOLD:
        return "default"

    return label_encoder.inverse_transform([intent_index])[0]

# ========== RESPONSE ==========
def get_response(intent):
    for i in data["intents"]:
        if i["tag"] == intent:
            return np.random.choice(i["responses"])
    return "I'm here with you. Tell me more."

# ========== ROUTES ==========
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json["message"]
    intent = predict_intent(user_msg)
    bot_reply = get_response(intent)
    return jsonify({"reply": bot_reply})

# ========== RUN ==========
if __name__ == "__main__":
    app.run(debug=True)
