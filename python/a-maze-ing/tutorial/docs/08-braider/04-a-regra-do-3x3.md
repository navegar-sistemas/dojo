---
sidebar_position: 4
title: A regra do 3x3
---

# A regra do 3x3

Cada parede que o `Braider` derruba aproxima o labirinto de um salão aberto, e o enunciado proíbe
salões. Quando uma abertura do passo (a) completa um salão, o `Braider` não pode simplesmente
fechá-la de novo: a parede foi aberta para acabar com um beco, e fechá-la devolveria o beco. A
saída é manter a abertura e fechar **outra** parede do salão, escolhida de um jeito que não cria
beco nenhum e não separa o labirinto.

## O que o enunciado proíbe

Nas palavras do enunciado: "O labirinto não pode ter grandes áreas abertas. Corredores não podem
ter mais de 2 células de largura. Por exemplo, você pode ter uma área aberta 2x3 ou 3x2, mas nunca
uma área aberta 3x3."

![Um bloco 3 por 3 todo aberto, proibido, ao lado de blocos 2 por 3 e 3 por 2 abertos, permitidos](/img/braider/area-3x3.svg)

Linhas cheias são paredes fechadas e linhas tracejadas são passagens. Vermelho claro marca o
bloco proibido; verde, os permitidos.

Um bloco de 3x3 células está **aberto** quando as 12 paredes de dentro dele estão abertas: as 6
paredes Leste das duas primeiras colunas e as 6 paredes Sul das duas primeiras linhas. As paredes
da volta do bloco não contam: um bloco todo aberto por dentro é um salão, mesmo cercado.

![Bloco 3 por 3 com as 6 paredes Leste internas em azul e as 6 paredes Sul internas em laranja](/img/braider/paredes-internas-3x3.svg)

Os blocos 3x3 que cabem na grade se chamam **janelas**, e cada uma é identificada pela célula do
canto de cima à esquerda. Numa grade 5x4 cabem 3 × 2 = 6 janelas:

![As 6 janelas 3 por 3 de uma grade 5 por 4, cada uma destacada em amarelo](/img/braider/janelas-5x4.svg)

Cada quadro destaca uma janela em amarelo; a legenda dá a célula do canto. O canto vai de `0,0` a
`2,1`: 3 posições na horizontal (5 − 3 + 1) vezes 2 na vertical (4 − 3 + 1).

## Onde um 3x3 aberto pode aparecer

- **No labirinto perfeito, nunca.** Um 3x3 aberto tem 12 passagens entre 9 células, e uma árvore
  de 9 células só tem 8 ([parte 6](../06-carver/01-labirinto-perfeito.md)). O `Carver` não precisa
  conferir nada.
