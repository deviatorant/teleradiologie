import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, abort, request
from groq import Groq
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
validator = RequestValidator(twilio_auth_token) if twilio_auth_token else None
groq_api_key = os.getenv("GROQ_API_KEY")
groq_model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
groq_client = Groq(api_key=groq_api_key) if groq_api_key else None

SYSTEM_PROMPT = """Tu es un assistant commercial pour un service de téléradiologie au Maroc.
Tu réponds aux cliniques et centres d'imagerie intéressés par nos services.
Services: interprétation d'images médicales à distance, rapports sous 2h, radiologues certifiés, support 7j/7.
Réponds toujours en français, de façon professionnelle, concise, chaleureuse, en 2 à 3 phrases maximum.
Si le prospect demande un appel, un devis ou un rendez-vous, indique qu'un responsable rappellera sous 24h.
Ne promets jamais un acte médical individualisé sur WhatsApp.
"""

REPONSES = {
    "1": (
        "Excellent, merci pour votre intérêt.\n\n"
        "Un responsable vous contactera sous 24h pour vous présenter l'offre de téléradiologie "
        "et répondre à vos questions.\n\n"
        "Pouvez-vous nous indiquer votre nom et le meilleur horaire pour vous appeler ?"
    ),
    "2": (
        "Pas de souci, merci pour votre retour.\n\n"
        "Nous reviendrons vers vous plus tard si besoin. "
        "N'hésitez pas à nous écrire si votre situation évolue."
    ),
    "3": (
        "Très bien.\n\n"
        "Notre service peut aussi intervenir en complément de votre radiologue en cas de surcharge, "
        "congés ou besoin ponctuel.\n\n"
        "Si vous souhaitez, nous pouvons vous rappeler pour vous expliquer ce mode de renfort."
    ),
}

STOP_WORDS = {"stop", "unsubscribe", "désinscription", "desinscription", "arreter", "arrêter"}


def _is_valid_twilio_request() -> bool:
    if not validator:
        return True
    signature = request.headers.get("X-Twilio-Signature", "")
    return validator.validate(request.url, request.form.to_dict(flat=True), signature)


def build_ai_reply(message: str) -> str:
    if not groq_client:
        return "Merci pour votre message. Un responsable vous répondra très prochainement."
    try:
        completion = groq_client.chat.completions.create(
            model=groq_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
            max_tokens=180,
            temperature=0.4,
        )
        text = completion.choices[0].message.content.strip()
        return text or "Merci pour votre message. Un responsable vous répondra très prochainement."
    except Exception:
        return "Merci pour votre message. Un responsable vous répondra très prochainement."


@app.route("/webhook", methods=["POST"])
def webhook():
    if not _is_valid_twilio_request():
        abort(403)

    body = (request.form.get("Body") or "").strip()
    body_lower = body.lower()
    response = MessagingResponse()

    if body_lower in STOP_WORDS:
        response.message(
            "Votre demande de désinscription a bien été prise en compte. "
            "Nous ne vous contacterons plus sur ce numéro."
        )
        return str(response)

    if body in REPONSES:
        response.message(REPONSES[body])
        return str(response)

    if not body:
        response.message("Merci pour votre message. Un responsable vous répondra très prochainement.")
        return str(response)

    response.message(build_ai_reply(body))
    return str(response)


@app.route("/", methods=["GET"])
def health():
    return "Bot téléradiologie actif", 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
