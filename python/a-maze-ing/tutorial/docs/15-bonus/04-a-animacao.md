---
sidebar_position: 4
title: A animação
---

# A animação

O enunciado sugere como bônus "adicionar **animação** durante a geração do labirinto": mostrar as
paredes se abrindo enquanto o labirinto é construído, em vez de só o resultado. O gerador termina
um labirinto 20x15 numa fração de segundo; para mostrar a construção, o programa precisa desenhar
estados **intermediários** da grade, um depois do outro, com uma pausa entre eles.

Há um obstáculo de arquitetura. Quem conhece os estados intermediários é o `mazegen`, o pacote
reutilizável; quem sabe desenhar no terminal é o `amazeing`, a aplicação. A regra de dependência
da [parte 2](../02-arquitetura/03-regra-de-dependencia.md) proíbe o `mazegen` de importar o
`amazeing`: o gerador não pode chamar o desenho. A saída é o gerador aceitar uma **função** vinda
de fora e chamá-la a cada mudança, sem saber o que ela faz. Uma função passada assim, para ser
chamada quando algo acontece, chama-se *callback*, ou **ouvinte** (*listener*): ela "ouve" as
mudanças.

## O tipo do ouvinte

```python
StepListener = Callable[[Sequence[Sequence[int]]], None]
```

Esta linha, em `mazegen/entities/maze.py`, dá um nome a um tipo, para não repeti-lo em todo lugar
(um **apelido de tipo**):

- `Callable[[A], R]` é o tipo "qualquer coisa que se chama com um argumento do tipo `A` e devolve
  `R`": uma função, ou um objeto com o método `__call__` (abaixo). Os dois vêm de
  `collections.abc`.
- O argumento é a grade, `Sequence[Sequence[int]]`: uma sequência de linhas, cada uma uma
  sequência de máscaras de parede, no mesmo formato do `grid` do gerador.
- `None` diz que o valor devolvido não interessa.

## O `Maze` avisa cada mudança

A grade de paredes, o `Maze` da [parte 5](../05-maze/02-o-construtor.md), ganha um quarto
parâmetro, opcional:

```python
    def __init__(self, width: int, height: int, pattern: Pattern42,
                 on_change: StepListener | None = None) -> None:
```

e o guarda em `self._on_change`. Toda mudança de parede passa por dois métodos, `open_wall` e
`close_wall` ([parte 5](../05-maze/05-abrir-e-fechar.md)), e os dois terminam chamando
`_changed()`:

```python
        other = self._other_side(cell, side)
        self._walls[cell.y][cell.x] &= ~side
        self._walls[other.y][other.x] &= ~side.opposite
        self._changed()
```

```python
    def _changed(self) -> None:
        """Hand the grid to on_change, when there is one.

        The grid goes without a copy, so a 100x100 animation stays fast;
        the Sequence type tells mypy that the listener only reads it.
        """
        if self._on_change is not None:
            self._on_change(self._walls)
```

O ouvinte é chamado **depois** de as duas células mudarem: ele nunca vê uma parede aberta de um
lado e fechada do outro. Os três algoritmos de escavação e o *braiding* mudam paredes só por esses
dois métodos, então o ouvinte vê todas as mudanças, de qualquer algoritmo, sem que nenhum deles
saiba que existe um ouvinte.

### A grade vai sem cópia

`_changed` entrega `self._walls`, a própria lista de listas do `Maze`, e não uma cópia. Uma grade
100x100 tem 10 000 números e, no modo Pac-Man com a semente 42, muda 10 991 vezes: copiar a grade a
cada mudança seriam mais de cem milhões de números copiados, quase todos para nada, porque a
animação só desenha uma mudança em cada 166 (abaixo).

Sem cópia, o ouvinte recebe a lista **verdadeira**, e poderia estragá-la. O Python não impede
isso na execução: quem avisa é o tipo. `Sequence` só promete leitura (índice, `len`, laço `for`),
e não tem atribuição por índice. Para o mypy, a lista entregue é uma `Sequence[Sequence[int]]`, e
um ouvinte que tente mudá-la não passa na verificação de tipos:

