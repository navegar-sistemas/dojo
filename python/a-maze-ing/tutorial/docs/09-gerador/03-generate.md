---
sidebar_position: 4
title: generate()
---

# generate()

Com os parâmetros conferidos pelo construtor, falta gerar o labirinto. O método `generate()`
aciona as três peças das partes anteriores na ordem certa: cava o labirinto perfeito com o
`Carver`, trança com o `Braider` (só no modo Pac-Man) e acha o caminho mais curto com o `Solver`.
Cada chamada constrói um labirinto **novo** e preenche os atributos `grid` e `solution`.

![Três quadros do mesmo labirinto 20 por 15: perfeito depois do Carver, Pac-Man depois do Braider e o caminho do Solver](/img/gerador/etapas.svg)

Nos três quadros, magenta é a entrada, vermelho é a saída e cinza é o "42". No segundo, as
paredes em verde são as que o `Braider` abriu; no terceiro, a faixa ciano é o caminho mais curto.

## Cavar e trançar

```mermaid
flowchart TD
    start["generate()"] --> new["Maze novo, todas as paredes fechadas"]
    new --> carve["Carver().carve(maze, entrada, rng)"]
    carve --> perfect{"perfect?"}
    perfect -- "sim" --> solve
    perfect -- "não" --> braid["Braider().braid(maze, rng)"]
    braid --> solve["Solver().shortest_path(...)<br/>solution e grid"]
```

```python
        maze = Maze(self._width, self._height, self._pattern42)
        Carver().carve(maze, self._entry, self._rng)
        if not self._perfect:
            Braider().braid(maze, self._rng)
```

- Cada chamada cria um `Maze` **novo**, com todas as paredes fechadas
  ([parte 5](../05-maze/09-o-construtor.md)): o labirinto anterior não é remendado, é
  substituído.
- `Carver().carve(...)` cria um `Carver` e já chama o método. Como os services não guardam nada,
  criar um novo a cada vez não custa nada e não muda o resultado.
- No modo perfeito, a árvore cavada pelo `Carver` já é o resultado.
- No modo Pac-Man, o `Braider` trança a mesma grade, com o mesmo sorteador.

O gerador não confere o tabuleiro depois de trançar. O `Braider` garante, em toda grade que o
construtor aceita, nenhum beco real, pelo menos 2 ciclos e nenhum bloco 3x3 aberto
([parte 8](../08-braider/05-o-codigo-do-braider.md#o-braider-nunca-falha)), e o construtor já
recusou as grades em que 2 ciclos não cabem ([página 3](./02-validar-os-parametros.md)). Por isso
`generate()` não levanta exceção nenhuma: tudo o que pode dar errado é recusado antes, no
construtor.

O resto do método, o caminho mais curto e a grade entregue, está na
[próxima página](./04-o-arquivo-do-gerador.md).

## O mesmo sorteador em tudo

O `_rng` criado no construtor é o mesmo no `Carver`, no `Braider` e em todas as chamadas a
`generate()`. Ele nunca é recriado. Isso tem três consequências:

- com semente, a sequência inteira se repete: a primeira chamada dá sempre o mesmo labirinto, a
  segunda sempre o mesmo segundo labirinto, e assim por diante;
- é isso que faz a opção "1. Re-generate" do menu, que gera outro labirinto
  ([parte 14](../14-menu-e-main/01-o-laco-do-menu.md)), repetir a mesma sequência de labirintos em
  duas execuções com a mesma `SEED`;
- se o gerador recriasse `random.Random(seed)` a cada chamada, a sequência recomeçaria do zero, e
  o "Re-generate" devolveria sempre o mesmo labirinto.
