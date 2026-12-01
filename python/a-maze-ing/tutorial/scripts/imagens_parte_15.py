"""Gera as imagens da parte 15 (bônus).

Uso, na pasta tutorial/:

    python3 scripts/imagens_parte_15.py <raiz da implementação final>

A implementação fornece o mazegen e o amazeing reais. Os passos do Kruskal
e do Prim são capturados repetindo os laços com o mesmo random.Random, e o
script confere que o resultado final é igual ao do Carver real. Os quadros
da animação saem da classe Animation real, com a saída padrão capturada.
"""

from __future__ import annotations

import io
import random
import re
import sys
from collections import deque
from collections.abc import Iterator, Sequence
from contextlib import redirect_stdout
from pathlib import Path

from svg import _caption_overflow, _line, _svg, maze_svg, save
from terminal import arms_table, decode, panels_svg

IMG = Path(__file__).resolve().parent.parent / "static" / "img"
BONUS = IMG / "bonus"
XY = tuple[int, int]
TREES = ("#fde68a", "#bbf7d0", "#93c5fd", "#fbcfe8", "#ddd6fe", "#fed7aa",
         "#a5f3fc", "#d9f99d", "#fecaca", "#c7d2fe", "#99f6e4", "#f5d0fe")


def enclosed_and_real(grid: Sequence[Sequence[int]],
                      pattern: set[XY]) -> tuple[list[XY], list[XY]]:
    """Separa os becos reais dos becos cercados pelo "42" e pela borda.

    Args:
        grid: grid[y][x] com as paredes fechadas.
        pattern: Células do "42".

    Returns:
        (reais, cercados).
    """
    height, width = len(grid), len(grid[0])
    steps = {1: (0, -1), 2: (1, 0), 4: (0, 1), 8: (-1, 0)}
    real: list[XY] = []
    enclosed: list[XY] = []
    for y in range(height):
        for x in range(width):
            if (x, y) in pattern:
                continue
            walls = grid[y][x]
            if sum(1 for bit in steps if not walls & bit) != 1:
                continue
            openable = any(
                walls & bit and 0 <= x + dx < width and 0 <= y + dy < height
                and (x + dx, y + dy) not in pattern
                for bit, (dx, dy) in steps.items())
            (real if openable else enclosed).append((x, y))
    return real, enclosed


def dead_end_fills(grid: Sequence[Sequence[int]], pattern: set[XY],
                   entry: XY, exit: XY) -> tuple[dict[XY, str], int, int]:
    """Cores do "42", dos becos, da entrada e da saída.

    Args:
        grid: grid[y][x] com as paredes fechadas.
        pattern: Células do "42".
        entry: Célula de entrada.
        exit: Célula de saída.

    Returns:
        (cores, becos reais, becos cercados).
    """
    real, enclosed = enclosed_and_real(grid, pattern)
    fills = {cell: "pattern" for cell in pattern}
    fills.update({cell: "current" for cell in real})
    fills.update({cell: "highlight" for cell in enclosed})
    fills[entry] = "entry"
    fills[exit] = "exit"
    return fills, len(real), len(enclosed)


def compose(images: list[str], columns: int, gap: int = 12) -> str:
    """Junta vários SVGs numa grade de quadros.

    Args:
        images: Documentos SVG.
        columns: Quadros por linha.
        gap: Espaço entre quadros.

    Returns:
        Um documento SVG com todos os quadros.
    """
    sizes = []
    for image in images:
        match = re.search(r'width="([\d.]+)" height="([\d.]+)"', image)
        if match is None:
            raise ValueError("SVG sem width e height")
        sizes.append((float(match.group(1)), float(match.group(2))))
    rows = [sizes[i:i + columns] for i in range(0, len(sizes), columns)]
    col_w = [max(row[c][0] for row in rows if c < len(row))
             for c in range(columns)]
    row_h = [max(h for _, h in row) for row in rows]
    body = []
    for index, image in enumerate(images):
        r, c = divmod(index, columns)
        x = sum(col_w[:c]) + gap * c
        y = sum(row_h[:r]) + gap * r
        body.append(image.replace(
            '<svg xmlns="http://www.w3.org/2000/svg" ',
            f'<svg x="{x:g}" y="{y:g}" ', 1))
    total_w = sum(col_w) + gap * (columns - 1)
    total_h = sum(row_h) + gap * (len(rows) - 1)
    return _svg(total_w, total_h, body)