```bash
cat > estraga.py <<'EOF'
from collections.abc import Sequence

from mazegen import MazeGenerator


def spoil(grid: Sequence[Sequence[int]]) -> None:
    grid[0][0] = 15


MazeGenerator(20, 15).generate(spoil)
EOF
.venv/bin/python -m mypy --strict estraga.py
rm estraga.py
```

```text
estraga.py:7: error: Unsupported target for indexed assignment ("Sequence[int]")  [index]
Found 1 error in 1 file (checked 1 source file)
```

("Alvo não suportado para atribuição por índice".) Por isso a documentação diz que a grade é
para ser lida "e não mudada" (*to be read and not changed*). A outra consequência é que a grade
recebida **continua mudando** depois que o ouvinte retorna: ela é a grade em construção. A
documentação diz também que ela é para ser lida "durante a chamada"; quem quiser guardar um quadro
precisa copiá-lo, como a `Animation` faz.

## `generate` recebe o ouvinte

O `MazeGenerator` repassa o ouvinte ao `Maze` que cria a cada chamada de `generate`:

```python
    def generate(self, on_step: StepListener | None = None) -> None:
        """Build a new maze and fill grid and solution.

        Every call draws from the same random source, so a seed repeats
        the whole sequence of mazes.

        Args:
            on_step: Called after every wall change with the grid being
                built, height rows of width wall masks, to be read and not
                changed, during the call only; None for no call. The maze
                comes out the same with or without it.

        Raises:
            MazeError: on_step is neither None nor callable, or an internal
                invariant broke, a bug.
        """
        if on_step is not None and not callable(on_step):
            raise MazeError(f"on_step must be None or callable, "
                            f"got {on_step!r}")
        maze = Maze(self._width, self._height, self._pattern42, on_step)
```

- O ouvinte é um argumento de `generate`, e não do construtor: cada geração pode ter o seu, ou
  nenhum.
- `callable(on_step)` diz se o valor pode ser chamado como função: `True` para uma função, um
  método ou um objeto com `__call__` (abaixo), `False` para um número ou um texto. Sem essa
  conferência, um `generate(on_step=5)` só quebraria na primeira parede aberta, com um
  `TypeError` de dentro do `Maze` (`'int' object is not callable`) que não diz qual parâmetro
  estava errado. Com ela, o erro sai antes de qualquer parede mudar, é o `MazeError` do pacote
  ([parte 9](../09-gerador/03-validar-os-parametros.md)) e nomeia o parâmetro.
- O `Raises` lista também a outra causa do `MazeError`: uma regra interna quebrada, que seria um
  defeito do próprio gerador, com a mensagem começando por `internal:`
  ([parte 4](../04-value-objects/01-maze-error.md)).

```bash
.venv/bin/python -c 'from mazegen import MazeGenerator; MazeGenerator(20, 15).generate(on_step=5)' 2>&1 | tail -n 1
```

```text
mazegen.errors.MazeError: on_step must be None or callable, got 5
```

A docstring do pacote documenta o parâmetro para quem reutiliza o `mazegen`:

```text
Each call to generate(on_step=None) builds a new maze and fills:
...
on_step, None or a callable, is called after every wall change with
the grid being built, in the same format as grid, to be read and not
changed, during the call only; it serves to animate the generation and
the maze comes out the same with or without it. Anything else raises
MazeError.
```

Qualquer função serve de ouvinte, não só uma animação. Este trecho, na raiz do projeto, conta as
mudanças de parede e quantas células estão com as quatro paredes fechadas:

```bash
cat > ouvinte.py <<'EOF'
from collections.abc import Sequence

from mazegen import MazeGenerator

closed: list[int] = []


def count(grid: Sequence[Sequence[int]]) -> None:
    closed.append(sum(row.count(15) for row in grid))


gen = MazeGenerator(20, 15, seed=42)
gen.generate(count)
print(len(closed), "mudanças de parede")
print("todas fechadas, depois da primeira:", closed[0])
print("todas fechadas, no fim:", closed[-1])
EOF
.venv/bin/python ouvinte.py
rm ouvinte.py
```

