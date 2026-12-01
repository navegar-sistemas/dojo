---
sidebar_position: 11
title: Validar com o analisador
---

# Validar com o analisador

Com o programa pronto, falta mostrar que a parte obrigatória funciona, e não só afirmar. A lista
de critérios manda conferir o arquivo de saída e o labirinto com comandos: o formato do arquivo,
a coerência das paredes, o modo pedido pelo `PERFECT`, o caminho do arquivo igual ao desenhado e
o mesmo labirinto para a mesma `SEED`. Boa parte disso passa pelo `maze_analyzer.py`, o programa
que acompanha o enunciado; o resto, por comandos do terminal.

## Antes de começar

Todos os comandos rodam na **raiz do projeto**, com o ambiente virtual `.venv` criado pelo
`make install` ([parte 3](../03-ambiente/03-makefile-instalar-e-rodar.md)).

### O `maze_analyzer.py`

O `maze_analyzer.py` é um programa em Python que vem junto com o enunciado: baixe-o no mesmo lugar
onde está o PDF do enunciado. Ele lê um arquivo de saída, o `maze.txt` que o programa grava
([parte 1](../01-o-problema/05-o-arquivo-de-saida.md)), e confere:

- se as paredes são **coerentes**: se duas células vizinhas dizem a mesma coisa sobre a parede
  que dividem;
- se o labirinto é **perfeito** (um único caminho entre duas células quaisquer, sem ciclos), como
  `PERFECT=True` exige;
- ou se é um tabuleiro de Pac-Man **utilizável**: tudo alcançável a partir da entrada, os quatro
  cantos e o centro abertos, pelo menos 2 ciclos e no máximo 2 becos sem saída, como o modo
  padrão exige.

Ele não faz parte do projeto e não vai para o repositório. Os comandos abaixo supõem que ele está
na pasta **acima** da raiz do projeto e o chamam de `../maze_analyzer.py` (`..` é a pasta de
cima). Ele só usa a biblioteca padrão e roda com o `python3` do sistema, como no comando que a
lista de critérios usa, `python3 maze_analyzer.py <output_file>`.

As opções, que o `--help` lista:

```bash
python3 ../maze_analyzer.py --help
```

```text
usage: maze_analyzer.py [-h] [--min-loops N] [--max-dead-ends N] output_file

Analyze an a_maze_ing output file: wall coherence and whether the maze is
perfect or a playable Pac-Man board.

positional arguments:
  output_file        maze output file to analyze

options:
  -h, --help         show this help message and exit
  --min-loops N      independent routes a playable (non-perfect) maze must
                     keep (default: 2)
  --max-dead-ends N  real dead-ends tolerated; use 0 for the no-dead-end bonus
                     (default: 2)
```

(A quebra das linhas acompanha a largura do terminal.)

- `output_file` é o caminho do arquivo de saída, o único argumento obrigatório;
- `--min-loops N` (padrão `2`): quantos ciclos independentes, as rotas alternativas, o tabuleiro
  de Pac-Man precisa ter;
- `--max-dead-ends N` (padrão `2`): quantos becos **reais** são tolerados. Os becos cercados pelo
  "42", que não podem ser abertos ([parte 8](../08-braider/01-becos-sem-saida.md)), nunca contam.

A parte obrigatória se confere com as opções padrão. A opção `--max-dead-ends 0` serve ao bônus
do tabuleiro sem becos ([parte 15](../15-bonus/05-validar-os-bonus.md)).

O analisador termina com o código de saída 0 sempre que consegue ler o arquivo, qualquer que seja
o veredito, e com 2 quando não consegue:

```bash
python3 ../maze_analyzer.py nao_existe.txt; echo "exit=$?"
```

```text
Error: file not found: nao_existe.txt
exit=2
```

O veredito, então, se lê no texto do relatório, e não no código de saída.

### Cópias do `config.txt`

O `config.txt` do repositório tem a linha `# SEED=42` comentada e `PERFECT=False`. Os comandos
abaixo nunca o editam: cada um faz uma **cópia** com as linhas que precisa trocadas, roda o
programa com a cópia e a apaga no fim. A cópia é feita pelo `sed`:

```bash
sed 's/^# SEED=42$/SEED=42/' config.txt > valida_42.txt
```

- O `sed` lê o `config.txt` linha por linha e escreve o resultado; o `> valida_42.txt` grava esse
  resultado num arquivo novo.
- `s/A/B/` quer dizer "substitua o texto A pelo texto B". O `^` marca o começo da linha e o `$`,
  o fim: juntos, exigem a linha inteira igual a `A`. Aqui, `# SEED=42` vira `SEED=42`, sem o `#`
  que a comentava.
- Com `-e` antes de cada instrução, um `sed` só faz várias trocas.

A `valida_42.txt` serve aos comandos seguintes e é apagada no último, em
[O que o analisador não confere](#o-que-o-analisador-não-confere).

Para gerar o labirinto sem ninguém digitar, `printf '5\n' |` responde `5` ("sair") ao menu
([página 1](./01-o-laco-do-menu.md)), e `> /dev/null` descarta o desenho, que não interessa
aqui. O programa gera o primeiro labirinto, grava o `maze.txt` (o `OUTPUT_FILE` da cópia, o mesmo
do `config.txt`) e termina:

```bash
printf '5\n' | .venv/bin/python a_maze_ing.py valida_42.txt > /dev/null
```

O primeiro labirinto gerado, o que aparece na tela, é o que fica no arquivo.

## O formato do arquivo

A lista de critérios pede, no arquivo de saída: `HEIGHT` linhas de `WIDTH` caracteres cada, uma
linha vazia, a entrada, a saída e o caminho mais curto em letras `N`, `E`, `S` e `W`. O `cat -e`
mostra o arquivo com um `$` no fim de cada linha:

```bash
cat -e maze.txt
```

```text
91395539555539513913$
86c693c69553c43c46aa$
8113ac55695293a9556a$
aac2c3951296aac6953a$
ac3a92c16c456a938546$
c3aaaafa93fffaac6913$
96aaaafc6857faa93846$
856c6afffafffac6aa93$
81539453fafd5013a86a$
ac3a8392fafffaa8683a$
a92aaa869695542c386a$
aaa846c169291543aa92$
8686953c52c2a93ac2aa$
83c143c53a92aaac3aaa$
c45454554446c6c54446$
$
0,0$
19,14$
SSSSSESWSSESESSSSEEESEEEEENENNEEEESSESEEE$
```

As contas, sem contar à mão:

```bash
awk 'END { print NR }' maze.txt
head -n 15 maze.txt | awk '{ print length($0) }' | sort -u
```

```text
19
20
```

- `awk 'END { print NR }'` imprime o número de linhas lidas: 19 = 15 da grade, 1 vazia e 3 do
  rodapé.
- `head -n 15` fica com as 15 linhas da grade (o `HEIGHT`); o `awk` imprime o comprimento de cada
  uma, e o `sort -u` junta os valores repetidos. Um único `20` quer dizer que as 15 têm o
  `WIDTH`, 20 caracteres.
- O `$` em todas as linhas, inclusive a última, mostra que todas terminam com `\n`, como o
  enunciado pede.

O rodapé tem `0,0` e `19,14`, o `ENTRY` e o `EXIT` do `config.txt`.

## O relatório, linha a linha

O mesmo `maze.txt`, um tabuleiro de Pac-Man (`PERFECT=False`), passa pelo analisador com as
opções padrão:

```bash
python3 ../maze_analyzer.py maze.txt
```

```text
Maze size        : 20 x 15 (300 cells)
Entry            : (0, 0)   Exit: (19, 14) (reachable)
Reachable region : 282 cells (0 corridor(s) unreachable)
Independent loops: 32 / 228 possible (path ratio 14%)
Dead-ends        : 0 real + 2 enclosed by the '42' (tolerated)
Corners + centre : all reachable
Wall coherence   : OK (all shared walls match)

Verdict: Pac-Man-USABLE: fully connected, corners and centre reachable, 32 independent routes; no real dead-end -> bonus-grade (perfectly braided).
```

As coordenadas do relatório são `(x, y)`, a coluna e a linha, como no arquivo de configuração.

| Linha | O que diz | O que confirma |
|---|---|---|
| `Maze size` | 20 colunas por 15 linhas, 300 células | o tamanho do config |
| `Entry` | entrada `(0, 0)`, saída `(19, 14)`, alcançável (*reachable*) | dá para ir da entrada à saída |
| `Reachable region` | 282 células alcançáveis a partir da entrada, 0 corredores fora | 282 = 300 menos as 18 células do "42": toda célula livre é alcançável |
| `Independent loops` | 32 ciclos independentes, de 228 possíveis | pelo menos os 2 que o modo Pac-Man exige |
| `Dead-ends` | 0 becos reais e 2 cercados pelo "42", tolerados | dentro do limite de 2 becos reais |
| `Corners + centre` | todos alcançáveis | os quatro cantos e o centro são corredores |
| `Wall coherence` | OK, todas as paredes compartilhadas batem | o arquivo é coerente |
| `Verdict` | o veredito | a conclusão de tudo |

Os números da linha `Independent loops`:

- **32** é o número de ciclos independentes: passagens − células + 1, contado só nas células
  alcançáveis ([parte 5](../05-maze/07-contar-ciclos.md)). Um labirinto perfeito tem 0.
- **228** é o máximo possível: os ciclos que existiriam com todas as paredes entre as 282 células
  alcançáveis abertas.
- **path ratio 14%** é a divisão das duas, 32 / 228 ≈ 0,14: quão aberto o tabuleiro está, de 0%
  (labirinto perfeito) a 100% (nenhuma parede por dentro).

O veredito começa com `Pac-Man-USABLE` ("utilizável como Pac-Man"): é o que a lista de critérios
exige para o `PERFECT=False`. O fim, `no real dead-end -> bonus-grade (perfectly braided)`
("nenhum beco real: nível de bônus, perfeitamente trançado"), diz que o tabuleiro também cumpre
o bônus do tabuleiro sem becos, conferido na [parte 15](../15-bonus/05-validar-os-bonus.md).

## Paredes incoerentes

O enunciado proíbe que duas células vizinhas discordem sobre a parede entre elas: uma célula com
a parede Leste fechada e a vizinha da direita com a parede Oeste aberta. O `Maze` guarda cada
parede nas duas células e muda sempre as duas de uma vez, então nunca produz isso
([parte 5](../05-maze/05-abrir-e-fechar.md)). Para ver o
analisador acusar o defeito, o `sed` faz uma cópia do `maze.txt` com o primeiro dígito, `9`,
trocado por `b`:

```bash
sed '1s/^9/b/' maze.txt > incoerente.txt
head -n 1 incoerente.txt
python3 ../maze_analyzer.py incoerente.txt
rm incoerente.txt
```

```text
b1395539555539513913
Maze size        : 20 x 15 (300 cells)
Entry            : (0, 0)   Exit: (19, 14) (reachable)
Reachable region : 282 cells (0 corridor(s) unreachable)
Independent loops: 31 / 228 possible (path ratio 14%)
Dead-ends        : 1 real + 2 enclosed by the '42' (tolerated)
Corners + centre : all reachable
Wall coherence   : 2 mismatching cell(s) -> (0, 0), (1, 0)

Verdict: INCOHERENT walls: 2 cell(s) encode a shared wall differently from their neighbour - the maze is invalid (fix the encoding first).
```

- O `1s/^9/b/` só vale na linha 1 (o `1` antes do `s`) e troca o `9` do começo por `b`.
- `9` é `1001` em binário: Norte e Oeste fechados. `b` é `1011`: a parede Leste (o bit de valor
  2) também fechada. A célula `0,0` passa a dizer que a parede com a `1,0` está fechada; a `1,0`,
  com o dígito `1` (só o Norte fechado), continua dizendo que está aberta
  ([parte 1](../01-o-problema/02-paredes-em-bits.md)).
- A linha `Wall coherence` aponta as duas células, e o veredito começa com `INCOHERENT walls`
  ("paredes incoerentes"): o labirinto é inválido, qualquer que seja o resto do relatório.

## `PERFECT=True`: um labirinto perfeito

A lista de critérios manda gerar um labirinto com cada valor de `PERFECT` e passar os dois
arquivos pelo analisador: ele "deve reportar um labirinto `PERFECT` para `PERFECT=True` e um
veredito `Pac-Man-USABLE` para o padrão". O padrão já passou acima. A cópia com `PERFECT=True`:

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^PERFECT=False$/PERFECT=True/' config.txt > valida_perfeito.txt
printf '5\n' | .venv/bin/python a_maze_ing.py valida_perfeito.txt > /dev/null
python3 ../maze_analyzer.py maze.txt
rm valida_perfeito.txt
```

```text
Maze size        : 20 x 15 (300 cells)
Entry            : (0, 0)   Exit: (19, 14) (reachable)
Reachable region : 282 cells (0 corridor(s) unreachable)
Independent loops: 0 / 228 possible (path ratio 0%)
Dead-ends        : 32 real + 2 enclosed by the '42' (tolerated)
Corners + centre : all reachable
Wall coherence   : OK (all shared walls match)

Verdict: PERFECT maze: a single path, no loop -> matches PERFECT=True (this is not a multi-route board for Pac-Man).
```

`PERFECT maze: a single path, no loop -> matches PERFECT=True` é "labirinto perfeito: um único
caminho, sem ciclo, de acordo com `PERFECT=True`". O que muda em relação ao tabuleiro:

- `Independent loops` é 0: nenhum ciclo, um único caminho entre duas células quaisquer;
- `Dead-ends` tem 32 becos reais. Num labirinto perfeito eles são esperados, e o analisador não
  os cobra: o limite de becos só vale para o modo Pac-Man.

## O caminho do arquivo é o desenhado

A lista de critérios pede para conferir que o caminho mais curto do arquivo de saída é o que a
tela mostra. O analisador não confere isso: ele lê a entrada e a saída do rodapé, mas não a
linha das letras. A conferência é visual, e um labirinto pequeno a deixa fácil. O `nove.txt` é o
labirinto 9x7 das imagens da [página 4](./04-mostrar-o-labirinto.md#o-desenho-e-o-menu), com
`SEED=4`; o programa responde `2` (mostrar o caminho) e `5`:

```bash
printf 'WIDTH=9\nHEIGHT=7\nENTRY=0,0\nEXIT=8,6\nOUTPUT_FILE=nove_maze.txt\nPERFECT=False\nSEED=4\n' > nove.txt
printf '2\n5\n' | .venv/bin/python a_maze_ing.py nove.txt > /dev/null
tail -n 3 nove_maze.txt
rm nove.txt nove_maze.txt
```

```text
0,0
8,6
EEESSESSSSEEEE
```

O desenho que o programa mostra depois do `2`:

![O labirinto 9 por 7 no topo da tela, com o caminho em ciano, seguido do menu e do prompt](/img/menu/sessao-9x7-caminho.svg)

A partir da entrada, em magenta no canto de cima à esquerda, cada letra é um passo de uma
célula: `EEE` são três passos para a direita, `SS` dois para baixo, `E` um para a direita,
`SSSS` quatro para baixo e `EEEE` quatro para a direita, até a saída, em vermelho no canto de
baixo à direita. A linha ciano faz o mesmo trajeto. Para conferir no terminal, rode o programa
com o arquivo de configuração e a opção `2` e siga as letras da última linha do arquivo de saída
pelo desenho.

## A mesma `SEED`, o mesmo labirinto

O enunciado exige que o sorteio seja reproduzível pela semente. A prova: a mesma `SEED`, duas
execuções, cada uma gravando o seu arquivo de saída, e os dois arquivos comparados byte a byte.
A terceira instrução de cada `sed` troca o `OUTPUT_FILE`. O `printf '1\n1\n5\n'` pede dois
labirintos novos antes de sair, e o arquivo guarda o **terceiro** da sequência: a comparação
confere a sequência inteira, e não só o primeiro labirinto.

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=primeira.txt/' config.txt > valida_a.txt
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=segunda.txt/' config.txt > valida_b.txt
printf '1\n1\n5\n' | .venv/bin/python a_maze_ing.py valida_a.txt > /dev/null
printf '1\n1\n5\n' | .venv/bin/python a_maze_ing.py valida_b.txt > /dev/null
cmp primeira.txt segunda.txt && echo "iguais"
rm valida_a.txt valida_b.txt primeira.txt segunda.txt
```

```text
iguais
```

O `cmp` compara dois arquivos byte a byte: não imprime nada quando são iguais e termina com
sucesso, e o `&&` só roda o `echo` nesse caso.

A comparação também é capaz de acusar diferença. Sem `SEED`, cada execução sorteia outro
labirinto; o `-s` do `cmp` não imprime nada, e o `||` roda o `echo` quando os arquivos diferem:

```bash
sed 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=primeira.txt/' config.txt > valida_a.txt
sed 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=segunda.txt/' config.txt > valida_b.txt
printf '5\n' | .venv/bin/python a_maze_ing.py valida_a.txt > /dev/null
printf '5\n' | .venv/bin/python a_maze_ing.py valida_b.txt > /dev/null
cmp -s primeira.txt segunda.txt || echo "diferentes"
rm valida_a.txt valida_b.txt primeira.txt segunda.txt
```

```text
diferentes
```

## O que o analisador não confere

O relatório não cobre todas as regras. Duas delas precisam de outra conferência:

- o caminho do arquivo igual ao desenhado, conferido acima;
- nenhuma área aberta de 3x3 ([parte 8](../08-braider/04-a-regra-do-3x3.md)). A lista de
  critérios pede para perguntar como a regra foi implementada ou conferida.

O analisador aprova até um labirinto 3x3 sem nenhuma parede por dentro. O arquivo abaixo, escrito
à mão, é exatamente isso:

```bash
printf '913\n802\nc46\n\n0,0\n2,2\nSSEE\n' > aberto_3x3.txt
python3 ../maze_analyzer.py aberto_3x3.txt | tail -n 1
```

```text
Verdict: Pac-Man-USABLE: fully connected, corners and centre reachable, 4 independent routes; no real dead-end -> bonus-grade (perfectly braided).
```

Um script curto confere a regra no arquivo de saída. Ele lê a grade e, para cada janela de 3x3
células, olha as paredes **de dentro** da janela: as 6 paredes Leste das duas primeiras colunas e
as 6 paredes Sul das duas primeiras linhas. Se as 12 estão abertas, a janela é uma área 3x3
aberta:

```bash
cat > conferir_3x3.py <<'EOF'
import sys

with open(sys.argv[1], encoding="utf-8") as file:
    lines = file.read().split("\n")
grid = [[int(char, 16) for char in row] for row in lines[:lines.index("")]]
found = 0
for y in range(len(grid) - 2):
    for x in range(len(grid[0]) - 2):
        east = all(not grid[y + j][x + i] & 2
                   for j in range(3) for i in range(2))
        south = all(not grid[y + j][x + i] & 4
                    for j in range(2) for i in range(3))
        if east and south:
            found += 1
            print("área 3x3 aberta com o canto em", f"{x},{y}")
print(found, "área(s) 3x3 aberta(s)")
EOF
python3 conferir_3x3.py aberto_3x3.txt
printf '5\n' | .venv/bin/python a_maze_ing.py valida_42.txt > /dev/null
python3 conferir_3x3.py maze.txt
rm conferir_3x3.py aberto_3x3.txt valida_42.txt
```

```text
área 3x3 aberta com o canto em 0,0
1 área(s) 3x3 aberta(s)
0 área(s) 3x3 aberta(s)
```

- `lines.index("")` é a posição da linha vazia; as linhas antes dela são a grade, e
  `int(char, 16)` lê cada dígito hexadecimal.
- `& 2` é o bit da parede Leste e `& 4` o da parede Sul ([parte 1](../01-o-problema/02-paredes-em-bits.md)).
  Olhar só um lado de cada parede basta num arquivo que o analisador já achou coerente.
- O script acha a área aberta do arquivo feito à mão e nenhuma no tabuleiro da `SEED=42`, o
  `maze.txt` regravado com a `valida_42.txt`, a cópia do começo da página.

A regra do 3x3 está garantida pelo próprio gerador
([parte 8](../08-braider/04-a-regra-do-3x3.md)); o script é a conferência de fora, que não
depende do código do projeto.
