import random
from typing import Optional, TypeAlias, TypeVar

Pos: TypeAlias = tuple[int, int]
T = TypeVar("T")

class Grid:
    def __init__(self, values: list[list[T]]):
        assert isinstance(values, list) and isinstance(values[0], list)
        self.values = values

    def __getitem__(self, index: Pos) -> T:
        return self.values[index[0]][index[1]]

    def __setitem__(self, index: Pos, value: T):
        self.values[index[0]][index[1]] = value

    def __str__(self) -> str:
        return "\n".join(" ".join(
            str([".", "#"][x] if isinstance(x, bool) else x) for x in row
        ) for row in self.values)

    def dims(self) -> Pos:
        return (len(self.values), len(self.values[0]))

    @staticmethod
    def filled(dims: Pos, default: T) -> "Grid[T]":
        return Grid([
            [default for _ in range(dims[1])] for _ in range(dims[0])
        ])

def edge_nbhd(dims: Pos, start: Pos) -> set[Pos]:
    s: set[Pos] = set()
    if start[0] + 1 < dims[0]:
        s.add((start[0] + 1, start[1]))
    if start[1] + 1 < dims[0]:
        s.add((start[0], start[1] + 1))
    if start[0] > 0:
        s.add((start[0] - 1, start[1]))
    if start[1] > 0:
        s.add((start[0], start[1] - 1))
    return s

def sample_state(width: int) -> "Grid[int]":
    return Grid([[random.random() < 0.5 for _ in range(width)]
        for _ in range(width)])