```text
313 mudanças de parede
todas fechadas, depois da primeira: 298
todas fechadas, no fim: 18
```

Depois da primeira abertura, 298 das 300 células continuam fechadas (as duas que a parede separava
ganharam uma passagem). No fim, só as 18 do "42". As 313 mudanças são as 281 aberturas do labirinto
perfeito, uma a menos que as 282 células livres, mais as 32 do *braiding*.

## O caso de uso repassa o ouvinte

Na aplicação, quem chama `generate` é o caso de uso `GenerateMaze`
([parte 12](../12-geracao-e-saida/07-o-caso-de-uso-generate-maze.md)). Ele recebe o ouvinte no
construtor, opcional, e o entrega a cada geração:

```python
    def __init__(self, generator: MazeGenerator, repository: MazeRepository,
                 config: MazeConfig,
                 on_step: StepListener | None = None) -> None:
```

```python
        self._on_step = on_step
```

```python
        self._generator.generate(self._on_step)
```

Assim o primeiro labirinto e cada regeneração pela opção `1` do menu são animados do mesmo jeito.

## Limpar a tela: o `Ansi.CLEAR` do menu

Cada quadro da animação precisa aparecer **no lugar** do anterior, e não embaixo dele. O menu da
parte obrigatória já resolve o mesmo problema antes de cada desenho
([parte 14](../14-menu-e-main/04-mostrar-o-labirinto.md)), com a sequência ANSI `Ansi.CLEAR` da
[parte 10](../10-utilitarios/07-sequencias-ansi.md), um texto especial que o terminal interpreta
em vez de mostrar:

```python
    CLEAR = "\x1b[H\x1b[2J\x1b[3J"
```

- `\x1b` é o caractere de escape, que começa toda sequência;
- `\x1b[H` leva o cursor para o canto de cima à esquerda (*home*);
- `\x1b[2J` apaga a tela inteira;
- `\x1b[3J` apaga o histórico de rolagem, as linhas que já saíram por cima da tela.

A animação usa a mesma constante, sem mudar nada na classe `Ansi`: escrita antes de cada quadro,
ela faz o quadro novo cobrir o velho. Depois do último quadro, o menu a escreve de novo e desenha o
labirinto final no mesmo lugar.

## A classe `Animation`

O ouvinte da aplicação é um objeto da classe `Animation`, em `amazeing/ui/animation.py`. Ela fica
na pasta `ui/`, ao lado do `Menu`, porque também escreve no terminal.

```python
# One frame every width * height // FRAMES wall changes, about 60 per maze
# (one per change below FRAMES cells), FRAME_DELAY seconds apart.
FRAMES = 60
FRAME_DELAY = 0.02
```

- `FRAMES` é o número aproximado de **quadros** (desenhos) por labirinto: o programa desenha um
  quadro a cada `width * height // FRAMES` mudanças de parede, o que dá cerca de 60 quadros. Numa
  grade com menos de 60 células, a divisão daria 0, e cada mudança vira um quadro (o construtor,
  abaixo, mostra como);
- `FRAME_DELAY` é a pausa entre dois quadros, em segundos: 60 quadros de 0,02 s somam cerca de
  1,2 s de pausa, mais o tempo de desenhar.

### O construtor

```python
    def __init__(self, renderer: RenderService, state: ViewState,
                 config: MazeConfig,
                 pattern: frozenset[tuple[int, int]]) -> None:
        """Keep what every frame needs.

        Args:
            renderer: Service that draws a maze.
            state: Colours of the session.
            config: Validated configuration, for the size, entry and exit.
            pattern: (x, y) cells of the "42".
        """
        self._renderer = renderer
        self._state = state
        self._entry = config.entry
        self._exit = config.exit
        self._pattern = pattern
        self._every = max(1, config.width * config.height // FRAMES)
        self._steps = 0
```

- O `renderer` é o `RenderService` que desenha os labirintos
  ([parte 13](../13-tela/03-a-grade-de-caracteres.md)), e o `state` é o `ViewState` da sessão, com
  as cores escolhidas no menu. A animação usa os mesmos dois objetos que o menu, e por isso
  desenha com as mesmas cores das paredes e do "42".
