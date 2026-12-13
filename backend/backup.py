import os
import json
import zipfile
import sqlite3
import datetime
import asyncio
import subprocess
import shutil
from pathlib import Path
from typing import Dict, Any, Optional
from config.config import get_or_create_config, save_config
from backend import database

def create_markdown_summary(db_path: Path) -> str:
    """Generates a human-readable markdown summary of all PETTR data."""
    projects = database.get_all_projects(db_path)
    today = datetime.date.today()
    briefing = database.get_daily_briefing(today, db_path)
    exploded = database.get_exploded_view(db_path)
    notes = database.get_notes(db_path)

    lines = []
    lines.append(f"# PETTR Export Summary - {today.strftime('%d/%m/%Y')}\n")
    lines.append(f"**Generated at:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append("## Daily Status")
    lines.append(f"- Active Focus Tasks: {briefing['focus_count']}")
    lines.append(f"- Active Trivial Tasks: {briefing['trivial_count']}")
    lines.append(f"- Scheduled Events: {briefing['events_count']}")
    lines.append(f"- Pending Reminders: {briefing['reminders_count']}")
    lines.append(f"- Active Projects: {briefing['active_projects_count']}\n")

    lines.append("## Projects & Tracked Tasks")
    for p in exploded["projects"]:
        lines.append(f"\n### Project: {p['name']}")
        if p.get("description"):
            lines.append(f"*{p['description']}*")
        tasks = p.get("tasks", [])
        if not tasks:
            lines.append("*(No active tasks)*")
        for t in tasks:
            status_box = "[x]" if t["status"] == "completed" else "[ ]"
            due = f" (Due: {t['due_date']})" if t.get("due_date") else ""
            lines.append(f"- {status_box} **[{t['tier'].upper()}]** {t['title']}{due}")

    if exploded.get("standalone_tasks"):
        lines.append("\n## Standalone Tasks")
        for t in exploded["standalone_tasks"]:
            status_box = "[x]" if t["status"] == "completed" else "[ ]"
            due = f" (Due: {t['due_date']})" if t.get("due_date") else ""
            lines.append(f"- {status_box} **[{t['tier'].upper()}]** {t['title']}{due}")

    if exploded.get("events"):
        lines.append("\n## Scheduled Events")
        for e in exploded["events"]:
            lines.append(f"- **{e['title']}** at {e['start_time']}")

    if exploded.get("reminders"):
        lines.append("\n## Active Reminders")
        for r in exploded["reminders"]:
            details_str = f" ({r.get('details')})" if r.get("details") else ""
            lines.append(f"- {r['title']}{details_str}")

    if notes:
        lines.append("\n## Notes & Thoughts")
        for n in notes:
            lines.append(f"### {n['title']} *(Updated: {n['updated_at']})*")
            lines.append(n["content"] + "\n")

    return "\n".join(lines)

def export_json_data(db_path: Path) -> Dict[str, Any]:
    """Exports all tables to a Python dictionary."""
    conn = database.get_connection(db_path)
    data = {}
    for table in ["projects", "tasks", "events", "reminders", "unorganized_queue", "notes", "history"]:
        rows = conn.execute(f"SELECT * FROM {table}").fetchall()
        data[table] = [dict(r) for r in rows]
    return data

def run_backup(target_dir: Optional[Path] = None, db_path: Path = database.DEFAULT_DB_PATH) -> Dict[str, Any]:
    """
    Creates a weekly/manual backup named PETTR_<dd_mm_yyyy>.zip
    containing SQLite database, JSON export, and Markdown summary.
    Uses staging temp files + fsync + os.replace so mid-backup power cuts cannot corrupt existing archives.
    """
    config = get_or_create_config()
    if target_dir is None:
        target_dir = Path(config.get("backup_dir", "./backups"))
    
    target_dir.mkdir(parents=True, exist_ok=True)

    # Clean up any leftover staging artifacts from an earlier mid-backup power loss
    for stale_pattern in ("temp_backup*.sqlite*", "PETTR_*.zip.tmp"):
        for stale in target_dir.glob(stale_pattern):
            try:
                stale.unlink()
            except Exception:
                pass

    today = datetime.date.today()
    # Format: PETTR_<dd_mm_yyyy>.zip (Windows filename safe)
    filename = f"PETTR_{today.strftime('%d_%m_%Y')}.zip"
    zip_path = target_dir / filename
    zip_tmp = target_dir / f"{filename}.tmp"
    temp_db_copy = target_dir / f"temp_backup_{os.getpid()}.sqlite"

    src_conn = None
    dst_conn = None
    try:
        # Clean SQLite snapshot using online backup
        src_conn = database.get_connection(db_path)
        dst_conn = sqlite3.connect(str(temp_db_copy))
        with dst_conn:
            src_conn.backup(dst_conn)
        # Never persist encrypted campus/webview credentials inside portable backup archives
        try:
            with dst_conn:
                dst_conn.execute("DELETE FROM webview_credentials")
        except sqlite3.OperationalError:
            pass
        dst_conn.close()
        dst_conn = None
        src_conn.close()
        src_conn = None

        # Markdown summary & JSON export
        summary_md = create_markdown_summary(db_path)
        json_dump = json.dumps(export_json_data(db_path), indent=2, default=str)

        with zipfile.ZipFile(zip_tmp, 'w', compression=zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(temp_db_copy, arcname="pettr.sqlite")
            zipf.writestr("PETTR_summary.md", summary_md)
            zipf.writestr("PETTR_export.json", json_dump)

        with open(zip_tmp, "r+b") as f:
            f.flush()
            os.fsync(f.fileno())
        os.replace(zip_tmp, zip_path)
    finally:
        if dst_conn is not None:
            try:
                dst_conn.close()
            except Exception:
                pass
        if src_conn is not None:
            try:
                src_conn.close()
            except Exception:
                pass
        if temp_db_copy.exists():
            try:
                temp_db_copy.unlink()
            except Exception:
                pass
        if zip_tmp.exists():
            try:
                zip_tmp.unlink()
            except Exception:
                pass

    gdrive_status = sync_to_gdrive(zip_path)

    # Persist last backup timestamp in configuration
    try:
        cfg = get_or_create_config()
        cfg["last_backup_timestamp"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        save_config(cfg)
    except Exception:
        pass

    return {
        "status": "success",
        "filename": filename,
        "path": str(zip_path),
        "size_bytes": zip_path.stat().st_size,
        "created_at": datetime.datetime.now().isoformat(),
        "gdrive": gdrive_status
    }

def sync_to_gdrive(file_path: Path) -> Dict[str, Any]:
    """Syncs the backup zip to Google Drive via rclone if configured."""
    config = get_or_create_config()
    remote_target = config.get("gdrive_remote", "gdrive:PETTR_Backups")
    rclone_path = shutil.which("rclone")
    if not rclone_path:
        return {"synced": False, "reason": "rclone executable not found on host/container system"}
    
    try:
        cmd = [rclone_path, "copy", str(file_path), remote_target]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode == 0:
            return {"synced": True, "remote": remote_target}
        else:
            return {"synced": False, "error": (result.stderr or result.stdout).strip()}
    except Exception as e:
        return {"synced": False, "error": str(e)}

async def backup_scheduler_loop(db_path: Path = database.DEFAULT_DB_PATH):
    """
    Background loop that runs backups automatically once every week (every 7 days).
    Checks previous backup timestamp and disk archives to prevent redundant daily/restart backups.
    """
    import time
    while True:
        try:
            config = get_or_create_config()
            interval_days = int(config.get("backup_interval_days", 7))
            interval_seconds = interval_days * 86400

            last_backup_str = config.get("last_backup_timestamp")
            should_run = False
            sleep_time = interval_seconds

            if last_backup_str:
                try:
                    last_backup_dt = datetime.datetime.fromisoformat(last_backup_str)
                    if last_backup_dt.tzinfo is None:
                        last_backup_dt = last_backup_dt.replace(tzinfo=datetime.timezone.utc)
                    now_dt = datetime.datetime.now(datetime.timezone.utc)
                    elapsed_seconds = (now_dt - last_backup_dt).total_seconds()
                    if elapsed_seconds >= interval_seconds:
                        should_run = True
                    else:
                        should_run = False
                        sleep_time = max(3600, int(interval_seconds - elapsed_seconds))
                except Exception:
                    should_run = True
            else:
                # If no config timestamp, check existing zip files in backup directory
                backup_dir = Path(config.get("backup_dir", "./backups"))
                if backup_dir.exists():
                    existing_zips = sorted(backup_dir.glob("PETTR_*.zip"), key=lambda p: p.stat().st_mtime, reverse=True)
                    if existing_zips:
                        mtime = existing_zips[0].stat().st_mtime
                        elapsed = time.time() - mtime
                        if elapsed < interval_seconds:
                            should_run = False
                            sleep_time = max(3600, int(interval_seconds - elapsed))
                        else:
                            should_run = True
                    else:
                        should_run = True
                else:
                    should_run = True

            if should_run:
                run_backup(db_path=db_path)
                sleep_time = interval_seconds

            await asyncio.sleep(sleep_time)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(3600)  # Retry in 1 hour on error
