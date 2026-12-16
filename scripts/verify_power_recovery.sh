#!/usr/bin/env bash
# PETTR Read-Only Power-Outage Recovery Pre-Flight Audit
# Run before travelling:
#   bash scripts/verify_power_recovery.sh

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

PASS_COUNT=0
WARN_COUNT=0
FAIL_COUNT=0

report_pass() { PASS_COUNT=$((PASS_COUNT + 1)); echo "[PASS] $*"; }
report_warn() { WARN_COUNT=$((WARN_COUNT + 1)); echo "[WARN] $*"; }
report_fail() { FAIL_COUNT=$((FAIL_COUNT + 1)); echo "[FAIL] $*"; }

echo "=== PETTR Power-Outage Recovery Pre-Flight Audit ==="
echo "Repo: $REPO_DIR"
echo ""

# 1. Check for unattended boot blockers: LUKS encrypted root
if lsblk -o NAME,FSTYPE,MOUNTPOINT 2>/dev/null | grep -qi 'crypto_LUKS'; then
  report_fail "crypto_LUKS encrypted partition detected — unattended cold boot may hang for passphrase unless Tang/Clevis auto-unlock is configured."
else
  report_pass "No blocking crypto_LUKS root partition detected."
fi

# 2. Check GRUB unattended boot settings
if [[ -f /etc/default/grub ]]; then
  if grep -qE '^GRUB_RECORDFAIL_TIMEOUT=([0-9]|10)$' /etc/default/grub; then
    report_pass "GRUB_RECORDFAIL_TIMEOUT is configured (<= 10s)."
  else
    report_fail "GRUB_RECORDFAIL_TIMEOUT is missing or >10s in /etc/default/grub (dirty shutdown can hang GRUB menu indefinitely)."
  fi

  if grep -q 'fsck.repair=yes' /etc/default/grub; then
    report_pass "fsck.repair=yes configured in /etc/default/grub."
  else
    report_warn "fsck.repair=yes not found in /etc/default/grub."
  fi
else
  report_warn "/etc/default/grub not found (cannot verify GRUB settings)."
fi

if [[ -f /proc/cmdline ]]; then
  if grep -q 'fsck.repair=yes' /proc/cmdline; then
    report_pass "Active kernel cmdline includes fsck.repair=yes."
  else
    report_warn "Active /proc/cmdline missing fsck.repair=yes (run harden_power_recovery.sh or reboot after update-grub)."
  fi
fi

# 3. Check /etc/fstab secondary (non-OS) mounts have nofail
if [[ -f /etc/fstab ]]; then
  bad_fstab="$(awk '$1 !~ /^#/ && NF >= 4 && $2 != "/" && $2 != "/boot" && $2 != "/boot/efi" && $2 != "none" && $3 != "swap" && $4 !~ /nofail/ {print $2}' /etc/fstab || true)"
  if [[ -n "$bad_fstab" ]]; then
    report_warn "Secondary /etc/fstab mount(s) missing 'nofail': $(echo "$bad_fstab" | tr '\n' ' ')"
  else
    report_pass "All secondary /etc/fstab mounts include 'nofail' (or none configured)."
  fi
fi

# 4. Check core systemd services & watchdog
for svc in docker.service containerd.service tailscaled.service ssh.service pettr-net-watchdog.timer; do
  if systemctl is-enabled --quiet "$svc" 2>/dev/null; then
    report_pass "${svc} is enabled on boot."
  else
    if [[ "$svc" == "ssh.service" ]] && systemctl is-enabled --quiet sshd.service 2>/dev/null; then
      report_pass "sshd.service is enabled on boot."
    else
      report_fail "${svc} is NOT enabled on boot."
    fi
  fi
done

ntp_ok=0
for ntpsvc in systemd-timesyncd.service chrony.service ntpsec.service ntp.service ntpd.service; do
  if systemctl is-enabled --quiet "$ntpsvc" 2>/dev/null; then
    report_pass "Time sync daemon enabled on boot: ${ntpsvc}."
    ntp_ok=1
    break
  fi
done
if [[ "$ntp_ok" -eq 0 ]]; then
  if command -v timedatectl >/dev/null 2>&1 && [[ "$(timedatectl show -p NTP --value 2>/dev/null || echo 'no')" == "yes" ]]; then
    report_pass "NTP time synchronization enabled via timedatectl."
  else
    report_fail "No NTP time-sync service enabled on boot (install & enable: sudo apt install -y systemd-timesyncd && sudo systemctl enable --now systemd-timesyncd)."
  fi
