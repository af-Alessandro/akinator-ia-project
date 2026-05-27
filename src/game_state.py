game_state = {
    "domande": [],
    "risposte": [],
    "ipotesi": ""
}

def reset_game_state():
    game_state["domande"].clear()
    game_state["risposte"].clear()
    game_state["ipotesi"] = ""
