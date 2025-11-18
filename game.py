from typing import Optional, TypeVar

import score
from grid import Grid, Pos

T = TypeVar("T")

def move_valid(board: "Grid[T]", move: dict[T, Pos]) -> bool:
    return all(board[place] != player for player, place in move.items())

def make_move(board: "Grid[T]", move: dict[T, Pos]) -> None:
    for player, place in move.items():
        board[place] = player

def play(board: "Grid[T]", move: dict[T, Pos]) -> None | T | "Grid[T]":
    if move_valid(board, move):
        make_move(board, move)
        living = score.copy_live(board)
        if living is None:
            return score.winner(score.group_sizes(board))
        else:
            score.fill_gaps(living)
            return living
    return None

def checker(size: int) -> "Grid[bool]":
    return Grid([[(i + j) % 2 for j in range(size)] for i in range(size)])
