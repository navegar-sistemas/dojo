# Régua de avaliação

A folha de avaliação do Born2beRoot traduzida, item por item, com a resposta
de cada um logo abaixo: o que explicar e quais comandos mostrar.

Em toda seção, a folha lembra o avaliador: **sempre que precisar de ajuda para
conferir algo, quem está sendo avaliado deve ajudar.** E quase todas terminam
igual: **se algo não funcionar como esperado ou não for explicado com clareza,
a avaliação para aqui.**

Nos comandos, `avaliador` é o usuário novo criado durante a avaliação, e
`<porta do host>` é a porta do computador que o VirtualBox redireciona para a
4242 da máquina virtual (Configurações → Rede → Adaptador 1 → Redirecionamento
de Portas).

## Preliminares

> Se houver suspeita de cola, a avaliação para aqui. Use a flag "Cheat" para
> reportar. Tome essa decisão com calma, sabedoria e, por favor, use esse botão
> com cuidado.

### Testes preliminares

> - A defesa só pode acontecer se o aluno ou o grupo avaliado estiver presente.
>   Assim todo mundo aprende compartilhando conhecimento.
> - Se nada foi entregue (ou foram entregues arquivos errados, no diretório
>   errado ou com nomes errados), a nota é 0 e a avaliação termina.
> - Neste projeto, você precisa clonar o repositório Git do avaliado na sua
>   estação.

**Resposta.** O repositório tem só o `README.md` e o `signature.txt` na raiz;
a máquina virtual não vai no Git.

```bash
git clone <url do repositório> born2beroot
cd born2beroot
ls
```

## Instruções gerais

> - Durante a defesa, se você precisar de ajuda para conferir um ponto, o aluno
>   avaliado deve ajudar.
> - Confira que o arquivo `signature.txt` está na raiz do repositório clonado.
> - Confira que a assinatura do `signature.txt` é idêntica à assinatura do
>   arquivo de disco `.vdi` da máquina virtual. Um simples `diff` deve bastar
>   para comparar as duas. Se precisar, pergunte ao avaliado onde está o
>   arquivo `.vdi`.
> - Observação: a extensão `.vdi` é a dos discos do VirtualBox. É possível usar
>   outro programa de virtualização (UTM), e aí o disco tem outra extensão.
> - Confira que não existe nenhum snapshot. A maioria dos programas de
>   virtualização tem esse recurso.
> - Você pode: criar um snapshot a frio (antes de ligar a máquina) e apagá-lo
>   no fim da avaliação, ou duplicar o disco da máquina em outro diretório e
>   ligar a partir da cópia. Nos dois casos, o disco `.vdi` fica intacto para as
>   próximas avaliações, e a assinatura continua a mesma.
> - Não aceite uma máquina virtual que já esteja ligada antes da defesa.
> - Ligue a máquina virtual a ser avaliada.
> - Se algo não funcionar como esperado ou as duas assinaturas forem
>   diferentes, a avaliação para aqui.

**Resposta.** Com a máquina **desligada**, na pasta onde o VirtualBox guarda o
disco (`~/VirtualBox VMs/<nome da máquina>/`):

```bash
shasum Born2beRoot.vdi | cut -d ' ' -f 1 > /tmp/vdi.txt
diff /tmp/vdi.txt <caminho do repositório clonado>/signature.txt
```

O `diff` sem nenhuma saída quer dizer que as assinaturas são iguais. No Linux,
o comando é `sha1sum` em vez de `shasum`.

Para mostrar que não há snapshot: no VirtualBox, selecione a máquina e abra a
aba **Snapshots**; só deve aparecer o **Estado Atual**. Pelo terminal:

```bash
VBoxManage snapshot Born2beRoot list
```

A resposta esperada é `This machine does not have any snapshots`.

Depois disso, crie o snapshot a frio (aba **Snapshots** → **Criar**), ligue a
máquina e, no fim da avaliação, apague esse snapshot. Ligar a máquina sem
snapshot muda o disco e estraga a assinatura para as próximas avaliações.

## Parte obrigatória

### Conferência do README.md

