# Bo
"Bo" comes from "binary" and "go", and is the name for a board game based around a grid of cells, each in one of two states.
[Go already has simple rules]( https://en.wikipedia.org/wiki/Go_%28game%29 ), but it uses three states (empty, black, white) per cell of the board.
Could we use just two states, to simplify below go?

Bo feels similar to noughts and crosses, and might turn out similarly straightforward to solve.
Currently, no solutions are known, nor good strategies (let's go gambling!).

0edk and S.A.H. developed the game concept.
0edk implemented it as a browser game; S.A.H. picked the name.

## Rules
1. Each game has two **players**, **0** and **1**.
    They may take alternate labels, such as black and white.
2. The **board** is a rectangular grid of **cells**, starting in some arrangement of 0s and 1s.
    We recommend square boards 4, 8, 16, etc cells wide ($2^n$ for $n \ge 2$), and starting with a checker pattern (the cell at $(x, y)$ holds the value $x + y \mod 2$).
3. During each **turn**, each player secretly picks a cell that matches the opponent's value.
    That is, 0 picks a cell with value 1, and 1 picks a cell with value 0.
4. When (and only when) both players have picked, their choices are simultaneously revealed and acted upon.
5. The two selected cells are each negated: the 0 turns to 1, and the 1 turns to 0.
6. A **friend** of a cell is a different cell that has the same value.
7. The **group** of a cell is the union of the set holding that cell and the groups of each edge-adjacent (up to four) friend.
    Intuitively, this is the same as the grouping rule in go.
8. A group is **alive** iff at least one cell $C$ in the group has a diagonally-adjacent friend $D$, where the two edge-adjacent neighours shared between $C$ and $D$ are both non-friends of $C$.
    That is, iff this shape (or its rotated form) exists, the groups of each cell in that shape are each alive:
    | | |
    |-|-|
    |1|0|
    |0|1|
    
    This differs from go's capture rule.
    Go's capture rule cannot apply here.
10. If, after a turn, all groups in the board are non-alive, the game may end.
    Find the greatest group cardinality that exists on the board in exactly one value.
    The value of such a group is the **winner**.
    If no such cardinality exists, the game continues.
11. If the game continues after a turn, non-alive groups are replaced before the next turn.
    Each cell in any non-alive group has its value set to that of cells in the first alive group reached by a taxicab walk away from that cell.
    There shouldn't be any ties in that.
12. If applying rules after a turn exactly repeats a preceding board state, the game may end as a **tie**, per whim of the players.

## Example
Assume a 4x4 board.
It starts as follows, per rule 2:

| | | | |
|-|-|-|-|
|0|1|0|1|
|1|0|**1**|0|
|0|1|**0**|1|
|1|0|1|0|

0 and 1 secretly pick cells for the first turn.
0 must pick a 1, and 1 must pick a 0.
Say they pick the cells shown in bold.

Per rule 5, those two cells change:

| | | | |
|-|-|-|-|
|0|1|0|**1**|
|1|0|0|0|
|0|1|1|1|
|1|0|1|**0**|

All groups are alive, except for the one-cell groups of the corner cells now shown in bold.
Rule 10 applies:

| | | | |
|-|-|-|-|
|0|1|0|**0**|
|1|0|0|0|
|0|1|1|1|
|1|0|1|**1**|

Players pick their next moves.

| | | | |
|-|-|-|-|
|0|1|0|0|
|**1**|0|0|0|
|0|1|1|1|
|1|**0**|1|1|

Negating by rule 5:

| | | | |
|-|-|-|-|
|0|1|0|0|
|**0**|0|0|0|
|0|1|1|1|
|1|**1**|1|1|

No groups here are alive, so rule 9 applies.
There's a one-cell group of 1, an eight-cell group of 0, and a seven-cell group of 1.
8 is the largest cardinality, and only 0 has such a group, so 0 wins.

## Usage
1. Find a web-server that can run Python CGI scripts
2. Copy `server.py`, `game.py`, `grid.py`, and `score.py` to the directory for CGI scripts
3. Ensure those files have execute permission set
4. Copy `style.css` to `bo.css` in the website root
5. Access `server.py`, at a URL that'll resemble `https://example.org/cgi-bin/server.py`
6. Follow instructions to set up the game
7. Pick a radio-button for a cell to indicate your move
8. Click Submit as instructed
9. Return to 7 until the game ends
