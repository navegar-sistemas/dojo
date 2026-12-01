---
sidebar_position: 4
title: fullmatch e o limite de dígitos
---

# fullmatch e o limite de dígitos

A expressão regular `_INTEGER` da [página anterior](./03-inteiros-sem-surpresa.md) descreve a
forma de um inteiro aceito, mas ainda falta usá-la direito e tratar o caso dos textos gigantes,
que o `int()` recusa com uma mensagem enorme. As duas coisas ficam no método `to_int` do
`ValueParser`: a conferência do texto inteiro, o limite de dígitos e o que a exceção carrega.

## `fullmatch`: o texto inteiro

```python
if not _INTEGER.fullmatch(value):
    raise ValueError(value)
```

`_INTEGER.fullmatch(value)` confere o texto `value` com o padrão já preparado por `re.compile`. Ele
só aceita se o **texto inteiro** tiver a forma do padrão; quando não tem, devolve `None`, que
conta como falso, e o `not` transforma isso no caso de erro. Os outros dois métodos do `re`
aceitariam pedaços:

| Texto | `match` (só o começo) | `search` (em qualquer lugar) | `fullmatch` (tudo) |
|---|---|---|---|
| `20` | casa | casa | casa |
| `20abc` | casa | casa | **não casa** |
| `abc20` | não casa | casa | **não casa** |
| `2.5` | casa (o `2`) | casa | **não casa** |

Quando o texto não serve, o conversor levanta (lança) `ValueError(value)`, a exceção do Python
para "valor com formato errado".

## O limite de dígitos

`MAX_DIGITS` é um **atributo de classe**: uma variável escrita no corpo da classe, fora de
qualquer método. Ela pertence à classe, e não a um objeto, e se lê pelo nome da classe:
`ValueParser.MAX_DIGITS`.

```python
class ValueParser:
    ...

    # CPython refuses int() above 4300 digits; 18 digits hold every size
    # and every seed below 10**18.
    MAX_DIGITS = 18
```

(O `...` marca a docstring da classe, omitida aqui.) Por ser uma constante, o nome vai em
maiúsculas.

CPython é o nome do Python "oficial", o que se instala do python.org. Ele se recusa a converter
textos com mais de 4300 dígitos ([página anterior](./03-inteiros-sem-surpresa.md)). Nenhum valor
válido chega perto disso: `WIDTH` e `HEIGHT` vão até 100, e uma `SEED` de 18 dígitos chega a quase
um quintilhão. O limite de 18 é escolha do projeto, bem abaixo dos 4300:

```python
if len(value.lstrip("+-")) > ValueParser.MAX_DIGITS:
    raise OverflowError(value)
return int(value)
```

- `lstrip("+-")` tira o sinal do começo. O que sobra são **todos** os dígitos do texto, zeros à
  esquerda incluídos: `+007` conta 3, e `000000000000000000000000000005`, com 30 dígitos, é
  recusado, embora valha 5.
- A conta vem **antes** do `int()`: um texto de 100 000 dígitos nunca chega a ser convertido.
- A exceção é outra, `OverflowError` ("número grande demais"), para quem chama poder escrever
  uma mensagem curta, sem repetir o valor: `WIDTH has more than 18 digits`.

### Os zeros à esquerda contam

O limite do `int()` conta os zeros à esquerda: `"0" * 4300 + "20"`, o texto `0` repetido 4300
vezes seguido de `20`, vale 20, mas tem 4302 dígitos, e o `int()` o recusa:

```bash
.venv/bin/python -c 'int("0" * 4300 + "20")' 2>&1 | tail -n 1
```

```text
ValueError: Exceeds the limit (4300 digits) for integer string conversion: value has 4302 digits; use sys.set_int_max_str_digits() to increase the limit
```

Se o `MAX_DIGITS` ignorasse os zeros, esse texto teria 2 dígitos que contam, passaria pelo
limite e chegaria ao `int()`, que levantaria esse `ValueError`. O `MazeConfig` o leria como
formato errado e diria `WIDTH must be an integer, got '000...20'`, com os 4302 caracteres: uma
mensagem falsa, porque o texto é um inteiro, e do tamanho que o limite existe para evitar.
Contando todos os dígitos, o texto para no limite, com a mensagem curta.

Chegando ao `int(value)`, o texto já tem só dígitos de 0 a 9, sem espaços, e é curto: o `int()`
só faz a conta.

## A exceção leva o texto, não a frase

`raise ValueError(value)` não diz "WIDTH must be an integer": o `ValueParser` não sabe qual chave
do arquivo está convertendo. Ele só diz "este texto não serve". Quem sabe a chave é o
`MazeConfig`, que captura a exceção e escreve a mensagem final
([parte 11](../11-configuracao/02-convertendo-um-valor.md)).

O arquivo completo do `ValueParser`, com o `to_int` montado, está no fim da
[página 6](./06-booleanos-e-coordenadas.md), junto com um exemplo que o roda. Antes, a
[próxima página](./05-booleanos.md) escreve o conversor de booleanos.