> - Confira que há um `README.md` na raiz do repositório.
>   - A primeira linha precisa seguir o formato exigido: "This project has been
>     created as part of the 42 curriculum by <login...>" (em itálico).
>   - Confira que o README tem pelo menos as seções exigidas: descrição do
>     projeto, escolha do sistema operacional (Debian ou Rocky, com prós e
>     contras), principais escolhas de projeto (particionamento, políticas de
>     segurança, gestão de usuários, serviços).
>   - Confira que o README também tem as comparações exigidas:
>     - Debian vs Rocky Linux
>     - AppArmor vs SELinux
>     - UFW vs firewalld
>     - VirtualBox vs UTM
>   - Se faltar qualquer um desses elementos, a avaliação termina agora.

**Resposta.**

```bash
head -n 1 README.md
```

A saída é `*This project has been created as part of the 42 curriculum by
macoelho.*`; os asteriscos são o itálico do Markdown.

Onde cada exigência está no README:

| Exigência | Seção do README |
| --- | --- |
| Descrição do projeto | `Description` |
| Escolha do sistema, prós e contras | `Operating system: Debian` |
| Particionamento | `Design choices` → `Partitioning` |
| Políticas de segurança | `Design choices` → `Security policies` |
| Gestão de usuários | `Design choices` → `User management` |
| Serviços | `Design choices` → `Services installed` |
| Debian vs Rocky Linux | `Debian vs Rocky Linux` |
| AppArmor vs SELinux | `AppArmor vs SELinux` |
| UFW vs firewalld | `UFW vs firewalld` |
| VirtualBox vs UTM | `VirtualBox vs UTM` |

### Visão geral do projeto

> - O aluno avaliado deve explicar de forma simples:
>   - Como funciona uma máquina virtual.
>   - A escolha do sistema operacional.
>   - As diferenças básicas entre Rocky e Debian.
>   - Para que servem as máquinas virtuais.
>   - Se escolheu Rocky: o que são o SELinux e o DNF.
>   - Se escolheu Debian: a diferença entre `aptitude` e `apt`, e o que é o
>     AppArmor. Durante a defesa, um script precisa mostrar informações a cada
>     10 minutos. O funcionamento dele vai ser conferido em detalhe mais
>     adiante. Se as explicações não forem claras, a avaliação para aqui.

**Como funciona uma máquina virtual.** Uma máquina virtual é um computador
simulado por software. Um programa chamado **hipervisor** (aqui, o VirtualBox)
reserva para ela uma parte dos recursos do computador real (CPU, memória,
disco, rede) e apresenta a ela um hardware virtual. O sistema instalado dentro
dela acha que roda num computador próprio. O disco da máquina é só um arquivo
no computador real (o `.vdi`).

**Para que servem.** Rodar vários sistemas isolados num mesmo computador;
testar e estudar sem risco para o sistema real; reproduzir um ambiente (de
produção, por exemplo) igual em qualquer lugar; voltar a um estado anterior com
snapshots; aproveitar melhor um servidor físico dividindo-o entre vários
serviços.

**Escolha do sistema.** Debian, pelos motivos do README: é o recomendado para
um primeiro contato com administração de sistemas, o instalador é simples, a
documentação e a comunidade são grandes, e o que o projeto pede (`apt`,
AppArmor, UFW) vem pronto ou a um pacote de distância.

**Diferenças entre Rocky e Debian.**

- O Debian é um projeto comunitário; o Rocky é uma recompilação do Red Hat
  Enterprise Linux.
- O Debian usa pacotes `.deb` com `apt`; o Rocky usa `.rpm` com `dnf`.
- O Debian vem com AppArmor e usa UFW; o Rocky vem com SELinux e firewalld.
- O Rocky é mais comum em empresas que já usam Red Hat; o Debian é mais simples
  de configurar.

**`apt` vs `aptitude`.** Os dois são gerenciadores de pacotes de alto nível
que usam o `dpkg` por baixo, com os mesmos repositórios.

- `apt` é só linha de comando, vem instalado e é o padrão recomendado no
  Debian.
