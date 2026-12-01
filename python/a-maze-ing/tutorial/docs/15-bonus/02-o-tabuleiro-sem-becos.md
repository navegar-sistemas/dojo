---
sidebar_position: 2
title: O tabuleiro sem becos
---

# O tabuleiro sem becos

Num jogo como o Pac-Man, o jogador foge de fantasmas por corredores. Um **beco sem saída**, uma
célula com uma única passagem, é uma armadilha: quem entra só sai por onde veio, e o fantasma que
vem atrás fecha essa saída. A regra obrigatória do modo Pac-Man (`PERFECT=False`, o padrão) diz
que "becos sem saída devem ser raros (um ou dois são tolerados); um tabuleiro sem nenhum beco sem
saída é o ideal e é recompensado como bônus". Este projeto entrega o ideal em todo tabuleiro, com
qualquer semente e qualquer algoritmo, sem nenhum código além do da parte 8.

## Trançar: o que quer dizer "perfectly braided"

O tabuleiro de Pac-Man nasce de um labirinto perfeito, aquele em que existe um único caminho
entre duas células quaisquer ([parte 1](../01-o-problema/06-perfeito-e-pac-man.md)). O gerador
abre algumas paredes dele, criando **ciclos**: rotas alternativas que voltam ao mesmo lugar. Esse
processo se chama *braiding*, "trançar": os corredores, que eram galhos separados, passam a se
cruzar como os fios de uma trança ([parte 8](../08-braider/02-abrir-os-becos.md)).

Um tabuleiro **perfeitamente trançado** (*perfectly braided*) é o caso extremo, o do bônus: nele
não sobra nenhum beco real.

## Beco real e beco cercado pelo "42"

Nem todo beco pode ser desfeito ([parte 8](../08-braider/01-becos-sem-saida.md)):

- um beco é **cercado** quando todas as suas paredes fechadas dão para a borda da grade ou para
  células do "42", as 18 células totalmente fechadas que desenham o número no meio do labirinto.
  Abrir qualquer uma dessas paredes abriria o lado de fora da grade ou uma célula que precisa
  ficar fechada;
- um beco é **real** quando pelo menos uma parede fechada dá para uma célula livre: uma parede que
  pode ser aberta. É esse que o bônus proíbe.

Com o "42" desenhado, as únicas células cercadas são as duas que ficam dentro das curvas do "2",
fechadas pelo "42" em três lados. Elas não contam: o enunciado descreve o tabuleiro jogável como
"sem becos sem saída além do padrão "42"", e o `maze_analyzer.py`, o programa que acompanha o
enunciado e confere o arquivo de saída, conta esses becos à parte e os tolera
([página 5](./05-validar-os-bonus.md)).

## Perfeito e Pac-Man, lado a lado

A figura abaixo é o labirinto do `config.txt` do repositório (20x15, entrada `0,0`, saída
`19,14`) com `PERFECT=True` e `SEED=42`. Nas duas figuras, laranja é beco real, amarelo é beco cercado pelo
"42", cinza é célula do "42", magenta é a entrada e vermelho, a saída.

![Labirinto perfeito 20 por 15 com 32 becos reais em laranja e 2 cercados pelo 42 em amarelo](/img/bonus/perfeito-20x15.svg)

Um labirinto perfeito é uma **árvore**: os corredores se ramificam como galhos, sem nunca voltar
a se encontrar, e cada galho termina num beco. São 32 becos reais.

O mesmo config com `PERFECT=False`, o padrão:

![Tabuleiro Pac-Man 20 por 15 sem becos reais e com 2 cercados pelo 42 em amarelo](/img/bonus/pacman-20x15.svg)

Nenhum laranja. Os dois amarelos são as células `11,6` e `11,8`, dentro das curvas do "2": cada
uma tem o "42" em três lados e uma única passagem para fora.

## Por que nenhum beco sobra

O *braiding* tem dois passos ([parte 8](../08-braider/02-abrir-os-becos.md)): (a) abrir uma
parede em cada beco real; (b) abrir paredes extras até haver 2 ciclos. Os dois respeitam outra
regra obrigatória, a de que nenhum bloco de 3x3 células pode ficar todo aberto, sem nenhuma parede
por dentro. A garantia de zero becos sai de quatro fatos, provados na
[parte 8](../08-braider/04-a-regra-do-3x3.md):

1. **Todo beco real tem uma parede para abrir.** Por definição, ele tem pelo menos uma parede
   fechada voltada para uma célula livre; `maze.closed_sides(cell)` lista essas paredes, e o
   passo (a) sorteia uma delas. Abrir uma parede só **aumenta** o número de passagens das duas
   células, então nenhuma abertura cria um beco novo.
2. **Quando uma abertura completa um 3x3 todo aberto, o beco é um canto desse bloco.** Num bloco
   3x3 todo aberto, cada célula tem passagem para todas as vizinhas de dentro do bloco: 2 num
   canto, 3 no meio de um lado, 4 no centro. O beco acabou de ganhar sua segunda passagem, então
   tem exatamente 2: só pode ser um canto.
3. **A parede que o passo (a) fecha para desfazer o 3x3 não cria beco.** Ele fecha a parede entre
   o **centro** do bloco e a célula **ao norte** do centro. Nenhuma das duas é canto, então o beco
   continua com as suas 2 passagens. O centro tinha 4 e fica com 3; a célula ao norte tinha pelo
   menos 3 e fica com pelo menos 2. O bloco continua ligado por dentro sem essa parede, e o
   labirinto continua conexo.
4. **O passo (b) nunca completa um 3x3.** Para uma abertura completar um bloco, as outras 11
   paredes de dentro dele já teriam de estar abertas: 9 células ligadas por 11 passagens formam
   11 − 9 + 1 = 3 ciclos ([parte 5](../05-maze/07-contar-ciclos.md)), e o labirinto inteiro
   teria pelo menos esses 3. Mas o passo (b) só abre paredes enquanto o labirinto tem menos de 2
   ciclos.

Nada disso depende do algoritmo que cavou o labirinto perfeito: o *braiding* recebe qualquer
árvore e devolve um tabuleiro com 0 becos reais, pelo menos 2 ciclos e nenhum 3x3 aberto. Por
isso o gerador nunca falha nem precisa tentar de novo ([parte 9](../09-gerador/04-generate.md)), e
o bônus vale também para os algoritmos de Kruskal e de Prim da
[próxima página](./03-varios-algoritmos.md).

## Não há chave para ligar

O bônus é o comportamento do modo padrão: `PERFECT=False` gera o tabuleiro sem becos, e
`PERFECT=True` gera o labirinto perfeito, com todos os seus becos. A
[página 5](./05-validar-os-bonus.md) confirma o resultado com o analisador, para cada algoritmo e
para 100 sementes.
