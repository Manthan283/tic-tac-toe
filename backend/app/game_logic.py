from typing import List, Optional, Tuple

# Board positions 0..8 mapping to 3x3 grid
WINNING_COMBINATIONS = [
    (0,1,2), (3,4,5), (6,7,8),
    (0,3,6), (1,4,7), (2,5,8),
    (0,4,8), (2,4,6)
]

def initial_board() -> List[Optional[str]]:
    return [None] * 9

def winner(board: List[Optional[str]]) -> Optional[str]:
    for a,b,c in WINNING_COMBINATIONS:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None

def board_full(board: List[Optional[str]]) -> bool:
    return all(cell is not None for cell in board)

def apply_move(board: List[Optional[str]], position: int, symbol: str) -> Tuple[List[Optional[str]], Optional[str]]:
    # Validate position
    if position < 0 or position > 8:
        raise ValueError("position out of range")
    if symbol not in ('X','O'):
        raise ValueError("invalid symbol")
    if board[position] is not None:
        raise ValueError("cell occupied")
    new_board = board.copy()
    new_board[position] = symbol
    win = winner(new_board)
    if win:
        return new_board, win
    if board_full(new_board):
        return new_board, "draw"
    return new_board, None
