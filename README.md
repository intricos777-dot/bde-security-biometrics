# BDE Security & Biometrics Overhaul
Root-level bioelectrical biometrics for Linux PAM + filesystem security + browser bridge.

## What This Is
- `pam/` — systemd socket-activated daemon + PAM conversation helper
- `aur/` — Arch/Garuda PKGBUILD
- `scripts/` — installer for both distros
- `docs/` — integration guides (Garuda repo, Kali repo, PAM stack)

## Quick Install

### Garuda Linux (BlackArch-style pacman repo)
```bash
sudo pacman -Syy
sudo pacman -S bde-security-biometrics
```

### Kali Linux (apt repo)
```bash
echo "deb https://repo.intricos777-dot.com/bde-security-biometrics/debian kali-rolling main" | \
  sudo tee /etc/apt/sources.list.d/bde-security-biometrics.list
sudo apt update && sudo apt install bde-security-biometrics
```

## Docs
- `docs/garuda-repo-setup.md` — patch pacman.conf
- `docs/kali-repo-setup.md` — add apt repo
- `docs/pam-bde-integration.md` — PAM stack configuration

## Security
Bioelectrical biometrics authenticate against a local Unix socket. No cloud required. Keys stay on disk via LUKS + pam_encfs.
