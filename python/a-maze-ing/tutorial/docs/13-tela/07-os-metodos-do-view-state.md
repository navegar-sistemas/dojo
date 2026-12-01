---
sidebar_position: 2
title: Os métodos do ViewState
---

# Os métodos do `ViewState`

O `ViewState` ([página anterior](./01-o-estado-da-tela.md)) guarda três escolhas do usuário: se
o caminho aparece, qual cor as paredes têm e qual cor o "42" tem. O menu precisa mudar cada uma
com uma tecla, e o desenho precisa ler as cores atuais. A classe tem, para isso, o estado
inicial, três métodos que mudam o estado e duas propriedades que dão as cores.

## O estado inicial

```python
    def __init__(self) -> None:
        """Start with the path hidden, charcoal walls and a grey "42"."""
        self.show_path = False
        self.colour_index = 0
        self.pattern_index = 0
```

O `__init__` roda quando o objeto é criado, com `ViewState()`. O `-> None` é a anotação de tipo
do retorno: o método não devolve nada.

O enunciado não diz como a tela começa. O projeto escolheu o caminho escondido (`False`), as
paredes grafite (índice `0`, o primeiro da `PALETTE`) e o "42" cinza (índice `0`, o primeiro da
`PATTERN_PALETTE`): o primeiro desenho mostra o labirinto limpo, e o usuário pede o caminho e
troca as cores se quiser.

## Alternar o caminho

```python
    def toggle_path(self) -> None:
        """Show the path when hidden and hide it when shown."""
        self.show_path = not self.show_path
```

*Toggle* é "alternar". O `not` inverte o valor: `not False` é `True`, `not True` é `False`. A
opção `2` do menu é "Show / Hide" ("mostrar / esconder"): uma tecla só, que inverte. Por isso
não há um `show()` e um `hide()` separados; o menu nunca precisa de um dos dois sozinho.

## O rodízio das cores

```python
    def next_colour(self) -> None:
        """Move to the next wall colour, back to charcoal after blue."""
        self.colour_index = (self.colour_index + 1) % len(PALETTE)
```

O `%` dá o **resto da divisão**. Com 4 cores, `len(PALETTE)` é 4:

| Índice antes | `+ 1` | `% 4` | Cor depois |
|---|---|---|---|
| 0 | 1 | 1 | laranja |
| 1 | 2 | 2 | verde |
| 2 | 3 | 3 | azul |
| 3 | 4 | 0 | grafite de novo |

O resto nunca chega a 4, então o índice nunca sai da paleta. Usar `len(PALETTE)` em vez de
escrever `4` mantém o rodízio certo se alguém acrescentar uma cor à tupla.

O rodízio do "42" é a mesma conta, com o outro índice e a outra paleta:

```python
    def next_pattern_colour(self) -> None:
        """Move to the next "42" colour, back to grey after teal."""
        self.pattern_index = (self.pattern_index + 1) % len(PATTERN_PALETTE)
```

`pattern_index` passa por `1` (âmbar), `2` (roxo), `3` (verde-azulado) e volta ao `0` (cinza).
Os dois índices são separados: trocar a cor das paredes não mexe na do "42", e o contrário
também vale.

## As cores atuais

```python
    @property
    def wall_colour(self) -> Rgb:
        """Colour of the walls.

        Returns:
            The current colour of PALETTE.
        """
        return PALETTE[self.colour_index]
```