def wall_mark(grid: Sequence[Sequence[int]], cell: int, caption: str,
              where: XY, side: str, stroke: str) -> str:
    """Linha grossa sobre uma parede (lado E ou S) de uma célula.

    Args:
        grid: Grade desenhada por maze_svg.
        cell: Lado da célula, em pixels.
        caption: Legenda passada a maze_svg.
        where: Célula dona da parede.
        side: "E" ou "S".
        stroke: Cor da linha.

    Returns:
        O elemento SVG.
    """
    width = len(grid[0])
    left = 16 + _caption_overflow(16 + width * cell + 16, caption) / 2
    x1, y1 = left + (where[0] + 1) * cell, 16 + (where[1] + 1) * cell
    if side == "E":
        return _line(x1, y1 - cell, x1, y1, stroke, 7)
    return _line(x1 - cell, y1, x1, y1, stroke, 7)


def overlay(svg: str, elements: list[str]) -> str:
    """Acrescenta elementos no fim de um SVG, por cima do desenho.

    Args:
        svg: Documento SVG.
        elements: Elementos a acrescentar.

    Returns:
        O documento com os elementos.
    """
    return svg.replace("</svg>", "\n".join(elements) + "\n</svg>")


def tree_fills(grid: Sequence[Sequence[int]]) -> tuple[dict[XY, str], int]:
    """Pinta cada árvore (componente ligado) de mais de uma célula.

    Args:
        grid: grid[y][x] sem "42".

    Returns:
        (cor de cada célula, número de árvores, contando as isoladas).
    """
    height, width = len(grid), len(grid[0])
    steps = {1: (0, -1), 2: (1, 0), 4: (0, 1), 8: (-1, 0)}
    seen: set[XY] = set()
    fills: dict[XY, str] = {}
    trees = 0
    for y in range(height):
        for x in range(width):
            if (x, y) in seen:
                continue
            trees += 1
            component = [(x, y)]
            seen.add((x, y))
            queue = deque(component)
            while queue:
                cx, cy = queue.popleft()
                for bit, (dx, dy) in steps.items():
                    nxt = (cx + dx, cy + dy)
                    if not grid[cy][cx] & bit and nxt not in seen:
                        seen.add(nxt)
                        component.append(nxt)
                        queue.append(nxt)
            if len(component) > 1:
                colour = TREES[(trees - 1) % len(TREES)]
                fills.update({cell: colour for cell in component})
    return fills, trees


def kruskal_events(width: int, height: int, seed: int
                   ) -> Iterator[tuple[list[list[int]], XY, str, bool]]:
    """Repete o laço do Kruskal e entrega o estado depois de cada parede.

    Args:
        width: Colunas.
        height: Linhas.
        seed: Semente do random.Random.

    Yields:
        (grade, célula, "E" ou "S", aberta) depois de cada parede sorteada.
    """
    from mazegen.entities.maze import Maze
    from mazegen.services.carver import Carver
    from mazegen.value_objects.direction import Direction
    from mazegen.value_objects.pattern42 import Pattern42

    maze = Maze(width, height, Pattern42.for_size(width, height))
    rng = random.Random(seed)
    parent = {cell: cell for cell in maze.cells()}
    walls = [(cell, side) for cell in maze.cells()
             for side in (Direction.EAST, Direction.SOUTH)
             if maze.neighbour(cell, side) is not None]
    rng.shuffle(walls)
    for cell, side in walls:
        root = Carver._root(parent, cell)
        other = Carver._root(parent, cell.step(side))
        joined = root != other
        if joined:
            parent[root] = other
            maze.open_wall(cell, side)
        yield maze.rows(), cell.as_tuple(), side.letter, joined


