---
sidebar_position: 2
title: "Passo (a): abrir os becos"
---

# Passo (a): abrir os becos

O labirinto perfeito costuma ter dezenas de becos sem saída, e o tabuleiro deste projeto não pode
ter nenhum beco real. O primeiro passo do `Braider` os elimina: para cada um, derruba mais uma
parede, e a célula passa a ter duas passagens. O método que faz isso é o `_remove_dead_ends`
("remover becos").

## O código

```python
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
```

O sublinhado no começo do nome (`_remove_dead_ends`) é a convenção do Python para "método interno":
só a própria classe o chama. Os parâmetros são o labirinto, alterado no lugar, e o `rng`, o
sorteador único do gerador ([parte 6](../06-carver/05-a-seed.md)). A docstring resume a regra do
3x3, que tem página própria ([página 4](./04-a-regra-do-3x3.md)); as outras linhas estão
explicadas abaixo.

## A ordem dos becos é sorteada

```python
        dead_ends = maze.dead_ends()
        rng.shuffle(dead_ends)
```

`maze.dead_ends()` devolve a lista dos becos reais na ordem da grade: linha a linha, de cima para
baixo. A ordem decide quem escolhe primeiro. Quando dois becos são vizinhos, o primeiro tratado
sorteia uma das suas paredes e pode derrubar justamente a que o separa do segundo, que então já
não precisa de nada. Com a lista sempre de cima para baixo, o beco de cima escolheria sempre
primeiro, em todo tabuleiro, e o de baixo ficaria sempre com o que sobrasse. Embaralhar a lista
sorteia também essa ordem; é escolha do projeto. `rng.shuffle` embaralha a lista com o mesmo
sorteador do `Carver`, então a semente continua fixando o resultado.

O embaralhamento só sai igual com a mesma semente porque a lista de entrada vem sempre na mesma
ordem: `dead_ends()` devolve uma `list` montada linha a linha, nunca um `set`, que não tem ordem
garantida.

## O `continue`: becos que já se resolveram

```python
        for cell in dead_ends:
            if len(maze.passages(cell)) != 1:
                # An earlier opening already linked this cell.
                continue
```

A lista de becos é calculada **uma vez, antes** de derrubar qualquer parede. Se dois becos são
vizinhos e a parede derrubada para o primeiro é justamente a que separa os dois, o segundo também
ganha uma passagem e deixa de ser beco. Quando o laço chega a ele, `len(maze.passages(cell))`
(o número de lados abertos) já é 2, diferente de 1, e o `continue` pula para o próximo da lista.

![Grade 4 por 3 em três quadros: perfeita com 2 becos vizinhos; depois do passo (a), uma única parede verde resolveu os dois; depois do passo (b), mais uma parede verde](/img/braider/passos-4x3.svg)

Linhas escuras são paredes; a verde é a parede derrubada naquele passo; laranja marca os becos
reais. No primeiro quadro (semente 95), os dois becos laranja estão um em cima do outro. No
segundo, a parede verde entre eles foi derrubada para o primeiro, e o segundo já não precisa de
nada. Sem o teste, o `Braider` derrubaria uma segunda parede numa célula que já não era beco. O
terceiro quadro é o passo seguinte, explicado na [página 3](./03-criar-ciclos.md).

## Qual parede derrubar

```python
            maze.open_wall(cell, rng.choice(maze.closed_sides(cell)))
```

- `closed_sides` lista só os lados fechados que dão para uma célula livre: nunca a borda, nunca o
  "42". Num beco real, a lista tem pelo menos um lado; é a definição de beco real
  ([página 1](./01-becos-sem-saida.md)).
- `rng.choice` sorteia um item da lista, para o beco não abrir sempre para o mesmo lado.
- `open_wall` derruba a parede nas duas células ([parte 5](../05-maze/05-abrir-e-fechar.md)).

A parede derrubada fica aberta, sempre. Se ela completou um bloco 3x3 todo aberto, que o
enunciado proíbe, as linhas seguintes fecham **outra** parede do bloco:

```python
            corner = maze.find_open_3x3(cell)
            while corner is not None:
                centre = Cell(corner.x + 1, corner.y + 1)
                maze.close_wall(centre, Direction.NORTH)
                corner = maze.find_open_3x3(cell)
```

Qual parede é essa, e por que fechá-la não cria beco nenhum, está na
[página 4](./04-a-regra-do-3x3.md).

## Uma passada basta

Derrubar uma parede só **aumenta** o número de passagens das duas células que a dividem. O
fechamento da regra do 3x3 tira uma passagem de duas células, mas as duas continuam com pelo menos
2 ([página 4](./04-a-regra-do-3x3.md)). Nenhuma célula vira beco no caminho. Por isso não é
preciso recalcular a lista nem repetir o passo: todo beco da lista foi tratado, nenhum beco novo
surgiu, e no fim do passo (a) não sobra **nenhum** beco real.

## O resultado

Num labirinto 20x15 com a semente 42, o labirinto perfeito tem 32 becos reais, e o passo (a)
derruba 32 paredes. Aqui nenhum par de becos era vizinho, então nenhuma parede resolveu dois de
uma vez, como no 4x3 acima: cada beco precisou da sua. À esquerda, o labirinto perfeito com os
becos reais em laranja; à direita, o tabuleiro, com as paredes derrubadas marcadas em verde. Nos
dois, cinza é o "42" e amarelo são os dois becos cercados, dentro do "42", que continuam lá:

![Labirinto 20 por 15 antes e depois do braiding, com 32 becos reais em laranja e as 32 paredes abertas em verde](/img/braider/antes-depois.svg)

Antes da primeira abertura, o labirinto é uma árvore: liga todas as células livres. Por isso
qualquer parede derrubada liga duas células que **já** estavam ligadas por outro caminho e
acrescenta exatamente **um ciclo** ([página 3](./03-criar-ciclos.md)). Depois dela, o labirinto
deixa de ser árvore, mas continua ligando todas as células, e o mesmo vale para a abertura
seguinte, e para a outra: cada parede derrubada acrescenta um ciclo. As 32 aberturas dão 32
ciclos, muito mais que os 2 exigidos. Em grades desse tamanho, o passo (a) sozinho já cumpre a
regra dos ciclos.