- `aptitude` tem, além da linha de comando, uma interface interativa em modo
  texto; quando há conflito de dependências, propõe soluções e deixa o usuário
  escolher; tem comandos de consulta a mais, como `aptitude why <pacote>`. Não
  vem instalado.

**AppArmor.** Um módulo de segurança do kernel do tipo **controle de acesso
obrigatório**: cada programa tem um **perfil** que diz quais arquivos, pastas e
recursos ele pode usar, e o kernel bloqueia o resto, mesmo que o programa rode
como `root`. Os perfis ficam em `/etc/apparmor.d/` e funcionam em modo
`enforce` (bloqueia) ou `complain` (só registra).

```bash
sudo aa-status
```

A saída começa com `apparmor module is loaded.` e lista os perfis carregados.

### Configuração simples

> - Confirme que a máquina não tem ambiente gráfico ao ligar. Uma senha vai ser
>   pedida antes de tentar se conectar à máquina. Por fim, conecte com um
>   usuário com a ajuda do aluno avaliado. Esse usuário não pode ser o `root`.
>   Preste atenção na senha escolhida: ela precisa seguir as regras impostas no
>   subject.
> - Confira que o serviço UFW está ativo com a ajuda do aluno avaliado.
> - Confira que o serviço SSH está ativo com a ajuda do aluno avaliado.
> - Confira que o sistema operacional escolhido é Debian ou Rocky com a ajuda do
>   aluno avaliado. Se algo não funcionar como esperado ou não for explicado com
>   clareza, a avaliação para aqui.

**Resposta.** Ao ligar, a primeira coisa pedida é a **senha de criptografia**
do disco, antes do login; ela destrava a partição LUKS onde estão os volumes
LVM. Depois vem o login em modo texto: entre como `macoelho`.

Sem ambiente gráfico:

```bash
systemctl get-default
ls /usr/share/xsessions /usr/share/wayland-sessions
```

O primeiro mostra `multi-user.target` (modo texto; o gráfico seria
`graphical.target`); o segundo responde `No such file or directory` para as
duas pastas, porque nenhuma sessão gráfica (X11 ou Wayland) está instalada.

Serviços e sistema:

```bash
sudo ufw status
sudo systemctl status ssh
head -n 2 /etc/os-release
```

- `ufw status` mostra `Status: active`;
- `systemctl status ssh` mostra `Active: active (running)`;
- o `os-release` mostra `PRETTY_NAME="Debian GNU/Linux ..."`.

### Usuário, passo 1

> O subject pede que exista na máquina um usuário com o login do aluno
> avaliado.
>
> - Confira que ele foi criado e que pertence aos grupos `sudo` e `user42`.
> - Garanta que as regras de política de senha impostas no subject foram
>   aplicadas, seguindo os passos abaixo.
>
> Primeiro, crie um usuário novo.
>
> - Dê a ele uma senha da sua escolha, respeitando as regras do subject. O
>   aluno avaliado deve agora explicar como aplicou na máquina as regras pedidas
>   no subject.
>
> Normalmente, deve haver um ou dois arquivos modificados. Se houver qualquer
> problema, a avaliação para aqui.

**Resposta.**

```bash
groups macoelho
```

A saída tem `user42` e `sudo`.

Criar o usuário novo:

```bash
sudo adduser avaliador
```

O `adduser` pede a senha. Se o avaliador tentar uma senha fora das regras, ela é
recusada com `BAD PASSWORD:` e o motivo; é uma boa hora de mostrar a política
funcionando.

Os dois arquivos modificados:

```bash
grep '^PASS_' /etc/login.defs
grep -v '^#' /etc/security/pwquality.conf | grep .
grep pam_pwquality /etc/pam.d/common-password
```

- `/etc/login.defs`: os prazos (`PASS_MAX_DAYS 30`, `PASS_MIN_DAYS 2`,
  `PASS_WARN_AGE 7`), que valem para os usuários criados daqui em diante;
- `/etc/security/pwquality.conf`: a força da senha (`minlen = 10`, os
  `credit = -1`, `maxrepeat = 3`, `usercheck = 1`, `difok = 7`,
  `enforce_for_root`);
