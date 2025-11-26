#!/usr/bin/python3
import sys
import importlib.util
import json
import os
import random
from typing import Any, Optional, TypeVar
from urllib.parse import parse_qs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game
from grid import Grid, Pos

HEADER = """
<!doctype html>
<html>
    <head>
        <meta charset="utf-8">
        <title>TITLE</title>
        <link rel="stylesheet" href="/style.css">
        <link rel="stylesheet" href="/bo.css">
    </head>
    <body>
"""
FOOTER = """
    </body>
</html>
"""
T = TypeVar("T")

def init_game(size: int) -> dict[str, Any]:
    return {
        "id": random.randrange(10 ** 8, 10 ** 9),
        "both": False,
        "board": game.checker(size),
        "history": [],
        "move": {},
    }

def load_game(identifier: int) -> dict[str, Any]:
    state = json.load(open(f"games/{identifier}", "r"))
    state["board"] = Grid(state["board"])
    state["move"] = {int(player): pos for player, pos in state["move"].items()}
    return state

def save_game(state: dict[str, Any]) -> None:
    state["board"] = state["board"].values
    json.dump(state, open(f"games/{state['id']}", "w"))
    state["board"] = Grid(state["board"])

def gen_title(state: dict[str, Any]) -> str:
    dims = state["board"].dims()
    return f"Bo, {dims[1]}x{dims[0]}, #{state['id']}"

def lobby_page(state: dict[str, Any]) -> str:
    return f"""
        <form action="server.py" method="post">
            <input type="hidden" name="id" value="{state["id"]}">
            <input type="hidden" name="player" value="0">
            <p>Game #{state["id"]}: waiting for opponent; submit to update.</p>
            <label>Board width: <input type="number" name="width"
                min="2" max="16" value="{state["board"].dims()[0]}"></label>
            <input type="submit">
        </form>
    """

def cell_td(board: "Grid[T]", player: T, pos: Pos, move: Optional[Pos]) -> str:
    active = (" checked" if (move is not None and move == pos) else "")
    radio = ("" if player is None or board[pos] == player else
        "<input type=\"radio\" name=\"move\"" +
        f"value=\"{pos[0]},{pos[1]}\"{active}>")
    return f"<td class=\"cell-{board[pos]}\">{radio}</td>"

def play_page(state: dict[str, Any], player: T) -> str:
    dims = state["board"].dims()
    nl = "\n"
    return f"""
        <form action="server.py" method="post">
            <input type="hidden" name="id" value="{state["id"]}">
            <input type="hidden" name="player" value="{player}">
            <input type="hidden" name="turn" value="{len(state["history"])}">
            {"<p>Waiting for opponent; resubmit to check.</p>"
                if len(state["move"]) == 1 else ""}
            <table>
            {nl.join("<tr>" + "".join(cell_td(
                state["board"], player, (row, col), state["move"].get(player)
            ) for col in range(dims[1])) + "</tr>" for row in range(dims[0]))}
            </table>
            <input type="submit">
        </form>
    """

def parse_move(pair: str) -> Pos:
    parts = pair.split(",")
    assert len(parts) == 2
    return (int(parts[0]), int(parts[1]))

def end_page(state: dict[str, Any]) -> str:
    dims = state["board"].dims()
    nl = "\n"
    state["board"] = state["board"].values
    state_json = json.dumps(state)
    state["board"] = Grid(state["board"])
    return f"""
        <p>Game over. {"White" if state["winner"] else "Black"} wins.</p>
        <table>
        {nl.join("<tr>" + "".join(cell_td(
            state["board"], None, (row, col), None
        ) for col in range(dims[1])) + "</tr>" for row in range(dims[0]))}
        </table>
        <p>Full game state (save for later analysis):
        <code>{state_json}</code></p>
    """

if __name__ == "__main__":
    try:
        form_data = parse_qs(sys.stdin.read())
        if "player" in form_data:
            player = int(form_data["player"][0])
        else:
            player = 1
        if "id" in form_data:
            state = load_game(int(form_data["id"][0]))
            if "width" in form_data:
                state["board"] = game.checker(int(form_data["width"][0]))
            elif "move" in form_data:
                turn = int(form_data.get("turn", [0])[0])
                if turn == len(state["history"]):
                    state["move"][player] = parse_move(form_data["move"][0])
                    if 0 in state["move"] and 1 in state["move"]:
                        outcome = game.play(state["board"], state["move"])
                        if isinstance(outcome, Grid):
                            state["history"].append(state["board"].values)
                            state["board"] = outcome
                        elif isinstance(outcome, int):
                            state["winner"] = outcome
                        state["move"] = {}
        else:
            for i in os.listdir("games"):
                state = load_game(int(i))
                if not state["both"]:
                    state["both"] = True
                    break
            else:
                state = init_game(4)
        save_game(state)
        print("Content-Type: text/html\n")
        print(HEADER.replace("TITLE", gen_title(state)))
        if "winner" in state:
            print(end_page(state))
        elif state["both"]:
            print(play_page(state, player))
        else:
            print(lobby_page(state))
        print(FOOTER)
    except BaseException as e:
        print("Content-Type: text/plain\n\n")
        print(f"error: {type(e)} {e}")
