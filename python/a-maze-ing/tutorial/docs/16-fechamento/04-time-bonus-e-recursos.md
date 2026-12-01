---
sidebar_position: 4
title: Time, bônus e recursos
---

# Time, bônus e recursos

As três últimas seções do README contam como o projeto foi feito, o que ele tem a mais e onde
aprender sobre o assunto. São as mais pessoais: o texto delas é **seu**, não do tutorial. O
[README de referência](./05-o-readme-completo.md) mostra o formato; troque cada frase pela sua
experiência.

## Team and project management

O enunciado pede quatro respostas sobre a equipe e a gestão do projeto, e a seção dá um tópico
para cada:

| Tópico | O que o enunciado pede | O que escrever |
|---|---|---|
| **Team** | o papel de cada membro da equipe | quem fez o quê; se fez sozinho, diga que fez tudo |
| **Planning** | o planejamento previsto e como ele mudou até o fim | a ordem em que você construiu as peças e o que mudou no caminho |
| **What worked well** / **What could improve** | o que funcionou bem e o que poderia melhorar | decisões concretas, não adjetivos |
| **Tools** | as ferramentas usadas | linguagem, ambiente, verificadores de código, controle de versão, scripts |

"What could improve" pede honestidade técnica. O README de referência aponta uma melhoria
concreta: a animação redesenha o labirinto inteiro a cada quadro, quando bastaria redesenhar as
células que mudaram desde o quadro anterior; com isso, labirintos grandes poderiam ter mais
quadros ([parte 15](../15-bonus/04-a-animacao.md)). Um ponto assim mostra que você conhece o
próprio código; uma frase genérica ("o código poderia ser melhor") não mostra nada.

Se você seguiu este tutorial, a ordem das partes 3 a 16 é um planejamento real para descrever:
ambiente, valores básicos (coordenada, direção, "42"), a grade de paredes, os três algoritmos
(cavar, achar o caminho, trançar), o gerador público, os utilitários, a configuração, a geração
com o arquivo de saída, o desenho, o menu, os bônus por cima da parte obrigatória pronta e o
fechamento. O `Planning` do README de referência termina dizendo exatamente isso: os bônus vieram
depois da parte obrigatória completa, sobre as mesmas camadas.

## Bonus

O enunciado diz que, se o projeto tem funcionalidades além da parte obrigatória, o README as
descreve. Este projeto tem três bônus ([parte 15](../15-bonus/01-os-bonus.md)), e a seção abre
com uma frase que diz quantos são e de onde vêm, `Three bonuses of the subject` ("três bônus do
enunciado"), seguida de um tópico para cada um:

- **No dead end**: todo tabuleiro de Pac-Man (`PERFECT=False`, o padrão) sai perfeitamente
  trançado, sem nenhum beco real; só as 2 células cercadas pelo "42" têm uma única passagem, e o
  analisador não as conta ([parte 15](../15-bonus/02-o-tabuleiro-sem-becos.md)). O tópico traz o
  comando do `maze_analyzer.py`, o programa que acompanha o enunciado e confere o arquivo de
  saída, com a opção `--max-dead-ends 0` ("no máximo 0 becos"), e o começo e o fim do veredito
  exatamente como o analisador os imprime. O comando vale para qualquer algoritmo.
- **Three algorithms**: os três valores de `ALGORITHM`; com a mesma semente, cada um gera um
  labirinto diferente, e cada um passa no analisador nos dois modos, `PERFECT maze` e
  `Pac-Man-USABLE` ([parte 15](../15-bonus/03-varios-algoritmos.md)).
- **Animation**: `ANIMATION=True` desenha o labirinto em construção a cada tantas mudanças de
  parede (cerca de 60 quadros num labirinto 20x15) antes do labirinto final. A animação só lê a
  grade: com a mesma `SEED`, o arquivo de saída é igual byte a byte com e sem animação
  ([parte 15](../15-bonus/04-a-animacao.md)).

Cada tópico diz **o que faz**, **como se liga** e **o que confere** que funciona: o do tabuleiro
sem becos com o comando do analisador, os outros dois com o resultado que se observa. Quem lê o
README consegue ver cada bônus funcionando sem abrir o código. Os comandos completos de cada
conferência, com a saída de cada um, estão na [parte 15](../15-bonus/05-validar-os-bonus.md).

Depois da lista, um parágrafo diz o que é a opção `4` do menu, que troca o fundo do "42" por
cinza, âmbar, roxo e verde-azulado: a interação opcional do capítulo do enunciado sobre a
representação visual (`specific colours for the "42"`, "cores específicas para o "42""), e não
um bônus. Quem vê a opção na
tabela do menu poderia contá-la como bônus; o parágrafo desfaz a dúvida.

Se você não fez nenhum bônus, a seção pode ser omitida. Se fez outros, cada um entra aqui, com o
que faz, como ativar e como conferir.

## Resources

O enunciado pede duas coisas nesta seção.

**Referências clássicas.** Livros, artigos e documentação sobre o assunto, cada um com título e
link. O critério é ajudar quem quer aprender mais. O README de referência lista:

- o livro *Mazes for Programmers*, de Jamis Buck, e o artigo dele sobre o *recursive
  backtracker*;
- as páginas da Wikipedia sobre algoritmos de geração de labirintos, busca em largura, códigos
  ANSI (as sequências de cor do terminal) e caracteres de caixa (os que desenham as paredes);
- a documentação do módulo `random` do Python;
- a PEP 257 (a convenção das docstrings) e o guia de estilo do Google, que define o formato das
  docstrings do projeto;
- o guia oficial de empacotamento do Python e a PEP 639 (como declarar a licença no
  `pyproject.toml`);
- o texto da licença MIT.

Liste o que **você** leu.

**Uso de IA.** O enunciado pede que o README diga para quais tarefas a inteligência artificial
foi usada e quais partes do projeto ela afetou. Uma subseção `### AI usage` com uma tabela de
duas colunas resolve:

```markdown
| Task | Files or parts affected |
|---|---|
| explaining `mypy --strict` messages | `mazegen/` and `amazeing/` type hints |
```

- Uma linha por tarefa, começando pelo verbo do que a IA fez: revisar, sugerir, explicar, gerar,
  rascunhar. O README de referência tem quatro; a última, `drafting the bonuses and the proof that
  the braiding leaves no dead end`, cobre os bônus e aponta os arquivos que eles tocam:
  `mazegen/services/`, `mazegen/entities/maze.py` e `amazeing/ui/`.
- A coluna da direita nomeia arquivos ou partes do projeto, e não "o projeto todo".
- Se você não usou IA, escreva isso numa frase.

A regra por trás está no capítulo do enunciado sobre IA: ela pode ajudar, mas só entra no projeto
o que você entende por completo e pelo que pode responder. Um dos exemplos do próprio enunciado é
o de quem cola no projeto uma função inteira escrita pela IA e depois não consegue explicar o que
ela faz nem por quê. A frase final do README de referência ("Every line of the project was
reviewed and can be explained by its author", "cada linha foi revisada e pode ser explicada pelo
autor") diz exatamente isso, e só deve ficar lá se for verdade.
