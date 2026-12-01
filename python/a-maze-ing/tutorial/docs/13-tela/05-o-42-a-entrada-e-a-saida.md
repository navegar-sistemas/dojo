---
sidebar_position: 5
title: O "42", a entrada e a saída
---

# O "42", a entrada e a saída

Com as paredes desenhadas ([página anterior](./04-paredes-e-cantos.md)), o labirinto já aparece,
mas três coisas ainda não se distinguem do resto: o "42" no meio, a entrada e a saída. As três
são **lugares**, e não linhas, então ganham cor no **fundo** dos caracteres, na tabela `backs`.
Pintar esses fundos é a segunda e a terceira camadas do desenho
([página 3](./03-a-grade-de-caracteres.md#as-camadas-do-desenho)): o "42" e, depois, a entrada e a
saída.

## O "42" na cor escolhida

`maze.pattern` é o conjunto das células que desenham o "42": o número 42 que o enunciado manda
desenhar no meio do labirinto com células de quatro paredes fechadas
([parte 1](../01-o-problema/08-o-padrao-42.md)). Ele é um `frozenset`, um conjunto que não pode
ser alterado, de tuplas `(x, y)`, copiado do `pattern` do `MazeGenerator`
([parte 12](../12-geracao-e-saida/01-o-retrato-generated-maze.md)).

O método `_fill_pattern` pinta o fundo dessas células. A cor vem do `ViewState`: o `render` passa
`state.pattern_colour`, a cor atual do rodízio do "42" ([página 2](./02-os-metodos-do-view-state.md)),
que começa no cinza e muda a cada vez que o usuário escolhe a opção `4` do menu.

```python
        self._fill_pattern(maze.pattern, backs, state.pattern_colour)
```

```python
    def _fill_pattern(self, pattern: frozenset[tuple[int, int]],
                      backs: list[list[Rgb]], colour: Rgb) -> None:
```

O parâmetro `colour` recebe essa cor, uma tupla RGB, e o método nunca escolhe uma cor sozinho.
Assim, o `RenderService` não precisa saber quantas cores o rodízio tem, nem em qual delas o
usuário está: quem guarda isso é o `ViewState`.

```python
        for x, y in pattern:
            left = STEP * x
            for column in range(left + 1, left + STEP):
                backs[2 * y + 1][column] = colour
```

Para cada célula `x,y` do "42", os três caracteres do interior (linha `2y + 1`, colunas
`4x + 1` a `4x + 3`) ficam com o fundo na cor `colour`.

Pintar só o interior deixaria o "42" como uma fileira de blocos coloridos separados por faixas
brancas: as paredes entre duas células do "42" também são caracteres, e o fundo delas continuaria
branco. Para os algarismos aparecerem **inteiros**, o método também pinta o fundo das paredes
entre duas células do "42". É escolha do projeto: as paredes continuam desenhadas, em linha, por
cima da cor do "42".

```python
            if (x + 1, y) in pattern:
                backs[2 * y + 1][left + STEP] = colour
            if (x, y + 1) in pattern:
                for column in range(left + 1, left + STEP):
                    backs[2 * y + 2][column] = colour
```

- Se a vizinha da direita, `x + 1, y`, também é do "42", a parede entre as duas (coluna `4x + 4`,
  a parede Leste) ganha o mesmo fundo.
- Se a vizinha de baixo, `x, y + 1`, também é, os três caracteres da parede entre as duas (linha
  `2y + 2`) também ganham.

Os cantos continuam com fundo branco. Um canto só ficaria todo dentro do "42" se as quatro
células em volta dele fossem do "42", e os traços dos algarismos têm uma célula de largura: o
"42" não tem nenhum bloco de 2x2 células.

Cada célula só olha para a direita e para baixo. A parede entre `x,y` e a vizinha da esquerda é
a parede Leste da vizinha, pintada quando o laço passa por ela; o mesmo vale para a de cima.
Perguntar `(x + 1, y) in pattern` num conjunto é rápido mesmo com muitas células, porque o
Python não compara item por item, como faria numa lista.

O labirinto 9x7 do modo Pac-Man gerado com a semente 4, entrada `0,0` e saída `8,6`, como o
terminal o mostra no começo, com o "42" cinza:

![Labirinto 9 por 7 desenhado no terminal: à esquerda como o terminal mostra, à direita com as paredes cinza entre células do 42 marcadas em laranja](/img/tela/quarenta-e-dois-9x7.svg)

À esquerda, o desenho como ele sai. À direita, o mesmo desenho com os caracteres de parede que
ganharam o fundo do "42" marcados em laranja: sem eles, cada algarismo seria uma fileira de
blocos soltos.

Por que aqui a pergunta usa a tupla `(x, y)`, se na
[parte 11](../11-configuracao/04-o-42-e-o-arquivo-completo.md) `(x, y) in pattern` dava sempre
`False`? Porque são conjuntos diferentes. Lá, `pattern` era o `Pattern42` do `mazegen`, que guarda
objetos `Cell` e só reconhece um `Cell`. Aqui, o `pattern` é o do `GeneratedMaze`, um `frozenset`
de tuplas `(x, y)`. Num conjunto de tuplas, a pergunta certa é com uma tupla.

## A entrada e a saída

```python
        for (x, y), colour in ((maze.entry, Ansi.MAGENTA),
                               (maze.exit, Ansi.RED)):
            for column in range(STEP * x + 1, STEP * x + STEP):
                backs[2 * y + 1][column] = colour
```

Este trecho fica no próprio `render`, logo depois do `_fill_pattern`. O laço de fora percorre dois
pares: a entrada com o magenta e a saída com o vermelho. `maze.entry` e `maze.exit` são tuplas
`(x, y)`, então cada par é `((x, y), cor)`, e o `(x, y), colour` do `for` **desempacota** o par:
separa a tupla da cor e a tupla nos seus dois números.

O laço de dentro pinta os três caracteres do interior da célula, como o do "42". Escrever o laço
uma vez para as duas células evita repetir as mesmas três linhas, uma para a entrada e outra
para a saída.

O enunciado pede que o desenho mostre "claramente as paredes, a entrada, a saída e o caminho da
solução". Entrada e saída ficam no **fundo**, e o caminho, na [próxima
página](./06-o-caminho-em-ciano.md), fica no **texto**: o caminho começa e termina dentro das
duas, com a linha ciano passando por cima do bloco magenta e do vermelho, sem esconder nenhum dos
dois. Com o caminho escondido ou visível, a entrada e a saída aparecem sempre.

## Fundos que nunca se cruzam

As duas camadas escrevem por cima da base branca, e nenhuma escreve onde a outra já escreveu: a
cor do "42", o magenta da entrada e o vermelho da saída nunca disputam o mesmo caractere.

- **O "42" e a entrada ou a saída.** A leitura do arquivo de configuração recusa uma `ENTRY` ou
  uma `EXIT` em cima de uma célula do "42", com uma mensagem de erro
  ([parte 11](../11-configuracao/04-o-42-e-o-arquivo-completo.md)). O fundo pintado nas paredes
  do "42" fica entre duas células do "42", nunca dentro de outra célula.
- **A entrada e a saída.** A mesma leitura recusa as duas na mesma célula
  ([parte 11](../11-configuracao/04-o-42-e-o-arquivo-completo.md)).

Por isso o desenho não precisa de nenhum `if` para decidir qual cor de fundo vale num caractere.

## Com outras cores

Trocar a cor das paredes (opção `3` do menu) muda só o **texto** das paredes e dos cantos; os
fundos não mudam. O mesmo labirinto 9x7, com o caminho visível, nas quatro cores da `PALETTE`:

![O mesmo labirinto 9 por 7 com o caminho visível e paredes grafite, laranja, verdes e azuis](/img/tela/paleta-9x7.svg)

A entrada, a saída, o caminho e o "42" continuam visíveis nas quatro, pelo critério com que a
[paleta](./01-o-estado-da-tela.md#a-paleta) foi escolhida.

Trocar a cor do "42" (opção `4`) muda só o **fundo** das células do "42" e das paredes entre
elas; as paredes, a entrada e a saída não mudam. O mesmo labirinto, com o caminho escondido,
nas quatro cores da `PATTERN_PALETTE`:

![O mesmo labirinto 9 por 7 com o 42 em cinza, âmbar, roxo e verde-azulado](/img/tela/paleta-42-9x7.svg)

Cada painel é o desenho do `render` com o `pattern_index` da legenda: `0` no começo, e um a mais a
cada opção `4`. Depois do `3`, a próxima opção `4` volta ao cinza.
