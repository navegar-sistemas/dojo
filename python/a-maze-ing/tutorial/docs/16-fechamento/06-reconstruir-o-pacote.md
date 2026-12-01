---
sidebar_position: 6
title: Reconstruir o pacote
---

# Reconstruir o pacote

O enunciado exige que o gerador reutilizável seja entregue como um **pacote Python**: um arquivo
chamado `mazegen-...`, na raiz do repositório, que se instala com `pip install`. Este projeto
entrega dois, `mazegen-1.0.0-py3-none-any.whl` (o *wheel*, pronto para instalar) e
`mazegen-1.0.0.tar.gz` (o *sdist*, os fontes empacotados), criados pelo `make build`
([parte 9](../09-gerador/09-o-pacote.md)). Eles precisam ser gerados de novo **depois** do
README final e dos bônus.

## Por que gerar de novo

O `pyproject.toml` declara `readme = "README.md"`. Ao gerar o pacote, o README inteiro é copiado
para dentro dele, como a descrição longa (no arquivo `METADATA` do wheel e no `PKG-INFO` do
sdist). Um wheel gerado antes do README final carrega o README antigo.

O mesmo vale para qualquer mudança no `mazegen/` depois do último build, como as da parte 15
(os algoritmos de Kruskal e de Prim, o ouvinte `on_step`): o wheel na raiz precisa ter exatamente
o código entregue.

## `make build`

Na raiz do projeto:

```bash
make build
```

A regra `build` do `Makefile` ([parte 9](../09-gerador/09-o-pacote.md)) faz três coisas:

1. apaga a pasta `dist/`, onde ficam os pacotes gerados, para não sobrar nenhum antigo;
2. roda `python -m build`, a ferramenta oficial que gera o sdist e o wheel. Ela trabalha num
   ambiente separado, criado só para isso, onde baixa e instala o `setuptools`, a biblioteca que
   de fato monta o pacote seguindo o `pyproject.toml`;
3. copia os dois arquivos de `dist/` para a raiz do projeto.

A saída lista cada arquivo que entra nos pacotes, uma linha `adding '...'` por arquivo, e termina
com estas duas linhas:

```text
Successfully built mazegen-1.0.0.tar.gz and mazegen-1.0.0-py3-none-any.whl
cp dist/mazegen-*.whl dist/mazegen-*.tar.gz .
```

A primeira é o `build` dizendo que gerou os dois pacotes; a segunda é o `cp` da regra, que o
`make` mostra antes de executar. A saída não pode ter nenhuma linha de `warning` (aviso).

## Conferir o wheel

Um wheel é um arquivo zip com outra extensão. `unzip -Z1` lista os nomes dos arquivos que há
dentro, um por linha, sem extrair nada:

```bash
unzip -Z1 mazegen-1.0.0-py3-none-any.whl
```

```text
mazegen/__init__.py
mazegen/errors.py
mazegen/generator.py
mazegen/py.typed
mazegen/entities/__init__.py
mazegen/entities/maze.py
mazegen/services/__init__.py
mazegen/services/braider.py
mazegen/services/carver.py
mazegen/services/solver.py
mazegen/value_objects/__init__.py
mazegen/value_objects/cell.py
mazegen/value_objects/direction.py
mazegen/value_objects/pattern42.py
mazegen-1.0.0.dist-info/licenses/LICENSE.md
mazegen-1.0.0.dist-info/METADATA
mazegen-1.0.0.dist-info/WHEEL
mazegen-1.0.0.dist-info/top_level.txt
mazegen-1.0.0.dist-info/RECORD
```

Só entrou o `mazegen`, mais a pasta `mazegen-1.0.0.dist-info` com os dados do pacote. Nada de `amazeing/`,
`a_maze_ing.py` ou `config.txt`: a aplicação não faz parte do módulo reutilizável.

Para conferir que o README novo está lá dentro, procure a primeira linha dele no arquivo
`METADATA`, a ficha do pacote:

```bash
unzip -p mazegen-1.0.0-py3-none-any.whl mazegen-1.0.0.dist-info/METADATA | grep -n 'This project'
```

`unzip -p` escreve na tela o conteúdo de um arquivo de dentro do zip, sem extrair nada. O
`grep -n 'This project'` mostra só as linhas que contêm essa palavra, com o número da linha na
frente:

```text
12:*This project has been created as part of the 42 curriculum by macoelho.*
```

As 10 primeiras linhas do `METADATA` são os dados do pacote (nome, versão, autor, licença...), e
a 11 fica em branco, separando os dados da descrição longa. A cópia do README começa na linha 12,
com a frase exigida pelo enunciado e o seu login.

A lista de critérios pede também para reconstruir o pacote a partir dos fontes, num ambiente
separado, e testá-lo com o programa: o roteiro completo está em
[O roteiro da reconstrução](./09-o-roteiro-da-reconstrucao.md).