- `self._every` é de quantas em quantas mudanças sai um quadro. Um labirinto perfeito muda uma
  parede por célula livre, menos uma; dividir o número de células por `FRAMES` dá cerca de 60
  quadros em qualquer tamanho. Numa grade 20x15, `300 // 60` dá 5; numa 100x100, `10000 // 60` dá
  166. O `max(1, ...)` cobre as grades com menos de 60 células, em que a divisão daria 0: nelas,
  cada mudança é um quadro.
- `self._steps` conta as mudanças recebidas.

### Um objeto que se chama como função

```python
    def __call__(self, grid: Sequence[Sequence[int]]) -> None:
        """Count one wall change and draw a frame every few changes.

        Args:
            grid: Grid being built, height rows of width wall masks.
        """
        self._steps += 1
        if self._steps % self._every:
            return
        frame = GeneratedMaze(tuple(tuple(row) for row in grid), self._entry,
                              self._exit, "", self._pattern)
        print(Ansi.CLEAR, end="")
        for line in self._renderer.render(frame, self._state):
            print(line)
        sys.stdout.flush()
        time.sleep(FRAME_DELAY)
```

O método especial `__call__` faz o objeto poder ser **chamado** como uma função:
`animation(grid)` executa `animation.__call__(grid)`. Com a mesma assinatura de um
`StepListener`, o objeto serve onde o gerador espera um ouvinte, e ainda guarda estado entre uma
chamada e outra (o contador `_steps`), o que uma função solta não faria sem uma variável global.

- `self._steps % self._every` é o resto da divisão: diferente de 0 em todas as mudanças, menos
  numa a cada `_every`. Nas outras, o `return` sai sem desenhar. Desenhar cada uma das 10 991
  mudanças de um tabuleiro 100x100, com a pausa de 0,02 s, levaria mais de três minutos.
- `frame` é um `GeneratedMaze`, o mesmo retrato que o desenho recebe para um labirinto pronto
  ([parte 12](../12-geracao-e-saida/01-o-retrato-generated-maze.md)). `tuple(tuple(row) for row in
  grid)` **copia** a grade em construção para tuplas, que não mudam: é aqui, e só nos quadros
  desenhados, que a cópia acontece. O caminho vai vazio, `""`: durante a construção ainda não há
  caminho mais curto.
- `print(Ansi.CLEAR, end="")` limpa a tela sem pular linha; o `for` escreve as linhas do desenho.
- `sys.stdout.flush()` empurra para o terminal tudo o que o Python ainda guardava na memória da
  saída, para o quadro aparecer inteiro antes da pausa; `time.sleep(FRAME_DELAY)` faz a pausa.

No `config.txt` do repositório (20x15, `PERFECT=False`), com a semente 42, as 313 mudanças dão 62
quadros, um a cada 5; com `PERFECT=True`, são 281 mudanças e 56 quadros. Num tabuleiro 100x100,
66 quadros. Depois do último quadro, o menu desenha o labirinto final, como sempre.

Quadros reais da `Animation`, com o `config.txt` do repositório e `SEED=42`, ao lado do labirinto
final e do mesmo labirinto gerado sem animação:

![Seis desenhos do terminal: os quadros 10, 30, 50 e 62 da animação, com 50, 150, 250 e 310 paredes mudadas; o labirinto final, com 313; e o mesmo labirinto gerado sem animação](/img/bonus/animacao-quadros.svg)

### O labirinto é o mesmo com e sem animação

O ouvinte só **lê** a grade: não abre nem fecha parede e, principalmente, não usa o sorteador do
gerador, o `random.Random` que a semente inicia ([parte 6](../06-carver/05-a-seed.md)). Com ou
sem ouvinte, o gerador sorteia os mesmos números na mesma ordem e chega à mesma grade. A
[página 5](./05-validar-os-bonus.md) prova isso comparando os arquivos de saída byte a byte.

## A chave `ANIMATION`

O `MazeConfig` ganha o campo `animation`, lido da chave opcional `ANIMATION`:

```python
        animation = False
        if "ANIMATION" in raw:
            animation = _parse(raw, "ANIMATION", ValueParser.to_bool,
                               "True or False")
```

