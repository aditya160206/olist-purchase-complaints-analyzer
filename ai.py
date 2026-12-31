"""The AI part: read comments and label the return reason."""
import json, os

LABELS = ["late_or_missing", "wrong_or_incomplete", "defective_or_quality", "not_as_described", "other"]
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

def keyword_label(text):
    rules = {"late_or_missing": ["não recebi", "nao recebi", "não chegou", "nao chegou", "atras", "prazo"],
             "wrong_or_incomplete": ["errado", "faltando", "veio só", "apenas um", "diferente do pedido"],
             "defective_or_quality": ["defeito", "quebrad", "qualidade", "não funciona", "danificad"],
             "not_as_described": ["diferente", "anúncio", "anuncio", "foto", "propaganda"]}
    for label, words in rules.items():
        if any(w in text.lower() for w in words):
            return label
    return "other"

def ask(prompt, as_json=False):
    from google import genai
    client = genai.Client() 
    config = {"response_mime_type": "application/json"} if as_json else None
    return client.models.generate_content(model=MODEL, contents=prompt, config=config).text

def llm_labels(comments, batch=40):
    result = {}
    for i in range(0, len(comments), batch):
        part = comments[i:i + batch]
        reply = ask(f"Label each bad-review comment with exactly one of {LABELS}. "
                    f"Comments are in Brazilian Portuguese. Return only a JSON list of labels, "
                    f"same order and length.\n{json.dumps(part)}", as_json=True)
        labels = json.loads(reply)
        if len(labels) != len(part):
            raise ValueError("Model returned the wrong number of labels. Run again.")
        result.update({c: l if l in LABELS else "other" for c, l in zip(part, labels)})
    return result
