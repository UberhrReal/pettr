import sqlite3
import json
import random
import re
import secrets
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import os
import shutil
import sys

DEFAULT_DATA_DIR = Path(os.environ.get("PETTR_DATA_DIR", Path(__file__).resolve().parent.parent))
DEFAULT_DB_PATH = DEFAULT_DATA_DIR / "pettr.sqlite"

def resolve_db_path(db_path: Optional[Path] = None) -> Path:
    return Path(db_path) if db_path is not None else Path(DEFAULT_DB_PATH)

def _ensure_notes_folder_columns(conn: sqlite3.Connection) -> None:
    """Adds hierarchical project/event/custom folder metadata columns onto notes."""
    for ddl in (
        "ALTER TABLE notes ADD COLUMN project_name TEXT",
        "ALTER TABLE notes ADD COLUMN event_id INTEGER REFERENCES events(id) ON DELETE SET NULL",
        "ALTER TABLE notes ADD COLUMN event_title TEXT",
        "ALTER TABLE notes ADD COLUMN folder_name TEXT",
        "CREATE INDEX IF NOT EXISTS idx_notes_project ON notes(project_name)",
        "CREATE INDEX IF NOT EXISTS idx_notes_event ON notes(event_id)",
        "CREATE INDEX IF NOT EXISTS idx_notes_folder ON notes(folder_name)",
        """CREATE TABLE IF NOT EXISTS note_folders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        """CREATE TABLE IF NOT EXISTS note_linked_pins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER DEFAULT NULL REFERENCES notes(id) ON DELETE SET NULL,
            provider TEXT NOT NULL,
            item_kind TEXT NOT NULL DEFAULT 'item',
            linked_item_id INTEGER,
            external_id TEXT DEFAULT '',
            title TEXT NOT NULL,
            subtitle TEXT DEFAULT '',
            snippet TEXT DEFAULT '',
            external_url TEXT DEFAULT '',
            mime_type TEXT DEFAULT '',
            meta_json TEXT DEFAULT '{}',
            position INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""",
        "CREATE INDEX IF NOT EXISTS idx_note_pins_note ON note_linked_pins(note_id, position, created_at DESC)",
        "CREATE INDEX IF NOT EXISTS idx_note_pins_provider ON note_linked_pins(provider, created_at DESC)",
    ):
        try:
            conn.execute(ddl)
        except Exception:
            pass
    try:
        cols = conn.execute("PRAGMA table_info(note_linked_pins)").fetchall()
        nid_col = next((c for c in cols if c["name"] == "note_id"), None)
        if nid_col and int(nid_col["notnull"] or 0) == 1:
            conn.executescript("""
                CREATE TABLE note_linked_pins_v274 (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_id INTEGER DEFAULT NULL REFERENCES notes(id) ON DELETE SET NULL,
                    provider TEXT NOT NULL,
                    item_kind TEXT NOT NULL DEFAULT 'item',
                    linked_item_id INTEGER,
                    external_id TEXT DEFAULT '',
                    title TEXT NOT NULL,
                    subtitle TEXT DEFAULT '',
                    snippet TEXT DEFAULT '',
                    external_url TEXT DEFAULT '',
                    mime_type TEXT DEFAULT '',
                    meta_json TEXT DEFAULT '{}',
                    position INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                INSERT INTO note_linked_pins_v274 (
                    id, note_id, provider, item_kind, linked_item_id, external_id,
                    title, subtitle, snippet, external_url, mime_type, meta_json, position, created_at
                )
                SELECT
                    id, note_id, provider, item_kind, linked_item_id, external_id,
                    title, subtitle, snippet, external_url, mime_type, meta_json, position, created_at
                FROM note_linked_pins;
                DROP TABLE note_linked_pins;
                ALTER TABLE note_linked_pins_v274 RENAME TO note_linked_pins;
                CREATE INDEX IF NOT EXISTS idx_note_pins_note ON note_linked_pins(note_id, position, created_at DESC);
                CREATE INDEX IF NOT EXISTS idx_note_pins_provider ON note_linked_pins(provider, created_at DESC);
            """)
    except Exception:
        pass

def run_migrations(conn: sqlite3.Connection) -> None:
    """Safely applies non-breaking schema migrations to existing databases."""
    try:
        conn.execute("ALTER TABLE projects ADD COLUMN completed_at TIMESTAMP")
    except Exception:
        pass
    try:
        conn.execute("ALTER TABLE reminders ADD COLUMN recurrence TEXT")
    except Exception:
        pass
    try:
        conn.execute("ALTER TABLE reminders ADD COLUMN source_app TEXT DEFAULT ''")
    except Exception:
        pass
    try:
        conn.execute("ALTER TABLE projects ADD COLUMN category TEXT DEFAULT 'External'")
    except Exception:
        pass
    try:
        conn.execute("ALTER TABLE projects ADD COLUMN due_date TEXT")
    except Exception:
        pass
    try:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS llm_chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            model TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_chat_created ON llm_chat_messages(created_at);")
    except Exception:
        pass
    try:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS snapshot_locks (
            date TEXT PRIMARY KEY,
            is_locked INTEGER DEFAULT 0,
            llm_remark TEXT,
            remark_source TEXT DEFAULT 'curated',
            locked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
    except Exception:
        pass
    try:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS focus_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
            task_title TEXT NOT NULL,
            project_name TEXT DEFAULT 'General',
            duration_seconds INTEGER NOT NULL,
            target_seconds INTEGER DEFAULT 0,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_task INTEGER DEFAULT 0
        );
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_focus_completed_at ON focus_sessions(completed_at);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_focus_task_id ON focus_sessions(task_id);")
    except Exception:
        pass
    _ensure_notes_folder_columns(conn)
    _ensure_edimension_tables(conn)

def _ensure_edimension_tables(conn: sqlite3.Connection) -> None:
    """Ensures external_feeds, external_item_map, edimension_items, and edimension_announcements exist cleanly."""
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS external_feeds (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        provider TEXT UNIQUE NOT NULL,
        label TEXT NOT NULL DEFAULT 'SUTD eDimension',
        feed_url TEXT DEFAULT '',
        ingest_token TEXT NOT NULL DEFAULT '',
        enabled INTEGER DEFAULT 0,
        auto_create_projects INTEGER DEFAULT 1,
        auto_reminders INTEGER DEFAULT 1,
        sync_interval_minutes INTEGER DEFAULT 30,
        etag TEXT DEFAULT '',
        last_modified TEXT DEFAULT '',
        last_synced_at TIMESTAMP,
        last_status TEXT DEFAULT 'idle',
        last_error TEXT DEFAULT '',
        items_synced_count INTEGER DEFAULT 0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS external_item_map (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        provider TEXT NOT NULL,
        external_uid TEXT NOT NULL,
        entity_type TEXT NOT NULL,
        entity_id INTEGER NOT NULL,
        course_code TEXT DEFAULT '',
        source_url TEXT DEFAULT '',
        last_seen_due TEXT DEFAULT '',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(provider, external_uid, entity_type)
    );

    CREATE TABLE IF NOT EXISTS edimension_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        provider TEXT NOT NULL DEFAULT 'edimension_ics',
        external_uid TEXT NOT NULL,
        item_type TEXT NOT NULL DEFAULT 'deadline',
        title TEXT NOT NULL,
        description TEXT DEFAULT '',
        course_code TEXT DEFAULT '',
        project_name TEXT DEFAULT '',
        due_or_start TEXT NOT NULL,
        end_time TEXT,
        source_url TEXT DEFAULT '',
        imported_entity_type TEXT,
        imported_entity_id INTEGER,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(provider, external_uid)
    );

    CREATE TABLE IF NOT EXISTS edimension_courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_key TEXT UNIQUE NOT NULL,
        course_code TEXT DEFAULT '',
        course_name TEXT NOT NULL,
        term_name TEXT DEFAULT '',
        is_active INTEGER DEFAULT 1,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS edimension_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        external_uid TEXT UNIQUE NOT NULL,
        course_code TEXT DEFAULT '',
        course_name TEXT DEFAULT '',
        title TEXT NOT NULL,
        body TEXT DEFAULT '',
        summary TEXT DEFAULT '',
        source_url TEXT DEFAULT '',
        posted_at TIMESTAMP,
        extracted_due_date TEXT,
        is_read INTEGER DEFAULT 0,
        promoted_entity_type TEXT,
        promoted_entity_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS webview_credentials (
        provider TEXT PRIMARY KEY,
        username_enc TEXT NOT NULL,
        password_enc TEXT NOT NULL,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS linked_app_configs (
        provider TEXT PRIMARY KEY,
        enabled INTEGER DEFAULT 0,
        auto_reminders INTEGER DEFAULT 0,
        sync_interval_minutes INTEGER DEFAULT 30,
        extra_json TEXT DEFAULT '{}',
        last_synced_at TIMESTAMP,
        last_status TEXT DEFAULT 'idle',
        last_error TEXT DEFAULT '',
        items_count INTEGER DEFAULT 0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS linked_app_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        provider TEXT NOT NULL,
        external_uid TEXT NOT NULL,
        category TEXT NOT NULL DEFAULT 'general',
        title TEXT NOT NULL,
        subtitle TEXT DEFAULT '',
        snippet TEXT DEFAULT '',
        source_url TEXT DEFAULT '',
        occurred_at TIMESTAMP,
        is_priority INTEGER DEFAULT 0,
        reminder_id INTEGER REFERENCES reminders(id) ON DELETE SET NULL,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(provider, external_uid)
    );

    CREATE INDEX IF NOT EXISTS idx_ext_map_lookup ON external_item_map(provider, external_uid, entity_type);
    CREATE INDEX IF NOT EXISTS idx_ext_map_entity ON external_item_map(entity_type, entity_id);
    CREATE INDEX IF NOT EXISTS idx_edim_items_due ON edimension_items(item_type, due_or_start);
    CREATE INDEX IF NOT EXISTS idx_edim_courses_key ON edimension_courses(course_key, is_active);
    CREATE INDEX IF NOT EXISTS idx_edim_ann_read ON edimension_announcements(is_read, posted_at);
    CREATE INDEX IF NOT EXISTS idx_linked_items_prov ON linked_app_items(provider, is_priority DESC, occurred_at DESC);

    CREATE TABLE IF NOT EXISTS gcal_sync_config (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        mode TEXT DEFAULT 'oauth',
        calendar_id TEXT DEFAULT 'primary',
        calendar_name TEXT DEFAULT 'Primary',
        account_email TEXT DEFAULT '',
        ics_url TEXT DEFAULT '',
        sync_token TEXT DEFAULT '',
        enabled INTEGER DEFAULT 0,
        push_enabled INTEGER DEFAULT 1,
        sync_interval_minutes INTEGER DEFAULT 15,
        last_synced_at TIMESTAMP,
        last_status TEXT DEFAULT 'idle',
        last_error TEXT DEFAULT '',
        events_synced_count INTEGER DEFAULT 0,
        calendars_json TEXT DEFAULT '[]',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS gdrive_config (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        account_email TEXT DEFAULT '',
        storage_used INTEGER DEFAULT 0,
        storage_limit INTEGER DEFAULT 0,
        recent_files_json TEXT DEFAULT '[]',
        last_sync_at TEXT DEFAULT '',
        last_status TEXT DEFAULT 'idle',
        last_error TEXT DEFAULT '',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    for stmt in (
        "ALTER TABLE edimension_courses ADD COLUMN color TEXT DEFAULT ''",
        "ALTER TABLE edimension_courses ADD COLUMN is_manual INTEGER DEFAULT 0",
        "ALTER TABLE edimension_items ADD COLUMN course_id INTEGER REFERENCES edimension_courses(id) ON DELETE SET NULL",
        "ALTER TABLE edimension_items ADD COLUMN is_dismissed INTEGER DEFAULT 0",
        "ALTER TABLE edimension_items ADD COLUMN dismissed_at TIMESTAMP",
        "ALTER TABLE edimension_items ADD COLUMN is_completed INTEGER DEFAULT 0",
        "ALTER TABLE edimension_items ADD COLUMN completed_at TIMESTAMP",
        "ALTER TABLE linked_app_items ADD COLUMN body_text TEXT DEFAULT ''",
        "ALTER TABLE linked_app_items ADD COLUMN extra_json TEXT DEFAULT '{}'",
    ):
        try:
            conn.execute(stmt)
        except Exception:
            pass
    _migrate_legacy_auto_synced_edimension_items(conn)
    _deduplicate_edimension_announcements(conn)


def _migrate_legacy_auto_synced_edimension_items(conn: sqlite3.Connection) -> None:
    """
    Idempotent v15.2 cleanup migration: moves legacy uncompleted auto-synced eDimension
    tasks/events out of PETTR's main tables into isolated `edimension_items`, removes
    auto-generated eDimension reminders/orphaned empty School projects, and discards
    historical entries earlier than today — while preserving personal & completed tasks.
    """
    rows = conn.execute(
        "SELECT * FROM external_item_map WHERE provider = 'edimension_ics'"
    ).fetchall()
    if not rows:
        return

    was_in_tx = conn.in_transaction
    today_str = datetime.date.today().isoformat()
    touched_project_ids = set()

    for m in rows:
        etype = m["entity_type"]
        eid = int(m["entity_id"])
        uid = m["external_uid"]
        code = m["course_code"] or ""
        s_url = m["source_url"] or ""

        if etype == "task":
            t = conn.execute("""
                SELECT t.id, t.title, t.description, t.due_date, t.status, t.project_id, p.name AS project_name
                FROM tasks t
                LEFT JOIN projects p ON t.project_id = p.id
                WHERE t.id = ?
            """, (eid,)).fetchone()
            if t:
                if t["project_id"]:
                    touched_project_ids.add(int(t["project_id"]))
                if t["status"] == "pending":
                    due_val = (t["due_date"] or "").strip()
                    due_day = due_val.split(" ")[0].split("T")[0] if due_val else ""
                    if due_day and due_day >= today_str:
                        conn.execute("""
                            INSERT OR IGNORE INTO edimension_items (
                                provider, external_uid, item_type, title, description,
                                course_code, project_name, due_or_start, source_url
                            ) VALUES ('edimension_ics', ?, 'deadline', ?, ?, ?, ?, ?, ?)
                        """, (uid, t["title"], t["description"] or "", code, t["project_name"] or "", due_val, s_url))
                    remove_from_daily_order(eid, entity_type="task", conn=conn)
                    conn.execute("DELETE FROM reminders WHERE task_id = ?", (eid,))
                    conn.execute("DELETE FROM tasks WHERE id = ?", (eid,))
        elif etype == "event":
            ev = conn.execute("""
                SELECT e.id, e.title, e.description, e.start_time, e.end_time, e.status, e.project_id, p.name AS project_name
                FROM events e
                LEFT JOIN projects p ON e.project_id = p.id
                WHERE e.id = ?
            """, (eid,)).fetchone()
            if ev:
                if ev["project_id"]:
                    touched_project_ids.add(int(ev["project_id"]))
                if ev["status"] in ("scheduled", "pending"):
                    st_val = (ev["start_time"] or "").strip()
                    st_day = st_val.split(" ")[0].split("T")[0] if st_val else ""
                    if st_day and st_day >= today_str:
                        conn.execute("""
                            INSERT OR IGNORE INTO edimension_items (
                                provider, external_uid, item_type, title, description,
                                course_code, project_name, due_or_start, end_time, source_url
                            ) VALUES ('edimension_ics', ?, 'event', ?, ?, ?, ?, ?, ?, ?)
                        """, (uid, ev["title"], ev["description"] or "", code, ev["project_name"] or "", st_val, ev["end_time"], s_url))
                    remove_from_daily_order(eid, entity_type="event", conn=conn)
                    conn.execute("DELETE FROM events WHERE id = ?", (eid,))
        elif etype == "reminder":
            conn.execute("DELETE FROM reminders WHERE id = ?", (eid,))

    # Clean up completely empty School projects that were auto-created only by legacy sync
    for pid in touched_project_ids:
        proj = conn.execute("SELECT id, name, category FROM projects WHERE id = ?", (pid,)).fetchone()
        if not proj or proj["category"] != "School":
            continue
        has_task = conn.execute("SELECT 1 FROM tasks WHERE project_id = ? LIMIT 1", (pid,)).fetchone()
        has_event = conn.execute("SELECT 1 FROM events WHERE project_id = ? LIMIT 1", (pid,)).fetchone()
        has_note = conn.execute("SELECT 1 FROM notes WHERE project_name = ? LIMIT 1", (proj["name"],)).fetchone()
        if not (has_task or has_event or has_note):
            conn.execute("DELETE FROM projects WHERE id = ?", (pid,))

    conn.execute("DELETE FROM external_item_map WHERE provider = 'edimension_ics'")
    if not was_in_tx:
        conn.commit()


def _deduplicate_edimension_announcements(conn: sqlite3.Connection) -> None:
    """Removes duplicate DOM-scraped or cross-endpoint eDimension announcement clones."""
    rows = conn.execute(
        "SELECT id, external_uid, course_code, course_name, title, body, is_read, promoted_entity_type, promoted_entity_id FROM edimension_announcements ORDER BY id ASC"
    ).fetchall()
    if len(rows) <= 1:
        return

    groups: Dict[Tuple[str, str], List[sqlite3.Row]] = {}
    for r in rows:
        norm_title = re.sub(r"\s+", " ", (r["title"] or "").strip()).lower()
        if not norm_title:
            continue
        code = (r["course_code"] or "").strip().lower()
        # For dom- scraped entries, also match by normalized title within same body prefix if course_code differs/empty
        key = (code or "__dom__", norm_title) if code or str(r["external_uid"] or "").startswith("dom-") else (f"uid:{r['id']}", norm_title)
        groups.setdefault(key, []).append(r)

    delete_ids: List[int] = []
    was_in_tx = conn.in_transaction
    for group in groups.values():
        if len(group) <= 1:
            continue
        # Pick best canonical row: promoted > non-dom UID > longest body > lowest ID
        keeper = max(
            group,
            key=lambda r: (
                1 if r["promoted_entity_id"] else 0,
                0 if str(r["external_uid"] or "").startswith("dom-") else 1,
                len(r["body"] or ""),
                -int(r["id"]),
            ),
        )
        merged_read = 1 if any(r["is_read"] for r in group) else 0
        if merged_read and not keeper["is_read"]:
            conn.execute("UPDATE edimension_announcements SET is_read = 1 WHERE id = ?", (int(keeper["id"]),))
        for r in group:
            if int(r["id"]) != int(keeper["id"]):
                delete_ids.append(int(r["id"]))

    if delete_ids:
        conn.execute(
            f"DELETE FROM edimension_announcements WHERE id IN ({','.join('?' * len(delete_ids))})",
            delete_ids,
        )
        if not was_in_tx:
            conn.commit()

def get_connection(db_path: Optional[Path] = None, auto_init: bool = True) -> sqlite3.Connection:
    """Creates a connection with WAL mode, FULL power-loss synchronous durability, busy timeout, and row factory enabled."""
    resolved_path = resolve_db_path(db_path)
    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(resolved_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    sync_mode = os.environ.get("PETTR_SQLITE_SYNCHRONOUS", "FULL").strip().upper()
    if sync_mode not in {"FULL", "EXTRA", "NORMAL"}:
        sync_mode = "FULL"
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(f"PRAGMA synchronous={sync_mode};")
    conn.execute("PRAGMA busy_timeout=5000;")
    conn.execute("PRAGMA wal_autocheckpoint=200;")
    conn.execute("PRAGMA foreign_keys=ON;")
    
    # Auto-initialize tables if not present, and run migrations
    if auto_init:
        table_exists = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='projects'").fetchone()
        if not table_exists:
            init_db(resolved_path)
        else:
            run_migrations(conn)
        
    return conn


def checkpoint_db(db_path: Optional[Path] = None, mode: str = "PASSIVE") -> Dict[str, Any]:
    """Flushes SQLite WAL frames cleanly back into the main database file."""
    safe_mode = str(mode or "PASSIVE").strip().upper()
    if safe_mode not in {"PASSIVE", "FULL", "RESTART", "TRUNCATE"}:
        raise ValueError(f"Unsupported WAL checkpoint mode: {mode}")
    conn = get_connection(db_path, auto_init=False)
    try:
        row = conn.execute(f"PRAGMA wal_checkpoint({safe_mode});").fetchone()
        return {
            "mode": safe_mode,
            "busy": int(row[0]) if row else 0,
            "log": int(row[1]) if row else 0,
            "checkpointed": int(row[2]) if row else 0,
        }
    finally:
        conn.close()


def check_and_recover_db(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Replays and truncates any post-outage WAL frames on boot and runs SQLite integrity quick_check."""
    conn = get_connection(db_path, auto_init=True)
    try:
        cp_row = conn.execute("PRAGMA wal_checkpoint(TRUNCATE);").fetchone()
        qc_row = conn.execute("PRAGMA quick_check;").fetchone()
        integrity = str(qc_row[0]) if qc_row else "unknown"
        return {
            "ok": integrity.lower() == "ok",
            "integrity": integrity,
            "checkpoint": {
                "mode": "TRUNCATE",
                "busy": int(cp_row[0]) if cp_row else 0,
                "log": int(cp_row[1]) if cp_row else 0,
                "checkpointed": int(cp_row[2]) if cp_row else 0,
            },
        }
    finally:
        conn.close()

def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Initializes tables and indexes."""
    conn = get_connection(db_path, auto_init=False)
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT DEFAULT '',
            color TEXT DEFAULT '#3b82f6',
            category TEXT DEFAULT 'External', -- School, External
            due_date TEXT,
            status TEXT DEFAULT 'active', -- active, completed, archived
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
            tier TEXT NOT NULL DEFAULT 'focus', -- focus, trivial
            due_date TIMESTAMP, -- ISO string YYYY-MM-DD HH:MM:SS
            due_date_raw TEXT, -- original string representation e.g. "Tonight 2359"
            recurrence TEXT, -- RRULE format e.g. "FREQ=WEEKLY;BYDAY=TU"
            priority_order INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending', -- pending, completed, cancelled
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
            start_time TIMESTAMP NOT NULL,
            end_time TIMESTAMP,
            recurrence TEXT,
            status TEXT DEFAULT 'scheduled', -- scheduled, completed, cancelled
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            details TEXT DEFAULT '',
            task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
            reminder_date DATE, -- YYYY-MM-DD
            recurrence TEXT,
            source_app TEXT DEFAULT '',
            is_done INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS unorganized_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_input TEXT NOT NULL,
            parsed_date TEXT,
            suggested_type TEXT,
            suggested_tier TEXT,
            suggested_project TEXT,
            reasoning TEXT,
            confidence REAL DEFAULT 0.0,
            status TEXT DEFAULT 'pending', -- pending, processed, dismissed
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT DEFAULT 'Untitled Note',
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_input TEXT NOT NULL,
            extracted_date TEXT,
            llm_classification TEXT, -- JSON string
            target_entity_type TEXT, -- task, project, event, reminder, unorganized
            target_entity_id INTEGER,
            status TEXT DEFAULT 'success', -- success, unorganized, error
            error_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS daily_orders (
            date TEXT PRIMARY KEY,
            order_data TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS snapshot_locks (
            date TEXT PRIMARY KEY,
            is_locked INTEGER DEFAULT 0,
            llm_remark TEXT,
            remark_source TEXT DEFAULT 'curated',
            locked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS daily_typewriter_cache (
            date TEXT PRIMARY KEY,
            phrases TEXT NOT NULL,
            subtext TEXT,
            source TEXT DEFAULT 'llm',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS day_seals (
            date TEXT PRIMARY KEY,
            sealed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completion_rate INTEGER,
            total_tasks INTEGER,
            completed_tasks INTEGER,
            retro_notes TEXT,
            is_sealed INTEGER DEFAULT 0,
            is_eod_snapshot INTEGER DEFAULT 0,
            rolled_over_tasks INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS task_rollovers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            rolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(task_id, from_date)
        );

        CREATE TABLE IF NOT EXISTS llm_chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            model TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS focus_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
            task_title TEXT NOT NULL,
            project_name TEXT DEFAULT 'General',
            duration_seconds INTEGER NOT NULL,
            target_seconds INTEGER DEFAULT 0,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_task INTEGER DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_tasks_due ON tasks(due_date);
        CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
        CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id);
        CREATE INDEX IF NOT EXISTS idx_events_start ON events(start_time);
        CREATE INDEX IF NOT EXISTS idx_reminders_task ON reminders(task_id);
        CREATE INDEX IF NOT EXISTS idx_reminders_date ON reminders(reminder_date);
        CREATE INDEX IF NOT EXISTS idx_chat_created ON llm_chat_messages(created_at);
        CREATE INDEX IF NOT EXISTS idx_focus_completed_at ON focus_sessions(completed_at);
        CREATE INDEX IF NOT EXISTS idx_focus_task_id ON focus_sessions(task_id);
        """)
        _ensure_edimension_tables(conn)
        try:
            conn.execute("ALTER TABLE projects ADD COLUMN completed_at TIMESTAMP")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE reminders ADD COLUMN recurrence TEXT")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE projects ADD COLUMN category TEXT DEFAULT 'External'")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE tasks ADD COLUMN is_time_sensitive INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE day_seals ADD COLUMN is_sealed INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE day_seals ADD COLUMN is_eod_snapshot INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE day_seals ADD COLUMN rolled_over_tasks INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            conn.execute("CREATE INDEX IF NOT EXISTS idx_rollovers_from_date ON task_rollovers(from_date)")
        except Exception:
            pass
        _ensure_notes_folder_columns(conn)
        _ensure_edimension_tables(conn)
        for stmt in (
            "ALTER TABLE tasks ADD COLUMN course_id INTEGER REFERENCES edimension_courses(id) ON DELETE SET NULL",
            "ALTER TABLE projects ADD COLUMN course_id INTEGER REFERENCES edimension_courses(id) ON DELETE SET NULL",
            "ALTER TABLE events ADD COLUMN gcal_event_id TEXT DEFAULT ''",
            "ALTER TABLE events ADD COLUMN gcal_calendar_id TEXT DEFAULT ''",
            "ALTER TABLE events ADD COLUMN gcal_etag TEXT DEFAULT ''",
            "ALTER TABLE events ADD COLUMN sync_source TEXT DEFAULT ''",
            "CREATE INDEX IF NOT EXISTS idx_events_gcal_id ON events(gcal_event_id)",
        ):
            try:
                conn.execute(stmt)
            except Exception:
                pass
        try:
            conn.execute("UPDATE events SET status = 'scheduled' WHERE status = 'pending'")
        except Exception:
            pass
        try:
            sync_daily_metrics(conn=conn)
        except Exception:
            pass

def format_military_time(dt_val: Any, include_date: bool = False) -> str:
    """Converts any datetime, time, or timestamp string to 24-hour military format (HH:MM or YYYY-MM-DD HH:MM)."""
    if not dt_val:
        return ""
    if isinstance(dt_val, datetime.datetime):
        return dt_val.strftime("%Y-%m-%d %H:%M" if include_date else "%H:%M")
    if isinstance(dt_val, datetime.time):
        return dt_val.strftime("%H:%M")
    
    val_str = str(dt_val).strip()
    clean = val_str.replace("T", " ").split(".")[0]

    import re
    # Full datetime match
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            parsed = datetime.datetime.strptime(clean, fmt)
            return parsed.strftime("%Y-%m-%d %H:%M" if include_date else "%H:%M")
        except ValueError:
            pass

    # 4-digit military "2359"
    m4 = re.match(r"^(\d{2})(\d{2})$", clean)
    if m4:
        hh, mm = int(m4.group(1)), int(m4.group(2))
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            return f"{hh:02d}:{mm:02d}"

    # HH:MM or HH:MM:SS
    m_time = re.match(r"^(\d{1,2}):(\d{2})(?::\d{2})?$", clean)
    if m_time:
        hh, mm = int(m_time.group(1)), int(m_time.group(2))
        return f"{hh:02d}:{mm:02d}"

    # 12-hour AM/PM formats
    for fmt in ("%I:%M %p", "%I:%M%p", "%I %p", "%I%p"):
        try:
            parsed_t = datetime.datetime.strptime(clean, fmt)
            return parsed_t.strftime("%H:%M")
        except ValueError:
            pass

    return clean

def compute_urgency(due_date_str: Optional[str], ref_datetime: Optional[datetime.datetime] = None, is_completed: bool = False) -> Dict[str, Any]:
    """
    Computes urgency badge and days remaining:
    - Completed: completed tasks are marked completed and never overdue
    - Bright Orange: due within the next 2 days (<= 48h) or overdue
    - Green: not urgent (> 2 days)
    - Grey: no due date given
    """
    if not due_date_str:
        return {
            "level": "completed" if is_completed else "none",
            "color": "#10b981" if is_completed else "#9ca3af", # Grey or Completed Green
            "label": "Completed" if is_completed else "No Date",
            "hours_left": None,
            "military_time": "",
            "military_datetime": ""
        }
    
    if ref_datetime is None:
        ref_datetime = datetime.datetime.now()

    try:
        # Normalize ISO or space-separated date
        dt_str = due_date_str.replace("T", " ").split(".")[0]
        if len(dt_str) == 10:
            due_dt = datetime.datetime.strptime(dt_str, "%Y-%m-%d")
            due_dt = due_dt.replace(hour=23, minute=59, second=59)
        else:
            due_dt = datetime.datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
    except Exception:
        return {
            "level": "completed" if is_completed else "none",
            "color": "#10b981" if is_completed else "#9ca3af",
            "label": "Completed" if is_completed else "Invalid Date",
            "hours_left": None,
            "military_time": "",
            "military_datetime": ""
        }

    mil_time = due_dt.strftime("%H:%M")
    mil_datetime = due_dt.strftime("%Y-%m-%d %H:%M")

    if is_completed:
        return {
            "level": "completed",
            "color": "#10b981", # Green
            "label": "Completed",
            "hours_left": 0.0,
            "military_time": mil_time,
            "military_datetime": mil_datetime
        }

    delta = due_dt - ref_datetime
    total_hours = delta.total_seconds() / 3600.0

    if total_hours <= 48.0:
        return {
            "level": "urgent",
            "color": "#f97316" if total_hours < 0 else "#22c55e",
            "label": "Overdue" if total_hours < 0 else "Upcoming",
            "hours_left": round(total_hours, 1),
            "military_time": mil_time,
            "military_datetime": mil_datetime
        }
    else:
        return {
            "level": "normal",
            "color": "#22c55e", # Green
            "label": "Upcoming",
            "hours_left": round(total_hours, 1),
            "military_time": mil_time,
            "military_datetime": mil_datetime
        }

# --- Project Operations ---

PROJECT_PALETTE = [
    "#3b82f6",  # Electric Blue
    "#10b981",  # Emerald Green
    "#f59e0b",  # Amber Orange
    "#8b5cf6",  # Purple Violet
    "#ec4899",  # Neon Pink
    "#06b6d4",  # Cyan Blue
    "#f97316",  # Deep Sunset Orange
    "#14b8a6",  # Vibrant Teal
    "#e11d48",  # Rose Red
    "#84cc16",  # Lime Green
    "#6366f1",  # Indigo
    "#d946ef",  # Fuchsia
]

def get_untaken_project_color(db_path: Optional[Path] = None) -> str:
    """Returns a random untaken color from the palette, or random choice if all are taken."""
    conn = get_connection(db_path)
    rows = conn.execute("SELECT color FROM projects WHERE status = 'active'").fetchall()
    taken = {r["color"].lower() for r in rows if r["color"]}
    untaken = [c for c in PROJECT_PALETTE if c.lower() not in taken]
    if untaken:
        return random.choice(untaken)
    return random.choice(PROJECT_PALETTE)

def get_or_create_project(name: str, category: str = "External", db_path: Optional[Path] = None) -> Dict[str, Any]:
    clean_name = name.strip()
    # Support callers passing db_path as second positional argument: get_or_create_project(name, db_path)
    if isinstance(category, Path):
        db_path = category
        category = "External"
    elif isinstance(category, str) and (category.endswith(".sqlite") or "/" in category or "\\" in category):
        db_path = Path(category)
        category = "External"

    conn = get_connection(db_path)
    with conn:
        row = conn.execute("SELECT * FROM projects WHERE LOWER(name) = LOWER(?)", (clean_name,)).fetchone()
        if row:
            return dict(row)
        auto_color = get_untaken_project_color(db_path)
        valid_cat = "School" if str(category).strip().lower() == "school" else "External"
        cursor = conn.execute("INSERT INTO projects (name, color, category) VALUES (?, ?, ?)", (clean_name, auto_color, valid_cat))
        new_row = conn.execute("SELECT * FROM projects WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(new_row)

def create_project(name: str,
                   description: str = "",
                   color: Optional[str] = None,
                   category: str = "External",
                   due_date: Optional[str] = None,
                   initial_task: Optional[str] = None,
                   course_id: Optional[int] = None,
                   db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Manually creates a new project with optional initial task, category ('School' or 'External'), accent color, course tag, and due date."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Project name cannot be empty")
    valid_cat = "School" if str(category).strip().lower() == "school" else "External"
    conn = get_connection(db_path)
    with conn:
        row = conn.execute("SELECT * FROM projects WHERE LOWER(name) = LOWER(?)", (clean_name,)).fetchone()
        assigned_color = color if color and color != "#3b82f6" else (row["color"] if row and row["color"] else get_untaken_project_color(db_path))
        if row:
            conn.execute("""
                UPDATE projects 
                SET description = CASE WHEN ? != '' THEN ? ELSE description END,
                    color = ?,
                    category = ?,
                    due_date = COALESCE(?, due_date),
                    course_id = COALESCE(?, course_id),
                    status = 'active',
                    completed_at = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (description, description, assigned_color, valid_cat, due_date, course_id, row["id"]))
            proj_id = row["id"]
        else:
            cursor = conn.execute("""
                INSERT INTO projects (name, description, color, category, due_date, course_id, status)
                VALUES (?, ?, ?, ?, ?, ?, 'active')
            """, (clean_name, description, assigned_color, valid_cat, due_date, course_id))
            proj_id = cursor.lastrowid

        if initial_task and initial_task.strip():
            create_task(
                title=initial_task.strip(),
                project_name=clean_name,
                tier="focus",
                course_id=course_id,
                db_path=db_path
            )

        new_row = conn.execute("""
            SELECT p.*, c.course_code AS course_code, c.course_name AS course_name, c.color AS course_color
            FROM projects p
            LEFT JOIN edimension_courses c ON p.course_id = c.id
            WHERE p.id = ?
        """, (proj_id,)).fetchone()
        return dict(new_row)

def delete_project(project_id: int, delete_tasks: bool = False, db_path: Optional[Path] = None) -> bool:
    """Permanently deletes a project. If delete_tasks is True, subtasks are removed; otherwise unlinked."""
    conn = get_connection(db_path)
    with conn:
        if delete_tasks:
            conn.execute("DELETE FROM tasks WHERE project_id = ?", (project_id,))
            conn.execute("DELETE FROM events WHERE project_id = ?", (project_id,))
        else:
            conn.execute("UPDATE tasks SET project_id = NULL WHERE project_id = ?", (project_id,))
            conn.execute("UPDATE events SET project_id = NULL WHERE project_id = ?", (project_id,))
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    return True

def complete_project(project_id: int, complete_subtasks: bool = True, db_path: Optional[Path] = None) -> bool:
    """Wraps up a project, marking it completed and completing open subtasks."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE projects 
            SET status = 'completed', completed_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (project_id,))
        if complete_subtasks:
            conn.execute("""
                UPDATE tasks 
                SET status = 'completed', completed_at = CURRENT_TIMESTAMP
                WHERE project_id = ? AND status = 'pending'
            """, (project_id,))
    return True

def reopen_project(project_id: int, db_path: Optional[Path] = None) -> bool:
    """Restores a completed project back to active status."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE projects 
            SET status = 'active', completed_at = NULL, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (project_id,))
    return True

def reopen_task(task_id: int, db_path: Optional[Path] = None) -> bool:
    """Restores a completed task back to pending status."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE tasks 
            SET status = 'pending', completed_at = NULL
            WHERE id = ?
        """, (task_id,))
    return True

def get_all_projects(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    rows = conn.execute("""
        SELECT p.*, c.course_code AS course_code, c.course_name AS course_name, c.color AS course_color
        FROM projects p
        LEFT JOIN edimension_courses c ON p.course_id = c.id
        WHERE p.status = 'active'
        ORDER BY p.name ASC
    """).fetchall()
    return [dict(r) for r in rows]

# --- Task Operations ---

def create_task(title: str,
                description: str = "",
                project_name: Optional[str] = None,
                tier: str = "focus",
                due_date: Optional[str] = None,
                due_date_raw: Optional[str] = None,
                recurrence: Optional[str] = None,
                priority_placement: Optional[str] = "normal",
                is_time_sensitive: Optional[bool] = None,
                course_id: Optional[int] = None,
                db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    project_id = None
    if project_name:
        proj = get_or_create_project(project_name, db_path=db_path)
        project_id = proj["id"]

    time_sensitive_val = 1 if is_time_sensitive else 0

    task_id = None
    with conn:
        count = conn.execute("SELECT COUNT(*) FROM tasks WHERE tier = ? AND status = 'pending'", (tier,)).fetchone()[0]
        max_order = conn.execute("SELECT COALESCE(MAX(priority_order), 0) + 1 FROM tasks WHERE tier = ?", (tier,)).fetchone()[0]

        if priority_placement == "top":
            target_order = 1
            conn.execute("UPDATE tasks SET priority_order = priority_order + 1 WHERE tier = ? AND status = 'pending' AND priority_order >= 1", (tier,))
        elif priority_placement == "high":
            # Place in top quarter: if count is 4, target is 2; if 8, target is 2 or 3; if <=1, target is 1
            target_order = max(1, count // 4 + 1)
            conn.execute("UPDATE tasks SET priority_order = priority_order + 1 WHERE tier = ? AND status = 'pending' AND priority_order >= ?", (tier, target_order))
        elif priority_placement == "low":
            # Place in lower quarter (around 75% down)
            target_order = max(1, (count * 3) // 4 + 1)
            conn.execute("UPDATE tasks SET priority_order = priority_order + 1 WHERE tier = ? AND status = 'pending' AND priority_order >= ?", (tier, target_order))
        else:
            # "lowest" or "normal"
            target_order = max_order

        now_created_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor = conn.execute("""
            INSERT INTO tasks (title, description, project_id, tier, due_date, due_date_raw, recurrence, priority_order, is_time_sensitive, course_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, description, project_id, tier, due_date, due_date_raw, recurrence, target_order, time_sensitive_val, course_id, now_created_str))
        task_id = cursor.lastrowid
        # Auto-insert items with deadlines on the current day into today's Tasking Priority sequence
        if due_date:
            task_day = str(due_date).split("T")[0].split(" ")[0]
            today_iso = datetime.date.today().isoformat()
            if task_day == today_iso:
                order_row = conn.execute("SELECT order_data FROM daily_orders WHERE date = ?", (today_iso,)).fetchone()
                try:
                    cur_order = json.loads(order_row["order_data"]) if (order_row and order_row["order_data"]) else []
                except Exception:
                    cur_order = []
                already = any(
                    isinstance(it, dict) and (it.get("type", "task") == "task") and str(it.get("id")) == str(task_id)
                    for it in cur_order
                )
                if not already:
                    mil = format_military_time(due_date)
                    p_name = None
                    p_color = None
                    if project_id:
                        pr_row = conn.execute("SELECT name, color FROM projects WHERE id = ?", (project_id,)).fetchone()
                        if pr_row:
                            p_name = pr_row["name"]
                            p_color = pr_row["color"]
                    cur_order.append({
                        "type": "task",
                        "id": int(task_id),
                        "title": title,
                        "tier": tier,
                        "time": f"@ {mil}" if mil else "",
                        "completed": False,
                        "project_name": p_name,
                        "project_color": p_color,
                    })
                    conn.execute("""
                        INSERT INTO daily_orders (date, order_data, updated_at)
                        VALUES (?, ?, CURRENT_TIMESTAMP)
                        ON CONFLICT(date) DO UPDATE SET order_data = excluded.order_data, updated_at = CURRENT_TIMESTAMP
                    """, (today_iso, json.dumps(cur_order)))
    return get_task_by_id(task_id, db_path)

