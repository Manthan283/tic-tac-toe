import pytest
from app.game_logic import initial_board, apply_move, winner, board_full

def test_initial_board():
    b = initial_board()
    assert b == [None]*9

def test_apply_and_win():
    b = initial_board()
    b, out = apply_move(b, 0, 'X')
    assert out is None
    b, out = apply_move(b, 1, 'X')
    # can't place same symbol twice in a row on server; but apply_move is pure logic. Simulate winning:
    b = ['X','X','X', None, None, None, None, None, None]
    assert winner(b) == 'X'

def test_draw():
    b = ['X','O','X','X','X','O','O','X','O']
    assert board_full(b)
    assert winner(b) is None