- o `common-password` só mostra que o `pam_pwquality` é chamado na troca de
  senha; a linha foi acrescentada pela instalação do `libpam-pwquality`.

O usuário novo já nasce com os prazos do `login.defs`:

```bash
sudo chage -l avaliador
```

Os usuários que já existiam antes da política (`macoelho` e `root`) receberam
os prazos com `chage -M 30 -m 2 -W 7`. A explicação de cada opção está em
[Configurar a política de senhas](./politica-de-senhas.md).

### Usuário, passo 2

> Agora que você tem um usuário novo, peça ao aluno avaliado que crie, na sua
> frente, um grupo chamado `evaluating` e o atribua a esse usuário. Por fim,
> confira que esse usuário pertence ao grupo `evaluating`.
>
> Por fim, peça ao aluno avaliado que explique as vantagens dessa política de
> senhas, assim como as vantagens e desvantagens da implementação dela.
> Responder "porque o subject pede" não vale, claro.

**Resposta.**

```bash
sudo groupadd evaluating
sudo usermod -aG evaluating avaliador
groups avaliador
getent group evaluating
```

O `-a` do `usermod` acrescenta o grupo sem tirar o usuário dos outros; sem ele,
o `-G` substituiria a lista inteira de grupos.

**Vantagens da política.**

- Senhas longas e variadas aumentam muito o número de combinações possíveis, e
  adivinhá-las por força bruta fica impraticável.
- Bloquear o nome do usuário e as repetições elimina as senhas mais óbvias, as
  primeiras que um atacante tenta.
- A expiração limita o tempo em que uma senha vazada continua servindo.
- O `difok` impede trocar a senha por uma quase igual à anterior.
- O `enforce_for_root` faz a conta mais poderosa da máquina seguir as mesmas
  regras.

**Vantagens da implementação.** Fica toda no PAM e no `login.defs`, as
ferramentas padrão do sistema; vale para qualquer programa que troque senha
(`passwd`, `adduser`); é configurada em dois arquivos de texto, fácil de
conferir.

**Desvantagens.**

- Trocas obrigatórias frequentes levam a senhas previsíveis (`Senha2024!` vira
  `Senha2025!`) e a senhas anotadas em papel; o NIST (SP 800-63B) hoje
  recomenda não forçar trocas periódicas sem sinal de vazamento.
- Senhas difíceis de lembrar geram mais pedidos de redefinição.
- O prazo mínimo de 2 dias atrapalha trocar de novo, pelo próprio usuário, uma
  senha que acabou de vazar (o `root` ainda pode).
- A política só vale no momento da troca: não protege contra uma senha
  roubada. Por isso a máquina também tem o Fail2ban no SSH.

### Hostname e partições

> - Confira que o hostname da máquina está no formato `login42` (o login do
>   aluno avaliado).
> - Troque esse hostname pelo seu login e reinicie a máquina. Se, ao reiniciar,
>   o hostname não tiver sido atualizado, a avaliação para aqui.
> - Agora você pode voltar a máquina para o hostname original.
> - Pergunte ao aluno avaliado como ver as partições desta máquina virtual.
> - Compare a saída com o exemplo do subject. Atenção: se o aluno avaliado fez
>   os bônus, use o exemplo do bônus.
>
> Esta parte é uma oportunidade para discutir as notas! O aluno avaliado deve
> dar uma explicação rápida de como funciona o LVM e para que ele serve.

**Resposta.**

```bash
hostnamectl
```

A linha `Static hostname` mostra `macoelho42`.

Trocar pelo login do avaliador:

```bash
sudo hostnamectl set-hostname <login do avaliador>42
sudo nano /etc/hosts
```

No `/etc/hosts`, troque `macoelho42` pelo nome novo na linha `127.0.1.1`. Sem
isso, o `sudo` passa a avisar `unable to resolve host`, porque o nome novo não
aponta para nenhum endereço.

```bash
sudo reboot
hostnamectl
```

Depois, volte para `macoelho42` do mesmo jeito: `hostnamectl set-hostname`,
`/etc/hosts` e `reboot`.

Partições:

```bash
lsblk
```

