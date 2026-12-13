from src.constants import EMPTY
from src.positions import all_positions
from src.symmetry import canonical, transformer
import random


class Menace:

    def __init__(self):
        self.state_space = all_positions(canonical)
        self.history = []
        for next_moves in self.state_space.values():
            for move in next_moves:
                move.weight = 3

    def move(self, board):
        canonical_board = canonical(board)
        f = transformer(canonical_board, board)
        next_moves = self.state_space[canonical_board]
        result = random.choices(next_moves, [board.weight for board in next_moves], k=1)[0]
        self.history.append(result)
        return f(result)

    def learn(self, winner):
        for move in self.history:
            if winner == move.last_symbol():
                adjustment = 3
            elif winner == EMPTY:
                adjustment = 1
            else:
                adjustment = -1
            move.weight = max(1, move.weight + adjustment)
        self.history.clear()