def get_task_by_id(task_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    query = """
        SELECT t.*, p.name as project_name, p.color as project_color,
               c.course_code as course_code, c.course_name as course_name, c.color as course_color
        FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        LEFT JOIN edimension_courses c ON t.course_id = c.id
        WHERE t.id = ?
    """
    row = conn.execute(query, (task_id,)).fetchone()
    if not row:
        return None
    d = dict(row)
    d["urgency"] = compute_urgency(d["due_date"], is_completed=bool(d.get("completed") or d.get("status") == "completed"))
    # Fetch attached reminders
    rem_rows = conn.execute("SELECT * FROM reminders WHERE task_id = ? ORDER BY id ASC", (task_id,)).fetchall()
    d["reminders"] = [dict(r) for r in rem_rows]
    return d

def update_task_order(task_ids: List[int], db_path: Optional[Path] = None) -> None:
    """Updates priority_order for an ordered list of task IDs from drag-and-drop."""
    conn = get_connection(db_path)
    with conn:
        for order, tid in enumerate(task_ids, start=1):
            conn.execute("UPDATE tasks SET priority_order = ? WHERE id = ?", (order, tid))

def update_task_status(task_id: int, status: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Updates status and completed_at timestamp for a task."""
    conn = get_connection(db_path)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with conn:
        if status == "completed":
            conn.execute("UPDATE tasks SET status = ?, completed_at = ? WHERE id = ?", (status, now_str, task_id))
        else:
            conn.execute("UPDATE tasks SET status = ?, completed_at = NULL WHERE id = ?", (status, task_id))
    return get_task_by_id(task_id, db_path)

def get_tasks_for_day(target_date: Optional[datetime.date] = None, db_path: Optional[Path] = None, today_date: Optional[datetime.date] = None) -> Dict[str, Any]:
    """Gets tasks categorized into 'focus' and 'trivial', including tasks completed today and project grouping."""
    if target_date is None:
        target_date = today_date or datetime.date.today()
    effective_today = today_date or datetime.date.today()

    date_str = target_date.strftime("%Y-%m-%d")
    is_today = (target_date == effective_today)
    is_past = (target_date < effective_today)
    conn = get_connection(db_path)

    # 1. Fetch tasks scheduled, completed, or historically locked/rolled over for this target_date
    pinned_ids: set = set()
    rollover_ids: set = set()
    if is_past:
        pinned_ids = set(_get_daily_order_task_ids(conn, date_str))
        rollover_rows = conn.execute(
            "SELECT DISTINCT task_id FROM task_rollovers WHERE from_date = date(?)",
            (date_str,),
        ).fetchall()
        rollover_ids = {int(rr["task_id"]) for rr in rollover_rows}
        extra_clause = ""
        params: List[Any] = [date_str, date_str, date_str, date_str]
        if pinned_ids:
            placeholders = ",".join(["?"] * len(pinned_ids))
            extra_clause = f" OR t.id IN ({placeholders})"
            params.extend(sorted(pinned_ids))
        query = f"""
            SELECT DISTINCT t.*, p.name as project_name, p.color as project_color,
                   c.course_code as course_code, c.course_name as course_name, c.color as course_color
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            LEFT JOIN edimension_courses c ON t.course_id = c.id
            WHERE t.status != 'cancelled'
              AND (
                  DATE(t.due_date) = DATE(?)
                  OR (t.status = 'completed' AND (DATE(t.completed_at) = DATE(?) OR (t.completed_at IS NULL AND DATE(t.due_date) = DATE(?))))
                  OR t.id IN (SELECT task_id FROM task_rollovers WHERE from_date = date(?))
                  {extra_clause}
              )
            ORDER BY
                CASE WHEN t.status = 'completed' AND DATE(t.completed_at) = DATE('{date_str}') THEN 1 ELSE 0 END ASC,
                t.priority_order ASC,
                t.due_date ASC,
                t.created_at ASC
        """
        rows = conn.execute(query, tuple(params)).fetchall()
    elif is_today:
        query = """
            SELECT t.*, p.name as project_name, p.color as project_color,
                   c.course_code as course_code, c.course_name as course_name, c.color as course_color
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            LEFT JOIN edimension_courses c ON t.course_id = c.id
            WHERE (t.status = 'pending' AND (t.due_date IS NULL OR DATE(t.due_date) <= DATE(?) OR t.recurrence IS NOT NULL))
               OR (t.status = 'completed' AND (DATE(t.completed_at) = DATE(?) OR (t.completed_at IS NULL AND DATE(t.due_date) = DATE(?))))
            ORDER BY 
                CASE WHEN t.status = 'completed' THEN 1 ELSE 0 END ASC,
                t.priority_order ASC, 
                t.due_date ASC,
                t.created_at ASC
        """
        rows = conn.execute(query, (date_str, date_str, date_str)).fetchall()
    else:
        query = """
            SELECT t.*, p.name as project_name, p.color as project_color,
                   c.course_code as course_code, c.course_name as course_name, c.color as course_color
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            LEFT JOIN edimension_courses c ON t.course_id = c.id
            WHERE (t.status = 'pending' AND DATE(t.due_date) = DATE(?))
               OR (t.status = 'completed' AND (DATE(t.completed_at) = DATE(?) OR (t.completed_at IS NULL AND DATE(t.due_date) = DATE(?))))
            ORDER BY 
                CASE WHEN t.status = 'completed' THEN 1 ELSE 0 END ASC,
                t.priority_order ASC, 
                t.due_date ASC,
                t.created_at ASC
        """
        rows = conn.execute(query, (date_str, date_str, date_str)).fetchall()
    focus_list = []
    trivial_list = []
    standalone_focus = []
    standalone_trivial = []

    def _apply_day_task_flags(item_d: Dict[str, Any]) -> None:
        due_day = str(item_d["due_date"]).split("T")[0].split(" ")[0] if item_d.get("due_date") else None
        comp_day = str(item_d["completed_at"]).split("T")[0].split(" ")[0] if item_d.get("completed_at") else None
        created_day = str(item_d["created_at"]).split("T")[0].split(" ")[0] if item_d.get("created_at") else None
        tid_int = int(item_d["id"])
        if is_past:
            completed_on_day = bool(
                item_d.get("status") == "completed"
                and (
                    comp_day == date_str
                    or (comp_day is None and due_day == date_str)
                    or (due_day == date_str and created_day is not None and created_day > date_str)
                )
            )
            if completed_on_day:
                item_d["status"] = "completed"
                item_d["completed"] = True
                item_d["is_overdue"] = False
                item_d["is_rolled_over"] = False
                item_d["historical_status"] = "completed"
            else:
                item_d["status"] = "pending"
                item_d["completed"] = False
                item_d["is_overdue"] = False
                item_d["is_rolled_over"] = True
                item_d["historical_status"] = "rolled_over"
            item_d["urgency"] = compute_urgency(item_d.get("due_date"), is_completed=completed_on_day)
        else:
            is_ov = bool(item_d.get("due_date") and item_d.get("status") == "pending" and due_day and due_day < date_str)
            item_d["is_overdue"] = is_ov
            item_d["is_rolled_over"] = is_ov
            item_d["urgency"] = compute_urgency(item_d.get("due_date"), is_completed=bool(item_d.get("completed") or item_d.get("status") == "completed"))

    for r in rows:
        d = dict(r)
        d["due_date_military"] = format_military_time(d["due_date"])
        _apply_day_task_flags(d)
        # Fetch attached reminders
        rem_rows = conn.execute("SELECT * FROM reminders WHERE task_id = ?", (d["id"],)).fetchall()
        d["reminders"] = [dict(rem) for rem in rem_rows]

        if d["tier"] == "trivial":
            trivial_list.append(d)
            if not d.get("project_id"):
                standalone_trivial.append(d)
        else:
            focus_list.append(d)
            if not d.get("project_id"):
                standalone_focus.append(d)

    # 2. Fetch projects with their tasks for the Projects Today panel
    # Only active projects that have tasks specifically due or completed today!
    projects_rows = conn.execute("""
        SELECT p.*, c.course_code AS course_code, c.course_name AS course_name, c.color AS course_color
        FROM projects p
        LEFT JOIN edimension_courses c ON p.course_id = c.id
        WHERE p.status = 'active'
        ORDER BY p.name ASC
    """).fetchall()
    projects_list = []
    for pr in projects_rows:
        p_dict = dict(pr)
        # Tasks due today or completed today (or rolled over from this past day) for this project
        if is_past:
            p_extra = ""
            p_params: List[Any] = [p_dict["id"], date_str, date_str, date_str, date_str]
            if pinned_ids:
                ph = ",".join(["?"] * len(pinned_ids))
                p_extra = f" OR id IN ({ph})"
                p_params.extend(sorted(pinned_ids))
            today_tasks_rows = conn.execute(f"""
                SELECT * FROM tasks
                WHERE project_id = ?
                  AND status != 'cancelled'
                  AND (
                    DATE(due_date) = DATE(?)
                    OR (status = 'completed' AND (DATE(completed_at) = DATE(?) OR (completed_at IS NULL AND DATE(due_date) = DATE(?))))
                    OR id IN (SELECT task_id FROM task_rollovers WHERE from_date = date(?))
                    {p_extra}
                  )
                ORDER BY priority_order ASC, due_date ASC
            """, tuple(p_params)).fetchall()
        elif is_today:
            today_tasks_rows = conn.execute("""
                SELECT * FROM tasks 
                WHERE project_id = ? 
                  AND (
                    (status = 'pending' AND (due_date IS NULL OR DATE(due_date) <= DATE(?)))
                    OR (status = 'completed' AND (DATE(completed_at) = DATE(?) OR (completed_at IS NULL AND DATE(due_date) = DATE(?))))
                  )
                ORDER BY CASE WHEN status = 'completed' THEN 1 ELSE 0 END ASC, priority_order ASC, due_date ASC
            """, (p_dict["id"], date_str, date_str, date_str)).fetchall()
        else:
            today_tasks_rows = conn.execute("""
                SELECT * FROM tasks 
                WHERE project_id = ? 
                  AND (
                    (status = 'pending' AND DATE(due_date) = DATE(?))
                    OR (status = 'completed' AND (DATE(completed_at) = DATE(?) OR (completed_at IS NULL AND DATE(due_date) = DATE(?))))
                  )
                ORDER BY CASE WHEN status = 'completed' THEN 1 ELSE 0 END ASC, priority_order ASC, due_date ASC
            """, (p_dict["id"], date_str, date_str, date_str)).fetchall()
        
        # Only show projects that have tasks to be done on this day
        if len(today_tasks_rows) == 0:
            continue

        p_tasks = []
        for pt in today_tasks_rows:
            pt_dict = dict(pt)
            pt_dict["due_date_military"] = format_military_time(pt_dict["due_date"])
            pt_dict["is_today"] = not is_past
            _apply_day_task_flags(pt_dict)
            p_tasks.append(pt_dict)
            
        p_dict["tasks"] = p_tasks

        # Also fetch later/future tasks for this project (greyed out, informational, not required today)
        later_tasks_rows = conn.execute("""
            SELECT * FROM tasks
            WHERE project_id = ?
              AND status = 'pending'
              AND (due_date IS NOT NULL AND DATE(due_date) > DATE(?))
            ORDER BY priority_order ASC, due_date ASC
        """, (p_dict["id"], date_str)).fetchall()

        later_tasks = []
        for lt in later_tasks_rows:
            lt_dict = dict(lt)
            lt_dict["urgency"] = compute_urgency(lt_dict["due_date"], is_completed=bool(lt_dict.get("completed") or lt_dict.get("status") == "completed"))
            lt_dict["due_date_military"] = format_military_time(lt_dict["due_date"])
            lt_dict["is_today"] = False
            lt_dict["is_later"] = True
            later_tasks.append(lt_dict)

        p_dict["later_tasks"] = later_tasks
        projects_list.append(p_dict)

    return {
        "focus": focus_list,
        "trivial": trivial_list,
        "standalone_focus": standalone_focus,
        "standalone_trivial": standalone_trivial,
        "projects": projects_list
    }

# --- Event Operations ---

def create_event(title: str,
                 start_time: str,
                 end_time: Optional[str] = None,
                 description: str = "",
                 project_name: Optional[str] = None,
                 recurrence: Optional[str] = None,
                 db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    project_id = None
    if project_name:
        proj = get_or_create_project(project_name, db_path=db_path)
        project_id = proj["id"]

    with conn:
        cursor = conn.execute("""
            INSERT INTO events (title, description, project_id, start_time, end_time, recurrence)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, description, project_id, start_time, end_time, recurrence))
        row = conn.execute("""
            SELECT e.*, p.name as project_name
            FROM events e
            LEFT JOIN projects p ON e.project_id = p.id
            WHERE e.id = ?
        """, (cursor.lastrowid,)).fetchone()
        return dict(row)

