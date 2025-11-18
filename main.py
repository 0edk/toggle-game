import heapq
import itertools
from typing import Optional, TypeAlias, TypeVar
from grid import Grid, Pos

Trait: TypeAlias = tuple[bool, int]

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

def capture(
    nbhds: dict[int, set[int]], traits: dict[int, Trait], index: int
) -> None:
    own_colour = traits[index][0]
    nbhd = nbhds[index]
    merged_nodes = nbhd | {index}
    traits[index] = (
        not own_colour,
        sum(traits[n][1] for n in merged_nodes),
    )
    new_nbhd: set[int] = set()
    for n in merged_nodes:
        new_nbhd |= nbhds[n]
    new_nbhd -= merged_nodes
    nbhds[index] = new_nbhd
    for n in new_nbhd:
        nbhds[n] -= merged_nodes
        nbhds[n].add(index)
    for n in nbhd:
        del nbhds[n]
        traits[n] = (traits[n][0], 0)

def capturable(
    nbhds: dict[int, set[int]], traits: dict[int, Trait], index: int
) -> bool:
    own_colour = traits[index][0]
    return all(traits[n][0] != own_colour for n in nbhds[index])

def resolve_captures(
    nbhds: dict[int, set[int]], traits: dict[int, Trait]
) -> bool:
    if all(capturable(nbhds, traits, i) for i in nbhds):
        return True
    def weight(pair: tuple[int, Trait]) -> int:
        return pair[1][1]
    for size, layer in itertools.groupby(
            sorted(traits.items(), key=weight), key=weight):
        for index, trait in layer:
            own_colour = trait[0]
            if index in nbhds:
                nbhd = nbhds[index]
                if capturable(nbhds, traits, index):
                    capture(nbhds, traits, index)
    return False

def rebuild(assignments: Grid[int], traits: dict[int, Trait]) -> Grid[bool]:
    dims = assignments.dims()
    new_board: Grid[bool] = Grid.filled(dims, False)
    for row in range(dims[0]):
        for col in range(dims[1]):
            new_board[(row, col)] = traits[assignments[(row, col)]][0]
    return new_board

def demo(width: int) -> None:
    colours = sample_state(width)
    print(colours)
    group, graph, own = groups(colours)
    print(group, graph, own, sep="\n")
    if resolve_captures(graph, own):
        print("end of game")
    else:
        print("after captures:", rebuild(group, own), "", sep="\n")
    print("", group, graph, own, sep="\n")
