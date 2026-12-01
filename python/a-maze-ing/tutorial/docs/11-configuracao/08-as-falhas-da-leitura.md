---
sidebar_position: 8
title: As falhas da leitura
---

# As falhas da leitura

Abrir e ler o arquivo de configuração ([página anterior](./07-abrindo-o-arquivo.md)) pode dar
errado: o caminho pode não existir, ser uma pasta ou um arquivo especial do sistema, estar sem
permissão de leitura ou não estar em UTF-8. O enunciado cita "arquivo não encontrado" entre os
erros que precisam virar uma mensagem clara. Cada uma dessas falhas vira uma linha que o usuário
entende.

## Só arquivos comuns

Um caminho nem sempre leva a um **arquivo comum** (*regular file*), o arquivo de texto ou de
dados do dia a dia. Antes de abrir, o `load` confere isso:

```python
# A device such as /dev/zero would be read forever and a FIFO would
# block; a directory gets the same message.
if os.path.exists(path) and not os.path.isfile(path):
    raise ConfigError(
        f"configuration file is not a regular file: {path}")
```

- `os.path.exists(path)` diz se o caminho existe; `os.path.isfile(path)` diz se ele é um arquivo
  comum. O `os` é o módulo da biblioteca padrão que conversa com o sistema operacional, importado
  no topo do arquivo.
- A conferência só vale para um caminho que existe. Um caminho que não existe segue para o `open`,
  que dá a mensagem própria dele, `configuration file not found`.

O comentário cita os dois casos que motivam a regra: "um dispositivo como o `/dev/zero` seria
lido para sempre, e uma FIFO travaria; uma pasta recebe a mesma mensagem".

- O `/dev/zero` é um arquivo especial do Linux e do macOS que entrega bytes zero sem fim. Ele não
  tem quebra de linha nenhuma, e o `readlines()` nunca terminaria a primeira linha.
- Uma **FIFO** (*first in, first out*, "primeiro a entrar, primeiro a sair"), criada com o comando
  `mkfifo`, é um arquivo por onde um programa entrega dados a outro. Abrir uma para ler espera
  até outro programa abri-la para escrever, e o A-Maze-ing ficaria parado, sem mensagem nenhuma.
- Uma pasta não pode ser lida como texto. A mesma mensagem para as três situações é escolha do
  projeto.

## As falhas do sistema viram `ConfigError`

O `open` e o `readlines` levantam exceções do próprio Python quando algo dá errado. O `load` as
captura e levanta um `ConfigError`, a exceção de configuração da
[parte 10](../10-utilitarios/02-a-hierarquia-app-error.md):

```python
try:
    # utf-8-sig drops a leading BOM; text mode turns \r\n and \r
    # into line ends.
    with open(path, encoding="utf-8-sig") as file:
        lines = file.readlines()
except FileNotFoundError:
    raise ConfigError(
        f"configuration file not found: {path}") from None
except UnicodeDecodeError:
    raise ConfigError(
        f"configuration file is not valid UTF-8: {path}") from None
except OSError as error:
    raise ConfigError(f"cannot read configuration file {path}: "
                      f"{error.strerror}") from None
```

| Exceção | Quando | Mensagem |
|---|---|---|
| `FileNotFoundError` | o arquivo não existe | `configuration file not found: nao_existe.txt` |
| `UnicodeDecodeError` | os bytes não formam UTF-8 (um arquivo salvo em Latin-1, por exemplo) | `configuration file is not valid UTF-8: latin1_config.txt` |
| `OSError` | qualquer outra falha do sistema, como a falta de permissão de leitura | `cannot read configuration file fechado_config.txt: Permission denied` |

O `from None` no fim de cada `raise` descarta a exceção original, que a nova mensagem já resume
([página 2](./02-convertendo-um-valor.md)).

### Por que converter

O `main`, a função principal do `a_maze_ing.py`
([parte 14](../14-menu-e-main/07-a-barreira-de-erros.md)), captura `ConfigError` e imprime
`Error: <mensagem>` numa linha. Ele também tem um `except` genérico, o último, que existe para
bugs e imprime `Error: unexpected: ...`. Um `OSError` que escapasse daqui cairia nesse `except`
genérico, como se fosse um defeito do programa. Converter aqui, onde o arquivo é aberto,
garante que todo problema causado pelo usuário saia como uma linha clara.

O `path` vai na mensagem exatamente como o usuário digitou (`config.txt`, `../outro.cfg`), para
ele reconhecer de que arquivo se fala.

### O `try` em volta do `with` inteiro

O `UnicodeDecodeError` não acontece no `open`, e sim no `readlines()`, quando o Python tenta
transformar os bytes em texto. Por isso o `try` cobre a leitura também, e não só a abertura.

### A ordem dos `except`

O Python testa os `except` de cima para baixo e usa o primeiro que combina. `FileNotFoundError`
é uma subclasse ("filha") de `OSError` (todo arquivo não encontrado é uma falha do sistema). Se o
`except OSError` viesse antes, ele capturaria o arquivo inexistente, e a mensagem específica
nunca apareceria. Por isso a ordem vai do mais específico para o mais geral.

`UnicodeDecodeError` não é filha de `OSError` (é um tipo de `ValueError`), então a posição dela
não muda o resultado; fica antes do `OSError` só para manter a leitura do específico para o
geral.

### `strerror` em vez de `str(error)`

```text
str(error)      → [Errno 13] Permission denied: 'fechado_config.txt'
error.strerror  → Permission denied
```

`str(error)` traz o número interno do erro e repete o caminho, que a mensagem já cita.
`strerror` é só a frase do sistema operacional.

O resto do `load`, que separa as linhas em chave e valor, está na
[próxima página](./09-linha-a-linha.md), e o Experimente da
[página 10](./10-o-repositorio-completo.md#experimente) provoca cada uma destas mensagens.
