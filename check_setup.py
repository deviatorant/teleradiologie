import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from twilio.rest import Client


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def mask(value: str | None, keep: int = 4) -> str:
    if not value:
        return "missing"
    if len(value) <= keep:
        return "*" * len(value)
    return "*" * (len(value) - keep) + value[-keep:]


def main() -> None:
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    print("Configuration")
    print(f"- TWILIO_ACCOUNT_SID: {mask(account_sid, 6)}")
    print(f"- TWILIO_AUTH_TOKEN: {mask(auth_token, 4)}")
    print(f"- TWILIO_WHATSAPP_NUMBER: {whatsapp_number or 'missing'}")
    print(f"- GROQ_API_KEY: {mask(groq_api_key, 4)}")
    print(f"- GROQ_MODEL: {groq_model}")
    print()

    if account_sid and auth_token:
        try:
            client = Client(account_sid, auth_token)
            account = client.api.accounts(account_sid).fetch()
            print("Twilio")
            print(f"- status: {account.status}")
            print(f"- type: {account.type}")
            print()
        except Exception as exc:
            print("Twilio")
            print(f"- error: {exc}")
            print()
    else:
        print("Twilio")
        print("- error: credentials missing")
        print()

    if groq_api_key:
        try:
            client = Groq(api_key=groq_api_key)
            response = client.chat.completions.create(
                model=groq_model,
                messages=[
                    {"role": "system", "content": "Réponds en une phrase."},
                    {"role": "user", "content": "Ping"},
                ],
                max_tokens=20,
                temperature=0,
            )
            text = response.choices[0].message.content.strip()
            print("Groq")
            print(f"- status: ok")
            print(f"- sample: {text}")
        except Exception as exc:
            print("Groq")
            print(f"- error: {exc}")
    else:
        print("Groq")
        print("- error: API key missing")


if __name__ == "__main__":
    main()
