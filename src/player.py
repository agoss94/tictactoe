from src.errors import InvalidStateError
from src.constants import LABELS

class Player:

    def __init__(self, symbol):
        self.symbol = symbol

    def move(self, board):
        while True:
            try:
                fields = ", ".join(map(str, sorted(board.empty_fields())))
                index = int(input(f"{LABELS[self.symbol]}, choose a field ({fields}): "))
                return board.set(index, self.symbol)
            except ValueError:
                print("Please enter a valid number")
                continue
            except InvalidStateError:
                print("Please choose an empty field")
                continue
            except IndexError:
                print("The number must be between 0-8")

    def learn(self, winner):
        pass
