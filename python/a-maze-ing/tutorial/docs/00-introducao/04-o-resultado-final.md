---
sidebar_position: 4
title: O resultado final
---

# O resultado final

O programa pronto, como ele fica no fim da [parte 14](../14-menu-e-main/10-o-programa-rodando.md),
faz três coisas: desenha o labirinto e um menu no terminal, grava o labirinto num arquivo de texto
e oferece o gerador a outros projetos. Os comandos abaixo só funcionam com o programa pronto.

## Na tela

O comando `make run` desenha o labirinto no terminal, com linhas e blocos coloridos. Ele é um
atalho, criado na [parte 3](../03-ambiente/03-makefile-instalar-e-rodar.md), para
`.venv/bin/python a_maze_ing.py config.txt`: o `python3 a_maze_ing.py config.txt` do enunciado,
usando o Python do ambiente virtual do projeto (a pasta `.venv`, também criada na parte 3).

O labirinto muda a cada execução. Para ter sempre o mesmo, o `config.txt` traz a linha
`# SEED=42`, comentada (o `#` no começo faz o programa ignorá-la). Apagando o `#`, a semente do
sorteio fica fixa em 42, e o labirinto é sempre este, aqui com o caminho mais curto à mostra:

![Labirinto 20 por 15 desenhado no terminal, com o caminho mais curto](/img/problema/terminal-20x15.svg)

As paredes são linhas grafite sobre fundo branco; magenta é a entrada, vermelho é a saída, ciano
é o caminho mais curto e cinza é o "42". A moldura escura é o terminal em volta do desenho.

Antes de cada desenho, o programa limpa o terminal: a tela mostra sempre um labirinto só, o mais
recente. Abaixo do desenho, o programa mostra um menu e espera o usuário digitar um número:

```text
=== A-Maze-ing ===
1. Re-generate a new maze
2. Show / Hide the shortest path
3. Rotate the wall colours
4. Rotate the "42" colours
5. Quit
Choice? (1-5):
```

| Número | O que faz |
|---|---|
| `1` | sorteia outro labirinto, desenha e regrava o arquivo de saída |
| `2` | mostra ou esconde o caminho mais curto (em ciano) |
| `3` | troca a cor das paredes: grafite, laranja, verde, azul e de novo grafite |
| `4` | troca a cor do "42": cinza, âmbar, roxo, verde-azulado e de novo cinza |
| `5` | encerra o programa |

## No arquivo

Ao mesmo tempo, o programa grava o labirinto num arquivo de texto, o `maze.txt` (o nome vem da
opção `OUTPUT_FILE` do `config.txt`). Cada caractere da grade descreve as paredes de uma célula
num código de `0` a `f`, explicado na
[parte 1](../01-o-problema/02-paredes-em-bits.md). Depois da grade vêm uma linha vazia, a
entrada, a saída e o caminho mais curto em letras (`N` = cima, `E` = direita, `S` = baixo, `W` =
esquerda):

```text
91395539555539513913
86c693c69553c43c46aa
8113ac55695293a9556a
aac2c3951296aac6953a
ac3a92c16c456a938546
c3aaaafa93fffaac6913
96aaaafc6857faa93846
856c6afffafffac6aa93
81539453fafd5013a86a
ac3a8392fafffaa8683a
a92aaa869695542c386a
aaa846c169291543aa92
8686953c52c2a93ac2aa
83c143c53a92aaac3aaa
c45454554446c6c54446

0,0
19,14
SSSSSESWSSESESSSSEEESEEEEENENNEEEESSESEEE
```

Os `f` no meio do bloco formam o "42": `f` é o código da célula com as quatro paredes fechadas.

## Em outro projeto

O gerador sai empacotado num arquivo, `mazegen-1.0.0-py3-none-any.whl`, que outro projeto
instala com `pip install mazegen-1.0.0-py3-none-any.whl`. Depois de instalado, basta importar a
classe e pedir um labirinto:

```python
from mazegen import MazeGenerator

# Os parâmetros omitidos ficam com o valor padrão: entrada em 0,0, saída no
# canto de baixo à direita (19,14 aqui) e perfect=False (tabuleiro Pac-Man).
gen = MazeGenerator(width=20, height=15, seed=42)
gen.generate()
print(gen.grid[0][0])   # o código das paredes da célula 0,0 (um número de 0 a 15)
print(gen.solution)     # o caminho mais curto, em letras N, E, S, W
```

Com a semente 42, o resultado é o mesmo labirinto da figura acima:

```text
9
SSSSSESWSSESESSSSEEESEEEEENENNEEEESSESEEE
```

O `9` quer dizer paredes no Norte e no Oeste da célula `0,0`, como explicado na
[parte 1](../01-o-problema/02-paredes-em-bits.md). A classe `MazeGenerator` é construída na
[parte 9](../09-gerador/01-a-fachada.md).

## Os arquivos do repositório

```text
a_maze_ing.py         o programa (o arquivo que se executa)
config.txt            o arquivo de opções padrão
Makefile              os atalhos install, run, debug, clean, lint, lint-strict e build
pyproject.toml        a descrição do pacote do gerador
.flake8               a configuração do flake8 (o verificador de estilo)
.gitignore            a lista de arquivos gerados que o git não guarda
mazegen/              o código do gerador (é o que vai para o pacote)
amazeing/             o código da aplicação: opções, arquivo, desenho, menu
README.md             a apresentação do projeto
LICENSE.md            a licença que permite reutilizar o gerador
mazegen-1.0.0-py3-none-any.whl, mazegen-1.0.0.tar.gz   o pacote do gerador
```