A estrutura é a do bônus: `sda1` com o `/boot` fora da criptografia, e a `sda5`
criptografada (`sda5_crypt`, tipo `crypt`), com os volumes LVM `root`, `swap`,
`home`, `var`, `srv`, `tmp` e `var-log` abaixo dela.

**Como funciona o LVM.** O LVM (Logical Volume Manager) põe uma camada entre o
disco e os sistemas de arquivos:

1. **volumes físicos** (PV): os discos ou partições entregues ao LVM; aqui, a
   `sda5_crypt`;
2. **grupo de volumes** (VG): junta o espaço de todos os volumes físicos num
   reservatório só;
3. **volumes lógicos** (LV): fatias do grupo, usadas como se fossem partições
   (`/`, `/home`, `/var` e etc.).

Para que serve: um volume lógico pode crescer, diminuir ou ser movido sem
reparticionar o disco, e um grupo pode ganhar um disco novo sem parar o
sistema. Para mostrar as três camadas:

```bash
sudo pvs
sudo vgs
sudo lvs
```

### SUDO

> - Confira que o programa `sudo` está instalado corretamente na máquina.
> - O aluno avaliado deve agora mostrar a atribuição do seu usuário novo ao
>   grupo `sudo`.
> - O subject impõe regras estritas para o `sudo`. O aluno avaliado deve
>   primeiro explicar para que serve e como funciona o `sudo`, com exemplos da
>   sua escolha.
>
> Num segundo momento, deve mostrar a implementação das regras impostas pelo
> subject.
>
> - Confira que a pasta `/var/log/sudo/` existe e tem pelo menos um arquivo.
> - Confira o conteúdo dos arquivos dessa pasta. Você deve ver um histórico dos
>   comandos usados com `sudo`.
> - Por fim, tente rodar um comando com `sudo`. Veja se os arquivos da pasta
>   `/var/log/sudo/` foram atualizados.

**Resposta.**

```bash
dpkg -l sudo
sudo --version | head -n 1
```

O `dpkg -l` mostra a linha do pacote começando com `ii` (instalado).

Pôr o usuário novo no grupo `sudo`:

```bash
sudo usermod -aG sudo avaliador
groups avaliador
```

O grupo novo só vale nas sessões abertas depois: o `avaliador` precisa sair e
entrar de novo para usar o `sudo`.

**Para que serve o `sudo`.** Deixa um usuário comum rodar um comando com os
privilégios de outro, normalmente o `root`, pedindo a **própria** senha do
usuário, e só para quem está autorizado (aqui, o grupo `sudo`). Assim ninguém
precisa saber a senha do `root` nem ficar logado como `root`, e cada comando
privilegiado fica registrado com o nome de quem o rodou. Exemplos:

```bash
apt update          # Permission denied: precisa ser root
sudo apt update     # pede a senha do usuário e roda como root
sudo -l             # lista o que este usuário pode rodar com sudo
```

**As regras do subject**, num arquivo em `/etc/sudoers.d/`:

```bash
sudo ls /etc/sudoers.d/
sudo cat /etc/sudoers.d/<arquivo>
```

O arquivo tem uma linha `Defaults` para cada regra, neste formato (a mensagem
e o nome do arquivo de log são os da sua máquina):

```text
Defaults passwd_tries=3
Defaults badpass_message="<sua mensagem>"
Defaults logfile="/var/log/sudo/<arquivo de log>"
Defaults log_input, log_output
Defaults iolog_dir="/var/log/sudo"
Defaults requiretty
Defaults secure_path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin"
```

A regra do subject que cada uma cumpre, e por quê:

- `passwd_tries=3`: no máximo 3 tentativas de senha; limita a adivinhação da
  senha pelo `sudo`;
- `badpass_message`: mensagem própria quando a senha está errada; avisa o
  usuário de que errou;
- `logfile`, `log_input`, `log_output` e `iolog_dir`: todo comando registrado,
  com a entrada e a saída, em `/var/log/sudo/`; é a auditoria, que diz quem
  rodou o quê e o que apareceu na tela;
