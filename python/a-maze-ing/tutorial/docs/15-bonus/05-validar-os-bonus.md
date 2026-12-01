---
sidebar_position: 5
title: Validar os bônus
---

# Validar os bônus

Um bônus só conta se funciona, e afirmar que funciona não basta: cada um precisa ser mostrado.
Os três bônus deste projeto se conferem com comandos que qualquer pessoa pode repetir: o
analisador que acompanha o enunciado para os becos e os algoritmos, e a comparação de arquivos
byte a byte para a animação.

## Antes de começar

Todos os comandos rodam na **raiz do projeto**, com o ambiente virtual `.venv` criado pelo
`make install` ([parte 3](../03-ambiente/01-o-ambiente-virtual.md)), e com o `maze_analyzer.py`,
o analisador que acompanha o enunciado, na pasta acima da raiz do projeto, chamado como
`../maze_analyzer.py`. O que ele é, as opções dele e a leitura do relatório linha a linha estão
na [parte 14](../14-menu-e-main/11-validar-com-o-analyzer.md).

Para o bônus do tabuleiro sem becos importa a opção `--max-dead-ends N`: quantos becos **reais**
o analisador tolera, com `2` como padrão. Os becos cercados pelo "42", que não podem ser abertos
([página 2](./02-o-tabuleiro-sem-becos.md)), nunca contam. Sem a opção, o analisador confere a
regra obrigatória do modo Pac-Man; com `--max-dead-ends 0`, confere o bônus.

O analisador termina com o código de saída 0 sempre que consegue ler o arquivo, qualquer que seja
o veredito. Por isso os laços abaixo procuram o veredito no texto do relatório, e não no código de
saída.

### Cópias do `config.txt`

O `config.txt` do repositório tem `# SEED=42`, `# ALGORITHM=prim` e `# ANIMATION=True`
comentadas. Os comandos abaixo nunca o editam: cada um faz uma **cópia** com as linhas que
precisa ligadas, roda o programa com a cópia e a apaga. A cópia é feita pelo `sed`:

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

## O tabuleiro sem becos

### O veredito do bônus

Um tabuleiro de Pac-Man com o `config.txt` do repositório, `SEED=42` e o algoritmo padrão,
conferido com `--max-dead-ends 0`:

```bash
sed 's/^# SEED=42$/SEED=42/' config.txt > bonus_seed.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_seed.txt > /dev/null
.venv/bin/python ../maze_analyzer.py maze.txt --max-dead-ends 0
rm bonus_seed.txt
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

Duas linhas dizem respeito ao bônus:

- `Dead-ends: 0 real + 2 enclosed by the '42' (tolerated)`: 0 becos reais, e os 2 becos cercados
  pelo "42", tolerados. São as células `11,6` e `11,8` da [página 2](./02-o-tabuleiro-sem-becos.md).
- O veredito começa com `Pac-Man-USABLE` ("utilizável como Pac-Man") e termina com
  `no real dead-end -> bonus-grade (perfectly braided)` ("nenhum beco real: nível de bônus,
  perfeitamente trançado"). A lista de critérios pede exatamente isso: com `--max-dead-ends 0`,
  "o veredito deve continuar `Pac-Man-USABLE` e reportá-lo como `bonus-grade`".

Os 32 ciclos da linha `Independent loops` são os 32 becos reais do labirinto perfeito desta
semente ([página 2](./02-o-tabuleiro-sem-becos.md)): nenhum é vizinho de outro, o *braiding* abriu
uma parede em cada um, e cada abertura liga duas células que já estavam ligadas, criando
exatamente um ciclo ([parte 5](../05-maze/07-contar-ciclos.md)).

### Com um beco real

O veredito muda quando sobra um beco. O trecho abaixo copia o `maze.txt` do bloco anterior para
`beco.txt` com a parede entre as células `1,0` e `2,0` fechada nas duas células, e passa a cópia
pelo analisador com as opções padrão e com `--max-dead-ends 0`:

```bash
.venv/bin/python - <<'EOF'
from pathlib import Path

