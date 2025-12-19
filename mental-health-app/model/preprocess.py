import json
import re

# Load dataset
with open("intents.json", "r", encoding="utf-8") as f:
    data = json.load(f)

texts = []
labels = []

# Extract patterns and tags
for intent in data["intents"]:
    tag = intent["tag"]
    for pattern in intent["patterns"]:
        texts.append(pattern)
        labels.append(tag)

print("Total samples:", len(texts))
print("Total unique tags:", len(set(labels)))

# Text cleaning function
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)   # remove punctuation & numbers
    text = re.sub(r"\s+", " ", text).strip()
    return text

# Clean all texts
texts = [clean_text(t) for t in texts]

# Show samples
print("\nSample cleaned data:")
for i in range(5):
    print(f"{texts[i]}  -->  {labels[i]}")