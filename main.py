import heapq
import random
from typing import Optional, TypeAlias, TypeVar

T = TypeVar('T')
Pos: TypeAlias = tuple[int, int]
Trait: TypeAlias = tuple[bool, int]

class Grid[T]:
    def __init__(self, values: list[list[T]]):
        self.values = values

    def __getitem__(self, index: Pos) -> T:
        return self.values[index[0]][index[1]]

    def __setitem__(self, index: Pos, value: T):
        self.values[index[0]][index[1]] = value

    def __str__(self) -> str:
        return "\n".join(" ".join(
            str(int(x) if isinstance(x, bool) else x) for x in row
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

def corner_nbhd(dims: Pos, start: Pos) -> set[Pos]:
    s: set[Pos] = set()
    if start[0] + 1 < dims[0] and start[1] + 1 < dims[1]:
        s.add((start[0] + 1, start[1] + 1))
    if start[0] > 0 and start[1] + 1 < dims[1]:
        s.add((start[0] - 1, start[1] + 1))
    if start[0] > 0 and start[1] > 0:
        s.add((start[0] - 1, start[1] - 1))
    if start[0] + 1 < dims[0] and start[1] > 0:
        s.add((start[0] + 1, start[1] - 1))
    return s

def add_link(graph: dict[int, set[int]], i: int, j: int) -> None:
    if i != j:
        graph[i].add(j)
        graph[j].add(i)

def inc_second(pair: Trait) -> Trait:
    return (pair[0], pair[1] + 1)

def groups(colours: Grid[bool]) -> tuple[
    Grid[int], dict[int, set[int]], dict[int, Trait]]:
    dims: Pos = colours.dims()
    assignments: Grid[Optional[int]] = Grid.filled(dims, None)
    nbhds: dict[int, set[int]] = {}
    traits: dict[int, Trait] = {}
    to_group: set[Pos] = {(0, 0)}
    last_group: int = 0
    group_index: int = 0
    while to_group:
        start = to_group.pop()
        assert assignments[start] is None
        for p in edge_nbhd(dims, start):
            if colours[p] == colours[start]:
                if assignments[p] is not None:
                    group_index = assignments[p]
                    break
        else:
            group_index = last_group
        if group_index not in nbhds:
            nbhds[group_index] = set()
            traits[group_index] = (colours[start], 0)
        to_extend: set[Pos] = {start}
        while to_extend:
            focus = to_extend.pop()
            if assignments[focus] is None:
                assignments[focus] = group_index
                traits[group_index] = inc_second(traits[group_index])
                for p in edge_nbhd(dims, focus):
                    if colours[p] == colours[focus]:
                        to_extend.add(p)
                    elif assignments[p] is None:
                        to_group.add(p)
                    else:
                        add_link(nbhds, group_index, assignments[p])
                for p in corner_nbhd(dims, focus):
                    if assignments[p] is None:
                        to_group.add(p)
                    else:
                        add_link(nbhds, group_index, assignments[p])
            to_group.discard(focus)
        if group_index == last_group:
            last_group += 1
    return assignments, nbhds, traits

def capture(nbhds: dict[int, set[int]], traits: dict[int, Trait]):
    for index, trait in sorted(traits.items(), key=lambda pair: pair[1][1]):
        print("capture?", index, trait)
        own_colour = trait[0]
        if all(traits[n][0] != own_colour for n in nbhds[index]):
            traits[index] = (not own_colour, trait[1])

def sample_state(width: int) -> Grid[bool]:
    return Grid([[random.random() < 0.5 for _ in range(width)]
        for _ in range(width)])

def demo(width: int) -> None:
    colours = sample_state(width)
    group, graph, own = groups(colours)
    capture(graph, own)
    print(colours, "", group, graph, own, sep="\n")
