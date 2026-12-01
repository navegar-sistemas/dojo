---
sidebar_position: 6
title: Validar os bônus
---

# Validar os bônus

Um bônus só conta se funciona, e afirmar que funciona não basta: cada um precisa ser mostrado.
Os quatro bônus deste projeto se conferem com comandos que qualquer pessoa pode repetir: o
analisador que acompanha o enunciado para os becos e os algoritmos, a comparação de arquivos byte a
byte para a animação, e a leitura da saída do programa para as cores do "42".

## Antes de começar

Todos os comandos rodam na **raiz do projeto**, com o ambiente virtual `.venv` criado pelo
`make install` ([parte 3](../03-ambiente/01-o-ambiente-virtual.md)).

### O `maze_analyzer.py`

O `maze_analyzer.py` é um programa em Python que vem junto com o enunciado: baixe-o no mesmo lugar
onde está o PDF do enunciado. Ele lê um arquivo de saída, o `maze.txt` que o programa grava, com
um dígito hexadecimal por célula e, no fim, a entrada, a saída e o caminho
([parte 1](../01-o-problema/04-o-arquivo-de-saida.md)), e confere:

- se as paredes são **coerentes**: se duas células vizinhas dizem a mesma coisa sobre a parede
  que dividem;
- se o labirinto é **perfeito** (um único caminho, sem ciclos), como `PERFECT=True` exige;
- ou se é um tabuleiro de Pac-Man **utilizável**: tudo alcançável, os quatro cantos e o centro
  abertos, ciclos suficientes e poucos becos, como o modo padrão exige.

Ele não faz parte do projeto e não vai para o repositório. Os comandos abaixo supõem que ele
está na pasta **acima** da raiz do projeto, e o chamam de `../maze_analyzer.py` (`..` é a pasta
de cima).

O uso, com as opções entre colchetes:

```text
python3 maze_analyzer.py <output_file> [--min-loops N] [--max-dead-ends N]
```

- `<output_file>` é o caminho do arquivo de saída;
- `--min-loops N` (padrão `2`): quantos ciclos independentes, as rotas alternativas, o tabuleiro
  precisa ter;
- `--max-dead-ends N` (padrão `2`): quantos becos **reais** são tolerados. Os becos cercados pelo
  "42", que não podem ser abertos ([página 2](./02-o-tabuleiro-sem-becos.md)), nunca contam.

Sem as opções, o analisador confere a regra obrigatória do modo Pac-Man. Com `--max-dead-ends 0`,
confere o bônus do tabuleiro sem becos.

### Cópias do `config.txt`

O `config.txt` do repositório tem `# SEED=42`, `# ALGORITHM=prim` e `# ANIMATION=True`
comentadas. Os comandos abaixo nunca o editam: cada um faz uma **cópia** com as linhas que
precisa ligadas, roda o programa com a cópia e a apaga no fim. A cópia é feita pelo `sed`:

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^# ALGORITHM=prim$/ALGORITHM=kruskal/' config.txt > bonus_alg.txt
```

- O `sed` lê o `config.txt` linha por linha e escreve o resultado; o `> bonus_alg.txt` grava esse
  resultado num arquivo novo.
- Cada `-e` é uma instrução. `s/A/B/` quer dizer "substitua o texto A pelo texto B". O `^` marca o
  começo da linha e o `$`, o fim: juntos, exigem a linha inteira igual a `A`. Aqui, `# SEED=42`
  vira `SEED=42` e `# ALGORITHM=prim` vira `ALGORITHM=kruskal`, sem o `#` que as comentava.

Para gerar o labirinto sem ninguém digitar:

```bash
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_alg.txt > /dev/null
```

- `printf '5\n' |` entrega ao menu a resposta `5` ("sair") seguida de Enter, como se alguém a
  digitasse ([parte 14](../14-menu-e-main/01-o-laco-do-menu.md)). O programa gera o labirinto,
  grava o arquivo de saída e termina.