def update_event_status(event_id: int, status: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Updates event status ('scheduled', 'completed', 'cancelled')."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("UPDATE events SET status = ? WHERE id = ?", (status, event_id))
        row = conn.execute("""
            SELECT e.*, p.name as project_name
            FROM events e
            LEFT JOIN projects p ON e.project_id = p.id
            WHERE e.id = ?
        """, (event_id,)).fetchone()
        return dict(row) if row else None

def get_events_for_day(target_date: Optional[datetime.date] = None, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    if target_date is None:
        target_date = datetime.date.today()
    date_str = target_date.strftime("%Y-%m-%d")
    conn = get_connection(db_path)
    rows = conn.execute("""
        SELECT e.*, p.name as project_name
        FROM events e
        LEFT JOIN projects p ON e.project_id = p.id
        WHERE date(e.start_time) = date(?) AND e.status IN ('scheduled', 'completed', 'pending')
        ORDER BY CASE WHEN e.status = 'completed' THEN 1 ELSE 0 END ASC, e.start_time ASC
    """, (date_str,)).fetchall()
    
    events_list = []
    for r in rows:
        ed = dict(r)
        ed["start_time_military"] = format_military_time(ed.get("start_time"))
        ed["end_time_military"] = format_military_time(ed.get("end_time"))
        events_list.append(ed)
    return events_list

# --- Reminder Operations ---

def create_reminder(title: str,
                    details: str = "",
                    reminder_date: Optional[str] = None,
                    task_id: Optional[int] = None,
                    recurrence: Optional[str] = None,
                    source_app: str = "",
                    db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    if reminder_date:
        reminder_date = str(reminder_date).split("T")[0].split(" ")[0]
    else:
        reminder_date = datetime.date.today().strftime("%Y-%m-%d")
    clean_source = (source_app or "").strip().lower()[:32]
    with conn:
        cursor = conn.execute("""
            INSERT INTO reminders (title, details, task_id, reminder_date, recurrence, source_app)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, details, task_id, reminder_date, recurrence, clean_source))
        row = conn.execute("SELECT * FROM reminders WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)

def get_reminders_for_day(target_date: Optional[datetime.date] = None, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    if target_date is None:
        target_date = datetime.date.today()
    date_str = target_date.strftime("%Y-%m-%d")
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    conn = get_connection(db_path)
    rows = conn.execute("""
        SELECT r.*, t.title as task_title
        FROM reminders r
        LEFT JOIN tasks t ON r.task_id = t.id
        WHERE (r.reminder_date = ? OR r.reminder_date LIKE ? || '%' OR (r.reminder_date IS NULL AND ? = ?)) AND r.is_done = 0
        ORDER BY r.created_at ASC
    """, (date_str, date_str, date_str, today_str)).fetchall()
    return [dict(r) for r in rows]

def append_reminder_to_task(reminder_id: int, task_id: int, db_path: Optional[Path] = None) -> bool:
    conn = get_connection(db_path)
    with conn:
        conn.execute("UPDATE reminders SET task_id = ? WHERE id = ?", (task_id, reminder_id))
    return True

# --- Unorganized Queue Operations ---

def add_to_unorganized_queue(raw_input: str,
                             parsed_date: Optional[str] = None,
                             suggested_type: Optional[str] = None,
                             suggested_tier: Optional[str] = None,
                             suggested_project: Optional[str] = None,
                             reasoning: Optional[str] = None,
                             confidence: float = 0.0,
                             db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    with conn:
        cursor = conn.execute("""
            INSERT INTO unorganized_queue (raw_input, parsed_date, suggested_type, suggested_tier, suggested_project, reasoning, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (raw_input, parsed_date, suggested_type, suggested_tier, suggested_project, reasoning, confidence))
        row = conn.execute("SELECT * FROM unorganized_queue WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)

def get_unorganized_items(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM unorganized_queue WHERE status = 'pending' ORDER BY created_at DESC").fetchall()
    return [dict(r) for r in rows]

def delete_unorganized_item(item_id: int, db_path: Optional[Path] = None) -> bool:
    """Permanently deletes an unorganized queue item by ID."""
    conn = get_connection(db_path)
    with conn:
        cursor = conn.execute("DELETE FROM unorganized_queue WHERE id = ?", (item_id,))
        return cursor.rowcount > 0

# --- Notes Operations ---

def _enrich_note_row(row_dict: Dict[str, Any], proj_colors: Dict[str, str]) -> Dict[str, Any]:
    resolved_proj = row_dict.pop("resolved_project_name", None)
    resolved_ev = row_dict.pop("resolved_event_title", None)
    if resolved_proj:
        row_dict["project_name"] = resolved_proj
    elif row_dict.get("project_name"):
        row_dict["project_name"] = str(row_dict["project_name"]).strip() or None
    if resolved_ev:
        row_dict["event_title"] = resolved_ev
    elif row_dict.get("event_title"):
        row_dict["event_title"] = str(row_dict["event_title"]).strip() or None
    if row_dict.get("folder_name"):
        row_dict["folder_name"] = str(row_dict["folder_name"]).strip() or None
    else:
        row_dict["folder_name"] = None
    pname = row_dict.get("project_name")
    if not row_dict.get("project_color") and pname and pname in proj_colors:
        row_dict["project_color"] = proj_colors[pname]
    return row_dict

def get_notes(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    proj_colors = {
        r["name"]: r["color"]
        for r in conn.execute("SELECT name, color FROM projects WHERE name IS NOT NULL").fetchall()
        if r["color"]
    }
    rows = conn.execute("""
        SELECT n.*,
               COALESCE(NULLIF(TRIM(ep.name), ''), NULLIF(TRIM(n.project_name), '')) AS resolved_project_name,
               COALESCE(ep.color, np.color) AS project_color,
               COALESCE(NULLIF(TRIM(e.title), ''), NULLIF(TRIM(n.event_title), '')) AS resolved_event_title,
               e.start_time AS event_start_time
        FROM notes n
        LEFT JOIN events e ON n.event_id = e.id
        LEFT JOIN projects ep ON e.project_id = ep.id
        LEFT JOIN projects np ON LOWER(TRIM(n.project_name)) = LOWER(TRIM(np.name))
        ORDER BY n.updated_at DESC, n.id DESC
    """).fetchall()
    pin_counts = {
        int(r["note_id"]): int(r["cnt"] or 0)
        for r in conn.execute(
            "SELECT note_id, COUNT(*) AS cnt FROM note_linked_pins WHERE note_id IS NOT NULL GROUP BY note_id"
        ).fetchall()
        if r["note_id"] is not None
    }
    res = []
    for r in rows:
        item = _enrich_note_row(dict(r), proj_colors)
        item["pin_count"] = pin_counts.get(int(item["id"]), 0)
        res.append(item)
    return res

def save_note(content: str,
              title: str = "Quick Note",
              note_id: Optional[int] = None,
              project_name: Optional[str] = None,
              event_id: Optional[int] = None,
              event_title: Optional[str] = None,
              folder_name: Optional[str] = None,
              update_links: bool = False,
              db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    clean_proj = (project_name or "").strip() or None if project_name is not None else None
    clean_ev_title = (event_title or "").strip() or None if event_title is not None else None
    clean_ev_id = int(event_id) if event_id is not None else None
    clean_folder = (folder_name or "").strip() or None if folder_name is not None else None

    if clean_ev_id is not None:
        ev_row = conn.execute("""
            SELECT e.title, p.name AS project_name
            FROM events e
            LEFT JOIN projects p ON e.project_id = p.id
            WHERE e.id = ?
        """, (clean_ev_id,)).fetchone()
        if ev_row:
            if not clean_ev_title and ev_row["title"]:
                clean_ev_title = ev_row["title"]
            if not clean_proj and ev_row["project_name"]:
                clean_proj = ev_row["project_name"]

    if clean_proj:
        clean_folder = None

    with conn:
        if clean_folder:
            conn.execute("INSERT OR IGNORE INTO note_folders (name) VALUES (?)", (clean_folder,))
        if note_id:
            if update_links or clean_proj is not None or clean_ev_id is not None or clean_ev_title is not None or clean_folder is not None:
                conn.execute("""
                    UPDATE notes
                    SET title = ?, content = ?, project_name = ?, event_id = ?, event_title = ?, folder_name = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (title, content, clean_proj, clean_ev_id, clean_ev_title, clean_folder, note_id))
            else:
                conn.execute("UPDATE notes SET title = ?, content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (title, content, note_id))
            target_id = note_id
        else:
            cursor = conn.execute(
                "INSERT INTO notes (title, content, project_name, event_id, event_title, folder_name) VALUES (?, ?, ?, ?, ?, ?)",
                (title, content, clean_proj, clean_ev_id, clean_ev_title, clean_folder)
            )
            target_id = cursor.lastrowid

        row = conn.execute("""
            SELECT n.*,
                   COALESCE(NULLIF(TRIM(ep.name), ''), NULLIF(TRIM(n.project_name), '')) AS resolved_project_name,
                   COALESCE(ep.color, np.color) AS project_color,
                   COALESCE(NULLIF(TRIM(e.title), ''), NULLIF(TRIM(n.event_title), '')) AS resolved_event_title,
                   e.start_time AS event_start_time
            FROM notes n
            LEFT JOIN events e ON n.event_id = e.id
            LEFT JOIN projects ep ON e.project_id = ep.id
            LEFT JOIN projects np ON LOWER(TRIM(n.project_name)) = LOWER(TRIM(np.name))
            WHERE n.id = ?
        """, (target_id,)).fetchone()
        proj_colors = {
            r["name"]: r["color"]
            for r in conn.execute("SELECT name, color FROM projects WHERE name IS NOT NULL").fetchall()
            if r["color"]
        }
        return _enrich_note_row(dict(row), proj_colors)

def get_note_folders(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM note_folders ORDER BY LOWER(name) ASC").fetchall()
    return [dict(r) for r in rows]

def create_note_folder(name: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    clean = (name or "").strip()
    if not clean:
        raise ValueError("Folder name cannot be empty")
    conn = get_connection(db_path)
    with conn:
        existing = conn.execute("SELECT * FROM note_folders WHERE LOWER(TRIM(name)) = LOWER(?)", (clean,)).fetchone()
        if existing:
            return dict(existing)
        cursor = conn.execute("INSERT INTO note_folders (name) VALUES (?)", (clean,))
        row = conn.execute("SELECT * FROM note_folders WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)

def delete_note_folder(name: str, db_path: Optional[Path] = None) -> bool:
    clean = (name or "").strip()
    if not clean:
        return False
    conn = get_connection(db_path)
    with conn:
        conn.execute("UPDATE notes SET folder_name = NULL WHERE LOWER(TRIM(folder_name)) = LOWER(?)", (clean,))
        res = conn.execute("DELETE FROM note_folders WHERE LOWER(TRIM(name)) = LOWER(?)", (clean,))
        return res.rowcount > 0

def bulk_move_notes(note_ids: List[int],
                    project_name: Optional[str] = None,
                    folder_name: Optional[str] = None,
                    event_id: Optional[int] = None,
                    event_title: Optional[str] = None,
                    db_path: Optional[Path] = None) -> int:
    clean_ids = [int(i) for i in (note_ids or []) if i is not None]
    if not clean_ids:
        return 0
    clean_proj = (project_name or "").strip() or None if project_name is not None else None
    clean_folder = (folder_name or "").strip() or None if folder_name is not None else None
    clean_ev_id = int(event_id) if event_id is not None else None
    clean_ev_title = (event_title or "").strip() or None if event_title is not None else None
    if clean_proj:
        clean_folder = None
    conn = get_connection(db_path)
    with conn:
        if clean_folder:
            conn.execute("INSERT OR IGNORE INTO note_folders (name) VALUES (?)", (clean_folder,))
        placeholders = ",".join("?" for _ in clean_ids)
        cur = conn.execute(f"""
            UPDATE notes
            SET project_name = ?, folder_name = ?, event_id = ?, event_title = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id IN ({placeholders})
        """, [clean_proj, clean_folder, clean_ev_id, clean_ev_title, *clean_ids])
        return cur.rowcount

def bulk_delete_notes(note_ids: List[int], db_path: Optional[Path] = None) -> int:
    clean_ids = [int(i) for i in (note_ids or []) if i is not None]
    if not clean_ids:
        return 0
    conn = get_connection(db_path)
    with conn:
        placeholders = ",".join("?" for _ in clean_ids)
        conn.execute(f"DELETE FROM note_linked_pins WHERE note_id IN ({placeholders})", clean_ids)
        cur = conn.execute(f"DELETE FROM notes WHERE id IN ({placeholders})", clean_ids)
        return cur.rowcount

# --- Notes Pinboard & Linked App References (Zero Local Media Caching) ---

def _deserialize_note_pin(row: Any) -> Dict[str, Any]:
    """Converts a note_linked_pins SQLite row to a clean dict with live Drive thumbnail URL (no local cache)."""
    d = dict(row)
    try:
        d["meta"] = json.loads(d.get("meta_json") or "{}")
        if not isinstance(d["meta"], dict):
            d["meta"] = {}
    except Exception:
        d["meta"] = {}
    d.pop("meta_json", None)
    prov = (d.get("provider") or "").lower().strip()
    ext_id = (d.get("external_id") or "").strip()
    mime = (d.get("mime_type") or "").lower()
    has_thumb = bool(d["meta"].get("hasThumbnail") or d["meta"].get("thumbnailLink"))
    if prov == "gdrive" and ext_id and ((mime.startswith("image/") and mime != "image/svg+xml") or has_thumb):
        from urllib.parse import quote
        d["thumbnail_url"] = f"/api/linked/gdrive/files/{quote(ext_id, safe='')}/thumbnail"
    else:
        d["thumbnail_url"] = ""
    return d

def get_note_pins(note_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Lists all Linked App pins attached to a specific note."""
    conn = get_connection(db_path)
    rows = conn.execute("""
        SELECT p.*, n.title AS note_title, n.project_name, n.folder_name
        FROM note_linked_pins p
        JOIN notes n ON p.note_id = n.id
        WHERE p.note_id = ?
        ORDER BY p.position ASC, p.created_at DESC, p.id DESC
    """, (int(note_id),)).fetchall()
    return [_deserialize_note_pin(r) for r in rows]

def get_all_note_pins(
    provider: Optional[str] = None,
    note_id: Optional[int] = None,
    q: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """Lists all Linked App pins (standalone or note-linked) for the Pinboard."""
    conn = get_connection(db_path)
    clauses: List[str] = []
    params: List[Any] = []
    if provider and provider.strip().lower() not in ("", "all"):
        clauses.append("LOWER(p.provider) = LOWER(?)")
        params.append(provider.strip())
    if note_id is not None:
        clauses.append("p.note_id = ?")
        params.append(int(note_id))
    if q and q.strip():
        like = f"%{q.strip()}%"
        clauses.append("(p.title LIKE ? OR p.subtitle LIKE ? OR p.snippet LIKE ? OR COALESCE(n.title, '') LIKE ?)")
        params.extend([like, like, like, like])
    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = conn.execute(f"""
        SELECT p.*, COALESCE(n.title, '') AS note_title, n.project_name, n.folder_name
        FROM note_linked_pins p
        LEFT JOIN notes n ON p.note_id = n.id
        {where_sql}
        ORDER BY p.created_at DESC, p.id DESC
    """, params).fetchall()
    return [_deserialize_note_pin(r) for r in rows]

def get_note_pin(pin_id: int, db_path: Optional[Path] = None, conn: Optional[sqlite3.Connection] = None) -> Optional[Dict[str, Any]]:
    """Fetches a single pin record by ID."""
    c = conn if conn is not None else get_connection(db_path)
    row = c.execute("""
        SELECT p.*, COALESCE(n.title, '') AS note_title, n.project_name, n.folder_name
        FROM note_linked_pins p
        LEFT JOIN notes n ON p.note_id = n.id
        WHERE p.id = ?
    """, (int(pin_id),)).fetchone()
    return _deserialize_note_pin(row) if row else None

def create_note_pin(
    note_id: Optional[int],
    provider: str,
    title: str,
    item_kind: str = "item",
    linked_item_id: Optional[int] = None,
    external_id: str = "",
    subtitle: str = "",
    snippet: str = "",
    external_url: str = "",
    mime_type: str = "",
    meta: Optional[Dict[str, Any]] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Creates a Linked App pin on the standalone Pinboard (note_id=None) or attached to a note."""
    clean_prov = (provider or "clip").strip().lower() or "clip"
    clean_title = (title or "Untitled Reference").strip()[:300]
    clean_ext_id = str(external_id or "").strip()
    clean_kind = (item_kind or "item").strip().lower() or "item"
    clean_nid = int(note_id) if note_id is not None else None
    meta_str = json.dumps(meta or {})
    conn = get_connection(db_path)
    with conn:
        if clean_nid is not None:
            note_row = conn.execute("SELECT id, title FROM notes WHERE id = ?", (clean_nid,)).fetchone()
            if not note_row:
                raise ValueError("Target note not found")

        if clean_ext_id:
            if clean_nid is not None:
                existing = conn.execute("""
                    SELECT id FROM note_linked_pins
                    WHERE note_id = ? AND LOWER(provider) = LOWER(?) AND external_id = ?
                    LIMIT 1
                """, (clean_nid, clean_prov, clean_ext_id)).fetchone()
            else:
                existing = conn.execute("""
                    SELECT id FROM note_linked_pins
                    WHERE note_id IS NULL AND LOWER(provider) = LOWER(?) AND external_id = ?
                    LIMIT 1
                """, (clean_prov, clean_ext_id)).fetchone()
            if existing:
                conn.execute("""
                    UPDATE note_linked_pins
                    SET item_kind = ?, linked_item_id = COALESCE(?, linked_item_id),
                        title = ?, subtitle = ?, snippet = ?, external_url = ?,
                        mime_type = ?, meta_json = ?
                    WHERE id = ?
                """, (
                    clean_kind, linked_item_id, clean_title, str(subtitle or "")[:300],
                    str(snippet or "")[:1200], str(external_url or "")[:1000],
                    str(mime_type or "")[:200], meta_str, int(existing["id"]),
                ))
                pin = get_note_pin(int(existing["id"]), db_path=db_path, conn=conn)
                if pin:
                    pin["already_pinned"] = True
                return pin or {}

        if clean_nid is not None:
            pos_row = conn.execute(
                "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM note_linked_pins WHERE note_id = ?",
                (clean_nid,),
            ).fetchone()
        else:
            pos_row = conn.execute(
                "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM note_linked_pins WHERE note_id IS NULL",
            ).fetchone()
        next_pos = int(pos_row["next_pos"] if pos_row else 0)
        cur = conn.execute("""
            INSERT INTO note_linked_pins (
                note_id, provider, item_kind, linked_item_id, external_id,
                title, subtitle, snippet, external_url, mime_type, meta_json, position
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            clean_nid, clean_prov, clean_kind, linked_item_id, clean_ext_id,
            clean_title, str(subtitle or "")[:300], str(snippet or "")[:1200],
            str(external_url or "")[:1000], str(mime_type or "")[:200], meta_str, next_pos,
        ))
        pin = get_note_pin(int(cur.lastrowid), db_path=db_path, conn=conn)
        if pin:
            pin["already_pinned"] = False
        return pin or {}

def delete_note_pin(pin_id: int, note_id: Optional[int] = None, db_path: Optional[Path] = None) -> bool:
    """Removes a pinned Linked App reference from a note (or globally by pin_id)."""
    conn = get_connection(db_path)
    with conn:
        if note_id is not None:
            cur = conn.execute("DELETE FROM note_linked_pins WHERE id = ? AND note_id = ?", (int(pin_id), int(note_id)))
        else:
            cur = conn.execute("DELETE FROM note_linked_pins WHERE id = ?", (int(pin_id),))
        return cur.rowcount > 0

def get_edimension_item(item_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Fetches a single eDimension calendar/assignment row joined with course info."""
    conn = get_connection(db_path)
    row = conn.execute("""
        SELECT ei.*, c.course_code AS joined_course_code, c.course_name AS joined_course_name, c.color AS joined_course_color
        FROM edimension_items ei
        LEFT JOIN edimension_courses c ON ei.course_id = c.id
        WHERE ei.id = ?
    """, (int(item_id),)).fetchone()
    return dict(row) if row else None

# --- History Log Operations ---

def log_history(raw_input: str,
                extracted_date: Optional[str],
                llm_classification: Dict[str, Any],
                target_entity_type: str,
                target_entity_id: Optional[int],
                status: str = "success",
                error_message: Optional[str] = None,
                db_path: Optional[Path] = None) -> int:
    conn = get_connection(db_path)
    with conn:
        cursor = conn.execute("""
            INSERT INTO history (raw_input, extracted_date, llm_classification, target_entity_type, target_entity_id, status, error_message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (raw_input, extracted_date, json.dumps(llm_classification), target_entity_type, target_entity_id, status, error_message))
        return cursor.lastrowid

def get_history(limit: int = 50, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM history ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    res = []
    for r in rows:
        d = dict(r)
        try:
            d["llm_classification"] = json.loads(d["llm_classification"])
        except Exception:
            pass
        res.append(d)
    return res

def purge_old_completed_tasks(retention_days: int = 30, ref_date: Optional[datetime.date] = None, db_path: Optional[Path] = None) -> int:
    """
    Enforces 30-day history retention for completed tasks only.
    Deletes completed tasks older than retention_days ago.
    Before deleting, automatically snapshots and archives daily completion metrics
    (total scheduled, completed, and completion percentage) into day_seals for each affected date
    so productivity statistics can be referenced indefinitely far in the future.
    Projects, notes, events, reminders, and historical day_seals stay indefinite.
    """
    conn = get_connection(db_path)
    base_date = ref_date or datetime.date.today()
    cutoff_date = (base_date - datetime.timedelta(days=retention_days)).strftime("%Y-%m-%d")

    with conn:
        # 1. Identify distinct dates for completed tasks older than the 30-day cutoff
        old_day_rows = conn.execute("""
            SELECT DISTINCT date(COALESCE(completed_at, due_date, created_at)) as comp_date
            FROM tasks
            WHERE status = 'completed'
              AND date(COALESCE(completed_at, due_date, created_at)) < ?
              AND COALESCE(completed_at, due_date, created_at) IS NOT NULL
        """, (cutoff_date,)).fetchall()

        # 2. Permanently record daily metrics into day_seals if not already sealed
        for row in old_day_rows:
            d_str = row["comp_date"]
            if not d_str:
                continue
            seal = conn.execute("SELECT 1 FROM day_seals WHERE date = ? AND is_sealed = 1", (d_str,)).fetchone()
            if not seal:
                completed_cnt = conn.execute("""
                    SELECT COUNT(*) FROM tasks
                    WHERE status = 'completed' AND (date(completed_at) = ? OR (completed_at IS NULL AND date(due_date) = ?))
                """, (d_str, d_str)).fetchone()[0]

                total_cnt = conn.execute("""
                    SELECT COUNT(DISTINCT id) FROM tasks
                    WHERE (date(due_date) = ? OR (status = 'completed' AND (date(completed_at) = ? OR date(due_date) = ?)))
                      AND status != 'cancelled'
                """, (d_str, d_str, d_str)).fetchone()[0]

                rate = min(100, round((completed_cnt / total_cnt) * 100)) if total_cnt > 0 else 0

                conn.execute("""
                    INSERT INTO day_seals (date, completion_rate, total_tasks, completed_tasks, retro_notes, is_sealed)
                    VALUES (?, ?, ?, ?, 'Archived metrics (30-day task retention)', 1)
                    ON CONFLICT(date) DO UPDATE SET
                        completion_rate = excluded.completion_rate,
                        total_tasks = excluded.total_tasks,
                        completed_tasks = excluded.completed_tasks,
                        is_sealed = 1
                """, (d_str, rate, total_cnt, completed_cnt))

        # 3. Disconnect any reminders linked to tasks that are about to be deleted
        conn.execute("""
            UPDATE reminders SET task_id = NULL
            WHERE task_id IN (
                SELECT id FROM tasks
                WHERE status = 'completed'
                  AND date(COALESCE(completed_at, due_date, created_at)) < ?
            )
        """, (cutoff_date,))

        # 4. Delete the completed tasks older than cutoff
        del_cursor = conn.execute("""
            DELETE FROM tasks
            WHERE status = 'completed'
              AND date(COALESCE(completed_at, due_date, created_at)) < ?
        """, (cutoff_date,))
        deleted_count = del_cursor.rowcount

    return deleted_count

def get_history_archive(limit: int = 500, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Returns structured archive data for the History tab: completed projects, completed tasks, inactive reminders, and audit log."""
    # Enforce 30-day retention for completed tasks
    purge_old_completed_tasks(retention_days=30, db_path=db_path)

    conn = get_connection(db_path)

    # 1. Completed projects (stay indefinite)
    proj_rows = conn.execute("""
        SELECT p.*,
               (SELECT COUNT(*) FROM tasks t WHERE t.project_id = p.id AND t.status = 'completed') as completed_tasks_count,
               (SELECT COUNT(*) FROM tasks t WHERE t.project_id = p.id) as total_tasks_count
        FROM projects p
        WHERE p.status = 'completed'
        ORDER BY p.completed_at DESC, p.updated_at DESC
        LIMIT ?
    """, (limit,)).fetchall()
    completed_projects = []
    for pr in proj_rows:
        d = dict(pr)
        d["completed_at_military"] = format_military_time(d.get("completed_at") or d.get("updated_at"), include_date=True)
        completed_projects.append(d)

    # 2. Completed tasks (30-day retention)
    task_rows = conn.execute("""
        SELECT t.*, p.name as project_name, p.color as project_color
        FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        WHERE t.status = 'completed'
        ORDER BY t.completed_at DESC, t.id DESC
        LIMIT ?
    """, (limit,)).fetchall()
    completed_tasks = []
    for tr in task_rows:
        d = dict(tr)
        d["completed_at_military"] = format_military_time(d.get("completed_at"), include_date=True)
        d["due_date_military"] = format_military_time(d.get("due_date"), include_date=True)
        completed_tasks.append(d)

    # 3. Inactive / Completed reminders
    rem_rows = conn.execute("""
        SELECT r.*, t.title as task_title, t.status as task_status
        FROM reminders r
        LEFT JOIN tasks t ON r.task_id = t.id
        WHERE r.is_done = 1 OR (r.task_id IS NOT NULL AND t.status = 'completed')
        ORDER BY r.created_at DESC
        LIMIT ?
    """, (limit,)).fetchall()
    inactive_reminders = []
    for rr in rem_rows:
        d = dict(rr)
        d["created_at_military"] = format_military_time(d.get("created_at"), include_date=True)
        inactive_reminders.append(d)

    # 4. Ingestion audit log
    audit_log = get_history(limit=50, db_path=db_path)

    # 5. Dismissed upcoming eDimension assignments (recoverable from Archive)
    edim_rows = conn.execute("""
        SELECT ei.*,
               c.course_code AS tagged_course_code,
               c.course_name AS tagged_course_name,
               c.color AS tagged_course_color
        FROM edimension_items ei
        LEFT JOIN edimension_courses c ON ei.course_id = c.id
        WHERE COALESCE(ei.is_dismissed, 0) = 1
        ORDER BY ei.dismissed_at DESC, ei.id DESC
        LIMIT ?
    """, (limit,)).fetchall()
    dismissed_edimension_items = []
    for er in edim_rows:
        ed = dict(er)
        ed["due_date_military"] = format_military_time(ed.get("due_or_start"), include_date=True)
        ed["dismissed_at_military"] = format_military_time(ed.get("dismissed_at"), include_date=True)
        dismissed_edimension_items.append(ed)

    return {
        "completed_projects": completed_projects,
        "completed_tasks": completed_tasks,
        "inactive_reminders": inactive_reminders,
        "dismissed_edimension_items": dismissed_edimension_items,
        "audit_log": audit_log
    }

def format_bytes(size_bytes: int) -> str:
    """Formats raw bytes into a human-readable string (B, KB, MB, GB)."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

def _get_dir_size_and_count(dir_path: Path) -> Tuple[int, int]:
    """Calculates total file size and file count inside a directory tree."""
    if not dir_path.exists():
        return 0, 0
    total = 0
    count = 0
    try:
        for p in dir_path.rglob("*"):
            if p.is_file():
                try:
                    total += p.stat().st_size
                    count += 1
                except (OSError, FileNotFoundError):
                    pass
    except (OSError, FileNotFoundError):
        pass
    return total, count

_STORAGE_INFO_CACHE: Dict[str, Any] = {
    "llm": {"timestamp": 0.0, "data": None},
    "runtime": {"timestamp": 0.0, "data": None}
}

def _get_llm_storage_info(force_refresh: bool = False) -> Dict[str, Any]:
    """
    Discovers local Ollama models on the host or in on-disk caches, computing
    the exact storage footprint of local AI models/weights.
    """
    global _STORAGE_INFO_CACHE
    import time
    now = time.time()
    cache_entry = _STORAGE_INFO_CACHE.get("llm", {})
    if not force_refresh and cache_entry.get("data") is not None and (now - cache_entry.get("timestamp", 0) < 15.0):
        return cache_entry["data"]

    # 1. Configured target model & candidate endpoints
    target_model = "llama3.2:3b"
    candidate_urls = []
    try:
        from config.config import get_or_create_config, get_ollama_candidate_urls
        cfg = get_or_create_config()
        if cfg.get("ollama_model"):
            target_model = cfg["ollama_model"]
        elif cfg.get("active_llm"):
            target_model = cfg["active_llm"]
        candidate_urls = get_ollama_candidate_urls()
    except Exception:
        candidate_urls = ["http://127.0.0.1:11434"]

    # 2. Check candidate Ollama on-disk directories
    candidate_dirs: List[Path] = []
    if os.environ.get("OLLAMA_MODELS"):
        candidate_dirs.append(Path(os.environ["OLLAMA_MODELS"]))

    # Windows paths
    candidate_dirs.append(Path.home() / ".ollama" / "models")
    if os.environ.get("LOCALAPPDATA"):
        candidate_dirs.append(Path(os.environ["LOCALAPPDATA"]) / "Ollama" / "models")

    # Linux systemd service / standard paths (e.g. Shuttle PC Ubuntu install)
    candidate_dirs.append(Path("/usr/share/ollama/.ollama/models"))
    candidate_dirs.append(Path("/root/.ollama/models"))

    disk_bytes = 0
    disk_count = 0
    found_disk_path: Optional[str] = None
    seen_dirs = set()
    for d in candidate_dirs:
        try:
            resolved_d = d.resolve()
            if resolved_d in seen_dirs:
                continue
            seen_dirs.add(resolved_d)
            if resolved_d.exists() and resolved_d.is_dir():
                b, c = _get_dir_size_and_count(resolved_d)
                if b > disk_bytes:
                    disk_bytes = b
                    disk_count = c
                    found_disk_path = str(resolved_d)
        except Exception:
            pass

    # 3. Query Ollama API if accessible
    api_online = False
    api_models: List[Dict[str, Any]] = []
    api_total_bytes = 0
    endpoint_used: Optional[str] = None

    import httpx
    for url in candidate_urls:
        try:
            with httpx.Client(timeout=httpx.Timeout(1.0, connect=0.4)) as client:
                resp = client.get(f"{url.rstrip('/')}/api/tags")
                if resp.status_code == 200:
                    payload = resp.json()
                    raw_models = payload.get("models", [])
                    api_online = True
                    endpoint_used = url
                    for m in raw_models:
                        m_size = int(m.get("size", 0))
                        api_total_bytes += m_size
                        details = m.get("details", {})
                        api_models.append({
                            "name": m.get("name", "unknown"),
                            "size_bytes": m_size,
                            "formatted": format_bytes(m_size),
                            "modified_at": m.get("modified_at"),
                            "parameter_size": details.get("parameter_size", ""),
                            "quantization": details.get("quantization_level", "")
                        })
                    break
        except Exception:
            continue

    total_bytes = max(api_total_bytes, disk_bytes)
    result = {
        "online": api_online,
        "endpoint": endpoint_used,
        "active_model": target_model,
        "model_count": len(api_models) if api_models else (1 if disk_bytes > 0 else 0),
        "total_bytes": total_bytes,
        "formatted": format_bytes(total_bytes),
        "models": api_models,
        "storage_path": found_disk_path
    }
    _STORAGE_INFO_CACHE["llm"] = {"timestamp": now, "data": result}
    return result

def _get_runtime_env_info(base_dir: Path, force_refresh: bool = False) -> Dict[str, Any]:
    """Computes the footprint of the active Python virtual environment."""
    global _STORAGE_INFO_CACHE
    import time
    now = time.time()
    cache_entry = _STORAGE_INFO_CACHE.get("runtime", {})
    if not force_refresh and cache_entry.get("data") is not None and (now - cache_entry.get("timestamp", 0) < 30.0):
        return cache_entry["data"]

    venv_bytes = 0
    venv_count = 0
    found_venv_path: Optional[str] = None
    for vname in ["venv", ".venv", "env"]:
        candidate_venv = base_dir / vname
        if candidate_venv.exists() and candidate_venv.is_dir():
            v_b, v_c = _get_dir_size_and_count(candidate_venv)
            if v_b > venv_bytes:
                venv_bytes = v_b
                venv_count = v_c
                found_venv_path = str(candidate_venv)

    result = {
        "path": found_venv_path,
        "size_bytes": venv_bytes,
        "formatted": format_bytes(venv_bytes),
        "file_count": venv_count,
        "python_version": sys.version.split()[0],
        "detected": found_venv_path is not None
    }
    _STORAGE_INFO_CACHE["runtime"] = {"timestamp": now, "data": result}
    return result

def _get_process_ram_info() -> Dict[str, Any]:
    """Computes physical resident memory (RSS) of the active PETTR Python process."""
    rss_bytes = 0
    pid = os.getpid()

    # 1. Linux /proc/self/status
    try:
        if os.path.exists("/proc/self/status"):
            with open("/proc/self/status", "r") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        rss_bytes = int(line.split()[1]) * 1024
                        break
    except Exception:
        pass

    # 2. Linux / macOS resource module
    if rss_bytes == 0:
        try:
            import resource
            ru = resource.getrusage(resource.RUSAGE_SELF)
            if sys.platform == "darwin":
                rss_bytes = int(ru.ru_maxrss)
            else:
                rss_bytes = int(ru.ru_maxrss) * 1024
        except Exception:
            pass

    # 3. Windows ctypes API
    if rss_bytes == 0 and sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            class _PM(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]
            p = _PM()
            p.cb = ctypes.sizeof(_PM)
            k32 = ctypes.windll.kernel32
            fn = getattr(k32, "K32GetProcessMemoryInfo", None) or getattr(ctypes.windll.psapi, "GetProcessMemoryInfo", None)
            if fn:
                fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(_PM), wintypes.DWORD]
                fn.restype = wintypes.BOOL
                if fn(k32.GetCurrentProcess(), ctypes.byref(p), p.cb):
                    rss_bytes = int(p.WorkingSetSize)
        except Exception:
            pass

    return {
        "pid": pid,
        "rss_bytes": rss_bytes,
        "rss_formatted": format_bytes(rss_bytes),
        "note": "Python ASGI application server resident memory"
    }

def _get_host_ram_info() -> Dict[str, Any]:
    """Retrieves total, used, and free physical RAM on the host server."""
    total_b, used_b, free_b, used_pct = 0, 0, 0, 0.0

    # 1. Linux /proc/meminfo
    try:
        if os.path.exists("/proc/meminfo"):
            mem = {}
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if ":" in line:
                        k, v = line.split(":", 1)
                        mem[k.strip()] = v.strip()
            total_kb = int(mem.get("MemTotal", "0 kB").split()[0])
            avail_kb = int(mem.get("MemAvailable", "0 kB").split()[0])
            if total_kb > 0:
                total_b = total_kb * 1024
                free_b = avail_kb * 1024
                used_b = total_b - free_b
                used_pct = round((used_b / total_b) * 100, 1)
    except Exception:
        pass

    # 2. Windows GlobalMemoryStatusEx
    if total_b == 0 and sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            class _MSE(ctypes.Structure):
                _fields_ = [
                    ("dwLength", wintypes.DWORD),
                    ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_uint64),
                    ("ullAvailPhys", ctypes.c_uint64),
                    ("ullTotalPageFile", ctypes.c_uint64),
                    ("ullAvailPageFile", ctypes.c_uint64),
                    ("ullTotalVirtual", ctypes.c_uint64),
                    ("ullAvailVirtual", ctypes.c_uint64),
                    ("ullAvailExtendedVirtual", ctypes.c_uint64),
                ]
            stat = _MSE()
            stat.dwLength = ctypes.sizeof(_MSE)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                total_b = int(stat.ullTotalPhys)
                free_b = int(stat.ullAvailPhys)
                used_b = total_b - free_b
                used_pct = float(stat.dwMemoryLoad)
        except Exception:
            pass

    return {
        "total_bytes": total_b,
        "total_formatted": format_bytes(total_b),
        "used_bytes": used_b,
        "used_formatted": format_bytes(used_b),
        "free_bytes": free_b,
        "free_formatted": format_bytes(free_b),
        "used_percent": used_pct
    }

def _get_llm_ram_info(candidate_urls: Optional[List[str]] = None, target_model: str = "llama3.2:3b") -> Dict[str, Any]:
    """Queries Ollama for active in-memory models and active VRAM/RAM consumption."""
    global _STORAGE_INFO_CACHE
    import time
    now = time.time()
    cache_entry = _STORAGE_INFO_CACHE.get("llm_ram", {})
    if cache_entry.get("data") is not None and (now - cache_entry.get("timestamp", 0) < 8.0):
        return cache_entry["data"]

    if candidate_urls is None:
        try:
            from config.config import get_ollama_candidate_urls
            candidate_urls = get_ollama_candidate_urls()
        except Exception:
            candidate_urls = ["http://127.0.0.1:11434"]

    online = False
    endpoint_used: Optional[str] = None
    loaded_models: List[Dict[str, Any]] = []
    total_llm_ram_bytes = 0

    import httpx
    for url in candidate_urls:
        try:
            with httpx.Client(timeout=httpx.Timeout(1.0, connect=0.4)) as client:
                resp = client.get(f"{url.rstrip('/')}/api/ps")
                if resp.status_code == 200:
                    online = True
                    endpoint_used = url
                    payload = resp.json()
                    for m in payload.get("models", []):
                        m_size = int(m.get("size", 0))
                        m_vram = int(m.get("size_vram", 0))
                        total_llm_ram_bytes += m_size
                        details = m.get("details", {})
                        loaded_models.append({
                            "name": m.get("name", "unknown"),
                            "model": m.get("model", "unknown"),
                            "size_bytes": m_size,
                            "formatted": format_bytes(m_size),
                            "size_vram_bytes": m_vram,
                            "size_vram_formatted": format_bytes(m_vram),
                            "expires_at": m.get("expires_at"),
                            "parameter_size": details.get("parameter_size", ""),
                            "quantization": details.get("quantization_level", "")
                        })
                    break
                elif resp.status_code in [404, 400]:
                    online = True
                    endpoint_used = url
                    break
        except Exception:
            continue

    if online:
        if loaded_models:
            status_desc = f"Active in Memory ({format_bytes(total_llm_ram_bytes)})"
        else:
            status_desc = "Standby (Unloaded from RAM)"
    else:
        status_desc = "Offline / Standby"

    result = {
        "online": online,
        "endpoint": endpoint_used,
        "active_model": target_model,
        "loaded_models": loaded_models,
        "loaded_count": len(loaded_models),
        "total_ram_bytes": total_llm_ram_bytes,
        "formatted": format_bytes(total_llm_ram_bytes),
        "status": status_desc
    }
    _STORAGE_INFO_CACHE["llm_ram"] = {"timestamp": now, "data": result}
    return result

def get_ram_breakdown(candidate_urls: Optional[List[str]] = None, target_model: str = "llama3.2:3b") -> Dict[str, Any]:
    """Computes a complete real-time breakdown of RAM consumption across PETTR, Ollama, and host server."""
    process_ram = _get_process_ram_info()
    host_ram = _get_host_ram_info()
    llm_ram = _get_llm_ram_info(candidate_urls=candidate_urls, target_model=target_model)
    combined_bytes = process_ram["rss_bytes"] + llm_ram["total_ram_bytes"]

    return {
        "pettr_process": process_ram,
        "llm_process": llm_ram,
        "host_ram": host_ram,
        "combined_pettr_ram": {
            "total_bytes": combined_bytes,
            "formatted": format_bytes(combined_bytes),
            "description": "PETTR Python resident memory + active local LLM weights in RAM"
        }
    }

def get_storage_breakdown(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Computes a real-time storage breakdown of PETTR and its data on the host server.
    Measures database size, media folder, backup archives, codebase, Python runtime venv,
    local LLM models, and host disk space.
    """
    conn = get_connection(db_path)
    actual_db_path = resolve_db_path(db_path)

    # 1. Database files
    db_file = Path(actual_db_path).resolve()
    db_size = db_file.stat().st_size if db_file.exists() else 0
    wal_file = Path(str(db_file) + "-wal")
    wal_size = wal_file.stat().st_size if wal_file.exists() else 0
    shm_file = Path(str(db_file) + "-shm")
    shm_size = shm_file.stat().st_size if shm_file.exists() else 0
    total_db_bytes = db_size + wal_size + shm_size

    # Table counts
    sync_daily_metrics(conn=conn)
    task_total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    task_completed = conn.execute("SELECT COUNT(*) FROM tasks WHERE status = 'completed'").fetchone()[0]
    task_pending = conn.execute("SELECT COUNT(*) FROM tasks WHERE status != 'completed' AND status != 'cancelled'").fetchone()[0]
    day_seals_count = conn.execute("SELECT COUNT(*) FROM day_seals").fetchone()[0]
    day_seals_manual = conn.execute("SELECT COUNT(*) FROM day_seals WHERE is_sealed = 1").fetchone()[0]
    projects_total = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
    projects_completed = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'completed'").fetchone()[0]
    events_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    reminders_count = conn.execute("SELECT COUNT(*) FROM reminders").fetchone()[0]
    notes_count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
    audit_count = conn.execute("SELECT COUNT(*) FROM history").fetchone()[0]

    # 2. Media / Uploads directory
    base_dir = Path(__file__).resolve().parent.parent
    media_dir = Path(os.environ.get("PETTR_DATA_DIR", base_dir / "data")) / "media"
    media_bytes, media_count = _get_dir_size_and_count(media_dir)

    # 3. Backups directory
    try:
        from config.config import get_or_create_config
        config = get_or_create_config()
        backup_dir = Path(config.get("backup_dir", "./backups"))
    except Exception:
        backup_dir = Path("./backups")
    if not backup_dir.is_absolute():
        backup_dir = base_dir / backup_dir
    backups_bytes, backups_count = _get_dir_size_and_count(backup_dir)

    # 4. App codebase & static assets (frontend and backend)
    frontend_dir = base_dir / "frontend"
    backend_dir = base_dir / "backend"
    fe_bytes, fe_count = _get_dir_size_and_count(frontend_dir)
    be_bytes, be_count = _get_dir_size_and_count(backend_dir)
    app_code_bytes = fe_bytes + be_bytes
    app_code_count = fe_count + be_count

    # 5. Python Runtime environment (virtualenv)
    runtime_info = _get_runtime_env_info(base_dir)
    venv_bytes = runtime_info["size_bytes"]

    # 6. Local LLM models footprint
    llm_info = _get_llm_storage_info()
    llm_bytes = llm_info["total_bytes"]

    # 7. Total PETTR footprint
    total_pettr_bytes = total_db_bytes + media_bytes + backups_bytes + app_code_bytes + venv_bytes + llm_bytes

    # 8. Host server disk usage
    try:
        drive_path = str(db_file.parent if db_file.parent.exists() else base_dir)
        disk_total, disk_used, disk_free = shutil.disk_usage(drive_path)
        disk_pct = round((disk_used / disk_total) * 100, 1) if disk_total > 0 else 0
    except Exception:
        disk_total, disk_used, disk_free, disk_pct = 0, 0, 0, 0

    return {
        "database": {
            "path": str(db_file),
            "db_size_bytes": db_size,
            "wal_size_bytes": wal_size,
            "shm_size_bytes": shm_size,
            "total_bytes": total_db_bytes,
            "formatted": format_bytes(total_db_bytes),
            "counts": {
                "tasks_total": task_total,
                "tasks_completed_30d": task_completed,
                "tasks_pending": task_pending,
                "day_seals_metrics": day_seals_count,
                "day_seals_manual": day_seals_manual,
                "projects_total": projects_total,
                "projects_completed": projects_completed,
                "events": events_count,
                "reminders": reminders_count,
                "notes": notes_count,
                "audit_entries": audit_count
            }
        },
        "media": {
            "path": str(media_dir),
            "count": media_count,
            "size_bytes": media_bytes,
            "formatted": format_bytes(media_bytes)
        },
        "backups": {
            "path": str(backup_dir),
            "count": backups_count,
            "size_bytes": backups_bytes,
            "formatted": format_bytes(backups_bytes)
        },
        "app_code": {
            "count": app_code_count,
            "size_bytes": app_code_bytes,
            "formatted": format_bytes(app_code_bytes)
        },
        "runtime_env": runtime_info,
        "llm": llm_info,
        "total_app_storage": {
            "size_bytes": total_pettr_bytes,
            "formatted": format_bytes(total_pettr_bytes),
            "breakdown": {
                "database_bytes": total_db_bytes,
                "media_bytes": media_bytes,
                "backups_bytes": backups_bytes,
                "app_code_bytes": app_code_bytes,
                "runtime_env_bytes": venv_bytes,
                "llm_bytes": llm_bytes
            }
        },
        "disk": {
            "total_bytes": disk_total,
            "total_formatted": format_bytes(disk_total),
            "used_bytes": disk_used,
            "used_formatted": format_bytes(disk_used),
            "free_bytes": disk_free,
            "free_formatted": format_bytes(disk_free),
            "used_percent": disk_pct
        },
        "ram": get_ram_breakdown(),
        "retention_policy": {
            "completed_tasks_days": 30,
            "projects": "Indefinite",
            "historical_metrics": "Stored forever"
        },
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

# --- Briefing & Exploded View Computations ---

# Witty remarks for daily briefing
WITTY_QUIPS_HEAVY = [
    "Drink your coffee black and pray the compiler shows mercy.",
    "Remember: sleep is just a free trial of death, so drink more caffeine.",
    "Your future self is already judging how you handle this queue.",
    "Houston, we don't have a problem, just an ambitious to-do list.",
    "Brace for impact—entropy is undefeated, but so is your resolve."
]
WITTY_QUIPS_LIGHT = [
    "Nothing added yet."
]
WITTY_QUIPS_BALANCED = [
    "Steady as she goes. Rome wasn't built in a day, but CAD files were.",
    "Smooth seas never made a skilled sailor—good thing this sea is just lukewarm water.",
    "Keep your eyes on the prize, or at least on the clock.",
    "One task at a time, unless you've figured out multithreading for humans."
]

def generate_tomorrow_outlook(target_date: datetime.date,
                              today_tasks: Optional[Dict[str, Any]] = None,
                              today_events: Optional[List[Any]] = None,
                              today_reminders: Optional[List[Any]] = None,
                              conn: Optional[sqlite3.Connection] = None,
                              db_path: Optional[Path] = None) -> Dict[str, Any]:
    if conn is None:
        conn = get_connection(db_path)
    if today_tasks is None:
        today_tasks = get_tasks_for_day(target_date, db_path)
    if today_events is None:
        today_events = get_events_for_day(target_date, db_path)
    if today_reminders is None:
        today_reminders = get_reminders_for_day(target_date, db_path)

    tomorrow_date = target_date + datetime.timedelta(days=1)
    tomorrow_str = tomorrow_date.strftime("%Y-%m-%d")

    tomorrow_task_rows = conn.execute("""
        SELECT t.*, p.name as project_name FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        WHERE t.status = 'pending' AND date(t.due_date) = date(?)
    """, (tomorrow_str,)).fetchall()

    tomorrow_focus = [dict(t) for t in tomorrow_task_rows if t["tier"] != "trivial"]
    tomorrow_trivial = [dict(t) for t in tomorrow_task_rows if t["tier"] == "trivial"]
    tomorrow_events = get_events_for_day(tomorrow_date, db_path)

    tomorrow_project_names = sorted(list(set(t["project_name"] for t in tomorrow_task_rows if t["project_name"])))

    tomorrow_reminders = conn.execute("""
        SELECT * FROM reminders
        WHERE (reminder_date = ? OR reminder_date LIKE ? || '%') AND is_done = 0
    """, (tomorrow_str, tomorrow_str)).fetchall()

    # Compare workloads
    today_active_tasks = conn.execute("""
        SELECT id FROM tasks
        WHERE ((status = 'pending' AND (due_date IS NULL OR date(due_date) <= date(?)))
            OR (status = 'completed' AND date(completed_at) = date(?)))
          AND status != 'cancelled'
    """, (target_date.strftime("%Y-%m-%d"), target_date.strftime("%Y-%m-%d"))).fetchall()

    items_today_count = len(today_active_tasks) + len(today_events) + len(today_reminders)
    items_tomorrow_count = len(tomorrow_task_rows) + len(tomorrow_events) + len(tomorrow_reminders)

    if items_tomorrow_count == 0:
        comp_phrase = "Nothing added yet."
        comparison = "empty"
        quips = WITTY_QUIPS_LIGHT
    elif items_tomorrow_count > items_today_count:
        diff = items_tomorrow_count - items_today_count
        comp_phrase = f"Heavier workload tomorrow ({items_tomorrow_count} vs {items_today_count} today, +{diff} more items)—brace your focus early."
        comparison = "heavier"
        quips = WITTY_QUIPS_HEAVY
    elif items_tomorrow_count < items_today_count:
        diff = items_today_count - items_tomorrow_count
        comp_phrase = f"Lighter horizon tomorrow ({items_tomorrow_count} vs {items_today_count} today, -{diff} fewer items)—a welcome window to breathe."
        comparison = "lighter"
        quips = WITTY_QUIPS_LIGHT
    else:
        comp_phrase = f"Slow day tomorrow ({items_tomorrow_count} items, steady pace with today)."
        comparison = "equal"
        quips = WITTY_QUIPS_BALANCED

    witty_quip = quips[tomorrow_date.day % len(quips)]

    # Item breakdown
    parts = []
    if tomorrow_task_rows:
        t_parts = []
        if tomorrow_focus:
            t_parts.append(f"{len(tomorrow_focus)} deep focus")
        if tomorrow_trivial:
            t_parts.append(f"{len(tomorrow_trivial)} trivial errand{'s' if len(tomorrow_trivial) != 1 else ''}")
        t_detail = f" ({', '.join(t_parts)})" if t_parts else ""
        parts.append(f"{len(tomorrow_task_rows)} task{'s' if len(tomorrow_task_rows) != 1 else ''}{t_detail}")

    if tomorrow_project_names:
        p_names = ", ".join(tomorrow_project_names[:2]) + ("…" if len(tomorrow_project_names) > 2 else "")
        parts.append(f"across {len(tomorrow_project_names)} project{'s' if len(tomorrow_project_names) != 1 else ''} ({p_names})")

    if tomorrow_events:
        parts.append(f"{len(tomorrow_events)} scheduled appointment{'s' if len(tomorrow_events) != 1 else ''}")

    if tomorrow_reminders:
        parts.append(f"{len(tomorrow_reminders)} reminder{'s' if len(tomorrow_reminders) != 1 else ''}")

    if parts:
        summary_text = "Tomorrow: " + "; ".join(parts) + "."
    else:
        summary_text = "Tomorrow: No scheduled items or deadlines."

    full_blurb = f"{summary_text} {comp_phrase} \"{witty_quip}\""

    return {
        "focus_count": len(tomorrow_focus),
        "trivial_count": len(tomorrow_trivial),
        "tasks_count": len(tomorrow_task_rows),
        "projects_count": len(tomorrow_project_names),
        "projects": tomorrow_project_names,
        "events_count": len(tomorrow_events),
        "reminders_count": len(tomorrow_reminders),
        "total_items": items_tomorrow_count,
        "comparison": comparison,
        "summary": summary_text,
        "comparison_phrase": comp_phrase,
        "witty_quip": witty_quip,
        "full_blurb": full_blurb
    }

def get_daily_briefing(target_date: Optional[datetime.date] = None, db_path: Optional[Path] = None, today_date: Optional[datetime.date] = None) -> Dict[str, Any]:
    """Generates the briefing at the top of the main tab UI."""
    if target_date is None:
        target_date = today_date or datetime.date.today()

    today_tasks = get_tasks_for_day(target_date, db_path, today_date=today_date)
    today_events = get_events_for_day(target_date, db_path)
    today_reminders = get_reminders_for_day(target_date, db_path)
    active_projects = get_all_projects(db_path)
    unorganized = get_unorganized_items(db_path)

    conn = get_connection(db_path)
    outlook = generate_tomorrow_outlook(target_date, today_tasks, today_events, today_reminders, conn, db_path)
    date_iso = target_date.strftime("%Y-%m-%d")
    completed_today_row = conn.execute(
        """SELECT COUNT(*) AS cnt FROM tasks
           WHERE status = 'completed'
             AND (date(due_date) = ? OR date(completed_at) = ?)""",
        (date_iso, date_iso),
    ).fetchone()
    completed_today_count = int(completed_today_row["cnt"]) if completed_today_row else 0

    return {
        "date": target_date.strftime("%A, %B %d, %Y"),
        "focus_count": len(today_tasks["focus"]),
        "trivial_count": len(today_tasks["trivial"]),
        "events_count": len(today_events),
        "reminders_count": len(today_reminders),
        "active_projects_count": len(active_projects),
        "unorganized_count": len(unorganized),
        "active_projects": [p["name"] for p in active_projects],
        "events_today": today_events,
        "tomorrow_outlook": outlook,
        "tomorrow_blurb": outlook["full_blurb"],
        "focus_tasks": today_tasks["focus"],
        "trivial_tasks": today_tasks["trivial"],
        "projects": today_tasks.get("projects", []),
        "completed_today_count": completed_today_count,
        "is_sealed": is_day_sealed(date_iso, db_path),
        "date_iso": date_iso
    }

def get_exploded_view(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Generates the Exploded View data: everything going on across all projects, tasks, events."""
    conn = get_connection(db_path)
    projects = get_all_projects(db_path)
    
    # Group tasks by project
    projects_with_tasks = []
    for p in projects:
        task_rows = conn.execute("""
            SELECT * FROM tasks WHERE project_id = ? AND status != 'cancelled'
            ORDER BY status ASC, priority_order ASC
        """, (p["id"],)).fetchall()
        tasks = []
        for t in task_rows:
            td = dict(t)
            td["urgency"] = compute_urgency(td["due_date"], is_completed=bool(td.get("completed") or td.get("status") == "completed"))
            tasks.append(td)
        p_copy = dict(p)
        p_copy["tasks"] = tasks
        projects_with_tasks.append(p_copy)

    # Standalone tasks (no project)
    unassigned_rows = conn.execute("""
        SELECT * FROM tasks WHERE project_id IS NULL AND status != 'cancelled'
        ORDER BY status ASC, priority_order ASC
    """).fetchall()
    unassigned_tasks = []
    for t in unassigned_rows:
        td = dict(t)
        td["urgency"] = compute_urgency(td["due_date"], is_completed=bool(td.get("completed") or td.get("status") == "completed"))
        unassigned_tasks.append(td)

    # All upcoming events
    events = conn.execute("SELECT e.*, p.name as project_name FROM events e LEFT JOIN projects p ON e.project_id = p.id WHERE e.status IN ('scheduled', 'pending') ORDER BY e.start_time ASC").fetchall()
    
    # All active reminders
    reminders = conn.execute("SELECT r.*, t.title as task_title FROM reminders r LEFT JOIN tasks t ON r.task_id = t.id WHERE r.is_done = 0 ORDER BY r.created_at ASC").fetchall()

    school_count = sum(1 for p in projects_with_tasks if (p.get("category") or "External").lower() == "school")
    external_count = sum(1 for p in projects_with_tasks if (p.get("category") or "External").lower() != "school")
    stats = {
        "total_projects": len(projects_with_tasks),
        "school_count": school_count,
        "external_count": external_count
    }

    return {
        "projects": projects_with_tasks,
        "standalone_tasks": unassigned_tasks,
        "events": [dict(e) for e in events],
        "reminders": [dict(r) for r in reminders],
        "stats": stats
    }

# --- Entity Detail & Re-sorting / Conversion Operations ---

def get_entity_detail(entity_type: str, entity_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    clean_type = entity_type.lower()
    
    if clean_type == "task":
        return get_task_by_id(entity_id, db_path)
    elif clean_type == "event":
        row = conn.execute("""
            SELECT e.*, p.name as project_name, p.color as project_color
            FROM events e
            LEFT JOIN projects p ON e.project_id = p.id
            WHERE e.id = ?
        """, (entity_id,)).fetchone()
        return dict(row) if row else None
    elif clean_type == "reminder":
        row = conn.execute("""
            SELECT r.*, t.title as task_title
            FROM reminders r
            LEFT JOIN tasks t ON r.task_id = t.id
            WHERE r.id = ?
        """, (entity_id,)).fetchone()
        return dict(row) if row else None
    elif clean_type == "project":
        row = conn.execute("""
            SELECT p.*, c.course_code AS course_code, c.course_name AS course_name, c.color AS course_color
            FROM projects p
            LEFT JOIN edimension_courses c ON p.course_id = c.id
            WHERE p.id = ?
        """, (entity_id,)).fetchone()
        return dict(row) if row else None
    elif clean_type in ("unorganized", "unorganised"):
        row = conn.execute("SELECT * FROM unorganized_queue WHERE id = ?", (entity_id,)).fetchone()
        return dict(row) if row else None
    return None

def reclassify_entity(from_type: str,
                      from_id: int,
                      to_type: str,
                      title: str,
                      description: str = "",
                      project_name: Optional[str] = None,
                      tier: str = "focus",
                      due_date: Optional[str] = None,
                      end_time: Optional[str] = None,
                      status: str = "pending",
                      recurrence: Optional[str] = None,
                      color: Optional[str] = None,
                      category: Optional[str] = None,
                      is_time_sensitive: Optional[bool] = None,
                      completed_at_str: Optional[str] = None,
                      course_id: Optional[int] = None,
                      clear_course: bool = False,
                      db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Edits an entity or converts it between Task, Event, Reminder, Project, and Unorganised Queue.
    Allows complete manual re-sorting if the automatic engine got it wrong.
    Supports setting and changing recurrence rules, project colour tags, and School/External categories.
    """
    conn = get_connection(db_path)
    clean_from = "unorganized" if from_type.strip().lower() in ("unorganized", "unorganised") else from_type.strip().lower()
    clean_to = "unorganized" if to_type.strip().lower() in ("unorganized", "unorganised") else to_type.strip().lower()

    project_id = None
    if project_name:
        proj = get_or_create_project(project_name, category=category or "External", db_path=db_path)
        project_id = proj["id"]

    # Case 1: In-place update within the same entity type
    if clean_from == clean_to:
        with conn:
            if clean_to == "task":
                old_task = conn.execute("SELECT due_date FROM tasks WHERE id = ?", (from_id,)).fetchone()
                old_day = (old_task["due_date"].split("T")[0].split(" ")[0]) if (old_task and old_task["due_date"]) else None
                new_day = (due_date.split("T")[0].split(" ")[0]) if due_date else None
                if old_day and new_day and old_day != new_day:
                    remove_from_daily_order_for_date(from_id, "task", old_day, conn=conn)
                    if new_day > old_day:
                        remove_from_daily_order_before_date(from_id, "task", new_day, conn=conn)

                task_status = "completed" if status == "completed" else ("cancelled" if status == "cancelled" else "pending")
                ts_clause = ""
                ts_params = []
                if is_time_sensitive is not None:
                    ts_clause = ", is_time_sensitive = ?"
                    ts_params.append(1 if is_time_sensitive else 0)
                if task_status == "completed":
                    now_comp = completed_at_str or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    comp_clause = ", completed_at = COALESCE(completed_at, ?)"
                    comp_params = [now_comp]
                else:
                    comp_clause = ", completed_at = NULL"
                    comp_params = []
                course_clause = ""
                course_params: List[Any] = []
                if clear_course:
                    course_clause = ", course_id = NULL"
                elif course_id is not None:
                    course_clause = ", course_id = ?"
                    course_params.append(int(course_id))
                conn.execute(f"""
                    UPDATE tasks SET title = ?, description = ?, project_id = ?, tier = ?, due_date = ?, status = ?, recurrence = ?{ts_clause}{comp_clause}{course_clause}
                    WHERE id = ?
                """, [title, description, project_id, tier, due_date, task_status, recurrence] + ts_params + comp_params + course_params + [from_id])
                new_mil = format_military_time(due_date) if due_date else ""
                sync_daily_order_item(
                    from_id,
                    "task",
                    title=title,
                    tier=tier,
                    time_val=f"@ {new_mil}" if new_mil else "",
                    completed=(task_status == "completed"),
                    conn=conn,
                )
            elif clean_to == "event":
                event_status = "completed" if status == "completed" else ("cancelled" if status == "cancelled" else "scheduled")
                event_time = due_date or str(datetime.datetime.now())
                if event_time and len(event_time) == 16:
                    event_time += ":00"
                event_end = end_time
                if event_end and len(event_end) == 16:
                    event_end += ":00"

                old_ev = conn.execute("SELECT start_time FROM events WHERE id = ?", (from_id,)).fetchone()
                old_day = (old_ev["start_time"].split("T")[0].split(" ")[0]) if (old_ev and old_ev["start_time"]) else None
                new_day = (event_time.split("T")[0].split(" ")[0]) if event_time else None
                if old_day and new_day and old_day != new_day:
                    remove_from_daily_order_for_date(from_id, "event", old_day, conn=conn)

                conn.execute("""
                    UPDATE events SET title = ?, description = ?, project_id = ?, start_time = ?, end_time = ?, status = ?, recurrence = ?
                    WHERE id = ?
                """, (title, description, project_id, event_time, event_end, event_status, recurrence, from_id))
                start_mil = format_military_time(event_time)
                end_mil = format_military_time(event_end) if event_end else ""
                ev_time_str = f"{start_mil} - {end_mil}" if (start_mil and end_mil) else start_mil
                sync_daily_order_item(
                    from_id,
                    "event",
                    title=title,
                    time_val=ev_time_str,
                    completed=(event_status == "completed"),
                    conn=conn,
                )
            elif clean_to == "reminder":
                rem_date = due_date.split(" ")[0] if due_date else None
                conn.execute("""
                    UPDATE reminders SET title = ?, details = ?, reminder_date = ?, recurrence = ?
                    WHERE id = ?
                """, (title, description, rem_date, recurrence, from_id))
            elif clean_to == "project":
                valid_cat = "School" if category and category.lower() == "school" else ("External" if category else None)
                proj_course_clause = ""
                proj_course_params: List[Any] = []
                if clear_course:
                    proj_course_clause = ", course_id = NULL"
                elif course_id is not None:
                    proj_course_clause = ", course_id = ?"
                    proj_course_params.append(int(course_id))
                conn.execute(f"""
                    UPDATE projects 
                    SET name = ?, description = ?, color = COALESCE(?, color), category = COALESCE(?, category), due_date = ?{proj_course_clause}, updated_at = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, [title, description, color, valid_cat, due_date] + proj_course_params + [from_id])
            elif clean_to == "unorganized":
                raw_text = title
                if description and not description.startswith("[Unorganised Routing Note:"):
                    raw_text = f"{title}: {description}"
                conn.execute("""
                    UPDATE unorganized_queue
                    SET raw_input = ?, parsed_date = ?, suggested_project = ?, suggested_tier = ?
                    WHERE id = ?
                """, (raw_text, due_date, project_name, tier, from_id))

        if clean_to == "task":
            return {"status": "success", "entity_type": "task", "entity": get_task_by_id(from_id, db_path)}
        else:
            return {"status": "success", "entity_type": clean_to, "entity": get_entity_detail(clean_to, from_id, db_path)}

    # Case 2: Conversion across types
    with conn:
        # Delete old row from source table
        if clean_from == "task":
            conn.execute("DELETE FROM tasks WHERE id = ?", (from_id,))
            remove_from_daily_order(from_id, "task", db_path=db_path, conn=conn)
        elif clean_from == "event":
            conn.execute("DELETE FROM events WHERE id = ?", (from_id,))
            remove_from_daily_order(from_id, "event", db_path=db_path, conn=conn)
        elif clean_from == "reminder":
            conn.execute("DELETE FROM reminders WHERE id = ?", (from_id,))
        elif clean_from == "unorganized":
            conn.execute("UPDATE unorganized_queue SET status = 'processed' WHERE id = ?", (from_id,))

    # Now create new row into destination table cleanly
    new_entity = None
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    effective_due_date = due_date
    if clean_from == "unorganized":
        if not effective_due_date and not project_name:
            effective_due_date = f"{today_str} 23:59:00"
        elif effective_due_date:
            try:
                check_date = datetime.date.fromisoformat(effective_due_date.split("T")[0].split(" ")[0])
                if check_date < datetime.date.today():
                    effective_due_date = f"{today_str} 23:59:00"
            except (ValueError, TypeError):
                pass

    if clean_to == "task":
        task_status = "completed" if status == "completed" else ("cancelled" if status == "cancelled" else "pending")
        new_entity = create_task(
            title=title,
            description=description,
            project_name=project_name,
            tier=tier,
            due_date=effective_due_date,
            recurrence=recurrence,
            is_time_sensitive=is_time_sensitive,
            course_id=None if clear_course else course_id,
            db_path=db_path,
        )
        if task_status != "pending":
            update_task_status(new_entity["id"], task_status, db_path=db_path)
            new_entity["status"] = task_status
    elif clean_to == "event":
        event_status = "completed" if status == "completed" else ("cancelled" if status == "cancelled" else "scheduled")
        event_time = effective_due_date or str(datetime.datetime.now())
        if event_time and len(event_time) == 16:
            event_time += ":00"
        event_end = end_time
        if event_end and len(event_end) == 16:
            event_end += ":00"
        new_entity = create_event(title=title, description=description, project_name=project_name, start_time=event_time, end_time=event_end, recurrence=recurrence, db_path=db_path)
        if event_status != "scheduled":
            update_event_status(new_entity["id"], event_status, db_path=db_path)
            new_entity["status"] = event_status
    elif clean_to == "reminder":
        rem_date = effective_due_date.split(" ")[0] if effective_due_date else None
        new_entity = create_reminder(title=title, details=description, reminder_date=rem_date, db_path=db_path)
    elif clean_to == "project":
        valid_cat = "School" if category and category.lower() == "school" else "External"
        new_entity = create_project(
            name=title,
            description=description,
            color=color,
            category=valid_cat,
            due_date=effective_due_date,
            course_id=None if clear_course else course_id,
            db_path=db_path,
        )
    elif clean_to == "unorganized":
        raw_text = title
        if description:
            raw_text = f"{title}: {description}"
        new_entity = add_to_unorganized_queue(
            raw_input=raw_text,
            parsed_date=effective_due_date,
            suggested_type=clean_from if clean_from in ("task", "event", "reminder", "project") else "task",
            suggested_tier=tier or "focus",
            suggested_project=project_name,
            reasoning="Returned to unorganised queue from edit modal",
            confidence=1.0,
            db_path=db_path
        )

    return {"status": "success", "entity_type": clean_to, "entity": new_entity}

def remove_from_daily_order(entity_id: int, entity_type: str = "task", db_path: Optional[Path] = None, conn: Optional[sqlite3.Connection] = None) -> None:
    """Removes an entity from all daily_order priority sequences (e.g. when deleted or converted to reminder)."""
    target_conn = conn or get_connection(db_path)
    rows = target_conn.execute("SELECT date, order_data FROM daily_orders").fetchall()
    for r in rows:
        date_str = r["date"]
        try:
            items = json.loads(r["order_data"] or "[]")
            new_items = [it for it in items if not (it.get("id") == entity_id and (it.get("type") == entity_type or (not it.get("type") and entity_type == "task")))]
            if len(new_items) != len(items):
                target_conn.execute("UPDATE daily_orders SET order_data = ?, updated_at = CURRENT_TIMESTAMP WHERE date = ?", (json.dumps(new_items), date_str))
        except Exception:
            pass
    if conn is None:
        target_conn.commit()

def remove_from_daily_order_for_date(entity_id: int, entity_type: str = "task", date_str: str = "", db_path: Optional[Path] = None, conn: Optional[sqlite3.Connection] = None) -> None:
    """Removes an entity from a specific date's daily_order sequence (e.g. when moved to another day)."""
    if not date_str:
        return
    target_conn = conn or get_connection(db_path)
    row = target_conn.execute("SELECT order_data FROM daily_orders WHERE date = ?", (date_str,)).fetchone()
    if not row or not row["order_data"]:
        return
    try:
        items = json.loads(row["order_data"] or "[]")
        new_items = [it for it in items if not (str(it.get("id")) == str(entity_id) and (it.get("type") == entity_type or (not it.get("type") and entity_type == "task")))]
        if len(new_items) != len(items):
            target_conn.execute("UPDATE daily_orders SET order_data = ?, updated_at = CURRENT_TIMESTAMP WHERE date = ?", (json.dumps(new_items), date_str))
            if conn is None:
                target_conn.commit()
    except Exception:
        pass

def remove_from_daily_order_before_date(entity_id: int, entity_type: str = "task", cutoff_date_str: str = "", db_path: Optional[Path] = None, conn: Optional[sqlite3.Connection] = None) -> None:
    """Removes an entity from daily_order queues dated earlier than cutoff_date_str when moved forward."""
    if not cutoff_date_str:
        return
    target_conn = conn or get_connection(db_path)
    rows = target_conn.execute("SELECT date, order_data FROM daily_orders WHERE date < ?", (cutoff_date_str,)).fetchall()
    for r in rows:
        try:
            items = json.loads(r["order_data"] or "[]")
            new_items = [it for it in items if not (str(it.get("id")) == str(entity_id) and (it.get("type") == entity_type or (not it.get("type") and entity_type == "task")))]
            if len(new_items) != len(items):
                target_conn.execute("UPDATE daily_orders SET order_data = ?, updated_at = CURRENT_TIMESTAMP WHERE date = ?", (json.dumps(new_items), r["date"]))
        except Exception:
            pass
    if conn is None:
        target_conn.commit()

def sync_daily_order_item(entity_id: int,
                          entity_type: str = "task",
                          title: Optional[str] = None,
                          tier: Optional[str] = None,
                          time_val: Optional[str] = None,
                          completed: Optional[bool] = None,
                          db_path: Optional[Path] = None,
                          conn: Optional[sqlite3.Connection] = None) -> None:
    """Updates an existing item's metadata in-place across all daily_order queues without moving or removing it."""
    target_conn = conn or get_connection(db_path)
    rows = target_conn.execute("SELECT date, order_data FROM daily_orders").fetchall()
    for r in rows:
        try:
            items = json.loads(r["order_data"] or "[]")
            updated = False
            for it in items:
                if str(it.get("id")) == str(entity_id) and (it.get("type") == entity_type or (not it.get("type") and entity_type == "task")):
                    if title is not None and it.get("title") != title:
                        it["title"] = title
                        updated = True
                    if tier is not None and it.get("tier") != tier:
                        it["tier"] = tier
                        updated = True
                    if time_val is not None and it.get("time") != time_val:
                        it["time"] = time_val
                        updated = True
                    if completed is not None and bool(it.get("completed")) != bool(completed):
                        it["completed"] = bool(completed)
                        updated = True
            if updated:
                target_conn.execute("UPDATE daily_orders SET order_data = ?, updated_at = CURRENT_TIMESTAMP WHERE date = ?", (json.dumps(items), r["date"]))
        except Exception:
            pass
    if conn is None:
        target_conn.commit()

def get_daily_order(date_str: str, db_path: Optional[Path] = None, today_date: Optional[datetime.date] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    eff_today = today_date or datetime.date.today()
    today_iso = eff_today.isoformat()
    row = conn.execute("SELECT order_data FROM daily_orders WHERE date = ?", (date_str,)).fetchone()
    
    raw_items = []
    if row and row["order_data"]:
        try:
            raw_items = json.loads(row["order_data"])
        except Exception:
            raw_items = []

    # Rollover logic: If viewing today and today has no daily order saved yet in the database,
    # roll over unfinished pending tasks from yesterday's daily order!
    if row is None and date_str == today_iso:
        yesterday_str = (eff_today - datetime.timedelta(days=1)).isoformat()
        prev_row = conn.execute("SELECT order_data FROM daily_orders WHERE date = ?", (yesterday_str,)).fetchone()
        if prev_row and prev_row["order_data"]:
            try:
                prev_items = json.loads(prev_row["order_data"])
                for pit in prev_items:
                    if (pit.get("type") == "task" or not pit.get("type")) and pit.get("id"):
                        t_check = conn.execute("SELECT id, title, status, due_date FROM tasks WHERE id = ?", (pit["id"],)).fetchone()
                        if t_check and t_check["status"] == "pending":
                            pit_copy = dict(pit)
                            pit_copy["completed"] = False
                            pit_copy["is_overdue"] = True
                            pit_copy["is_rolled_over"] = True
                            raw_items.append(pit_copy)
            except Exception:
                pass

    is_past_order = (date_str < today_iso)
    is_today_order = (date_str == today_iso)

    if not raw_items and not is_today_order:
        return []

    valid_items = []
    has_changes = False
    present_task_ids = set()

    for it in raw_items:
        itype = it.get("type", "task")
        iid = it.get("id")
        if not iid:
            continue
        # Reminders never belong in daily priority tasking order
        if itype == "reminder":
            has_changes = True
            continue

        if itype == "task":
            t_row = conn.execute("""
                SELECT t.id, t.title, t.due_date, t.status, t.tier, t.completed_at, t.created_at,
                       p.name AS project_name, p.color AS project_color
                FROM tasks t
                LEFT JOIN projects p ON t.project_id = p.id
                WHERE t.id = ?
            """, (iid,)).fetchone()
            if t_row:
                due_d = t_row["due_date"]
                t_status = t_row["status"]
                t_tier = t_row["tier"]
                comp_at = t_row["completed_at"]
                created_at = t_row["created_at"]
                if is_past_order:
                    # Preserve every task locked into a past day's sequence without pruning!
                    due_day = str(due_d).split("T")[0].split(" ")[0] if due_d else None
                    comp_day = str(comp_at).split("T")[0].split(" ")[0] if comp_at else None
                    created_day = str(created_at).split("T")[0].split(" ")[0] if created_at else None
                    completed_on_day = bool(
                        t_status == "completed"
                        and (
                            comp_day == date_str
                            or (comp_day is None and due_day == date_str)
                            or (due_day == date_str and created_day is not None and created_day > date_str)
                        )
                    )
                    it["completed"] = completed_on_day
                    it["is_overdue"] = False
                    it["is_rolled_over"] = not completed_on_day
                    it["historical_status"] = "completed" if completed_on_day else "rolled_over"
                    if t_row["title"]:
                        it["title"] = t_row["title"]
                    if t_tier:
                        it["tier"] = t_tier
                    it["project_name"] = t_row["project_name"]
                    it["project_color"] = t_row["project_color"]
                    present_task_ids.add(str(iid))
                    valid_items.append(it)
                    continue

                if due_d:
                    task_day = str(due_d).split("T")[0].split(" ")[0]
                    # If the task has an explicit due date moved into the future beyond date_str, prune it
                    if task_day > date_str:
                        has_changes = True
                        continue
                    # If task due date is on a past day:
                    if task_day < date_str:
                        # On today, an uncompleted task is an overdue rollover task and MUST be preserved!
                        # Also preserve if it was completed today (on date_str) so it stays with strikethrough!
                        is_completed_today = False
                        if t_status == "completed" and comp_at:
                            comp_day = str(comp_at).split("T")[0].split(" ")[0]
                            if comp_day == date_str:
                                is_completed_today = True

                        is_overdue_rollover = (is_today_order and (t_status == "pending" or is_completed_today))
                        if not is_overdue_rollover:
                            has_changes = True
                            continue
                        it["is_overdue"] = True
                        it["is_rolled_over"] = True
                    # Dynamically sync updated military time
                    new_mil = format_military_time(due_d)
                    new_time_val = f"@ {new_mil}" if new_mil else ""
                    if it.get("time") != new_time_val:
                        it["time"] = new_time_val
                        has_changes = True
                else:
                    if it.get("time"):
                        it["time"] = ""
                        has_changes = True

                it_completed = (t_status == "completed")
                if it.get("completed") != it_completed:
                    it["completed"] = it_completed
                    has_changes = True

                if t_row["title"] and it.get("title") != t_row["title"]:
                    it["title"] = t_row["title"]
                    has_changes = True
                if t_tier and it.get("tier") != t_tier:
                    it["tier"] = t_tier
                    has_changes = True
                if t_row["project_name"] != it.get("project_name"):
                    it["project_name"] = t_row["project_name"]
                if t_row["project_color"] != it.get("project_color"):
                    it["project_color"] = t_row["project_color"]
            present_task_ids.add(str(iid))
            valid_items.append(it)
        elif itype == "event":
            e_row = conn.execute("""
                SELECT e.id, e.title, e.start_time, e.end_time,
                       p.name AS project_name, p.color AS project_color
                FROM events e
                LEFT JOIN projects p ON e.project_id = p.id
                WHERE e.id = ?
            """, (iid,)).fetchone()
            if e_row:
                ev_start = e_row["start_time"]
                ev_end = e_row["end_time"]
                if ev_start:
                    ev_day = str(ev_start).split("T")[0].split(" ")[0]
                    if ev_day != date_str:
                        has_changes = True
                        continue
                    new_mil = format_military_time(ev_start)
                    if ev_end:
                        new_end_mil = format_military_time(ev_end)
                        ev_time_str = f"{new_mil} - {new_end_mil}"
                    else:
                        ev_time_str = new_mil
                    if it.get("time") != ev_time_str:
                        it["time"] = ev_time_str
                        has_changes = True
                if e_row["title"] and it.get("title") != e_row["title"]:
                    it["title"] = e_row["title"]
                    has_changes = True
                if e_row["project_name"] != it.get("project_name"):
                    it["project_name"] = e_row["project_name"]
                if e_row["project_color"] != it.get("project_color"):
                    it["project_color"] = e_row["project_color"]
            valid_items.append(it)
        else:
            valid_items.append(it)

    # Auto-insert pending tasks with deadlines on the current day into today's Tasking Priority sequence
    if is_today_order:
        due_today_rows = conn.execute("""
            SELECT t.id, t.title, t.due_date, t.status, t.tier,
                   p.name AS project_name, p.color AS project_color
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'pending'
              AND t.due_date IS NOT NULL
              AND DATE(t.due_date) = DATE(?)
            ORDER BY t.priority_order ASC, t.due_date ASC, t.id ASC
        """, (date_str,)).fetchall()
        for dt_row in due_today_rows:
            if str(dt_row["id"]) not in present_task_ids:
                mil = format_military_time(dt_row["due_date"])
                valid_items.append({
                    "type": "task",
                    "id": int(dt_row["id"]),
                    "title": dt_row["title"],
                    "tier": dt_row["tier"] or "focus",
                    "time": f"@ {mil}" if mil else "",
                    "completed": False,
                    "is_overdue": False,
                    "is_rolled_over": False,
                    "project_name": dt_row["project_name"],
                    "project_color": dt_row["project_color"],
                })
                present_task_ids.add(str(dt_row["id"]))
                has_changes = True

    if (not is_past_order) and (has_changes or (not row and valid_items)):
        with conn:
            conn.execute("""
                INSERT INTO daily_orders (date, order_data, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(date) DO UPDATE SET order_data = excluded.order_data, updated_at = CURRENT_TIMESTAMP
            """, (date_str, json.dumps(valid_items)))

    return valid_items

def save_daily_order(date_str: str, order_data: List[Dict[str, Any]], db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    conn = get_connection(db_path)
    # Filter out any accidental reminders from daily tasking sequence
    filtered_data = [it for it in order_data if it.get("type") != "reminder"]
    data_json = json.dumps(filtered_data)
    with conn:
        conn.execute("""
            INSERT INTO daily_orders (date, order_data, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(date) DO UPDATE SET order_data = excluded.order_data, updated_at = CURRENT_TIMESTAMP
        """, (date_str, data_json))
    return filtered_data

def _ensure_snapshot_locks_table(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS snapshot_locks (
            date TEXT PRIMARY KEY,
            is_locked INTEGER DEFAULT 0,
            llm_remark TEXT,
            remark_source TEXT DEFAULT 'curated',
            locked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

def get_snapshot_lock(date_str: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Returns lock-in status and cached remark for a date."""
    conn = get_connection(db_path)
    _ensure_snapshot_locks_table(conn)
    row = conn.execute(
        "SELECT date, is_locked, llm_remark, remark_source, locked_at FROM snapshot_locks WHERE date = ?",
        (date_str,),
    ).fetchone()
    if not row:
        return {"date": date_str, "is_locked": False, "llm_remark": None, "remark_source": "curated", "locked_at": None}
    return {
        "date": row["date"],
        "is_locked": bool(row["is_locked"]),
        "llm_remark": row["llm_remark"],
        "remark_source": row["remark_source"] or "curated",
        "locked_at": row["locked_at"],
    }

def set_snapshot_lock(date_str: str,
                      is_locked: bool,
                      llm_remark: Optional[str] = None,
                      remark_source: str = "curated",
                      db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Persists Snapshot Lock-In state for date_str across devices."""
    conn = get_connection(db_path)
    _ensure_snapshot_locks_table(conn)
    with conn:
        if is_locked:
            conn.execute("""
                INSERT INTO snapshot_locks (date, is_locked, llm_remark, remark_source, locked_at, updated_at)
                VALUES (?, 1, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                ON CONFLICT(date) DO UPDATE SET
                    is_locked = 1,
                    llm_remark = COALESCE(excluded.llm_remark, snapshot_locks.llm_remark),
                    remark_source = CASE WHEN excluded.llm_remark IS NOT NULL THEN excluded.remark_source ELSE snapshot_locks.remark_source END,
                    locked_at = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
            """, (date_str, llm_remark, remark_source))
        else:
            conn.execute("""
                INSERT INTO snapshot_locks (date, is_locked, updated_at)
                VALUES (?, 0, CURRENT_TIMESTAMP)
                ON CONFLICT(date) DO UPDATE SET is_locked = 0, updated_at = CURRENT_TIMESTAMP
            """, (date_str,))
    return get_snapshot_lock(date_str, db_path=db_path)

def _clean_snapshot_title(raw_title: Optional[str]) -> str:
    return re.sub(r"^\s*\[.*?\]\s*", "", str(raw_title or "")).strip() or "Untitled item"

def _join_natural_phrases(parts: List[str]) -> str:
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    return ", ".join(parts[:-1]) + f", and {parts[-1]}"

def _summarize_snapshot_task_row(row: Dict[str, Any], target_date: datetime.date) -> Dict[str, Any]:
    is_done = row.get("status") == "completed"
    due_raw = row.get("due_date") or row.get("due_date_raw")
    mil = format_military_time(due_raw)
    due_day = str(due_raw).split("T")[0].split(" ")[0] if due_raw else ""
    is_overdue = bool(not is_done and (row.get("is_overdue") or row.get("is_rolled_over") or (due_day and due_day < target_date.isoformat())))
    time_label = ""
    if is_overdue and due_day:
        try:
            task_d = datetime.date.fromisoformat(due_day)
            diff = (target_date - task_d).days
            rel = "Yesterday" if diff == 1 else task_d.strftime("%d %b")
            time_label = f"{rel} @ {mil}" if mil else f"Due {rel}"
        except Exception:
            time_label = f"Due {due_day}"
    elif mil:
        time_label = f"@ {mil}"
    elif is_overdue:
        time_label = "Overdue"

    return {
        "id": row.get("id"),
        "title": _clean_snapshot_title(row.get("title")),
        "tier": row.get("tier") or "focus",
        "completed": is_done,
        "is_overdue": is_overdue,
        "is_time_sensitive": bool(row.get("is_time_sensitive")),
        "project_name": row.get("project_name"),
        "time_label": time_label,
        "recurrence": row.get("recurrence"),
    }

def build_procedural_snapshot_briefing(target_date: Optional[datetime.date] = None,
                                       today_date: Optional[datetime.date] = None,
                                       db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Procedurally builds a structured, zero-hallucination natural-language Snapshot briefing
    summarising exact upcoming task/event/project/reminder counts and Tasking Priority order.
    """
    eff_today = today_date or datetime.date.today()
    if target_date is None:
        target_date = eff_today
    date_str = target_date.strftime("%Y-%m-%d")

    tasks_data = get_tasks_for_day(target_date, db_path=db_path, today_date=eff_today)
    events_raw = get_events_for_day(target_date, db_path=db_path)
    reminders_raw = get_reminders_for_day(target_date, db_path=db_path)
    daily_order = get_daily_order(date_str, db_path=db_path, today_date=eff_today)

    focus_items = [_summarize_snapshot_task_row(t, target_date) for t in (tasks_data.get("focus") or [])]
    trivial_items = [_summarize_snapshot_task_row(t, target_date) for t in (tasks_data.get("trivial") or [])]

    events_items = []
    for ev in events_raw:
        s_mil = format_military_time(ev.get("start_time")) or "Today"
        e_mil = format_military_time(ev.get("end_time")) if ev.get("end_time") else ""
        time_span = f"{s_mil}–{e_mil}" if (s_mil != "Today" and e_mil) else s_mil
        events_items.append({
            "id": ev.get("id"),
            "title": _clean_snapshot_title(ev.get("title")),
            "completed": ev.get("status") == "completed",
            "time_label": time_span,
            "project_name": ev.get("project_name"),
        })

    projects_items = []
    for pr in (tasks_data.get("projects") or []):
        pr_tasks = pr.get("tasks") or []
        done_cnt = sum(1 for pt in pr_tasks if pt.get("status") == "completed")
        total_cnt = len(pr_tasks)
        projects_items.append({
            "id": pr.get("id"),
            "name": pr.get("name") or "Untitled Project",
            "pending_count": total_cnt - done_cnt,
            "completed_count": done_cnt,
            "total_count": total_cnt,
            "color": pr.get("color"),
        })

    reminders_items = [
        {
            "id": r.get("id"),
            "title": _clean_snapshot_title(r.get("title")),
            "details": (r.get("details") or "").strip(),
            "dismissed": bool(r.get("is_dismissed")),
            "time_label": format_military_time(r.get("reminder_date")),
        }
        for r in reminders_raw
    ]

    queued_items = []
    queued_id_types = set()
    for it in daily_order:
        itype = it.get("type") or "task"
        iid = it.get("id")
        queued_id_types.add((itype, str(iid)))
        queued_items.append({
            "id": iid,
            "type": itype,
            "title": _clean_snapshot_title(it.get("title")),
            "tier": it.get("tier") or ("event" if itype == "event" else "focus"),
            "time": it.get("time") or "",
            "completed": bool(it.get("completed")),
            "is_overdue": bool(it.get("is_overdue")) if target_date >= eff_today else False,
            "is_rolled_over": bool(it.get("is_rolled_over")),
            "historical_status": it.get("historical_status"),
            "project_name": it.get("project_name"),
            "project_color": it.get("project_color"),
        })

    # Attach queued marker onto lists cleanly
    for f_it in focus_items:
        f_it["in_sequence"] = ("task", str(f_it["id"])) in queued_id_types
    for t_it in trivial_items:
        t_it["in_sequence"] = ("task", str(t_it["id"])) in queued_id_types
    for e_it in events_items:
        e_it["in_sequence"] = ("event", str(e_it["id"])) in queued_id_types

    focus_pending = [x for x in focus_items if not x["completed"]]
    trivial_pending = [x for x in trivial_items if not x["completed"]]
    events_pending = [x for x in events_items if not x["completed"]]
    reminders_active = [x for x in reminders_items if not x["dismissed"]]
    queued_pending = [x for x in queued_items if not x["completed"]]

    focus_overdue = sum(1 for x in focus_pending if x["is_overdue"])
    trivial_overdue = sum(1 for x in trivial_pending if x["is_overdue"])
    time_sensitive_count = sum(1 for x in (focus_pending + trivial_pending) if x["is_time_sensitive"])

    counts = {
        "focus_total": len(focus_items),
        "focus_pending": len(focus_pending),
        "focus_completed": len(focus_items) - len(focus_pending),
        "focus_overdue": focus_overdue,
        "trivial_total": len(trivial_items),
        "trivial_pending": len(trivial_pending),
        "trivial_completed": len(trivial_items) - len(trivial_pending),
        "trivial_overdue": trivial_overdue,
        "events_total": len(events_items),
        "events_pending": len(events_pending),
        "projects_total": len(projects_items),
        "projects_pending": sum(1 for p in projects_items if p["pending_count"] > 0),
        "reminders_total": len(reminders_items),
        "reminders_active": len(reminders_active),
        "queued_total": len(queued_items),
        "queued_pending": len(queued_pending),
        "overdue_total": focus_overdue + trivial_overdue,
        "time_sensitive_count": time_sensitive_count,
        "total_items": len(focus_items) + len(trivial_items) + len(events_items),
        "total_pending": len(focus_pending) + len(trivial_pending) + len(events_pending),
        "total_completed": (len(focus_items) - len(focus_pending)) + (len(trivial_items) - len(trivial_pending)) + (len(events_items) - len(events_pending)),
    }

    # Natural language summary paragraph (100% factual, grammatically clean across past, present & future)
    delta_days = (target_date - eff_today).days
    is_past_day = delta_days < 0
    is_future_day = delta_days > 0
    if delta_days == 0:
        day_intro = f"Today ({target_date.strftime('%A, %d %b')})"
    elif delta_days == 1:
        day_intro = f"Tomorrow ({target_date.strftime('%A, %d %b')})"
    elif delta_days == -1:
        day_intro = f"Yesterday ({target_date.strftime('%A, %d %b')})"
    else:
        day_intro = f"On {target_date.strftime('%A, %d %b %Y')}" if is_past_day else f"For {target_date.strftime('%A, %d %b %Y')}"

    task_items_all = focus_items + trivial_items
    task_total_cnt = len(task_items_all)
    task_done_cnt = sum(1 for x in task_items_all if x["completed"])
    task_rolled_cnt = sum(1 for x in task_items_all if (not x["completed"] and (x.get("is_rolled_over") or is_past_day)))
    ev_total_cnt = len(events_items)
    q_total_cnt = len(queued_items)
    q_task_items = [x for x in queued_items if x.get("type") != "event"]
    q_done_cnt = sum(1 for x in queued_items if x["completed"])
    q_rolled_cnt = sum(1 for x in q_task_items if not x["completed"])

    sentences = []
    if is_past_day:
        # Archived historical briefing: strictly past tense, summarizing locked-in items, ticked-off tasks, rollovers, and events.
        if q_total_cnt == 0 and task_total_cnt == 0 and ev_total_cnt == 0:
            sentences.append(f"{day_intro}, no tasks or events were logged.")
        else:
            if q_total_cnt > 0:
                locked_phrase = "1 item locked in" if q_total_cnt == 1 else f"{q_total_cnt} items locked in"
                if q_done_cnt == q_total_cnt:
                    done_phrase = "the single item was ticked off" if q_total_cnt == 1 else f"all {q_total_cnt} were ticked off"
                elif q_done_cnt == 0:
                    done_phrase = "none were ticked off" if q_total_cnt != 1 else "it was not ticked off"
                else:
                    done_phrase = f"{q_done_cnt} {'was' if q_done_cnt == 1 else 'were'} ticked off"
                roll_note = ""
                if q_rolled_cnt > 0:
                    roll_note = f", with {q_rolled_cnt} {'task' if q_rolled_cnt == 1 else 'tasks'} rolled over"
                sentences.append(f"{day_intro}, you had {locked_phrase}, and {done_phrase}{roll_note}.")
            elif task_total_cnt > 0:
                if task_done_cnt == task_total_cnt:
                    done_str = "the single scheduled task was ticked off" if task_total_cnt == 1 else f"all {task_total_cnt} tasks were ticked off"
                elif task_done_cnt == 0:
                    done_str = f"0 of {task_total_cnt} {'task was' if task_total_cnt == 1 else 'tasks were'} ticked off"
                else:
                    done_str = f"{task_done_cnt} of {task_total_cnt} tasks were ticked off"
                roll_note = f" ({task_rolled_cnt} rolled over)" if task_rolled_cnt > 0 else ""
                sentences.append(f"{day_intro}, {done_str}{roll_note}.")
            else:
                sentences.append(f"{day_intro}, no tasks were locked in.")

            if ev_total_cnt == 1:
                ev0 = events_items[0]
                sentences.append(f"1 event occurred: \"{ev0['title']}\" ({ev0['time_label']}).")
            elif ev_total_cnt > 1:
                ev0 = events_items[0]
                rest_ev = ev_total_cnt - 1
                sentences.append(f"{ev_total_cnt} events occurred, starting with \"{ev0['title']}\" ({ev0['time_label']}) and {rest_ev} more.")
            else:
                sentences.append("No events took place that day.")
    elif is_future_day:
        upcoming_phrases = []
        if counts["focus_pending"] > 0:
            n = counts["focus_pending"]
            upcoming_phrases.append(f"{n} focus task{'s' if n != 1 else ''}")
        if counts["trivial_pending"] > 0:
            n = counts["trivial_pending"]
            upcoming_phrases.append(f"{n} trivial task{'s' if n != 1 else ''}")
        if counts["events_pending"] > 0:
            n = counts["events_pending"]
            upcoming_phrases.append(f"{n} scheduled event{'s' if n != 1 else ''}")
        if counts["projects_pending"] > 0:
            n = counts["projects_pending"]
            upcoming_phrases.append(f"{n} active project{'s' if n != 1 else ''}")
        if counts["reminders_active"] > 0:
            n = counts["reminders_active"]
            upcoming_phrases.append(f"{n} reminder{'s' if n != 1 else ''}")

        if upcoming_phrases:
            sentences.append(f"{day_intro}, you have {_join_natural_phrases(upcoming_phrases)} scheduled.")
        else:
            sentences.append(f"{day_intro}, your schedule is open with no tasks, events, or reminders planned yet.")

        if events_pending:
            first_ev = events_pending[0]
            if len(events_pending) == 1:
                sentences.append(f"Your scheduled event will be \"{first_ev['title']}\" ({first_ev['time_label']}).")
            else:
                sentences.append(f"First on the calendar will be \"{first_ev['title']}\" ({first_ev['time_label']}), with {len(events_pending) - 1} more later.")

        if queued_items:
            q_rem = len(queued_pending)
            if q_rem > 0:
                head_title = queued_pending[0]["title"]
                sentences.append(
                    f"Tasking Priority has {q_rem} item{'s' if q_rem != 1 else ''} planned in sequence, starting with #{1:02d} \"{head_title}\"."
                )
        if counts["time_sensitive_count"] > 0:
            ts_n = counts["time_sensitive_count"]
            sentences.append(f"{ts_n} item{'s carry' if ts_n != 1 else ' carries'} an urgent Time Sensitive flag.")
    else:
        upcoming_phrases = []
        if counts["focus_pending"] > 0:
            ov_note = f" ({counts['focus_overdue']} overdue)" if counts["focus_overdue"] > 0 else ""
            n = counts["focus_pending"]
            upcoming_phrases.append(f"{n} focus task{'s' if n != 1 else ''}{ov_note}")
        if counts["trivial_pending"] > 0:
            n = counts["trivial_pending"]
            upcoming_phrases.append(f"{n} trivial task{'s' if n != 1 else ''}")
        if counts["events_pending"] > 0:
            n = counts["events_pending"]
            upcoming_phrases.append(f"{n} scheduled event{'s' if n != 1 else ''}")
        if counts["projects_pending"] > 0:
            n = counts["projects_pending"]
            upcoming_phrases.append(f"{n} active project{'s' if n != 1 else ''}")
        if counts["reminders_active"] > 0:
            n = counts["reminders_active"]
            upcoming_phrases.append(f"{n} reminder{'s' if n != 1 else ''}")

        if upcoming_phrases:
            sentences.append(f"{day_intro}, you have {_join_natural_phrases(upcoming_phrases)} lined up.")
        elif counts["total_completed"] > 0:
            done_n = counts["total_completed"]
            if done_n == 1:
                sentences.append(f"{day_intro}, your single scheduled item is completed cleanly.")
            else:
                sentences.append(f"{day_intro}, all {done_n} scheduled items are completed cleanly.")
        else:
            sentences.append(f"{day_intro}, your slate is currently open with no pending tasks, events, or reminders scheduled.")

        if events_pending:
            first_ev = events_pending[0]
            if len(events_pending) == 1:
                sentences.append(f"Your scheduled commitment is \"{first_ev['title']}\" ({first_ev['time_label']}).")
            else:
                sentences.append(f"First on the calendar is \"{first_ev['title']}\" ({first_ev['time_label']}), with {len(events_pending) - 1} more later.")

        if queued_items:
            q_rem = len(queued_pending)
            if q_rem > 0:
                head_title = queued_pending[0]["title"]
                sentences.append(
                    f"Tasking Priority has {q_rem} pending item{'s' if q_rem != 1 else ''} locked in sequence, starting with #{1:02d} \"{head_title}\"."
                )
            elif len(queued_items) == 1:
                sentences.append("The single item in your Tasking Priority sequence is ticked off.")
            else:
                sentences.append(f"All {len(queued_items)} items in your Tasking Priority sequence are ticked off.")
        elif counts["total_pending"] > 0:
            sentences.append("No tasks are currently pinned into Tasking Priority, so items remain ordered by category priority.")

        if counts["time_sensitive_count"] > 0:
            ts_n = counts["time_sensitive_count"]
            sentences.append(f"{ts_n} item{'s carry' if ts_n != 1 else ' carries'} an urgent Time Sensitive flag.")

    counts["rolled_over_total"] = task_rolled_cnt
    summary_narrative = " ".join(sentences)
    briefing = {
        "date_iso": date_str,
        "date_display": target_date.strftime("%A, %d %B %Y"),
        "day_intro": day_intro,
        "is_historical": is_past_day,
        "summary_narrative": summary_narrative,
        "counts": counts,
        "priority_queue": queued_items,
        "focus_items": focus_items,
        "trivial_items": trivial_items,
        "events": events_items,
        "projects": projects_items,
        "reminders": reminders_items,
    }
    briefing["copy_text"] = format_locked_snapshot_copy_text(briefing)
    return briefing

def format_locked_snapshot_copy_text(briefing: Dict[str, Any], remark_text: Optional[str] = None) -> str:
    """Renders clean plain-text / markdown copy output from a procedural Snapshot briefing."""
    counts = briefing.get("counts") or {}
    lines = [
        f"PETTR SNAPSHOT — {briefing.get('date_display', briefing.get('date_iso', ''))}",
        "=" * 52,
        briefing.get("summary_narrative", ""),
    ]
    if remark_text:
        lines.extend(["", f"Outlook Note: \"{remark_text}\""])

    queue = briefing.get("priority_queue") or []
    if queue:
        lines.append(f"\nTASKING PRIORITY ({counts.get('queued_pending', 0)} remaining / {len(queue)} total)")
        for idx, it in enumerate(queue, 1):
            box = "[x]" if it.get("completed") else "[ ]"
            meta = []
            if it.get("is_overdue") and not it.get("completed"):
                meta.append("OVERDUE")
            if it.get("time"):
                meta.append(it["time"])
            suffix = f" ({' · '.join(meta)})" if meta else ""
            lines.append(f"  {idx:02d}. {box} {it.get('title')}{suffix}")

    focus = [x for x in (briefing.get("focus_items") or []) if not x.get("completed")]
    if focus:
        lines.append(f"\nFOCUS TASKS ({len(focus)} upcoming)")
        for it in focus:
            meta = [x for x in [it.get("project_name"), it.get("time_label")] if x]
            suffix = f" ({' · '.join(meta)})" if meta else ""
            lines.append(f"  - {it['title']}{suffix}")

    events = [x for x in (briefing.get("events") or []) if not x.get("completed")]
    if events:
        lines.append(f"\nSCHEDULED EVENTS ({len(events)})")
        for it in events:
            proj = f" [{it['project_name']}]" if it.get("project_name") else ""
            lines.append(f"  - {it['time_label']} : {it['title']}{proj}")

    errands = [x for x in (briefing.get("trivial_items") or []) if not x.get("completed")]
    if errands:
        lines.append(f"\nTRIVIAL ERRANDS ({len(errands)} upcoming)")
        for it in errands:
            lines.append(f"  - {it['title']}" + (f" ({it['time_label']})" if it.get("time_label") else ""))

    reminders = [x for x in (briefing.get("reminders") or []) if not x.get("dismissed")]
    if reminders:
        lines.append(f"\nREMINDERS ({len(reminders)})")
        for r in reminders:
            detail = f" — {r['details']}" if r.get("details") else ""
            lines.append(f"  • {r['title']}{detail}")

    return "\n".join(lines)

def get_daily_typewriter_cache(date_str: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    row = conn.execute("SELECT phrases, subtext, source FROM daily_typewriter_cache WHERE date = ?", (date_str,)).fetchone()
    if row and row["phrases"]:
        try:
            return {
                "date": date_str,
                "phrases": json.loads(row["phrases"]),
                "subtext": row["subtext"] or "",
                "source": row["source"] or "cache"
            }
        except Exception:
            return None
    return None

def save_daily_typewriter_cache(date_str: str, phrases: List[str], subtext: Optional[str] = None, source: str = "llm", db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    phrases_json = json.dumps(phrases)
    with conn:
        conn.execute("""
            INSERT INTO daily_typewriter_cache (date, phrases, subtext, source, created_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(date) DO UPDATE SET phrases = excluded.phrases, subtext = excluded.subtext, source = excluded.source, created_at = CURRENT_TIMESTAMP
        """, (date_str, phrases_json, subtext or "", source))
    return {
        "date": date_str,
        "phrases": phrases,
        "subtext": subtext or "",
        "source": source
    }

def toggle_task_time_sensitive(task_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    with conn:
        row = conn.execute("SELECT id, is_time_sensitive FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not row:
            return None
        current = row["is_time_sensitive"] or 0
        new_val = 0 if current else 1
        conn.execute("UPDATE tasks SET is_time_sensitive = ? WHERE id = ?", (new_val, task_id))
    return get_task_by_id(task_id, db_path)

# --- Multi-Scale Scalable Timeline Operations (Day, Month, Year) ---

def _build_day_timeline(conn, target_date: datetime.date) -> Dict[str, Any]:
    date_str = target_date.strftime("%Y-%m-%d")
    tasks = conn.execute("""
        SELECT t.*, p.name as project_name, p.color as project_color
        FROM tasks t LEFT JOIN projects p ON t.project_id = p.id
        WHERE date(t.due_date) = date(?) AND t.status != 'cancelled'
        ORDER BY t.due_date ASC
    """, (date_str,)).fetchall()

    events = conn.execute("""
        SELECT e.*, p.name as project_name, p.color as project_color
        FROM events e LEFT JOIN projects p ON e.project_id = p.id
        WHERE date(e.start_time) = date(?) AND e.status != 'cancelled'
        ORDER BY e.start_time ASC
    """, (date_str,)).fetchall()

    # Build 24-hour slots
    hours = {h: {"tasks": [], "events": []} for h in range(24)}
    for t in tasks:
        td = dict(t)
        td["urgency"] = compute_urgency(td["due_date"], is_completed=bool(td.get("completed") or td.get("status") == "completed"))
        td["due_date_military"] = format_military_time(td["due_date"])
        try:
            hour = int(td["due_date"].split(" ")[1].split(":")[0])
        except Exception:
            hour = 9 # Default morning slot
        hours[hour]["tasks"].append(td)

    for e in events:
        ed = dict(e)
        ed["start_time_military"] = format_military_time(ed["start_time"])
        try:
            hour = int(ed["start_time"].split(" ")[1].split(":")[0])
        except Exception:
            hour = 12
        hours[hour]["events"].append(ed)

    return {
        "scale": "day",
        "date": date_str,
        "year": target_date.year,
        "month": target_date.month,
        "day": target_date.day,
        "display_date": target_date.strftime("%A, %B %d, %Y"),
        "hours": hours
    }

def get_timeline_data(scale: str = "day",
                      year: Optional[int] = None,
                      month: Optional[int] = None,
                      day: Optional[int] = None,
                      start_date: Optional[str] = None,
                      end_date: Optional[str] = None,
                      days_around: Optional[int] = None,
                      db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Returns scalable timeline data:
    - day: 24-hour vertical slot list for the specified day
    - range: Multi-day continuous slots for infinite graphic timeline
    - month: Calendar days matrix with task counts, events, and urgency density
    - year: 12-month bird's-eye milestone roadmap
    """
    now = datetime.datetime.now()
    year = year or now.year
    month = month or now.month
    day = day or now.day
    target_date = datetime.date(year, month, day)

    conn = get_connection(db_path)

    if scale == "month":
        # Calculate start and end of month
        import calendar
        _, num_days = calendar.monthrange(year, month)
        first_day_weekday = calendar.monthrange(year, month)[0] # 0 = Monday

        days_data = []
        for d in range(1, num_days + 1):
            curr_date = datetime.date(year, month, d)
            curr_str = curr_date.strftime("%Y-%m-%d")
            
            task_rows = conn.execute("""
                SELECT t.*, p.name as project_name FROM tasks t
                LEFT JOIN projects p ON t.project_id = p.id
                WHERE date(t.due_date) = date(?) AND t.status != 'cancelled'
            """, (curr_str,)).fetchall()
            
            event_rows = conn.execute("""
                SELECT e.*, p.name as project_name FROM events e
                LEFT JOIN projects p ON e.project_id = p.id
                WHERE date(e.start_time) = date(?) AND e.status != 'cancelled'
            """, (curr_str,)).fetchall()

            urgencies = [compute_urgency(t["due_date"], is_completed=bool(dict(t).get("completed") or dict(t).get("status") == "completed"))["level"] for t in task_rows if t["due_date"]]
            has_urgent = "urgent" in urgencies
            has_normal = "normal" in urgencies

            days_data.append({
                "day": d,
                "date": curr_str,
                "is_today": curr_str == now.strftime("%Y-%m-%d"),
                "task_count": len(task_rows),
                "event_count": len(event_rows),
                "has_urgent": has_urgent,
                "has_normal": has_normal
            })

        return {
            "scale": "month",
            "year": year,
            "month": month,
            "month_name": target_date.strftime("%B"),
            "first_weekday": first_day_weekday,
            "start_weekday": first_day_weekday,
            "days_in_month": num_days,
            "days": days_data
        }

    elif scale == "year":
        months_data = []
        for m in range(1, 13):
            m_dt = datetime.date(year, m, 1)
            t_cnt = conn.execute("""
                SELECT COUNT(*) FROM tasks 
                WHERE strftime('%Y-%m', due_date) = ? AND status != 'cancelled'
            """, (f"{year:04d}-{m:02d}",)).fetchone()[0]

            e_cnt = conn.execute("""
                SELECT COUNT(*) FROM events 
                WHERE strftime('%Y-%m', start_time) = ? AND status != 'cancelled'
            """, (f"{year:04d}-{m:02d}",)).fetchone()[0]

            density = "low"
            if (t_cnt + e_cnt) > 20: density = "heavy"
            elif (t_cnt + e_cnt) > 8: density = "moderate"

            months_data.append({
                "month": m,
                "name": m_dt.strftime("%B"),
                "task_count": t_cnt,
                "event_count": e_cnt,
                "density": density
            })

        return {
            "scale": "year",
            "year": year,
            "months": months_data
        }

    elif scale == "day" and days_around is None and start_date is None:
        return _build_day_timeline(conn, target_date)

    elif scale == "range" or days_around is not None or start_date is not None:
        if start_date and end_date:
            cur_d = datetime.date.fromisoformat(start_date)
            end_d = datetime.date.fromisoformat(end_date)
        elif days_around is not None:
            cur_d = target_date - datetime.timedelta(days=days_around)
            end_d = target_date + datetime.timedelta(days=days_around)
        else:
            cur_d = target_date - datetime.timedelta(days=3)
            end_d = target_date + datetime.timedelta(days=3)

        days_list = []
        while cur_d <= end_d:
            days_list.append(_build_day_timeline(conn, cur_d))
            cur_d += datetime.timedelta(days=1)

        return {
            "scale": "range",
            "target_date": target_date.strftime("%Y-%m-%d"),
            "days": days_list
        }

    return {"scale": scale}

# --- Realistic Sample Data Seeder & Purger ---

# --- Realistic Full-Week Sample Data Seeder & Purger ---

def seed_sample_data(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Seeds a rich, cohesive full-week dataset (Monday through Sunday) for testing and demos."""
    # 1. Clear any prior sample items first to avoid duplication
    clear_sample_data(db_path)

    today = datetime.date.today()
    # Compute Monday of current week so Mon-Sun are cohesive
    start_of_week = today - datetime.timedelta(days=today.weekday())
    mon = start_of_week
    tue = start_of_week + datetime.timedelta(days=1)
    wed = start_of_week + datetime.timedelta(days=2)
    thu = start_of_week + datetime.timedelta(days=3)
    fri = start_of_week + datetime.timedelta(days=4)
    sat = start_of_week + datetime.timedelta(days=5)
    sun = start_of_week + datetime.timedelta(days=6)
    next_mon = start_of_week + datetime.timedelta(days=7)
    in_three_weeks = today + datetime.timedelta(days=21)
    in_three_months = today + datetime.timedelta(days=90)

    # 2. Rich Demo Projects with distinct colors
    p1 = create_project("IDEA-1 Concept", "Modular satellite bus chassis and thermal avionics prototyping [SAMPLE]", color="#3b82f6", db_path=db_path)
    p2 = create_project("Autonomous Rover", "ROS2 mobile robotics platform with multi-sensor telemetry [SAMPLE]", color="#10b981", db_path=db_path)
    p3 = create_project("Social Science 1D", "Cognitive behavioral research and behavioral economics symposium [SAMPLE]", color="#f59e0b", db_path=db_path)
    p4 = create_project("Home Server Node", "Shuttle DH610 mini PC infrastructure and private Tailscale mesh [SAMPLE]", color="#6366f1", db_path=db_path)
    p5 = create_project("Personal Health & Fitness", "Strength training, aerobic endurance, and recovery tracking [SAMPLE]", color="#ec4899", db_path=db_path)

    # Helper for creating sample tasks
    def add_s_task(title: str, due_date: str, due_raw: str, tier: str = "focus", proj: Optional[str] = None, desc: str = "", completed: bool = False, recurrence: Optional[str] = None, priority: str = "normal"):
        t = create_task(
            title=title,
            description=f"{desc} [SAMPLE]" if desc else "[SAMPLE]",
            project_name=proj,
            tier=tier,
            due_date=due_date,
            due_date_raw=due_raw,
            recurrence=recurrence,
            priority_placement=priority,
            db_path=db_path
        )
        if completed and t and "id" in t:
            update_task_status(t["id"], "completed", db_path)
        return t

    # Helper for creating sample events
    def add_s_event(title: str, start: str, end: str, proj: Optional[str] = None, desc: str = "", status: str = "scheduled"):
        conn = get_connection(db_path)
        pid = None
        if proj:
            p_obj = get_or_create_project(proj, db_path)
            pid = p_obj["id"]
        with conn:
            conn.execute("""
                INSERT INTO events (title, description, project_id, start_time, end_time, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, f"{desc} [SAMPLE]" if desc else "[SAMPLE]", pid, start, end, status))

    # Helper for creating sample reminders
    def add_s_reminder(title: str, rem_date: str, details: str = ""):
        create_reminder(
            title=title,
            details=f"{details} [SAMPLE]" if details else "[SAMPLE]",
            reminder_date=rem_date,
            db_path=db_path
        )

    # ==================== MONDAY ====================
    add_s_task("Derive Kalman filter equations for attitude estimation", f"{mon.strftime('%Y-%m-%d')} 11:30:00", "Mon 11:30", tier="focus", proj="Autonomous Rover", desc="Fuse 3-axis gyro and accelerometer telemetry with covariance matrix", completed=True, priority="top")
    add_s_task("CAD chassis iterations for IDEA-1 payload housing", f"{mon.strftime('%Y-%m-%d')} 15:00:00", "Mon 15:00", tier="focus", proj="IDEA-1 Concept", desc="Refine 6061 aluminium wall thickness and internal thermal ribbing", completed=True, priority="high")
    add_s_task("Draft comparative trade study for CubeSat propulsion systems", f"{mon.strftime('%Y-%m-%d')} 21:00:00", "Tonight 21:00", tier="focus", proj="IDEA-1 Concept", desc="Evaluate pulsed plasma vs cold gas thruster performance metrics", priority="high")
    add_s_task("Configure Tailscale subnet routes and exit node on Shuttle DH610", f"{mon.strftime('%Y-%m-%d')} 23:59:00", "Tonight 23:59", tier="focus", proj="Home Server Node", desc="Enable IP forwarding in sysctl.conf and verify dual Intel LAN connectivity", priority="normal")
    add_s_task("Pick up electronic components parcel from Amazon locker", f"{mon.strftime('%Y-%m-%d')} 18:30:00", "Mon 18:30", tier="trivial", desc="Six-digit retrieval PIN stored in confirmation email")
    add_s_task("Order replacement soldering tips and lead-free flux", f"{mon.strftime('%Y-%m-%d')} 12:00:00", "Mon 12:00", tier="trivial", desc="T12 bevel and needle chisel tip pack", completed=True)
    add_s_event("Engineering Architecture Review", f"{mon.strftime('%Y-%m-%d')} 09:30:00", f"{mon.strftime('%Y-%m-%d')} 11:00:00", proj="IDEA-1 Concept", desc="Present initial subsystem partitioning to team leads", status="completed")
    add_s_event("Project Sync with Academic Advisor", f"{mon.strftime('%Y-%m-%d')} 14:00:00", f"{mon.strftime('%Y-%m-%d')} 15:30:00", proj="Social Science 1D", desc="Review quantitative analysis methodology and sample size", status="completed")
    add_s_reminder("Bring printed syllabus and spare calculator to evening lab", mon.strftime('%Y-%m-%d'), "Required for practical calibration exam")

    # ==================== TUESDAY ====================
    add_s_task("Simulate IDEA-1 thermal airflow distribution in OpenFOAM", f"{tue.strftime('%Y-%m-%d')} 14:00:00", "Tue 14:00", tier="focus", proj="IDEA-1 Concept", desc="Verify max temperature does not exceed 65C under vacuum solar flux", priority="top")
    add_s_task("Study chapter 4 lecture notes for Social Science 1D", f"{tue.strftime('%Y-%m-%d')} 17:30:00", "Tue 17:30", tier="focus", proj="Social Science 1D", desc="Focus on cognitive behavioral models and decision heuristics", priority="high")
    add_s_task("Flash updated firmware to brushless motor ESCs", f"{tue.strftime('%Y-%m-%d')} 21:00:00", "Tue 21:00", tier="focus", proj="Autonomous Rover", desc="Calibrate bidirectional DShot protocol and current telemetry feedback", priority="normal")
    add_s_task("Take trash out to curbside collection bin", f"{tue.strftime('%Y-%m-%d')} 20:00:00", "Every Tuesday 20:00", tier="trivial", recurrence="FREQ=WEEKLY;BYDAY=TU", desc="General recycling and sorted plastics bin")
    add_s_event("Autonomous Rover Field Telemetry Test", f"{tue.strftime('%Y-%m-%d')} 10:00:00", f"{tue.strftime('%Y-%m-%d')} 12:00:00", proj="Autonomous Rover", desc="Live outdoor RTK-GPS waypoint navigation and wheel slip testing")
    add_s_event("Guest Lecture: Orbital Mechanics & Trajectory Analysis", f"{tue.strftime('%Y-%m-%d')} 15:00:00", f"{tue.strftime('%Y-%m-%d')} 16:30:00", proj="IDEA-1 Concept", desc="Guest seminar by Dr. Aris Thorne in Hall 4B")
    add_s_reminder("Return inter-library loan engineering textbooks", tue.strftime('%Y-%m-%d'), "Front desk circulation returns bin")

    # ==================== WEDNESDAY ====================
    add_s_task("Synthesize multi-modal sensor fusion in ROS2", f"{wed.strftime('%Y-%m-%d')} 13:30:00", "Wed 13:30", tier="focus", proj="Autonomous Rover", desc="Combine depth camera point-cloud with 2D LiDAR laser scans", priority="top")
    add_s_task("Draft Midterm essay outline on behavioral economics", f"{wed.strftime('%Y-%m-%d')} 18:00:00", "Wed 18:00", tier="focus", proj="Social Science 1D", desc="Structure thesis argument on loss aversion in volatile markets", priority="high")
    add_s_task("Inspect mini PC CPU temperature and power consumption", f"{wed.strftime('%Y-%m-%d')} 16:00:00", "Wed 16:00", tier="trivial", proj="Home Server Node", desc="Check lm-sensors readings under full SQLite WAL checkpoint stress")
    add_s_event("Faculty Research Colloquium & Lunch", f"{wed.strftime('%Y-%m-%d')} 11:30:00", f"{wed.strftime('%Y-%m-%d')} 13:00:00", proj="Social Science 1D", desc="Interdisciplinary department presentations in Faculty Lounge")
    add_s_event("Strength & Conditioning Gym Session", f"{wed.strftime('%Y-%m-%d')} 19:00:00", f"{wed.strftime('%Y-%m-%d')} 20:30:00", proj="Personal Health & Fitness", desc="Compound lift progression and rotational core work")
    add_s_reminder("Water office indoor plants and check hydroponic reservoir", wed.strftime('%Y-%m-%d'), "Top up nutrient solution to 1.4 EC")

    # ==================== THURSDAY ====================
    add_s_task("3D print IDEA-1 avionics bay bracket prototypes in PETG", f"{thu.strftime('%Y-%m-%d')} 12:00:00", "Thu 12:00", tier="focus", proj="IDEA-1 Concept", desc="4 perimeters, 40% gyroid infill for structural vibration damping", priority="top")
    add_s_task("Benchmark local LLM inference latency on Shuttle DH610 (i3-12th Gen)", f"{thu.strftime('%Y-%m-%d')} 17:00:00", "Thu 17:00", tier="focus", proj="Home Server Node", desc="Compare llama3.2:3b q4_k_m vs qwen2.5:3b tokens/sec across 16GB dual-channel DDR4-3200", priority="high")
    add_s_task("Review propulsion cold gas test valve specifications", f"{thu.strftime('%Y-%m-%d')} 22:00:00", "Thu 22:00", tier="focus", proj="IDEA-1 Concept", desc="Verify 3000 PSI burst disc threshold and solenoid response time", priority="normal")
    add_s_task("Restock filament spools and desiccant packs", f"{thu.strftime('%Y-%m-%d')} 15:30:00", "Thu 15:30", tier="trivial", desc="Transfer newly opened spools into sealed dry box")
    add_s_event("Sprint Demo & Engineering Progress Presentation", f"{thu.strftime('%Y-%m-%d')} 10:00:00", f"{thu.strftime('%Y-%m-%d')} 11:30:00", proj="IDEA-1 Concept", desc="Bi-weekly progress showcase to stakeholders")
    add_s_event("Study Group Review: Cognitive Psychology", f"{thu.strftime('%Y-%m-%d')} 14:30:00", f"{thu.strftime('%Y-%m-%d')} 16:00:00", proj="Social Science 1D", desc="Group discussion on Kahneman heuristics and experimental findings")
    add_s_reminder("Check tire pressures and oil before weekend road trip", thu.strftime('%Y-%m-%d'), "Target 34 PSI front and rear")

    # ==================== FRIDAY ====================
    add_s_task("Assemble and wire power distribution board with surge protection", f"{fri.strftime('%Y-%m-%d')} 14:00:00", "Fri 14:00", tier="focus", proj="Autonomous Rover", desc="Solder XT60 connectors and TVS diode transient clamp circuit", priority="top")
    add_s_task("Synthesize weekly research findings into thesis notes", f"{fri.strftime('%Y-%m-%d')} 16:30:00", "Fri 16:30", tier="focus", proj="Social Science 1D", desc="Format citations in APA style and export annotated bibliography", priority="high")
    add_s_task("Back up SQLite database and config to offsite storage", f"{fri.strftime('%Y-%m-%d')} 18:00:00", "Fri 18:00", tier="trivial", proj="Home Server Node", desc="Generate encrypted tar.gz snapshot and verify checksum")
    add_s_event("End-of-Week Team Wrap-Up & Milestone Sync", f"{fri.strftime('%Y-%m-%d')} 15:30:00", f"{fri.strftime('%Y-%m-%d')} 16:30:00", proj="IDEA-1 Concept", desc="Retro on completed deliverables and next week objectives")
    add_s_event("Dinner & Social with Robotics Lab Colleagues", f"{fri.strftime('%Y-%m-%d')} 19:00:00", f"{fri.strftime('%Y-%m-%d')} 21:30:00", desc="Casual social dinner at Downtown Bistro")
    add_s_reminder("Confirm hotel booking and flight tickets for symposium", fri.strftime('%Y-%m-%d'), "Check boarding passes in airline app")

    # ==================== SATURDAY ====================
    add_s_task("Deep dive into state estimation literature and covariance bounds", f"{sat.strftime('%Y-%m-%d')} 11:00:00", "Sat 11:00", tier="focus", proj="Autonomous Rover", desc="Read papers on invariant extended Kalman filtering for nonlinear manifolds", priority="top")
    add_s_task("Solder custom CAN-bus transceiver wire harness", f"{sat.strftime('%Y-%m-%d')} 16:00:00", "Sat 16:00", tier="focus", proj="IDEA-1 Concept", desc="Twisted shielded pair cabling with silicone strain reliefs", priority="normal")
    add_s_task("Weekly farmers market grocery run and meal preparation", f"{sat.strftime('%Y-%m-%d')} 10:00:00", "Sat 10:00", tier="trivial", proj="Personal Health & Fitness", desc="Stock up on fresh greens, lean proteins, and produce for the week")
    add_s_task("Clean and calibrate 3D printer PEI bed", f"{sat.strftime('%Y-%m-%d')} 14:00:00", "Sat 14:00", tier="trivial", desc="Wash with warm soapy water and re-run bed level mesh probe")
    add_s_event("Weekend Endurance Cycling & Hill Ride", f"{sat.strftime('%Y-%m-%d')} 07:30:00", f"{sat.strftime('%Y-%m-%d')} 09:30:00", proj="Personal Health & Fitness", desc="45 km mountain loop with 600m climbing elevation")
    add_s_reminder("Clean dust filters on mini PC home server", sat.strftime('%Y-%m-%d'), "Rinse mesh filter and inspect intake fans")

    # ==================== SUNDAY ====================
    add_s_task("Weekly executive planning & goal mapping for next cycle", f"{sun.strftime('%Y-%m-%d')} 15:00:00", "Sun 15:00", tier="focus", proj="Home Server Node", desc="Review milestone burndown charts and allocate sprint priorities", priority="top")
    add_s_task("Finalise reading synthesis for Social Science 1D lecture 5", f"{sun.strftime('%Y-%m-%d')} 18:00:00", "Sun 18:00", tier="focus", proj="Social Science 1D", desc="Summarise social learning theory and observational reinforcement", priority="high")
    add_s_task("Deep clean workstation and organise electronics lab bench", f"{sun.strftime('%Y-%m-%d')} 12:00:00", "Sun 12:00", tier="trivial", desc="Organise test leads, wipe down cutting mat, organise SMD bins")
    add_s_event("Family Video Call", f"{sun.strftime('%Y-%m-%d')} 11:00:00", f"{sun.strftime('%Y-%m-%d')} 12:00:00", desc="Weekly catch-up call over video link")
    add_s_event("Sunday Evening Meditation & Digital Sunset", f"{sun.strftime('%Y-%m-%d')} 20:30:00", f"{sun.strftime('%Y-%m-%d')} 21:30:00", proj="Personal Health & Fitness", desc="Wind down screen time, read physical book, prep for Monday")
    add_s_reminder("Charge drone battery packs and inspect propellers", sun.strftime('%Y-%m-%d'), "Balance charge 4S LiPo packs to storage voltage")

    # ==================== UPCOMING LONGER-RANGE TARGETS ====================
    add_s_task("Annual project milestone synthesis and report", f"{in_three_months.strftime('%Y-%m-%d')} 17:00:00", "In 3 months", tier="focus", proj="IDEA-1 Concept", desc="Compile year-end deliverables and budget reconciliation")
    add_s_event("Social Science 1D Midterm Exam", f"{in_three_weeks.strftime('%Y-%m-%d')} 10:00:00", f"{in_three_weeks.strftime('%Y-%m-%d')} 12:00:00", proj="Social Science 1D", desc="Room 302 Auditorium - bring photo ID and blue book")

    # 3. Rich Technical Reference Notes
    save_note(
        title="IDEA-1 Avionics Pinout & Power Architecture [SAMPLE]",
        content="""# IDEA-1 Avionics Pinout & Power Architecture

- **Bus Voltage**: 12V LiFePO4 battery pack with 5V/3.3V step-down buck regulators.
- **Telemetry Protocol**: CAN-bus 2.0B operating at 1 Mbps with 120Ω termination resistors.
- **Sensor Payload**: BMI088 6-DOF IMU, MS5611 barometric pressure sensor, and u-blox M9N GNSS module.
- **Microcontroller**: Dual-core Cortex-M7 running FreeRTOS with hard real-time sensor polling threads.
- **Thermal Dissipation**: Conductive heat-pipe chassis transfer to exterior radiator panels.
[SAMPLE]""",
        db_path=db_path
    )
    save_note(
        title="Shuttle DH610 Home Server Runbook [SAMPLE]",
        content="""# Shuttle DH610 Mini PC - Home Server Runbook

- **Hardware**: Intel Core i3 12th Gen (4C/8T @ 3.3-4.3 GHz, 60W max / ~8W idle), 16GB DDR4-3200 Dual-Channel, 512GB NVMe SSD.
- **Enclosure**: Shuttle XPC Slim DH610 (1.3L industrial steel chassis, dual-heatpipe ICE cooling module).
- **Operating System**: Ubuntu Server 24.04 LTS (Linux Kernel 6.8+ with native `intel_pstate`).
- **Networking**: Dual Intel LAN (1GbE + 2.5GbE), Tailscale MagicDNS active (`http://shuttle:8000`), zero port forwarding required.
- **Durability & Power**: Hardware Always-On Jumper (JP01) enabled; SQLite Write-Ahead Logging (WAL) with hourly checkpointing and daily zip snapshots.
- **Acoustics & Power**: ~7-10W idle, whisper-quiet Shuttle Smart Fan profile.
[SAMPLE]""",
        db_path=db_path
    )
    save_note(
        title="Autonomous Rover Milestone Checklist [SAMPLE]",
        content="""# Autonomous Rover Milestone Checklist

- [x] Integrate 3-axis gyro covariance matrix into extended Kalman filter
- [x] Verify wheel encoder odometry against visual odometry stream
- [x] Flash bidirectional DShot protocol to brushless motor ESCs
- [ ] Tune Nav2 costmap inflation radius for dynamic obstacle avoidance
- [ ] Validate emergency software stop (e-stop) over 5GHz Wi-Fi link
[SAMPLE]""",
        db_path=db_path
    )

    # 4. Realistic History Ingestion Logs
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            INSERT INTO history (raw_input, extracted_date, llm_classification, target_entity_type, target_entity_id, status)
            VALUES 
            ('Review propulsion test telemetry tonight 2359 top priority [SAMPLE]', ?, '{"type":"task","tier":"focus","priority":"top"}', 'task', NULL, 'success'),
            ('Schedule CAD model review Friday 1500 high priority [SAMPLE]', ?, '{"type":"event","tier":"focus","priority":"high"}', 'event', NULL, 'success'),
            ('Pick up electronic components parcel from Amazon locker [SAMPLE]', ?, '{"type":"task","tier":"trivial","priority":"normal"}', 'task', NULL, 'success'),
            ('Simulate IDEA-1 thermal airflow distribution in OpenFOAM [SAMPLE]', ?, '{"type":"task","tier":"focus","priority":"top"}', 'task', NULL, 'success'),
            ('Synthesize multi-modal sensor fusion in ROS2 [SAMPLE]', ?, '{"type":"task","tier":"focus","priority":"top"}', 'task', NULL, 'success')
        """, (mon.strftime("%Y-%m-%d"), fri.strftime("%Y-%m-%d"), mon.strftime("%Y-%m-%d"), tue.strftime("%Y-%m-%d"), wed.strftime("%Y-%m-%d")))

    return {"status": "success", "message": "Full-week demo data populated across all 7 days!"}

def clear_sample_data(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Purges all seeded sample data cleanly."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("DELETE FROM tasks WHERE description LIKE '%[SAMPLE]%'")
        conn.execute("DELETE FROM events WHERE description LIKE '%[SAMPLE]%'")
        conn.execute("DELETE FROM reminders WHERE details LIKE '%[SAMPLE]%'")
        conn.execute("DELETE FROM notes WHERE content LIKE '%[SAMPLE]%' OR title LIKE '%[SAMPLE]%'")
        conn.execute("DELETE FROM history WHERE raw_input LIKE '%[SAMPLE]%'")
        # Clean up projects that were only created for sample data and have no non-sample tasks or events left
        conn.execute("""
            DELETE FROM projects 
            WHERE description LIKE '%[SAMPLE]%'
              AND id NOT IN (SELECT DISTINCT project_id FROM tasks WHERE project_id IS NOT NULL)
              AND id NOT IN (SELECT DISTINCT project_id FROM events WHERE project_id IS NOT NULL)
        """)
    return {"status": "success", "message": "Sample items cleared."}

def clear_all_data(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Wipes ALL data from every table for a complete clean-slate reset.
    Intended for testing / demo purposes only.
    """
    conn = get_connection(db_path)
    with conn:
        conn.execute("DELETE FROM tasks")
        conn.execute("DELETE FROM events")
        conn.execute("DELETE FROM reminders")
        conn.execute("DELETE FROM unorganized_queue")
        conn.execute("DELETE FROM projects")
        conn.execute("DELETE FROM notes")
        # Reset auto-increment counters so IDs start fresh
        conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('tasks','events','reminders','unorganized_queue','projects','notes')")
    return {"status": "success", "message": "All data cleared. Database reset to clean slate."}

# --- Rich-Text Morning Executive Briefing Generator ---

def get_rich_text_briefing(target_date: Optional[datetime.date] = None, db_path: Optional[Path] = None) -> str:
    """
    Formats the daily briefing as clean, readable rich text:
    *TASKS* -> _Trivial_ -> - Task A...
    A quick 20-second snapshot for the morning.
    """
    if target_date is None:
        target_date = datetime.date.today()
    
    tasks = get_tasks_for_day(target_date, db_path)
    events = get_events_for_day(target_date, db_path)
    reminders = get_reminders_for_day(target_date, db_path)
    briefing = get_daily_briefing(target_date, db_path)

    lines = []
    lines.append(f"📋 PETTR MORNING BRIEF — {target_date.strftime('%A, %b %d, %Y')}")
    lines.append("─" * 48)

    # Focus Tasks
    lines.append("\n🎯 *FOCUS TASKS (Deep Work — Ranked by Priority)*")
    if tasks["focus"]:
        for idx, t in enumerate(tasks["focus"], 1):
            task_date_str = str(t.get("due_date", "")).split("T")[0].split(" ")[0]
            is_overdue = bool(task_date_str and target_date and task_date_str < target_date.isoformat())
            urg = "[OVERDUE] " if is_overdue else ("[URGENT] " if t.get("urgency", {}).get("level") == "urgent" else "")
            proj = f" ({t['project_name']})" if t.get("project_name") else ""
            time_mil = format_military_time(t.get("due_date") or t.get("due_date_raw"))

            if is_overdue:
                date_diff_text = ""
                if task_date_str and target_date:
                    try:
                        task_d = datetime.date.fromisoformat(task_date_str)
                        diff = (target_date - task_d).days
                        if diff == 1:
                            date_diff_text = "Yesterday"
                        elif diff > 1:
                            date_diff_text = task_d.strftime("%b %d")
                    except Exception:
                        date_diff_text = task_date_str

                if date_diff_text and time_mil:
                    due = f" — Due {date_diff_text} @ {time_mil}"
                elif date_diff_text:
                    due = f" — Due {date_diff_text}"
                elif time_mil:
                    due = f" — Due earlier @ {time_mil}"
                else:
                    due = " — Overdue"
            else:
                due = f" — Due {time_mil}" if time_mil else ""
            lines.append(f"  {idx:02d}. {urg}{t['title']}{due}{proj}")
    else:
        lines.append("  • _(No pending focus tasks for today)_")

    # Trivial Tasks
    lines.append("\n⚡ *TRIVIAL ERRANDS (Ranked by Priority)*")
    if tasks["trivial"]:
        for idx, t in enumerate(tasks["trivial"], 1):
            task_date_str = str(t.get("due_date", "")).split("T")[0].split(" ")[0]
            is_overdue = bool(task_date_str and target_date and task_date_str < target_date.isoformat())
            urg = "[OVERDUE] " if is_overdue else ""
            time_mil = format_military_time(t.get("due_date") or t.get("due_date_raw"))

            if is_overdue:
                date_diff_text = ""
                if task_date_str and target_date:
                    try:
                        task_d = datetime.date.fromisoformat(task_date_str)
                        diff = (target_date - task_d).days
                        if diff == 1:
                            date_diff_text = "Yesterday"
                        elif diff > 1:
                            date_diff_text = task_d.strftime("%b %d")
                    except Exception:
                        date_diff_text = task_date_str

                if date_diff_text and time_mil:
                    due = f" — Due {date_diff_text} @ {time_mil}"
                elif date_diff_text:
                    due = f" — Due {date_diff_text}"
                elif time_mil:
                    due = f" — Due earlier @ {time_mil}"
                else:
                    due = " — Overdue"
            else:
                due = f" — Due {time_mil}" if time_mil else ""

            rec = f" [↻ {t['recurrence'].replace('FREQ=WEEKLY;BYDAY=', 'Weekly ')}]" if t.get("recurrence") else ""
            lines.append(f"  {idx:02d}. {urg}{t['title']}{due}{rec}")
    else:
        lines.append("  • _(No quick errands pending)_")

    # Scheduled Events
    lines.append("\n📅 *SCHEDULED APPOINTMENTS*")
    if events:
        for idx, e in enumerate(events, 1):
            time_part = format_military_time(e['start_time']) or "Today"
            proj = f" [{e['project_name']}]" if e.get("project_name") else ""
            lines.append(f"  {idx:02d}. {time_part} : {e['title']}{proj}")
    else:
        lines.append("  • _(No events scheduled today)_")

    # Reminders
    lines.append("\n🔔 *REMINDERS FOR TODAY (REMINDERS TO SELF)*")
    if reminders:
        for idx, r in enumerate(reminders, 1):
            detail = f" — _{r['details']}_" if r.get("details") else ""
            lines.append(f"  {idx:02d}. {r['title']}{detail}")
    else:
        lines.append("  • _(No active reminders)_")

    lines.append("─" * 48)

    return "\n".join(lines)

def get_productivity_stats(target_date: Optional[datetime.date] = None, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Computes weekly and monthly task productivity metrics (completion percentages by day),
    preserving pre-rollover EOD snapshots and task rollover records so rolled-over tasks
    remain counted in the day they originated on.
    """
    if target_date is None:
        target_date = datetime.date.today()
    elif isinstance(target_date, str):
        target_date = datetime.date.fromisoformat(target_date)

    conn = get_connection(db_path)
    capture_eod_snapshots(reference_date=target_date, conn=conn)
    sync_daily_metrics(conn=conn, db_path=db_path)

    # 1. Weekly view: Monday through Sunday for current week
    start_of_week = target_date - datetime.timedelta(days=target_date.weekday())
    week_days = []
    total_week_completed = 0
    total_week_due = 0
    total_week_rolled_over = 0

    for i in range(7):
        curr_d = start_of_week + datetime.timedelta(days=i)
        curr_str = curr_d.strftime("%Y-%m-%d")
        is_today = (curr_d == target_date)
        is_future = (curr_d > target_date)

        # Check if day was finalized/sealed by Evening Debrief or frozen via automatic EOD snapshot
        seal_row = conn.execute("""
            SELECT completion_rate, total_tasks, completed_tasks, is_sealed,
                   COALESCE(is_eod_snapshot, 0) as is_eod_snapshot,
                   COALESCE(rolled_over_tasks, 0) as rolled_over_tasks
            FROM day_seals
            WHERE date = ?
        """, (curr_str,)).fetchone()
        if seal_row and (seal_row["is_sealed"] or (seal_row["is_eod_snapshot"] and curr_d < target_date)):
            completed_cnt = int(seal_row["completed_tasks"] or 0)
            total_cnt = int(seal_row["total_tasks"] or 0)
            rolled_over_cnt = int(seal_row["rolled_over_tasks"] or 0)
            rate = seal_row["completion_rate"] if total_cnt > 0 else None
            snapshot_status = "sealed" if seal_row["is_sealed"] else "snapshot"
        else:
            completed_cnt, total_cnt, rolled_over_cnt, rate = _compute_day_completion_metrics(conn, curr_str)
            snapshot_status = "future" if is_future else "live"

        day_tasks = [] if is_future else get_day_completion_breakdown(conn, curr_str)

        # Query focus telemetry for curr_str
        focus_day_row = conn.execute("""
            SELECT COALESCE(SUM(duration_seconds), 0) as total_secs, COUNT(*) as sessions_cnt
            FROM focus_sessions
            WHERE date(completed_at) = date(?)
        """, (curr_str,)).fetchone()
        day_focus_secs = int(focus_day_row["total_secs"]) if focus_day_row else 0
        day_focus_hours = round(day_focus_secs / 3600.0, 1)
        day_focus_sessions = int(focus_day_row["sessions_cnt"]) if focus_day_row else 0

        week_days.append({
            "date": curr_str,
            "day_name": curr_d.strftime("%a"),
            "day_num": curr_d.day,
            "short_label": curr_d.strftime("%a %d"),
            "is_today": is_today,
            "is_future": is_future,
            "completed": completed_cnt,
            "total": total_cnt,
            "rolled_over": rolled_over_cnt,
            "is_sealed": bool(seal_row and seal_row["is_sealed"]),
            "is_eod_snapshot": bool(seal_row and seal_row["is_eod_snapshot"]),
            "snapshot_status": snapshot_status,
            "rate": rate,
            "completion_rate": rate,
            "tasks": day_tasks,
            "focus_seconds": day_focus_secs,
            "focus_hours": day_focus_hours,
            "focus_sessions": day_focus_sessions
        })

        if not is_future:
            total_week_completed += completed_cnt
            total_week_due += total_cnt
            total_week_rolled_over += rolled_over_cnt

    week_avg = round((total_week_completed / total_week_due) * 100) if total_week_due > 0 else 0
    total_week_focus_secs = sum(d["focus_seconds"] for d in week_days)
    total_week_focus_hours = round(total_week_focus_secs / 3600.0, 1)
    total_week_focus_sessions = sum(d["focus_sessions"] for d in week_days)

    # 2. Monthly view: Completion metrics combining permanently archived day_seals and active tasks
    month_str = target_date.strftime("%Y-%m")
    
    # Permanently archived daily metrics from day_seals
    seal_stats = conn.execute("""
        SELECT COALESCE(SUM(completed_tasks), 0), COALESCE(SUM(total_tasks), 0)
        FROM day_seals
        WHERE strftime('%Y-%m', date) = ?
    """, (month_str,)).fetchone()
    sealed_completed = seal_stats[0] if seal_stats else 0
    sealed_total = seal_stats[1] if seal_stats else 0

    # Tasks for dates not sealed in day_seals
    unsealed_completed = conn.execute("""
        SELECT COUNT(*) FROM tasks 
        WHERE status = 'completed' AND strftime('%Y-%m', completed_at) = ?
          AND date(completed_at) NOT IN (SELECT date FROM day_seals WHERE date IS NOT NULL)
    """, (month_str,)).fetchone()[0]

    unsealed_total = conn.execute("""
        SELECT COUNT(DISTINCT id) FROM tasks 
        WHERE strftime('%Y-%m', due_date) = ?
          AND status != 'cancelled'
          AND date(due_date) NOT IN (SELECT date FROM day_seals WHERE date IS NOT NULL)
    """, (month_str,)).fetchone()[0]

    month_completed = sealed_completed + unsealed_completed
    month_total = max(month_completed, sealed_total + unsealed_total)
    monthly_rate = round((month_completed / month_total) * 100) if month_total > 0 else 0

    active_projects_cnt = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'active'").fetchone()[0]

    month_focus_row = conn.execute("""
        SELECT COALESCE(SUM(duration_seconds), 0) as total_secs, COUNT(*) as sessions_cnt
        FROM focus_sessions
        WHERE strftime('%Y-%m', completed_at) = ?
    """, (month_str,)).fetchone()
    month_focus_secs = int(month_focus_row["total_secs"]) if month_focus_row else 0
    month_focus_hours = round(month_focus_secs / 3600.0, 1)
    month_focus_sessions = int(month_focus_row["sessions_cnt"]) if month_focus_row else 0

    today_focus_secs = next((d["focus_seconds"] for d in week_days if d["is_today"]), 0)
    today_focus_hours = round(today_focus_secs / 3600.0, 1)
    today_focus_sessions = next((d["focus_sessions"] for d in week_days if d["is_today"]), 0)

    today_iso = target_date.strftime("%Y-%m-%d")
    start_of_week_iso = start_of_week.strftime("%Y-%m-%d")
    today_pinned_ids = set(_get_daily_order_task_ids(conn, today_iso))
    unpinned_rows = conn.execute("""
        SELECT id FROM tasks
        WHERE status = 'pending' AND due_date IS NULL
    """).fetchall()
    untracked_undated_count = sum(1 for r in unpinned_rows if int(r["id"]) not in today_pinned_ids)
    prior_week_overdue_count = conn.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE status = 'pending'
          AND due_date IS NOT NULL
          AND date(due_date) < date(?)
    """, (start_of_week_iso,)).fetchone()[0]

    week_data = {
        "start_date": start_of_week_iso,
        "end_date": (start_of_week + datetime.timedelta(days=6)).strftime("%Y-%m-%d"),
        "days": week_days,
        "week_average": week_avg,
        "overall_rate_pct": week_avg,
        "total_completed": total_week_completed,
        "total_tasks": total_week_due,
        "total_scheduled": total_week_due,
        "total_rolled_over": total_week_rolled_over,
        "untracked_undated_count": untracked_undated_count,
        "prior_week_overdue_count": prior_week_overdue_count,
        "untracked_snapshot_count": untracked_undated_count + prior_week_overdue_count,
        "total_focus_seconds": total_week_focus_secs,
        "total_focus_hours": total_week_focus_hours,
        "total_focus_sessions": total_week_focus_sessions
    }

    month_data = {
        "year": target_date.year,
        "month": target_date.month,
        "month_name": target_date.strftime("%B %Y"),
        "month_completed": month_completed,
        "completed_tasks": month_completed,
        "month_total": month_total,
        "total_tasks": month_total,
        "monthly_rate": monthly_rate,
        "completion_rate_pct": monthly_rate,
        "active_projects": active_projects_cnt,
        "pending_tasks": max(0, month_total - month_completed),
        "focus_seconds": month_focus_secs,
        "focus_hours": month_focus_hours,
        "focus_sessions": month_focus_sessions
    }

    return {
        "status": "success",
        "today": {
            "focus_seconds": today_focus_secs,
            "focus_hours": today_focus_hours,
            "focus_sessions": today_focus_sessions
        },
        "week": week_data,
        "weekly": week_data,
        "month": month_data,
        "monthly": month_data
    }

def seal_day(
    date_str: str,
    completion_rate: int,
    total_tasks: int,
    completed_tasks: int,
    retro_notes: str = "",
    db_path: Optional[Path] = None
) -> Dict[str, Any]:
    """Seals and finalizes a day's productivity metrics and locks it from further edits."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            INSERT INTO day_seals (date, completion_rate, total_tasks, completed_tasks, retro_notes, is_sealed)
            VALUES (?, ?, ?, ?, ?, 1)
            ON CONFLICT(date) DO UPDATE SET
                sealed_at = CURRENT_TIMESTAMP,
                completion_rate = excluded.completion_rate,
                total_tasks = excluded.total_tasks,
                completed_tasks = excluded.completed_tasks,
                retro_notes = excluded.retro_notes,
                is_sealed = 1
        """, (date_str, completion_rate, total_tasks, completed_tasks, retro_notes))
    return {
        "date": date_str,
        "is_sealed": True,
        "completion_rate": completion_rate,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "retro_notes": retro_notes
    }

def get_day_seal(date_str: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Retrieves day seal record if date was finalized."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM day_seals WHERE date = ?", (date_str,)).fetchone()
    if not row:
        return None
    res = dict(row)
    res["is_sealed"] = bool(res.get("is_sealed"))
    return res

def is_day_sealed(date_str: str, db_path: Optional[Path] = None) -> bool:
    """Checks whether a given date has been sealed and locked."""
    if not date_str:
        return False
    date_str = str(date_str).split("T")[0].split(" ")[0]
    today_iso = datetime.date.today().strftime("%Y-%m-%d")
    if date_str > today_iso:
        return False
    conn = get_connection(db_path)
    row = conn.execute("SELECT is_sealed FROM day_seals WHERE date = ?", (date_str,)).fetchone()
    if not row:
        return False
    return bool(row["is_sealed"] == 1 or row["is_sealed"] == "1" or row["is_sealed"] is True)

def record_task_rollover(task_id: int, from_date: str, to_date: str, db_path: Optional[Path] = None) -> None:
    """Records that an incomplete task originally scheduled on from_date rolled over to to_date."""
    if not task_id or not from_date or not to_date or to_date <= from_date:
        return
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            INSERT INTO task_rollovers (task_id, from_date, to_date)
            VALUES (?, date(?), date(?))
            ON CONFLICT(task_id, from_date) DO UPDATE SET
                to_date = excluded.to_date,
                rolled_at = CURRENT_TIMESTAMP
        """, (task_id, from_date, to_date))

def clear_task_rollovers_from(task_id: int, new_date: str, db_path: Optional[Path] = None) -> None:
    """Clears recorded rollovers on or after new_date if a task is pulled back earlier."""
    if not task_id or not new_date:
        return
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            DELETE FROM task_rollovers
            WHERE task_id = ? AND from_date >= date(?)
        """, (task_id, new_date))

def _get_daily_order_task_ids(conn: sqlite3.Connection, d_str: str) -> List[int]:
    """Returns unique integer task IDs pinned in daily_orders for date d_str."""
    row = conn.execute("SELECT order_data FROM daily_orders WHERE date = date(?)", (d_str,)).fetchone()
    if not row or not row["order_data"]:
        return []
    try:
        items = json.loads(row["order_data"])
    except Exception:
        return []
    seen = set()
    ids: List[int] = []
    for it in items:
        if isinstance(it, dict) and (it.get("type") == "task" or not it.get("type")) and it.get("id"):
            try:
                tid = int(it["id"])
                if tid not in seen:
                    seen.add(tid)
                    ids.append(tid)
            except (TypeError, ValueError):
                pass
    return ids

def get_day_completion_breakdown(conn: sqlite3.Connection, d_str: str) -> List[Dict[str, Any]]:
    """
    Returns ordered task breakdown items counted toward date d_str:
    - Tasks with due_date on d_str
    - Tasks completed on d_str
    - Tasks recorded in task_rollovers originating from d_str
    - Undated tasks (due_date IS NULL) pinned into d_str's daily_orders
    """
    pinned_ids = set(_get_daily_order_task_ids(conn, d_str))
    rollover_rows = conn.execute(
        "SELECT DISTINCT task_id FROM task_rollovers WHERE from_date = date(?)",
        (d_str,)
    ).fetchall()
    rollover_ids = {int(r["task_id"]) for r in rollover_rows}

    pinned_clause = ""
    params: List[Any] = [d_str, d_str, d_str]
    if pinned_ids:
        placeholders = ",".join(["?"] * len(pinned_ids))
        pinned_clause = f" OR (t.due_date IS NULL AND t.id IN ({placeholders}))"
        params.extend(sorted(pinned_ids))

    rows = conn.execute(f"""
        SELECT DISTINCT t.id, t.title, t.status, t.due_date, t.completed_at, t.created_at,
                        p.name as project_name, p.color as project_color
        FROM tasks t
        LEFT JOIN projects p ON t.project_id = p.id
        WHERE t.status != 'cancelled'
          AND (
              date(t.due_date) = date(?)
              OR (t.status = 'completed' AND date(t.completed_at) = date(?))
              OR t.id IN (SELECT task_id FROM task_rollovers WHERE from_date = date(?))
              {pinned_clause}
          )
        ORDER BY CASE WHEN t.status = 'completed' THEN 1 ELSE 0 END ASC, t.priority_order ASC, t.id ASC
    """, tuple(params)).fetchall()

    today_iso = datetime.date.today().strftime("%Y-%m-%d")
    is_past_day = (d_str < today_iso)
    items: List[Dict[str, Any]] = []
    for row in rows:
        tid = int(row["id"])
        due_day = str(row["due_date"]).split("T")[0].split(" ")[0] if row["due_date"] else None
        comp_day = str(row["completed_at"]).split("T")[0].split(" ")[0] if row["completed_at"] else None
        created_day = str(row["created_at"]).split("T")[0].split(" ")[0] if row["created_at"] else None
        status_val = row["status"]
        is_pinned_undated = bool(due_day is None and tid in pinned_ids)

        is_completed_on_day = bool(
            status_val == "completed"
            and (
                comp_day == d_str
                or (comp_day is None and due_day == d_str)
                or (due_day == d_str and created_day is not None and created_day > d_str)
            )
        )
        completed_later = bool(
            comp_day is not None
            and comp_day > d_str
            and (created_day is None or created_day <= d_str)
        )
        is_rolled_over = bool(
            not is_completed_on_day
            and (
                tid in rollover_ids
                or completed_later
                or (is_past_day and (due_day == d_str or is_pinned_undated))
            )
        )

        if is_completed_on_day:
            day_status = "completed"
        elif tid in rollover_ids or (comp_day is not None and comp_day > d_str):
            day_status = "rolled_over"
        else:
            day_status = "pending"

        if is_pinned_undated:
            reason = "pinned_daily_order"
        elif tid in rollover_ids:
            reason = "rolled_over"
        elif due_day == d_str:
            reason = "scheduled"
        else:
            reason = "completed_on_day"

        items.append({
            "id": tid,
            "title": row["title"],
            "project_name": row["project_name"] or "General",
            "project_color": row["project_color"],
            "status": day_status,
            "reason": reason,
            "due_date": row["due_date"],
            "is_completed_on_day": is_completed_on_day,
            "is_rolled_over": is_rolled_over,
        })

    items.sort(key=lambda x: (1 if x["is_completed_on_day"] else 0, x["id"]))
    return items

def _compute_day_completion_metrics(conn: sqlite3.Connection, d_str: str):
    """
    Computes (completed_cnt, total_cnt, rolled_over_cnt, rate) for date d_str
    using get_day_completion_breakdown as the single source of truth.
    """
    items = get_day_completion_breakdown(conn, d_str)
    total_cnt = len(items)
    completed_cnt = sum(1 for it in items if it["is_completed_on_day"])
    rolled_over_cnt = sum(1 for it in items if it["is_rolled_over"])
    rate = min(100, round((completed_cnt / total_cnt) * 100)) if total_cnt > 0 else None
    return completed_cnt, total_cnt, rolled_over_cnt, rate

def capture_eod_snapshots(
    reference_date: Optional[datetime.date] = None,
    conn: Optional[sqlite3.Connection] = None,
    db_path: Optional[Path] = None
) -> int:
    """
    Automatically freezes pre-rollover completion snapshots in day_seals
    (is_eod_snapshot = 1) for past dates (< reference_date) within the last 45 days
    that have task, rollover, or daily_order activity and are not yet sealed or snapshotted.
    """
    today = reference_date or datetime.date.today()
    today_iso = today.strftime("%Y-%m-%d")
    cutoff_iso = (today - datetime.timedelta(days=45)).strftime("%Y-%m-%d")
    target_conn = conn or get_connection(db_path)

    date_rows = target_conn.execute("""
        SELECT DISTINCT d FROM (
            SELECT date(due_date) as d FROM tasks WHERE due_date IS NOT NULL
            UNION
            SELECT date(completed_at) as d FROM tasks WHERE completed_at IS NOT NULL
            UNION
            SELECT from_date as d FROM task_rollovers
            UNION
            SELECT date as d FROM daily_orders WHERE date IS NOT NULL
        )
        WHERE d IS NOT NULL AND d < ? AND d >= ?
    """, (today_iso, cutoff_iso)).fetchall()

    captured = 0
    with target_conn:
        for row in date_rows:
            d_str = row["d"]
            existing = target_conn.execute(
                "SELECT is_sealed, COALESCE(is_eod_snapshot, 0) as is_eod_snapshot FROM day_seals WHERE date = ?",
                (d_str,)
            ).fetchone()
            if existing and (existing["is_sealed"] or existing["is_eod_snapshot"]):
                continue

            completed_cnt, total_cnt, rolled_over_cnt, rate = _compute_day_completion_metrics(target_conn, d_str)
            if total_cnt == 0 and completed_cnt == 0:
                continue

            target_conn.execute("""
                INSERT INTO day_seals (
                    date, completion_rate, total_tasks, completed_tasks,
                    retro_notes, is_sealed, is_eod_snapshot, rolled_over_tasks
                )
                VALUES (?, ?, ?, ?, 'Auto-captured pre-rollover snapshot', 0, 1, ?)
                ON CONFLICT(date) DO UPDATE SET
                    completion_rate = excluded.completion_rate,
                    total_tasks = excluded.total_tasks,
                    completed_tasks = excluded.completed_tasks,
                    rolled_over_tasks = excluded.rolled_over_tasks,
                    is_eod_snapshot = 1
                WHERE day_seals.is_sealed = 0
            """, (d_str, rate if rate is not None else 0, total_cnt, completed_cnt, rolled_over_cnt))
            captured += 1
    return captured

def sync_daily_metrics(db_path: Optional[Path] = None, conn: Optional[sqlite3.Connection] = None) -> int:
    """
    Ensures daily productivity metrics (total scheduled, completed, rolled over, and completion rate)
    are tracked and stored in day_seals for all dates that have task, rollover, or daily_order activity.
    Days manually sealed (is_sealed = 1) or auto-snapshotted at EOD (is_eod_snapshot = 1)
    retain their frozen metrics.
    """
    target_conn = conn or get_connection(db_path)

    # 1. Identify all distinct calendar dates with task, rollover, or pinned daily_order activity
    date_rows = target_conn.execute("""
        SELECT DISTINCT date(due_date) as d FROM tasks WHERE due_date IS NOT NULL
        UNION
        SELECT DISTINCT date(completed_at) as d FROM tasks WHERE completed_at IS NOT NULL
        UNION
        SELECT DISTINCT date(created_at) as d FROM tasks WHERE created_at IS NOT NULL
        UNION
        SELECT DISTINCT from_date as d FROM task_rollovers
        UNION
        SELECT DISTINCT date as d FROM daily_orders WHERE date IS NOT NULL
    """).fetchall()

    dates = [r["d"] for r in date_rows if r["d"]]
    synced_count = 0

    with target_conn:
        for d_str in dates:
            # Preserve manually sealed days and frozen pre-rollover EOD snapshots
            existing = target_conn.execute(
                "SELECT is_sealed, COALESCE(is_eod_snapshot, 0) as is_eod_snapshot FROM day_seals WHERE date = ?",
                (d_str,)
            ).fetchone()
            if existing and (existing["is_sealed"] or existing["is_eod_snapshot"]):
                continue

            completed_cnt, total_cnt, rolled_over_cnt, rate = _compute_day_completion_metrics(target_conn, d_str)
            if total_cnt == 0 and completed_cnt == 0:
                continue

            target_conn.execute("""
                INSERT INTO day_seals (
                    date, completion_rate, total_tasks, completed_tasks,
                    retro_notes, is_sealed, is_eod_snapshot, rolled_over_tasks
                )
                VALUES (?, ?, ?, ?, 'Auto-tracked daily metrics', 0, 0, ?)
                ON CONFLICT(date) DO UPDATE SET
                    completion_rate = excluded.completion_rate,
                    total_tasks = excluded.total_tasks,
                    completed_tasks = excluded.completed_tasks,
                    rolled_over_tasks = excluded.rolled_over_tasks
                WHERE day_seals.is_sealed = 0 AND COALESCE(day_seals.is_eod_snapshot, 0) = 0
            """, (d_str, rate if rate is not None else 0, total_cnt, completed_cnt, rolled_over_cnt))
            synced_count += 1

        # Clean up any unsealed/non-snapshot rows where all tasks and rollovers were removed
        target_conn.execute("""
            DELETE FROM day_seals
            WHERE is_sealed = 0
              AND COALESCE(is_eod_snapshot, 0) = 0
              AND date NOT IN (
                  SELECT DISTINCT date(due_date) FROM tasks WHERE due_date IS NOT NULL
                  UNION
                  SELECT DISTINCT date(completed_at) FROM tasks WHERE completed_at IS NOT NULL
                  UNION
                  SELECT DISTINCT date(created_at) FROM tasks WHERE created_at IS NOT NULL
                  UNION
                  SELECT DISTINCT from_date FROM task_rollovers
                  UNION
                  SELECT DISTINCT date FROM daily_orders WHERE date IS NOT NULL
              )
        """)

    return synced_count


# --- Horace Local LLM Chat Operations ---

def save_chat_message(role: str, content: str, model: Optional[str] = None, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Persists a chat turn into the persistent SQLite Horace chat log."""
    conn = get_connection(db_path)
    with conn:
        cursor = conn.execute(
            "INSERT INTO llm_chat_messages (role, content, model) VALUES (?, ?, ?)",
            (role, content, model)
        )
        row = conn.execute("SELECT * FROM llm_chat_messages WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)

def get_chat_history(limit: int = 60, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Retrieves recent chat history in chronological order."""
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT * FROM (SELECT * FROM llm_chat_messages ORDER BY id DESC LIMIT ?) ORDER BY id ASC",
        (limit,)
    ).fetchall()
    return [dict(r) for r in rows]

def clear_chat_history(db_path: Optional[Path] = None) -> None:
    """Clears all persistent Horace chat messages."""
    conn = get_connection(db_path)
    with conn:
        conn.execute("DELETE FROM llm_chat_messages")


# --- Focus Cockpit Telemetry & Weekly Hours Tracking ---

def log_focus_session(
    task_id: Optional[int] = None,
    task_title: str = "Deep Work Sprint",
    project_name: Optional[str] = None,
    duration_seconds: int = 0,
    target_seconds: int = 0,
    completed_task: bool = False,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
    db_path: Optional[Path] = None
) -> Dict[str, Any]:
    """Logs a completed focus period into focus_sessions."""
    if not task_title or not task_title.strip():
        task_title = "Deep Work Focus Session"
    if not project_name or not project_name.strip():
        project_name = "General"

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    start_str = started_at or now_str
    end_str = completed_at or now_str

    conn = get_connection(db_path)
    with conn:
        if task_id is not None:
            task_exists = conn.execute("SELECT 1 FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if not task_exists:
                task_id = None

        cursor = conn.execute("""
            INSERT INTO focus_sessions (
                task_id, task_title, project_name, duration_seconds, target_seconds, started_at, completed_at, completed_task
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            task_id,
            task_title.strip(),
            project_name.strip(),
            max(0, int(duration_seconds)),
            max(0, int(target_seconds)),
            start_str,
            end_str,
            1 if completed_task else 0
        ))
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM focus_sessions WHERE id = ?", (new_id,)).fetchone()
        res = dict(row)
        res["completed_task"] = bool(res.get("completed_task"))
        return res


def _compute_week_completion_summary(conn: sqlite3.Connection, week_monday: datetime.date, today_date: datetime.date) -> Dict[str, Any]:
    """Computes aggregated Monday-through-cutoff task completion metrics for a historical or current week."""
    completed = 0
    total = 0
    rolled_over = 0
    for i in range(7):
        d = week_monday + datetime.timedelta(days=i)
        if d > today_date:
            continue
        d_str = d.strftime("%Y-%m-%d")
        seal_row = conn.execute("""
            SELECT total_tasks, completed_tasks, is_sealed,
                   COALESCE(is_eod_snapshot, 0) as is_eod_snapshot,
                   COALESCE(rolled_over_tasks, 0) as rolled_over_tasks
            FROM day_seals
            WHERE date = ?
        """, (d_str,)).fetchone()
        if seal_row and (seal_row["is_sealed"] or (seal_row["is_eod_snapshot"] and d < today_date)):
            completed += int(seal_row["completed_tasks"] or 0)
            total += int(seal_row["total_tasks"] or 0)
            rolled_over += int(seal_row["rolled_over_tasks"] or 0)
        else:
            d_comp, d_tot, d_roll, _ = _compute_day_completion_metrics(conn, d_str)
            completed += d_comp
            total += d_tot
            rolled_over += d_roll
    rate = min(100, round((completed / total) * 100)) if total > 0 else None
    return {
        "completed": completed,
        "total": total,
        "rolled_over": rolled_over,
        "rate": rate,
    }

def get_focus_metrics(weeks: int = 4, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Aggregates focus telemetry: weekly hours, daily breakdown, past weeks history, and project attribution."""
    now = datetime.datetime.now()
    # Monday 00:00:00 of the current week
    this_monday = (now - datetime.timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    this_sunday = this_monday + datetime.timedelta(days=6, hours=23, minutes=59, seconds=59)

    last_monday = this_monday - datetime.timedelta(days=7)
    last_sunday = this_monday - datetime.timedelta(seconds=1)

    this_monday_str = this_monday.strftime("%Y-%m-%d 00:00:00")
    this_sunday_str = this_sunday.strftime("%Y-%m-%d 23:59:59")
    last_monday_str = last_monday.strftime("%Y-%m-%d 00:00:00")
    last_sunday_str = last_sunday.strftime("%Y-%m-%d 23:59:59")

    conn = get_connection(db_path)
    capture_eod_snapshots(reference_date=now.date(), conn=conn)
    with conn:
        # Current week rows
        this_week_rows = conn.execute("""
            SELECT id, task_id, task_title, project_name, duration_seconds, target_seconds, started_at, completed_at, completed_task
            FROM focus_sessions
            WHERE completed_at >= ? AND completed_at <= ?
            ORDER BY completed_at DESC, id DESC
        """, (this_monday_str, this_sunday_str)).fetchall()

        # Last week rows
        last_week_rows = conn.execute("""
            SELECT id, duration_seconds FROM focus_sessions
            WHERE completed_at >= ? AND completed_at <= ?
        """, (last_monday_str, last_sunday_str)).fetchall()

        this_week_secs = sum(int(r["duration_seconds"]) for r in this_week_rows)
        this_week_hours = round(this_week_secs / 3600.0, 1)
        this_week_sessions = len(this_week_rows)

        last_week_secs = sum(int(r["duration_seconds"]) for r in last_week_rows)
        last_week_hours = round(last_week_secs / 3600.0, 1)

        diff_secs = this_week_secs - last_week_secs
        diff_hours = round(diff_secs / 3600.0, 1)
        diff_pct = round((diff_secs / last_week_secs) * 100) if last_week_secs > 0 else (100 if this_week_secs > 0 else 0)

        # 7-day breakdown for this week (Mon to Sun)
        daily_breakdown = []
        for i in range(7):
            day_date = this_monday + datetime.timedelta(days=i)
            day_str = day_date.strftime("%Y-%m-%d")
            day_name = day_date.strftime("%a")
            day_rows = [r for r in this_week_rows if str(r["completed_at"]).startswith(day_str)]
            day_secs = sum(int(r["duration_seconds"]) for r in day_rows)
            daily_breakdown.append({
                "date": day_str,
                "day_name": day_name,
                "label": f"{day_name} ({day_date.strftime('%d %b')})",
                "seconds": day_secs,
                "hours": round(day_secs / 3600.0, 2),
                "sessions": len(day_rows),
                "is_today": day_date.date() == now.date()
            })

        # Project breakdown for this week
        proj_map: Dict[str, int] = {}
        for r in this_week_rows:
            p_name = r["project_name"] or "General"
            proj_map[p_name] = proj_map.get(p_name, 0) + int(r["duration_seconds"])

        project_breakdown = []
        for p_name, p_secs in sorted(proj_map.items(), key=lambda x: x[1], reverse=True):
            pct = round((p_secs / this_week_secs) * 100) if this_week_secs > 0 else 0
            project_breakdown.append({
                "project_name": p_name,
                "seconds": p_secs,
                "hours": round(p_secs / 3600.0, 1),
                "percentage": pct
            })

        # Past weeks historical comparison (up to `weeks` weeks)
        weekly_history = []
        for w in range(max(1, weeks)):
            w_mon = this_monday - datetime.timedelta(weeks=w)
            w_sun = w_mon + datetime.timedelta(days=6, hours=23, minutes=59, seconds=59)
            w_mon_str = w_mon.strftime("%Y-%m-%d 00:00:00")
            w_sun_str = w_sun.strftime("%Y-%m-%d 23:59:59")

            w_row = conn.execute("""
                SELECT COALESCE(SUM(duration_seconds), 0) as total_secs, COUNT(*) as count
                FROM focus_sessions
                WHERE completed_at >= ? AND completed_at <= ?
            """, (w_mon_str, w_sun_str)).fetchone()

            w_secs = int(w_row["total_secs"])
            w_count = int(w_row["count"])
            w_comp = _compute_week_completion_summary(conn, w_mon.date(), now.date())
            label = "This Week" if w == 0 else ("Last Week" if w == 1 else f"{w_mon.strftime('%d %b')} – {w_sun.strftime('%d %b')}")
            weekly_history.append({
                "week_index": w,
                "label": label,
                "range": f"{w_mon.strftime('%d %b')} – {w_sun.strftime('%d %b')}",
                "seconds": w_secs,
                "hours": round(w_secs / 3600.0, 1),
                "sessions": w_count,
                "task_completed": w_comp["completed"],
                "task_total": w_comp["total"],
                "task_rolled_over": w_comp["rolled_over"],
                "task_completion_rate": w_comp["rate"],
            })

        # All-time metrics
        all_time_row = conn.execute("SELECT COALESCE(SUM(duration_seconds), 0) as total_secs, COUNT(*) as count FROM focus_sessions").fetchone()
        all_time_secs = int(all_time_row["total_secs"])
        all_time_hours = round(all_time_secs / 3600.0, 1)
        all_time_sessions = int(all_time_row["count"])

        # Active days this week
        active_days = sum(1 for d in daily_breakdown if d["seconds"] > 0)
        daily_avg_hours = round((this_week_secs / active_days) / 3600.0, 1) if active_days > 0 else 0.0

        return {
            "this_week_seconds": this_week_secs,
            "this_week_hours": this_week_hours,
            "this_week_sessions": this_week_sessions,
            "last_week_seconds": last_week_secs,
            "last_week_hours": last_week_hours,
            "diff_hours": diff_hours,
            "diff_pct": diff_pct,
            "active_days": active_days,
            "daily_avg_hours": daily_avg_hours,
            "daily_breakdown": daily_breakdown,
            "project_breakdown": project_breakdown,
            "weekly_history": weekly_history,
            "all_time_hours": all_time_hours,
            "all_time_sessions": all_time_sessions
        }


def get_focus_sessions_history(limit: int = 50, offset: int = 0, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Retrieves recent focus session entries."""
    conn = get_connection(db_path)
    with conn:
        rows = conn.execute("""
            SELECT id, task_id, task_title, project_name, duration_seconds, target_seconds, started_at, completed_at, completed_task
            FROM focus_sessions
            ORDER BY completed_at DESC, id DESC
            LIMIT ? OFFSET ?
        """, (limit, offset)).fetchall()
        res_list = []
        for r in rows:
            d = dict(r)
            d["completed_task"] = bool(d.get("completed_task"))
            res_list.append(d)
        return res_list


# --- SUTD eDimension & Linked Apps Integration Helpers ---

EDIMENSION_PROVIDER = "edimension_ics"


def _normalize_feed_dict(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    for k in ("enabled", "auto_create_projects", "auto_reminders"):
        d[k] = bool(d.get(k))
    return d


def get_or_init_edimension_feed(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Fetches or initializes the singleton external_feeds config row for SUTD eDimension."""
    conn = get_connection(db_path)
    with conn:
        row = conn.execute(
            "SELECT * FROM external_feeds WHERE provider = ?",
            (EDIMENSION_PROVIDER,)
        ).fetchone()
        if row:
            if not row["ingest_token"]:
                tok = secrets.token_urlsafe(24)
                conn.execute(
                    "UPDATE external_feeds SET ingest_token = ?, updated_at = CURRENT_TIMESTAMP WHERE provider = ?",
                    (tok, EDIMENSION_PROVIDER)
                )
                row = conn.execute("SELECT * FROM external_feeds WHERE provider = ?", (EDIMENSION_PROVIDER,)).fetchone()
            return _normalize_feed_dict(row)

        token = secrets.token_urlsafe(24)
        conn.execute("""
            INSERT INTO external_feeds (provider, label, feed_url, ingest_token, enabled, auto_create_projects, auto_reminders, sync_interval_minutes)
            VALUES (?, 'SUTD eDimension', '', ?, 0, 1, 1, 30)
        """, (EDIMENSION_PROVIDER, token))
        row = conn.execute("SELECT * FROM external_feeds WHERE provider = ?", (EDIMENSION_PROVIDER,)).fetchone()
        return _normalize_feed_dict(row)


def save_edimension_feed_config(
    feed_url: Optional[str] = None,
    enabled: Optional[bool] = None,
    sync_interval_minutes: Optional[int] = None,
    auto_create_projects: Optional[bool] = None,
    auto_reminders: Optional[bool] = None,
    rotate_token: bool = False,
    db_path: Optional[Path] = None
) -> Dict[str, Any]:
    """Updates SUTD eDimension feed URL, polling interval, toggles, or scoped ingest bearer token."""
    current = get_or_init_edimension_feed(db_path=db_path)
    new_url = current["feed_url"] if feed_url is None else str(feed_url).strip()
    new_enabled = current["enabled"] if enabled is None else bool(enabled)
    if new_url == "" and enabled is None:
        new_enabled = False
    interval = current.get("sync_interval_minutes") or 30
    if sync_interval_minutes is not None:
        interval = max(5, min(1440, int(sync_interval_minutes)))
    new_auto_proj = current["auto_create_projects"] if auto_create_projects is None else bool(auto_create_projects)
    new_auto_rem = current["auto_reminders"] if auto_reminders is None else bool(auto_reminders)
    new_token = secrets.token_urlsafe(24) if rotate_token else current["ingest_token"]

    reset_cache = feed_url is not None and new_url != current["feed_url"]
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE external_feeds
            SET feed_url = ?, enabled = ?, sync_interval_minutes = ?,
                auto_create_projects = ?, auto_reminders = ?, ingest_token = ?,
                etag = CASE WHEN ? THEN '' ELSE etag END,
                last_modified = CASE WHEN ? THEN '' ELSE last_modified END,
                updated_at = CURRENT_TIMESTAMP
            WHERE provider = ?
        """, (
            new_url,
            1 if new_enabled else 0,
            interval,
            1 if new_auto_proj else 0,
            1 if new_auto_rem else 0,
            new_token,
            1 if reset_cache else 0,
            1 if reset_cache else 0,
            EDIMENSION_PROVIDER,
        ))
        row = conn.execute("SELECT * FROM external_feeds WHERE provider = ?", (EDIMENSION_PROVIDER,)).fetchone()
        return _normalize_feed_dict(row)


def update_edimension_sync_state(
    status: str,
    error: str = "",
    etag: Optional[str] = None,
    last_modified: Optional[str] = None,
    items_synced_count: Optional[int] = None,
    db_path: Optional[Path] = None
) -> Dict[str, Any]:
    """Updates last sync status, error string, HTTP cache headers, and item counter."""
    get_or_init_edimension_feed(db_path=db_path)
    conn = get_connection(db_path)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with conn:
        conn.execute("""
            UPDATE external_feeds
            SET last_status = ?,
                last_error = ?,
                etag = COALESCE(?, etag),
                last_modified = COALESCE(?, last_modified),
                items_synced_count = COALESCE(?, items_synced_count),
                last_synced_at = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE provider = ?
        """, (
            str(status or "ok"),
            str(error or ""),
            etag,
            last_modified,
            items_synced_count,
            now_str,
            EDIMENSION_PROVIDER,
        ))
        row = conn.execute("SELECT * FROM external_feeds WHERE provider = ?", (EDIMENSION_PROVIDER,)).fetchone()
        return _normalize_feed_dict(row)


def verify_edimension_ingest_token(token: str, db_path: Optional[Path] = None) -> bool:
    """Verifies a scoped browser companion/bookmarklet bearer token via constant-time comparison."""
    candidate = (token or "").strip()
    if not candidate:
        return False
    feed = get_or_init_edimension_feed(db_path=db_path)
    expected = (feed.get("ingest_token") or "").strip()
    if not expected:
        return False
    return secrets.compare_digest(candidate, expected)


def upsert_edimension_mapped_item(
    provider: str,
    external_uid: str,
    entity_type: str,
    title: str,
    due_or_start: str,
    end_time: Optional[str] = None,
    description: str = "",
    course_code: str = "",
    project_name: Optional[str] = None,
    source_url: str = "",
    auto_create_projects: bool = True,
    auto_reminders: bool = True,
    db_path: Optional[Path] = None
) -> Dict[str, Any]:
    """Idempotently creates or updates an imported eDimension task/event (and optional 24h pre-deadline reminder)."""
    uid = (external_uid or "").strip()
    if not uid:
        raise ValueError("external_uid is required")
    etype = "event" if entity_type == "event" else "task"
    clean_title = (title or "Untitled eDimension Item").strip()
    clean_desc = (description or "").strip()
    if source_url and source_url not in clean_desc:
        clean_desc = f"{clean_desc}\n\nSource: {source_url}".strip()

    project_id = None
    if auto_create_projects and project_name and str(project_name).strip():
        proj = get_or_create_project(str(project_name).strip(), category="School", db_path=db_path)
        project_id = proj["id"]

    conn = get_connection(db_path)
    with conn:
        existing = conn.execute("""
            SELECT * FROM external_item_map
            WHERE provider = ? AND external_uid = ? AND entity_type = ?
        """, (provider, uid, etype)).fetchone()

        action = "created"
        entity_id = None

        if existing:
            candidate_id = int(existing["entity_id"])
            if etype == "task":
                row = conn.execute("SELECT id, title, due_date, project_id FROM tasks WHERE id = ?", (candidate_id,)).fetchone()
                if row:
                    entity_id = int(row["id"])
                    changed = (
                        row["title"] != clean_title
                        or (row["due_date"] or "") != (due_or_start or "")
                        or (project_id is not None and row["project_id"] is None)
                    )
                    if changed:
                        conn.execute("""
                            UPDATE tasks
                            SET title = ?, due_date = ?, project_id = COALESCE(project_id, ?), description = CASE WHEN description = '' THEN ? ELSE description END
                            WHERE id = ?
                        """, (clean_title, due_or_start, project_id, clean_desc, entity_id))
                        action = "updated"
                    else:
                        action = "unchanged"
            else:
                row = conn.execute("SELECT id, title, start_time, end_time, project_id FROM events WHERE id = ?", (candidate_id,)).fetchone()
                if row:
                    entity_id = int(row["id"])
                    changed = (
                        row["title"] != clean_title
                        or (row["start_time"] or "") != (due_or_start or "")
                        or (row["end_time"] or "") != (end_time or "")
                        or (project_id is not None and row["project_id"] is None)
                    )
                    if changed:
                        conn.execute("""
                            UPDATE events
                            SET title = ?, start_time = ?, end_time = ?, project_id = COALESCE(project_id, ?)
                            WHERE id = ?
                        """, (clean_title, due_or_start, end_time, project_id, entity_id))
                        action = "updated"
                    else:
                        action = "unchanged"

            if entity_id is None:
                conn.execute("DELETE FROM external_item_map WHERE id = ?", (existing["id"],))

        if entity_id is None:
            if etype == "task":
                cur = conn.execute("""
                    INSERT INTO tasks (title, description, project_id, tier, due_date, due_date_raw, is_time_sensitive)
                    VALUES (?, ?, ?, 'focus', ?, ?, 1)
                """, (clean_title, clean_desc, project_id, due_or_start, due_or_start))
                entity_id = int(cur.lastrowid)
            else:
                cur = conn.execute("""
                    INSERT INTO events (title, description, project_id, start_time, end_time)
                    VALUES (?, ?, ?, ?, ?)
                """, (clean_title, clean_desc, project_id, due_or_start, end_time))
                entity_id = int(cur.lastrowid)

            conn.execute("""
                INSERT OR REPLACE INTO external_item_map (provider, external_uid, entity_type, entity_id, course_code, source_url, last_seen_due, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (provider, uid, etype, entity_id, course_code or "", source_url or "", due_or_start or ""))
        else:
            conn.execute("""
                UPDATE external_item_map
                SET course_code = ?, source_url = ?, last_seen_due = ?, updated_at = CURRENT_TIMESTAMP
                WHERE provider = ? AND external_uid = ? AND entity_type = ?
            """, (course_code or "", source_url or "", due_or_start or "", provider, uid, etype))

        # Auto-create/update a 24h pre-deadline reminder for future deadlines
        if etype == "task" and auto_reminders and due_or_start:
            try:
                due_date_part = str(due_or_start).split(" ")[0].split("T")[0]
                due_d = datetime.date.fromisoformat(due_date_part)
                rem_d = due_d - datetime.timedelta(days=1)
                today_d = datetime.date.today()
                if rem_d >= today_d:
                    rem_date_str = rem_d.isoformat()
                    rem_title = f"Due tomorrow: {clean_title}"
                    rem_map = conn.execute("""
                        SELECT entity_id FROM external_item_map
                        WHERE provider = ? AND external_uid = ? AND entity_type = 'reminder'
                    """, (provider, uid)).fetchone()
                    rem_exists = None
                    if rem_map:
                        rem_exists = conn.execute("SELECT id FROM reminders WHERE id = ?", (int(rem_map["entity_id"]),)).fetchone()
                    if rem_exists:
                        conn.execute(
                            "UPDATE reminders SET title = ?, reminder_date = ?, task_id = ? WHERE id = ?",
                            (rem_title, rem_date_str, entity_id, int(rem_exists["id"]))
                        )
                    else:
                        rcur = conn.execute("""
                            INSERT INTO reminders (title, details, task_id, reminder_date)
                            VALUES (?, ?, ?, ?)
                        """, (rem_title, f"24h eDimension deadline reminder ({due_or_start})", entity_id, rem_date_str))
                        conn.execute("""
                            INSERT OR REPLACE INTO external_item_map (provider, external_uid, entity_type, entity_id, course_code, source_url, last_seen_due, updated_at)
                            VALUES (?, ?, 'reminder', ?, ?, ?, ?, CURRENT_TIMESTAMP)
                        """, (provider, uid, int(rcur.lastrowid), course_code or "", source_url or "", rem_date_str))
            except Exception:
                pass

        return {"action": action, "entity_type": etype, "entity_id": entity_id, "project_id": project_id}


def upsert_edimension_course(
    course_key: str,
    course_code: str = "",
    course_name: str = "",
    term_name: str = "",
    is_active: bool = True,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Stores a normalized eDimension course strictly in `edimension_courses` (never touches PETTR `projects`)."""
    clean_key = (course_key or "").strip().lower()
    clean_name = re.sub(r"\s+", " ", (course_name or course_code or "").strip())
    clean_code = (course_code or "").strip().upper()
    clean_term = (term_name or "").strip()
    if not clean_key or not clean_name:
        return None

    conn = get_connection(db_path)
    with conn:
        existing = conn.execute("SELECT * FROM edimension_courses WHERE course_key = ?", (clean_key,)).fetchone()
        if existing:
            prev_name = (existing["course_name"] or "").strip()
            # Prefer a richer descriptive name over a bare code-only string
            best_name = prev_name
            if len(clean_name) > len(prev_name) or (prev_name == clean_code and clean_name != clean_code):
                best_name = clean_name
            conn.execute("""
                UPDATE edimension_courses
                SET course_code = CASE WHEN ? != '' THEN ? ELSE course_code END,
                    course_name = ?,
                    term_name = CASE WHEN ? != '' THEN ? ELSE term_name END,
                    is_active = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (clean_code, clean_code, best_name, clean_term, clean_term, 1 if is_active else 0, int(existing["id"])))
            row = conn.execute("SELECT * FROM edimension_courses WHERE id = ?", (int(existing["id"]),)).fetchone()
            return dict(row)

        cur = conn.execute("""
            INSERT INTO edimension_courses (course_key, course_code, course_name, term_name, is_active)
            VALUES (?, ?, ?, ?, ?)
        """, (clean_key, clean_code, clean_name, clean_term, 1 if is_active else 0))
        row = conn.execute("SELECT * FROM edimension_courses WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


def prune_stale_edimension_courses(active_keys: List[str], db_path: Optional[Path] = None) -> int:
    """Removes stale `edimension_courses` rows not in the fresh active list and not backing any upcoming item."""
    clean_keys = {str(k).strip().lower() for k in (active_keys or []) if str(k).strip()}
    if not clean_keys:
        return 0
    conn = get_connection(db_path)
    with conn:
        rows = conn.execute("SELECT id, course_key, course_code, course_name FROM edimension_courses").fetchall()
        delete_ids = []
        for r in rows:
            ck = (r["course_key"] or "").strip().lower()
            if ck in clean_keys:
                continue
            code = (r["course_code"] or "").strip()
            name = (r["course_name"] or "").strip()
            ref_item = conn.execute(
                "SELECT 1 FROM edimension_items WHERE (course_code != '' AND LOWER(course_code) = LOWER(?)) OR LOWER(project_name) = LOWER(?) LIMIT 1",
                (code or "__none__", name or "__none__"),
            ).fetchone()
            if not ref_item:
                delete_ids.append(int(r["id"]))
        if delete_ids:
            conn.execute(f"DELETE FROM edimension_courses WHERE id IN ({','.join('?' * len(delete_ids))})", delete_ids)
        return len(delete_ids)


def prune_stale_edimension_announcements(
    keep_uids: Optional[List[str]] = None,
    max_age_days: int = 90,
    db_path: Optional[Path] = None,
) -> int:
    """Removes ancient (> max_age_days) or stale unpromoted announcements after a fresh full sync."""
    conn = get_connection(db_path)
    cutoff_str = (datetime.date.today() - datetime.timedelta(days=max(1, int(max_age_days)))).isoformat()
    keep_set = {str(u).strip() for u in (keep_uids or []) if str(u).strip()}
    with conn:
        removed = 0
        cur_old = conn.execute("""
            DELETE FROM edimension_announcements
            WHERE promoted_entity_id IS NULL
              AND posted_at IS NOT NULL
              AND DATE(posted_at) < DATE(?)
        """, (cutoff_str,))
        removed += int(cur_old.rowcount or 0)
        if keep_set:
            rows = conn.execute(
                "SELECT id, external_uid FROM edimension_announcements WHERE promoted_entity_id IS NULL"
            ).fetchall()
            drop_ids = [int(r["id"]) for r in rows if (r["external_uid"] or "").strip() not in keep_set]
            if drop_ids:
                cur_drop = conn.execute(
                    f"DELETE FROM edimension_announcements WHERE id IN ({','.join('?' * len(drop_ids))})",
                    drop_ids,
                )
                removed += int(cur_drop.rowcount or 0)
        return removed


def clear_edimension_announcements(db_path: Optional[Path] = None) -> int:
    """Clears stored eDimension announcements cleanly."""
    conn = get_connection(db_path)
    with conn:
        cur = conn.execute("DELETE FROM edimension_announcements")
        return int(cur.rowcount or 0)


def upsert_edimension_announcement(
    external_uid: str,
    title: str,
    body: str = "",
    course_code: str = "",
    course_name: str = "",
    posted_at: Optional[str] = None,
    source_url: str = "",
    summary: str = "",
    extracted_due_date: Optional[str] = None,
    overwrite_posted_at: bool = False,
    db_path: Optional[Path] = None
) -> Dict[str, Any]:
    """Inserts or updates a Blackboard/eDimension course announcement while preserving read & promoted status (never fabricates now() as posted_at)."""
    uid = (external_uid or "").strip()
    if not uid:
        raise ValueError("external_uid is required")
    posted_clean = (posted_at or "").strip() or None

    conn = get_connection(db_path)
    clean_title = re.sub(r"\s+", " ", (title or "").strip())
    clean_code = (course_code or "").strip()
    clean_cname = re.sub(r"\s+", " ", (course_name or "").strip())
    with conn:
        existing = conn.execute("SELECT * FROM edimension_announcements WHERE external_uid = ?", (uid,)).fetchone()
        if not existing and clean_title:
            if clean_code:
                existing = conn.execute("""
                    SELECT * FROM edimension_announcements
                    WHERE LOWER(TRIM(course_code)) = LOWER(?) AND LOWER(TRIM(title)) = LOWER(?)
                    LIMIT 1
                """, (clean_code, clean_title)).fetchone()
            else:
                existing = conn.execute("""
                    SELECT * FROM edimension_announcements
                    WHERE LOWER(TRIM(title)) = LOWER(?) AND SUBSTR(TRIM(body), 1, 80) = SUBSTR(TRIM(?), 1, 80)
                    LIMIT 1
                """, (clean_title, body or "")).fetchone()
        if existing:
            if overwrite_posted_at:
                next_posted = posted_clean
            else:
                next_posted = posted_clean if posted_clean is not None else existing["posted_at"]
            conn.execute("""
                UPDATE edimension_announcements
                SET external_uid = ?,
                    course_code = CASE WHEN ? != '' THEN ? ELSE course_code END,
                    course_name = CASE WHEN ? != '' THEN ? ELSE course_name END,
                    title = ?, body = ?, summary = ?,
                    source_url = CASE WHEN ? != '' THEN ? ELSE source_url END,
                    posted_at = ?,
                    extracted_due_date = COALESCE(?, extracted_due_date)
                WHERE id = ?
            """, (uid, clean_code, clean_code, clean_cname, clean_cname, clean_title, body, summary, source_url, source_url, next_posted, extracted_due_date, int(existing["id"])))
            row = conn.execute("SELECT * FROM edimension_announcements WHERE id = ?", (int(existing["id"]),)).fetchone()
            d = dict(row)
            d["is_read"] = bool(d.get("is_read"))
            return {"action": "updated", "announcement": d}

        cur = conn.execute("""
            INSERT INTO edimension_announcements (
                external_uid, course_code, course_name, title, body, summary,
                source_url, posted_at, extracted_due_date, is_read
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
        """, (uid, clean_code, clean_cname, clean_title, body, summary, source_url, posted_clean, extracted_due_date))
        row = conn.execute("SELECT * FROM edimension_announcements WHERE id = ?", (cur.lastrowid,)).fetchone()
        d = dict(row)
        d["is_read"] = bool(d.get("is_read"))
        return {"action": "created", "announcement": d}


def get_edimension_announcements(include_read: bool = True, limit: int = 60, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Lists stored eDimension announcements strictly newest-first (undated entries placed after dated ones)."""
    conn = get_connection(db_path)
    where = "" if include_read else "WHERE is_read = 0"
    rows = conn.execute(f"""
        SELECT * FROM edimension_announcements
        {where}
        ORDER BY CASE WHEN posted_at IS NULL OR TRIM(posted_at) = '' THEN 1 ELSE 0 END ASC,
                 posted_at DESC,
                 is_read ASC,
                 id DESC
        LIMIT ?
    """, (max(1, int(limit)),)).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["is_read"] = bool(d.get("is_read"))
        out.append(d)
    return out


def mark_edimension_announcement_read(ann_id: int, is_read: bool = True, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    with conn:
        conn.execute("UPDATE edimension_announcements SET is_read = ? WHERE id = ?", (1 if is_read else 0, ann_id))
        row = conn.execute("SELECT * FROM edimension_announcements WHERE id = ?", (ann_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d["is_read"] = bool(d.get("is_read"))
        return d


def promote_edimension_announcement(ann_id: int, target_type: str = "task", db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Promotes an eDimension announcement into a PETTR Focus task or Reminder without auto-creating PETTR projects."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM edimension_announcements WHERE id = ?", (ann_id,)).fetchone()
    if not row:
        return None
    ann = dict(row)

    prefix = f"[{ann['course_code']}] " if ann.get("course_code") and ann["course_code"].lower() not in (ann["title"] or "").lower() else ""
    clean_title = f"{prefix}{ann['title']}".strip()
    due_val = ann.get("extracted_due_date") or datetime.datetime.now().strftime("%Y-%m-%d 23:59:00")

    ttype = "reminder" if target_type == "reminder" else "task"
    if ttype == "reminder":
        created = create_reminder(
            title=clean_title,
            details=(ann.get("summary") or ann.get("body") or "")[:500],
            reminder_date=str(due_val).split(" ")[0].split("T")[0],
            source_app="edimension",
            db_path=db_path
        )
    else:
        created = create_task(
            title=clean_title,
            description=(ann.get("body") or ann.get("summary") or "")[:1600],
            project_name=None,
            tier="focus",
            due_date=due_val,
            is_time_sensitive=True,
            db_path=db_path
        )

    with conn:
        conn.execute("""
            UPDATE edimension_announcements
            SET promoted_entity_type = ?, promoted_entity_id = ?, is_read = 1
            WHERE id = ?
        """, (ttype, int(created["id"]), ann_id))
        updated_ann = dict(conn.execute("SELECT * FROM edimension_announcements WHERE id = ?", (ann_id,)).fetchone())
        updated_ann["is_read"] = bool(updated_ann.get("is_read"))
    return {"announcement": updated_ann, "created": created, "target_type": ttype}


def _edimension_course_color(label: str) -> str:
    """Deterministic accent color from PROJECT_PALETTE for an eDimension course label."""
    seed = sum(ord(ch) for ch in (label or "SUTD"))
    return PROJECT_PALETTE[seed % len(PROJECT_PALETTE)]


def upsert_edimension_isolated_item(
    provider: str,
    external_uid: str,
    item_type: str,
    title: str,
    due_or_start: str,
    end_time: Optional[str] = None,
    description: str = "",
    course_code: str = "",
    project_name: Optional[str] = None,
    source_url: str = "",
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Stores or updates a synced eDimension calendar item strictly inside `edimension_items`.
    Never writes automatically to `tasks`, `events`, `reminders`, or `projects`.
    """
    uid = (external_uid or "").strip()
    if not uid:
        raise ValueError("external_uid is required")
    itype = "event" if item_type == "event" else "deadline"
    clean_title = (title or "Untitled eDimension Item").strip()
    clean_desc = (description or "").strip()
    if source_url and source_url not in clean_desc:
        clean_desc = f"{clean_desc}\n\nSource: {source_url}".strip()
    clean_proj = (project_name or "").strip()
    clean_code = (course_code or "").strip()
    clean_due = (due_or_start or "").strip()

    conn = get_connection(db_path)
    with conn:
        existing = conn.execute(
            "SELECT * FROM edimension_items WHERE provider = ? AND external_uid = ?",
            (provider, uid),
        ).fetchone()
        if existing:
            changed = (
                existing["item_type"] != itype
                or existing["title"] != clean_title
                or (existing["due_or_start"] or "") != clean_due
                or (existing["end_time"] or "") != (end_time or "")
                or (existing["course_code"] or "") != clean_code
                or (existing["project_name"] or "") != clean_proj
                or (existing["description"] or "") != clean_desc
            )
            if changed:
                conn.execute("""
                    UPDATE edimension_items
                    SET item_type = ?, title = ?, description = ?, course_code = ?,
                        project_name = ?, due_or_start = ?, end_time = ?, source_url = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (itype, clean_title, clean_desc, clean_code, clean_proj, clean_due, end_time, source_url or "", int(existing["id"])))
                action = "updated"
            else:
                action = "unchanged"
            return {"action": action, "item_id": int(existing["id"]), "item_type": itype}

        cur = conn.execute("""
            INSERT INTO edimension_items (
                provider, external_uid, item_type, title, description,
                course_code, project_name, due_or_start, end_time, source_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (provider, uid, itype, clean_title, clean_desc, clean_code, clean_proj, clean_due, end_time, source_url or ""))
        return {"action": "created", "item_id": int(cur.lastrowid), "item_type": itype}


def prune_past_edimension_items(cutoff_date_str: Optional[str] = None, db_path: Optional[Path] = None) -> int:
    """Removes unimported historical eDimension items strictly earlier than cutoff_date_str (default: today)."""
    cutoff = (cutoff_date_str or datetime.date.today().isoformat()).strip()
    conn = get_connection(db_path)
    with conn:
        cur = conn.execute("""
            DELETE FROM edimension_items
            WHERE DATE(due_or_start) < DATE(?)
              AND imported_entity_id IS NULL
        """, (cutoff,))
        return int(cur.rowcount or 0)


def pull_edimension_item_to_dashboard(
    item_id: int,
    target_tier: str = "focus",
    target_date: Optional[str] = None,
    pin_to_daily_order: bool = False,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """
    Explicitly pulls an isolated `edimension_items` entry into PETTR's Dashboard
    (`focus` task, `trivial` task, or `event`), optionally pinning it to Daily Priority Order.
    Avoids duplicates if the item was already pulled.
    """
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM edimension_items WHERE id = ?", (item_id,)).fetchone()
    if not row:
        return None
    item = dict(row)

    tier = (target_tier or "focus").strip().lower()
    if tier not in {"focus", "trivial", "event"}:
        tier = "focus"

    feed = get_or_init_edimension_feed(db_path=db_path)
    auto_rem = bool(feed.get("auto_reminders", True))
    course_tag = (item.get("course_code") or "").strip()
    course_label = (item.get("project_name") or course_tag or "").strip()

    entity_dict: Optional[Dict[str, Any]] = None
    entity_type = "event" if tier == "event" else "task"
    already_imported = False

    prev_type = item.get("imported_entity_type")
    prev_id = item.get("imported_entity_id")
    if prev_type and prev_id:
        if prev_type == "task" and entity_type == "task":
            existing_t = get_task_by_id(int(prev_id), db_path=db_path)
            if existing_t:
                already_imported = True
                if existing_t.get("tier") != tier:
                    with conn:
                        conn.execute("UPDATE tasks SET tier = ? WHERE id = ?", (tier, int(prev_id)))
                    existing_t = get_task_by_id(int(prev_id), db_path=db_path)
                entity_dict = existing_t
        elif prev_type == "event" and entity_type == "event":
            ev_row = conn.execute(
                "SELECT e.*, p.name as project_name, p.color as project_color FROM events e LEFT JOIN projects p ON e.project_id = p.id WHERE e.id = ?",
                (int(prev_id),),
            ).fetchone()
            if ev_row:
                already_imported = True
                entity_dict = dict(ev_row)

    if entity_dict is None:
        raw_title = (item.get("title") or "Untitled eDimension Item").strip()
        if course_tag and course_tag.lower() not in raw_title.lower():
            clean_title = f"[{course_tag}] {raw_title}"
        else:
            clean_title = raw_title
        clean_desc = (item.get("description") or "").strip()
        orig_due = item.get("due_or_start") or ""
        if entity_type == "event":
            entity_dict = create_event(
                title=clean_title,
                start_time=orig_due,
                end_time=item.get("end_time"),
                description=clean_desc,
                project_name=None,
                db_path=db_path,
            )
        else:
            eff_due = orig_due
            clean_target = (target_date or "").strip()
            if clean_target and orig_due:
                orig_day = str(orig_due).split(" ")[0].split("T")[0]
                if orig_day > clean_target:
                    time_part = str(orig_due).split(" ")[1] if " " in str(orig_due) else "23:59:00"
                    eff_due = f"{clean_target} {time_part}"
                    deadline_note = f"eDimension Deadline: {orig_due}"
                    if deadline_note not in clean_desc:
                        clean_desc = f"{deadline_note}\n{clean_desc}".strip()

            entity_dict = create_task(
                title=clean_title,
                description=clean_desc,
                project_name=None,
                tier=tier,
                due_date=eff_due,
                is_time_sensitive=True,
                course_id=item.get("course_id"),
                db_path=db_path,
            )
            if auto_rem and orig_due:
                try:
                    due_day_str = str(orig_due).split(" ")[0].split("T")[0]
                    due_d = datetime.date.fromisoformat(due_day_str)
                    rem_d = due_d - datetime.timedelta(days=1)
                    if rem_d >= datetime.date.today():
                        create_reminder(
                            title=f"Due tomorrow: {clean_title}",
                            details=f"24h eDimension deadline reminder ({orig_due})",
                            reminder_date=rem_d.isoformat(),
                            task_id=int(entity_dict["id"]),
                            source_app="edimension",
                            db_path=db_path,
                        )
                except Exception:
                    pass

        with conn:
            conn.execute("""
                UPDATE edimension_items
                SET imported_entity_type = ?, imported_entity_id = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (entity_type, int(entity_dict["id"]), item_id))

    if pin_to_daily_order and entity_dict:
        order_date = (target_date or "").strip() or datetime.date.today().isoformat()
        current_order = get_daily_order(order_date, db_path=db_path)
        ent_id = int(entity_dict["id"])
        exists_in_order = any(
            str(entry.get("id")) == str(ent_id) and (entry.get("type") or "task") == entity_type
            for entry in current_order
        )
        if not exists_in_order:
            new_entry: Dict[str, Any] = {
                "id": ent_id,
                "type": entity_type,
                "title": entity_dict.get("title") or item.get("title"),
                "project_name": None,
                "project_color": _edimension_course_color(course_label or ""),
            }
            if entity_type == "task":
                new_entry["tier"] = entity_dict.get("tier") or tier
                new_entry["due_date"] = entity_dict.get("due_date") or item.get("due_or_start")
                mil = format_military_time(new_entry["due_date"])
                new_entry["time"] = f"@ {mil}" if mil else ""
                new_entry["completed"] = (entity_dict.get("status") == "completed")
            else:
                new_entry["start_time"] = entity_dict.get("start_time") or item.get("due_or_start")
                smil = format_military_time(new_entry["start_time"])
                emil = format_military_time(entity_dict.get("end_time") or item.get("end_time"))
                new_entry["time"] = f"{smil} - {emil}" if (smil and emil) else smil
            current_order.append(new_entry)
            save_daily_order(order_date, current_order, db_path=db_path)

    updated_item = dict(conn.execute("SELECT * FROM edimension_items WHERE id = ?", (item_id,)).fetchone())
    updated_item["is_imported"] = bool(updated_item.get("imported_entity_id"))
    return {
        "item": updated_item,
        "created": entity_dict,
        "entity_type": entity_type,
        "already_imported": already_imported,
        "pinned_to_daily_order": bool(pin_to_daily_order),
    }


def _canonical_edimension_course(raw_code: str = "", raw_name: str = "") -> Tuple[str, str, str]:
    """
    Normalizes an eDimension course code/name into (course_key, course_code, clean_display_name)
    while filtering out Blackboard internal IDs (`_12345_1`), term stamps (`2026_T4_`), and section suffixes.
    """
    code_s = (raw_code or "").strip()
    name_s = re.sub(r"\s+", " ", (raw_name or "").strip())

    # Drop raw internal Blackboard IDs like `_12345_1`
    if re.fullmatch(r"_\d+_\d+", name_s):
        name_s = ""
    if re.fullmatch(r"_\d+_\d+", code_s):
        code_s = ""

    m_code = re.search(r"(?<![A-Za-z0-9])(\d{2}\.\d{3}[A-Z]?)(?![A-Za-z0-9])", f"{code_s} {name_s}", re.IGNORECASE)
    code = m_code.group(1).upper() if m_code else ""

    cleaned = name_s.replace("_", " ") if ("_" in name_s and len(name_s) < 64) else name_s
    # Strip academic year, term prefixes/suffixes, and section codes
    cleaned = re.sub(r"\[?\b(?:AY)?20\d{2}(?:[/\-]20?\d{2})?(?:[\s\-]*(?:T(?:erm)?|S(?:em(?:ester)?)?)\s*\d+|[\s\-]+(?:IAP|Summer))?\b\]?", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:Term|Trimester|Semester)\s*\d+\b", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[\[(]?\b(?:SC|LC|CC|[GSLC])\d{1,2}\b[\])]?", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[\[(]\s*[\])]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -:|/,_")

    if code:
        # Remove repeated code occurrences in name so we never produce "50.005 50.005 CSE"
        escaped = re.escape(code)
        without_code = re.sub(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", " ", cleaned, flags=re.IGNORECASE)
        without_code = re.sub(r"\s+", " ", without_code).strip(" -:|/,_")
        display = f"{code} {without_code}".strip() if without_code else code
        return code.lower(), code, display

    if not cleaned or cleaned.lower() in {"sutd", "sutd edimension", "edimension", "blackboard", "general"}:
        return "", "", ""
    return cleaned.lower(), "", cleaned


def list_courses(db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Lists active manually added & synced SUTD courses with optional assignment/task/project counts."""
    conn = get_connection(db_path)
    rows = conn.execute("""
        SELECT c.*,
               (SELECT COUNT(*) FROM edimension_items ei WHERE ei.course_id = c.id AND COALESCE(ei.is_dismissed, 0) = 0) AS items_count,
               (SELECT COUNT(*) FROM tasks t WHERE t.course_id = c.id AND t.status = 'pending') AS tasks_count,
               (SELECT COUNT(*) FROM projects p WHERE p.course_id = c.id AND p.status = 'active') AS projects_count
        FROM edimension_courses c
        WHERE c.is_active = 1
        ORDER BY COALESCE(c.is_manual, 0) DESC, c.course_code ASC, c.course_name ASC
    """).fetchall()
    out: List[Dict[str, Any]] = []
    for r in rows:
        d = dict(r)
        display = f"{d['course_code']} {d['course_name']}".strip() if d.get("course_code") and not (d.get("course_name") or "").lower().startswith((d.get("course_code") or "").lower()) else (d.get("course_name") or d.get("course_code") or "")
        d["display_name"] = display
        d["color"] = (d.get("color") or "").strip() or _edimension_course_color(display)
        d["is_manual"] = bool(d.get("is_manual"))
        out.append(d)
    return out


COURSE_COLOR_PALETTE: Tuple[str, ...] = (
    "#38bdf8", "#10b981", "#f59e0b", "#f43f5e",
    "#a855f7", "#3b82f6", "#84cc16", "#fb923c",
    "#ec4899", "#14b8a6", "#6366f1", "#ef4444",
    "#eab308", "#06b6d4", "#d946ef", "#22c55e",
)


def _normalize_hex_color(raw: Optional[str]) -> str:
    val = (raw or "").strip().lower()
    if re.fullmatch(r"#[0-9a-f]{3}", val):
        val = "#" + "".join(ch * 2 for ch in val[1:])
    return val


def _active_course_colors(conn: sqlite3.Connection, exclude_id: Optional[int] = None) -> set:
    if exclude_id is not None:
        rows = conn.execute(
            "SELECT color FROM edimension_courses WHERE is_active = 1 AND id != ?",
            (int(exclude_id),),
        ).fetchall()
    else:
        rows = conn.execute("SELECT color FROM edimension_courses WHERE is_active = 1").fetchall()
    return {_normalize_hex_color(r["color"]) for r in rows if (r["color"] or "").strip()}


def _pick_unused_course_color(conn: sqlite3.Connection, exclude_id: Optional[int] = None) -> str:
    used = _active_course_colors(conn, exclude_id=exclude_id)
    unused = [c for c in COURSE_COLOR_PALETTE if _normalize_hex_color(c) not in used]
    if unused:
        return random.choice(unused)
    import colorsys
    for _ in range(48):
        hue = random.random()
        r, g, b = colorsys.hls_to_rgb(hue, 0.58, 0.78)
        cand = f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"
        if cand not in used:
            return cand
    return f"#{random.randint(0x28, 0xee):02x}{random.randint(0x28, 0xee):02x}{random.randint(0x28, 0xee):02x}"


def create_course(
    course_code: str = "",
    course_name: str = "",
    term_name: str = "",
    color: str = "",
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Creates or reactivates a manual SUTD course with unique colour tags across active courses."""
    raw_code = (course_code or "").strip().upper()
    raw_name = re.sub(r"\s+", " ", (course_name or "").strip())
    if not raw_name and not raw_code:
        raise ValueError("Course code or name is required")
    ckey, norm_code, norm_display = _canonical_edimension_course(raw_code, raw_name or raw_code)
    final_code = norm_code or raw_code
    final_name = raw_name or norm_display or final_code
    if not ckey:
        ckey = (final_code or final_name).lower()

    conn = get_connection(db_path)
    existing = conn.execute("SELECT * FROM edimension_courses WHERE LOWER(course_key) = LOWER(?)", (ckey,)).fetchone()
    exclude_id = int(existing["id"]) if existing else None
    used_colors = _active_course_colors(conn, exclude_id=exclude_id)

    norm_req_color = _normalize_hex_color(color)
    if norm_req_color:
        if norm_req_color in used_colors:
            raise ValueError("Another course already uses that colour tag. Please choose a different colour.")
        final_color = norm_req_color
    else:
        final_color = _pick_unused_course_color(conn, exclude_id=exclude_id)

    with conn:
        if existing:
            conn.execute("""
                UPDATE edimension_courses
                SET course_code = COALESCE(NULLIF(?, ''), course_code),
                    course_name = ?,
                    term_name = COALESCE(NULLIF(?, ''), term_name),
                    color = ?,
                    is_manual = 1,
                    is_active = 1,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (final_code, final_name, (term_name or "").strip(), final_color, int(existing["id"])))
            cid = int(existing["id"])
        else:
            cur = conn.execute("""
                INSERT INTO edimension_courses (course_key, course_code, course_name, term_name, color, is_manual, is_active)
                VALUES (?, ?, ?, ?, ?, 1, 1)
            """, (ckey, final_code, final_name, (term_name or "").strip(), final_color))
            cid = int(cur.lastrowid)
    return next((c for c in list_courses(db_path=db_path) if int(c["id"]) == cid), {})


def update_course(
    course_id: int,
    course_code: Optional[str] = None,
    course_name: Optional[str] = None,
    term_name: Optional[str] = None,
    color: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM edimension_courses WHERE id = ?", (int(course_id),)).fetchone()
    if not row:
        return None
    new_code = row["course_code"] if course_code is None else str(course_code).strip().upper()
    new_name = row["course_name"] if course_name is None else str(course_name).strip()
    new_term = row["term_name"] if term_name is None else str(term_name).strip()
    if color is None:
        new_color = row["color"]
    else:
        norm_col = _normalize_hex_color(color)
        if not norm_col:
            new_color = _pick_unused_course_color(conn, exclude_id=int(course_id))
        else:
            used = _active_course_colors(conn, exclude_id=int(course_id))
            if norm_col in used:
                raise ValueError("Another course already uses that colour tag. Please choose a different colour.")
            new_color = norm_col
    with conn:
        conn.execute("""
            UPDATE edimension_courses
            SET course_code = ?, course_name = ?, term_name = ?, color = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_code, new_name or new_code or row["course_name"], new_term, new_color, int(course_id)))
    return next((c for c in list_courses(db_path=db_path) if int(c["id"]) == int(course_id)), None)


def delete_course(course_id: int, db_path: Optional[Path] = None) -> bool:
    conn = get_connection(db_path)
    with conn:
        conn.execute("UPDATE edimension_items SET course_id = NULL WHERE course_id = ?", (int(course_id),))
        conn.execute("UPDATE tasks SET course_id = NULL WHERE course_id = ?", (int(course_id),))
        conn.execute("UPDATE projects SET course_id = NULL WHERE course_id = ?", (int(course_id),))
        cur = conn.execute("DELETE FROM edimension_courses WHERE id = ?", (int(course_id),))
    return cur.rowcount > 0


def tag_edimension_item_course(
    item_id: int,
    course_id: Optional[int] = None,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Tags (or clears) a manual Course on an upcoming eDimension assignment/class item."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM edimension_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    clean_cid = int(course_id) if (course_id is not None and int(course_id) > 0) else None
    if clean_cid is not None:
        c_row = conn.execute("SELECT * FROM edimension_courses WHERE id = ? AND is_active = 1", (clean_cid,)).fetchone()
        if not c_row:
            return None
    with conn:
        conn.execute(
            "UPDATE edimension_items SET course_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (clean_cid, int(item_id)),
        )
    updated = dict(conn.execute("SELECT * FROM edimension_items WHERE id = ?", (int(item_id),)).fetchone())
    return updated


def toggle_edimension_item_complete(
    item_id: int,
    completed: Optional[bool] = None,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Marks an eDimension assignment/class complete or pending directly in Upcoming & syncs linked task if any."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM edimension_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    cur_done = bool(row["is_completed"]) if "is_completed" in row.keys() else False
    next_done = (not cur_done) if completed is None else bool(completed)
    with conn:
        if next_done:
            conn.execute(
                "UPDATE edimension_items SET is_completed = 1, completed_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (int(item_id),),
            )
        else:
            conn.execute(
                "UPDATE edimension_items SET is_completed = 0, completed_at = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (int(item_id),),
            )
        if row["imported_entity_type"] == "task" and row["imported_entity_id"]:
            conn.execute(
                """
                UPDATE tasks
                SET status = ?, completed_at = CASE WHEN ? = 'completed' THEN CURRENT_TIMESTAMP ELSE NULL END
                WHERE id = ?
                """,
                ("completed" if next_done else "pending", "completed" if next_done else "pending", int(row["imported_entity_id"])),
            )
    updated = dict(conn.execute("SELECT * FROM edimension_items WHERE id = ?", (int(item_id),)).fetchone())
    updated["is_completed"] = bool(updated.get("is_completed"))
    return updated


def dismiss_edimension_item(
    item_id: int,
    dismissed: bool = True,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Dismisses an irrelevant eDimension assignment (or restores it from Archive)."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM edimension_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    with conn:
        if dismissed:
            conn.execute(
                "UPDATE edimension_items SET is_dismissed = 1, dismissed_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (int(item_id),),
            )
        else:
            conn.execute(
                "UPDATE edimension_items SET is_dismissed = 0, dismissed_at = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (int(item_id),),
            )
    updated = dict(conn.execute("SELECT * FROM edimension_items WHERE id = ?", (int(item_id),)).fetchone())
    updated["is_dismissed"] = bool(updated.get("is_dismissed"))
    return updated


def get_edimension_overview(db_path: Optional[Path] = None, window_days: int = 14) -> Dict[str, Any]:
    """
    Aggregates isolated SUTD eDimension feed config, strictly date-bounded upcoming school
    deadlines & classes (`today <= date <= today + window_days` for Next 14 days, plus
    `all_upcoming_items` for future weeks), announcements, normalized eDimension courses,
    and user-managed courses (completely decoupled from PETTR `projects`).
    """
    feed = get_or_init_edimension_feed(db_path=db_path)
    conn = get_connection(db_path)
    today = datetime.date.today()
    today_str = today.isoformat()
    safe_window = max(1, int(window_days))

    manual_courses = list_courses(db_path=db_path)

    raw_rows = conn.execute("""
        SELECT ei.*,
               t.id AS live_task_id, t.tier AS live_task_tier, t.status AS live_task_status,
               e.id AS live_event_id, e.status AS live_event_status,
               c.id AS tagged_course_id, c.course_code AS tagged_course_code,
               c.course_name AS tagged_course_name, c.color AS tagged_course_color
        FROM edimension_items ei
        LEFT JOIN tasks t ON ei.imported_entity_type = 'task' AND ei.imported_entity_id = t.id
        LEFT JOIN events e ON ei.imported_entity_type = 'event' AND ei.imported_entity_id = e.id
        LEFT JOIN edimension_courses c ON ei.course_id = c.id
        WHERE COALESCE(ei.is_dismissed, 0) = 0
          AND ei.due_or_start IS NOT NULL
          AND TRIM(ei.due_or_start) != ''
          AND DATE(ei.due_or_start) >= DATE(?)
        ORDER BY ei.due_or_start ASC, ei.id ASC
    """, (today_str,)).fetchall()

    upcoming_deadlines: List[Dict[str, Any]] = []
    upcoming_classes: List[Dict[str, Any]] = []
    all_upcoming_items: List[Dict[str, Any]] = []

    course_map: Dict[str, Dict[str, Any]] = {}

    def _ensure_course_entry(raw_name: str = "", raw_code: str = "", term_name: str = "", custom_color: str = "") -> Optional[Dict[str, Any]]:
        ckey, ccode, cdisplay = _canonical_edimension_course(raw_code, raw_name)
        if not ckey:
            return None
        if ckey not in course_map:
            course_map[ckey] = {
                "key": ckey,
                "name": cdisplay,
                "course_code": ccode,
                "term_name": term_name or "",
                "color": (custom_color or "").strip() or _edimension_course_color(cdisplay),
                "category": "School",
                "pending_tasks": 0,
                "upcoming_items": 0,
                "unread_announcements": 0,
                "total_announcements": 0,
            }
        else:
            existing = course_map[ckey]
            prev_name = existing["name"]
            if len(cdisplay) > len(prev_name) or (prev_name == existing["course_code"] and cdisplay != existing["course_code"]):
                existing["name"] = cdisplay
                if not custom_color:
                    existing["color"] = _edimension_course_color(cdisplay)
            if custom_color:
                existing["color"] = custom_color
            if ccode and not existing.get("course_code"):
                existing["course_code"] = ccode
            if term_name and not existing.get("term_name"):
                existing["term_name"] = term_name
        return course_map[ckey]

    for sc in manual_courses:
        _ensure_course_entry(sc["course_name"], sc["course_code"], sc.get("term_name") or "", sc.get("color") or "")

    for r in raw_rows:
        d = dict(r)
        due_str = str(d.get("due_or_start") or "")
        due_day_str = due_str.split(" ")[0].split("T")[0]
        try:
            due_d = datetime.date.fromisoformat(due_day_str)
            days_until = (due_d - today).days
        except Exception:
            continue
        if days_until < 0:
            continue

        live_id = None
        if d.get("imported_entity_type") == "task" and d.get("live_task_id"):
            live_id = int(d["live_task_id"])
        elif d.get("imported_entity_type") == "event" and d.get("live_event_id"):
            live_id = int(d["live_event_id"])
        d["is_imported"] = bool(live_id)
        if not d["is_imported"]:
            d["imported_entity_type"] = None
            d["imported_entity_id"] = None

        if d.get("tagged_course_id"):
            c_entry = _ensure_course_entry(
                d.get("tagged_course_name") or "",
                d.get("tagged_course_code") or "",
                custom_color=d.get("tagged_course_color") or "",
            )
            d["course_id"] = int(d["tagged_course_id"])
            if c_entry is not None:
                c_entry["upcoming_items"] += 1
                if d["item_type"] == "deadline":
                    c_entry["pending_tasks"] += 1
                d["course_key"] = c_entry["key"]
                d["course_display"] = c_entry["name"]
                d["project_name"] = c_entry["name"]
                d["project_color"] = (d.get("tagged_course_color") or "").strip() or c_entry["color"]
        else:
            d["course_id"] = None
            c_entry = _ensure_course_entry(d.get("project_name") or "", d.get("course_code") or "")
            if c_entry is not None:
                c_entry["upcoming_items"] += 1
                if d["item_type"] == "deadline":
                    c_entry["pending_tasks"] += 1
                d["course_key"] = c_entry["key"]
                d["course_display"] = c_entry["name"]
                d["project_name"] = c_entry["name"]
                d["project_color"] = c_entry["color"]
            else:
                d["course_key"] = ""
                d["course_display"] = ""
                d["project_color"] = _edimension_course_color(d.get("title") or "")

        d["days_until"] = days_until
        d["within_14d"] = bool(0 <= days_until <= safe_window)
        d["is_synced"] = True
        task_done = d.get("imported_entity_type") == "task" and d.get("live_task_status") == "completed"
        d["is_completed"] = bool(d.get("is_completed")) or task_done
        d["completed_at"] = d.get("completed_at")

        if d["item_type"] == "event":
            d["start_time"] = d["due_or_start"]
            d["start_time_military"] = format_military_time(d.get("due_or_start"))
            d["end_time_military"] = format_military_time(d.get("end_time"))
            if d["within_14d"]:
                upcoming_classes.append(d)
        else:
            d["due_date"] = d["due_or_start"]
            d["due_time_military"] = format_military_time(d.get("due_or_start"))
            if d["within_14d"]:
                upcoming_deadlines.append(d)

        all_upcoming_items.append(d)

    announcements = get_edimension_announcements(include_read=True, limit=60, db_path=db_path)
    unread_count = 0
    for a in announcements:
        is_unr = not a.get("is_read")
        if is_unr:
            unread_count += 1
        ce = _ensure_course_entry(a.get("course_name") or "", a.get("course_code") or "")
        if ce is not None:
            ce["total_announcements"] += 1
            if is_unr:
                ce["unread_announcements"] += 1
            a["course_key"] = ce["key"]
            a["course_display"] = ce["name"]
            a["course_color"] = ce["color"]
        else:
            a["course_key"] = ""
            a["course_display"] = a.get("course_name") or a.get("course_code") or "eDimension"
            a["course_color"] = _edimension_course_color(a["course_display"])

    # Resolve course names across upcoming items ONLY if not explicitly tagged by user to a manual course
    for it in all_upcoming_items:
        if not it.get("course_id") and it.get("course_key") and it["course_key"] in course_map:
            it["course_display"] = course_map[it["course_key"]]["name"]
            it["project_name"] = course_map[it["course_key"]]["name"]

    courses = sorted(course_map.values(), key=lambda c: c["name"].lower())
    later_count = sum(1 for x in all_upcoming_items if not x.get("within_14d"))
    unimported_upcoming = sum(1 for x in upcoming_deadlines + upcoming_classes if not x.get("is_imported"))

    # Compute timezone-safe next refresh countdown in seconds from host clock
    next_refresh_seconds = None
    if feed.get("enabled") and (feed.get("feed_url") or "").strip():
        interval_mins = max(5, int(feed.get("sync_interval_minutes") or 30))
        last_raw = feed.get("last_synced_at")
        if last_raw:
            try:
                last_dt = datetime.datetime.fromisoformat(str(last_raw).replace("T", " ").split(".")[0])
                elapsed_s = (datetime.datetime.now() - last_dt).total_seconds()
                next_refresh_seconds = max(0, int(interval_mins * 60 - elapsed_s))
            except Exception:
                next_refresh_seconds = interval_mins * 60
        else:
            next_refresh_seconds = interval_mins * 60
    feed = dict(feed)
    feed["next_refresh_seconds"] = next_refresh_seconds

    return {
        "feed": feed,
        "counts": {
            "deadlines": len(upcoming_deadlines),
            "classes": len(upcoming_classes),
            "later": later_count,
            "all_upcoming": len(all_upcoming_items),
            "unimported_upcoming": unimported_upcoming,
            "unread_announcements": unread_count,
            "total_announcements": len(announcements),
            "courses": len(courses),
        },
        "upcoming_deadlines": upcoming_deadlines,
        "upcoming_classes": upcoming_classes,
        "all_upcoming_items": all_upcoming_items,
        "announcements": announcements,
        "courses": courses,
        "manual_courses": manual_courses,
    }


def purge_edimension_data(include_entities: bool = False, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Disables eDimension polling and optionally purges isolated eDimension items, courses, and announcements."""
    conn = get_connection(db_path)
    deleted_items = 0
    deleted_tasks = 0
    deleted_events = 0
    deleted_announcements = 0
    with conn:
        if include_entities:
            deleted_items = conn.execute("DELETE FROM edimension_items").rowcount
            conn.execute("DELETE FROM edimension_courses")
            maps = conn.execute("SELECT entity_type, entity_id FROM external_item_map WHERE provider = ?", (EDIMENSION_PROVIDER,)).fetchall()
            task_ids = [int(m["entity_id"]) for m in maps if m["entity_type"] == "task"]
            event_ids = [int(m["entity_id"]) for m in maps if m["entity_type"] == "event"]
            rem_ids = [int(m["entity_id"]) for m in maps if m["entity_type"] == "reminder"]
            if rem_ids:
                conn.execute(f"DELETE FROM reminders WHERE id IN ({','.join('?' * len(rem_ids))})", rem_ids)
            if task_ids:
                cur = conn.execute(f"DELETE FROM tasks WHERE id IN ({','.join('?' * len(task_ids))})", task_ids)
                deleted_tasks = cur.rowcount
            if event_ids:
                cur = conn.execute(f"DELETE FROM events WHERE id IN ({','.join('?' * len(event_ids))})", event_ids)
                deleted_events = cur.rowcount
            conn.execute("DELETE FROM external_item_map WHERE provider = ?", (EDIMENSION_PROVIDER,))
            deleted_announcements = conn.execute("DELETE FROM edimension_announcements").rowcount

        conn.execute("""
            UPDATE external_feeds
            SET feed_url = '', enabled = 0, etag = '', last_modified = '', last_status = 'idle',
                last_error = '', items_synced_count = CASE WHEN ? THEN 0 ELSE items_synced_count END,
                updated_at = CURRENT_TIMESTAMP
            WHERE provider = ?
        """, (1 if include_entities else 0, EDIMENSION_PROVIDER))

    return {
        "ok": True,
        "purged_entities": bool(include_entities),
        "deleted_items": deleted_items,
        "deleted_tasks": deleted_tasks,
        "deleted_events": deleted_events,
        "deleted_announcements": deleted_announcements,
    }


def _get_webview_key_path() -> Path:
    cfg_dir = Path(os.environ.get("PETTR_CONFIG_DIR", Path(__file__).resolve().parent.parent / "config"))
    return cfg_dir / ".webview_key"


def _get_webview_fernet():
    """Returns a host-local Fernet cipher stored under PETTR_CONFIG_DIR/.webview_key (excluded from backups & git)."""
    from cryptography.fernet import Fernet
    key_path = _get_webview_key_path()
    key_path.parent.mkdir(parents=True, exist_ok=True)
    if key_path.exists():
        raw = key_path.read_bytes().strip()
    else:
        raw = Fernet.generate_key()
        tmp_path = key_path.with_suffix(".tmp")
        tmp_path.write_bytes(raw)
        try:
            os.chmod(tmp_path, 0o600)
        except Exception:
            pass
        os.replace(tmp_path, key_path)
        try:
            os.chmod(key_path, 0o600)
        except Exception:
            pass
    return Fernet(raw)


def _mask_username(username: str) -> str:
    clean = (username or "").strip()
    if not clean:
        return ""
    if "@" in clean:
        local, domain = clean.split("@", 1)
        if len(local) <= 2:
            masked_local = local[0] + "*" * max(1, len(local) - 1)
        elif len(local) <= 4:
            masked_local = local[0] + "***" + local[-1]
        else:
            masked_local = local[:2] + "***" + local[-1]
        return f"{masked_local}@{domain}"
    if len(clean) <= 3:
        return clean[0] + "**"
    return clean[:2] + "***" + clean[-1]


def save_webview_credentials(provider: str, username: str, password: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Encrypts and persists embedded webview login credentials locally via Fernet."""
    prov = (provider or "edimension").strip().lower()
    clean_user = (username or "").strip()
    clean_pass = password or ""
    if not clean_user or not clean_pass:
        raise ValueError("Username and password are required")

    fernet = _get_webview_fernet()
    user_enc = fernet.encrypt(clean_user.encode("utf-8")).decode("ascii")
    pass_enc = fernet.encrypt(clean_pass.encode("utf-8")).decode("ascii")

    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            INSERT INTO webview_credentials (provider, username_enc, password_enc, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(provider) DO UPDATE SET
                username_enc = excluded.username_enc,
                password_enc = excluded.password_enc,
                updated_at = CURRENT_TIMESTAMP
        """, (prov, user_enc, pass_enc))
    return get_webview_credentials_status(prov, db_path=db_path)


def get_webview_credentials_status(provider: str = "edimension", db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Returns non-secret credential availability & masked username for UI telemetry."""
    prov = (provider or "edimension").strip().lower()
    conn = get_connection(db_path)
    row = conn.execute(
        "SELECT username_enc, updated_at FROM webview_credentials WHERE provider = ?",
        (prov,),
    ).fetchone()
    if not row:
        return {"has_credentials": False, "masked_username": "", "account_label": "", "updated_at": None}

    masked = "Saved account"
    account_label = ""
    try:
        plain_user = _get_webview_fernet().decrypt(row["username_enc"].encode("ascii")).decode("utf-8")
        masked = _mask_username(plain_user)
        account_label = plain_user
    except Exception:
        masked = "Saved account (key mismatch — please re-save)"
    return {
        "has_credentials": True,
        "masked_username": masked,
        "account_label": account_label,
        "updated_at": row["updated_at"],
    }


def get_decrypted_webview_credentials(provider: str = "edimension", db_path: Optional[Path] = None) -> Optional[Dict[str, str]]:
    """Decrypts webview login details strictly on-server for automated SSO autofill."""
    prov = (provider or "edimension").strip().lower()
    conn = get_connection(db_path)
    row = conn.execute(
        "SELECT username_enc, password_enc FROM webview_credentials WHERE provider = ?",
        (prov,),
    ).fetchone()
    if not row:
        return None
    fernet = _get_webview_fernet()
    username = fernet.decrypt(row["username_enc"].encode("ascii")).decode("utf-8")
    password = fernet.decrypt(row["password_enc"].encode("ascii")).decode("utf-8")
    return {"username": username, "password": password}


def delete_webview_credentials(provider: str = "edimension", db_path: Optional[Path] = None) -> bool:
    """Deletes stored encrypted webview credentials for a provider."""
    prov = (provider or "edimension").strip().lower()
    conn = get_connection(db_path)
    with conn:
        cur = conn.execute("DELETE FROM webview_credentials WHERE provider = ?", (prov,))
    return cur.rowcount > 0


# --- Phase 3: GitHub, Outlook & Gmail Isolated Integration Storage (Reminders Only) ---

PHASE3_PROVIDERS = ("github", "outlook", "gmail")
LINKED_PROVIDER_LABELS = {
    "github": "GitHub",
    "outlook": "Outlook",
    "gmail": "Gmail",
    "edimension": "eDimension",
}


def _compute_next_refresh_seconds(cfg_row: Dict[str, Any]) -> Optional[int]:
    if not cfg_row.get("enabled"):
        return None
    interval_mins = max(5, int(cfg_row.get("sync_interval_minutes") or 30))
    last_raw = cfg_row.get("last_synced_at")
    if not last_raw:
        return interval_mins * 60
    try:
        last_dt = datetime.datetime.fromisoformat(str(last_raw).replace("T", " ").split(".")[0])
        elapsed_s = (datetime.datetime.now() - last_dt).total_seconds()
        return max(0, int(interval_mins * 60 - elapsed_s))
    except Exception:
        return interval_mins * 60


def get_or_init_linked_config(provider: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    prov = (provider or "").strip().lower()
    if prov not in PHASE3_PROVIDERS:
        raise ValueError(f"Unsupported linked provider: {provider}")
    conn = get_connection(db_path)
    with conn:
        conn.execute("INSERT OR IGNORE INTO linked_app_configs (provider) VALUES (?)", (prov,))
    row = dict(conn.execute("SELECT * FROM linked_app_configs WHERE provider = ?", (prov,)).fetchone())
    try:
        row["extra"] = json.loads(row.get("extra_json") or "{}")
    except Exception:
        row["extra"] = {}
    row["enabled"] = bool(row.get("enabled"))
    row["auto_reminders"] = bool(row.get("auto_reminders"))
    row["next_refresh_seconds"] = _compute_next_refresh_seconds(row)
    return row


def save_linked_config(
    provider: str,
    enabled: Optional[bool] = None,
    auto_reminders: Optional[bool] = None,
    sync_interval_minutes: Optional[int] = None,
    extra: Optional[Dict[str, Any]] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    cur = get_or_init_linked_config(provider, db_path=db_path)
    prov = (provider or "").strip().lower()
    new_enabled = int(bool(cur["enabled"] if enabled is None else enabled))
    new_auto_rem = int(bool(cur["auto_reminders"] if auto_reminders is None else auto_reminders))
    new_interval = max(5, min(720, int(cur.get("sync_interval_minutes", 30) if sync_interval_minutes is None else sync_interval_minutes)))
    merged_extra = dict(cur.get("extra") or {})
    if isinstance(extra, dict):
        merged_extra.update(extra)

    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE linked_app_configs
            SET enabled = ?, auto_reminders = ?, sync_interval_minutes = ?, extra_json = ?, updated_at = CURRENT_TIMESTAMP
            WHERE provider = ?
        """, (new_enabled, new_auto_rem, new_interval, json.dumps(merged_extra), prov))
    return get_or_init_linked_config(prov, db_path=db_path)


def record_linked_sync_status(
    provider: str,
    status: str,
    error: str = "",
    items_count: Optional[int] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    prov = (provider or "").strip().lower()
    get_or_init_linked_config(prov, db_path=db_path)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE linked_app_configs
            SET last_status = ?, last_error = ?,
                items_count = COALESCE(?, items_count),
                last_synced_at = ?, updated_at = CURRENT_TIMESTAMP
            WHERE provider = ?
        """, (str(status or "ok"), str(error or ""), items_count, now_str, prov))
    return get_or_init_linked_config(prov, db_path=db_path)


def replace_linked_app_items(
    provider: str,
    items: List[Dict[str, Any]],
    replace_missing: bool = True,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Upserts synced items for a Phase 3 provider without creating any PETTR tasks.
    When replace_missing=False (e.g. Load More pagination), preserves earlier items in the feed.
    """
    prov = (provider or "").strip().lower()
    if prov not in PHASE3_PROVIDERS:
        raise ValueError(f"Unsupported linked provider: {provider}")
    conn = get_connection(db_path)
    seen_uids: List[str] = []
    upserted = 0
    with conn:
        for it in (items or []):
            uid = str(it.get("external_uid") or "").strip()
            title = str(it.get("title") or "").strip()
            if not uid or not title:
                continue
            seen_uids.append(uid)
            extra_val = it.get("extra") if isinstance(it.get("extra"), dict) else {}
            extra_json = json.dumps(extra_val) if extra_val else "{}"
            body_val = str(it.get("body_text") or "")
            conn.execute("""
                INSERT INTO linked_app_items (
                    provider, external_uid, category, title, subtitle, snippet, source_url,
                    occurred_at, is_priority, body_text, extra_json, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(provider, external_uid) DO UPDATE SET
                    category = excluded.category,
                    title = excluded.title,
                    subtitle = excluded.subtitle,
                    snippet = excluded.snippet,
                    source_url = excluded.source_url,
                    occurred_at = COALESCE(excluded.occurred_at, linked_app_items.occurred_at),
                    is_priority = excluded.is_priority,
                    body_text = CASE WHEN excluded.body_text != '' THEN excluded.body_text ELSE linked_app_items.body_text END,
                    extra_json = CASE WHEN excluded.extra_json != '{}' THEN excluded.extra_json ELSE linked_app_items.extra_json END,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                prov,
                uid[:240],
                str(it.get("category") or "general")[:48],
                title[:280],
                str(it.get("subtitle") or "")[:180],
                str(it.get("snippet") or "")[:400],
                str(it.get("source_url") or "")[:600],
                it.get("occurred_at"),
                1 if it.get("is_priority") else 0,
                body_val,
                extra_json,
            ))
            upserted += 1

        if replace_missing:
            if seen_uids:
                placeholders = ",".join("?" * len(seen_uids))
                conn.execute(
                    f"DELETE FROM linked_app_items WHERE provider = ? AND external_uid NOT IN ({placeholders})",
                    [prov, *seen_uids],
                )
            else:
                conn.execute("DELETE FROM linked_app_items WHERE provider = ?", (prov,))

    return {"ok": True, "count": upserted}


def get_linked_app_item(item_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM linked_app_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    d = dict(row)
    try:
        d["extra"] = json.loads(d.get("extra_json") or "{}")
    except Exception:
        d["extra"] = {}
    d["is_priority"] = bool(d.get("is_priority"))
    return d


def update_linked_item_body(item_id: int, body_text: str, db_path: Optional[Path] = None) -> None:
    conn = get_connection(db_path)
    with conn:
        conn.execute(
            "UPDATE linked_app_items SET body_text = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (str(body_text or ""), int(item_id)),
        )


def mark_linked_item_read(item_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Marks a synced Linked App item (e.g. Gmail email or GitHub notification) as read locally."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM linked_app_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    item = dict(row)
    prov = (item.get("provider") or "").strip().lower()
    cat = (item.get("category") or "").strip().lower()
    snippet = item.get("snippet") or ""
    is_priority = int(item.get("is_priority") or 0)

    try:
        extra = json.loads(item.get("extra_json") or "{}")
        if not isinstance(extra, dict):
            extra = {}
    except Exception:
        extra = {}

    extra["is_unread"] = False
    extra["read_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    if prov == "github" and cat == "notification":
        extra["is_read"] = True
        is_priority = 0

    new_cat = "inbox" if cat == "unread" else cat
    new_snippet = "Inbox thread" if snippet == "Unread in Inbox" else snippet

    with conn:
        conn.execute(
            """
            UPDATE linked_app_items
            SET category = ?, snippet = ?, is_priority = ?, extra_json = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_cat, new_snippet, is_priority, json.dumps(extra), int(item_id)),
        )
    return get_linked_app_item(item_id, db_path=db_path)


def unremind_linked_app_item(item_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Unchecks/clears an active PETTR Reminder linked to a Phase 3 item."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM linked_app_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    item = dict(row)
    rem_id = item.get("reminder_id")
    with conn:
        if rem_id:
            conn.execute("DELETE FROM reminders WHERE id = ?", (int(rem_id),))
        conn.execute(
            "UPDATE linked_app_items SET reminder_id = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (int(item_id),),
        )
    return {"ok": True, "item_id": int(item_id), "provider": item.get("provider"), "reminded": False}


def create_linked_app_reminder(
    item_id: int,
    reminder_date: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Optional[Dict[str, Any]]:
    """Creates a clearly labelled PETTR Reminder (NEVER a task) from a Phase 3 Linked App item."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM linked_app_items WHERE id = ?", (int(item_id),)).fetchone()
    if not row:
        return None
    item = dict(row)
    prov = (item.get("provider") or "").strip().lower()
    label = LINKED_PROVIDER_LABELS.get(prov, prov.title() or "Linked App")

    # Idempotency: reuse active reminder if already created for this external item
    if item.get("reminder_id"):
        existing_rem = conn.execute(
            "SELECT * FROM reminders WHERE id = ? AND is_done = 0",
            (int(item["reminder_id"]),),
        ).fetchone()
        if existing_rem:
            return {"reminder": dict(existing_rem), "already_reminded": True, "provider": prov}

    raw_title = (item.get("title") or "").strip()
    tag_prefix = f"[{label}]"
    labelled_title = raw_title if raw_title.lower().startswith(tag_prefix.lower()) else f"{tag_prefix} {raw_title}"

    detail_parts = []
    if item.get("subtitle"):
        detail_parts.append(str(item["subtitle"]).strip())
    if item.get("snippet"):
        detail_parts.append(str(item["snippet"]).strip()[:200])
    if item.get("source_url"):
        detail_parts.append(str(item["source_url"]).strip())
    details_str = " · ".join(p for p in detail_parts if p)[:500]

    rem = create_reminder(
        title=labelled_title[:240],
        details=details_str,
        reminder_date=reminder_date or datetime.date.today().isoformat(),
        source_app=prov,
        db_path=db_path,
    )
    with conn:
        conn.execute(
            "UPDATE linked_app_items SET reminder_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (int(rem["id"]), int(item_id)),
        )
    return {"reminder": rem, "already_reminded": False, "provider": prov}


def create_manual_linked_reminder(
    provider: str,
    title: str,
    details: str = "",
    reminder_date: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Creates a clearly labelled manual Reminder scoped to a Linked App (never a task)."""
    prov = (provider or "").strip().lower()
    if prov not in PHASE3_PROVIDERS:
        raise ValueError(f"Unsupported linked provider: {provider}")
    label = LINKED_PROVIDER_LABELS.get(prov, prov.title())
    clean_title = (title or "").strip()
    if not clean_title:
        raise ValueError("Reminder title is required")
    tag_prefix = f"[{label}]"
    labelled_title = clean_title if clean_title.lower().startswith(tag_prefix.lower()) else f"{tag_prefix} {clean_title}"
    return create_reminder(
        title=labelled_title[:240],
        details=(details or "").strip()[:500],
        reminder_date=reminder_date or datetime.date.today().isoformat(),
        source_app=prov,
        db_path=db_path,
    )


def get_linked_apps_overview(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Returns isolated Phase 3 status, counts, and items across GitHub, Outlook, and Gmail."""
    conn = get_connection(db_path)
    out: Dict[str, Any] = {}
    for prov in PHASE3_PROVIDERS:
        cfg = get_or_init_linked_config(prov, db_path=db_path)
        creds = get_webview_credentials_status(prov, db_path=db_path)
        rows = conn.execute("""
            SELECT li.id, li.provider, li.external_uid, li.category, li.title, li.subtitle,
                   li.snippet, li.source_url, li.occurred_at, li.is_priority, li.reminder_id,
                   li.updated_at, li.created_at,
                   COALESCE(li.extra_json, '{}') AS extra_json,
                   CASE WHEN LENGTH(COALESCE(li.body_text, '')) > 0 THEN 1 ELSE 0 END AS has_body,
                   CASE WHEN r.id IS NOT NULL AND r.is_done = 0 THEN 1 ELSE 0 END AS is_reminded
            FROM linked_app_items li
            LEFT JOIN reminders r ON li.reminder_id = r.id
            WHERE li.provider = ?
            ORDER BY CASE WHEN li.category = 'repo' THEN 1 ELSE 0 END ASC,
                     li.is_priority DESC,
                     COALESCE(li.occurred_at, li.updated_at) DESC,
                     li.id DESC
            LIMIT 120
        """, (prov,)).fetchall()
        items = []
        for r in rows:
            d = dict(r)
            try:
                d["extra"] = json.loads(d.pop("extra_json", "{}") or "{}")
            except Exception:
                d["extra"] = {}
            d["has_body"] = bool(d.get("has_body"))
            d["is_priority"] = bool(d.get("is_priority"))
            d["is_reminded"] = bool(d.get("is_reminded"))
            items.append(d)
        out[prov] = {
            "config": cfg,
            "credentials": creds,
            "counts": {
                "total": len(items),
                "priority": sum(1 for x in items if x["is_priority"]),
                "reminded": sum(1 for x in items if x["is_reminded"]),
            },
            "items": items,
        }
    return out


def disconnect_linked_provider(provider: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Clears encrypted credentials, synced items, and sync state for a Phase 3 provider."""
    prov = (provider or "").strip().lower()
    if prov not in PHASE3_PROVIDERS:
        raise ValueError(f"Unsupported linked provider: {provider}")
    delete_webview_credentials(prov, db_path=db_path)
    conn = get_connection(db_path)
    with conn:
        deleted_items = conn.execute("DELETE FROM linked_app_items WHERE provider = ?", (prov,)).rowcount
        conn.execute("""
            UPDATE linked_app_configs
            SET enabled = 0, auto_reminders = 0, last_status = 'idle', last_error = '',
                last_synced_at = NULL, items_count = 0, extra_json = '{}', updated_at = CURRENT_TIMESTAMP
            WHERE provider = ?
        """, (prov,))
    return {"ok": True, "provider": prov, "deleted_items": deleted_items}


# --- Timeline Google Calendar Sync Storage (Events ONLY, Never Tasks or Reminders) ---

def _sanitize_gcal_config_row(raw: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    row = dict(raw)
    try:
        cals = json.loads(row.get("calendars_json") or "[]")
        row["calendars"] = cals if isinstance(cals, list) else []
    except Exception:
        row["calendars"] = []
    row.pop("calendars_json", None)
    # Never return raw incremental sync_token or secret URL unnecessarily, expose booleans
    row["has_sync_token"] = bool((row.pop("sync_token", "") or "").strip())
    raw_ics = (row.get("ics_url") or "").strip()
    row["has_ics_url"] = bool(raw_ics)
    row["enabled"] = bool(row.get("enabled"))
    row["push_enabled"] = bool(row.get("push_enabled"))
    row["next_refresh_seconds"] = _compute_next_refresh_seconds(row)

    client_creds = get_webview_credentials_status("gcal_oauth_client", db_path=db_path)
    token_creds = get_webview_credentials_status("gcal_oauth_tokens", db_path=db_path)
    row["has_client_creds"] = bool(client_creds.get("has_credentials"))
    row["client_id_preview"] = client_creds.get("account_label") or client_creds.get("masked_username") or ""
    row["has_tokens"] = bool(token_creds.get("has_credentials"))
    if not row.get("account_email") and token_creds.get("account_label"):
        row["account_email"] = token_creds["account_label"]
    mode = (row.get("mode") or "oauth").strip().lower()
    row["mode"] = "ics" if mode == "ics" else "oauth"
    row["connected"] = bool(
        (row["mode"] == "oauth" and row["has_tokens"])
        or (row["mode"] == "ics" and row["has_ics_url"])
    )
    return row


def get_or_init_gcal_config(db_path: Optional[Path] = None, include_sync_token: bool = False) -> Dict[str, Any]:
    conn = get_connection(db_path)
    with conn:
        conn.execute("INSERT OR IGNORE INTO gcal_sync_config (id) VALUES (1)")
    row = dict(conn.execute("SELECT * FROM gcal_sync_config WHERE id = 1").fetchone())
    tok = row.get("sync_token") or ""
    out = _sanitize_gcal_config_row(row, db_path=db_path)
    if include_sync_token:
        out["sync_token"] = tok
    return out


def save_gcal_config(
    mode: Optional[str] = None,
    calendar_id: Optional[str] = None,
    calendar_name: Optional[str] = None,
    account_email: Optional[str] = None,
    ics_url: Optional[str] = None,
    sync_token: Optional[str] = None,
    enabled: Optional[bool] = None,
    push_enabled: Optional[bool] = None,
    sync_interval_minutes: Optional[int] = None,
    calendars: Optional[List[Dict[str, Any]]] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    conn = get_connection(db_path)
    with conn:
        conn.execute("INSERT OR IGNORE INTO gcal_sync_config (id) VALUES (1)")
        cur = dict(conn.execute("SELECT * FROM gcal_sync_config WHERE id = 1").fetchone())

        new_mode = cur.get("mode") or "oauth"
        if mode is not None:
            new_mode = "ics" if str(mode).strip().lower() == "ics" else "oauth"

        new_cal_id = cur.get("calendar_id") or "primary"
        if calendar_id is not None and str(calendar_id).strip():
            new_cal_id = str(calendar_id).strip()
            if new_cal_id != (cur.get("calendar_id") or ""):
                # Switching calendars resets incremental sync token
                sync_token = ""

        new_cal_name = cur.get("calendar_name") or "Primary" if calendar_name is None else str(calendar_name).strip()
        new_acct = cur.get("account_email") or "" if account_email is None else str(account_email).strip()
        new_ics = cur.get("ics_url") or "" if ics_url is None else str(ics_url).strip()
        new_tok = cur.get("sync_token") or "" if sync_token is None else str(sync_token).strip()
        new_enabled = int(bool(cur.get("enabled") if enabled is None else enabled))
        new_push = int(bool(cur.get("push_enabled", 1) if push_enabled is None else push_enabled))
        new_int = max(5, min(720, int(cur.get("sync_interval_minutes") or 15 if sync_interval_minutes is None else sync_interval_minutes)))
        new_cals_json = cur.get("calendars_json") or "[]" if calendars is None else json.dumps(calendars)

        conn.execute("""
            UPDATE gcal_sync_config
            SET mode = ?, calendar_id = ?, calendar_name = ?, account_email = ?, ics_url = ?,
                sync_token = ?, enabled = ?, push_enabled = ?, sync_interval_minutes = ?,
                calendars_json = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
        """, (new_mode, new_cal_id, new_cal_name, new_acct, new_ics, new_tok, new_enabled, new_push, new_int, new_cals_json))

    return get_or_init_gcal_config(db_path=db_path)


def record_gcal_sync_status(
    status: str,
    error: str = "",
    events_count: Optional[int] = None,
    sync_token: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    get_or_init_gcal_config(db_path=db_path)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection(db_path)
    with conn:
        if sync_token is not None:
            conn.execute("""
                UPDATE gcal_sync_config
                SET last_status = ?, last_error = ?,
                    events_synced_count = COALESCE(?, events_synced_count),
                    sync_token = ?, last_synced_at = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = 1
            """, (str(status or "ok"), str(error or ""), events_count, str(sync_token), now_str))
        else:
            conn.execute("""
                UPDATE gcal_sync_config
                SET last_status = ?, last_error = ?,
                    events_synced_count = COALESCE(?, events_synced_count),
                    last_synced_at = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = 1
            """, (str(status or "ok"), str(error or ""), events_count, now_str))
    return get_or_init_gcal_config(db_path=db_path)


def upsert_gcal_event_into_pettr(
    gcal_event_id: str,
    calendar_id: str,
    title: str,
    start_time: Optional[str],
    end_time: Optional[str] = None,
    description: str = "",
    etag: str = "",
    status: str = "scheduled",
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Inserts, updates, or removes a Google Calendar event strictly inside `events` (never tasks/reminders)."""
    gid = (gcal_event_id or "").strip()
    cal_id = (calendar_id or "primary").strip()
    if not gid:
        raise ValueError("gcal_event_id is required")

    conn = get_connection(db_path)
    existing = conn.execute(
        "SELECT * FROM events WHERE gcal_event_id = ? LIMIT 1",
        (gid,),
    ).fetchone()

    if (status or "").strip().lower() == "cancelled":
        if existing:
            with conn:
                conn.execute("DELETE FROM events WHERE id = ?", (int(existing["id"]),))
                remove_from_daily_order(int(existing["id"]), "event", db_path=db_path, conn=conn)
            return {"action": "deleted", "event_id": int(existing["id"])}
        return {"action": "ignored"}

    if not start_time:
        return {"action": "skipped"}

    clean_title = (title or "Untitled Google Event").strip()[:240]
    clean_desc = (description or "").strip()[:2000]
    clean_etag = (etag or "").strip()

    with conn:
        if existing:
            if (
                existing["title"] == clean_title
                and existing["start_time"] == start_time
                and (existing["end_time"] or None) == (end_time or None)
                and (existing["description"] or "") == clean_desc
                and (existing["gcal_etag"] or "") == clean_etag
            ):
                return {"action": "unchanged", "event_id": int(existing["id"])}
            conn.execute("""
                UPDATE events
                SET title = ?, description = ?, start_time = ?, end_time = ?,
                    gcal_calendar_id = ?, gcal_etag = ?,
                    sync_source = CASE WHEN COALESCE(sync_source, '') = '' THEN 'google_calendar' ELSE sync_source END
                WHERE id = ?
            """, (clean_title, clean_desc, start_time, end_time, cal_id, clean_etag, int(existing["id"])))
            return {"action": "updated", "event_id": int(existing["id"])}

        cur = conn.execute("""
            INSERT INTO events (title, description, start_time, end_time, status, gcal_event_id, gcal_calendar_id, gcal_etag, sync_source)
            VALUES (?, ?, ?, ?, 'scheduled', ?, ?, ?, 'google_calendar')
        """, (clean_title, clean_desc, start_time, end_time, gid, cal_id, clean_etag))
        return {"action": "created", "event_id": int(cur.lastrowid)}


def mark_event_gcal_link(
    event_id: int,
    gcal_event_id: str,
    calendar_id: str,
    etag: str = "",
    db_path: Optional[Path] = None,
) -> None:
    conn = get_connection(db_path)
    with conn:
        conn.execute("""
            UPDATE events
            SET gcal_event_id = ?, gcal_calendar_id = ?, gcal_etag = ?,
                sync_source = CASE WHEN COALESCE(sync_source, '') = '' THEN 'pettr' ELSE sync_source END
            WHERE id = ?
        """, (str(gcal_event_id or ""), str(calendar_id or "primary"), str(etag or ""), int(event_id)))


def list_unpushed_pettr_events(db_path: Optional[Path] = None, limit: int = 50) -> List[Dict[str, Any]]:
    """Lists recent/upcoming PETTR events not yet linked to a Google Calendar event ID."""
    cutoff = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    conn = get_connection(db_path)
    rows = conn.execute("""
        SELECT e.*, p.name AS project_name
        FROM events e
        LEFT JOIN projects p ON e.project_id = p.id
        WHERE COALESCE(e.status, 'scheduled') != 'cancelled'
          AND DATE(e.start_time) >= DATE(?)
          AND COALESCE(e.gcal_event_id, '') = ''
        ORDER BY e.start_time ASC
        LIMIT ?
    """, (cutoff, int(limit))).fetchall()
    return [dict(r) for r in rows]


def disconnect_gcal(purge_imported: bool = False, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Clears Google Calendar OAuth tokens, .ics URL, and optionally imported Google events."""
    delete_webview_credentials("gcal_oauth_tokens", db_path=db_path)
    delete_webview_credentials("gcal_oauth_client", db_path=db_path)
    conn = get_connection(db_path)
    deleted_events = 0
    with conn:
        if purge_imported:
            deleted_events = conn.execute("DELETE FROM events WHERE sync_source = 'google_calendar'").rowcount
        else:
            conn.execute("UPDATE events SET gcal_event_id = '', gcal_calendar_id = '', gcal_etag = '' WHERE COALESCE(gcal_event_id, '') != ''")
        conn.execute("""
            UPDATE gcal_sync_config
            SET calendar_id = 'primary', calendar_name = 'Primary', account_email = '',
                ics_url = '', sync_token = '', enabled = 0, last_status = 'idle',
                last_error = '', last_synced_at = NULL, events_synced_count = 0,
                calendars_json = '[]', updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
        """)
    return {"ok": True, "deleted_events": deleted_events}


# --- Linked Apps Google Drive Config Storage (Strict Credentials Isolation) ---

def _sanitize_gdrive_config_row(raw: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    row = dict(raw)
    try:
        recents = json.loads(row.pop("recent_files_json", "[]") or "[]")
        row["recent_files"] = recents if isinstance(recents, list) else []
    except Exception:
        row["recent_files"] = []

    client_creds = get_webview_credentials_status("gdrive_oauth_client", db_path=db_path)
    token_creds = get_webview_credentials_status("gdrive_oauth_tokens", db_path=db_path)
    gcal_client_creds = get_webview_credentials_status("gcal_oauth_client", db_path=db_path)

    row["has_client_creds"] = bool(client_creds.get("has_credentials"))
    row["client_id_masked"] = client_creds.get("masked_username") or ""
    row["has_tokens"] = bool(token_creds.get("has_credentials"))
    row["has_gcal_oauth_client"] = bool(gcal_client_creds.get("has_credentials"))
    if not row.get("account_email") and token_creds.get("account_label"):
        row["account_email"] = token_creds["account_label"]
    row["storage_used"] = int(row.get("storage_used") or 0)
    row["storage_limit"] = int(row.get("storage_limit") or 0)
    row["connected"] = bool(row["has_tokens"])
    return row


def get_or_init_gdrive_config(db_path: Optional[Path] = None) -> Dict[str, Any]:
    conn = get_connection(db_path)
    with conn:
        conn.execute("INSERT OR IGNORE INTO gdrive_config (id) VALUES (1)")
    row = dict(conn.execute("SELECT * FROM gdrive_config WHERE id = 1").fetchone())
    return _sanitize_gdrive_config_row(row, db_path=db_path)


def save_gdrive_config(
    account_email: Optional[str] = None,
    storage_used: Optional[int] = None,
    storage_limit: Optional[int] = None,
    recent_files: Optional[List[Dict[str, Any]]] = None,
    last_sync_at: Optional[str] = None,
    last_status: Optional[str] = None,
    last_error: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    conn = get_connection(db_path)
    with conn:
        conn.execute("INSERT OR IGNORE INTO gdrive_config (id) VALUES (1)")
        cur = dict(conn.execute("SELECT * FROM gdrive_config WHERE id = 1").fetchone())

        new_acct = cur.get("account_email") or "" if account_email is None else str(account_email).strip()
        new_used = int(cur.get("storage_used") or 0) if storage_used is None else max(0, int(storage_used))
        new_lim = int(cur.get("storage_limit") or 0) if storage_limit is None else max(0, int(storage_limit))
        new_recents = cur.get("recent_files_json") or "[]" if recent_files is None else json.dumps(recent_files[:10])
        new_sync = cur.get("last_sync_at") or "" if last_sync_at is None else str(last_sync_at).strip()
        new_st = cur.get("last_status") or "idle" if last_status is None else str(last_status).strip()
        new_err = cur.get("last_error") or "" if last_error is None else str(last_error).strip()[:320]

        conn.execute("""
            UPDATE gdrive_config
            SET account_email = ?, storage_used = ?, storage_limit = ?, recent_files_json = ?,
                last_sync_at = ?, last_status = ?, last_error = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
        """, (new_acct, new_used, new_lim, new_recents, new_sync, new_st, new_err))

    return get_or_init_gdrive_config(db_path=db_path)


def disconnect_gdrive(clear_client_creds: bool = False, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Clears Google Drive OAuth tokens (and optionally client credentials) and resets Drive config."""
    delete_webview_credentials("gdrive_oauth_tokens", db_path=db_path)
    if clear_client_creds:
        delete_webview_credentials("gdrive_oauth_client", db_path=db_path)
    conn = get_connection(db_path)
    with conn:
        conn.execute("INSERT OR IGNORE INTO gdrive_config (id) VALUES (1)")
        conn.execute("""
            UPDATE gdrive_config
            SET account_email = '', storage_used = 0, storage_limit = 0, recent_files_json = '[]',
                last_sync_at = '', last_status = 'idle', last_error = '', updated_at = CURRENT_TIMESTAMP
            WHERE id = 1
        """)
    return {"ok": True}
