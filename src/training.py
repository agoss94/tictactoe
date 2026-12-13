import json
from pathlib import Path

from src.board import Board
from src.game import Game


STATE_SPACE_PATH = Path(__file__).resolve().parent.parent / "menace_state.json"


def train(menace, games):
    if games < 0:
        raise ValueError("Number of games must be non-negative")

    for _ in range(games):
        game = Game(menace, menace)
        while not game.game_over():
            game.turn()
        menace.learn(game.winner())
    return menace


def save_state_space(menace, path):
    state_space = [
        {
            "board": list(board.board),
            "moves": [
                {"board": list(move.board), "weight": move.weight}
                for move in moves
            ],
        }
        for board, moves in menace.state_space.items()
    ]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(state_space, file, indent=2)


def load_state_space(menace, path):
    with open(path, "r", encoding="utf-8") as file:
        state_space = json.load(file)

    menace.state_space = {
        Board(tuple(position["board"])): [
            _weighted_board(move) for move in position["moves"]
        ]
        for position in state_space
    }
    menace.history.clear()
    return menace


def _weighted_board(data):
    board = Board(tuple(data["board"]))
    board.weight = data["weight"]
    return board
