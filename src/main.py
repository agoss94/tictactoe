from pathlib import Path

from src.constants import EMPTY, LABELS, CIRCLE, CROSS
from src.game import Game
from src.player import Player
from src.menace import Menace
from src.training import load_state_space, save_state_space, train


STATE_SPACE_PATH = Path(__file__).resolve().parent.parent / "menace_state.json"


def ask_play_against_menace():
    while True:
        answer = input("Play against MENACE? [y] Yes / [n] No (default): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("", "n", "no"):
            return False
        print("Please enter y or n.")

def ask_training_games():
    while True:
        try:
            games = int(input("Extra training games? [0]: ").strip() or "0")
            if games >= 0:
                return games
        except ValueError:
            pass
        print("Please enter a non-negative number.")


def ask_human_symbol():
    while True:
        answer = input("Play as [x] X or [o] O? [o]: ").strip().lower()
        if answer in ("x", "o", ""):
            return CROSS if answer == "x" else CIRCLE
        print("Please enter x or o.")


def ask_play_again():
    while True:
        answer = input("Play again? [y] Yes / [n] No (default): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("", "n", "no"):
            return False
        print("Please enter y or n.")


def prepare_menace(path=None):
    path = Path(path) if path is not None else STATE_SPACE_PATH
    menace = Menace()
    if path.exists():
        load_state_space(menace, path)
        print(f"Loaded MENACE from {path}.")
    else:
        print("No saved MENACE found. Starting with a new one.")

    games = ask_training_games()
    if games:
        train(menace, games)
        print(f"Trained MENACE for {games} games.")
    if games or not path.exists():
        save_state_space(menace, path)
    return menace



def run():
    print("Welcome to:")
    print("""
▄▄▄▄▄▄▄▄   ▄▄▄▄▄▄      ▄▄▄▄             ▄▄▄▄▄▄▄▄     ▄▄        ▄▄▄▄             ▄▄▄▄▄▄▄▄    ▄▄▄▄    ▄▄▄▄▄▄▄▄ 
▀▀▀██▀▀▀   ▀▀██▀▀    ██▀▀▀▀█            ▀▀▀██▀▀▀    ████     ██▀▀▀▀█            ▀▀▀██▀▀▀   ██▀▀██   ██▀▀▀▀▀▀ 
   ██        ██     ██▀                    ██       ████    ██▀                    ██     ██    ██  ██       
   ██        ██     ██                     ██      ██  ██   ██                     ██     ██    ██  ███████  
   ██        ██     ██▄        █████       ██      ██████   ██▄        █████       ██     ██    ██  ██       
   ██      ▄▄██▄▄    ██▄▄▄▄█               ██     ▄██  ██▄   ██▄▄▄▄█               ██      ██▄▄██   ██▄▄▄▄▄▄ 
   ▀▀      ▀▀▀▀▀▀      ▀▀▀▀                ▀▀     ▀▀    ▀▀     ▀▀▀▀                ▀▀       ▀▀▀▀    ▀▀▀▀▀▀▀▀ 
    """)

    against_menace = ask_play_against_menace()
    if against_menace:
        menace = prepare_menace()
        human_symbol = ask_human_symbol()
        human = Player(human_symbol)
        players = (human, menace) if human_symbol == CROSS else (menace, human)
    else:
        players = (Player(CROSS), Player(CIRCLE))

    print("Choose fields using these numbers:\n 0 | 1 | 2\n---+---+---\n 3 | 4 | 5\n---+---+---\n 6 | 7 | 8")
    while True:
        game = Game(*players)
        while not game.game_over():
            print(game.board)
            game.turn()

        winner = game.winner()
        for player in game.players.values():
            player.learn(winner)
        if against_menace:
            save_state_space(menace, STATE_SPACE_PATH)
            print("MENACE learned from this game and was saved.")
        print(game.board)

        if winner != EMPTY:
            print(f"Congrats the player {LABELS[winner]} won the game!")
        else:
            print("The game ended in a draw!")
        if not ask_play_again():
            break

if __name__ == "__main__":
    run()
