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
# 2. Ensure core daemons are enabled on cold boot (+ NTP time sync)
# ---------------------------------------------------------------------------
for svc in docker containerd tailscaled ollama ssh; do
  if systemctl list-unit-files "${svc}.service" --no-legend 2>/dev/null | grep -q "${svc}.service"; then
    systemctl enable "$svc" >/dev/null 2>&1 || true
    log_pass "Enabled boot service: ${svc}.service"
  else
    log_info "Optional service not installed, skipping: ${svc}.service"
  fi
done

ntp_found=""
for ntpsvc in systemd-timesyncd chrony ntpsec ntp ntpd; do
  if systemctl list-unit-files "${ntpsvc}.service" --no-legend 2>/dev/null | grep -q "${ntpsvc}.service"; then
    systemctl enable --now "${ntpsvc}.service" >/dev/null 2>&1 || systemctl enable "${ntpsvc}.service" >/dev/null 2>&1 || true
    log_pass "Enabled & started NTP time sync service: ${ntpsvc}.service"
    ntp_found="$ntpsvc"
    break
  fi
done
if command -v timedatectl >/dev/null 2>&1; then
  timedatectl set-ntp true >/dev/null 2>&1 || true
fi
if [[ -z "$ntp_found" ]]; then
  log_warn "No NTP time-sync service installed (chrony/systemd-timesyncd). Install one so clock stays accurate after outages: sudo apt update && sudo apt install -y systemd-timesyncd && sudo systemctl enable --now systemd-timesyncd"
fi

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
# 4b. Dorm / Headless Wi-Fi Resilience (power-save off, infinite retries, stable MAC)
# ---------------------------------------------------------------------------
WIFI_IFACES=()
for wdir in /sys/class/net/*/wireless; do
  [[ -e "$wdir" ]] || continue
  WIFI_IFACES+=("$(basename "$(dirname "$wdir")")")
done

if [[ "${#WIFI_IFACES[@]}" -gt 0 ]]; then
  log_info "Detected Wi-Fi interface(s): ${WIFI_IFACES[*]}"
  if command -v rfkill >/dev/null 2>&1; then
    rfkill unblock wifi >/dev/null 2>&1 || true
    log_pass "Ensured Wi-Fi radio is unblocked (rfkill unblock wifi)."
  fi

  if command -v iw >/dev/null 2>&1; then
    for wiface in "${WIFI_IFACES[@]}"; do
      iw dev "$wiface" set power_save off >/dev/null 2>&1 || true
      log_pass "Disabled Wi-Fi power_save on ${wiface}."
    done
  fi

  iwlwifi_detected=0
  for wiface in "${WIFI_IFACES[@]}"; do
    mod_link="$(readlink -f "/sys/class/net/${wiface}/device/driver/module" 2>/dev/null || true)"
    if [[ "$(basename "$mod_link")" == "iwlwifi" ]]; then
      iwlwifi_detected=1
      break
    fi
  done
  if [[ "$iwlwifi_detected" -eq 1 ]] || lsmod 2>/dev/null | grep -q '^iwlwifi '; then
    mkdir -p /etc/modprobe.d
    cat > /etc/modprobe.d/99-pettr-iwlwifi.conf << 'EOF'
options iwlwifi power_save=0
options iwlmvm power_scheme=1
EOF
    log_pass "Configured /etc/modprobe.d/99-pettr-iwlwifi.conf (iwlwifi power_save=0, iwlmvm power_scheme=1)."
  fi

  if command -v nmcli >/dev/null 2>&1 && systemctl is-active --quiet NetworkManager 2>/dev/null; then
    mkdir -p /etc/NetworkManager/conf.d
    cat > /etc/NetworkManager/conf.d/10-pettr-wifi-resilience.conf << 'EOF'
[connection]
wifi.powersave = 2

[device]
wifi.scan-rand-mac-address = no
EOF
    log_pass "Configured /etc/NetworkManager/conf.d/10-pettr-wifi-resilience.conf (wifi.powersave=2, fixed MAC)."

    while IFS=: read -r cname ctype; do
      [[ -n "$cname" && "$ctype" == "802-11-wireless" ]] || continue
      nmcli connection modify "$cname" connection.autoconnect yes connection.autoconnect-retries 0 >/dev/null 2>&1 || true
      log_pass "Enabled infinite auto-reconnect on Wi-Fi profile: ${cname} (connection.autoconnect-retries 0)"
      perms="$(nmcli -g connection.permissions connection show "$cname" 2>/dev/null || true)"
      if [[ -n "$perms" ]]; then
        log_warn "Wi-Fi profile '${cname}' has connection.permissions='${perms}' (user-scoped). Clear permissions so it connects before user login!"
      fi
    done < <(nmcli -t -f NAME,TYPE connection show 2>/dev/null || true)

    systemctl reload NetworkManager >/dev/null 2>&1 || nmcli general reload >/dev/null 2>&1 || true
  fi

  if ls /etc/netplan/*.yaml >/dev/null 2>&1; then
    if grep -q 'wifis:' /etc/netplan/*.yaml 2>/dev/null; then
      if ! grep -q 'optional: true' /etc/netplan/*.yaml 2>/dev/null; then
        log_warn "Netplan wifis: found without 'optional: true' — add 'optional: true' under your Wi-Fi interface so slow dorm APs don't stall boot."
      else
        log_pass "Netplan wifis config includes 'optional: true'."
      fi
    fi
  fi
else
  log_info "No wireless interface detected under /sys/class/net/*/wireless; skipping Wi-Fi tuning."