def prim_events(width: int, height: int, seed: int
                ) -> Iterator[tuple[list[list[int]], set[XY], set[XY],
                                    XY | None]]:
    """Repete o laço do Prim e entrega o estado depois de cada abertura.

    Args:
        width: Colunas.
        height: Linhas.
        seed: Semente do random.Random.

    Yields:
        (grade, árvore, vizinhas da fronteira, célula nova) no início e
        depois de cada parede aberta.
    """
    from mazegen.entities.maze import Maze
    from mazegen.value_objects.cell import Cell
    from mazegen.value_objects.direction import Direction
    from mazegen.value_objects.pattern42 import Pattern42

    maze = Maze(width, height, Pattern42.for_size(width, height))
    rng = random.Random(seed)
    start = Cell(0, 0)
    visited = {start}
    frontier = [(start, side) for side in Direction]

    def outside() -> set[XY]:
        cells: set[XY] = set()
        for cell, side in frontier:
            nxt = maze.neighbour(cell, side)
            if nxt is not None and nxt not in visited:
                cells.add(nxt.as_tuple())
        return cells

    yield maze.rows(), {start.as_tuple()}, outside(), None
    while frontier:
        cell, side = frontier.pop(rng.randrange(len(frontier)))
        nxt = maze.neighbour(cell, side)
        if nxt is None or nxt in visited:
            continue
        maze.open_wall(cell, side)
        visited.add(nxt)
        frontier.extend((nxt, other) for other in Direction)
        yield (maze.rows(), {c.as_tuple() for c in visited}, outside(),
               nxt.as_tuple())


def carved(width: int, height: int, seed: int,
           algorithm: str) -> list[list[int]]:
    """Grade do Carver real, para conferir os laços repetidos.

    Args:
        width: Colunas.
        height: Linhas.
        seed: Semente do random.Random.
        algorithm: Nome do algoritmo.

    Returns:
        A grade escavada.
    """
    from mazegen.entities.maze import Maze
    from mazegen.services.carver import Carver
    from mazegen.value_objects.cell import Cell
    from mazegen.value_objects.pattern42 import Pattern42

    maze = Maze(width, height, Pattern42.for_size(width, height))
    Carver().carve(maze, Cell(0, 0), random.Random(seed), algorithm)
    return maze.rows()


def dead_end_images() -> None:
    """Perfeito x Pac-Man e os três algoritmos lado a lado."""
    from mazegen import MazeGenerator

    for perfect, name, caption in (
            (True, "perfeito-20x15", "PERFECT=True, seed 42"),
            (False, "pacman-20x15", "PERFECT=False, seed 42")):
        gen = MazeGenerator(20, 15, perfect=perfect, seed=42)
        gen.generate()
        fills, real, enclosed = dead_end_fills(gen.grid, gen.pattern,
                                               (0, 0), (19, 14))
        save(maze_svg(gen.grid, cell=26, wall=3, fills=fills,
                      caption=f"{caption}: {real} becos reais (laranja), "
                              f"{enclosed} cercados pelo 42 (amarelo)"),
             BONUS / f"{name}.svg")

    pictures = []
    for perfect in (True, False):
        for algorithm in ("backtracker", "kruskal", "prim"):
            gen = MazeGenerator(20, 15, perfect=perfect, seed=42,
                                algorithm=algorithm)
            gen.generate()
            fills, real, _ = dead_end_fills(gen.grid, gen.pattern,
                                            (0, 0), (19, 14))
            mode = "perfeito" if perfect else "Pac-Man"
            pictures.append(maze_svg(
                gen.grid, cell=16, wall=2, fills=fills,
                caption=f"{algorithm}, {mode}: {real} becos reais"))
    save(compose(pictures, 3), BONUS / "tres-algoritmos-20x15.svg")


def kruskal_images() -> None:
    """Quadros do Kruskal numa grade 6x4."""
    width, height, seed = 6, 4, 5
    events = list(kruskal_events(width, height, seed))
    assert events[-1][0] == carved(width, height, seed, "kruskal"), \
        "o laço copiado diverge do Carver"
    first_refused = next(i for i, e in enumerate(events) if not e[3])
    chosen = [0, 5, first_refused - 1, first_refused, 22, len(events) - 1]
    pictures = []
    for index in chosen:
        grid, where, side, joined = events[index]
        fills, trees = tree_fills(grid)
        what = "aberta" if joined else "mesma árvore, fica fechada"
        noun = "árvore" if trees == 1 else "árvores"
        caption = (f"parede {index + 1} de {len(events)}: {what}; "
                   f"{trees} {noun}")
        svg = maze_svg(grid, cell=40, wall=3, fills=fills, caption=caption)
        stroke = "green" if joined else "red"
        pictures.append(overlay(svg, [wall_mark(grid, 40, caption, where,
                                                side, stroke)]))
    save(compose(pictures, 3), BONUS / "kruskal-passos.svg")


