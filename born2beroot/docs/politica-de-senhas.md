# Configurar a política de senhas

O projeto exige uma política de senhas forte, com dois grupos de regras:

- **prazos**: a senha expira a cada 30 dias, só pode ser trocada de novo depois
  de 2 dias, e o usuário é avisado 7 dias antes de ela expirar;
- **força**: pelo menos 10 caracteres, com uma letra maiúscula, uma minúscula e
  um número; no máximo 3 caracteres iguais seguidos; sem o nome do usuário
  dentro; pelo menos 7 caracteres que não estavam na senha anterior (regra que
  não vale para o `root`); e a senha do `root` também segue a política.

Depois de configurar, todas as senhas da máquina, inclusive a do `root`,
precisam ser trocadas, para que todas sigam a política.

Os prazos ficam em dois lugares: no `/etc/login.defs`, que vale para os
usuários criados daqui em diante, e no registro de cada usuário que já existe,
alterado com o `chage`. A força é conferida pelo módulo `pam_pwquality` no
momento em que a senha é trocada.

## 1. Os prazos para os usuários novos: `/etc/login.defs`

O `/etc/login.defs` guarda os valores padrão que o sistema usa ao criar um
usuário. No Debian, eles vêm assim: a senha nunca expira (`99999` dias), pode
ser trocada a qualquer momento (`0`) e o aviso é 7 dias antes.

```bash
sudo nano /etc/login.defs
```

Ache as três linhas abaixo (estão juntas, na seção de controle de senhas) e
deixe-as com estes valores:

```text
PASS_MAX_DAYS   30
PASS_MIN_DAYS   2
PASS_WARN_AGE   7
```

- `PASS_MAX_DAYS`: número máximo de dias que uma senha vale;
- `PASS_MIN_DAYS`: número mínimo de dias entre duas trocas;
- `PASS_WARN_AGE`: quantos dias antes da expiração o usuário começa a ser
  avisado.

Conferir:

```bash
grep '^PASS_' /etc/login.defs
```

## 2. Os prazos para os usuários que já existem: `chage`

