*This project has been created as part of the 42 curriculum by macoelho.*

# Born2beRoot

## Description

Born2beRoot is an introduction to virtualization and system administration.
The goal is to install a minimal server in a virtual machine, with no
graphical interface, and harden it by following strict rules: encrypted LVM
partitions, an SSH service on port 4242 that refuses root logins, a firewall
that leaves only the needed ports open, a strong password policy, a strict
`sudo` configuration and a `monitoring.sh` script that broadcasts the state of
the server to every terminal every 10 minutes.

The repository holds only this README and `signature.txt`, the SHA-1
signature of the virtual machine's disk (`Born2beRoot.vdi`). The virtual
machine itself is not part of the repository.

## Instructions

### Check the signature

The signature in `signature.txt` must match the disk of the virtual machine.
From the folder where VirtualBox stores the machine (`~/VirtualBox VMs/` on
Linux and macOS):

```bash
shasum Born2beRoot.vdi        # macOS
sha1sum Born2beRoot.vdi       # Linux
```

Starting the virtual machine changes the disk and therefore the signature.
Each evaluation starts from a disk with no snapshot; a snapshot is created at
the beginning of the evaluation and deleted at the end of it.

### Start and connect

1. Open VirtualBox and start the `Born2beRoot` machine.
2. Type the encryption passphrase to unlock the disk, then log in as
   `macoelho`.
3. To connect through SSH from the host, add a port forwarding rule in
   VirtualBox (Settings → Network → Adapter 1 (NAT) → Port Forwarding) from a
   host port to guest port 4242, then:

   ```bash
   ssh macoelho@localhost -p <host port>
   ```

4. The WordPress site is served by lighttpd on guest port 80; forward a host
   port to it the same way and open `http://localhost:<host port>` in a
   browser.

### Useful checks inside the machine

```bash
hostnamectl                        # hostname: macoelho42
lsblk                              # partitions, encryption and LVM
sudo ufw status numbered           # firewall rules
sudo systemctl status ssh          # SSH service
sudo aa-status                     # AppArmor
groups macoelho                    # user42 and sudo
sudo chage -l macoelho             # password ageing
sudo crontab -l                    # monitoring.sh every 10 minutes
sudo fail2ban-client status sshd   # SSH jail of Fail2ban
```

## Project description

### Operating system: Debian

The machine runs the latest stable version of Debian.

Debian was chosen because it is the system recommended for a first contact
with system administration: its installer is simple, its documentation and
community are large, and the tools the project asks for (`apt`, AppArmor,
UFW) come ready or are one package away.

- **Advantages:** very stable releases, huge package repository, large
  community, simple configuration, free of any company's control.
- **Disadvantages:** packages are older than in rolling distributions, and it
  is less common than Red Hat-based systems in some corporate environments.

### Design choices

**Partitioning.** The disk follows the bonus structure: a `/boot` partition
outside the encryption, and an encrypted partition (LUKS) that holds an LVM
volume group with these logical volumes:

| Logical volume | Mount point | Why it is separate |
| --- | --- | --- |
| `root` | `/` | the system itself |
| `swap` | `[SWAP]` | memory overflow |
| `home` | `/home` | users' files cannot fill the system disk |
| `var` | `/var` | variable data (package cache, databases) |
| `srv` | `/srv` | data served by the machine |
| `tmp` | `/tmp` | temporary files cannot fill the system disk |
| `var-log` | `/var/log` | logs cannot fill `/var` |

LVM lets a volume grow later without repartitioning the disk, and the
encryption protects the data if the disk is copied. Each volume is sized for
its use, to avoid wasting disk space.

**Security policies.**

- SSH (`/etc/ssh/sshd_config`) listens on port 4242 only, with
  `PermitRootLogin no`.
- UFW is enabled at boot and allows only port 4242 (SSH) and port 80 (the
  WordPress site).
- AppArmor is enabled at boot.
- Password ageing (`/etc/login.defs`, applied to existing users with
  `chage`): passwords expire every 30 days, cannot be changed again before 2
  days and the user is warned 7 days before they expire.
- Password strength (`pam_pwquality`, in `/etc/pam.d/common-password`): at
  least 10 characters, with an uppercase letter, a lowercase letter and a
  digit; no more than 3 identical consecutive characters; no user name inside
  the password; at least 7 characters that were not in the previous password
  (this last rule does not apply to root). Root follows the rest of the
  policy.
- `sudo` (in `/etc/sudoers.d/`): 3 password attempts, a custom message on a
  wrong password, every command logged with its input and output in
  `/var/log/sudo/`, TTY required, and a restricted `secure_path`.

**User management.** Besides `root`, the user `macoelho` exists and belongs to
the `user42` and `sudo` groups. The hostname is `macoelho42`. All passwords,
root included, were changed after the policy was in place, so they all follow
it.

