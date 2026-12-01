---
sidebar_position: 3
title: Vários algoritmos
---

# Vários algoritmos

O enunciado sugere como bônus "suportar **múltiplos algoritmos** de geração de labirinto". Cada
algoritmo dá ao labirinto uma "textura" própria: corredores longos ou curtos, poucos ou muitos
becos. Este projeto oferece três para o labirinto perfeito: o *recursive backtracker* da
[parte 6](../06-carver/02-recursive-backtracker.md), que continua sendo o padrão, e os algoritmos
de **Kruskal** e de **Prim**, dois clássicos que o próprio enunciado cita no prefácio. A chave
opcional `ALGORITHM` do arquivo de configuração escolhe qual.

## O que os três têm em comum

Um labirinto perfeito é uma **árvore geradora** (*spanning tree*) das células
([parte 6](../06-carver/01-labirinto-perfeito.md)): pense em cada célula como um ponto e em cada
passagem como uma ligação entre dois pontos. A árvore geradora liga **todas** as células, com
exatamente um caminho entre duas quaisquer e, por isso, **sem ciclo**. Numa grade 20x15 com o
"42", são 282 células livres, ligadas por 281 passagens: uma a menos que o número de células, como
toda árvore.

Qualquer algoritmo que construa uma árvore geradora das células fora do "42" serve. O resto do
gerador não muda: o *braiding* transforma qualquer árvore num tabuleiro de Pac-Man sem becos
([página 2](./02-o-tabuleiro-sem-becos.md)), e a busca do caminho mais curto funciona em qualquer
grade ([parte 7](../07-solver/01-busca-em-largura.md)). Os três algoritmos diferem só no jeito de
escolher quais paredes abrir:

- o **backtracker** anda de célula em célula, sempre o mais longe possível, e volta atrás quando
  fica sem saída;
- o **Kruskal** sorteia a ordem de todas as paredes de dentro da grade e abre cada uma que liga
  dois pedaços ainda separados;
- o **Prim** faz uma árvore só crescer a partir da entrada, uma célula vizinha sorteada de cada
  vez.

## Kruskal: juntar árvores

O algoritmo de Kruskal começa com cada célula sozinha: 282 árvores de uma célula só, todas as
paredes fechadas. Depois:

1. faz a lista de todas as **paredes de dentro** da grade, as que separam duas células livres
   (sem a borda e sem as paredes do "42"), e sorteia a ordem dessa lista;
2. percorre a lista. Para cada parede, olha as duas células que ela separa:
   - se estão em **árvores diferentes**, abre a parede: as duas árvores viram uma só;
   - se já estão na **mesma árvore**, deixa a parede fechada. Já existe um caminho entre as duas
     células, e abrir mais um formaria um ciclo.

Cada parede aberta junta duas árvores em uma, então o número de árvores cai de 1 em 1. Com 282
células, depois de 281 aberturas resta uma árvore só, que liga tudo. Nenhuma abertura liga duas
células da mesma árvore, então nunca nasce um ciclo: o resultado é uma árvore geradora. Numa grade
20x15 com o "42" há 509 paredes de dentro; 281 são abertas e 228 ficam fechadas.

Os quadros abaixo são o Kruskal de uma grade 6x4 (sem "42": ele só aparece a partir de 9x7), com
`random.Random(5)`. Cada cor é uma árvore; branco é uma célula ainda sozinha. A linha verde é a
parede que acabou de ser aberta; a vermelha, uma parede recusada porque as duas células já estavam
na mesma árvore. A grade tem 38 paredes de dentro: 23 abertas (24 células menos 1) e 15 recusadas.

![Seis quadros do Kruskal numa grade 6 por 4: as paredes 1, 6 e 16 abertas, juntando árvores coloridas; as paredes 17, 23 e 38 recusadas, porque as duas células já estão na mesma árvore; no fim, uma árvore só](/img/bonus/kruskal-passos.svg)

As árvores crescem em vários lugares ao mesmo tempo e se juntam em pontos sorteados. É por isso
que o Kruskal deixa muitos corredores curtos e muitos becos.

### Saber se duas células estão na mesma árvore

A pergunta "estas duas células estão na mesma árvore?" aparece 509 vezes numa grade 20x15. Procurar
um caminho entre as duas a cada vez seria lento. A estrutura clássica para responder rápido chama-se
**union-find** ("unir e achar"):

- cada árvore tem uma célula **representante**, a sua **raiz**;
- cada célula guarda um **pai**, outra célula da mesma árvore. Seguindo os pais a partir de
  qualquer célula, chega-se à raiz, que é pai de si mesma;
- duas células estão na mesma árvore quando chegam à **mesma raiz**;
- para **unir** duas árvores, basta a raiz de uma passar a ter como pai a raiz da outra.

No projeto, os pais ficam num dicionário, `parent`, que leva cada célula ao seu pai. No começo,
cada célula é pai de si mesma: 282 raízes, 282 árvores. A busca da raiz é o método `_root`:

