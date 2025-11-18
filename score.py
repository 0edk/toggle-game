from typing import Optional, TypeVar

from grid import Grid, Pos, edge_nbhd, sample_state

T = TypeVar("T")

def group_and_nbhd(
    colours: "Grid[T]", start: Pos
) -> "tuple[T, set[Pos], set[Pos]]":
    dims: Pos = colours.dims()
    colour: T = colours[start]
    used: set[Pos] = set()
    to_use: set[Pos] = {start}
    nbhd: set[Pos] = set()
    while to_use:
        focus = to_use.pop()
        used.add(focus)
        for nb in edge_nbhd(dims, focus):
            if colours[nb] == colour:
                if nb not in used:
                    to_use.add(nb)
            else:
                nbhd.add(nb)
    return (colour, used, nbhd)

def copy_group(
    source: "Grid[T]", target: "Grid[Optional[T]]", start: Pos
) -> None:
    if target[start] is None:
        colour, group, _ = group_and_nbhd(source, start)
        for focus in group:
            target[focus] = colour

def alive(colours: "Grid[T]", start: Pos) -> bool:
    return all([
        colours[start] == colours[(start[0] + 1, start[1] + 1)],
        colours[(start[0] + 1, start[1])] == colours[(start[0], start[1] + 1)],
        colours[start] != colours[(start[0] + 1, start[1])],
    ])

def copy_live(colours: "Grid[T]") -> "Optional[Grid[Optional[T]]]":
    dims: Pos = colours.dims()
    out: "Grid[Optional[T]]" = Grid.filled(dims, None)
    any_alive: bool = False
    for row in range(dims[0] - 1):
        for col in range(dims[1] - 1):
            if alive(colours, (row, col)):
                for i in range(2):
                    for j in range(2):
                        copy_group(colours, out, (row + i, col + j))
                any_alive = True
    return out if any_alive else None

def fill_gaps(colours: "Grid[Optional[T]]") -> None:
    dims: Pos = colours.dims()
    for row in range(dims[0]):
        for col in range(dims[1]):
            if colours[(row, col)] is None:
                _, group, nbhd = group_and_nbhd(colours, (row, col))
                nb_colours = set(colours[p] for p in nbhd)
                if len(nb_colours) == 1:
                    colour = nb_colours.pop()
                    for p in group:
                        colours[p] = colour
                else:
                    raise NotImplementedError

def group_sizes(colours: "Grid[T]") -> dict[T, list[int]]:
    dims: Pos = colours.dims()
    to_group: set[Pos] = {(0, 0)}
    assignments: Grid[Optional[int]] = Grid.filled(dims, None)
    sizes: dict[T, list[int]] = {}
    while to_group:
        focus = to_group.pop()
        if assignments[focus] is None:
            colour, group, nbhd = group_and_nbhd(colours, focus)
            if colour not in sizes:
                sizes[colour] = []
            sizes[colour].append(len(group))
            index_used = len(sizes[colour]) - 1
            for p in group:
                assignments[p] = index_used
            to_group |= nbhd
    return sizes

def winner(sizes: dict[T, list[int]]) -> T:
    for player in sizes:
        sizes[player].sort(reverse=True)
    return max(sizes.items(), key=lambda pair: pair[1])[0]

def demo(size: int) -> None:
    board = sample_state(size)
    print(board, "\n---")
    reduced = copy_live(board)
    if reduced is None:
        sizes = group_sizes(board)
        print(sizes, winner(sizes))
    else:
        print(reduced, "\n---")
        fill_gaps(reduced)
        print(reduced)
