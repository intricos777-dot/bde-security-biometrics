# Repo Push Checklist

Status as of 2026-09-29. Each box reflects a check that was actually run, not an
assumption. Two items remain open and say why.

## Contents
- [x] `README.md` is accurate and all referenced directories/files exist
      — every repo path it names is present. `/var/lib/bde-daemon/` is a runtime
      path created by the installer, not a repo path, so it is not a miss.
- [x] `docs/garuda-repo-setup.md` contains the exact `pacman.conf` repo block
      — `[bde-security-biometrics]` block present, with Server and SigLevel.
      See the open item below: `SigLevel = Optional TrustAll` should change.
- [x] `docs/kali-repo-setup.md` contains the exact `sources.list.d` line
- [x] `docs/pam-bde-integration.md` documents PAM stack edits for all target
      services — sudo, login, and KDE/GDM are each covered
- [x] `aur/PKGBUILD` install paths match the actual file locations in the repo
      — was broken: `source=()` used flat filenames that do not exist and
      `../` paths that escape `$srcdir`, `install=` pointed at a
      `bde-security-biometrics.install` file that was never created, and
      `depends` listed `python-requests` (never imported) while omitting
      `python-numpy` / `python-sounddevice`. All 11 source paths and all 14
      install paths now resolve.
- [ ] `scripts/install-bde.sh` has been tested on a clean system
      — **NOT VERIFIED.** The script needs root (`sudo install` into `/opt`,
      `/etc/pam.d`, `systemctl enable`) and touches the live PAM stack, so it
      was not run. Its dead `/home/sin/workspace` path is fixed and it delegates
      environment setup to `scripts/bootstrap-venv.sh`, which *was* run
      successfully. The system-level half remains untested by design.
- [x] No secrets, keys, or tokens committed
      — scanned every tracked file for private-key blocks, api-key/secret/token
      assignments. Clean.
- [x] Git tags match `pkgver` in `aur/PKGBUILD` (`v1.0.0`, etc.)
      — `pkgver=1.0.0`, tag `v1.0.0` created.

## Open, and why

1. **`SigLevel = Optional TrustAll`** in `docs/garuda-repo-setup.md`. This
   disables package signature checking for anyone who follows the doc, in a
   security product's own install instructions. Should be
   `SigLevel = Required DatabaseOptional` (or `TrustedOnly`) with a signed
   `bde-keyring` package. Not changed unilaterally because it alters your
   release policy and needs the keyring to exist first.
2. **`sha256sums=('SKIP' ...)`** for all 11 local sources. Works for a local
   build, but means the package does not verify its own inputs.

## Third-party code

No other coder's source is in this repository. The vendored `.venv/` tree that
used to be committed has been removed from the working tree **and** from git
history. Its two dependencies are now *declared* in `requirements.txt` and
fetched from PyPI at install time by `scripts/bootstrap-venv.sh`, verified
working at the same pinned versions (numpy 2.4.6, sounddevice 0.5.6). Fetching
a dependency is not the same as redistributing it, so nothing of anyone else's
is stored here.

## Commands
```bash
git status --short
git diff --stat
git log --oneline -5
```