```python
    @staticmethod
    def _root(parent: dict[Cell, Cell], cell: Cell) -> Cell:
        """Representative of the tree of a cell.

        Args:
            parent: Parent of every cell; a root is its own parent.
            cell: Cell whose tree is looked up.

        Returns:
            The root of the tree.
        """
        while parent[cell] != cell:
            # Path halving keeps the chains short on a 100x100 grid.
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell
```

- `while parent[cell] != cell:` sobe enquanto a célula não for a raiz.
- `parent[cell] = parent[parent[cell]]` é o **encurtamento pela metade** (*path halving*): antes
  de subir, a célula passa a apontar para o **avô**, pulando um degrau. Sem isso, as uniões podem
  formar cadeias longas de pais: num Kruskal 100x100, com as sementes de 1 a 100, a subida mais
  longa de cada labirinto passa por 417 a 567 pais. Com o encurtamento, cada busca deixa a cadeia
  mais curta para a próxima, e a subida mais longa fica em 6 ou 7.
- `cell = parent[cell]` sobe para esse avô.
- `@staticmethod` marca um método que não recebe `self`: ele não usa nenhum dado do objeto, só os
  argumentos, e se chama direto pela classe, como `Carver._root(parent, cell)`
  ([parte 10](../10-utilitarios/03-inteiros-sem-surpresa.md)). Dentro da classe, `self._root(...)`
  também funciona.

Numa cadeia `0,0 → 1,0 → 2,0 → 3,0`, com `3,0` a raiz, a busca a partir de `0,0` devolve `3,0` e
deixa `0,0` apontando para `2,0`: a cadeia a partir dela tem um degrau a menos. Na raiz do projeto:

```bash
.venv/bin/python - <<'EOF'
from mazegen.services.carver import Carver
from mazegen.value_objects.cell import Cell

a, b, c, d = Cell(0, 0), Cell(1, 0), Cell(2, 0), Cell(3, 0)
parent = {a: b, b: c, c: d, d: d}
print(Carver._root(parent, a))
print(parent[a], parent[b], parent[c])
EOF
```

```text
Cell(x=3, y=0)
Cell(x=2, y=0) Cell(x=2, y=0) Cell(x=3, y=0)
```

### O `_kruskal`

```python
    def _kruskal(self, maze: Maze, rng: random.Random) -> None:
        """Open the inner walls in random order when they join two trees.

        Every cell starts as a tree of its own; a wall between two cells
        of the same tree would close a cycle and stays closed.

        Args:
            maze: Fresh maze with every wall closed.
            rng: The single random source of the generator.
        """
        parent: dict[Cell, Cell] = {cell: cell for cell in maze.cells()}
        walls: list[tuple[Cell, Direction]] = [
            (cell, side)
            for cell in maze.cells()
            for side in (Direction.EAST, Direction.SOUTH)
            if maze.neighbour(cell, side) is not None
        ]
        rng.shuffle(walls)
        for cell, side in walls:
            root = self._root(parent, cell)
            other = self._root(parent, cell.step(side))
            if root != other:
                parent[root] = other
                maze.open_wall(cell, side)
```

- `parent` começa com cada célula livre apontando para si mesma. `maze.cells()` percorre a grade
  pulando o "42" ([parte 5](../05-maze/03-consultar-a-grade.md)).
- `walls` é a lista das paredes de dentro, cada uma como um par (célula, lado). Cada parede
  interna separa duas células, e olhar só o lado **Leste** e o **Sul** de cada célula conta cada
  parede uma vez: a parede Oeste de uma célula é a Leste da vizinha, e a Norte é a Sul da de cima.
  `maze.neighbour(cell, side)` devolve `None` na borda e no "42", e essas paredes ficam de fora.
- `rng.shuffle(walls)` embaralha a lista no lugar, com o sorteador único do gerador: a mesma
  semente dá a mesma ordem, e portanto o mesmo labirinto.
- Para cada parede, `root` e `other` são as raízes das duas células. Se forem diferentes, as
  árvores se unem (`parent[root] = other`) e a parede abre. Se forem iguais, nada acontece.

O Kruskal não recebe a entrada: ele não cresce a partir de célula nenhuma, e a árvore final liga
todas as células de qualquer jeito.

## Prim: crescer uma árvore só

O algoritmo de Prim (na versão aleatória usada para labirintos) faz o contrário do Kruskal: uma
única árvore, que começa na entrada e cresce uma célula de cada vez. Ele guarda uma **fronteira**:
a lista dos lados das células que já estão na árvore, cada um uma parede que talvez leve a uma
célula nova.

1. A árvore começa só com a entrada, e a fronteira com os 4 lados dela.
2. Enquanto a fronteira não estiver vazia, sorteia e tira dela um lado:
   - se o lado dá para a borda, para o "42" ou para uma célula que já está na árvore, ele é
     descartado;
   - senão, a parede abre, a célula do outro lado entra na árvore, e os 4 lados dela entram na
     fronteira.

