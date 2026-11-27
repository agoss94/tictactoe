import pytest

from src.board import Board
from src.constants import CIRCLE, CROSS
from src.menace import Menace
from src.symmetry import canonical, orbit


@pytest.fixture
def menace_with_moves(monkeypatch):
    board = Board((CROSS, 0, 0, CIRCLE, 0, CROSS, 0, CIRCLE, 0))
    canonical_board = canonical(board)
    moves = [canonical_board.set(2, CROSS), canonical_board.set(4, CROSS)]
    monkeypatch.setattr("src.menace.all_positions", lambda key_function: {canonical_board: moves})
    return Menace(), board, moves


def test_move_uses_weights_and_maps_back_to_the_original_orientation(monkeypatch, menace_with_moves):
    menace, board, moves = menace_with_moves
    chosen = moves[0]

    def choose(population, weights, k):
        assert population == moves
        assert weights == [3, 3]
        assert k == 1
        return [chosen]

    monkeypatch.setattr("src.menace.random.choices", choose)
    result = menace.move(board)

    assert result in orbit(chosen)
    assert sum(before != after for before, after in zip(board.board, result.board)) == 1
    assert all(before == 0 or before == after for before, after in zip(board.board, result.board))
    assert menace.history == [chosen]


@pytest.mark.parametrize(
    ("winner", "starting_weight", "expected_weight"),
    [(CROSS, 3, 6), (0, 3, 4), (CIRCLE, 3, 2), (CIRCLE, 1, 1)],
)
def test_learn_adjusts_recorded_moves_and_clears_history(
    menace_with_moves, winner, starting_weight, expected_weight
):
    menace, _, moves = menace_with_moves
    moves[0].weight = starting_weight
    menace.history.append(moves[0])

    menace.learn(winner)

    assert moves[0].weight == expected_weight
    assert moves[1].weight == 3
    assert menace.history == []