- `requiretty`: o `sudo` só funciona num terminal (TTY); impede que um script
  rodando sem terminal (um cron, um serviço invadido) use o `sudo`;
- `secure_path`: o `sudo` ignora o `PATH` do usuário e só procura comandos
  nessas pastas, para ninguém pôr um programa falso chamado `ls` numa pasta
  própria e fazê-lo rodar como `root`.

As regras ficam em `/etc/sudoers.d/` e não no `/etc/sudoers`, que é do pacote;
o arquivo é editado com `sudo visudo -f /etc/sudoers.d/<arquivo>`, que confere
a sintaxe antes de gravar. Um erro de sintaxe no sudoers trava o `sudo` para
todo mundo.

Para testar a mensagem e as 3 tentativas: `sudo -k` (esquece a senha guardada)
e depois `sudo ls` errando a senha três vezes.

O histórico:

```bash
sudo ls -l /var/log/sudo/
sudo tail /var/log/sudo/<arquivo de log>
```

O arquivo de log (o do `logfile=`) tem uma linha por comando, com data,
usuário, terminal, pasta e o comando. As subpastas numeradas (`00/00/01` e
etc.) são do `log_input` e do `log_output`: cada uma guarda a entrada e a saída
de um comando, e pode ser reproduzida com `sudo sudoreplay -l` e
`sudo sudoreplay <id>`.

Rode um comando qualquer com `sudo` e mostre de novo o `tail` e o `ls -l`: a
linha nova aparece no fim do log, e o horário do arquivo muda.

### UFW / Firewalld

> - Confira que o programa UFW (ou firewalld, no Rocky) está instalado
>   corretamente na máquina.
> - Confira que ele está funcionando.
> - O aluno avaliado deve dar uma explicação básica do que é o UFW (ou
>   firewalld) e para que serve.
> - Liste as regras ativas no UFW (ou firewalld). Precisa existir uma regra para
>   a porta 4242.
> - Acrescente uma regra nova que abra a porta 8080. Confira que ela foi
>   acrescentada listando as regras ativas.
> - Por fim, apague essa regra nova com a ajuda do aluno avaliado.

**Resposta.**

```bash
dpkg -l ufw
sudo ufw status verbose
```

`Status: active` e a política padrão: `deny (incoming)`, `allow (outgoing)`.

**O que é o UFW.** O UFW (Uncomplicated Firewall) é um firewall: decide quais
conexões podem entrar e sair da máquina. Na verdade, quem filtra os pacotes é o
kernel (netfilter); o UFW é uma interface simples para escrever essas regras.
Aqui, ele bloqueia toda conexão de entrada, menos as das portas liberadas: 4242
(SSH) e 80 (o site). Assim, um serviço que abra outra porta por engano não fica
exposto.

```bash
sudo ufw status numbered
sudo ufw allow 8080
sudo ufw status numbered
sudo ufw delete allow 8080
sudo ufw status numbered
```

O `allow 8080` cria duas regras, uma para IPv4 e outra para IPv6 (`(v6)`). O
`delete allow 8080` apaga as duas de uma vez. Apagar pelo número
(`sudo ufw delete <número>`) apaga uma só; aí é preciso listar de novo, porque
os números mudam, e apagar a outra.

### SSH

> - Confira que o serviço SSH está instalado corretamente na máquina.
> - Confira que ele está funcionando.
> - O aluno avaliado deve saber explicar basicamente o que é o SSH e para que
>   serve usá-lo.
> - Verifique que o serviço SSH usa só a porta 4242 na máquina virtual.
> - O aluno avaliado deve ajudar você a usar o SSH para entrar com o usuário
>   recém-criado. Para isso, você pode usar uma chave ou uma senha simples.
>   Depende do aluno avaliado. Claro, você precisa garantir que não é possível
>   usar o SSH com o usuário `root`, como diz o subject.

**Resposta.**

```bash
dpkg -l openssh-server
sudo systemctl status ssh
```

