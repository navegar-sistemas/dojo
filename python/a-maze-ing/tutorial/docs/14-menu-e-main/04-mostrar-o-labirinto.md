---
sidebar_position: 4
title: Mostrar o labirinto
---

# Mostrar o labirinto

A cada volta do laço do menu, o programa precisa pôr na tela o desenho do labirinto e, logo
abaixo, o menu, no lugar do desenho anterior. Quando o labirinto é pequeno demais para o "42",
precisa também avisar. O método `_show` faz essas coisas.

```python
    def _show(self, maze: GeneratedMaze) -> None:
        """Clear the terminal and print the "42" warning, drawing and menu.

        With piped input nobody echoes the Enter; the blank line ends the
        previous prompt line before the clearing. The warning comes after
        the clearing, so it stays on screen; the flush keeps stdout ahead
        of it.

        Args:
            maze: Maze to draw.
        """
        print()
        print(Ansi.CLEAR, end="", flush=True)
        if not maze.pattern:
            print(PATTERN_MISSING, file=sys.stderr)
        for line in self._renderer.render(maze, self._state):
            print(line)
        for line in MENU:
            print(line)
```

Na ordem: uma linha vazia; a sequência que limpa a tela; o aviso do "42", se for o caso; as
linhas do desenho; as linhas do menu. A docstring diz: "limpa o terminal e imprime o aviso do
"42", o desenho e o menu. Com a entrada vinda de um pipe, ninguém ecoa o Enter; a linha vazia
termina a linha do prompt anterior antes da limpeza. O aviso vem depois da limpeza, para ficar
na tela; o *flush* mantém a stdout à frente dele". As seções abaixo explicam cada uma dessas
frases.

## Uma tela por desenho

```python
        print(Ansi.CLEAR, end="", flush=True)
```

`Ansi.CLEAR` ([parte 10](../10-utilitarios/08-cores-ansi.md)) é a sequência que leva o cursor
para o canto de cima à esquerda, apaga a tela e apaga o histórico de rolagem. Cada desenho
começa no topo de uma tela vazia, e o terminal mostra sempre um labirinto só, o atual. Sem a
limpeza, cada desenho sairia abaixo do anterior: depois de algumas trocas de cor, a rolagem do
terminal guardaria uma pilha de labirintos quase iguais, e só o de baixo seria o atual. Limpar a
tela é escolha do projeto; o enunciado só pede que o labirinto apareça e que o menu funcione.

- `end=""` troca o fim que o `print` põe depois do texto, uma quebra de linha, por nada: a
  sequência não ocupa linha nenhuma.
- `flush=True` é explicado na seção do aviso, logo abaixo.

## O aviso do "42" ausente

O "42" ocupa um bloco de 7 por 5 células e precisa de corredor em volta, então só cabe num
labirinto de pelo menos 9 colunas e 7 linhas ([parte 1](../01-o-problema/08-o-padrao-42.md)).
Num labirinto menor, o gerador cria o labirinto sem ele, e o conjunto `pattern` (as células do
"42") fica vazio.

O enunciado diz: o "42" pode ser omitido quando o labirinto é pequeno demais, e nesse caso o
programa imprime uma mensagem de erro no console. Ele não manda parar: o labirinto continua
válido, e o programa segue.

`if not maze.pattern` usa a regra de verdade do Python para coleções: um conjunto vazio conta
como falso, e um com itens conta como verdadeiro. Então `not maze.pattern` é verdadeiro quando o
"42" não coube.

### A saída de erros

Um programa tem duas saídas de texto, e as duas aparecem no terminal:

- a **saída padrão** (*stdout*), onde o `print` escreve normalmente;
- a **saída de erros** (*stderr*), reservada para avisos e erros.

`print(texto, file=sys.stderr)` escreve na saída de erros. A diferença aparece quando a saída
padrão é redirecionada: `> arquivo` manda só a stdout para o arquivo, e o que vai para a stderr
continua aparecendo no terminal.

Um exemplo, com um arquivo de configuração `pequeno.txt` de um labirinto 5x5, pequeno demais
para o "42" (`WIDTH=5`, `HEIGHT=5`, `ENTRY=0,0`, `EXIT=4,4`, `OUTPUT_FILE=pequeno_maze.txt`,
`PERFECT=False`). Com o programa pronto (o exemplo roda na
[página 10](./10-o-programa-rodando.md)), o comando

