---
sidebar_position: 1
title: O menu e os seus textos
---

# O menu e os seus textos

Depois de desenhar o labirinto, o programa não pode simplesmente terminar. O enunciado exige que,
**com o programa rodando**, o usuário consiga gerar outro labirinto, mostrar ou esconder o
caminho mais curto e trocar a cor das paredes; como opcional, sugere também deixar escolher a
cor do "42". O programa precisa repetir sempre o mesmo ciclo: desenhar, perguntar o que o
usuário quer, reagir, e voltar a desenhar, até o usuário pedir para sair. A classe `Menu` (`amazeing/ui/menu.py`) faz esse ciclo. Antes do laço, que
está na [próxima página](./02-o-laco-do-run.md), vêm os textos que ela imprime, a leitura do
teclado com `input()` e as peças que ela recebe.

A cada volta, o `Menu` limpa a tela, desenha o labirinto e, logo abaixo, mostra isto
([parte 1](../01-o-problema/09-o-desenho-e-o-menu.md)):

```text
=== A-Maze-ing ===
1. Re-generate a new maze
2. Show / Hide the shortest path
3. Rotate the wall colours
4. Rotate the "42" colours
5. Quit
Choice? (1-5):
```

O `Menu` é a camada de **interface**: junto com o `main` do `a_maze_ing.py`, é o único lugar do
projeto que usa `print` e `input`, isto é, que conversa com o usuário.

## Os textos do menu

```python
MENU = ("=== A-Maze-ing ===", "1. Re-generate a new maze",
        "2. Show / Hide the shortest path", "3. Rotate the wall colours",
        '4. Rotate the "42" colours', "5. Quit")
PROMPT = "Choice? (1-5): "
PATTERN_MISSING = 'Error: maze too small for the "42" pattern'
CHOICES = ("1", "2", "3", "4", "5")
```

- `MENU`: as seis linhas do menu, uma por item da tupla. A linha da opção `4` vem entre aspas
  simples porque o próprio texto tem aspas duplas, as do `"42"`; o mesmo vale para o
  `PATTERN_MISSING`.
- `PROMPT`: a pergunta que fica esperando a resposta. Termina com um espaço e sem quebra de
  linha, então o cursor fica na mesma linha, logo depois dos dois-pontos.
- `PATTERN_MISSING`: o aviso para quando o "42" não coube no labirinto
  ([página 4](./04-mostrar-o-labirinto.md)). Ele começa com `Error:` como os erros do programa,
  mas é o único que não encerra a execução: o labirinto sem o "42" continua válido, e o menu
  segue. Por isso o próprio `Menu` o imprime, em vez de deixá-lo subir até o `main` do
  `a_maze_ing.py`, que só imprime os erros que terminam o programa
  ([página 7](./07-a-barreira-de-erros.md)).
- `CHOICES`: as cinco respostas válidas, como texto.

Os textos ficam em constantes no topo do arquivo, e não espalhados pelos métodos: são o que o
usuário vê do programa, e mudar um deles é mudar uma linha só. Os textos em inglês e as cinco
opções são escolha do projeto. O enunciado pede no mínimo três interações (gerar de novo,
mostrar ou esconder o caminho, trocar a cor das paredes), que são as opções `1` a `3`; lista
como opcional definir cores para o "42", que é a opção `4`; e a opção `5` é a saída. A lista de
critérios cita a troca de cor do "42" e a saída do programa como exemplos de interações extras
do menu: elas fazem parte da parte obrigatória, e não dos bônus.

## Por que `input()`

`input(texto)` mostra o texto, espera o usuário digitar uma linha e apertar Enter, e devolve o
que foi digitado, sem o Enter. O menu lê a escolha assim: o usuário digita `2` e confirma com
Enter.

A alternativa seria reagir a cada tecla, sem Enter, pondo o terminal num modo especial (o modo
*raw*, "cru"). O projeto escolheu `input()` porque o modo raw:

- depende do sistema: no Linux e no macOS é um módulo do Python (`termios`), no Windows é outro;
- não funciona quando a entrada vem de um **pipe** (abaixo);
- deixa o terminal desconfigurado, sem mostrar o que se digita, se o programa morrer antes de
  restaurá-lo.

Um **pipe** é o `|` do terminal: ele entrega a saída de um comando como entrada de outro, como se
alguém digitasse. Neste comando, o `printf` escreve `2`, Enter, `5`, Enter, e o programa lê essas
duas respostas como se o usuário as tivesse digitado: mostra o caminho e sai.

```bash
printf '2\n5\n' | .venv/bin/python a_maze_ing.py config.txt
```

O comando roda o programa com o Python do ambiente virtual (`.venv/bin/python`); é o mesmo que o
`python3 a_maze_ing.py config.txt` do enunciado. Ele só funciona com o `a_maze_ing.py`
completo; a [página 10](./10-o-programa-rodando.md) o roda de verdade.

Com `input()`, o menu funciona igual num terminal e num pipe, e é assim que se pode rodar o
programa sem ninguém no teclado.

## Os colaboradores

```python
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
```

O `Menu` recebe três objetos prontos, e só os guarda:

| Parâmetro | O que é |
|---|---|
| `generate` | o `GenerateMaze`, a operação que gera um labirinto, grava o arquivo de saída e devolve o retrato `GeneratedMaze` ([parte 12](../12-geracao-e-saida/07-o-caso-de-uso-generate-maze.md)) |
| `renderer` | o `RenderService`, que transforma o labirinto em linhas coloridas ([parte 13](../13-tela/03-a-grade-de-caracteres.md)) |
| `state` | o `ViewState`, com o caminho visível ou não, a cor das paredes e a do "42" ([parte 13](../13-tela/01-o-estado-da-tela.md)) |

O `_` no começo de `self._generate` é uma convenção do Python: avisa que o atributo é de uso
interno da classe.

O `Menu` não cria nada disso. Quem cria e liga as peças é o `main`
([página 6](./06-montar-as-pecas.md)). Por isso o menu não sabe que existe um arquivo de
configuração, nem qual arquivo de saída é gravado: ele só pede "gere outro" ao `GenerateMaze`.