fi

if systemctl list-unit-files ollama.service --no-legend 2>/dev/null | grep -q 'ollama.service'; then
  if systemctl is-enabled --quiet ollama.service 2>/dev/null; then
    report_pass "ollama.service is enabled on boot."
  else
    report_warn "ollama.service is installed but NOT enabled on boot."
  fi
fi

if [[ -f /etc/systemd/system/docker.service.d/10-wait-network-tailscale.conf ]]; then
  report_pass "Docker systemd ordering drop-in present (waits for network-online & tailscaled)."
else
  report_warn "Docker systemd ordering drop-in missing (/etc/systemd/system/docker.service.d/10-wait-network-tailscale.conf)."
fi

# 5. Check Docker container restart policy, health, and /var/run/tailscale parent mount
if command -v docker >/dev/null 2>&1; then
  if docker ps -a --format '{{.Names}}' 2>/dev/null | grep -qx 'pettr-app'; then
    rp="$(docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' pettr-app 2>/dev/null || echo '')"
    hl="$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' pettr-app 2>/dev/null || echo '')"
    if [[ "$rp" == "unless-stopped" || "$rp" == "always" ]]; then
      report_pass "pettr-app RestartPolicy=${rp}, status=${hl}."
    else
      report_fail "pettr-app RestartPolicy='${rp}' (expected 'unless-stopped')."
    fi

    mounts="$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' pettr-app 2>/dev/null || echo '')"
    if echo "$mounts" | grep -q '/var/run/tailscale:/var/run/tailscale'; then
      report_pass "pettr-app mounts parent /var/run/tailscale directory (cold-boot race safe)."
    elif echo "$mounts" | grep -q '/var/run/tailscale/tailscaled.sock'; then
      report_warn "pettr-app still mounts tailscaled.sock directly; recreate container with updated docker-compose.yml (docker compose up -d)."
    fi
  else
    report_warn "Docker container 'pettr-app' not currently created."
  fi
fi

# 6. Check Tailscale connectivity & Node Key Expiry
if command -v tailscale >/dev/null 2>&1; then
  ts_check="$(tailscale status --json 2>/dev/null | python3 -c "
import sys, json, datetime
try:
    d = json.load(sys.stdin)
    state = d.get('BackendState', '')
    self_info = d.get('Self') or {}
    online = 'true' if self_info.get('Online') is True else 'false'
    ke = self_info.get('KeyExpiry', '')
    print(state + '|' + online + '|' + str(ke or ''))
except Exception:
    print('|false|')
" 2>/dev/null || echo '|false|')"
  IFS='|' read -r ts_state ts_online ts_expiry <<< "$ts_check"
  if [[ "$ts_state" == "Running" && "$ts_online" == "true" ]]; then
    report_pass "Tailscale BackendState=Running, Self.Online=true."
  elif [[ "$ts_state" == "Running" ]]; then
    report_fail "Tailscale BackendState=Running but Self.Online=false (daemon lost control-plane / Wi-Fi link)."
  else
    report_fail "Tailscale BackendState='${ts_state}', Self.Online=${ts_online} (expected Running & true)."
  fi

  if [[ -z "$ts_expiry" || "$ts_expiry" == "0001-01-01T00:00:00Z" || "$ts_expiry" == "None" ]]; then
    report_pass "Tailscale node Key Expiry appears disabled."
  else
    report_warn "Tailscale Key Expiry is active (${ts_expiry}). Disable key expiry for this machine in the Tailscale Admin Console before travelling!"
  fi
else
  report_warn "tailscale CLI not found."
fi

