import json

import pytest

from src.board import Board
from src.menace import Menace
from src.training import load_state_space, save_state_space, train


def test_train_updates_the_supplied_menace():
    menace = Menace()

    assert train(menace, 1) is menace

    assert menace.history == []
    assert any(
        move.weight != 3
        for moves in menace.state_space.values()
        for move in moves
    )


def test_train_rejects_negative_game_count():
    with pytest.raises(ValueError):
        train(Menace(), -1)


def test_state_space_json_round_trip_and_resume_training(tmp_path):
    menace = Menace()
    opening = menace.state_space[Board()][0]
    opening.weight = 9
    path = tmp_path / "menace.json"

    save_state_space(menace, path)
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert len(saved) == len(menace.state_space)

    restored = Menace()
    assert load_state_space(restored, path) is restored
    assert restored.state_space.keys() == menace.state_space.keys()
    for board, moves in menace.state_space.items():
        assert [move.board for move in restored.state_space[board]] == [
            move.board for move in moves
        ]
        assert [move.weight for move in restored.state_space[board]] == [
            move.weight for move in moves
        ]

    assert train(restored, 1) is restored