O `@property` faz o método ser lido como se fosse um atributo, **sem parênteses**: quem desenha
escreve `state.wall_colour`, e não `state.wall_colour()`. O `RenderService` precisa da cor em si,
a tupla RGB, não da posição dela na paleta; a propriedade faz a tradução, e ninguém fora do
`ViewState` precisa saber que a paleta existe. A anotação `-> Rgb` diz que o valor devolvido é
uma tupla de três inteiros ([parte 10](../10-utilitarios/04-cores-ansi.md#o-tipo-rgb)).

A cor do "42" sai do mesmo jeito, da outra paleta:

```python
    @property
    def pattern_colour(self) -> Rgb:
        """Background colour of the "42".

        Returns:
            The current colour of PATTERN_PALETTE.
        """
        return PATTERN_PALETTE[self.pattern_index]
```

O `RenderService` lê `state.pattern_colour` e pinta com ela o fundo do "42"
([página 5](./04-o-42-a-entrada-e-a-saida.md)).

As três partes do estado, e o que muda cada uma:

```mermaid
stateDiagram-v2
    state "caminho" as caminho {
        state "oculto" as oculto
        state "visível" as visivel
        [*] --> oculto
        oculto --> visivel: toggle_path()
        visivel --> oculto: toggle_path()
    }
    state "cor das paredes" as cor {
        state "grafite (0)" as grafite
        state "laranja (1)" as laranja
        state "verde (2)" as verde
        state "azul (3)" as azul
        [*] --> grafite
        grafite --> laranja: next_colour()
        laranja --> verde: next_colour()
        verde --> azul: next_colour()
        azul --> grafite: next_colour()
    }
    state "cor do 42" as padrao {
        state "cinza (0)" as cinza
        state "âmbar (1)" as ambar
        state "roxo (2)" as roxo
        state "verde-azulado (3)" as verdeazulado
        [*] --> cinza
        cinza --> ambar: next_pattern_colour()
        ambar --> roxo: next_pattern_colour()
        roxo --> verdeazulado: next_pattern_colour()
        verdeazulado --> cinza: next_pattern_colour()
    }
```

As três partes são independentes: alternar o caminho não mexe em nenhuma cor, e trocar uma cor
não mexe no caminho nem na outra cor.

## O arquivo completo

```python title="amazeing/domain/entities/view_state.py"
"""State of the display that survives regenerations."""

from amazeing.utils.ansi import Ansi, Rgb

PALETTE = (Ansi.CHARCOAL, Ansi.ORANGE, Ansi.GREEN, Ansi.BLUE)
PATTERN_PALETTE = (Ansi.GREY, Ansi.AMBER, Ansi.PURPLE, Ansi.TEAL)


class ViewState:
    """Whether the shortest path shows and which colours are in use.

    Attributes:
        show_path: True when the shortest path is drawn.
        colour_index: Position of the wall colour in PALETTE.
        pattern_index: Position of the "42" colour in PATTERN_PALETTE.
    """

    def __init__(self) -> None:
        """Start with the path hidden, charcoal walls and a grey "42"."""
        self.show_path = False
        self.colour_index = 0
        self.pattern_index = 0

    def toggle_path(self) -> None:
        """Show the path when hidden and hide it when shown."""
        self.show_path = not self.show_path

    def next_colour(self) -> None:
        """Move to the next wall colour, back to charcoal after blue."""
        self.colour_index = (self.colour_index + 1) % len(PALETTE)

    def next_pattern_colour(self) -> None:
        """Move to the next "42" colour, back to grey after teal."""
        self.pattern_index = (self.pattern_index + 1) % len(PATTERN_PALETTE)

    @property
    def wall_colour(self) -> Rgb:
        """Colour of the walls.

        Returns:
            The current colour of PALETTE.
        """
        return PALETTE[self.colour_index]

    @property
    def pattern_colour(self) -> Rgb:
        """Background colour of the "42".

        Returns:
            The current colour of PATTERN_PALETTE.
        """
        return PATTERN_PALETTE[self.pattern_index]
```

## Experimente

Na raiz do projeto:

```bash
.venv/bin/python -c '
from amazeing.domain.entities.view_state import ViewState
state = ViewState()
print(state.show_path, state.colour_index, state.wall_colour)
print(state.pattern_index, state.pattern_colour)
state.toggle_path()
for _ in range(5):
    state.next_colour()
    print(state.colour_index, state.wall_colour)
state.next_pattern_colour()
print(state.pattern_index, state.pattern_colour, state.colour_index)
print(state.show_path)
'
```

```text
False 0 (31, 41, 55)
0 (156, 163, 175)
1 (194, 65, 12)
2 (21, 128, 61)
3 (29, 78, 216)
0 (31, 41, 55)
1 (194, 65, 12)
1 (217, 119, 6) 1
True
```

As duas primeiras linhas são o estado inicial: caminho oculto, paredes grafite e "42" cinza.
Depois de cinco trocas de cor das paredes, o índice deu a volta (`3` → `0`) e parou no `1`, o
laranja. Uma troca de cor do "42" levou o `pattern_index` ao `1`, o âmbar, e o `colour_index`
continuou `1`. O caminho, alternado uma vez, ficou `True`.
