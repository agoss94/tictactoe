import argparse
import tkinter as tk
from pathlib import Path

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.constants import CIRCLE, CROSS, EMPTY, LABELS
from src.errors import InvalidStateError
from src.game import Game
from src.menace import Menace
from src.player import Player
from src.training import STATE_SPACE_PATH, load_state_space, save_state_space


class GuiPlayer(Player):
    def __init__(self, symbol):
        super().__init__(symbol)
        self.selected_index = None

    def move(self, board):
        if self.selected_index is None:
            raise InvalidStateError("Choose a board button first")
        index = self.selected_index
        self.selected_index = None
        return board.set(index, self.symbol)


class TicTacToeGUI:
    def __init__(self, root, human_symbol, state_path=STATE_SPACE_PATH):
        self.root = root
        self.root.title("Tic Tac Toe vs MENACE")
        self.state_path = Path(state_path)
        self.human = GuiPlayer(human_symbol)
        self.menace = Menace()
        if self.state_path.exists():
            load_state_space(self.menace, self.state_path)

        self.status = tk.Label(root)
        self.status.pack(pady=8)
        board_frame = tk.Frame(root)
        board_frame.pack(padx=10)
        self.buttons = []
        for index in range(9):
            button = tk.Button(
                board_frame,
                text=" ",
                width=4,
                height=2,
                font=("Arial", 20),
                command=lambda index=index: self.play(index),
            )
            button.grid(row=index // 3, column=index % 3)
            self.buttons.append(button)

        self.replay_button = tk.Button(root, text="Play again", command=self.new_game)
        self.replay_button.pack(pady=8)
        self.new_game()

    def new_game(self):
        self.human.selected_index = None
        players = (self.human, self.menace) if self.human.symbol == CROSS else (self.menace, self.human)
        self.game = Game(*players)
        self.replay_button.configure(state=tk.DISABLED)
        self.refresh()
        if self.game.current_player != self.human.symbol:
            self.root.after(0, self.play_menace)

    def play(self, index):
        if self.game.game_over() or self.game.current_player != self.human.symbol:
            return
        if index not in self.game.board.empty_fields():
            return
        self.human.selected_index = index
        self.game.turn()
        self.refresh()
        if self.game.game_over():
            self.finish_game()
        else:
            self.root.after(0, self.play_menace)

    def play_menace(self):
        if self.game.game_over() or self.game.current_player == self.human.symbol:
            return
        self.game.turn()
        self.refresh()
        if self.game.game_over():
            self.finish_game()

    def refresh(self):
        human_turn = self.game.current_player == self.human.symbol
        for index, button in enumerate(self.buttons):
            value = self.game.board.board[index]
            button.configure(
                text=LABELS[value],
                state=tk.NORMAL if human_turn and value == EMPTY and not self.game.game_over() else tk.DISABLED,
            )
        if not self.game.game_over():
            self.status.configure(text="Your turn" if human_turn else "MENACE's turn")

    def finish_game(self):
        winner = self.game.winner()
        self.menace.learn(winner)
        save_state_space(self.menace, self.state_path)
        if winner == EMPTY:
            result = "Draw!"
        elif winner == self.human.symbol:
            result = "You win!"
        else:
            result = "MENACE wins!"
        self.status.configure(text=result)
        self.replay_button.configure(state=tk.NORMAL)


def run(argv=None):
    parser = argparse.ArgumentParser(description="Play Tic Tac Toe against MENACE")
    parser.add_argument("symbol", choices=("x", "o"), type=str.lower, help="your symbol")
    args = parser.parse_args(argv)
    root = tk.Tk()
    TicTacToeGUI(root, CROSS if args.symbol == "x" else CIRCLE)
    root.mainloop()


if __name__ == "__main__":
    run()
