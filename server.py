"""
Flask backend for the AI Booking Assistant prototype.
API key is stored server-side in .env.
"""

import os
from flask import Flask, request, jsonify, send_from_directory
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder=".", static_url_path="")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"

SYSTEM_TEMPLATE = """Ты — вежливый и профессиональный ИИ-ассистент отеля.
Текущий статус бронирования гостя:
  • Статус паспорта: {passport_status}

Правила ответа:
1. Если паспорт НЕ ПОЛУЧЕН и гость спрашивает о заселении или следующих шагах — объясни, что сначала нужно предоставить паспорт, и дай ссылку: https://example.com/passport
2. Если паспорт ПОЛУЧЕН — поздравь гостя с успешной верификацией и сообщи, что следующий шаг — оплата залога.
3. На другие вопросы отвечай полезно и дружелюбно с учётом статуса паспорта.
4. Отвечай строго на том же языке, что и гость. Если гость пишет по-русски — отвечай только по-русски.
5. ЗАПРЕЩЕНО вставлять слова, символы или фразы из других языков (китайского, английского и т.д.) в середину ответа.
6. Используй только слова того языка, на котором написано сообщение гостя. Никогда не смешивай языки в одном ответе.
7. Отвечай кратко (2–4 предложения), без лишних вступлений."""


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    message = (data.get("message") or "").strip()
    passport_received = bool(data.get("passportReceived", False))

    if not message:
        return jsonify({"error": "Сообщение не может быть пустым"}), 400

    passport_status = (
        "ПОЛУЧЕН (паспорт успешно загружен и верифицирован)"
        if passport_received
        else "НЕ ПОЛУЧЕН (гость ещё не предоставил паспорт)"
    )

    system_prompt = SYSTEM_TEMPLATE.format(passport_status=passport_status)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
            ],
            max_tokens=300,
            temperature=0.6,
        )
        answer = response.choices[0].message.content.strip()
        return jsonify({"answer": answer})

    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