lines = Path("maze.txt").read_text().split("\n")
row = [int(digit, 16) for digit in lines[0]]
row[1] |= 2
row[2] |= 8
lines[0] = "".join(format(walls, "x") for walls in row)
Path("beco.txt").write_text("\n".join(lines))
EOF
.venv/bin/python ../maze_analyzer.py beco.txt | tail -n 1
.venv/bin/python ../maze_analyzer.py beco.txt --max-dead-ends 0 | tail -n 1
rm beco.txt
```

- `lines[0]` é a primeira linha da grade, a de `y = 0`, e `row` a transforma numa lista de
  números, um por célula: `int(digit, 16)` lê um dígito hexadecimal.
- `row[1] |= 2` liga o bit do Leste (2) da célula `1,0`, e `row[2] |= 8`, o bit do Oeste (8) da
  `2,0`: é a mesma parede vista dos dois lados, e o arquivo continua coerente. A `2,0` tinha o
  Norte e o Leste fechados; com o Oeste, fica com uma única passagem, para o Sul.
- `format(walls, "x")` escreve cada número de volta como um dígito hexadecimal.
- O `tail -n 1` mostra só a última linha do relatório, o veredito.

```text
Verdict: Pac-Man-USABLE: fully connected, corners and centre reachable, 31 independent routes; 1 real dead-end(s) within tolerance (0 would be bonus-grade).
Verdict: Not Pac-Man-ready: 1 real dead-ends (at most 0 tolerated) - too many traps for a chased player.
```

- Com as opções padrão, o tabuleiro continua utilizável, mas o fim do veredito vira
  `1 real dead-end(s) within tolerance (0 would be bonus-grade)` ("1 beco real, dentro da
  tolerância; 0 seria nível de bônus"). A parede fechada desfez um dos ciclos: 31.
- Com `--max-dead-ends 0`, a tolerância passa a ser zero, e o veredito inteiro vira
  `Not Pac-Man-ready` ("não serve como Pac-Man: armadilhas demais para um jogador perseguido").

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

São 300 execuções do programa e 300 do analisador, e o laço leva algumas dezenas de segundos. A
saída:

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
regeneração; a `5` sai. Depois de sair, apague a cópia:

```bash
rm bonus_anim.txt
```

### Contar os quadros

Cada quadro começa com a sequência que limpa a tela, `Ansi.CLEAR`, que contém `\x1b[2J`
([página 4](./04-a-animacao.md#limpar-a-tela-o-ansiclear-do-menu)). O menu escreve a mesma
sequência antes de desenhar o labirinto final. Contar quantas linhas da saída têm essa sequência
conta os quadros, mais esse desenho final:

```bash
sed -e 's/^# SEED=42$/SEED=42/' -e 's/^# ANIMATION=True$/ANIMATION=True/' config.txt > bonus_anim.txt
printf '5\n' | .venv/bin/python a_maze_ing.py bonus_anim.txt | grep -cF $'\x1b[2J'
rm bonus_anim.txt
```

- `$'\x1b[2J'` é a forma do shell de escrever um texto com o caractere de escape (`\x1b`).
- `grep -c` conta as linhas que contêm o texto, em vez de mostrá-las; o `-F` trata o texto como
  texto fixo, sem que o `[` tenha o sentido especial dos padrões do `grep`.

```text
63
```

63 linhas: os 62 quadros das 313 mudanças de parede deste tabuleiro, um quadro a cada 5
([página 4](./04-a-animacao.md#um-objeto-que-se-chama-como-função)), mais o desenho do labirinto
final feito pelo menu.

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

São nove gerações animadas, cada uma com cerca de 60 pausas de 0,02 s, e o laço leva mais de dez
segundos:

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

## Um roteiro para demonstrar

Para mostrar os três bônus a alguém, em poucos minutos, na raiz do projeto:

1. **Sem becos.** `make run`, sair com `5`, e
   `.venv/bin/python ../maze_analyzer.py maze.txt --max-dead-ends 0`: o veredito termina com
   `bonus-grade (perfectly braided)`. Para a pergunta "isso vale sempre?", o laço das
   [100 sementes](#em-100-sementes) e o argumento da [página 2](./02-o-tabuleiro-sem-becos.md).
2. **Três algoritmos.** O laço dos [dois modos](#os-três-passam-nos-dois-modos): seis vereditos,
   `PERFECT maze` nos três perfeitos e `Pac-Man-USABLE` nos três tabuleiros. Os
   [quadros da página 3](./03-varios-algoritmos.md) mostram como o Kruskal e o Prim crescem.
3. **Animação.** Rodar com `ANIMATION=True` ([Ver](#ver)) e regenerar com `1`; depois, o laço do
   [mesmo arquivo, byte a byte](#o-mesmo-arquivo-byte-a-byte).

Os comandos não mudam nenhum arquivo do repositório. As cópias do `config.txt` são apagadas pelo
próprio bloco ou, depois de uma sessão interativa, pelo bloco seguinte; o `maze.txt`, regravado a
cada execução, é ignorado pelo Git ([parte 3](../03-ambiente/07-flake8-e-gitignore.md)).