**O que é o SSH.** O SSH (Secure Shell) é um protocolo para abrir um terminal
numa máquina remota pela rede. Tudo o que passa pela conexão é criptografado
(senha, comandos e respostas), e o cliente confere a identidade do servidor
pela chave dele. Serve para administrar um servidor sem estar na frente dele,
com segurança mesmo numa rede não confiável, e também para copiar arquivos
(`scp`, `sftp`).

Só a porta 4242:

```bash
sudo ss -tlnp | grep sshd
sudo sshd -T | grep -E '^(port|permitrootlogin) '
```

- o `ss` mostra o `sshd` escutando só em `0.0.0.0:4242` e `[::]:4242`;
- o `sshd -T` mostra a configuração que está valendo de fato (o
  `sshd_config` mais os arquivos de `/etc/ssh/sshd_config.d/`):
  `port 4242` e `permitrootlogin no`.

Entrar com o usuário novo, do computador que roda a máquina virtual:

```bash
ssh avaliador@localhost -p <porta do host>
```

E mostrar que o `root` não entra:

```bash
ssh root@localhost -p <porta do host>
```

O `ssh` pede a senha e recusa com `Permission denied`, mesmo com a senha
certa.

**Cuidado com o Fail2ban.** Ele bane o IP depois de 5 logins errados em 10
minutos, e cada tentativa do `root` conta como erro. Na rede NAT do VirtualBox,
o computador chega à máquina virtual como `10.0.2.2`: com 5 erros, o próprio
computador do avaliador fica banido, e o SSH para de responder. Tente o `root`
uma vez só e, se acontecer, desfaça no console da máquina:

```bash
sudo fail2ban-client set sshd unbanip 10.0.2.2
```

### Script de monitoramento

> O aluno avaliado deve explicar de forma simples:
>
> - Como o script funciona, mostrando o código.
> - O que é o "cron".
> - Como configurou o script para rodar a cada 10 minutos a partir da
>   inicialização do servidor.
>
> Depois de conferir que o script funciona corretamente, o aluno avaliado deve
> fazer com que ele rode a cada minuto.
>
> - Você pode rodar o que quiser para garantir que o script mostra os valores
>   dinâmicos corretamente.
>
> Por fim, o aluno avaliado deve fazer o script parar de rodar quando o
> servidor tiver terminado de iniciar, mas sem modificar o script.
>
> - Para conferir este ponto, você vai ter que reiniciar o servidor uma última
>   vez.
> - Na inicialização, vai ser preciso conferir que o script continua no mesmo
>   lugar, que as permissões dele não mudaram e que ele não foi modificado.

**Onde está o script e como é chamado:**

```bash
sudo crontab -l
```

A crontab do `root` mostra o caminho do `monitoring.sh` e quando ele roda.
Abra o script e explique linha a linha:

```bash
cat <caminho do monitoring.sh>
```

**Como o script funciona.** Ele junta as informações em variáveis e manda
tudo de uma vez com o `wall`, que escreve uma mensagem no terminal de todos os
usuários logados. De onde costuma vir cada linha (confira com o seu código):

| Linha do `wall` | Fonte |
| --- | --- |
| arquitetura e kernel | `uname -a` |
| CPUs físicas | `grep 'physical id' /proc/cpuinfo \| sort -u \| wc -l` |
| CPUs virtuais (vCPU) | `grep -c ^processor /proc/cpuinfo` |
| memória RAM usada, total e % | `free -m` |
| disco usado, total e % | `df -m` (somando as partições) |
| uso da CPU | `top -bn1` ou `/proc/stat` |
| último boot | `who -b` |
| LVM em uso | `lsblk` (procura volumes do tipo `lvm`) |
| conexões TCP ativas | `ss -ta` (conta as `ESTAB`) |
| usuários logados | `users` ou `who` |
| endereço IPv4 e MAC | `hostname -I` e `ip link` |
| comandos rodados com `sudo` | `journalctl _COMM=sudo` (linhas `COMMAND`) |

