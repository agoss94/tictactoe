import pytest

from src.board import Board
from src.constants import CROSS
from src.main import ask_human_symbol, ask_play_again, ask_play_against_menace, prepare_menace, run
from src.menace import Menace
from src.training import load_state_space, save_state_space


def test_run_completes_with_cross_winning(monkeypatch, capsys):
    moves = [0, 3, 1, 4, 2]
    answers = iter(["n", *map(str, moves), "n"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    run()

    output = capsys.readouterr().out
    assert "Welcome to:" in output
    assert "Congrats the player X won the game!" in output


def test_run_completes_with_a_draw(monkeypatch, capsys):
    moves = [0, 1, 2, 4, 3, 5, 7, 6, 8]
    answers = iter(["", *map(str, moves), "n"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    run()

    output = capsys.readouterr().out
    assert "Welcome to:" in output
    assert "The game ended in a draw!" in output


@pytest.mark.parametrize("answer", ["y", "Y", "yes", " YES "])
def test_menace_prompt_accepts_yes(monkeypatch, answer):
    monkeypatch.setattr("builtins.input", lambda prompt: answer)

    assert ask_play_against_menace()


@pytest.mark.parametrize("answer", ["", "n", "N", "no", " NO "])
def test_menace_prompt_accepts_no(monkeypatch, answer):
    monkeypatch.setattr("builtins.input", lambda prompt: answer)

    assert not ask_play_against_menace()


def test_menace_prompt_retries_invalid_answer(monkeypatch, capsys):
    answers = iter(["0", "maybe", "y"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    assert ask_play_against_menace()
    assert capsys.readouterr().out.count("Please enter y or n.") == 2


def test_replay_prompt_retries_invalid_answer(monkeypatch, capsys):
    answers = iter(["maybe", "Y"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    assert ask_play_again()
    assert "Please enter y or n." in capsys.readouterr().out


def test_prepare_menace_loads_saved_weights_without_extra_training(monkeypatch, tmp_path):
    path = tmp_path / "menace.json"
    menace = Menace()
    menace.state_space[Board()][0].weight = 9
    save_state_space(menace, path)
    monkeypatch.setattr("builtins.input", lambda prompt: "")

    loaded = prepare_menace(path)

    assert loaded.state_space[Board()][0].weight == 9


def test_prepare_menace_can_train_and_save_more(monkeypatch, tmp_path):
    path = tmp_path / "menace.json"
    menace = Menace()
    menace.state_space[Board()][0].weight = 9
    save_state_space(menace, path)
    monkeypatch.setattr("builtins.input", lambda prompt: "2")
    seen = []

    def fake_train(loaded, games):
        seen.append((loaded.state_space[Board()][0].weight, games))
        loaded.state_space[Board()][0].weight += 2

    monkeypatch.setattr("src.main.train", fake_train)

    prepare_menace(path)

    assert seen == [(9, 2)]
    assert load_state_space(Menace(), path).state_space[Board()][0].weight == 11


def test_run_creates_and_saves_menace_after_human_game(monkeypatch, tmp_path):
    path = tmp_path / "menace.json"
    monkeypatch.setattr("src.main.STATE_SPACE_PATH", path)
    answers = iter(["y", "", "x", "n"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    monkeypatch.setattr(
        "src.player.Player.move",
        lambda self, board: board.set(min(board.empty_fields()), self.symbol),
    )

    run()

    assert path.exists()
    assert load_state_space(Menace(), path).state_space[Board()]


def test_human_can_choose_cross(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "X")

    assert ask_human_symbol() == CROSS


def test_replay_keeps_the_same_menace_and_saves_each_game(monkeypatch, capsys):
    menace = Menace()
    prepared = []
    saved = []

    def prepare():
        prepared.append(menace)
        return menace

    monkeypatch.setattr("src.main.prepare_menace", prepare)
    monkeypatch.setattr("src.main.save_state_space", lambda player, path: saved.append(player))
    answers = iter(["y", "x", "y", "n"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    monkeypatch.setattr(
        "src.player.Player.move",
        lambda self, board: board.set(min(board.empty_fields()), self.symbol),
    )

    run()

    assert prepared == [menace]
    assert saved == [menace, menace]
    assert capsys.readouterr().out.count("MENACE learned from this game") == 2


def test_replay_starts_a_fresh_human_game(monkeypatch, capsys):
    moves = [0, 3, 1, 4, 2]
    answers = iter(["n", *map(str, moves), "y", *map(str, moves), "n"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    run()

    assert capsys.readouterr().out.count("Congrats the player X won the game!") == 2
