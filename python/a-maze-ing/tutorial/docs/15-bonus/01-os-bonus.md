---
sidebar_position: 1
title: Os bônus
---

# Os bônus

As partes 1 a 14 constroem a **parte obrigatória**: tudo o que o enunciado exige, sem nada a mais.
Um projeto pode ir além dela com **bônus**, funcionalidades opcionais que contam pontos extras.

## O que conta como bônus

A lista de critérios do projeto (a lista de perguntas usada para conferir uma entrega) impõe três
condições:

- "Os bônus só podem ser considerados se todas as questões anteriores foram bem-sucedidas": um
  bônus só conta quando **toda** a parte obrigatória está certa. Um bônus em cima de uma parte
  obrigatória com defeito não vale nada.
- "Você pode validar até 5 bônus diferentes que funcionem": no máximo cinco, e cada um precisa
  funcionar.
- "Cada bônus deve representar uma quantidade justa de trabalho": trocar uma cor ou acrescentar
  uma mensagem não conta como bônus.

O enunciado sugere três, no capítulo de bônus:

- "Um labirinto padrão (não perfeito) **sem nenhum beco sem saída**: um tabuleiro perfeitamente
  "trançado" (*braided*), de modo que um jogador perseguido nunca fique preso em lugar algum (o
  script de análise fornecido confirma isso com `--max-dead-ends 0`)."
- "Suportar **múltiplos algoritmos** de geração de labirinto."
- "Adicionar **animação** durante a geração do labirinto."

E, no capítulo da representação visual, lista entre as interações do menu uma que é opcional:
"definir cores específicas para exibir o padrão "42"".

## Os quatro bônus deste projeto

O projeto faz os três bônus sugeridos e, por escolha, apresenta a interação opcional das cores do
"42" como quarto bônus.

| Bônus | O que faz | Como se liga | Onde é construído |
|---|---|---|---|
| Tabuleiro sem becos | todo tabuleiro de Pac-Man sai sem nenhum beco sem saída real | sempre ligado com `PERFECT=False` | [parte 8](../08-braider/02-abrir-os-becos.md); explicado na [página 2](./02-o-tabuleiro-sem-becos.md) |
| Três algoritmos | o labirinto perfeito pode ser cavado pelo *recursive backtracker*, por Kruskal ou por Prim | chave `ALGORITHM` | [página 3](./03-varios-algoritmos.md) |
| Animação | o desenho mostra as paredes abrindo enquanto o labirinto é gerado | chave `ANIMATION=True` | [página 4](./04-a-animacao.md) |
| Cores do "42" | o fundo do "42" troca de cor: cinza, âmbar, roxo e verde-azulado | opção `4` do menu | [partes 13](../13-tela/01-o-estado-da-tela.md) e [14](../14-menu-e-main/01-o-laco-do-menu.md); apresentado na [página 5](./05-a-cor-do-42.md) |

A [página 6](./06-validar-os-bonus.md) prova cada um com comandos: o analisador que acompanha o
enunciado, laços por várias sementes e comparações de arquivos byte a byte.

## O que o código ganha

Dois dos bônus já estão prontos ao fim da parte 14: o tabuleiro sem becos é o resultado do
*braiding* da parte 8, e as cores do "42" vêm do `ViewState` e do menu das partes 13 e 14. Os
outros dois acrescentam código:

| Arquivo | Vários algoritmos | Animação |
|---|---|---|
| `mazegen/services/carver.py` | `ALGORITHMS`, `carve` que escolhe, `_kruskal`, `_root`, `_prim` | |
| `mazegen/entities/maze.py` | | `StepListener`, o parâmetro `on_change`, `_changed` |
| `mazegen/generator.py` | o parâmetro `algorithm` | o parâmetro `on_step` de `generate` |
| `mazegen/__init__.py` | a documentação de `algorithm` | a documentação de `on_step` |
| `amazeing/domain/value_objects/maze_config.py` | a chave `ALGORITHM` | a chave `ANIMATION` |
| `amazeing/use_cases/generate_maze.py` | | o parâmetro `on_step` |
| `amazeing/utils/ansi.py` | | `Ansi.CLEAR` |
| `amazeing/ui/animation.py` (novo) | | a classe `Animation` |
| `a_maze_ing.py` | passa `config.algorithm` | cria a `Animation` |
| `config.txt` | o comentário `# ALGORITHM=prim` | o comentário `# ANIMATION=True` |

As duas chaves novas são opcionais, e sem elas o programa se comporta como a versão obrigatória
das partes 1 a 14: com `ALGORITHM` ausente, o algoritmo é o *recursive backtracker*, que sorteia os mesmos números na
mesma ordem, e cada semente gera o mesmo labirinto da versão obrigatória; com `ANIMATION` ausente,
não há animação. Quem roda o `config.txt` do repositório, que traz as duas chaves comentadas, vê o
programa obrigatório.

O README descreve os quatro bônus na seção `Bonus`
([parte 16](../16-fechamento/04-time-bonus-e-recursos.md)).
