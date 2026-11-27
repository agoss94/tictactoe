import pytest

from src.board import Board
from src.symmetry import D4, canonical, e, orbit, r, r2, r3, s, sr, sr2, sr3, transformer


# This reachable position has no rotational or reflectional symmetry.
BOARD = Board((1, 0, 0, -1, 0, 1, 0, -1, 0))


@pytest.mark.parametrize(
    ("transform", "expected"),
    [
        (e, (1, 0, 0, -1, 0, 1, 0, -1, 0)),
        (r, (0, -1, 1, -1, 0, 0, 0, 1, 0)),
        (r2, (0, -1, 0, 1, 0, -1, 0, 0, 1)),
        (r3, (0, 1, 0, 0, 0, -1, 1, -1, 0)),
        (s, (0, 0, 1, 1, 0, -1, 0, -1, 0)),
        (sr, (1, -1, 0, 0, 0, -1, 0, 1, 0)),
        (sr2, (0, -1, 0, -1, 0, 1, 1, 0, 0)),
        (sr3, (0, 1, 0, -1, 0, 0, 0, -1, 1)),
    ],
)
def test_each_symmetry_transform(transform, expected):
    assert transform(BOARD) == Board(expected)
    assert len(transform(BOARD).board) == 9


def test_orbit_contains_all_eight_distinct_transformations():
    assert len(D4) == 8
    assert orbit(BOARD) == {transform(BOARD) for transform in D4}
    assert len(orbit(BOARD)) == 8


def test_orbit_deduplicates_symmetric_positions():
    assert len(orbit(Board())) == 1
    assert len(orbit(Board().set(4, 1))) == 1


def test_canonical_is_the_lexicographically_smallest_position():
    expected = Board((0, -1, 0, -1, 0, 1, 1, 0, 0))
    assert canonical(BOARD) == expected
    assert all(canonical(position) == expected for position in orbit(BOARD))


@pytest.mark.parametrize("transform", [e, r, r2, r3, s, sr, sr2, sr3])
def test_transformer_maps_between_positions_in_the_same_orbit(transform):
    target = transform(BOARD)
    assert transformer(BOARD, target)(BOARD) == target


def test_transformer_rejects_positions_from_different_orbits():
    with pytest.raises(ValueError, match="not in the same orbit"):
        transformer(BOARD, Board())
