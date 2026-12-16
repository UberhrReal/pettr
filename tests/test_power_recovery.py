import json
import sqlite3
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient

from config import config as cfg_mod
from backend import database, backup, network
from backend.app import app


def test_sqlite_power_loss_durability_and_recovery(tmp_path):
    """Verify FULL synchronous WAL mode, busy_timeout, checkpoint_db, and check_and_recover_db."""
    db_file = tmp_path / "power_loss.sqlite"
    conn = database.get_connection(db_file)
    try:
        mode = conn.execute("PRAGMA journal_mode;").fetchone()[0].upper()
        sync_val = conn.execute("PRAGMA synchronous;").fetchone()[0]
        busy_ms = conn.execute("PRAGMA busy_timeout;").fetchone()[0]
        auto_cp = conn.execute("PRAGMA wal_autocheckpoint;").fetchone()[0]

        assert mode == "WAL"
        assert sync_val in (2, "FULL")
        assert int(busy_ms) >= 5000
        assert int(auto_cp) > 0

        # Create uncheckpointed WAL activity
        with conn:
            conn.execute("INSERT INTO projects (name, description) VALUES (?, ?)", ("OutageDrill", "WAL replay check"))
    finally:
        conn.close()

    recovery = database.check_and_recover_db(db_file)
    assert recovery["ok"] is True
    assert recovery["integrity"].lower() == "ok"
    assert recovery["checkpoint"]["mode"] == "TRUNCATE"

    cp = database.checkpoint_db(db_file, mode="PASSIVE")
    assert cp["mode"] == "PASSIVE"

    # Data remains readable after checkpoint
    verify_conn = database.get_connection(db_file)
    row = verify_conn.execute("SELECT name FROM projects WHERE name = ?", ("OutageDrill",)).fetchone()
    verify_conn.close()
    assert row is not None and row["name"] == "OutageDrill"


def test_config_atomic_write_and_bak_recovery(tmp_path):
    """Verify config writes atomically with .bak fallback recovery if primary config is corrupted mid-write."""
    cfg_path = tmp_path / "pettr_config.json"
    cfg = cfg_mod.get_or_create_config(cfg_path)
    assert cfg_path.exists()

    ok, _ = cfg_mod.update_pin("7391", cfg_path)
    assert ok is True

    # Write a second setting so .bak captures the updated 7391 PIN
    updated = cfg_mod.get_or_create_config(cfg_path)
    updated["user_name"] = "OverseasAdmin"
    cfg_mod.save_config(updated, cfg_path)

    bak_path = cfg_path.with_suffix(".json.bak")
    assert bak_path.exists()
    # Ensure no leftover temp files remain
    assert list(tmp_path.glob("*.tmp")) == []

    # Simulate mid-write truncation of primary config during a power cut
    cfg_path.write_text("{corrupted_truncated_json", encoding="utf-8")

    recovered = cfg_mod.get_or_create_config(cfg_path)
    assert cfg_mod.verify_pin("7391", cfg_path) is True
    assert recovered["user_name"] == "OverseasAdmin"
    # Primary file should now be repaired on disk too
    repaired_json = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert repaired_json["user_name"] == "OverseasAdmin"


def test_backup_atomic_cleanup_and_archive(tmp_path, monkeypatch):
    """Verify run_backup cleans stale staging files, produces valid zip atomically, and leaves no .tmp artifacts."""
    db_file = tmp_path / "backup_src.sqlite"
    cfg_file = tmp_path / "pettr_config.json"
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)
    monkeypatch.setattr(cfg_mod, "DEFAULT_CONFIG_PATH", cfg_file)
    database.init_db(db_file)
    cfg = cfg_mod.get_or_create_config(cfg_file)
    cfg["backup_dir"] = str(backup_dir)
    cfg_mod.save_config(cfg, cfg_file)

    # Plant stale files left over from an interrupted backup
    (backup_dir / "temp_backup_999.sqlite").write_text("stale", encoding="utf-8")
    (backup_dir / "PETTR_01_01_2025.zip.tmp").write_text("stale", encoding="utf-8")

    monkeypatch.setattr(backup, "sync_to_gdrive", lambda p: {"synced": False, "reason": "mocked"})
    res = backup.run_backup(target_dir=backup_dir, db_path=db_file)

    assert res["status"] == "success"
    zip_path = Path(res["path"])
    assert zip_path.exists()
    assert not (backup_dir / "temp_backup_999.sqlite").exists()
    assert not (backup_dir / "PETTR_01_01_2025.zip.tmp").exists()
    assert list(backup_dir.glob("*.tmp")) == []

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert {"pettr.sqlite", "PETTR_summary.md", "PETTR_export.json"}.issubset(names)