Cada abertura acrescenta uma célula nova à árvore, ligada por uma única passagem a uma célula que
já estava nela: nunca nasce um ciclo. A fronteira só esvazia quando nenhum lado leva a uma célula
nova, ou seja, quando a árvore tem todas as células livres.

Os quadros abaixo são o Prim da mesma grade 6x4, com `random.Random(5)`. Verde-claro é a árvore;
azul, as células fora dela que algum lado da fronteira alcança; laranja, a célula que acabou de
entrar.

![Seis quadros do Prim numa grade 6 por 4: a árvore verde cresce a partir do canto de cima à esquerda, com as células azuis da fronteira em volta, até ocupar as 24 células](/img/bonus/prim-passos.svg)

A árvore cresce pela borda inteira dela ao mesmo tempo, como uma mancha, e não por um corredor
comprido como o backtracker. Os galhos saem curtos e cheios de becos.

### O `_prim`

```python
    def _prim(self, maze: Maze, start: Cell, rng: random.Random) -> None:
        """Grow one tree from the start through random frontier walls.

        The frontier holds every side of the cells already in the tree; a
        side that faces the border, the "42" or a cell already in the tree
        is dropped when drawn.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
        """
        visited: set[Cell] = {start}
        frontier: list[tuple[Cell, Direction]] = [
            (start, side) for side in Direction
        ]
        while frontier:
            cell, side = frontier.pop(rng.randrange(len(frontier)))
            nxt = maze.neighbour(cell, side)
            if nxt is None or nxt in visited:
                continue
            maze.open_wall(cell, side)
            visited.add(nxt)
            frontier.extend((nxt, other) for other in Direction)
```

- `visited` é o conjunto das células da árvore; `frontier`, a lista dos pares (célula, lado).
  `for side in Direction` percorre os quatro lados, na ordem N, E, S, W
  ([parte 4](../04-value-objects/02-direction-bits.md)).
- `rng.randrange(len(frontier))` sorteia uma posição da lista, de 0 a `len(frontier) - 1`, e
  `frontier.pop(posição)` tira o item dessa posição e o devolve. As duas juntas sorteiam e removem
  numa linha só.
- `maze.neighbour(cell, side)` devolve `None` para a borda e o "42"; com `nxt in visited`, o lado
  que dá para a própria árvore também é descartado. O `continue` volta ao `while`.
- O lado que sobra abre a parede, põe a célula nova na árvore e estende a fronteira com os 4 lados
  dela. Um desses lados é o de volta, para a célula de onde se veio: ele será descartado quando
  sorteado, por cair na árvore.

Os lados descartados não são desperdício de sorteio: cada célula põe os seus 4 lados na fronteira,
e cada um sai dela uma vez. Na grade 6x4 dos quadros, são 96 sorteios para 23 aberturas.

## A mesma semente, três labirintos

O `config.txt` do repositório com `SEED=42`, nos três algoritmos, em cima com `PERFECT=True` e
embaixo com `PERFECT=False`. As cores são as da [página 2](./02-o-tabuleiro-sem-becos.md):
laranja é beco real, amarelo é beco cercado pelo "42".

![Seis labirintos 20 por 15 com a seed 42: em cima, perfeitos do backtracker com 32 becos reais, do Kruskal com 81 e do Prim com 85; embaixo, os tabuleiros Pac-Man dos três, todos com 0 becos reais](/img/bonus/tres-algoritmos-20x15.svg)

A diferença aparece em números. Nos labirintos perfeitos 20x15, com as sementes de 1 a 100, o
backtracker deixa de 24 a 37 becos reais; o Kruskal, de 74 a 95; o Prim, de 74 a 98. Na linha de
baixo, os três tabuleiros de Pac-Man saem com 0 becos reais, mas com quantidades diferentes de
ciclos: cada beco aberto pelo *braiding* liga duas células que já estavam ligadas, e por isso cria
um ciclo. Com a semente 42, são 32 ciclos no backtracker, 63 no Kruskal e 67 no Prim
([página 5](./05-validar-os-bonus.md)): os tabuleiros do Kruskal e do Prim ficam mais abertos.

O backtracker continua sendo o padrão, por escolha do projeto, por dois motivos:

- os corredores longos dele desenham bem na tela, e os poucos becos são poucas paredes a abrir no
  modo Pac-Man;
- sem a chave `ALGORITHM`, o gerador dá os mesmos labirintos da versão obrigatória: o código do
  backtracker é o mesmo, sorteia os mesmos números na mesma ordem, e cada semente dá o mesmo
  labirinto.

O trecho a seguir, na raiz do projeto, conta os becos dos três algoritmos nas sementes de 1 a 100.
Para cada labirinto perfeito, conta as células fora do "42" com um único lado aberto (`open_sides`
é a lista dos bits de parede que valem 0) e tira os 2 becos cercados pelo "42", que todo labirinto
20x15 tem:

```bash
.venv/bin/python - <<'EOF'
from mazegen import MazeGenerator

for algorithm in ("backtracker", "kruskal", "prim"):
    counts = []
    for seed in range(1, 101):
        gen = MazeGenerator(20, 15, perfect=True, seed=seed,
                            algorithm=algorithm)
        gen.generate()
        ends = 0
        for y, row in enumerate(gen.grid):
            for x, walls in enumerate(row):
                open_sides = [bit for bit in (1, 2, 4, 8) if not walls & bit]
                if (x, y) not in gen.pattern and len(open_sides) == 1:
                    ends += 1
        counts.append(ends - 2)
    print(algorithm, min(counts), "a", max(counts))
EOF
```

```text
backtracker 24 a 37
kruskal 74 a 95
prim 74 a 98
```

## O `carve` escolhe

O `Carver` ganha a tupla dos nomes aceitos, no nível do módulo, e o método `carve` passa a
despachar para um dos três:

```python
ALGORITHMS = ("backtracker", "kruskal", "prim")
```

```python
    def carve(self, maze: Maze, start: Cell, rng: random.Random,
              algorithm: str = "backtracker") -> None:
        """Run one of the ALGORITHMS on a fresh maze.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
            algorithm: Name from ALGORITHMS.
        """
        if algorithm == "kruskal":
            self._kruskal(maze, rng)
        elif algorithm == "prim":
            self._prim(maze, start, rng)
        else:
            self._backtracker(maze, start, rng)
```

- O backtracker da parte 6 vira o método `_backtracker`, com o mesmo corpo; o `_` no começo do
  nome marca um método interno, chamado só pela própria classe.
- O `else` cobre o `"backtracker"`. Nomes errados nunca chegam aqui: o `MazeGenerator` os recusa
  antes, no construtor.
- `ALGORITHMS` fica num lugar só, e quem precisa da lista a importa daqui: o `MazeGenerator` e o
  `MazeConfig`. Um quarto algoritmo entraria na tupla e num `elif`, e as duas validações o
  aceitariam sem mudar.

## O parâmetro `algorithm` do `MazeGenerator`

O construtor ganha um último parâmetro, com o backtracker como padrão:

```python
    def __init__(self, width: int, height: int,
                 entry: tuple[int, int] = (0, 0),
                 exit: tuple[int, int] | None = None, perfect: bool = False,
                 seed: int | None = None,
                 algorithm: str = "backtracker") -> None:
```

Por ser o último e ter valor padrão, quem já usava o pacote sem ele continua funcionando. A
validação entra na sequência das outras ([parte 9](../09-gerador/03-validar-os-parametros.md)):

```python
        if algorithm not in ALGORITHMS:
            raise MazeError(f"algorithm must be one of {', '.join(ALGORITHMS)}"
                            f", got {algorithm!r}")
```

- `', '.join(ALGORITHMS)` escreve os três nomes separados por vírgula, e a mensagem nunca fica
  desatualizada em relação à tupla.
- `{algorithm!r}` mostra o valor recebido com aspas, como o Python o escreveria: `'Prim'`, `None`.
- A comparação é exata: `"Prim"`, com maiúscula, é recusado. Quem lê o arquivo de configuração
  converte para minúsculas antes de chamar o gerador (abaixo); quem usa o pacote direto passa o
  nome como está na documentação.

```bash
.venv/bin/python -c 'from mazegen import MazeGenerator; MazeGenerator(20, 15, algorithm="Prim")' 2>&1 | tail -n 1
```

```text
mazegen.errors.MazeError: algorithm must be one of backtracker, kruskal, prim, got 'Prim'
```

(O `2>&1` junta a saída de erros à saída normal, e o `tail -n 1` mostra só a última linha do
*traceback*, a da exceção.)

O nome fica guardado com os outros parâmetros e chega ao `Carver` em cada `generate`:

```python
        self._algorithm = algorithm
```

```python
        Carver().carve(maze, self._entry, self._rng, self._algorithm)
```

A documentação do pacote, a docstring de `mazegen/__init__.py`
([parte 9](../09-gerador/06-documentacao-do-modulo.md)), descreve o parâmetro, o erro novo e usa o
Prim no exemplo:

```text
MazeGenerator(width, height, entry=(0, 0), exit=None, perfect=False,
seed=None, algorithm="backtracker") takes:
...
    algorithm (str, default "backtracker"): algorithm that carves the
        perfect maze, "backtracker", "kruskal" or "prim"; the Pac-Man
        board starts from that perfect maze; e.g. "prim".
...
equal to exit, perfect=False with (width - 1) * (height - 1) < 2, or
an algorithm other than the three above. The message names the
parameter.
...
    gen = MazeGenerator(width=20, height=15, seed=42, algorithm="prim")
```

## A chave `ALGORITHM`

O enunciado permite chaves a mais no arquivo de configuração e dá exatamente este exemplo: "Você
pode adicionar chaves extras (ex.: seed, algoritmo, modo de exibição) se for útil". O `MazeConfig`
([parte 11](../11-configuracao/01-o-value-object-maze-config.md)) ganha o campo `algorithm`, lido
da chave opcional `ALGORITHM`:

```python
from mazegen.services.carver import ALGORITHMS
```

```python
DEFAULT_ALGORITHM = "backtracker"
```

```python
        algorithm = raw.get("ALGORITHM", DEFAULT_ALGORITHM).lower()
        if algorithm not in ALGORITHMS:
            raise ConfigError(
                f"ALGORITHM must be one of {', '.join(ALGORITHMS)}, "
                f"got '{raw['ALGORITHM']}'")
```

- `raw` é o dicionário das chaves lidas do arquivo, já em maiúsculas e com os valores sem espaços
  em volta ([parte 11](../11-configuracao/09-linha-a-linha.md)). `raw.get("ALGORITHM",
  DEFAULT_ALGORITHM)` devolve o valor da chave, ou o padrão quando ela não está no arquivo.
- `.lower()` passa o valor para minúsculas: `Prim`, `PRIM` e `prim` valem o mesmo, como as chaves
  e os booleanos do arquivo, que também são aceitos em qualquer caixa.
- A mensagem cita o valor **como estava no arquivo**, `raw['ALGORITHM']`, e não a versão em
  minúsculas. Esse acesso só acontece quando a chave existe: sem ela, o valor é o padrão, que está
  na tupla, e o `raise` nunca roda.
- O `create` devolve o campo novo junto com os outros: `return cls(width, height, entry, exit,
  output_file, perfect, seed, algorithm, animation)`. O `animation` é o bônus da
  [próxima página](./04-a-animacao.md).

O `a_maze_ing.py` ([parte 14](../14-menu-e-main/05-o-composition-root.md)) passa o campo ao
gerador:

```python
        generator = MazeGenerator(config.width, config.height, config.entry,
                                  config.exit, config.perfect, config.seed,
                                  config.algorithm)
```

E o `config.txt` ganha a chave comentada, com os três valores aceitos no comentário de cima. Com o
`#`, ela não vale, e o padrão continua sendo o backtracker:

```text
# Algorithm of the perfect maze: backtracker (default), kruskal or prim
# ALGORITHM=prim
```

## Experimente

Na raiz do projeto, uma cópia do `config.txt` com `ALGORITHM=Kruskal`, em maiúscula, e
`SEED=42`. O `sed -e` aplica as duas trocas na mesma cópia: cada `s/A/B/` troca o texto `A` pelo
`B`, e `^` e `$` exigem a linha inteira igual ([página 5](./05-validar-os-bonus.md) explica com
calma):

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^# ALGORITHM=prim$/ALGORITHM=Kruskal/' config.txt > bonus_alg.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_alg.txt > /dev/null
echo "código de saída: $?"
head -n 2 maze.txt
```

```text
código de saída: 0
95515155391391513913
c1543a9546806a940282
```

Um nome que não existe:

```bash
sed 's/^# ALGORITHM=prim$/ALGORITHM=dfs/' config.txt > bonus_alg.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_alg.txt > /dev/null
echo "código de saída: $?"
rm bonus_alg.txt
```

```text
Error: bonus_alg.txt: ALGORITHM must be one of backtracker, kruskal, prim, got 'dfs'
código de saída: 1
```

A linha de erro aparece mesmo com o `> /dev/null`, porque vai para a saída de erros, que o `>` não
redireciona ([parte 14](../14-menu-e-main/07-a-barreira-de-erros.md)).

## Os arquivos completos

O `mazegen/services/carver.py`:

```python title="mazegen/services/carver.py"
"""Algorithms that carve the perfect maze: a spanning tree of the cells."""

import random

from mazegen.entities.maze import Maze
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction

ALGORITHMS = ("backtracker", "kruskal", "prim")