# 6b. Check Dorm / Headless Wi-Fi Readiness
WIFI_IFACES=()
for wdir in /sys/class/net/*/wireless; do
  [[ -e "$wdir" ]] || continue
  WIFI_IFACES+=("$(basename "$(dirname "$wdir")")")
done

if [[ "${#WIFI_IFACES[@]}" -gt 0 ]]; then
  if command -v rfkill >/dev/null 2>&1; then
    if rfkill list wifi 2>/dev/null | grep -qiE 'Soft blocked: yes|Hard blocked: yes'; then
      report_fail "Wi-Fi radio is blocked by rfkill (run: sudo rfkill unblock wifi)."
    else
      report_pass "Wi-Fi radio is unblocked in rfkill."
    fi
  fi

  if command -v iw >/dev/null 2>&1; then
    for wiface in "${WIFI_IFACES[@]}"; do
      ps_state="$(iw dev "$wiface" get power_save 2>/dev/null | awk -F': ' '{print tolower($2)}' || true)"
      if [[ "$ps_state" == "off" ]]; then
        report_pass "Wi-Fi power_save is off on ${wiface}."
      elif [[ -n "$ps_state" ]]; then
        report_warn "Wi-Fi power_save is '${ps_state}' on ${wiface} (expected 'off'; run sudo bash scripts/harden_power_recovery.sh)."
      fi
    done
  fi

  if command -v nmcli >/dev/null 2>&1 && systemctl is-active --quiet NetworkManager 2>/dev/null; then
    if [[ -f /etc/NetworkManager/conf.d/10-pettr-wifi-resilience.conf ]]; then
      report_pass "NetworkManager Wi-Fi resilience config present (/etc/NetworkManager/conf.d/10-pettr-wifi-resilience.conf)."
    else
      report_warn "NetworkManager Wi-Fi resilience config missing (run sudo bash scripts/harden_power_recovery.sh)."
    fi

    wifi_profiles=0
    while IFS=: read -r cname ctype; do
      [[ -n "$cname" && "$ctype" == "802-11-wireless" ]] || continue
      wifi_profiles=$((wifi_profiles + 1))
      ac="$(nmcli -g connection.autoconnect connection show "$cname" 2>/dev/null || echo '')"
      retries="$(nmcli -g connection.autoconnect-retries connection show "$cname" 2>/dev/null || echo '')"
      perms="$(nmcli -g connection.permissions connection show "$cname" 2>/dev/null || echo '')"
      psk_flags="$(nmcli -g 802-11-wireless-security.psk-flags connection show "$cname" 2>/dev/null || echo '0')"
      eap_flags="$(nmcli -g 802-1x.password-flags connection show "$cname" 2>/dev/null || echo '0')"

      if [[ "$ac" == "yes" ]]; then
        report_pass "Wi-Fi profile '${cname}' connection.autoconnect=yes."
      else
        report_fail "Wi-Fi profile '${cname}' connection.autoconnect='${ac}' (expected 'yes')."
      fi

      if [[ "$retries" == "0" ]]; then
        report_pass "Wi-Fi profile '${cname}' connection.autoconnect-retries=0 (retries indefinitely for slow dorm APs)."
      else
        report_fail "Wi-Fi profile '${cname}' connection.autoconnect-retries='${retries}' (expected '0' so NM doesn't stop after ~4 attempts!)."
      fi

      if [[ -z "$perms" ]]; then
        report_pass "Wi-Fi profile '${cname}' is system-wide (empty connection.permissions)."
      else
        report_fail "Wi-Fi profile '${cname}' is user-scoped (permissions='${perms}'); headless boot has no desktop session!"
      fi

      if [[ "${psk_flags:-0}" == "0" && "${eap_flags:-0}" == "0" ]]; then
        report_pass "Wi-Fi profile '${cname}' credentials stored system-wide (flags=0)."
      else
        report_fail "Wi-Fi profile '${cname}' stores password in user keyring (psk-flags=${psk_flags}, 802-1x=${eap_flags}); headless boot cannot unlock it!"
      fi
    done < <(nmcli -t -f NAME,TYPE connection show 2>/dev/null || true)

    if [[ "$wifi_profiles" -eq 0 ]]; then
      report_warn "NetworkManager is active but no saved 802-11-wireless profile was found."
    fi
  elif ls /etc/netplan/*.yaml >/dev/null 2>&1 && grep -q 'wifis:' /etc/netplan/*.yaml 2>/dev/null; then
    if grep -q 'optional: true' /etc/netplan/*.yaml 2>/dev/null; then
      report_pass "Netplan wifis config sets optional: true."
    else
      report_warn "Netplan wifis config missing 'optional: true' (systemd-networkd-wait-online may delay boot)."
    fi
  fi

  if [[ -f /usr/local/sbin/pettr-net-watchdog.sh ]]; then
    if grep -q 'tailscale_is_online' /usr/local/sbin/pettr-net-watchdog.sh && grep -q 'reload_wifi_drivers' /usr/local/sbin/pettr-net-watchdog.sh; then
      report_pass "Installed pettr-net-watchdog.sh includes Self.Online liveness check & Wi-Fi driver reload escalation."
    else
      report_warn "Installed /usr/local/sbin/pettr-net-watchdog.sh is outdated (re-run: sudo bash scripts/harden_power_recovery.sh)."
    fi
  fi

  gw_ip="$(ip -4 route show default 2>/dev/null | awk '/^default/ {print $3; exit}')"
  if [[ -n "$gw_ip" ]] && ping -c 1 -W 3 "$gw_ip" >/dev/null 2>&1; then
    report_pass "Default gateway reachable (${gw_ip})."
  elif { command -v curl >/dev/null 2>&1 && curl -fsSI --max-time 4 https://controlplane.tailscale.com >/dev/null 2>&1; } || \
       python3 -c "import socket; s=socket.create_connection(('controlplane.tailscale.com', 443), timeout=4); s.close()" >/dev/null 2>&1; then
    report_pass "Outbound HTTPS reachable (controlplane.tailscale.com:443; gateway ${gw_ip:-none} blocks ICMP ping, normal on dorm Wi-Fi)."
  else
    report_warn "Neither gateway (${gw_ip:-none}) nor outbound HTTPS reachable right now."
  fi
  report_warn "Dorm Wi-Fi check (cannot automate): verify this SSID has NO browser captive portal (use dorm/campus IoT SSID if required, or ensure campus 802.1X password won't expire during trip)."
fi

# 7. Check SQLite DB integrity & recent backup
DB_PATH="${REPO_DIR}/data/pettr.sqlite"
if [[ ! -f "$DB_PATH" && -f "${REPO_DIR}/pettr.sqlite" ]]; then
  DB_PATH="${REPO_DIR}/pettr.sqlite"
fi
if [[ -f "$DB_PATH" ]] && command -v sqlite3 >/dev/null 2>&1; then
  qc="$(sqlite3 "$DB_PATH" "PRAGMA quick_check;" 2>/dev/null || echo "error")"
  if [[ "$qc" == "ok" ]]; then
    report_pass "SQLite integrity quick_check=ok (${DB_PATH})."
  else
    report_fail "SQLite integrity check returned '${qc}' (${DB_PATH})."
  fi
elif [[ -f "$DB_PATH" ]] && command -v docker >/dev/null 2>&1 && docker inspect -f '{{.State.Running}}' pettr-app 2>/dev/null | grep -qx 'true'; then
  qc="$(docker exec pettr-app sqlite3 /app/data/pettr.sqlite "PRAGMA quick_check;" 2>/dev/null || echo "error")"
  if [[ "$qc" == "ok" ]]; then
    report_pass "SQLite integrity quick_check=ok via pettr-app container (/app/data/pettr.sqlite)."
  else
    report_fail "SQLite integrity check via container returned '${qc}'."
  fi
elif [[ -f "$DB_PATH" ]]; then
  report_warn "sqlite3 CLI not installed on host and pettr-app not running; install sqlite3 or start container to check DB integrity."
else
  report_warn "No SQLite database found at ${REPO_DIR}/data/pettr.sqlite or ${REPO_DIR}/pettr.sqlite."
fi

BACKUP_DIR="${REPO_DIR}/backups"
latest_zip="$(ls -1t "${BACKUP_DIR}"/PETTR_*.zip 2>/dev/null | head -n1 || true)"
if [[ -n "$latest_zip" ]]; then
  report_pass "Latest local backup archive found: $(basename "$latest_zip")"
else
  report_warn "No PETTR_*.zip backup archive found in ${BACKUP_DIR}. Trigger a pre-trip backup in Settings -> Backups & Sync."
fi

echo ""
echo "-------------------------------------------------------------------"
echo " Hardware Checklist (verify physically — cannot read from OS):"
echo "  1. Shuttle DH610 Jumper JP01 set to pins 1-2 (Always-On)"
echo "  2. BIOS: Restore AC Power Loss = Power On"
echo "  3. Server plugged directly into wall/surge protector & dorm Wi-Fi SSID"
echo "     has no captive portal (run one simulated unplug test before leaving!)"
echo "-------------------------------------------------------------------"
echo "Summary: PASS=${PASS_COUNT} WARN=${WARN_COUNT} FAIL=${FAIL_COUNT}"

if [[ "$FAIL_COUNT" -gt 0 ]]; then
  exit 1
fi
exit 0