**Services installed.**

- `openssh-server`: remote access on port 4242.
- `ufw`: firewall.
- `sudo`: administration with the rules above.
- `libpam-pwquality`: password strength rules.
- `cron` with `monitoring.sh`: a bash script that, at startup and every 10
  minutes, uses `wall` to show the architecture and kernel, physical and
  virtual CPUs, RAM, disk and CPU usage, the last boot, whether LVM is in use,
  active TCP connections, logged users, the IPv4 and MAC addresses and the
  number of commands run with `sudo`.
- WordPress, served by `lighttpd` with `PHP` (FastCGI) and the `MariaDB`
  database.
- `fail2ban`, the extra service of the bonus: it reads the SSH logs and bans,
  through the firewall, the IP addresses that fail to log in too many times on
  port 4242.

**Why Fail2ban.** SSH is the only door of the server that is always open, so
it is the first target of password-guessing attacks. The strong password
policy makes each guess unlikely to succeed; Fail2ban stops the guessing
itself, banning the attacker for a while after a few failures. It needs no
new open port and no change to the firewall rules of the mandatory part. Its
configuration is in `/etc/fail2ban/jail.local`, with the `sshd` jail enabled
on port 4242.

### Debian vs Rocky Linux

- **Origin:** Debian is a community project; Rocky Linux is a rebuild of Red
  Hat Enterprise Linux (RHEL).
- **Packages:** Debian uses `.deb` packages and `apt`; Rocky uses `.rpm`
  packages and `dnf`.
- **Security module and firewall:** Debian ships AppArmor and uses UFW; Rocky
  ships SELinux and uses firewalld.
- **Strengths:** Debian is simple, very stable and has a huge repository;
  Rocky is binary compatible with RHEL and common in companies.
- **Weaknesses:** Debian's packages are older; Rocky is harder to set up
  (SELinux, firewalld).

### AppArmor vs SELinux

Both are mandatory access control systems: they limit what each program can
do, even when it runs as root.

- **AppArmor** confines programs by **file paths**, with one profile per
  program. Profiles are easy to read and write, which makes it simpler to
  learn.
- **SELinux** confines programs by **labels** attached to every file, process
  and port. It is finer and more powerful, but its policies are much harder to
  write and debug.

### UFW vs firewalld

Both are front ends for the kernel's packet filter (netfilter).

- **UFW** (Uncomplicated Firewall) uses simple commands such as
  `ufw allow 4242`, with a fixed set of rules; it is the usual choice on
  Debian and Ubuntu.
- **firewalld** groups rules in **zones** (trust levels for networks and
  interfaces) and can change them at runtime without a restart; it is the
  default on Red Hat-based systems.

### VirtualBox vs UTM

- **VirtualBox** (Oracle) runs on Windows, Linux and Intel macOS, has a full
  graphical interface, snapshots and its own disk format (`.vdi`). This
  project uses VirtualBox.
- **UTM** is built on QEMU and is the option for Apple Silicon Macs, where
  VirtualBox support is limited; its disks use the `.qcow2` format.

## Resources

- [Debian Administrator's Handbook](https://debian-handbook.info/)
- [Debian Wiki: LVM](https://wiki.debian.org/LVM)
- [Debian Wiki: AppArmor](https://wiki.debian.org/AppArmor)
- [`ufw(8)` manual](https://manpages.debian.org/stable/ufw/ufw.8.en.html)
- [`sudoers(5)` manual](https://www.sudo.ws/docs/man/sudoers.man/)
- [`pam_pwquality(8)` manual][pwquality]
- [`login.defs(5)` manual][logindefs]
- [`wall(1)` manual][wall]
- [`crontab(5)` manual][crontab]
- [lighttpd documentation](https://redmine.lighttpd.net/projects/lighttpd/wiki)
- [WordPress installation guide][wordpress]
- [MariaDB documentation](https://mariadb.com/kb/en/documentation/)
- [`jail.conf(5)` manual (Fail2ban)][jailconf]

[pwquality]: https://manpages.debian.org/stable/libpam-pwquality/pam_pwquality.8.en.html
[logindefs]: https://manpages.debian.org/stable/login.defs/login.defs.5.en.html
[wall]: https://manpages.debian.org/stable/bsdutils/wall.1.en.html
[crontab]: https://manpages.debian.org/stable/cron/crontab.5.en.html
[jailconf]: https://manpages.debian.org/stable/fail2ban/jail.conf.5.en.html
[wordpress]: https://developer.wordpress.org/advanced-administration/before-install/howto-install/

### Use of AI

AI was used for two tasks:

- drafting and reviewing this README;
- discussing ideas for specific problems met during the setup, as a starting
  point for research.

The installation and configuration of the virtual machine, the
`monitoring.sh` script and every decision described above were done by me.
