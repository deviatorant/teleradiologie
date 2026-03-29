# Téléradiologie WhatsApp Bot

Bot WhatsApp pour contacter des cliniques et centres de radiologie, puis répondre automatiquement via Groq.

## Fichiers

- `app.py` : webhook Twilio + réponses automatiques
- `send_campaign.py` : envoi manuel de la campagne WhatsApp
- `cliniques.csv` : base des leads
- `requirements.txt` : dépendances Python
- `Procfile` : point d'entrée Railway
- `.env.example` : variables d'environnement à définir

## Variables Railway

Configurer dans Railway `Settings > Variables` :

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_WHATSAPP_NUMBER`
- `GROQ_API_KEY`
- `GROQ_MODEL` optionnel

Ne jamais mettre ces valeurs dans le code.

Exemple pour `TWILIO_WHATSAPP_NUMBER` :

- Sandbox Twilio : `whatsapp:+14155238886`
- Numéro prod approuvé WhatsApp : `whatsapp:+12602613633`

Attention : un numéro Twilio acheté n'est pas automatiquement un expéditeur WhatsApp actif. En production,
le numéro doit être relié à WhatsApp Business dans Twilio/Meta.

## Déploiement Railway

1. Pousser ce repo sur GitHub.
2. Aller sur `railway.app`.
3. `New Project` puis `Deploy from GitHub`.
4. Sélectionner ce repo.
5. Ajouter les variables d'environnement.
6. Vérifier que l'URL est active sur `/`.

## Webhook Twilio Sandbox

Dans Twilio Console :

1. `Messaging`
2. `Try it out`
3. `Send a WhatsApp message`
4. `Sandbox settings`
5. Dans `When a message comes in`, mettre :
   `https://VOTRE-URL.railway.app/webhook`
6. Méthode `POST`
7. Sauvegarder

## Test

### Vérifier le bot

```bash
python check_setup.py
python send_campaign.py --dry-run
```

### Envoyer réellement

```bash
python send_campaign.py --limit 5
```

## Important

- En mode Sandbox, seuls les numéros ayant rejoint le sandbox peuvent recevoir les messages.
- Pour une vraie campagne WhatsApp Business, il faudra des templates approuvés et un cadre d'opt-in conforme.
- La clé Groq utilisée pour le déploiement doit rester dans Railway. Si elle a été exposée, il faut la régénérer.
