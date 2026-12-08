#!/usr/bin/env bash
# PETTR Ubuntu Host Power-Outage Recovery Hardening Script
# Run once with sudo on your Shuttle DH610 Ubuntu Server before an outage/trip:
#   sudo bash scripts/harden_power_recovery.sh

set -euo pipefail

if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
  echo "[FAIL] Please run as root (e.g., sudo bash scripts/harden_power_recovery.sh)"
  exit 1
fi

log_info() { echo "[INFO] $*"; }
log_pass() { echo "[PASS] $*"; }
log_warn() { echo "[WARN] $*"; }

# ---------------------------------------------------------------------------
# 1. Harden GRUB against indefinite recordfail / fsck prompts on dirty reboot
# ---------------------------------------------------------------------------
GRUB_FILE="/etc/default/grub"
if [[ -f "$GRUB_FILE" ]]; then
  cp "$GRUB_FILE" "${GRUB_FILE}.pettr.bak"

  if grep -qE '^[#[:space:]]*GRUB_RECORDFAIL_TIMEOUT=' "$GRUB_FILE"; then
    sed -i 's/^[#[:space:]]*GRUB_RECORDFAIL_TIMEOUT=.*/GRUB_RECORDFAIL_TIMEOUT=5/' "$GRUB_FILE"
  else
    printf '\nGRUB_RECORDFAIL_TIMEOUT=5\n' >> "$GRUB_FILE"
  fi

  if grep -q '^GRUB_CMDLINE_LINUX_DEFAULT=' "$GRUB_FILE"; then
    cur_line="$(grep '^GRUB_CMDLINE_LINUX_DEFAULT=' "$GRUB_FILE" | head -n1)"
    cur_val="${cur_line#GRUB_CMDLINE_LINUX_DEFAULT=}"
    cur_val="${cur_val%\"}"
    cur_val="${cur_val#\"}"
    [[ "$cur_val" == *"fsck.mode="* ]] || cur_val="${cur_val} fsck.mode=auto"
    [[ "$cur_val" == *"fsck.repair="* ]] || cur_val="${cur_val} fsck.repair=yes"
    cur_val="$(echo "$cur_val" | xargs)"
    sed -i "s|^GRUB_CMDLINE_LINUX_DEFAULT=.*|GRUB_CMDLINE_LINUX_DEFAULT=\"${cur_val}\"|" "$GRUB_FILE"
  else
    printf 'GRUB_CMDLINE_LINUX_DEFAULT="quiet splash fsck.mode=auto fsck.repair=yes"\n' >> "$GRUB_FILE"
  fi

  if command -v update-grub >/dev/null 2>&1; then
    update-grub
    log_pass "Updated /etc/default/grub (GRUB_RECORDFAIL_TIMEOUT=5, fsck.mode=auto, fsck.repair=yes)"
  else
    log_warn "update-grub not found; verify GRUB configuration manually."
  fi
else
  log_warn "$GRUB_FILE not found; skipping GRUB hardening."
fi

# ---------------------------------------------------------------------------
# 2. Ensure core daemons are enabled on cold boot
# ---------------------------------------------------------------------------
for svc in docker containerd tailscaled ollama systemd-timesyncd ssh; do
  if systemctl list-unit-files "${svc}.service" --no-legend 2>/dev/null | grep -q "${svc}.service"; then
    systemctl enable "$svc" >/dev/null 2>&1 || true
    log_pass "Enabled boot service: ${svc}.service"
  else
    log_info "Optional service not installed, skipping: ${svc}.service"
  fi
done

# ---------------------------------------------------------------------------
# 3. Order Docker start after network-online.target & tailscaled.service
# ---------------------------------------------------------------------------
mkdir -p /etc/systemd/system/docker.service.d
cat > /etc/systemd/system/docker.service.d/10-wait-network-tailscale.conf << 'EOF'
[Unit]
Wants=network-online.target tailscaled.service
After=network-online.target tailscaled.service
EOF
log_pass "Configured /etc/systemd/system/docker.service.d/10-wait-network-tailscale.conf"

