import argparse
import csv
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from twilio.rest import Client


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

MESSAGE = """Bonjour {nom},

Nous proposons un service de téléradiologie à distance pour les structures sans radiologue sur place.

- Interprétation d'images radio, écho et scanner sous 2h
- Rapport signé par radiologue certifié
- Mise en place simple
- Disponible 7j/7

Êtes-vous intéressé ?
Répondez simplement :
1 -> Oui, je veux en savoir plus
2 -> Pas pour le moment
3 -> Nous avons déjà un radiologue"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default=str(BASE_DIR / "cliniques.csv"), help="Fichier CSV des leads")
    parser.add_argument("--delay", type=float, default=1.0, help="Pause entre les envois")
    parser.add_argument("--limit", type=int, default=0, help="Limiter le nombre d'envois")
    parser.add_argument("--dry-run", action="store_true", help="Afficher sans envoyer")
    return parser.parse_args()


def whatsapp_to(value: str) -> str:
    number = (value or "").strip()
    if not number:
        raise ValueError("Numéro vide")
    if number.startswith("whatsapp:"):
        return number
    return f"whatsapp:{number}"


def main() -> None:
    args = parse_args()

    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_number = os.getenv("TWILIO_WHATSAPP_NUMBER")

    if not account_sid or not auth_token or not from_number:
        raise SystemExit("Variables Twilio manquantes dans l'environnement.")

    client = Client(account_sid, auth_token)

    sent = 0
    errors = 0
    with open(args.csv, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if args.limit and sent >= args.limit:
                break
            nom = (row.get("nom") or "").strip()
            telephone = (row.get("telephone") or "").strip()
            if not nom or not telephone:
                continue
            body = MESSAGE.format(nom=nom)
            if args.dry_run:
                print(f"DRY-RUN -> {nom} | {telephone}")
                sent += 1
                continue
            try:
                client.messages.create(
                    from_=from_number,
                    to=whatsapp_to(telephone),
                    body=body,
                )
                print(f"✓ Envoyé à {nom}")
                sent += 1
                time.sleep(max(args.delay, 0))
            except Exception as exc:
                errors += 1
                print(f"✗ Erreur {nom}: {exc}", file=sys.stderr)

    print(f"Terminé. Envoyés={sent} erreurs={errors}")


if __name__ == "__main__":
    main()