class Carver:
    """Carve a spanning tree of the cells outside the "42"."""

    def carve(self, maze: Maze, start: Cell, rng: random.Random,
              algorithm: str = "backtracker") -> None:
        """Run one of the ALGORITHMS on a fresh maze.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
            algorithm: Name from ALGORITHMS.
        """
        if algorithm == "kruskal":
            self._kruskal(maze, rng)
        elif algorithm == "prim":
            self._prim(maze, start, rng)
        else:
            self._backtracker(maze, start, rng)

    def _backtracker(self, maze: Maze, start: Cell,
                     rng: random.Random) -> None:
        """Run a randomised depth-first search with an explicit stack.

        CPython stops recursion at about 1000 frames; a 100x100 maze needs
        up to 10 000, so the stack lives in a list.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
        """
        visited: set[Cell] = {start}
        stack: list[Cell] = [start]
        while stack:
            current = stack[-1]
            options: list[Direction] = []
            for side in Direction:
                nxt = maze.neighbour(current, side)
                if nxt is not None and nxt not in visited:
                    options.append(side)
            if not options:
                stack.pop()
                continue
            side = rng.choice(options)
            maze.open_wall(current, side)
            nxt = current.step(side)
            visited.add(nxt)
            stack.append(nxt)

    def _kruskal(self, maze: Maze, rng: random.Random) -> None:
        """Open the inner walls in random order when they join two trees.

        Every cell starts as a tree of its own; a wall between two cells
        of the same tree would close a cycle and stays closed.

        Args:
            maze: Fresh maze with every wall closed.
            rng: The single random source of the generator.
        """
        parent: dict[Cell, Cell] = {cell: cell for cell in maze.cells()}
        walls: list[tuple[Cell, Direction]] = [
            (cell, side)
            for cell in maze.cells()
            for side in (Direction.EAST, Direction.SOUTH)
            if maze.neighbour(cell, side) is not None
        ]
        rng.shuffle(walls)
        for cell, side in walls:
            root = self._root(parent, cell)
            other = self._root(parent, cell.step(side))
            if root != other:
                parent[root] = other
                maze.open_wall(cell, side)

    @staticmethod
    def _root(parent: dict[Cell, Cell], cell: Cell) -> Cell:
        """Representative of the tree of a cell.

        Args:
            parent: Parent of every cell; a root is its own parent.
            cell: Cell whose tree is looked up.

        Returns:
            The root of the tree.
        """
        while parent[cell] != cell:
            # Path halving keeps the chains short on a 100x100 grid.
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    def _prim(self, maze: Maze, start: Cell, rng: random.Random) -> None:
        """Grow one tree from the start through random frontier walls.

        The frontier holds every side of the cells already in the tree; a
        side that faces the border, the "42" or a cell already in the tree
        is dropped when drawn.

        Args:
            maze: Fresh maze with every wall closed.
            start: Entry cell, outside the "42".
            rng: The single random source of the generator.
        """
        visited: set[Cell] = {start}
        frontier: list[tuple[Cell, Direction]] = [
            (start, side) for side in Direction
        ]
        while frontier:
            cell, side = frontier.pop(rng.randrange(len(frontier)))
            nxt = maze.neighbour(cell, side)
            if nxt is None or nxt in visited:
                continue
            maze.open_wall(cell, side)
            visited.add(nxt)
            frontier.extend((nxt, other) for other in Direction)
```

Os outros três arquivos que os algoritmos mudam trazem também as linhas da animação (`on_step` e
`animation`), explicadas na [próxima página](./04-a-animacao.md).

<details>
<summary><code>mazegen/generator.py</code></summary>

```python title="mazegen/generator.py"
"""Public facade of the package: MazeGenerator."""

import random

from mazegen.entities.maze import Maze, StepListener
from mazegen.errors import MazeError
from mazegen.services.braider import Braider
from mazegen.services.carver import ALGORITHMS, Carver
from mazegen.services.solver import Solver
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.pattern42 import Pattern42

MIN_SIZE = 1
MAX_SIZE = 100


