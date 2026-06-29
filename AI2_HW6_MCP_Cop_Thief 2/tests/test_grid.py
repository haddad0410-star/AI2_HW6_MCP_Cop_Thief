"""Tests for grid mechanics."""
from src.constants import ActionType
from src.grid import apply_move, in_bounds, manhattan, neighbors, valid_moves
from src.models import Position


def pos(r, c):
    return Position(r, c)


def test_in_bounds():
    assert in_bounds(pos(0, 0), 5, 5)
    assert in_bounds(pos(4, 4), 5, 5)
    assert not in_bounds(pos(-1, 0), 5, 5)
    assert not in_bounds(pos(5, 0), 5, 5)
    assert not in_bounds(pos(0, 5), 5, 5)


def test_neighbors_center():
    n = neighbors(pos(2, 2), 5, 5)
    assert len(n) == 4


def test_neighbors_corner():
    n = neighbors(pos(0, 0), 5, 5)
    assert len(n) == 2


def test_neighbors_edge():
    n = neighbors(pos(0, 2), 5, 5)
    assert len(n) == 3


def test_valid_moves_no_barriers():
    moves = valid_moves(pos(2, 2), 5, 5, [])
    assert len(moves) == 4


def test_valid_moves_barrier_blocks():
    barrier = pos(1, 2)
    moves = valid_moves(pos(2, 2), 5, 5, [barrier])
    assert pos(1, 2) not in moves
    assert len(moves) == 3


def test_valid_moves_corner():
    moves = valid_moves(pos(0, 0), 5, 5, [])
    assert len(moves) == 2


def test_no_diagonal():
    moves = valid_moves(pos(2, 2), 5, 5, [], allow_diagonal=False)
    diagonals = [pos(1, 1), pos(1, 3), pos(3, 1), pos(3, 3)]
    for d in diagonals:
        assert d not in moves


def test_apply_move_up():
    p = apply_move(pos(2, 2), ActionType.MOVE_UP)
    assert p == pos(1, 2)


def test_apply_move_down():
    p = apply_move(pos(2, 2), ActionType.MOVE_DOWN)
    assert p == pos(3, 2)


def test_apply_move_left():
    p = apply_move(pos(2, 2), ActionType.MOVE_LEFT)
    assert p == pos(2, 1)


def test_apply_move_right():
    p = apply_move(pos(2, 2), ActionType.MOVE_RIGHT)
    assert p == pos(2, 3)


def test_apply_stay():
    p = apply_move(pos(2, 2), ActionType.STAY)
    assert p == pos(2, 2)


def test_manhattan():
    assert manhattan(pos(0, 0), pos(3, 4)) == 7
    assert manhattan(pos(2, 2), pos(2, 2)) == 0


def test_multiple_barriers():
    barriers = [pos(1, 2), pos(3, 2), pos(2, 1)]
    moves = valid_moves(pos(2, 2), 5, 5, barriers)
    assert pos(2, 3) in moves
    assert pos(1, 2) not in moves