- `> /dev/null` descarta o desenho, que não interessa aqui.
- O `OUTPUT_FILE` da cópia é o mesmo do `config.txt`, `maze.txt`, regravado a cada execução.

```bash
rm bonus_alg.txt
```

O analisador termina com o código de saída 0 sempre que consegue ler o arquivo, qualquer que seja
o veredito. Por isso os laços abaixo procuram o veredito no texto do relatório, e não no código de
saída.

## Ler o relatório

Um tabuleiro de Pac-Man com o `config.txt` do repositório, `SEED=42` e o algoritmo padrão:

```bash
sed 's/^# SEED=42$/SEED=42/' config.txt > bonus_seed.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_seed.txt > /dev/null
.venv/bin/python ../maze_analyzer.py maze.txt --max-dead-ends 0
rm bonus_seed.txt
```

O analisador roda com o Python do ambiente virtual; é o mesmo que o
`python3 maze_analyzer.py <output_file>` do enunciado.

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

| Linha | O que diz | O que confirma |
|---|---|---|
| `Maze size` | 20 x 15, 300 células | o tamanho do config |
| `Entry` | entrada `(0, 0)`, saída `(19, 14)`, alcançável | dá para ir da entrada à saída |
| `Reachable region` | 282 células alcançáveis, 0 corredores fora | 282 = 300 menos as 18 do "42": toda célula livre é alcançável a partir da entrada |
| `Independent loops` | 32 ciclos independentes, de 228 possíveis | bem acima dos 2 exigidos |
| `Dead-ends` | 0 reais e 2 cercados pelo "42", tolerados | **nenhum beco real**: o bônus |
| `Corners + centre` | todos alcançáveis | os quatro cantos e o centro são corredores |
| `Wall coherence` | OK | toda parede compartilhada está igual nas duas células |
| `Verdict` | o veredito | a conclusão de tudo |

Os números da linha `Independent loops`:

- **32** é o número de ciclos independentes do tabuleiro: passagens − células + 1
  ([parte 5](../05-maze/06-contar-ciclos.md)). O labirinto perfeito desta semente tem 32 becos
  reais ([página 2](./02-o-tabuleiro-sem-becos.md)), nenhum vizinho de outro, e o *braiding* abriu
  uma parede em cada um. Cada abertura liga duas células que já estavam ligadas e cria exatamente
  um ciclo: 32 aberturas, 32 ciclos, mais que os 2 do mínimo. Quando dois becos se tocam, uma única
  abertura entre eles resolve os dois, e sobram menos ciclos que becos.
- **228** é o máximo possível: os ciclos que existiriam com todas as paredes entre as 282 células
  alcançáveis abertas.
- **path ratio 14%** é a divisão das duas, 32 / 228 ≈ 0,14: quão "aberto" o tabuleiro está, de 0%
  (labirinto perfeito) a 100% (sem nenhuma parede por dentro).