```bash
printf '2\n5\n' | .venv/bin/python a_maze_ing.py pequeno.txt > /dev/null
```

responde `2` e depois `5` ao menu e manda a stdout para o `/dev/null`, um "arquivo" especial que
descarta tudo o que recebe. O desenho, o menu e a limpeza da tela somem, e sobra no terminal só a
stderr: o aviso, duas vezes, um para cada desenho (o inicial e o redesenho depois do `2`):

```text
Error: maze too small for the "42" pattern
Error: maze too small for the "42" pattern
```

As escolhas do projeto sobre esse aviso:

- vai para a stderr, como toda mensagem `Error:` do programa;
- sai **a cada desenho** daquele labirinto, não só no primeiro: a limpeza apaga a tela inteira, e
  um aviso impresso uma vez só sumiria no primeiro redesenho, numa troca de cor;
- não muda o código de saída: a opção `5` ainda termina com 0 ("terminou bem").

### Depois da limpeza, com `flush`

O aviso precisa sair **depois** da limpeza: antes dela, seria apagado junto com a tela. Só que a
limpeza vai para a stdout e o aviso para a stderr, e cada saída tem o seu **buffer**: uma área de
memória onde o Python junta o texto antes de entregá-lo, para escrever de uma vez. Ligada a um
terminal, a stdout só entrega o que juntou quando uma linha termina. O `CLEAR`, sem quebra de
linha, ficaria esperando no buffer; o aviso, que termina em quebra de linha, chegaria ao
terminal primeiro, e a limpeza, ao sair, o apagaria.

`flush=True` ("esvaziar") manda o `print` entregar na hora tudo o que está no buffer. A limpeza
chega ao terminal antes de o aviso ser impresso.

A ordem aparece com as duas saídas juntas num pipe (o exemplo também roda na
[página 10](./10-o-programa-rodando.md)):

```bash
printf '5\n' | .venv/bin/python a_maze_ing.py pequeno.txt 2>&1 | head -n 2 | cat -v
```

```text

^[[H^[[2J^[[3JError: maze too small for the "42" pattern
```

- `2>&1` manda a stderr para o mesmo lugar da stdout, o pipe;
- `head -n 2` deixa só as duas primeiras linhas, antes do desenho;
- `cat -v` mostra os caracteres invisíveis: `^[` é o ESC.

A primeira linha é a do `print()`, vazia. A segunda começa com as três sequências do `CLEAR` e
segue com o aviso, já depois delas.

## A linha vazia antes da limpeza

`print()` sem nada imprime só uma quebra de linha. Ela existe por causa do pipe.

Num terminal, o usuário digita `2` e Enter, e o terminal ecoa o Enter: o cursor vai para uma
linha nova. Com a entrada vinda de um pipe, nada é ecoado
([página anterior](./03-ler-a-escolha.md)), e o cursor continua parado depois de
`Choice? (1-5): `.

Na tela, a limpeza leva o cursor para o topo de qualquer jeito, e a linha vazia não aparece. Ela
conta no **texto** da saída, quando ele vai para um arquivo ou para outro programa: sem ela, o
`CLEAR` e a borda de cima do desenho seguinte ficariam na mesma linha do `Choice? (1-5): `, e um
programa que lê a saída linha a linha, como o `grep` e o `tail`, veria o prompt e a borda como
uma linha só. Com ela, a linha do prompt termina antes da limpeza. O primeiro desenho também
começa com ela, então todo desenho tem o mesmo formato.

## O desenho e o menu

As linhas do `RenderService` já terminam com a sequência que volta as cores ao normal
([parte 13](../13-tela/07-as-linhas-de-texto.md)), então o `print` de cada uma só acrescenta a
quebra de linha. O menu vem logo abaixo. A pergunta `Choice? (1-5): ` não é impressa aqui: quem
a mostra é o `input` do `_read_choice`, na volta ao laço do `run`.

Uma sessão num terminal, com um arquivo de configuração `nove.txt` de um labirinto 9x7
(`WIDTH=9`, `HEIGHT=7`, `ENTRY=0,0`, `EXIT=8,6`, `OUTPUT_FILE=nove_maze.txt`, `PERFECT=False`,
`SEED=4`): o usuário roda `.venv/bin/python a_maze_ing.py nove.txt`, responde `9`, uma escolha
inválida, e depois `2`. A limpeza antes do primeiro desenho apaga também a linha do comando, e o
desenho ocupa o topo da tela. Logo antes do segundo desenho, a tela é esta:

![Terminal com o labirinto 9 por 7 no topo, o menu, a escolha inválida 9, o aviso Invalid choice e a escolha 2](/img/menu/sessao-9x7.svg)

O desenho tem fundo branco, paredes grafite, o "42" em cinza (as cores do começo), a entrada em
magenta e a saída em vermelho; o texto do menu sai nas cores normais do terminal, porque cada
linha do desenho termina com o reset.

Depois do `2`, a tela é limpa de novo, e ela passa a mostrar o mesmo labirinto, com o caminho em
ciano, e o menu embaixo:

![O mesmo labirinto 9 por 7 no topo da tela, com o caminho em ciano, seguido do menu e do prompt](/img/menu/sessao-9x7-caminho.svg)

A sequência completa de um desenho, para um labirinto de `H` linhas de células:

```mermaid
flowchart TD
    A["linha vazia"] --> B["CLEAR: cursor no topo,<br/>tela e histórico apagados"]
    B --> C{"pattern vazio?"}
    C -->|sim| D["aviso do 42 em stderr"]
    C -->|não| E["2H + 1 linhas do desenho"]
    D --> E
    E --> F["6 linhas do menu"]
    F --> G["prompt Choice? (1-5):"]
```

## O arquivo completo

O `Ansi` vem de `amazeing.utils.ansi`, a classe das cores e sequências da parte 10.

```python title="amazeing/ui/menu.py"
"""Interactive terminal menu."""

import sys

from amazeing.domain.entities.view_state import ViewState
from amazeing.domain.value_objects.generated_maze import GeneratedMaze
from amazeing.services.render_service import RenderService
from amazeing.use_cases.generate_maze import GenerateMaze
from amazeing.utils.ansi import Ansi

MENU = ("=== A-Maze-ing ===", "1. Re-generate a new maze",
        "2. Show / Hide the shortest path", "3. Rotate the wall colours",
        '4. Rotate the "42" colours', "5. Quit")
PROMPT = "Choice? (1-5): "
PATTERN_MISSING = 'Error: maze too small for the "42" pattern'
CHOICES = ("1", "2", "3", "4", "5")


class Menu:
    """Draw the maze and answer the menu until the user quits."""

    def __init__(self, generate: GenerateMaze, renderer: RenderService,
                 state: ViewState) -> None:
        """Keep the collaborators of the menu.

        Args:
            generate: Use case that builds and stores a maze.
            renderer: Service that draws a maze.
            state: Path visibility and colours of the session.
        """
        self._generate = generate
        self._renderer = renderer
        self._state = state

    def run(self) -> int:
        """Generate the first maze and loop over the menu.

        Exceptions are left to the caller: a failed regeneration, the end
        of the input and Ctrl+C all reach main.

        Returns:
            0 when the user picks option 5.
        """
        maze = self._generate.execute()
        while True:
            self._show(maze)
            choice = self._read_choice()
            if choice == "1":
                maze = self._generate.execute()
            elif choice == "2":
                self._state.toggle_path()
            elif choice == "3":
                self._state.next_colour()
            elif choice == "4":
                self._state.next_pattern_colour()
            else:
                return 0

    def _read_choice(self) -> str:
        """Ask until the user types one of the menu options.

        An invalid choice is answered on the prompt line without redrawing
        the maze.

        Returns:
            "1", "2", "3", "4" or "5".
        """
        while True:
            choice = input(PROMPT).strip()
            if choice in CHOICES:
                return choice
            print("Invalid choice")

    def _show(self, maze: GeneratedMaze) -> None:
        """Clear the terminal and print the "42" warning, drawing and menu.

        With piped input nobody echoes the Enter; the blank line ends the
        previous prompt line before the clearing. The warning comes after
        the clearing, so it stays on screen; the flush keeps stdout ahead
        of it.

        Args:
            maze: Maze to draw.
        """
        print()
        print(Ansi.CLEAR, end="", flush=True)
        if not maze.pattern:
            print(PATTERN_MISSING, file=sys.stderr)
        for line in self._renderer.render(maze, self._state):
            print(line)
        for line in MENU:
            print(line)
```