fi

# ---------------------------------------------------------------------------
# 5. Install Network, Dorm Wi-Fi, Tailscale & PETTR Auto-Recovery Watchdog (every 2 min)
#    Handles dorm APs/routers taking 5-10+ min longer than the PC to recover.
# ---------------------------------------------------------------------------
cat > /usr/local/sbin/pettr-net-watchdog.sh << 'EOF'
#!/usr/bin/env bash
set -u

FAIL_FILE="/run/pettr-net-watchdog.fails"
REBOOT_STAMP="/var/lib/pettr-net-watchdog.last_reboot"
REBOOT_COOLDOWN_SEC=3600
MIN_UPTIME_FOR_REBOOT=1200

log_wd() {
  logger -t pettr-net-watchdog "$*" || true
}

get_wifi_ifaces() {
  local d
  for d in /sys/class/net/*/wireless; do
    [[ -e "$d" ]] || continue
    basename "$(dirname "$d")"
  done
}

has_default_route() {
  ip -4 route show default 2>/dev/null | grep -q '^default '
}

# Diagnostic helper only: local gateway ICMP must NEVER mark internet online by itself.
gateway_reachable() {
  local gw=""
  gw="$(ip -4 route show default 2>/dev/null | awk '/^default/ {print $3; exit}')"
  [[ -n "$gw" ]] && ping -c 1 -W 3 "$gw" >/dev/null 2>&1
}

check_tls_endpoint() {
  local host="$1" url="$2"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSI --max-time 4 "$url" >/dev/null 2>&1 && return 0
  fi
  python3 -c "import socket, ssl; ctx=ssl.create_default_context(); s=socket.create_connection(('${host}', 443), timeout=4); ss=ctx.wrap_socket(s, server_hostname='${host}'); ss.close()" >/dev/null 2>&1
}

https_reachable() {
  check_tls_endpoint "controlplane.tailscale.com" "https://controlplane.tailscale.com" && return 0
  check_tls_endpoint "connectivitycheck.gstatic.com" "https://connectivitycheck.gstatic.com/generate_204" && return 0
  return 1
}

tailscale_is_online() {
  command -v tailscale >/dev/null 2>&1 || return 1
  tailscale status --json 2>/dev/null | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    ok = (d.get('BackendState') == 'Running') and ((d.get('Self') or {}).get('Online') is True)
    sys.exit(0 if ok else 1)
except Exception:
    sys.exit(1)
" >/dev/null 2>&1
}

network_is_online() {
  https_reachable || tailscale_is_online
}

restart_netplan_wpa() {
  command -v systemctl >/dev/null 2>&1 || return 0
  local u
  for u in $(systemctl list-units --all --no-legend 'netplan-wpa-*.service' 2>/dev/null | awk '{print $1}'); do
    systemctl restart "$u" >/dev/null 2>&1 || true
  done
}

renew_dhcp_leases() {
  local wiface
  for wiface in $(get_wifi_ifaces); do
    if command -v networkctl >/dev/null 2>&1; then
      networkctl renew "$wiface" >/dev/null 2>&1 || networkctl reconfigure "$wiface" >/dev/null 2>&1 || true
    elif command -v dhclient >/dev/null 2>&1; then
      dhclient -r "$wiface" >/dev/null 2>&1 || true
      dhclient "$wiface" >/dev/null 2>&1 || true
    fi
  done
  if [[ -z "$(get_wifi_ifaces)" ]] && command -v dhclient >/dev/null 2>&1; then
    dhclient >/dev/null 2>&1 || true
  fi
}

recover_netplan_wpa_cli() {
  command -v wpa_cli >/dev/null 2>&1 || return 0
  local wiface
  for wiface in $(get_wifi_ifaces); do
    wpa_cli -p /run/netplan -i "$wiface" reconfigure >/dev/null 2>&1 || true
    wpa_cli -p /run/netplan -i "$wiface" reconnect >/dev/null 2>&1 || true
    wpa_cli -p /run/netplan -i "$wiface" reassociate >/dev/null 2>&1 || true
    wpa_cli -i "$wiface" reconfigure >/dev/null 2>&1 || true
    wpa_cli -i "$wiface" reconnect >/dev/null 2>&1 || true
    wpa_cli -i "$wiface" reassociate >/dev/null 2>&1 || true
  done
}

reload_wifi_drivers() {
  command -v modprobe >/dev/null 2>&1 || return 0
  local wiface mod_link drv_name reloaded=""
  for wiface in $(get_wifi_ifaces); do
    mod_link="$(readlink -f "/sys/class/net/${wiface}/device/driver/module" 2>/dev/null || true)"
    drv_name="$(basename "$mod_link")"
    [[ -n "$drv_name" && "$drv_name" != "/" && "$drv_name" != "." ]] || continue
    case " $reloaded " in
      *" $drv_name "*) continue ;;
    esac
    reloaded="${reloaded} ${drv_name}"
    log_wd "Reloading Wi-Fi kernel module '${drv_name}' for ${wiface}."
    if [[ "$drv_name" == "iwlwifi" ]]; then
      modprobe -r iwlmvm iwldvm iwlwifi >/dev/null 2>&1 || modprobe -r iwlwifi >/dev/null 2>&1 || true
    else
      modprobe -r "$drv_name" >/dev/null 2>&1 || true
    fi
    sleep 2
    modprobe "$drv_name" >/dev/null 2>&1 || true
    sleep 3
  done
}

recover_gentle() {
  local wiface
  if command -v nmcli >/dev/null 2>&1 && systemctl is-active --quiet NetworkManager 2>/dev/null; then
    nmcli networking on >/dev/null 2>&1 || true
    nmcli radio wifi on >/dev/null 2>&1 || true
    nmcli device wifi rescan >/dev/null 2>&1 || true
    sleep 2
    for wiface in $(get_wifi_ifaces); do
      nmcli device connect "$wiface" >/dev/null 2>&1 || true
    done
  else
    recover_netplan_wpa_cli
    restart_netplan_wpa
    sleep 3
    renew_dhcp_leases
  fi
}

recover_cycle_stack() {
  local fails="$1" wiface
  if command -v nmcli >/dev/null 2>&1 && systemctl is-active --quiet NetworkManager 2>/dev/null; then
    nmcli radio wifi off >/dev/null 2>&1 || true
    sleep 2
    nmcli radio wifi on >/dev/null 2>&1 || true
    sleep 4
    nmcli device wifi rescan >/dev/null 2>&1 || true
    sleep 2
    for wiface in $(get_wifi_ifaces); do
      nmcli device connect "$wiface" >/dev/null 2>&1 || true
    done
    if [[ "$fails" -eq 5 ]] || (( fails >= 6 && fails % 6 == 0 )); then
      log_wd "Restarting NetworkManager.service after ${fails} failed checks."
      systemctl restart NetworkManager >/dev/null 2>&1 || true
      sleep 3
    fi
  else
    for wiface in $(get_wifi_ifaces); do
      ip link set "$wiface" down >/dev/null 2>&1 || true
      sleep 2
      ip link set "$wiface" up >/dev/null 2>&1 || true
    done
    sleep 2
    restart_netplan_wpa
    systemctl restart wpa_supplicant systemd-networkd >/dev/null 2>&1 || true
    sleep 2
    if command -v netplan >/dev/null 2>&1; then
      netplan apply >/dev/null 2>&1 || true
    fi
    sleep 3
    renew_dhcp_leases
  fi
}

maybe_reboot_fallback() {
  local fails="$1" uptime_sec=0 now_sec=0 last_reboot=0
  uptime_sec="$(awk '{print int($1)}' /proc/uptime 2>/dev/null || echo 0)"
  [[ "$uptime_sec" =~ ^[0-9]+$ ]] || uptime_sec=0
  now_sec="$(date +%s 2>/dev/null || echo 0)"
  if [[ -f "$REBOOT_STAMP" ]]; then
    last_reboot="$(cat "$REBOOT_STAMP" 2>/dev/null || echo 0)"
    [[ "$last_reboot" =~ ^[0-9]+$ ]] || last_reboot=0
  fi

  if [[ "$uptime_sec" -ge "$MIN_UPTIME_FOR_REBOOT" ]] && (( now_sec - last_reboot >= REBOOT_COOLDOWN_SEC )); then
    log_wd "Offline for ${fails} consecutive checks (~20+ min); triggering rate-limited self-healing reboot."
    mkdir -p /var/lib 2>/dev/null || true
    echo "$now_sec" > "$REBOOT_STAMP" 2>/dev/null || true
    sync || true
    systemctl reboot || true
  else
    log_wd "Offline (${fails} checks) but reboot fallback skipped (uptime=${uptime_sec}s, cooldown=$((now_sec - last_reboot))s); continuing recovery."
  fi
}

# Keep Wi-Fi power-save disabled after driver resets or wakes
if command -v iw >/dev/null 2>&1; then
  for wiface in $(get_wifi_ifaces); do
    iw dev "$wiface" set power_save off >/dev/null 2>&1 || true
  done
fi

# Verify real outbound / Tailscale-Online reachability (avoid BackendState/gateway false positives)
if has_default_route && network_is_online; then
  echo "0" > "$FAIL_FILE" 2>/dev/null || true
else
  prev_fails=0
  if [[ -f "$FAIL_FILE" ]]; then
    prev_fails="$(cat "$FAIL_FILE" 2>/dev/null || echo 0)"
    [[ "$prev_fails" =~ ^[0-9]+$ ]] || prev_fails=0
  fi
  fails=$((prev_fails + 1))
  echo "$fails" > "$FAIL_FILE" 2>/dev/null || true

  if command -v rfkill >/dev/null 2>&1; then
    rfkill unblock wifi >/dev/null 2>&1 || true
  fi

  gw_diag="down"
  if gateway_reachable; then
    gw_diag="up"
  fi

  if [[ "$fails" -lt 3 ]]; then
    log_wd "Internet unreachable (attempt ${fails}, gateway=${gw_diag}); attempting gentle Wi-Fi/DHCP reconnect."
    recover_gentle
  elif [[ "$fails" -ge 6 && $((fails % 6)) -eq 0 ]]; then
    log_wd "Internet unreachable (attempt ${fails}, gateway=${gw_diag}); reloading Wi-Fi driver and network stack."
    reload_wifi_drivers
    recover_cycle_stack "$fails"
  else
    log_wd "Internet still unreachable (attempt ${fails}, gateway=${gw_diag}); cycling Wi-Fi radio / stack."
    recover_cycle_stack "$fails"
  fi

  if [[ "$fails" -ge 10 ]]; then
    maybe_reboot_fallback "$fails"
  fi
  sleep 5
fi

# Once internet is online, verify Tailscale control connection is actually Self.Online
if has_default_route && https_reachable && command -v tailscale >/dev/null 2>&1; then
  if ! tailscale_is_online; then
    log_wd "Internet online but Tailscale Self.Online is false; restarting tailscaled.service."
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
Description=PETTR Network, Dorm Wi-Fi, Tailscale & Container Auto-Recovery Watchdog
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/pettr-net-watchdog.sh
EOF

cat > /etc/systemd/system/pettr-net-watchdog.timer << 'EOF'
[Unit]
Description=Run PETTR Network, Wi-Fi & Tailscale Recovery Watchdog every 2 minutes

[Timer]
OnBootSec=60s
OnUnitActiveSec=2min
AccuracySec=15s
Unit=pettr-net-watchdog.service

[Install]
WantedBy=timers.target
EOF

systemctl daemon-reload
systemctl enable --now pettr-net-watchdog.timer
log_pass "Installed & started pettr-net-watchdog.timer (checks every 2 min after 60s boot delay)"

echo ""
echo "==================================================================="
echo " Hardening complete! Next, run the read-only pre-flight audit:"
echo "   bash scripts/verify_power_recovery.sh"
echo " Reminder: Verify BIOS 'Restore AC Power Loss = Power On' and"
echo " Shuttle DH610 JP01 (pins 1-2) physically before travelling."
echo "==================================================================="
