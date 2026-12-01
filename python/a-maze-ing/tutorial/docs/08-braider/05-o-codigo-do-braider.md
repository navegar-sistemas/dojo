---
sidebar_position: 5
title: O código do Braider
---

# O código do Braider

As páginas anteriores construíram as duas peças do `Braider`: o passo (a), que abre os becos e
cuida da regra do 3x3 (`_remove_dead_ends`), e o passo (b), que garante 2 ciclos (`_add_loops`).
Falta o método público que as junta, e que é o único que o resto do programa chama. O arquivo é
`mazegen/services/braider.py`. Como o `Carver` e o `Solver`, o `Braider` é um **service**: só
executa uma operação e não guarda nada entre uma chamada e outra.

## `braid`

```python
    def braid(self, maze: Maze, rng: random.Random) -> None:
        """Remove the dead ends, then add loops up to MIN_LOOPS.

        Args:
            maze: Carved perfect maze, changed in place.
            rng: The single random source of the generator.
        """
        self._remove_dead_ends(maze, rng)
        self._add_loops(maze, rng)
```

*Braid* quer dizer "trançar".

- Recebe o labirinto **perfeito** que o `Carver` acabou de cavar e o altera no lugar.
- Recebe o **mesmo** `rng` que o `Carver` usou ([parte 6](../06-carver/05-a-seed.md)). Os sorteios
  do braiding continuam a sequência da escavação, e a semente fixa o tabuleiro inteiro.
- A ordem importa: o passo (a) primeiro, porque costuma criar ciclos de sobra; o passo (b) só
  completa o que faltar.

`braid` não tem sublinhado no começo do nome; os outros dois métodos têm. É a convenção do Python
para separar o que é para uso de fora da classe (`braid`) do que é interno.

## O `Braider` nunca falha

Os dois passos deixam três garantias, em todo labirinto perfeito que o `Braider` recebe:

