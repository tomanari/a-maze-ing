*This project has been created as part of the 42 curriculum by malves-a, mtomanar.*

# 🌀 A-Maze-ing

![Language](https://img.shields.io/badge/language-Python_3.10+-blue.svg)
![42](https://img.shields.io/badge/42-A--Maze--ing-black.svg)
![Status](https://img.shields.io/badge/status-Completed-success.svg)
![Bonus](https://img.shields.io/badge/bonus-included-orange.svg)
![Lint](https://img.shields.io/badge/flake8_%2B_mypy-passing-brightgreen.svg)
![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)

---

## Illustration

<p align="center">
  <img src="docs/demo.gif" alt="A-Maze-ing em execução" width="720">
</p>

---

## Description

`A-Maze-ing` is a maze generation and visualization system written in pure Python for the 42 curriculum. It reads a key-value configuration file, generates a maze under strict graph-theory and game-design constraints, writes the hex-encoded result to a file, and renders it in an interactive terminal interface.

The generation engine is packaged as an independent, reusable library (`mazegen`) and supports two maze types:

| Mode | `PERFECT` | Result |
|:-----|:---------:|:-------|
| **Perfect maze** | `True` | A mathematical spanning tree — exactly one path between any two cells, no loops, no isolated areas. |
| **Playable board** | `False` | A Pac-Man-style board with open corners, a central starting hub, and multiple independent loops for player mobility — with no 3×3 fully open area anywhere. |

Both modes enforce a minimum grid size larger than 10×10 (`≥ 11×11`) so a centered **"42"** pattern made of fully closed cells is always embedded without being crossed by the solution path, and both can be watched being built through a toggleable real-time, step-by-step animation.

---

## Instructions

### Requirements

- **Python 3.10 or higher**
- Standard library only (`random`, `typing`, `sys`, `time`, `collections`, …) — no runtime dependency

### Quick start

```bash
python3 a_maze_ing.py config.txt
```

### Makefile automation

| Rule           | Action                                                                 |
|----------------|-------------------------------------------------------------------------|
| `make install` | Creates a virtual environment and installs the dev tools (`flake8`, `mypy`, `build`) |
| `make run`     | Runs the program with the default `config.txt`                           |
| `make build`   | Builds the standalone `mazegen` package into `.whl` and `.tar.gz`        |
| `make lint`    | Runs `flake8` and `mypy` with the flags mandated by the subject          |
| `make clean`   | Removes caches and build artefacts (`__pycache__`, `build`, `dist`, `*.egg-info`) |

### Configuration file

A plain text file of `KEY=VALUE` pairs. Blank lines and lines starting with `#` are ignored.

| Key           | Mandatory | Type       | Description                                                                 | Example                |
|---------------|:---------:|------------|-----------------------------------------------------------------------------|------------------------|
| `WIDTH`       | yes       | `int` > 10 | Grid width, in cells (minimum `11` to fit the `"42"` pattern)               | `WIDTH=20`             |
| `HEIGHT`      | yes       | `int` > 10 | Grid height, in cells (minimum `11` to fit the `"42"` pattern)              | `HEIGHT=15`            |
| `ENTRY`       | yes       | `x,y`      | Entrance coordinates, inside the grid and outside the `"42"` pattern        | `ENTRY=0,0`            |
| `EXIT`        | yes       | `x,y`      | Exit coordinates, inside the grid and outside the `"42"` pattern            | `EXIT=19,14`           |
| `OUTPUT_FILE` | yes       | `str`      | Destination file for the hex-encoded maze                                   | `OUTPUT_FILE=maze.txt` |
| `PERFECT`     | yes       | `bool`     | `True` for a perfect maze, `False` for the playable board                   | `PERFECT=True`         |
| `SEED`        | no        | `int`      | Random seed, for reproducible generation (omit for random mazes)            | `SEED=42`              |

### Interactive controls

The maze is rendered with a festive Christmas ANSI theme: glowing truecolor walls, a snow-white solution path, and color-coded entrance, exit, and the "42" pattern. Option `3` rotates through five holiday palettes — **Christmas Red**, **Pine Green**, **Gold**, **Ice Blue**, and **Candy Cane**.

| Key | Action                                         |
|:---:|------------------------------------------------|
| `1` | Generate a new random maze                     |
| `2` | Show / hide the shortest path                  |
| `3` | Rotate the festive wall palette                |
| `4` | Toggle generation animation (`ON` / `OFF`)     |
| `5` | Quit                                           |

---

## Reusable Module — `mazegen`

All generation logic lives in the standalone `mazegen/` package. It builds into a wheel (`mazegen-1.0.0-py3-none-any.whl`) and installs into any Python environment.

### Build and install

```bash
# Build the wheel at the root of the repository
python3 -m build

# Install it into a virtual environment
pip install ./mazegen-*.whl
```

### Basic usage

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_pos=(19, 14),
    perfect=True,
    seed=42,
)

grid = generator.generate()
path_coords, direction_str = generator.get_solution()

print(f"Grid dimensions: {len(grid)}x{len(grid)}")
print(f"Shortest path: {direction_str}")
```

### Real-time animation hook

`generate()` accepts an optional `step_callback` of type `Callable[[list[list[Cell]], tuple[int, int]], None]`, letting any external renderer animate the carving step by step (or passing `None` for instant generation):

```python
def on_step(grid, head_pos):
    # Render intermediate grid state and active carving position (x, y)
    pass

generator.generate(step_callback=on_step)
```

This keeps `mazegen` independent from the terminal renderer.

---

## Algorithm & Technical Choices

### Chosen algorithm — randomized DFS (recursive backtracker)

Generation uses an **iterative** Depth-First Search driven by an explicit stack (`list[tuple[int, int]]`).

1. **Grid & `"42"` pattern validation** — dimensions are validated to be strictly greater than `10×10` (`≥ 11×11`). The central cells forming the `"42"` digits are flagged as reserved (`is_pattern_42 = True`) and initialized fully closed (`walls = 15`), raising a `ValueError` if `entry` or `exit` overlaps the pattern.
2. **Carving the corridors** — from the entry cell, the algorithm picks a random unvisited neighbour (never a reserved cell), clears the shared wall bit, marks it visited and pushes it onto the stack; when stuck, it backtracks with `stack.pop()`.
3. **Loop carving (`PERFECT=False`)** — extra connections are carved deterministically around the four corners and the central hub, then further internal walls are opened at random to create independent loops, while `_has_3x3_open()` rejects any move that would produce a 3×3 fully open area.
4. **Wall consistency & path validation** — a final pass (`_enforce_wall_consistency()`) guarantees adjacent cells agree on their shared wall bits and keeps all `"42"` pattern boundaries sealed, while `get_solution()` verifies that the shortest path never crosses any `"42"` cell.

`MazeSolver` uses Breadth-First Search (BFS) to compute the shortest path between `entry` and `exit` as both coordinates and `N/E/S/W` steps.

### Why recursive backtracking

- **Spanning tree guarantee** — DFS builds a spanning tree by construction, so perfect mode is 100% connected with no loops and no isolated corridors.
- **Explicit stack** — sidesteps Python's recursion limit, so grids of 100×100 and beyond generate safely with predictable memory use.
- **Aesthetic quality** — produces long, winding corridors instead of the short, noisy branches typical of Prim's or Kruskal's algorithms.

### Wall encoding

Each cell stores its closed walls as a 4-bit mask — `N=1`, `E=2`, `S=4`, `W=8` — so a fully closed cell is `15` (`0xF`) and the maze serializes directly to the hexadecimal format required by the subject.

---

## Bonus Features

- **Toggleable step-by-step generation animation** — visualizes corridor carving live in the terminal and can be switched `ON` or `OFF` dynamically from the interactive menu.
- **Playable board & dead-end reduction** — generates multi-loop boards with braided dead ends verifiable with `maze_analyzer.py` (including `--max-dead-ends 0` checks).

---

## Resources

### References

- [Maze generation algorithms](https://en.wikipedia.org/wiki/Maze_generation_algorithm) — Wikipedia
- [Jamis Buck — Maze Generation: Recursive Backtracking](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking)
- [Python Packaging User Guide](https://packaging.python.org/)

### AI Usage

AI was used to assist with:

- **Design brainstorming** — structuring the `StepCallback` hook to decouple generation from display and implementing the dynamic animation toggle.
- **Code & style review** — checking bitmask logic, pattern boundary validations, type annotations (`mypy`), and `flake8` compliance.
- **Documentation drafting** — organizing sections, configuration tables, and technical explanations in the README.

All generated suggestions were reviewed, tested, and verified manually before inclusion.

---

## Team & Project Management

### Roles

| Member   | Login      | Responsibilities                                                                                     |
|----------|------------|------------------------------------------------------------------------------------------------------|
| Maria    | `malves-a` | `mazegen` core generator, bitmask encoding, DFS carving, loop generation, `pyproject.toml` packaging |
| Marcella | `mtomanar` | `a_maze_ing.py` CLI, config parser, ANSI terminal rendering, interactive menu, animation callbacks   |

### Planning & evolution

- **Initial plan:** build the generator and CLI first, then extract `mazegen` and add animation and polish.

- **Evolution:** `mazegen` was structured early as a standalone package (`cell.py, generator.py, solver.py`), allowing `step_callback` and `maze_analyzer.py` verification to be integrated cleanly without rewriting core generation.

### Lessons learned

- **What worked well:** separating `mazegen` from `src/` and `a_maze_ing.py` kept interfaces clear and testable.

- **What could be improved:** adding unit tests (`pytest/unittest`) and potentially a MiniLibX (MLX) renderer or extra generation algorithms in future iterations.

---

## License

Released under the MIT License — see [`LICENSE.md`](LICENSE.md). The `mazegen` module is explicitly licensed for reuse in future 42 projects.
