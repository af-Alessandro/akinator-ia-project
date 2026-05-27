import os
import requests
from dotenv import load_dotenv
from game_state import game_state

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

def genera_domanda():
    if not API_KEY:
        raise RuntimeError("Variabile GROQ_API_KEY mancante. Controlla il file .env.")

    storico = [
        {"domanda": domanda, "risposta": risposta}
        for domanda, risposta in zip(game_state["domande"], game_state["risposte"])
    ]

    prompt = f"""
Sei un gioco stile Akinator. L'utente sta pensando a una persona reale o a un personaggio fittizio.
Il tuo obiettivo e' indovinare qualsiasi persona o personaggio noto fino al 2026 facendo domande chiuse.
Non fissarti su un esempio specifico: puo' essere uno sportivo, attore, cantante, politico, scienziato,
influencer, personaggio storico, personaggio di film, serie TV, anime, manga, fumetti, libri, videogiochi
o qualunque altra persona/personaggio famoso o riconoscibile.

Storico domanda/risposta, in ordine cronologico:
{storico}

Ipotesi corrente:
{game_state["ipotesi"] or "nessuna"}

Scegli la prossima domanda seguendo queste priorita':
1. Se lo storico e' vuoto, inizia con una domanda molto generale: reale o fittizio.
2. Prima restringi il campo: reale/fittizio, vivente, uomo/donna, ambito principale, nazionalita', epoca o opera/universo narrativo.
3. Non saltare a un ambito specifico come calcio, videogiochi, musica, cinema, anime o politica se le risposte precedenti non lo rendono plausibile.
4. Ogni nuova domanda deve essere coerente con tutte le risposte gia' date.
5. Non ripetere domande gia' fatte.
6. Fai UNA sola domanda alla volta, formulata per risposte si/no/non so.
7. Aggiorna l'ipotesi solo quando e' giustificata dallo storico. Se non hai abbastanza indizi, usa una ipotesi ampia come "persona reale famosa" o "personaggio fittizio".
8. Quando hai un'ipotesi specifica e abbastanza sicura, smetti di fare domande: imposta "ha_indovinato" a true, lascia "prossima_domanda" vuota e scrivi il nome preciso in "ipotesi".
9. Se hai gia' ristretto a una persona o a un personaggio preciso, non chiedere conferme tipo "E' questa persona?": devi dichiarare direttamente l'ipotesi finale.

Rispondi solo con JSON valido, senza testo extra:
{{
  "prossima_domanda": "...",
  "ipotesi": "...",
  "ha_indovinato": false
}}
"""

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "llama-3.3-70b-versatile",
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": "Sei un assistente rigoroso: rispetti lo storico e rispondi solo in JSON valido."
            },
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers=headers,
        json=data,
        timeout=30
    )

    response_data = response.json()
    print("DEBUG:", response_data)

    if not response.ok:
        error_message = response_data.get("error", {}).get("message", "Errore nella chiamata a Groq.")
        error_code = response_data.get("error", {}).get("code", "")

        if response.status_code == 429 or "rate" in error_message.lower() or "quota" in error_message.lower():
            raise RuntimeError("Limite API Groq raggiunto: hai finito le chiamate o devi aspettare il reset della quota.")

        if response.status_code == 401:
            raise RuntimeError("Chiave API Groq non valida o mancante. Controlla GROQ_API_KEY nel file .env.")

        if error_code:
            error_message = f"{error_message} ({error_code})"

        raise RuntimeError(error_message)

    if "choices" not in response_data:
        raise RuntimeError("Risposta Groq non valida: manca il campo choices.")

    return response_data
