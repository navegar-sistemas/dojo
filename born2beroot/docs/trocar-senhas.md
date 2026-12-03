# Trocar as senhas

A máquina tem dois tipos de senha:

- a **senha de cada usuário** (o seu e o `root`), pedida no login, no SSH e no
  `sudo`;
- a **senha de criptografia**, pedida a cada inicialização, antes do login,
  para destravar a partição criptografada onde estão os volumes LVM.

Toda mudança no disco da máquina virtual muda a assinatura dele. Depois de
trocar senhas, gere o hash do `signature.txt` de novo
([último passo](#depois-de-trocar-gerar-a-assinatura-nova)).

## A senha de um usuário

### As regras que a senha nova precisa seguir

A política de senhas da máquina recusa a senha nova que não segue estas
regras:

- pelo menos 10 caracteres, com uma letra maiúscula, uma minúscula e um
  número;
- no máximo 3 caracteres iguais seguidos;
- sem o nome do usuário dentro;
- pelo menos 7 caracteres que não estavam na senha anterior, quando o próprio
  usuário troca (o `root` não tem essa regra);
- pelo menos 2 dias desde a última troca, quando o próprio usuário troca.

Quando a senha nova quebra uma regra, o `passwd` mostra `BAD PASSWORD:` e o
motivo, e pede outra.

### Trocar a própria senha

```bash
passwd
```

O comando pede a senha atual e depois a nova, duas vezes. Se a última troca
foi há menos de 2 dias, ele recusa com
`You must wait longer to change your password`.

### Trocar a senha de outro usuário ou do `root`

```bash
sudo passwd <usuário>
sudo passwd root
```

Com `sudo`, o `passwd` roda como `root`: não pede a senha atual do usuário e
não respeita o prazo de 2 dias. As regras de tamanho e de tipos de caractere
continuam valendo, inclusive para a senha do `root`.

### Conferir

```bash
sudo chage -l <usuário>
```

O `chage -l` mostra a data da última troca (`Last password change`), quando a
senha expira (`Password expires`) e os prazos da política: 2 dias de mínimo,
30 de máximo e aviso 7 dias antes de expirar. Depois da troca, a data da
última troca é a de hoje.

## A senha de criptografia

A partição criptografada usa o **LUKS**, o padrão de criptografia de disco do
Linux. Os dados não são cifrados diretamente com a sua senha: eles são cifrados
com uma chave mestra, gerada na instalação, e o LUKS guarda essa chave nos
**keyslots** ("espaços de chave") do cabeçalho da partição, cada cópia cifrada
com uma senha. Trocar a senha regrava um keyslot; os dados do disco não são
cifrados de novo, e a troca leva poucos segundos.

Se as senhas de todos os keyslots forem esquecidas, os dados se perdem: não há
como recuperar a chave mestra.

### 1. Achar a partição criptografada

```bash
lsblk
```

A partição criptografada é a que tem, logo abaixo, um dispositivo do tipo
`crypt` (na coluna `TYPE`). Na estrutura de partições do projeto, é a `sda5`,
com o `sda5_crypt` abaixo dela; os volumes LVM ficam abaixo do `sda5_crypt`.

Outra forma de achá-la:

```bash
sudo blkid -t TYPE=crypto_LUKS -o device
```

O comando imprime o caminho da partição, por exemplo `/dev/sda5`. Os comandos
abaixo usam `/dev/sda5`; troque pelo caminho que aparecer na sua máquina.

### 2. Trocar a senha

```bash
sudo cryptsetup luksChangeKey /dev/sda5
```

O `cryptsetup` pede a senha atual de criptografia e depois a nova, duas vezes.
A senha atual diz qual keyslot trocar: o que ela abre.

### 3. Conferir antes de reiniciar

```bash
sudo cryptsetup open --test-passphrase /dev/sda5
echo $?
```

O `--test-passphrase` só confere a senha, sem abrir nada. Digite a senha
**nova**: o `echo $?` mostra `0`. Rode de novo com a senha **antiga**: o
`cryptsetup` responde `No key available with this passphrase.`, e o `echo $?`
mostra um número diferente de 0.

```bash
sudo cryptsetup luksDump /dev/sda5
```

A seção `Keyslots` do `luksDump` lista os keyslots em uso. Depois da troca,
continua havendo só um.

### 4. Reiniciar

```bash
sudo reboot
```

Na inicialização, a senha nova destrava a partição. Não é preciso mudar nenhum
outro arquivo: a senha não fica gravada no sistema, só no cabeçalho da
partição.

## Depois de trocar: gerar a assinatura nova

Desligue a máquina:

```bash
sudo poweroff
```

No computador, na pasta onde o VirtualBox guarda a máquina
(`~/VirtualBox VMs/<nome da máquina>/`):

```bash
shasum Born2beRoot.vdi
```

No Linux, o comando equivalente é `sha1sum Born2beRoot.vdi`. O hash, só ele,
sem o nome do arquivo, vai para o `signature.txt`.