O veredito começa com `Pac-Man-USABLE` ("utilizável como Pac-Man") e termina com
`no real dead-end -> bonus-grade (perfectly braided)` ("nenhum beco real: nível de bônus,
perfeitamente trançado"). A lista de critérios pede exatamente isso: com `--max-dead-ends 0`, "o
veredito deve continuar `Pac-Man-USABLE` e reportá-lo como `bonus-grade`".

Com um beco real, o veredito muda. No mesmo arquivo, com a parede entre as células `1,0` e `2,0`
fechada à mão nas duas células, a `2,0` fica com uma única passagem:

- com as opções padrão, o fim do veredito vira
  `1 real dead-end(s) within tolerance (0 would be bonus-grade).` ("1 beco real, dentro da
  tolerância; 0 seria nível de bônus");
- com `--max-dead-ends 0`, o veredito inteiro vira
  `Not Pac-Man-ready: 1 real dead-ends (at most 0 tolerated) - too many traps for a chased player.`
  ("não serve como Pac-Man: armadilhas demais para um jogador perseguido"), porque a tolerância
  passa a ser zero.

## O tabuleiro sem becos

### Com cada algoritmo

O laço `for` do shell repete os comandos de dentro (entre `do` e `done`) uma vez para cada valor
da lista, com o valor na variável `alg`, lida como `$alg`. O `sed` vai entre aspas duplas para o
`$alg` ser trocado pelo valor; entre aspas simples, ele ficaria escrito como está.

```bash
for alg in backtracker kruskal prim; do
  sed -e 's/^# SEED=42$/SEED=42/' -e "s/^# ALGORITHM=prim$/ALGORITHM=$alg/" config.txt > bonus_alg.txt
  printf '5\n' | .venv/bin/python a_maze_ing.py bonus_alg.txt > /dev/null
  echo "$alg: $(.venv/bin/python ../maze_analyzer.py maze.txt --max-dead-ends 0 | grep '^Dead-ends')"
done
rm bonus_alg.txt
```

`$(...)` executa o comando de dentro e põe a saída dele no lugar; o `grep '^Dead-ends'` deixa só a
linha dos becos.

```text
backtracker: Dead-ends        : 0 real + 2 enclosed by the '42' (tolerated)
kruskal: Dead-ends        : 0 real + 2 enclosed by the '42' (tolerated)
prim: Dead-ends        : 0 real + 2 enclosed by the '42' (tolerated)
```

Os vereditos completos aparecem na seção dos [vários algoritmos](#vários-algoritmos), abaixo.

### Em 100 sementes

Uma semente só pode ter dado sorte. O laço abaixo gera 100 tabuleiros por algoritmo, com as
sementes de 1 a 100, e conta quantos saem com o veredito do bônus:

```bash
for alg in backtracker kruskal prim; do
  ok=0
  for seed in $(seq 1 100); do
    sed -e "s/^# SEED=42$/SEED=$seed/" -e "s/^# ALGORITHM=prim$/ALGORITHM=$alg/" config.txt > bonus_seeds.txt
    printf '5\n' | .venv/bin/python a_maze_ing.py bonus_seeds.txt > /dev/null
    if .venv/bin/python ../maze_analyzer.py maze.txt --max-dead-ends 0 | grep -q 'Pac-Man-USABLE.*bonus-grade'; then
      ok=$((ok + 1))
    fi
  done
  echo "$alg: $ok de 100 bonus-grade"
done
rm bonus_seeds.txt
```

- `$(seq 1 100)` é a lista dos números de 1 a 100.
- `grep -q` não imprime nada: só termina com sucesso quando acha o texto. O padrão
  `Pac-Man-USABLE.*bonus-grade` exige as duas palavras na mesma linha, nessa ordem (`.*` é
  "qualquer coisa no meio"), e o `if` soma 1 quando acha.
- `$((ok + 1))` faz a conta no shell.

A execução leva alguns segundos. A saída:

```text
backtracker: 100 de 100 bonus-grade
kruskal: 100 de 100 bonus-grade
prim: 100 de 100 bonus-grade
```

## Vários algoritmos

### A mesma semente, grades diferentes

Cada algoritmo, com a mesma semente, grava o seu próprio arquivo de saída: a terceira instrução do
`sed` troca o `OUTPUT_FILE`. O `head -n 3` mostra as três primeiras linhas de cada grade:

```bash
for alg in backtracker kruskal prim; do
  sed -e 's/^# SEED=42$/SEED=42/' -e "s/^# ALGORITHM=prim$/ALGORITHM=$alg/" \
      -e "s/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=maze_$alg.txt/" config.txt > bonus_alg.txt
  printf '5\n' | .venv/bin/python a_maze_ing.py bonus_alg.txt > /dev/null
  echo "== $alg"
  head -n 3 maze_$alg.txt
done
```

A `\` no fim de uma linha continua o comando na linha de baixo.

```text
== backtracker
91395539555539513913
86c693c69553c43c46aa
8113ac55695293a9556a
== kruskal
95515155391391513913
c1543a9546806a940282
96912869152c3843aaaa
== prim
93915153951139115153
ac40101003a840469012
813aaac6846c3811286a
```

O `cmp -s` compara dois arquivos byte a byte, sem imprimir nada, e termina com sucesso só quando
são iguais; o `||` executa o `echo` quando o comando da esquerda falha:

```bash
cmp -s maze_backtracker.txt maze_kruskal.txt || echo "backtracker e kruskal: diferentes"
cmp -s maze_backtracker.txt maze_prim.txt || echo "backtracker e prim: diferentes"
cmp -s maze_kruskal.txt maze_prim.txt || echo "kruskal e prim: diferentes"
rm bonus_alg.txt maze_backtracker.txt maze_kruskal.txt maze_prim.txt
```

```text
backtracker e kruskal: diferentes
backtracker e prim: diferentes
kruskal e prim: diferentes
```

### Os três passam nos dois modos

A lista de critérios manda gerar um labirinto com cada valor de `PERFECT` e passar cada arquivo
pelo analisador: ele "deve reportar um labirinto `PERFECT` para `PERFECT=True` e um veredito
`Pac-Man-USABLE` para o padrão". Com três algoritmos, são seis combinações. O laço de fora troca
o `PERFECT`; o de dentro, o algoritmo. O analisador roda com as opções padrão, e o `tail -n 1`
mostra só a última linha do relatório, o veredito:

```bash
for perfect in True False; do
  for alg in backtracker kruskal prim; do
    sed -e 's/^# SEED=42$/SEED=42/' -e "s/^# ALGORITHM=prim$/ALGORITHM=$alg/" \
        -e "s/^PERFECT=False$/PERFECT=$perfect/" config.txt > bonus_alg.txt
    printf '5\n' | .venv/bin/python a_maze_ing.py bonus_alg.txt > /dev/null
    echo "PERFECT=$perfect $alg: $(.venv/bin/python ../maze_analyzer.py maze.txt | tail -n 1)"
  done
done
rm bonus_alg.txt
```

```text
PERFECT=True backtracker: Verdict: PERFECT maze: a single path, no loop -> matches PERFECT=True (this is not a multi-route board for Pac-Man).
PERFECT=True kruskal: Verdict: PERFECT maze: a single path, no loop -> matches PERFECT=True (this is not a multi-route board for Pac-Man).
PERFECT=True prim: Verdict: PERFECT maze: a single path, no loop -> matches PERFECT=True (this is not a multi-route board for Pac-Man).
PERFECT=False backtracker: Verdict: Pac-Man-USABLE: fully connected, corners and centre reachable, 32 independent routes; no real dead-end -> bonus-grade (perfectly braided).
PERFECT=False kruskal: Verdict: Pac-Man-USABLE: fully connected, corners and centre reachable, 63 independent routes; no real dead-end -> bonus-grade (perfectly braided).
PERFECT=False prim: Verdict: Pac-Man-USABLE: fully connected, corners and centre reachable, 67 independent routes; no real dead-end -> bonus-grade (perfectly braided).
```

`PERFECT maze: a single path, no loop -> matches PERFECT=True` é "labirinto perfeito: um único
caminho, sem ciclo, de acordo com `PERFECT=True`". Os tabuleiros de Pac-Man dos três passam também
no bônus do tabuleiro sem becos, e cada um tem uma quantidade diferente de ciclos: 32, 63 e 67
([página 3](./03-varios-algoritmos.md#a-mesma-semente-três-labirintos)).

## A animação

### Ver

Com a animação ligada, sem semente:

```bash
sed 's/^# ANIMATION=True$/ANIMATION=True/' config.txt > bonus_anim.txt
.venv/bin/python a_maze_ing.py bonus_anim.txt
```

As paredes se abrem na tela por pouco mais de um segundo, primeiro o labirinto perfeito, depois as
aberturas do *braiding*, e o menu aparece embaixo do labirinto final. A opção `1` anima a
regeneração; a `5` sai. Depois:

```bash
rm bonus_anim.txt
```

### Contar os quadros

Cada quadro começa com a sequência que limpa a tela, `Ansi.CLEAR`, que termina com `\x1b[2J`
([página 4](./04-a-animacao.md)). Contar quantas linhas da saída têm essa sequência conta os
quadros:

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^# ANIMATION=True$/ANIMATION=True/' config.txt > bonus_anim.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_anim.txt | grep -cF $'\x1b[2J'
rm bonus_anim.txt
```

- `$'\x1b[2J'` é a forma do shell de escrever um texto com o caractere de escape (`\x1b`).
- `grep -c` conta as linhas que contêm o texto, em vez de mostrá-las; o `-F` trata o texto como
  texto fixo, sem que o `[` tenha o sentido especial dos padrões do `grep`.

```text
62
```

62 quadros: as 313 mudanças de parede deste tabuleiro, um quadro a cada 5
([página 4](./04-a-animacao.md#um-objeto-que-se-chama-como-função)).

### O mesmo arquivo, byte a byte

A animação não pode mudar o labirinto. A prova: a mesma semente, uma vez sem animação e outra com,
cada uma gravando o seu arquivo de saída, e os dois arquivos comparados com `cmp -s`. O
`printf '1\n1\n5\n'` responde `1` (regenerar) duas vezes antes de sair, e o arquivo guarda o
**terceiro** labirinto da sequência da semente: a comparação confere também que o sorteador seguiu
igual ao longo das três gerações. O laço repete o teste para os três algoritmos:

```bash
for alg in backtracker kruskal prim; do
  sed -e 's/^# SEED=42$/SEED=42/' -e "s/^# ALGORITHM=prim$/ALGORITHM=$alg/" \
      -e 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=sem_animacao.txt/' config.txt > bonus_sem.txt
  sed -e 's/^# SEED=42$/SEED=42/' -e "s/^# ALGORITHM=prim$/ALGORITHM=$alg/" \
      -e 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=com_animacao.txt/' \
      -e 's/^# ANIMATION=True$/ANIMATION=True/' config.txt > bonus_com.txt
  printf '1\n1\n5\n' | .venv/bin/python a_maze_ing.py bonus_sem.txt > /dev/null
  printf '1\n1\n5\n' | .venv/bin/python a_maze_ing.py bonus_com.txt > /dev/null
  if cmp -s sem_animacao.txt com_animacao.txt; then
    echo "$alg: iguais byte a byte"
  else
    echo "$alg: DIFERENTES"
  fi
done
rm bonus_sem.txt bonus_com.txt sem_animacao.txt com_animacao.txt
```

A execução leva alguns segundos: cada geração animada tem as suas pausas.

```text
backtracker: iguais byte a byte
kruskal: iguais byte a byte
prim: iguais byte a byte
```

A comparação é capaz de falhar: duas sementes diferentes dão arquivos diferentes.

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=semente_42.txt/' config.txt > bonus_42.txt
sed -e 's/^# SEED=42$/SEED=43/' -e 's/^OUTPUT_FILE=maze.txt$/OUTPUT_FILE=semente_43.txt/' config.txt > bonus_43.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_42.txt > /dev/null
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_43.txt > /dev/null
cmp -s semente_42.txt semente_43.txt || echo "42 e 43: diferentes"
rm bonus_42.txt bonus_43.txt semente_42.txt semente_43.txt
```

```text
42 e 43: diferentes
```

## A cor do "42"

### Ver

```bash
sed 's/^# SEED=42$/SEED=42/' config.txt > bonus_cor.txt
.venv/bin/python a_maze_ing.py bonus_cor.txt
```

Digite `4` várias vezes: o "42" passa de cinza para âmbar, roxo, verde-azulado e volta ao cinza. Com
o "42" em âmbar, por exemplo, digite `1`: o labirinto novo aparece com o "42" ainda em âmbar. A
opção `5` sai.

### Conferir na saída

Cada cor de fundo chega ao terminal como uma sequência `48;2;R;G;Bm`, com o vermelho, o verde e o
azul da cor ([parte 10](../10-utilitarios/08-sequencias-ansi.md)). O comando abaixo responde ao
menu `4`, `1`, `4`, `4`, `4` e `5`, grava tudo o que o programa escreve em `sessao.txt` e, com um
trecho de Python, separa os desenhos (cada um termina no título do menu, `=== A-Maze-ing ===`) e
diz qual das quatro cores do "42" aparece em cada um:

```bash
printf '4\n1\n4\n4\n4\n5\n' | .venv/bin/python a_maze_ing.py bonus_cor.txt > sessao.txt
.venv/bin/python - <<'EOF'
from pathlib import Path

colours = {"156;163;175": "grey", "217;119;6": "amber",
           "126;34;206": "purple", "13;148;136": "teal"}
drawings = Path("sessao.txt").read_text().split("=== A-Maze-ing ===")[:-1]
for number, drawing in enumerate(drawings, 1):
    found = [name for rgb, name in colours.items() if f"48;2;{rgb}m" in drawing]
    print(number, found)
EOF
rm bonus_cor.txt sessao.txt
```

- `<<'EOF'` entrega ao Python as linhas seguintes, até o `EOF`, como se fossem um arquivo; o `-`
  diz ao Python para ler o programa daí.
- `split("=== A-Maze-ing ===")` corta a saída em pedaços no título do menu; o último pedaço é o
  que vem depois do último menu, sem desenho, e o `[:-1]` o descarta.

```text
1 ['grey']
2 ['amber']
3 ['amber']
4 ['purple']
5 ['teal']
6 ['grey']
```

Desenho a desenho: o primeiro, cinza; depois do `4`, âmbar; depois do `1`, um labirinto novo, ainda
âmbar; depois dos três `4`, roxo, verde-azulado e de novo cinza.

## Um roteiro para demonstrar

Para mostrar os quatro bônus a alguém, em poucos minutos, na raiz do projeto:

1. **Sem becos.** `make run`, sair com `5`, e
   `.venv/bin/python ../maze_analyzer.py maze.txt --max-dead-ends 0`: o veredito termina com
   `bonus-grade (perfectly braided)`. Para a pergunta "isso vale sempre?", o laço das
   [100 sementes](#em-100-sementes) e o argumento da [página 2](./02-o-tabuleiro-sem-becos.md).
2. **Três algoritmos.** O laço dos [dois modos](#os-três-passam-nos-dois-modos): seis vereditos,
   `PERFECT maze` nos três perfeitos e `Pac-Man-USABLE` nos três tabuleiros. Os
   [quadros da página 3](./03-varios-algoritmos.md) mostram como o Kruskal e o Prim crescem.
3. **Animação.** Rodar com `ANIMATION=True` ([Ver](#ver)) e regenerar com `1`; depois, o laço do
   [mesmo arquivo, byte a byte](#o-mesmo-arquivo-byte-a-byte).
4. **Cores do "42".** Na mesma sessão animada: `4` algumas vezes, `1` para regenerar com a cor
   mantida, `5` para sair.

Os comandos não mudam nenhum arquivo do repositório: as cópias do `config.txt` são apagadas no fim
de cada bloco, e o `maze.txt`, regravado a cada execução, é ignorado pelo Git
([parte 3](../03-ambiente/05-flake8-e-gitignore.md)).
