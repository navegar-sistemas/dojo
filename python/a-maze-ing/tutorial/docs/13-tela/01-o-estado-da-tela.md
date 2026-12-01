---
sidebar_position: 1
title: O estado da tela
---

# O estado da tela

O menu do programa tem três opções que mudam o **desenho** sem mudar o labirinto: a `2` mostra
ou esconde o caminho mais curto, a `3` troca a cor das paredes e a `4` troca a cor do "42", o
número desenhado no meio do labirinto com células fechadas
([parte 1](../01-o-problema/08-o-padrao-42.md)). O programa precisa lembrar essas três escolhas
de um desenho para o seguinte, inclusive depois que o usuário pede um labirinto novo. A classe
`ViewState` ("estado da visualização") guarda as três.

A troca de cor das paredes é uma das interações que o enunciado exige. A do "42" ele lista como
opcional, "definir cores específicas para exibir o padrão "42"", e este projeto a oferece.

## Quem usa o `ViewState`

- O `Menu` ([parte 14](../14-menu-e-main/01-o-laco-do-menu.md)), a classe que mostra as opções e
  lê o que o usuário digita, **muda** o estado: na opção `2` ele liga ou desliga o caminho, na
  opção `3` passa as paredes para a próxima cor, na opção `4` passa o "42" para a próxima cor.
- O `RenderService`, a classe que transforma o labirinto em linhas coloridas de texto
  ([A grade de caracteres](./03-a-grade-de-caracteres.md)), só **lê** o estado, para decidir as
  cores.

## Por que não guardar junto com o labirinto

O labirinto pronto fica num `GeneratedMaze`: o **retrato** de uma geração, com as paredes, a
entrada, a saída, o caminho e as células do "42", que nunca muda depois de criado
([parte 12](../12-geracao-e-saida/01-o-retrato-generated-maze.md)). A opção `1` do menu gera
outro labirinto e cria um retrato **novo**. Se o estado da tela morasse no retrato, ele voltaria
ao início a cada labirinto novo.

As opções do arquivo de configuração ficam num `MazeConfig`
([parte 11](../11-configuracao/01-o-value-object-maze-config.md)), que também nunca muda durante
a execução.

O estado da tela precisa do contrário dos dois: **mudar** durante a sessão e **sobreviver** aos
labirintos novos. Quem mostrou o caminho, trocou a cor das paredes para verde e a do "42" para
roxo, e depois pediu um labirinto novo, continua vendo o caminho, em paredes verdes, com o "42"
roxo. Por isso ele mora num objeto próprio, criado
uma vez no começo do programa.

## Uma entidade

O projeto separa as classes por papel ([parte 2](../02-arquitetura/05-papeis-das-classes.md)).
Dois papéis importam aqui:

- um **value object** é um valor que nunca muda depois de criado, como uma coordenada;
- uma **entidade** é um objeto cujo estado muda com o tempo, mas que protege as próprias
  regras: os métodos dele nunca o deixam num estado inválido.

O `ViewState` muda (o caminho liga e desliga, as cores giram), então é uma entidade. As regras
que ele protege são pequenas, mas existem:

- `colour_index`, a posição da cor das paredes na lista de cores das paredes, fica sempre entre
  0 e 3;
- `pattern_index`, a posição da cor do "42" na lista de cores do "42", também fica entre 0 e 3;
- `show_path` ("mostrar o caminho") só vale `True` ou `False`.

Os métodos `toggle_path()`, `next_colour()` e `next_pattern_colour()`
([próxima página](./02-os-metodos-do-view-state.md)) só levam o estado de um valor válido para
outro. Nada no Python, porém, impede um código de fora
de escrever `state.colour_index = 7`: o atributo é público, sem `_` na frente. A proteção é uma
convenção do projeto: o `Menu` só muda o estado pelos métodos, e o `RenderService` só lê. Com
`colour_index = 7`, a paleta, que tem quatro cores (índices 0 a 3), não teria a cor pedida, e o
Python levantaria (lançaria) a exceção `IndexError` na hora de desenhar.

O arquivo fica em `amazeing/domain/entities/`. O projeto tem dois pacotes
([parte 2](../02-arquitetura/02-dois-pacotes.md)): o `mazegen`, o gerador reutilizável que outro
projeto pode instalar, e o `amazeing`, a aplicação (configuração, arquivo de saída, tela e
menu). Caminho visível e cores são assuntos da tela, então o `ViewState` fica no
`amazeing`; o `mazegen` nem sabe que existe uma tela. A pasta `domain` reúne as classes da
aplicação que não abrem arquivos nem imprimem nada.

## A paleta

```python
from amazeing.utils.ansi import Ansi, Rgb

PALETTE = (Ansi.CHARCOAL, Ansi.ORANGE, Ansi.GREEN, Ansi.BLUE)
PATTERN_PALETTE = (Ansi.GREY, Ansi.AMBER, Ansi.PURPLE, Ansi.TEAL)
```

`PALETTE` ("paleta") é a lista das cores que as paredes podem ter, na ordem do rodízio. Cada cor
é uma tupla de três números, a quantidade de vermelho, de verde e de azul (uma **cor RGB**, de 0
a 255 cada), e entra no desenho como a cor do traço das paredes. A classe `Ansi`
([parte 10](../10-utilitarios/08-cores-ansi.md)) dá nome a essas tuplas, e `Rgb` é o apelido do
tipo delas, usado na anotação da [próxima página](./02-os-metodos-do-view-state.md):

| Nome | RGB | Cor |
|---|---|---|
| `Ansi.CHARCOAL` | `31, 41, 55` | grafite |
| `Ansi.ORANGE` | `194, 65, 12` | laranja |
| `Ansi.GREEN` | `21, 128, 61` | verde |
| `Ansi.BLUE` | `29, 78, 216` | azul |

A paleta é uma **tupla** (entre parênteses), e não uma lista (entre colchetes), porque uma tupla
não pode ser alterada depois de criada, e a paleta nunca muda.

As quatro cores são escolha do projeto ([parte
1](../01-o-problema/09-o-desenho-e-o-menu.md#as-cores)). Elas são escuras o bastante para aparecer
sobre o fundo branco do desenho e diferentes das cores fixas (magenta na entrada, vermelho na
saída, ciano no caminho) e das do "42". Assim, qualquer que seja a cor das paredes, as marcações
continuam visíveis.

`PATTERN_PALETTE` ("paleta do padrão") é a lista das cores que o **fundo** do "42" pode ter, na
ordem do rodízio da opção `4`:

| Nome | RGB | Cor |
|---|---|---|
| `Ansi.GREY` | `156, 163, 175` | cinza |
| `Ansi.AMBER` | `217, 119, 6` | âmbar |
| `Ansi.PURPLE` | `126, 34, 206` | roxo |
| `Ansi.TEAL` | `13, 148, 136` | verde-azulado |

Também são escolha do projeto. O "42" é um bloco de **fundo** colorido, com as paredes
desenhadas por cima, então as quatro cores são diferentes das outras cores de fundo do desenho:
o branco, o magenta da entrada e o vermelho da saída. O cinza é a primeira, a cor com que o
desenho começa: o "42" aparece discreto, e quem quiser destacá-lo troca a cor.

Os métodos que mudam e leem o estado, e o arquivo completo, estão na
[próxima página](./02-os-metodos-do-view-state.md).
