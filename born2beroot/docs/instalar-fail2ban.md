# Instalar o Fail2ban

O SSH é a única porta do servidor sempre aberta para a rede, e por isso é o
primeiro alvo de quem tenta adivinhar senhas: um programa tenta milhares de
combinações, uma conexão atrás da outra. O **Fail2ban** lê o log do SSH, conta
as tentativas de login que falharam por endereço IP e, quando um IP passa do
limite, cria uma regra no firewall que o bloqueia por um tempo. Esse bloqueio
se chama **banimento**.

O Fail2ban organiza a vigilância em **jails** ("cadeias"): cada jail junta um
serviço a vigiar (aqui, o `sshd`), a porta dele, o limite de falhas e a ação de
banimento.

No Debian 13, o pacote já vem com o jail do SSH ativado, mas vigiando a porta
22. O SSH desta máquina escuta na porta **4242**, e a configuração abaixo
corrige isso.

Toda mudança no disco da máquina virtual muda a assinatura dele. Faça a
instalação antes de gerar o hash que vai no `signature.txt`
([passo 5](#5-gerar-a-assinatura-nova)).

## 1. Instalar

Ligue a máquina, entre como o seu usuário (no console ou por SSH) e rode:

```bash
sudo apt update
sudo apt install fail2ban python3-systemd
```

O Debian não grava mais o log do SSH em `/var/log/auth.log`: os logs ficam no
**journal**, o registro do systemd. O `python3-systemd` é o que permite ao
Fail2ban ler o journal.

## 2. Configurar

O Fail2ban lê a configuração padrão de `/etc/fail2ban/jail.conf` e depois a de
`/etc/fail2ban/jail.local`, que sobrescreve a primeira. O `jail.conf` é do
pacote e é trocado nas atualizações; as mudanças ficam no `jail.local`.

```bash
sudo nano /etc/fail2ban/jail.local
```

Conteúdo:

```ini
[DEFAULT]
bantime   = 10m
findtime  = 10m
maxretry  = 5
banaction = ufw
backend   = systemd

[sshd]
enabled = true
port    = 4242
```

- `[DEFAULT]` vale para todos os jails, e `[sshd]` só para o do SSH.
- `maxretry`, `findtime` e `bantime`: um IP que erra o login 5 vezes em 10
  minutos fica banido por 10 minutos.
- `banaction = ufw`: o banimento vira uma regra do UFW, o firewall da máquina,
  e aparece no `sudo ufw status`.
- `backend = systemd`: as falhas são lidas do journal. No Debian 13 o pacote já
  faz isso para o SSH; no Debian 12, sem esta linha, o Fail2ban não sobe,
  porque procura o `/var/log/auth.log`, que não existe.
- `port = 4242`: a porta do SSH desta máquina. Sem esta linha, o banimento
  valeria para a porta 22, onde nada escuta.

Salve com `Ctrl+O`, `Enter`, e saia com `Ctrl+X`.

## 3. Ativar e conferir

```bash
sudo systemctl enable --now fail2ban
sudo systemctl restart fail2ban
```

`enable --now` liga o serviço agora e em toda inicialização; o `restart` faz
ele reler o `jail.local`.

```bash
sudo systemctl is-enabled fail2ban
sudo fail2ban-client status
sudo fail2ban-client status sshd
```

- o primeiro comando mostra `enabled`;
- o segundo mostra `Jail list: sshd`;
- o terceiro mostra as falhas contadas (`Currently failed`) e a lista de IPs
  banidos (`Banned IP list`), vazia por enquanto.

Se o serviço não subir, o motivo aparece em:

```bash
sudo journalctl -u fail2ban -n 30
```

## 4. Testar o banimento

No computador que roda a máquina virtual, conecte com uma senha errada até
somar 5 falhas (cada conexão aceita algumas tentativas):

```bash
ssh <usuário>@localhost -p <porta do host>
```

`<porta do host>` é a porta do computador que o VirtualBox redireciona para a
4242 da máquina virtual (Configurações → Rede → Adaptador 1 → Redirecionamento
de Portas).

Na máquina virtual:

```bash
sudo fail2ban-client status sshd
sudo ufw status
```

O IP banido aparece nos dois: na `Banned IP list` e numa regra `REJECT` do
UFW.

Na rede NAT do VirtualBox, toda conexão que vem do computador chega à máquina
virtual pelo endereço `10.0.2.2`. O teste bane, então, o próprio computador:
o SSH e o site param de responder a ele. Para desfazer o banimento:

```bash
sudo fail2ban-client set sshd unbanip 10.0.2.2
sudo ufw status
```

O `ufw status` volta a mostrar só as regras das portas 4242 e 80.

## 5. Gerar a assinatura nova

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
sem o nome do arquivo, vai para o `signature.txt`. Ligar a máquina de novo
muda o disco e a assinatura: para usar a máquina depois, trabalhe numa cópia
do disco ou num snapshot, e apague os snapshots antes de cada avaliação.
