set -euo pipefail
sudo install -Dm755 /home/sin/Projects/bde-security-biometrics/pam/daemon/bde-daemon.py /opt/bde/daemon/bde-daemon.py
sudo install -Dm755 /home/sin/Projects/bde-security-biometrics/pam/modules/bde-auth /usr/local/bin/bde-auth
sudo install -Dm644 /home/sin/Projects/bde-security-biometrics/pam/daemon/bde-daemon.service /etc/systemd/system/bde-daemon.service
sudo install -Dm644 /home/sin/Projects/bde-security-biometrics/pam/modules/bde-auth.pam /etc/pam.d/bde-auth
sudo systemctl daemon-reload
sudo systemctl enable --now bde-daemon.service
echo 'BDE installed'