| Garantia | Por quê |
|---|---|
| nenhum beco real | o passo (a) abre um lado de cada beco, e o fechamento da regra do 3x3 não deixa nenhuma célula com menos de 2 passagens ([página 4](./04-a-regra-do-3x3.md#por-que-nenhum-beco-volta)); o passo (b) só abre paredes |
| pelo menos `MIN_LOOPS` ciclos | o passo (b) abre paredes até chegar lá, e a lista de paredes nunca acaba antes ([página 3](./03-criar-ciclos.md#a-lista-nunca-acaba-antes)) |
| nenhum bloco 3x3 aberto | o passo (a) confere cada abertura; no passo (b), nenhuma abertura consegue completar um ([página 3](./03-criar-ciclos.md#por-que-o-passo-b-não-confere-o-3x3)) |

Por isso o `Braider` nunca **levanta** (lança) uma exceção, o jeito do Python de interromper o
método e avisar quem o chamou de que algo deu errado (em inglês, *raise*), e quem o chama não
precisa conferir o resultado nem tentar de novo. A docstring da classe (o texto entre `"""` logo
abaixo de `class Braider:`) registra essa promessa para quem ler o código.

A única condição é de tamanho: a grade precisa comportar 2 ciclos. O `MazeGenerator` recusa as
grades que não comportam antes de chamar o `Braider`
([parte 9](../09-gerador/03-validar-os-parametros.md)).

## O arquivo completo

```python title="mazegen/services/braider.py"
"""Braiding that turns a perfect maze into a Pac-Man board."""

import random

from mazegen.entities.maze import Maze
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction

MIN_LOOPS = 2


class Braider:
    """Open walls of a perfect maze until no real dead end is left.

    The result always has no real dead end, at least MIN_LOOPS cycles and
    no fully open 3x3 window, so the braider never fails.
    """

    def braid(self, maze: Maze, rng: random.Random) -> None:
        """Remove the dead ends, then add loops up to MIN_LOOPS.

        Args:
            maze: Carved perfect maze, changed in place.
            rng: The single random source of the generator.
        """
        self._remove_dead_ends(maze, rng)
        self._add_loops(maze, rng)

    def _remove_dead_ends(self, maze: Maze, rng: random.Random) -> None:
        """Open one wall of every real dead end, in random order.

        An opening that completes a fully open 3x3 window is kept, and the
        wall between the centre of the window and its north cell is closed
        instead. The dead end has two passages after the opening, so it is
        a corner of that window, and that wall never touches a corner. In
        a fully open window the centre has 4 passages and its north cell
        at least 3; after the closing they keep 3 and at least 2. No cell
        becomes a dead end and the window stays connected, so the maze
        does too.

        Args:
            maze: Maze changed in place.
            rng: The single random source of the generator.
        """
        dead_ends = maze.dead_ends()
        rng.shuffle(dead_ends)
        for cell in dead_ends:
            if len(maze.passages(cell)) != 1:
                # An earlier opening already linked this cell.
                continue
            maze.open_wall(cell, rng.choice(maze.closed_sides(cell)))
            corner = maze.find_open_3x3(cell)
            while corner is not None:
                centre = Cell(corner.x + 1, corner.y + 1)
                maze.close_wall(centre, Direction.NORTH)
                corner = maze.find_open_3x3(cell)

    def _add_loops(self, maze: Maze, rng: random.Random) -> None:
        """Open random inner walls until the maze has MIN_LOOPS cycles.

        No opening here can complete a 3x3 window: that needs 11 open
        inner walls in the window first, which already make 3 cycles, and
        the loop stops at MIN_LOOPS. Each opening links two connected cells
        and adds exactly one cycle.

        Args:
            maze: Maze changed in place.
            rng: The single random source of the generator.
        """
        walls: list[tuple[Cell, Direction]] = [
            (cell, side)
            for cell in maze.cells()
            for side in maze.closed_sides(cell)
            # East and South list every inner wall exactly once.
            if side in (Direction.EAST, Direction.SOUTH)
        ]
        rng.shuffle(walls)
        while maze.loop_count() < MIN_LOOPS:
            cell, side = walls.pop()
            maze.open_wall(cell, side)
```

## Experimente

O código cava um labirinto 20x15, conta os becos reais e os ciclos, trança e conta de novo,
conferindo também se ficou algum bloco 3x3 aberto. Na raiz do projeto:

```bash
.venv/bin/python - <<'EOF'
import random

from mazegen.entities.maze import Maze
from mazegen.services.braider import Braider
from mazegen.services.carver import Carver
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.pattern42 import Pattern42

maze = Maze(20, 15, Pattern42.for_size(20, 15))
rng = random.Random(42)
Carver().carve(maze, Cell(0, 0), rng)
print(len(maze.dead_ends()), maze.loop_count())
Braider().braid(maze, rng)
print(len(maze.dead_ends()), maze.loop_count(),
      all(maze.find_open_3x3(cell) is None for cell in maze.cells()))
EOF
```

```text
32 0
0 32 True
```

- O mesmo `rng` passa do `Carver` para o `Braider`, como o gerador fará.
- `dead_ends()` lista os becos reais ([parte 5](../05-maze/06-passagens-e-becos.md)) e
  `loop_count()` conta os ciclos ([parte 5](../05-maze/07-contar-ciclos.md)).
- A última conferência pergunta a `find_open_3x3` por cada célula do labirinto
  ([parte 5](../05-maze/08-areas-abertas-3x3.md)). Assim toda janela com alguma célula livre é
  conferida, e uma janela com célula do "42" nunca está aberta. `all(...)` dá `True` quando todas
  as respostas são `None`.

Antes: 32 becos reais e nenhum ciclo. Depois: nenhum beco real, 32 ciclos e nenhum 3x3 aberto. É
o tabuleiro sem becos que o enunciado chama de ideal e premia como bônus
([parte 15](../15-bonus/02-o-tabuleiro-sem-becos.md)).
