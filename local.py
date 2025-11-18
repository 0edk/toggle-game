from typing import Optional

from grid import Grid, Pos, edge_nbhd, sample_state

def copy_group[T](
    source: Grid[T], target: Grid[Optional[T]], start: Pos
) -> None:
    if target[start] is None:
        dims: Pos = source.dims()
        assert target.dims() == dims
        colour: T = source[start]
        used: set[Pos] = set()
        to_use: set[Pos] = {start}
        while to_use:
            focus = to_use.pop()
            used.add(focus)
            target[focus] = colour
            for nb in edge_nbhd(dims, focus):
                if nb not in used and source[nb] == colour:
                    to_use.add(nb)

def alive[T](colours: Grid[T], start: Pos) -> bool:
    return all([
        colours[start] == colours[(start[0] + 1, start[1] + 1)],
        colours[(start[0] + 1, start[1])] == colours[(start[0], start[1] + 1)],
        colours[start] != colours[(start[0] + 1, start[1])],
    ])

def copy_live[T](colours: Grid[T]) -> Optional[Grid[Optional[T]]]:
    dims: Pos = colours.dims()
    out: Grid[Optional[T]] = Grid.filled(dims, None)
    any_alive: bool = False
    for row in range(dims[0] - 1):
        for col in range(dims[1] - 1):
            if alive(colours, (row, col)):
                for i in range(2):
                    for j in range(2):
                        copy_group(colours, out, (row + i, col + j))
                any_alive = True
    return out if any_alive else None

def fill_gaps[T](colours: Grid[T]) -> None:
    pass

def group_sizes[T](colours: Grid[T]) -> dict[T, list[int]]:
    pass

def winner[T](sizes: dict[T, list[int]]) -> T:
    pass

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
