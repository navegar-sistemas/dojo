---
sidebar_position: 5
title: A cor do "42"
---

# A cor do "42"

O "42" no meio do labirinto é desenhado por 18 células totalmente fechadas, pintadas com um fundo
próprio. Entre as interações que o menu precisa oferecer, o enunciado lista uma opcional:
"definir cores específicas para exibir o padrão "42"". Este projeto a faz desde a parte
obrigatória, e por escolha a apresenta como o quarto bônus: ela vai além do mínimo exigido, tem
uma opção própria no menu e mantém o seu estado durante a sessão.

## O que faz

A opção `4` do menu troca o fundo do "42" pela próxima cor de uma sequência de quatro, e depois da
última volta à primeira:

| `pattern_index` | Cor | Nome no código | RGB |
|---|---|---|---|
| 0 | cinza (a inicial) | `Ansi.GREY` | 156, 163, 175 |
| 1 | âmbar | `Ansi.AMBER` | 217, 119, 6 |
| 2 | roxo | `Ansi.PURPLE` | 126, 34, 206 |
| 3 | verde-azulado | `Ansi.TEAL` | 13, 148, 136 |

O mesmo labirinto com as quatro cores, desenhado pelo `RenderService` real:

![O mesmo labirinto 20 por 15 desenhado quatro vezes, com o 42 em cinza, âmbar, roxo e verde-azulado](/img/bonus/cores-do-42.svg)

A cor escolhida **fica** quando o labirinto é regenerado pela opção `1`, como a cor das paredes e
a visibilidade do caminho: ela pertence à sessão, e não ao labirinto. Com `ANIMATION=True`, os
quadros da animação também usam a cor escolhida ([página 4](./04-a-animacao.md)).

## Onde está o código

Nenhuma linha nova: o bônus foi construído nas partes 10, 13 e 14.

- **As cores**: as quatro constantes RGB ficam na classe `Ansi`
  ([parte 10](../10-utilitarios/04-cores-ansi.md)).
- **O estado**: o `ViewState`, que guarda o que a tela mostra e sobrevive às regenerações
  ([parte 13](../13-tela/01-o-estado-da-tela.md)), tem a sequência e a posição atual nela:

  ```python
  PATTERN_PALETTE = (Ansi.GREY, Ansi.AMBER, Ansi.PURPLE, Ansi.TEAL)
  ```

  ```python
      def next_pattern_colour(self) -> None:
          """Move to the next "42" colour, back to grey after teal."""
          self.pattern_index = (self.pattern_index + 1) % len(PATTERN_PALETTE)
  ```

  O `% len(PATTERN_PALETTE)` (o resto da divisão por 4) faz o índice voltar a 0 depois do 3. A
  propriedade `pattern_colour` devolve a cor da posição atual
  ([parte 13](../13-tela/07-os-metodos-do-view-state.md)).
- **O desenho**: o `RenderService` pinta o fundo do "42" com a cor do estado
  ([parte 13](../13-tela/04-o-42-a-entrada-e-a-saida.md)):

  ```python
          self._fill_pattern(maze.pattern, backs, state.pattern_colour)
  ```

- **O menu**: a opção `4` chama o método do estado, e o próximo desenho sai com a cor nova
  ([parte 14](../14-menu-e-main/01-o-laco-do-menu.md)):

  ```python
              elif choice == "4":
                  self._state.next_pattern_colour()
  ```

A [página 6](./06-validar-os-bonus.md#a-cor-do-42) confere a sequência de cores numa sessão real,
desenho por desenho.