O `/etc/login.defs` só é lido quando um usuário é criado. Os usuários que já
existem, o seu e o `root`, guardam os próprios prazos, e o `chage` ("change
age") é o comando que os altera:

```bash
sudo chage -M 30 -m 2 -W 7 <seu usuário>
sudo chage -M 30 -m 2 -W 7 root
```

`-M` é o máximo de dias, `-m` o mínimo e `-W` o aviso, as mesmas três regras
do `login.defs`.

Conferir:

```bash
sudo chage -l <seu usuário>
sudo chage -l root
```

O `chage -l` mostra `Minimum number of days between password change : 2`,
`Maximum number of days between password change : 30` e
`Number of days of warning before password expires : 7`.

## 3. A força da senha: `pam_pwquality`

O Linux decide quem pode entrar e como as senhas são trocadas pelo **PAM**
(Pluggable Authentication Modules): uma lista de módulos, configurada em
`/etc/pam.d/`, que os programas como `login`, `sshd` e `passwd` chamam em
ordem. O `/etc/pam.d/common-password` é a parte da lista usada sempre que uma
senha é trocada. O módulo `pam_pwquality` confere a senha nova antes de ela ser
gravada.

### Instalar

```bash
sudo apt install libpam-pwquality
```

A instalação já acrescenta ao `/etc/pam.d/common-password` uma linha que chama
o módulo:

```text
password    requisite    pam_pwquality.so retry=3
```

`requisite` quer dizer que, se o módulo recusar a senha, a troca termina ali,
sem gravar nada. `retry=3` deixa o usuário tentar 3 senhas novas antes de o
`passwd` desistir.

### Configurar

O `pam_pwquality` lê as regras de `/etc/security/pwquality.conf`, um arquivo
com uma opção por linha. O pacote instala esse arquivo com todas as opções
comentadas (com `#` na frente), mostrando os valores padrão.

```bash
sudo nano /etc/security/pwquality.conf
```

Acrescente ao fim do arquivo:

```text
minlen = 10
ucredit = -1
lcredit = -1
dcredit = -1
maxrepeat = 3
usercheck = 1
difok = 7
enforce_for_root
```

As mesmas opções também podem ser escritas na própria linha do
`pam_pwquality.so` em `/etc/pam.d/common-password`, depois do `retry=3`, e aí
valem mais que as do `pwquality.conf`. Num arquivo próprio, uma por linha, elas
ficam mais fáceis de ler e de mostrar.

Cada opção e a regra que ela cumpre:

| Opção | Regra |
| --- | --- |
| `minlen = 10` | pelo menos 10 caracteres |
| `ucredit = -1` | pelo menos 1 letra maiúscula |
| `lcredit = -1` | pelo menos 1 letra minúscula |
| `dcredit = -1` | pelo menos 1 número |
| `maxrepeat = 3` | no máximo 3 caracteres iguais seguidos |
| `usercheck = 1` | sem o nome do usuário dentro |
| `difok = 7` | 7 caracteres que não estavam na senha anterior |
| `enforce_for_root` | a senha do `root` também segue a política |

Três detalhes que costumam aparecer nas perguntas:

- **O sinal negativo dos `credit`.** Com valor positivo, cada letra maiúscula,
  minúscula ou número vale como um caractere a mais na conta do `minlen`, e uma
  senha de 8 caracteres variados passaria por uma de 10. Com valor negativo, o
  número passa a ser uma exigência: `-1` quer dizer "pelo menos 1". Sem nenhum
  crédito, o `minlen = 10` exige 10 caracteres de verdade.
- **O `difok` e o `root`.** Quando o `root` troca uma senha, o `passwd` não
  pede a senha antiga, e o módulo não tem com o que comparar a nova. Por isso a
  regra dos 7 caracteres diferentes não vale para o `root`, como o projeto
  pede, sem nenhuma opção extra.
- **`usercheck` e não `reject_username`.** O `reject_username` é uma opção do
  `pam_cracklib`, o módulo antigo; o `pam_pwquality` não a reconhece e só
  registra um erro no log. No `pam_pwquality`, a regra do nome do usuário é o
  `usercheck = 1`, que já vem ligado por padrão; escrevê-lo no arquivo deixa a
  regra visível. Ele ignora maiúsculas e minúsculas e recusa a senha que contém
  o nome do usuário, escrito normalmente ou ao contrário.

Conferir:

```bash
grep pam_pwquality /etc/pam.d/common-password
grep -v '^#' /etc/security/pwquality.conf | grep .
```

O primeiro comando mostra a linha que chama o módulo; o segundo, só as linhas
do `pwquality.conf` que não são comentário nem vazias, ou seja, as regras.

## 4. Testar a política

Troque a sua senha com senhas que quebram as regras, uma de cada vez:

```bash
passwd
```

O módulo recusa cada uma com `BAD PASSWORD:` e o motivo:

| Senha nova | Mensagem |
| --- | --- |
| curta demais | `The password is shorter than 10 characters` |
| sem maiúscula | `The password contains less than 1 uppercase letters` |
| sem minúscula | `The password contains less than 1 lowercase letters` |
| sem número | `The password contains less than 1 digits` |
| 4 iguais | `The password contains more than 3 same characters consecutively` |
| com o nome do usuário | `The password contains the user name in some form` |
| parecida com a antiga | `The password is too similar to the old one` |

Se a última troca da senha foi há menos de 2 dias, o `passwd` recusa antes de
pedir a senha nova: `You must wait longer to change your password`.

## 5. Trocar todas as senhas

Com a política no lugar, troque a senha de todos os usuários da máquina,
inclusive a do `root`:

```bash
sudo passwd <seu usuário>
sudo passwd root
```

Com `sudo`, o `passwd` não pede a senha atual e não respeita o prazo de 2 dias,
mas as regras de força continuam valendo, por causa do `enforce_for_root`.

Os detalhes da troca, inclusive da senha de criptografia do disco, estão em
[Trocar as senhas](./trocar-senhas.md).

Toda mudança no disco da máquina virtual muda a assinatura dele. Depois de
configurar e trocar as senhas, desligue a máquina e gere o hash do
`signature.txt` de novo.