Sem a chave, `False`. Com ela, o valor passa pelo mesmo conversor de booleanos do `PERFECT`
([parte 10](../10-utilitarios/05-booleanos.md)), que aceita `True` e `False` em qualquer caixa, e
qualquer outro valor vira um erro de configuração:

```bash
sed 's/^# ANIMATION=True$/ANIMATION=yes/' config.txt > bonus_anim.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_anim.txt > /dev/null
echo "código de saída: $?"
rm bonus_anim.txt
```

```text
Error: bonus_anim.txt: ANIMATION must be True or False, got 'yes'
código de saída: 1
```

## Ligar tudo no `a_maze_ing.py`

O ponto de montagem do programa ([parte 14](../14-menu-e-main/05-o-composition-root.md)) cria a
animação só quando a chave pede:

```python
        renderer = RenderService()
        state = ViewState()
        animation = None
        if config.animation:
            animation = Animation(renderer, state, config,
                                  frozenset(generator.pattern))
        generate = GenerateMaze(generator, FileMazeRepository(), config,
                                animation)
        return Menu(generate, renderer, state).run()
```

- O `RenderService` e o `ViewState` são criados uma vez e entregues à `Animation` e ao `Menu`: os
  dois desenham com as mesmas cores, e uma cor trocada no menu vale para a próxima animação.
- Sem `ANIMATION=True`, `animation` fica `None`, o `GenerateMaze` recebe `None` e o `Maze` não chama
  ninguém: o programa é o da parte obrigatória.
- `generator.pattern` já existe logo depois do construtor, antes de qualquer `generate`
  ([parte 9](../09-gerador/02-construtor-e-atributos.md)); o `frozenset` o converte no tipo que o
  `GeneratedMaze` usa.

O `config.txt` termina com a chave comentada:

```text
# Uncomment to watch the walls open while the maze is generated
# ANIMATION=True
```

## Experimente

Na raiz do projeto, uma cópia do `config.txt` com a animação ligada:

```bash
sed 's/^# ANIMATION=True$/ANIMATION=True/' config.txt > bonus_anim.txt
.venv/bin/python a_maze_ing.py bonus_anim.txt
```

As paredes se abrem por pouco mais de um segundo, e o menu aparece embaixo do labirinto final.
Digite `1` para ver outra geração animada, `3` e depois `1` para ver a animação com outra cor de
parede, e `5` para sair. Depois, apague a cópia:

```bash
rm bonus_anim.txt
```

## Os arquivos completos

