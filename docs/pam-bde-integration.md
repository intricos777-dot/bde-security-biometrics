# BDE PAM integration

## Install daemon
```bash
sudo -S -p '' /home/sin/Projects/bde-security-biometrics/scripts/install-bde.sh
```

## Enroll biometric sample
```bash
echo -n "my-bio-sample" | /usr/local/bin/bde-auth --enroll user
```

## Add to PAM stack
Edit `/etc/pam.d/sudo`, `/etc/pam.d/login`, `/etc/pam.d/gdm-password`:
```
auth sufficient /usr/local/bin/bde-auth
auth required pam_deny.so
```

## Service files
- systemd: `/etc/systemd/system/bde-daemon.service`
- socket: `/var/run/bde-daemon.sock`
- state: `/var/lib/bde-daemon/`