**O que é o cron.** Um serviço (daemon) que roda comandos agendados. Cada
usuário tem uma **crontab**, uma tabela em que cada linha é um agendamento:
cinco campos de tempo (minuto, hora, dia do mês, mês, dia da semana) e o
comando. `*` quer dizer "qualquer valor"; `*/10` no campo do minuto, "a cada
10 minutos". A linha especial `@reboot` roda o comando uma vez na
inicialização. O script fica na crontab do `root` (`sudo crontab -e`) porque o
`wall` para todos os terminais e algumas leituras (o `journalctl` do `sudo`)
precisam de `root`.

**A cada 10 minutos a partir da inicialização.** Explique como está a sua
crontab:

- com `@reboot` e `*/10 * * * *`, o script roda na inicialização e depois nos
  minutos múltiplos de 10 do relógio (`:00`, `:10`, `:20` e etc.). O `*/10`
  segue o relógio, não a hora do boot: se a máquina ligou às 14:03, a segunda
  mensagem sai às 14:10, e não às 14:13;
- para contar os 10 minutos a partir do boot, a crontab chama, antes do
  script, um `sleep` com a diferença entre o minuto do boot e o múltiplo de 10
  mais próximo, calculada a partir do `who -b` ou do `uptime -s`. Assim as
  mensagens saem às 14:13, 14:23 e etc.

**A cada minuto.**

```bash
sudo crontab -e
```

Troque o `*/10` por `*` no campo do minuto e grave. Não precisa reiniciar o
cron: ele percebe a mudança na crontab sozinho, no minuto seguinte.

Para mostrar que os valores são dinâmicos, entre o rodar de um minuto e o
outro:

- `sudo ls` aumenta a contagem de comandos `sudo`;
- outra sessão SSH aumenta os usuários logados e as conexões TCP;
- `yes > /dev/null &` sobe o uso da CPU (pare com `kill %1`);
- `dd if=/dev/zero of=~/teste bs=1M count=200` sobe o uso do disco (depois
  `rm ~/teste`).

Volte a crontab para `*/10` no fim.

**Parar o script sem modificá-lo.** Antes, registre o estado do arquivo:

```bash
ls -l <caminho do monitoring.sh>
sha1sum <caminho do monitoring.sh>
```

Desligue o cron na inicialização e reinicie:

```bash
sudo systemctl disable cron
sudo reboot
```

Depois do boot, nenhuma mensagem aparece (nem a do `@reboot`), porque o cron
não subiu. Confira o arquivo de novo:

```bash
systemctl is-active cron
ls -l <caminho do monitoring.sh>
sha1sum <caminho do monitoring.sh>
```

`is-active` mostra `inactive`; o caminho, as permissões e o hash são os mesmos
de antes do reboot. O script não foi tocado: só o serviço que o chama foi
desligado.

Para voltar ao normal no fim da avaliação:

```bash
sudo systemctl enable --now cron
```

Outra forma, se o avaliador preferir manter o cron ligado: comentar as linhas
do `monitoring.sh` na crontab (`sudo crontab -e`, `#` no começo) e reiniciar.
A crontab muda, mas o script não.

## Parte bônus

Esta parte não estava nas imagens da folha; vale para o caso de o avaliador
chegar a ela. O bônus só é avaliado se a parte obrigatória estiver perfeita.

**Partições.** O `lsblk` mostrado em [Hostname e
partições](#hostname-e-partições) segue o exemplo do bônus: além do `root`,
`swap` e `home`, os volumes `var`, `srv`, `tmp` e `var-log`, tudo dentro da
partição criptografada.

**WordPress com lighttpd, MariaDB e PHP.**

```bash
sudo systemctl status lighttpd mariadb
sudo ufw status
```

No computador, abra `http://localhost:<porta do host para a 80>`: o site do
WordPress aparece. Explique o papel de cada um: o **lighttpd** é o servidor web
(recebe as requisições na porta 80), o **PHP** roda o código do WordPress
(pelo FastCGI, chamado pelo lighttpd), e o **MariaDB** é o banco onde ficam os
posts, os usuários e as configurações do site.

**Serviço livre: Fail2ban.** Explique o que ele faz e por que foi escolhido
(o README tem a justificativa) e mostre:

```bash
sudo fail2ban-client status sshd
```

O passo a passo e o teste de banimento estão em
[Instalar o Fail2ban](./instalar-fail2ban.md).
