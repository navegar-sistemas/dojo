---
sidebar_position: 9
title: O roteiro da reconstrução
---

# O roteiro da reconstrução

O pacote `mazegen` não vale só por estar na raiz do repositório: ele precisa poder ser
reconstruído a partir dos fontes e instalado num ambiente separado, onde o programa roda com ele.
Fazer esse roteiro antes de entregar garante que ele funciona.

## O teste

O enunciado exige que o repositório tenha tudo o que é preciso para, "em um virtualenv ou
equivalente, instalar as ferramentas necessárias e reconstruir o pacote a partir dos seus
fontes". A lista de critérios do projeto detalha o teste: reconstruir o pacote num ambiente
virtual; depois, num **outro** ambiente virtual, instalar o pacote recém-criado e testá-lo com o
`a_maze_ing.py` e o seu arquivo de configuração.

Um **ambiente virtual** (*virtualenv*, ou *venv*) é uma pasta com um Python e as bibliotecas de
um projeto só, separados do resto do computador
([parte 3](../03-ambiente/01-o-ambiente-virtual.md)). Usar dois, um para construir e outro para
usar, prova que o pacote funciona sozinho: o segundo ambiente nunca viu os fontes do `mazegen`.

O roteiro roda numa cópia limpa do repositório: o clone `entrega` feito com `git clone` em
[Enviar e conferir](./08-enviar-e-conferir.md). Dentro da pasta `entrega`:

```bash
A="$PWD/../maze_analyzer.py"
T=$(mktemp -d)
python3 -m venv "$T/build"
"$T/build/bin/python" -m pip install --no-cache-dir build
"$T/build/bin/python" -m build
python3 -m venv "$T/use"
"$T/use/bin/python" -m pip install --no-cache-dir dist/mazegen-1.0.0-py3-none-any.whl
mkdir "$T/run"
cp -R a_maze_ing.py amazeing config.txt "$T/run/"
cd "$T/run"
printf '5\n' | "$T/use/bin/python" a_maze_ing.py config.txt
"$T/use/bin/python" "$A" maze.txt | tail -n 1
"$T/use/bin/python" -c 'import mazegen; print(mazegen.__file__)'
cd -
rm -rf "$T"
```

Linha por linha:

1. Guarda na variável `A` o caminho do `maze_analyzer.py`, o verificador que vem com o enunciado.
   Ele fica na pasta acima do projeto ([parte 14](../14-menu-e-main/11-validar-com-o-analyzer.md)),
   que é também a pasta acima do clone `entrega`. O `$PWD` é a pasta atual, escrita por
   extenso: guardar o caminho agora deixa usá-lo depois do `cd`.
2. `mktemp -d` cria uma pasta temporária vazia e imprime o caminho dela; `T=$(...)` guarda esse
   caminho na variável `T`. Daqui em diante, `"$T"` é essa pasta.
3. `python3 -m venv "$T/build"` cria o primeiro ambiente virtual, `build`.
4. Instala nele a ferramenta `build`. O `"$T/build/bin/python"` é o Python desse ambiente:
   chamá-lo pelo caminho dispensa "ativar" o ambiente. O `--no-cache-dir` faz o `pip` baixar sem
   usar nem gravar o cache de downloads da sua pasta pessoal, como o `make install` também faz
   ([parte 3](../03-ambiente/03-makefile-instalar-e-rodar.md)).
5. `python -m build` lê o `pyproject.toml` da pasta atual (o clone) e gera o wheel e o sdist em
   `dist/`.
6. Cria o segundo ambiente, `use`.
7. Instala nele o wheel recém-gerado, com `pip install`.
8. Cria a pasta `run`, onde o programa vai rodar.
9. Copia para ela o programa (`a_maze_ing.py`), a pasta da aplicação (`amazeing/`) e o
   `config.txt`; o `-R` do `cp` copia pastas com tudo o que há dentro. A pasta `mazegen/`
   **não** vai.
10. Entra na pasta `run`.
11. Roda o programa com o Python do ambiente `use`. O `printf '5\n' |` entrega ao menu a resposta
    `5`, como se alguém a digitasse: o labirinto aparece, e a opção `5` sai.
12. Roda o verificador sobre o `maze.txt` que o programa acabou de gravar; o `tail -n 1` mostra
    só a última linha, o veredito.
13. Mostra de onde o `import mazegen` veio.
14. `cd -` volta para a pasta anterior (o clone `entrega`) e imprime o caminho dela.
15. `rm -rf "$T"` apaga a pasta temporária com os dois ambientes.

A linha 13 imprime um caminho dentro do ambiente `use` (no terminal, o `$T` aparece trocado pelo
caminho real da pasta temporária):

```text
$T/use/lib/python3.15/site-packages/mazegen/__init__.py
```

Logo depois, o `cd -` da linha 14 imprime o caminho do clone. O `site-packages` é a pasta do
ambiente virtual onde o `pip` instala os pacotes; o `python3.15` muda conforme a versão do
Python. Como a pasta `run` não tem `mazegen/`, o programa só funciona
porque o wheel foi instalado no ambiente `use`.

```mermaid
flowchart LR
    A["fontes do clone<br/>pyproject.toml, mazegen/,<br/>README.md, LICENSE.md"] -->|"venv build:<br/>python -m build"| B["dist/mazegen-1.0.0-py3-none-any.whl"]
    B -->|"venv use:<br/>pip install"| C["site-packages/mazegen"]
    D["pasta run:<br/>a_maze_ing.py, amazeing/,<br/>config.txt"] -->|"import mazegen"| C
```

O que pode dar errado:

- **Python antigo.** O `python3` precisa ser 3.10 ou mais novo. Com um Python anterior, o
  `pip install` recusa o wheel com `requires a different Python`, porque o `pyproject.toml`
  declara `requires-python = ">=3.10"`.
- **Faltou a aplicação.** A pasta `amazeing/` precisa ir junto com o script, porque a aplicação
  não está no pacote. Sem ela, o programa termina com uma linha que começa com
  `ModuleNotFoundError: No module named 'amazeing'`, antes mesmo de o `main` começar.

O mesmo roteiro funciona com `dist/mazegen-1.0.0.tar.gz` no lugar do wheel: o `pip` monta o
wheel a partir do sdist e o instala.

A linha 12 mostra o veredito do verificador sobre o `maze.txt` gravado em `$T/run`; ele começa
com `Verdict: Pac-Man-USABLE`, porque o `config.txt` pede `PERFECT=False`. No terminal, ele sai
na mesma linha do prompt `Choice? (1-5): `: a resposta `5` veio pelo `printf`, e ninguém a
digitou para o terminal mostrar a quebra de linha
([parte 14](../14-menu-e-main/11-validar-com-o-analyzer.md) explica o relatório). O veredito
termina com `no real dead-end -> bonus-grade (perfectly braided).`: o bônus do tabuleiro sem
becos vale também com o pacote instalado.

## Limpar

O build deixa as pastas `dist/` e `mazegen.egg-info/` dentro do clone `entrega`, não no seu
projeto. A pasta temporária `$T` já foi apagada no fim do bloco. Terminado o roteiro, apague o
clone inteiro, a partir da pasta onde ele foi criado:

```bash
rm -rf entrega
```
