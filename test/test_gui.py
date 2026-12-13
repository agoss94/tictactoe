from types import SimpleNamespace

from src.constants import CIRCLE, CROSS, EMPTY
from src.gui import GuiPlayer, TicTacToeGUI, run
from src.board import Board


class FakeWidget:
    def __init__(self, parent, **options):
        self.options = options

    def pack(self, **options):
        pass

    def grid(self, **options):
        pass

    def configure(self, **options):
        self.options.update(options)


class FakeRoot:
    def __init__(self):
        self.pending = []

    def title(self, text):
        pass

    def after(self, delay, callback):
        self.pending.append(callback)

    def run_pending(self):
        while self.pending:
            self.pending.pop(0)()


class FakeMenace:
    def __init__(self):
        self.results = []

    def move(self, board):
        symbol = CROSS if board.last_symbol() == EMPTY else -board.last_symbol()
        return board.set(min(board.empty_fields()), symbol)

    def learn(self, winner):
        self.results.append(winner)


def test_gui_player_uses_the_selected_button():
    player = GuiPlayer(CIRCLE)
    player.selected_index = 4

    board = player.move(Board())

    assert board.board[4] == CIRCLE
    assert player.selected_index is None


def test_gui_plays_saves_and_replays(monkeypatch, tmp_path):
    import src.gui as gui_module

    monkeypatch.setattr(
        gui_module,
        "tk",
        SimpleNamespace(Label=FakeWidget, Frame=FakeWidget, Button=FakeWidget,
                        NORMAL="normal", DISABLED="disabled"),
    )
    monkeypatch.setattr(gui_module, "Menace", FakeMenace)
    saved = []
    monkeypatch.setattr(gui_module, "save_state_space", lambda menace, path: saved.append(menace))
    root = FakeRoot()
    window = TicTacToeGUI(root, CROSS, tmp_path / "menace.json")

    window.play(0)
    root.run_pending()
    window.play(3)
    root.run_pending()
    window.play(6)

    assert window.status.options["text"] == "You win!"
    assert window.buttons[6].options["text"] == "X"
    assert window.replay_button.options["state"] == "normal"
    assert saved == [window.menace]
    assert window.menace.results == [CROSS]

    window.new_game()

    assert window.game.board == Board()
    assert window.buttons[0].options["state"] == "normal"
    assert window.replay_button.options["state"] == "disabled"


def test_gui_starts_menace_when_human_plays_circle(monkeypatch, tmp_path):
    import src.gui as gui_module

    monkeypatch.setattr(
        gui_module,
        "tk",
        SimpleNamespace(Label=FakeWidget, Frame=FakeWidget, Button=FakeWidget,
                        NORMAL="normal", DISABLED="disabled"),
    )
    monkeypatch.setattr(gui_module, "Menace", FakeMenace)
    root = FakeRoot()

    window = TicTacToeGUI(root, CIRCLE, tmp_path / "menace.json")
    root.run_pending()

    assert window.game.board.board[0] == CROSS
    assert window.status.options["text"] == "Your turn"
    assert window.buttons[0].options["state"] == "disabled"


def test_gui_run_accepts_uppercase_symbol(monkeypatch):
    import src.gui as gui_module

    root = SimpleNamespace(mainloop=lambda: None)
    monkeypatch.setattr(gui_module.tk, "Tk", lambda: root)
    chosen = []
    monkeypatch.setattr(gui_module, "TicTacToeGUI", lambda window, symbol: chosen.append((window, symbol)))

    run(["O"])

    assert chosen == [(root, CIRCLE)]