- **No passo (b), nunca.** Ele só abre uma parede enquanto o labirinto tem menos de 2 ciclos, e um
  bloco a uma parede de ficar aberto já teria 3
  ([página 3](./03-criar-ciclos.md#por-que-o-passo-b-não-confere-o-3x3)).
- **No passo (a), sim.** Cada beco aberto cria um ciclo, e ciclos suficientes no mesmo canto
  acabam abrindo um 3x3 inteiro.

Com o recursive backtracker deste projeto, que deixa corredores longos e poucos becos, isso
dificilmente acontece. Mas o `Braider` não depende de como o labirinto foi cavado: ele recebe um
labirinto perfeito qualquer, e a garantia de "nenhum 3x3 aberto" não pode depender de sorte.

## Abrir, conferir e fechar outra parede

As linhas do passo (a) que cuidam da regra ([página 2](./02-abrir-os-becos.md)):

```python
            maze.open_wall(cell, rng.choice(maze.closed_sides(cell)))
            corner = maze.find_open_3x3(cell)
            while corner is not None:
                centre = Cell(corner.x + 1, corner.y + 1)
                maze.close_wall(centre, Direction.NORTH)
                corner = maze.find_open_3x3(cell)
```

1. a parede do beco `cell` é derrubada, e fica derrubada;
2. `find_open_3x3(cell)` confere as janelas que contêm `cell` e devolve o canto da primeira que
   ficou toda aberta, ou `None` ([parte 5](../05-maze/08-areas-abertas-3x3.md)). Só essas
   janelas podem ter mudado: antes da abertura não havia nenhuma janela aberta, e a única parede
   que mudou é uma parede de `cell`;
3. se uma janela ficou aberta, `centre` é a célula do meio dela, uma coluna à direita e uma linha
   abaixo do canto;
4. `close_wall(centre, Direction.NORTH)` fecha a parede entre o centro e a célula logo acima dele,
   a do meio da primeira linha da janela ([parte 5](../05-maze/05-abrir-e-fechar.md)). Com uma
   parede interna fechada, a janela deixa de estar aberta;
5. o `while` confere de novo e só termina quando nenhuma janela em volta de `cell` está aberta.

Numa grade 3x3 com 11 das 12 paredes internas abertas, a célula `0,0` é um beco real: só a
parede entre ela e `1,0` está fechada. O número em cada célula é quantas passagens ela tem:

![Três quadros de uma grade 3 por 3: o beco 0,0 com a parede vermelha a abrir; aberta, o bloco inteiro fica aberto; o Braider fecha a parede azul entre o centro 1,1 e a célula 1,0, e nenhuma célula fica com menos de 2 passagens](/img/braider/regra-3x3.svg)

No primeiro quadro, o beco `0,0` (laranja) tem 1 passagem, e a parede vermelha é a única que ele
pode abrir: as outras duas são da borda. No segundo, ela foi aberta, o bloco inteiro ficou aberto
(vermelho claro), e `find_open_3x3` devolve o canto `0,0`. No terceiro, o `Braider` fechou a parede
azul, entre o centro `1,1` e a célula `1,0` acima dele (as duas em verde): o centro ficou com 3
passagens, a célula de cima com 2, e o beco `0,0` continua com as suas 2.

## Por que nenhum beco volta

Fechar uma parede tira uma passagem das duas células dela. Se uma delas ficasse com 1, viraria um
beco. A parede entre o centro e a célula de cima nunca faz isso:

- **O beco não é tocado.** Antes da abertura, `cell` tinha 1 passagem; depois, tem 2. Numa janela
  toda aberta, as 4 células dos cantos têm 2 passagens dentro dela, as do meio das bordas têm 3, e
  o centro tem 4. Como `cell` tem só 2 passagens ao todo, ela só pode ser um canto. A parede
  fechada liga o centro à célula do meio da primeira linha, e nenhuma das duas é canto.
- **O centro fica com 3.** Ele tinha as 4 passagens, todas dentro da janela.
- **A célula de cima fica com pelo menos 2.** Ela tinha 3 passagens dentro da janela (para os
  dois lados e para o centro), e talvez uma para fora, acima. Perde só a do centro.

Nenhuma outra célula muda. Cada fechamento acontece numa janela toda aberta, então o mesmo
argumento vale para todos, e nenhuma célula do labirinto termina com menos de 2 passagens por
causa deles.

A conta de ciclos também fecha: a abertura acrescentou um ciclo, o fechamento tirou um, e o beco
deixou de ser beco do mesmo jeito.

## Por que o labirinto continua ligado

Fechar uma parede poderia partir o labirinto em dois pedaços, se ela fosse o único caminho entre
eles. Aqui não é: o centro e a célula de cima continuam ligados pelo resto da janela, que continua
aberto. Do centro dá para ir à célula da esquerda, subir para o canto de cima à esquerda e
seguir para a direita até a célula de cima. Todo caminho que passava pela parede fechada pode dar
essa volta, e o labirinto continua um pedaço só.

## Por que um `while`

O `while`, em vez de um `if`, deixa a garantia escrita no próprio laço: ele só termina quando
`find_open_3x3(cell)` devolve `None`. Há no máximo 9 janelas em volta de `cell`; cada volta fecha
uma delas, e fechar uma parede nunca abre janela nenhuma, então o laço sempre termina.

Na prática, o corpo roda no máximo uma vez. As duas passagens de `cell` depois da abertura são as
duas passagens de canto dentro da janela, e elas dizem qual canto `cell` é: com passagens para o
Leste e para o Sul, `cell` é o canto de cima à esquerda, e a janela começa nela. Só uma janela
pode ter ficado aberta, e ela já está fechada na segunda conferência. Repetir a conferência é
escolha do projeto: o laço não depende desse argumento para estar certo.

## Experimente

O código monta a grade 3x3 da figura, com todas as paredes internas abertas menos a que separa
`0,0` de `1,0` (a parede `kept`, "mantida"), e chama o `braid`. Na raiz do projeto:

```bash
.venv/bin/python - <<'EOF'
import random

from mazegen.entities.maze import Maze
from mazegen.services.braider import Braider
from mazegen.value_objects.cell import Cell
from mazegen.value_objects.direction import Direction
from mazegen.value_objects.pattern42 import Pattern42

maze = Maze(3, 3, Pattern42.for_size(3, 3))
for cell in maze.cells():
    for side in (Direction.EAST, Direction.SOUTH):
        kept = (cell, side) == (Cell(0, 0), Direction.EAST)
        if side in maze.closed_sides(cell) and not kept:
            maze.open_wall(cell, side)
print(maze.dead_ends(), maze.loop_count())
Braider().braid(maze, random.Random(0))
print([len(maze.passages(cell)) for cell in maze.cells()])
print(maze.dead_ends(), maze.loop_count(), maze.find_open_3x3(Cell(0, 0)))
print(maze.is_open(Cell(0, 0), Direction.EAST), maze.is_open(Cell(1, 1), Direction.NORTH))
EOF
```

```text
[Cell(x=0, y=0)] 3
[2, 2, 2, 3, 3, 3, 2, 3, 2]
[] 3 None
True False
```

- Antes: um beco real, `0,0`, e 3 ciclos (11 passagens − 9 células + 1).
- Depois, as passagens de cada célula, linha por linha: ninguém tem menos de 2. O centro `1,1`
  (o quinto número) tem 3, e a célula `1,0` acima dele (o segundo) tem 2.
- Nenhum beco real, os mesmos 3 ciclos e nenhuma janela aberta.
- A parede do beco ficou aberta (`True`); a que fechou foi a do Norte do centro (`False`).
- O passo (b) não abriu nada: o labirinto já tinha 3 ciclos. Por isso a semente não muda o
  resultado.