def prim_images() -> None:
    """Quadros do Prim numa grade 6x4."""
    width, height, seed = 6, 4, 5
    events = list(prim_events(width, height, seed))
    assert events[-1][0] == carved(width, height, seed, "prim"), \
        "o laço copiado diverge do Carver"
    chosen = [0, 1, 4, 9, 16, len(events) - 1]
    pictures = []
    for index in chosen:
        grid, tree, outside, new = events[index]
        fills = {cell: "visited" for cell in tree}
        fills.update({cell: "stack" for cell in outside})
        if new is not None:
            fills[new] = "current"
        caption = (f"abertura {index}: {len(tree)} na árvore, "
                   f"{len(outside)} vizinhas na fronteira")
        pictures.append(maze_svg(grid, cell=40, wall=3, fills=fills,
                                 caption=caption))
    save(compose(pictures, 3), BONUS / "prim-passos.svg")


def animation_images() -> None:
    """Quadros da Animation real e as quatro cores do "42"."""
    from amazeing.domain.entities.view_state import ViewState
    from amazeing.domain.value_objects.generated_maze import GeneratedMaze
    from amazeing.domain.value_objects.maze_config import MazeConfig
    from amazeing.services.render_service import RenderService
    from amazeing.ui.animation import FRAMES, Animation
    from amazeing.utils.ansi import Ansi
    from amazeing.utils.box import Box
    from mazegen import MazeGenerator

    arms = arms_table(Box.glyph)
    renderer = RenderService()
    config = MazeConfig.create({
        "WIDTH": "20", "HEIGHT": "15", "ENTRY": "0,0", "EXIT": "19,14",
        "OUTPUT_FILE": "maze.txt", "PERFECT": "False", "SEED": "42",
        "ANIMATION": "True"})
    gen = MazeGenerator(config.width, config.height, config.entry,
                        config.exit, config.perfect, config.seed)
    steps: list[int] = []
    animation = Animation(renderer, ViewState(), config,
                          frozenset(gen.pattern))

    def listener(grid: Sequence[Sequence[int]]) -> None:
        steps.append(1)
        animation(grid)

    captured = io.StringIO()
    with redirect_stdout(captured):
        gen.generate(listener)
    frames = [decode(chunk.rstrip("\n").split("\n"))
              for chunk in captured.getvalue().split(Ansi.CLEAR)[1:]]
    final = GeneratedMaze.from_generator(gen, config.entry, config.exit)
    every = max(1, config.width * config.height // FRAMES)
    panels = [(frames[n - 1], f"quadro {n}: {n * every} paredes mudadas")
              for n in (10, 30, 50, len(frames))]
    panels.append((decode(renderer.render(final, ViewState())),
                   f"labirinto final: {len(steps)} paredes mudadas"))
    plain = MazeGenerator(20, 15, seed=42)
    plain.generate()
    if plain.grid != gen.grid:
        raise SystemExit("a animação mudou o labirinto")
    panels.append((decode(renderer.render(
        GeneratedMaze.from_generator(plain, (0, 0), (19, 14)), ViewState())),
        "sem animação: o mesmo labirinto"))
    save(panels_svg(panels, arms, cw=4, ch=8, columns=3),
         BONUS / "animacao-quadros.svg")
    print(f"animação: {len(frames)} quadros, {len(steps)} mudanças, "
          f"um quadro a cada {every}")

    names = ("cinza (GREY)", "âmbar (AMBER)", "roxo (PURPLE)",
             "verde-azulado (TEAL)")
    state = ViewState()
    colours = []
    for index, name in enumerate(names):
        colours.append((decode(renderer.render(final, state)),
                        f"pattern_index = {index}: {name}"))
        state.next_pattern_colour()
    save(panels_svg(colours, arms, cw=5, ch=10, columns=2),
         BONUS / "cores-do-42.svg")


def main() -> None:
    """Gera todas as imagens da parte 15."""
    sys.path.insert(0, sys.argv[1])
    dead_end_images()
    kruskal_images()
    prim_images()
    animation_images()


if __name__ == "__main__":
    main()