def _is_int(value: object) -> bool:
    """Tell whether the value is an int that is not a bool.

    Args:
        value: Any value passed by the caller.

    Returns:
        True for int values; False for bool, which is a subclass of int.
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _is_point(value: object) -> bool:
    """Tell whether the value is an (x, y) tuple of two ints.

    Args:
        value: Any value passed by the caller.

    Returns:
        True for a tuple of exactly two ints.
    """
    return (isinstance(value, tuple) and len(value) == 2
            and all(_is_int(item) for item in value))


class MazeGenerator:
    """Generate perfect mazes or Pac-Man boards with a "42" in the middle.

    Attributes:
        grid: height rows of width wall masks after generate(); empty
            before it.
        solution: Shortest path from entry to exit after generate(), one
            letter N, E, S or W per step; empty before it.
        pattern: (x, y) cells of the "42"; empty when it does not fit.
    """

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int] = (0, 0),
                 exit: tuple[int, int] | None = None, perfect: bool = False,
                 seed: int | None = None,
                 algorithm: str = "backtracker") -> None:
        """Validate the parameters and prepare the single random source.

        Args:
            width: Number of columns, MIN_SIZE to MAX_SIZE.
            height: Number of rows, MIN_SIZE to MAX_SIZE.
            entry: Entry cell as (x, y).
            exit: Exit cell as (x, y); None means the bottom-right cell.
            perfect: True for a perfect maze, False for a Pac-Man board.
            seed: Seed of the random source; None for a fresh one.
            algorithm: Algorithm of the perfect maze, one of ALGORITHMS.

        Raises:
            MazeError: A parameter has the wrong type or an impossible
                value; the message names it.
        """
        for name, value in (("width", width), ("height", height)):
            if not _is_int(value):
                raise MazeError(f"{name} must be an integer, got {value!r}")
            if not MIN_SIZE <= value <= MAX_SIZE:
                raise MazeError(f"{name} must be between {MIN_SIZE} and "
                                f"{MAX_SIZE}, got {value}")
        if exit is None:
            exit = (width - 1, height - 1)
        for name, point in (("entry", entry), ("exit", exit)):
            if not _is_point(point):
                raise MazeError(f"{name} must be a tuple of two integers, "
                                f"got {point!r}")
        for name, (x, y) in (("entry", entry), ("exit", exit)):
            if not (0 <= x < width and 0 <= y < height):
                raise MazeError(f"{name} ({x}, {y}) is outside the maze")
        if entry == exit:
            raise MazeError("entry and exit must differ")
        if not isinstance(perfect, bool):
            raise MazeError(f"perfect must be True or False, got {perfect!r}")
        if seed is not None and not _is_int(seed):
            raise MazeError(f"seed must be an integer or None, got {seed!r}")
        if algorithm not in ALGORITHMS:
            raise MazeError(f"algorithm must be one of {', '.join(ALGORITHMS)}"
                            f", got {algorithm!r}")
        if not perfect and (width - 1) * (height - 1) < 2:
            raise MazeError(
                "perfect=False needs (width - 1) x (height - 1) >= 2 for a "
                f"Pac-Man board, got {width}x{height}")
        pattern42 = Pattern42.for_size(width, height)
        for name, (x, y) in (("entry", entry), ("exit", exit)):
            if Cell(x, y) in pattern42:
                raise MazeError(f'{name} ({x}, {y}) lies on the "42" pattern')
        self._width = width
        self._height = height
        self._entry = Cell(*entry)
        self._exit = Cell(*exit)
        self._perfect = perfect
        self._algorithm = algorithm
        self._pattern42 = pattern42
        self._rng = random.Random(seed)
        self.grid: list[list[int]] = []
        self.solution = ""
        self.pattern: set[tuple[int, int]] = {
            cell.as_tuple() for cell in pattern42.cells
        }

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
        Carver().carve(maze, self._entry, self._rng, self._algorithm)
        if not self._perfect:
            Braider().braid(maze, self._rng)
        self.solution = Solver().shortest_path(maze, self._entry, self._exit)
        self.grid = maze.rows()
```

</details>

<details>
<summary><code>amazeing/domain/value_objects/maze_config.py</code></summary>

```python title="amazeing/domain/value_objects/maze_config.py"
"""Validated configuration of one run."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import TypeVar

from amazeing.errors import ConfigError
from amazeing.utils.value_parser import ValueParser
from mazegen.generator import MAX_SIZE, MIN_SIZE
from mazegen.services.carver import ALGORITHMS
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.pattern42 import Pattern42

MANDATORY_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
DEFAULT_ALGORITHM = "backtracker"

_T = TypeVar("_T")


@dataclass(frozen=True)
class MazeConfig:
    """Configuration that passed every rule of the configuration file.

    Attributes:
        width: Number of columns.
        height: Number of rows.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        output_file: Path of the output file.
        perfect: True for a perfect maze, False for a Pac-Man board.
        seed: Seed of the random source; None when SEED is absent.
        algorithm: Algorithm of the perfect maze, one of ALGORITHMS;
            DEFAULT_ALGORITHM when ALGORITHM is absent.
        animation: True when the generation is animated; False when
            ANIMATION is absent.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None
    algorithm: str
    animation: bool

    @classmethod
    def create(cls, raw: Mapping[str, str]) -> "MazeConfig":
        """Validate the raw values, stopping at the first broken rule.

        The generator checks the same rules, but checking them here lets
        the message name the key of the file instead of the parameter.

        Args:
            raw: Upper-case keys mapped to stripped values.

        Returns:
            The configuration.

        Raises:
            ConfigError: A rule is broken; the message has no file prefix.
        """
        missing = [key for key in MANDATORY_KEYS if key not in raw]
        if missing:
            raise ConfigError(
                "missing mandatory key(s): " + ", ".join(missing))
        width = _parse(raw, "WIDTH", ValueParser.to_int, "an integer")
        height = _parse(raw, "HEIGHT", ValueParser.to_int, "an integer")
        entry = _parse(raw, "ENTRY", ValueParser.to_coordinate,
                       "'x,y' with integers")
        exit = _parse(raw, "EXIT", ValueParser.to_coordinate,
                      "'x,y' with integers")
        output_file = raw["OUTPUT_FILE"]
        if not output_file:
            raise ConfigError("OUTPUT_FILE must not be empty")
        perfect = _parse(raw, "PERFECT", ValueParser.to_bool,
                         "True or False")
        seed = None
        if "SEED" in raw:
            seed = _parse(raw, "SEED", ValueParser.to_int, "an integer")
        algorithm = raw.get("ALGORITHM", DEFAULT_ALGORITHM).lower()
        if algorithm not in ALGORITHMS:
            raise ConfigError(
                f"ALGORITHM must be one of {', '.join(ALGORITHMS)}, "
                f"got '{raw['ALGORITHM']}'")
        animation = False
        if "ANIMATION" in raw:
            animation = _parse(raw, "ANIMATION", ValueParser.to_bool,
                               "True or False")
        for key, value in (("WIDTH", width), ("HEIGHT", height)):
            if not MIN_SIZE <= value <= MAX_SIZE:
                raise ConfigError(f"{key} must be between {MIN_SIZE} and "
                                  f"{MAX_SIZE}, got {value}")
        for key, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
            if not (0 <= x < width and 0 <= y < height):
                raise ConfigError(
                    f"{key}={x},{y} is outside the maze "
                    f"(x in 0..{width - 1}, y in 0..{height - 1})")
        if entry == exit:
            raise ConfigError("ENTRY and EXIT must differ")
        if not perfect and (width - 1) * (height - 1) < 2:
            raise ConfigError(
                "PERFECT=False needs (WIDTH - 1) x (HEIGHT - 1) >= 2 for a "
                f"Pac-Man board, got {width}x{height}")
        pattern = Pattern42.for_size(width, height)
        for key, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
            if Cell(x, y) in pattern:
                raise ConfigError(f'{key}={x},{y} lies on the "42" pattern')
        return cls(width, height, entry, exit, output_file, perfect, seed,
                   algorithm, animation)


def _parse(raw: Mapping[str, str], key: str, parser: Callable[[str], _T],
           expected: str) -> _T:
    """Convert one value and turn a parser error into a ConfigError.

    Args:
        raw: Upper-case keys mapped to stripped values.
        key: Key to convert.
        parser: ValueParser function for the type of the key.
        expected: Accepted format, as quoted in the message.

    Returns:
        The converted value.

    Raises:
        ConfigError: The value has the wrong format or too many digits.
    """
    value = raw[key]
    try:
        return parser(value)
    except OverflowError:
        raise ConfigError(
            f"{key} has more than {ValueParser.MAX_DIGITS} digits") from None
    except ValueError:
        raise ConfigError(f"{key} must be {expected}, got '{value}'") from None
```

</details>

<details>
<summary><code>mazegen/__init__.py</code></summary>

```python title="mazegen/__init__.py"
"""Generate random mazes with a "42" drawn by fully closed cells.

