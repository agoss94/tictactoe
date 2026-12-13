from src.board import Board
from src.constants import CROSS, CIRCLE, EMPTY
from src.menace import Menace


def test_one_menace_plays_and_learns_for_both_sides(monkeypatch):
    monkeypatch.setattr("src.menace.random.choices", lambda moves, weights, k: [moves[0]])
    menace = Menace()

    after_cross = menace.move(Board())
    after_circle = menace.move(after_cross)
    cross_move, circle_move = menace.history

    assert after_cross.last_symbol() == CROSS
    assert after_circle.last_symbol() == CIRCLE
    assert cross_move.weight == circle_move.weight == 3

    menace.learn(CROSS)

    assert cross_move.weight == 6
    assert circle_move.weight == 2
    assert menace.history == []


def test_menace_rewards_a_draw_for_both_sides(monkeypatch):
    monkeypatch.setattr("src.menace.random.choices", lambda moves, weights, k: [moves[0]])
    menace = Menace()
    after_cross = menace.move(Board())
    menace.move(after_cross)
    moves = list(menace.history)

    menace.learn(EMPTY)

    assert [move.weight for move in moves] == [4, 4]