As listagens completas de `mazegen/generator.py`, de `amazeing/domain/value_objects/maze_config.py`
e de `mazegen/__init__.py`, que a animação também muda, estão no fim da
[página 3](./03-varios-algoritmos.md#os-arquivos-completos). O `amazeing/utils/ansi.py` não muda:
o `Ansi.CLEAR` é o da parte obrigatória.

```python title="amazeing/ui/animation.py"
"""Animation of the generation in the terminal."""

import sys
import time
from collections.abc import Sequence

from amazeing.domain.entities.view_state import ViewState
from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.domain.value_objects.maze_config import MazeConfig
from amazeing.services.render_service import RenderService
from amazeing.utils.ansi import Ansi

# One frame every width * height // FRAMES wall changes, about 60 per maze
# (one per change below FRAMES cells), FRAME_DELAY seconds apart.
FRAMES = 60
FRAME_DELAY = 0.02


class Animation:
    """Redraw the maze while the generator changes its walls.

    An instance is the on_step listener of MazeGenerator.generate. It only
    reads the grid, so the final maze is the same with or without it.
    """

    def __init__(self, renderer: RenderService, state: ViewState,
                 config: MazeConfig,
                 pattern: frozenset[tuple[int, int]]) -> None:
        """Keep what every frame needs.

        Args:
            renderer: Service that draws a maze.
            state: Colours of the session.
            config: Validated configuration, for the size, entry and exit.
            pattern: (x, y) cells of the "42".
        """
        self._renderer = renderer
        self._state = state
        self._entry = config.entry
        self._exit = config.exit
        self._pattern = pattern
        self._every = max(1, config.width * config.height // FRAMES)
        self._steps = 0

    def __call__(self, grid: Sequence[Sequence[int]]) -> None:
        """Count one wall change and draw a frame every few changes.

        Args:
            grid: Grid being built, height rows of width wall masks.
        """
        self._steps += 1
        if self._steps % self._every:
            return
        frame = GeneratedMaze(tuple(tuple(row) for row in grid), self._entry,
                              self._exit, "", self._pattern)
        print(Ansi.CLEAR, end="")
        for line in self._renderer.render(frame, self._state):
            print(line)
        sys.stdout.flush()
        time.sleep(FRAME_DELAY)
```

```python title="a_maze_ing.py"
"""Entry point of A-Maze-ing: wire the layers and report every error."""

import os
import sys

from amazeing.domain.entities.view_state import ViewState
from amazeing.errors import AppError
from amazeing.repositories.config_repository import FileConfigRepository
from amazeing.repositories.maze_repository import FileMazeRepository
from amazeing.services.render_service import RenderService
from amazeing.ui.animation import Animation
from amazeing.ui.menu import Menu
from amazeing.use_cases.generate_maze import GenerateMaze
from mazegen import MazeError, MazeGenerator

USAGE = "Usage: python3 a_maze_ing.py <config_file>"
EXIT_OK = 0
EXIT_ERROR = 1


def main(argv: list[str]) -> int:
    """Read the configuration, generate the maze and run the menu.

    Args:
        argv: Command-line arguments without the script name.

    Returns:
        0 on Quit, end of input or Ctrl+C; 1 on any error.
    """
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return EXIT_ERROR
    try:
        config = FileConfigRepository().load(argv[0])
        generator = MazeGenerator(config.width, config.height, config.entry,
                                  config.exit, config.perfect, config.seed,
                                  config.algorithm)
        renderer = RenderService()
        state = ViewState()
        animation = None
        if config.animation:
            animation = Animation(renderer, state, config,
                                  frozenset(generator.pattern))
        generate = GenerateMaze(generator, FileMazeRepository(), config,
                                animation)
        return Menu(generate, renderer, state).run()
    except (AppError, MazeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (KeyboardInterrupt, EOFError):
        # Keeps the shell prompt off the "Choice? (1-5): " line.
        print()
        return EXIT_OK
    except BrokenPipeError:
        # The reader of stdout went away (a pipe into head, for example);
        # stdout goes to devnull so the flush at exit does not fail again.
        with open(os.devnull, "w") as devnull:
            os.dup2(devnull.fileno(), sys.stdout.fileno())
        print("Error: standard output was closed", file=sys.stderr)
        return EXIT_ERROR
    except Exception as error:
        print(f"Error: unexpected: {type(error).__name__}: {error}",
              file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

```python title="amazeing/use_cases/generate_maze.py"
"""Use case that generates, stores and returns one maze."""

from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.domain.value_objects.maze_config import MazeConfig
from amazeing.use_cases.ports import MazeRepository
from mazegen import MazeGenerator
from mazegen.entities.maze import StepListener


class GenerateMaze:
    """One generation: generate, snapshot, store, return.

    The first maze and every regeneration go through execute, so the file
    always holds the maze that the screen shows next.
    """

    def __init__(self, generator: MazeGenerator, repository: MazeRepository,
                 config: MazeConfig,
                 on_step: StepListener | None = None) -> None:
        """Keep the collaborators of the use case.

        Args:
            generator: Generator built from the configuration.
            repository: Storage of the output file.
            config: Validated configuration.
            on_step: Listener of every wall change, such as the animation;
                None for no listener.
        """
        self._generator = generator
        self._repository = repository
        self._config = config
        self._on_step = on_step

    def execute(self) -> GeneratedMaze:
        """Generate a new maze and store it before anyone draws it.

        Returns:
            The stored maze.

        Raises:
            MazeError: The generator broke an internal invariant, a bug.
            OutputError: The output file cannot be written.
        """
        self._generator.generate(self._on_step)
        maze = GeneratedMaze.from_generator(
            self._generator, self._config.entry, self._config.exit)
        self._repository.save(self._config.output_file, maze)
        return maze
```

<details>
<summary><code>mazegen/entities/maze.py</code></summary>

```python title="mazegen/entities/maze.py"
"""Mutable grid of wall masks, the state the generator carves."""

from collections.abc import Callable, Iterator, Sequence

from mazegen.errors import MazeError
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction
from mazegen.value_objects.pattern42 import Pattern42

ALL_WALLS = 15

StepListener = Callable[[Sequence[Sequence[int]]], None]


class Maze:
    """Grid of cells whose set bits are closed walls.

    Every cell starts with ALL_WALLS. Only open_wall and close_wall change
    the grid, always on both cells of the wall, so neighbours stay
    coherent, the border stays closed and the "42" cells keep their four
    walls.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        pattern: Cells of the "42", outside the maze graph.
    """

    def __init__(self, width: int, height: int, pattern: Pattern42,
                 on_change: StepListener | None = None) -> None:
        """Create a grid with every wall closed.

        Args:
            width: Number of columns.
            height: Number of rows.
            pattern: Cells of the "42" for this size.
            on_change: Called with the grid after every wall change; None
                for no call.
        """
        self.width = width
        self.height = height
        self.pattern = pattern
        self._on_change = on_change
        self._walls: list[list[int]] = [
            [ALL_WALLS] * width for _ in range(height)
        ]

    def __contains__(self, cell: object) -> bool:
        """Tell whether a cell lies inside the grid.

        Args:
            cell: Object to look up; only a Cell can be inside.

        Returns:
            True for a Cell with 0 <= x < width and 0 <= y < height.
        """
        return (isinstance(cell, Cell) and 0 <= cell.x < self.width
                and 0 <= cell.y < self.height)

    def cells(self) -> Iterator[Cell]:
        """Walk the grid row by row, skipping the "42".

        Yields:
            Every cell outside the "42", y outer and x inner.
        """
        for y in range(self.height):
            for x in range(self.width):
                cell = Cell(x, y)
                if cell not in self.pattern:
                    yield cell

    def walls(self, cell: Cell) -> int:
        """Closed walls of a cell.

        Args:
            cell: Cell inside the grid.

        Returns:
            The wall mask, 0 to 15.
        """
        return self._walls[cell.y][cell.x]

    def neighbour(self, cell: Cell, side: Direction) -> Cell | None:
        """Cell across one side, when it belongs to the maze graph.

        Args:
            cell: Starting cell.
            side: Side to look across.

        Returns:
            The neighbour, or None outside the grid and on the "42".
        """
        other = cell.step(side)
        if other not in self or other in self.pattern:
            return None
        return other

    def is_open(self, cell: Cell, side: Direction) -> bool:
        """Tell whether a side of a cell is a passage.

        Args:
            cell: Cell inside the grid.
            side: Side to check.

        Returns:
            True when the neighbour exists and the wall bit is clear.
        """
        return (self.neighbour(cell, side) is not None
                and not self.walls(cell) & side)

    def open_wall(self, cell: Cell, side: Direction) -> None:
        """Open the wall between a cell and its neighbour.

        Args:
            cell: Cell outside the "42".
            side: Side of the wall.

        Raises:
            MazeError: The wall is on the border or touches the "42".
        """
        other = self._other_side(cell, side)
        self._walls[cell.y][cell.x] &= ~side
        self._walls[other.y][other.x] &= ~side.opposite
        self._changed()

    def close_wall(self, cell: Cell, side: Direction) -> None:
        """Close the wall between a cell and its neighbour.

        Args:
            cell: Cell outside the "42".
            side: Side of the wall.

        Raises:
            MazeError: The wall is on the border or touches the "42".
        """
        other = self._other_side(cell, side)
        self._walls[cell.y][cell.x] |= side
        self._walls[other.y][other.x] |= side.opposite
        self._changed()

    def _changed(self) -> None:
        """Hand the grid to on_change, when there is one.

        The grid goes without a copy, so a 100x100 animation stays fast;
        the Sequence type tells mypy that the listener only reads it.
        """
        if self._on_change is not None:
            self._on_change(self._walls)

    def _other_side(self, cell: Cell, side: Direction) -> Cell:
        """Neighbour that shares a wall that may change.

        Args:
            cell: Cell on one side of the wall.
            side: Side of the wall.

        Returns:
            The cell on the other side of the wall.

        Raises:
            MazeError: The wall is on the border or touches the "42".
        """
        other = self.neighbour(cell, side)
        if other is None or cell in self.pattern:
            raise MazeError('internal: cannot change a border or "42" wall')
        return other

    def passages(self, cell: Cell) -> list[Direction]:
        """Open sides of a cell.

        Args:
            cell: Cell inside the grid.

        Returns:
            The open sides, in the order N, E, S, W.
        """
        return [side for side in Direction if self.is_open(cell, side)]

    def closed_sides(self, cell: Cell) -> list[Direction]:
        """Closed sides that face a cell of the maze graph.

        Args:
            cell: Cell inside the grid.

        Returns:
            The closed sides whose neighbour is inside the grid and outside
            the "42", in the order N, E, S, W.
        """
        return [
            side for side in Direction
            if self.neighbour(cell, side) is not None
            and self.walls(cell) & side
        ]

    def dead_ends(self) -> list[Cell]:
        """Real dead ends: one passage and a closed side to a free cell.

        A cell with one passage walled in only by the border and the "42"
        is not a real dead end.

        Returns:
            The real dead ends, in the order of cells().
        """
        return [
            cell for cell in self.cells()
            if len(self.passages(cell)) == 1 and self.closed_sides(cell)
        ]

    def loop_count(self) -> int:
        """Independent cycles of the connected maze.

        Returns:
            Passages minus cells outside the "42" plus one.
        """
        ends = 0
        count = 0
        for cell in self.cells():
            ends += len(self.passages(cell))
            count += 1
        return ends // 2 - count + 1

    def find_open_3x3(self, cell: Cell) -> Cell | None:
        """Find a 3x3 window around a cell with its 12 inner walls open.

        Only an opening can complete a window, and only a window that holds
        the opened wall, so looking at the up to 9 windows that hold one of
        its cells is enough.

        Args:
            cell: Cell that every window looked at contains.

        Returns:
            The top-left cell of the first fully open window, row by row;
            None when every such window has a closed inner wall.
        """
        for y0 in range(max(cell.y - 2, 0), min(cell.y, self.height - 3) + 1):
            for x0 in range(max(cell.x - 2, 0),
                            min(cell.x, self.width - 3) + 1):
                if self._window_open(x0, y0):
                    return Cell(x0, y0)
        return None

    def _window_open(self, x0: int, y0: int) -> bool:
        """Tell whether the 3x3 window at a corner is fully open.

        Stopping at the first closed wall rejects most windows after one
        or two reads.

        Args:
            x0: Column of the top-left cell of the window.
            y0: Row of the top-left cell of the window.

        Returns:
            True when the 6 East and the 6 South inner walls are open.
        """
        for y in range(y0, y0 + 3):
            for x in range(x0, x0 + 3):
                walls = self.walls(Cell(x, y))
                if x < x0 + 2 and walls & Direction.EAST:
                    return False
                if y < y0 + 2 and walls & Direction.SOUTH:
                    return False
        return True

    def rows(self) -> list[list[int]]:
        """Copy of the grid, one list per row.

        Returns:
            height lists of width wall masks.
        """
        return [row[:] for row in self._walls]
```

</details>

```text title="config.txt"
# Width of the maze, in cells (1 to 100)
WIDTH=20
# Height of the maze, in cells (1 to 100)
HEIGHT=15
# Entry cell as x,y (x = column, y = row, both from 0)
ENTRY=0,0
# Exit cell as x,y
EXIT=19,14
# File that receives the maze in hexadecimal
OUTPUT_FILE=maze.txt
# True: perfect maze (single path); False: Pac-Man board (default)
PERFECT=False
# Uncomment to get the same maze on every run
# SEED=42
# Algorithm of the perfect maze: backtracker (default), kruskal or prim
# ALGORITHM=prim
# Uncomment to watch the walls open while the maze is generated
# ANIMATION=True
```
