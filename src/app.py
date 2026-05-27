from flask import Flask, request, jsonify
from ai import genera_domanda
from game_state import game_state, reset_game_state
import json

app = Flask(__name__, static_folder="../static", static_url_path="")

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.route("/next-question", methods=["GET"])
def next_question():
    try:
        ai_response = genera_domanda()

        # Groq usa lo stile OpenAI
        content = ai_response["choices"][0]["message"]["content"]

        parsed = json.loads(content)

        prossima_domanda = parsed.get("prossima_domanda", "")
        ipotesi = parsed.get("ipotesi", "")

        if prossima_domanda:
            game_state["domande"].append(prossima_domanda)

        game_state["ipotesi"] = ipotesi

        return jsonify(parsed)
    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/reset", methods=["POST"])
def reset():
    reset_game_state()
    return jsonify({"status": "ok"})

@app.route("/answer", methods=["POST"])
def answer():
    data = request.json
    risposta = data.get("risposta")

    game_state["risposte"].append(risposta)

    return jsonify({"status": "ok"})

@app.route("/guess", methods=["GET"])
def guess():
    return jsonify({"ipotesi": game_state["ipotesi"]})

if __name__ == "__main__":
    app.run(debug=True)
