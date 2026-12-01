---
sidebar_position: 8
title: Áreas abertas 3x3
---

# Áreas abertas 3x3

Um labirinto é feito de corredores, não de salões. O enunciado transforma isso numa regra
concreta: nenhum bloco de 3x3 células pode ficar totalmente aberto. O modo Pac-Man abre paredes
extras e corre o risco de criar um bloco assim, então precisa perguntar à grade, depois de abrir
uma parede, se em volta dela apareceu um bloco aberto. Quem responde é o método
`find_open_3x3` ("achar um 3x3 aberto"), com o seu auxiliar, `_window_open`. Os dois entram na
classe `Maze`, depois do `loop_count` da [página anterior](./06-contar-ciclos.md), sem import
novo.

## A regra

Nenhum bloco de 3x3 células pode ter **todas** as paredes de dentro abertas. O enunciado diz que
os corredores não podem ter mais de 2 células de largura, e dá o exemplo: uma área aberta 2x3 ou
3x2 pode, uma 3x3 nunca. Blocos abertos de 2x2 também são permitidos.

Um bloco 3x3 tem 12 paredes internas (as que ficam entre duas células do próprio bloco):

- entre as 3 colunas há 2 fileiras verticais de paredes, com 3 paredes cada: 6;
- entre as 3 linhas há 2 fileiras horizontais de paredes, com 3 paredes cada: 6.

Na figura, o bloco está em amarelo, as paredes fechadas são linhas grossas, e as abertas, linhas
finas tracejadas:

![Um bloco 3 por 3 com as 12 paredes internas abertas](/img/maze/janela-3x3-aberta.svg)

Basta **uma** parede interna fechada para o bloco deixar de ser uma área aberta. Aqui, a parede
entre as duas células verdes:

![O mesmo bloco com a parede entre 1,1 e 2,1 fechada](/img/maze/janela-3x3-fechada.svg)

O modo perfeito nunca forma um 3x3 aberto: abrir as 12 paredes entre 9 células criaria ciclos, e
um labirinto perfeito não tem ciclo nenhum. No modo Pac-Man, o `Braider`
([parte 8](../08-braider/04-a-regra-do-3x3.md)) abre paredes extras e, depois de cada abertura
que pode completar um 3x3, pergunta ao `Maze` se algum bloco em volta da célula ficou aberto. Se
ficou, ele fecha outra parede desse bloco.

## Janelas

Uma **janela** é um bloco 3x3 da grade, identificado pela célula do canto de cima à esquerda,
`x0,y0`. Para a janela caber na grade, as colunas `x0`, `x0 + 1` e `x0 + 2` precisam existir, então
`x0` vai de 0 até `width - 3`; o mesmo vale para `y0`, de 0 até `height - 3`. Numa grade 5x4 há 3
posições para `x0` e 2 para `y0`, ou seja, 3 x 2 = 6 janelas. A figura marca em amarelo a que
começa em `1,0`:

![Uma das seis janelas 3 por 3 de uma grade 5 por 4](/img/maze/janelas-5x4.svg)

## Só as janelas em volta da célula

Uma grade 100x100 tem 98 x 98 = 9 604 janelas. Conferir todas depois de cada parede aberta seria
desperdício, porque quase todas não podem ter mudado. O raciocínio:

1. antes da abertura, nenhuma janela está toda aberta: o labirinto perfeito não tem nenhuma, e o
   `Braider` corrige na hora toda abertura que completa uma;
2. abrir uma parede muda só aquela parede. Uma janela que não a tem por dentro continua com as
   mesmas 12 paredes internas, e continua com pelo menos uma fechada;
3. então só uma janela que tem a parede aberta por dentro pode ter ficado toda aberta. Essa janela
   contém as duas células da parede, e em particular a célula que o `Braider` acabou de abrir.

Basta, portanto, olhar as janelas que contêm essa célula. Para a janela conter a célula `x,y`, o
canto `x0` precisa estar em `x − 2`, `x − 1` ou `x` (a célula fica na terceira, na segunda ou na
primeira coluna da janela), e o mesmo vale para `y0`. São no máximo 3 x 3 = 9 janelas. Numa grade
5x5, para a célula `2,2` (em laranja), as 9 janelas, cada uma em amarelo, com o canto na legenda:

![As 9 janelas 3 por 3 que contêm a célula 2,2 de uma grade 5 por 5](/img/maze/janelas-da-celula.svg)

Perto da borda, algumas dessas posições não cabem na grade. Para a célula `0,1`, o canto `x0`
só pode ser 0 (as posições −2 e −1 ficam fora), e `y0` pode ser 0 ou 1 (−1 fica fora): sobram
2 janelas.

![As 2 janelas 3 por 3 que contêm a célula 0,1 de uma grade 5 por 5](/img/maze/janelas-da-borda.svg)

## `find_open_3x3`: as janelas de uma célula

```python
    def find_open_3x3(self, cell: Cell) -> Cell | None:
        for y0 in range(max(cell.y - 2, 0), min(cell.y, self.height - 3) + 1):
            for x0 in range(max(cell.x - 2, 0),
                            min(cell.x, self.width - 3) + 1):
                if self._window_open(x0, y0):
                    return Cell(x0, y0)
        return None
```

Os dois `range` são a conta acima escrita em Python:

- o primeiro canto é `cell.y - 2`, mas nunca menos que 0: `max(cell.y - 2, 0)`;
- o último é `cell.y`, mas nunca mais que `height - 3`, o último canto que cabe:
  `min(cell.y, self.height - 3)`;
- o `+ 1` existe porque o `range` para logo **antes** do valor final.