def test_tailscale_persistent_cache_atomic(tmp_path, monkeypatch):
    """Verify _save_tailscale_persistent_cache writes valid JSON atomically without leftover temp files."""
    data_dir = tmp_path / "data"
    monkeypatch.setenv("PETTR_DATA_DIR", str(data_dir))
    network._save_tailscale_persistent_cache({
        "tailscale_installed": True,
        "tailscale_ip": "100.64.12.34",
        "dns_name": "shuttle-pettr.tailnet.ts.net",
        "tailscale_url": "http://shuttle-pettr.tailnet.ts.net:8000",
    })
    cache_path = data_dir / "tailscale_state.json"
    assert cache_path.exists()
    assert list(data_dir.glob("*.tmp")) == []
    loaded = json.loads(cache_path.read_text(encoding="utf-8"))
    assert loaded["connected"] is True
    assert loaded["tailscale_ip"] == "100.64.12.34"


def test_lifespan_boot_recovery_and_shutdown_checkpoint(tmp_path, monkeypatch):
    """Verify FastAPI lifespan runs check_and_recover_db on startup and checkpoint_db on shutdown."""
    db_file = tmp_path / "lifespan.sqlite"
    monkeypatch.setattr(database, "DEFAULT_DB_PATH", db_file)

    calls = []
    orig_recover = database.check_and_recover_db
    orig_checkpoint = database.checkpoint_db

    def wrapped_recover(*args, **kwargs):
        calls.append("recover")
        return orig_recover(db_file)

    def wrapped_checkpoint(*args, **kwargs):
        calls.append(("checkpoint", kwargs.get("mode", "PASSIVE")))
        return orig_checkpoint(db_file, mode=kwargs.get("mode", "PASSIVE"))

    monkeypatch.setattr(database, "check_and_recover_db", wrapped_recover)
    monkeypatch.setattr(database, "checkpoint_db", wrapped_checkpoint)

    with TestClient(app) as client:
        res = client.get("/api/network/status")
        assert res.status_code == 200

    assert "recover" in calls
    assert ("checkpoint", "PASSIVE") in calls


def test_docker_compose_and_host_recovery_scripts():
    """Verify docker-compose cold-boot socket fix and Unix LF Ubuntu host recovery scripts."""
    base_dir = Path(__file__).resolve().parent.parent

    compose = (base_dir / "docker-compose.yml").read_text(encoding="utf-8")
    assert "restart: unless-stopped" in compose
    assert "init: true" in compose
    assert "stop_grace_period:" in compose
    assert "/var/run/tailscale:/var/run/tailscale:ro" in compose
    assert "/var/run/tailscale/tailscaled.sock:/var/run/tailscale/tailscaled.sock" not in compose

    harden_bytes = (base_dir / "scripts" / "harden_power_recovery.sh").read_bytes()
    verify_bytes = (base_dir / "scripts" / "verify_power_recovery.sh").read_bytes()
    assert b"\r\n" not in harden_bytes, "harden_power_recovery.sh must use LF line endings"
    assert b"\r\n" not in verify_bytes, "verify_power_recovery.sh must use LF line endings"

    harden_txt = harden_bytes.decode("utf-8")
    verify_txt = verify_bytes.decode("utf-8")
    for tok in [
        "GRUB_RECORDFAIL_TIMEOUT=5",
        "fsck.repair=yes",
        "10-wait-network-tailscale.conf",
        "pettr-net-watchdog.timer",
        "wifi.powersave = 2",
        "wifi.scan-rand-mac-address = no",
        "autoconnect-retries 0",
        "rfkill unblock wifi",
        "power_save off",
        "pettr-net-watchdog.fails",
        "gateway_reachable",
        "https_reachable",
        "network_is_online",
        "tailscale_is_online",
        "restart_netplan_wpa",
        "networkctl renew",
        "reload_wifi_drivers",
        "iwlmvm",
        "99-pettr-iwlwifi.conf",
        "REBOOT_STAMP",
        "systemctl reboot",
        "connectivitycheck.gstatic.com/generate_204",
    ]:
        assert tok in harden_txt, f"Missing token in harden_power_recovery.sh: {tok}"
    assert "|| tailscale_is_running" not in harden_txt
    assert "tailscale_is_running" not in harden_txt
    for tok in [
        "GRUB_RECORDFAIL_TIMEOUT",
        "fsck.repair=yes",
        "KeyExpiry",
        "pettr-net-watchdog.timer",
        "crypto_LUKS",
        "chrony.service",
        "systemd-timesyncd.service",
        "autoconnect-retries",
        "connection.permissions",
        "power_save",
        "optional: true",
        "captive portal",
        "controlplane.tailscale.com",
        "/boot/efi",
        "docker exec pettr-app sqlite3",
        "tailscale_is_online",
        "Online",
    ]:
        assert tok in verify_txt, f"Missing token in verify_power_recovery.sh: {tok}"

    deployment_md = (base_dir / "DEPLOYMENT.md").read_text(encoding="utf-8")
    readme_md = (base_dir / "README.md").read_text(encoding="utf-8")
    assert "docker compose exec pettr " not in deployment_md
    assert "docker compose exec pettr " not in readme_md
    assert "docker compose exec pettr-app python -m backend.cli set-pin" in deployment_md
    assert "docker compose exec pettr-app python -m backend.cli set-pin" in readme_md