The package exposes one class, MazeGenerator, and one exception,
MazeError. Install it with:

    pip install mazegen-1.0.0-py3-none-any.whl

MazeGenerator(width, height, entry=(0, 0), exit=None, perfect=False,
seed=None, algorithm="backtracker") takes:

    width (int, required): number of columns, 1 to 100, e.g. 20.
    height (int, required): number of rows, 1 to 100, e.g. 15.
    entry (tuple[int, int], default (0, 0)): entry cell as (x, y),
        where x is the column and y is the row, e.g. (0, 0).
    exit (tuple[int, int] | None, default None): exit cell as (x, y),
        e.g. (19, 14); None means the bottom-right cell.
    perfect (bool, default False): True builds a perfect maze, with
        exactly one path between any two cells; False builds a
        Pac-Man board, with at least two loops and no dead end besides
        the cells walled in by the "42"; e.g. True.
    seed (int | None, default None): seed of the random source, e.g. 42;
        the same seed gives the same sequence of mazes; None gives a
        different one on every run.
    algorithm (str, default "backtracker"): algorithm that carves the
        perfect maze, "backtracker", "kruskal" or "prim"; the Pac-Man
        board starts from that perfect maze; e.g. "prim".

The constructor raises MazeError when a parameter has the wrong type
(width, height or seed not an int, entry or exit not a tuple of two
ints, perfect not a bool) or an impossible value: width or height
outside 1..100, entry or exit outside the grid or on the "42", entry
equal to exit, perfect=False with (width - 1) * (height - 1) < 2, or
an algorithm other than the three above. The message names the
parameter.

Each call to generate(on_step=None) builds a new maze and fills:

    grid (list[list[int]]): height rows of width integers; grid[y][x]
        holds the closed walls of cell (x, y) as bits N=1, E=2, S=4,
        W=8, so 15 is a fully closed cell. The output file writes each
        value as one hexadecimal digit.
    solution (str): the shortest path from entry to exit, one letter
        N, E, S or W per step.

on_step, None or a callable, is called after every wall change with
the grid being built, in the same format as grid, to be read and not
changed, during the call only; it serves to animate the generation and
the maze comes out the same with or without it. Anything else raises
MazeError.

pattern (set[tuple[int, int]]) holds the (x, y) cells of the "42" from
the constructor on. It is empty when the maze is narrower than 9 or
shorter than 7 cells and the "42" does not fit; the maze is generated
without it.

Example:
    from mazegen import MazeGenerator

    gen = MazeGenerator(width=20, height=15, seed=42, algorithm="prim")
    gen.generate()
    walls = gen.grid[0][0]
    print("north wall of (0, 0) closed:", bool(walls & 1))
    print(len(gen.pattern), "cells draw the 42")
    print(gen.solution)
"""

from mazegen.errors import MazeError
from mazegen.generator import MazeGenerator

__all__ = ["MazeGenerator", "MazeError"]
```

</details>