# ---------------------------------------------------------------------------
# 4. Enable systemd hardware watchdog against post-brownout kernel lockups
# ---------------------------------------------------------------------------
mkdir -p /etc/systemd/system.conf.d
cat > /etc/systemd/system.conf.d/10-watchdog.conf << 'EOF'
[Manager]
RuntimeWatchdogSec=60s
RebootWatchdogSec=5min
EOF
log_pass "Configured systemd hardware watchdog (/etc/systemd/system.conf.d/10-watchdog.conf)"

# ---------------------------------------------------------------------------
# 5. Install Network, Tailscale & PETTR Auto-Recovery Watchdog (every 3 min)
#    Handles routers/modems that take 2-5 min longer than the PC to recover.
# ---------------------------------------------------------------------------
cat > /usr/local/sbin/pettr-net-watchdog.sh << 'EOF'
#!/usr/bin/env bash
set -u

log_wd() {
  logger -t pettr-net-watchdog "$*" || true
}

has_default_route() {
  ip -4 route show default 2>/dev/null | grep -q '^default '
}

tailscale_is_running() {
  local st=""
  if command -v tailscale >/dev/null 2>&1; then
    st="$(tailscale status --json 2>/dev/null | python3 -c "import sys,json; print(json.load(sys.stdin).get('BackendState',''))" 2>/dev/null || true)"
  fi
  [[ "$st" == "Running" ]]
}

# Recover LAN link / DHCP lease if building router came up after PC booted
if ! has_default_route; then
  log_wd "No IPv4 default route detected; attempting network recovery."
  if command -v netplan >/dev/null 2>&1; then
    netplan apply >/dev/null 2>&1 || true
  elif command -v networkctl >/dev/null 2>&1; then
    networkctl reconfigure --all >/dev/null 2>&1 || true
  elif command -v dhclient >/dev/null 2>&1; then
    dhclient >/dev/null 2>&1 || true
  fi
  sleep 5
fi

# Once default route exists, verify Tailscale mesh daemon is Running
if has_default_route && command -v tailscale >/dev/null 2>&1; then
  if ! tailscale_is_running; then
    log_wd "Default route is up but tailscaled is not Running; restarting tailscaled.service."
    systemctl restart tailscaled || true
    sleep 4
  fi
fi

# Verify PETTR container is running if configured on Docker
if command -v docker >/dev/null 2>&1 && systemctl is-active --quiet docker; then
  if docker ps -a --format '{{.Names}}' 2>/dev/null | grep -qx 'pettr-app'; then
    c_state="$(docker inspect -f '{{.State.Status}}' pettr-app 2>/dev/null || echo 'unknown')"
    if [[ "$c_state" != "running" ]]; then
      log_wd "Container pettr-app state is '${c_state}'; starting pettr-app."
      docker start pettr-app >/dev/null 2>&1 || true
    fi
  fi
fi
EOF
chmod 0755 /usr/local/sbin/pettr-net-watchdog.sh

cat > /etc/systemd/system/pettr-net-watchdog.service << 'EOF'
[Unit]
Description=PETTR Network, Tailscale & Container Auto-Recovery Watchdog
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/pettr-net-watchdog.sh
EOF

cat > /etc/systemd/system/pettr-net-watchdog.timer << 'EOF'
[Unit]
Description=Run PETTR Network & Tailscale Recovery Watchdog every 3 minutes

[Timer]
OnBootSec=90s
OnUnitActiveSec=3min
AccuracySec=15s
Unit=pettr-net-watchdog.service

[Install]
WantedBy=timers.target
EOF

systemctl daemon-reload
systemctl enable --now pettr-net-watchdog.timer
log_pass "Installed & started pettr-net-watchdog.timer (checks every 3 min after 90s boot delay)"

echo ""
echo "==================================================================="
echo " Hardening complete! Next, run the read-only pre-flight audit:"
echo "   bash scripts/verify_power_recovery.sh"
echo " Reminder: Verify BIOS 'Restore AC Power Loss = Power On' and"
echo " Shuttle DH610 JP01 (pins 1-2) physically before travelling."
echo "==================================================================="