Para a célula `0,1` da grade 5x5: `y0` vai de `max(-1, 0) = 0` até `min(1, 2) = 1`, e `x0` de
`max(-2, 0) = 0` até `min(0, 2) = 0`. São as 2 janelas da figura.

Numa grade com menos de 3 linhas, `height - 3` é negativo, o `range` fica vazio, nenhuma janela é
testada, e a resposta é `None`. O mesmo vale para menos de 3 colunas.

O método devolve o canto `Cell(x0, y0)` da primeira janela aberta, linha por linha, ou `None`
quando nenhuma está; o tipo `Cell | None` da assinatura diz isso. O `Braider` usa o canto para
achar o centro da janela, a célula `x0 + 1, y0 + 1`
([parte 8](../08-braider/04-a-regra-do-3x3.md)).

Uma parede tem duas células, e as janelas que a contêm por dentro são no máximo 6, todas entre
as 9 de qualquer uma das duas células. Receber a célula, em vez da parede, deixa a assinatura
mais simples ao custo de até 3 janelas conferidas à toa; é escolha do projeto.

## `_window_open`: uma janela

```python
    def _window_open(self, x0: int, y0: int) -> bool:
        for y in range(y0, y0 + 3):
            for x in range(x0, x0 + 3):
                walls = self.walls(Cell(x, y))
                if x < x0 + 2 and walls & Direction.EAST:
                    return False
                if y < y0 + 2 and walls & Direction.SOUTH:
                    return False
        return True
```

Percorre as 9 células da janela e procura uma parede interna fechada. Cada parede interna é
conferida **uma vez só**, pela célula da esquerda ou pela de cima:

- as 6 paredes verticais são o **Leste** das células das duas primeiras colunas
  (`x < x0 + 2`);
- as 6 horizontais são o **Sul** das células das duas primeiras linhas (`y < y0 + 2`).

![Quem confere cada parede interna: E nas duas primeiras colunas, S nas duas primeiras linhas](/img/maze/janela-paredes-conferidas.svg)

Pela coerência (duas vizinhas sempre concordam sobre a parede que dividem), olhar o Leste de
`x,y` é o mesmo que olhar o Oeste de `x+1,y`, então não é preciso conferir os dois lados. A
coluna da direita e a linha de baixo não têm parede interna a conferir: o Leste e o Sul delas
dão para fora da janela.

Uma janela com célula do "42" nunca está aberta. Toda célula da janela divide pelo menos uma
parede interna com outra célula da janela, e a célula do "42" tem as quatro paredes fechadas:
essa parede interna está fechada. O laço a encontra lendo a própria célula do "42", quando ela
está nas duas primeiras colunas ou linhas, ou lendo a vizinha da esquerda ou de cima, que, pela
coerência, anota a mesma parede como fechada.

### Parar na primeira parede fechada

O `return False` sai na **primeira** parede fechada encontrada. Num labirinto, quase toda janela
tem uma parede fechada logo no começo, então a maioria custa uma ou duas leituras, em vez de 12.
Com no máximo 9 janelas por chamada, `find_open_3x3` faz poucas leituras em qualquer tamanho de
grade.

## Experimente

Com os dois métodos no `maze.py`, na raiz do projeto:

```bash
.venv/bin/python - <<'EOF'
from mazegen.entities.maze import Maze
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction
from mazegen.value_objects.pattern42 import Pattern42

maze = Maze(3, 3, Pattern42.for_size(3, 3))
for y in range(3):
    for x in range(3):
        if x < 2:
            maze.open_wall(Cell(x, y), Direction.EAST)
        if y < 2:
            maze.open_wall(Cell(x, y), Direction.SOUTH)
print([maze.walls(cell) for cell in maze.cells()])
print(maze.find_open_3x3(Cell(1, 1)), maze.loop_count())
maze.close_wall(Cell(1, 1), Direction.EAST)
print(maze.find_open_3x3(Cell(1, 1)))

big = Maze(5, 5, Pattern42.for_size(5, 5))
for y in range(3):
    for x in range(3):
        if x < 2:
            big.open_wall(Cell(x, y), Direction.EAST)
        if y < 2:
            big.open_wall(Cell(x, y), Direction.SOUTH)
print(big.find_open_3x3(Cell(2, 2)), big.find_open_3x3(Cell(3, 3)))
EOF
```

```text
[9, 1, 3, 8, 0, 2, 12, 4, 6]
Cell(x=0, y=0) 4
None
Cell(x=0, y=0) None
```

- O laço abre as 12 paredes internas de uma grade 3x3, com a mesma regra de "Leste das duas
  primeiras colunas, Sul das duas primeiras linhas".
- Na primeira linha impressa, as células vêm na ordem de `cells()`, linha por linha. A do meio,
  `1,1`, vale `0`: as quatro paredes abertas. Os cantos guardam só as duas paredes da borda
  (`9` = Norte + Oeste no canto de cima à esquerda).
- `find_open_3x3` devolve o canto da janela aberta, `Cell(x=0, y=0)`, o jeito como o Python
  mostra uma `Cell` ([parte 4](../04-value-objects/04-cell.md)). `loop_count` dá 4: os quatro
  quadrados 2x2 dentro do bloco.
- Fechar uma única parede, o Leste de `1,1`, já basta para o bloco deixar de ser aberto: `None`.
- Na grade 5x5, o mesmo bloco aberto ocupa as colunas e as linhas 0 a 2. A célula `2,2` está
  nele, e a resposta é o canto `0,0`. A célula `3,3` fica fora dele: nenhuma das 9 janelas dela
  está aberta, e a resposta é `None`, mesmo com um bloco aberto na grade.
