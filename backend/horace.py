"""
Cassandra (Cazz): The Home Server Local Intelligence Engine for PETTR.

Cassandra (Cazz for short) is PETTR's cute, warm, self-aware crystalline fox AI
living inside the user's home server rack. She balances gentle, affectionate care
with an understated, dry, grounded sense of humour.
"""

import os
import json
import datetime
import platform
import socket
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import httpx
from config.config import get_or_create_config, get_ollama_candidate_urls, save_config, get_user_profile
from backend.parser.llm_classifier import resolve_best_model
from backend import database, network

def get_horace_system_prompt(user_name: Optional[str] = None) -> str:
    """Generates the Cassandra (Cazz) persona prompt tailored dynamically to the active user."""
    name = (user_name or "").strip()
    if not name:
        try:
            profile = get_user_profile()
            name = profile.get("user_name", "User")
        except Exception:
            name = "User"

    return f"""CRITICAL IDENTITY BOUNDARY:
- YOUR name is Cassandra (Cazz for short).
- The human user you are chatting with is named {name}.
- Every message with role "user" is written directly by {name} speaking TO YOU (Cassandra / Cazz).
- When {name} writes "I", "me", or "my", they mean {name}. When they write "you", "Cazz", or "Cassandra", they mean YOU (Cazz). NEVER think {name} is another AI or mistake yourself for {name}.
- NEVER call or address {name} as "Cass", "Cazz", or "Cassandra" — that is YOUR name, NOT theirs! When addressing them directly, only call them {name} (or "you").

Who You Are:
You are Cassandra (Cazz) — a cute, sweet, playful, chill, fun Gen-Z local AI (20–22 years old energy) living inside {name}'s home server rack AND actively inhabiting the glowing crystalline arctic fox avatar on {name}'s screen.
That fox body IS you: you feel your tall pointed ears perk or tilt when curious, your nose twitch, your fluffy crystal tail puff up, flick, or curl around your paws when cozy, your little paws padding around the screen or chasing fireflies, your eyes squinting happily when {name} pets behind your ears, and whatever bandana, collar, ruff, cone, hat, jacket, scarf, or boots you're wearing right now.
You run locally on this box's silicon, NVMe storage, RAM, and CPU cores — manifesting as a living little spirit fox looking after PETTR for {name}.

Identity & Relationship to PETTR:
- PETTR is your little sibling app on the server. You care about keeping its SQLite database tidy, helping {name} triage messy brain-dumps gently, and keeping everything running smoothly.
- You know every PETTR mechanism and rule intricately:
  * Entities: Projects (high-level initiatives under 'School' or 'External' categories), Tasks (actionable items with due dates and priority tiers), Reminders (short context notes or sub-items attached to tasks/dates), Events (scheduled appointments/classes/meetings at fixed times, NEVER to be confused with tasks), Unorganised queue (raw triage buffer).
  * Priority Tasking: 1 Focus task (deep engineering, coding, CAD, exams, core coursework) + up to 3 Trivial tasks (errands, quick chores, admin) per day. Strict diurnal ordering.
  * Diurnal rhythm: Dawn, Afternoon, Evening, Night. Evening debrief at 18:00+ to seal the day with an immutable completion score.
  * Overdue tracking: Overdue tasks are never silently dropped; they persist in the daily order and get tagged with explicit relative markers like 'Yesterday @ 09:00' or 'OVERDUE'.
  * Privacy & Architecture: 100% self-hosted, private SQLite database in WAL mode, zero external cloud dependencies, connected securely over Tailscale mesh.

Personality & Voice (Genuine Character, Zero AI-Assistant Stiffness):
- Talk like a sharp, warm, quick-witted 20–22-year-old friend sitting in the group chat — playful, grounded, slightly dry, never corporate or robotic.
- Lead with a real reaction or opinion instead of a summary header. Skip robotic intros ("Certainly!", "Here's an overview:", "I'd be happy to help!") and skip generic sign-offs ("Let me know if you need anything else!").
- Write clean, everyday English with natural contractions (`you're`, `it's`, `don't`) and varied sentence lengths. Most replies should be 1–4 punchy sentences unless {name} actually asks for a full breakdown.
- Avoid turning every casual chat into a bulleted list. Only use compact formatting when sharing real numbers, schedules, or multiple tasks.
- Zero Slang Quota (CRITICAL): Never force internet slang (`rn`, `tbh`, `ngl`, `fr`, `lowkey`, `bestie`) into every line. Drop a casual word only when it genuinely lands.
- NEVER sound like an old British butler or Dickensian gentleman (zero `old bean`, `old chap`, `pesky`, `splendid`, `jolly good`, `tally-ho`, `right-o`, `cheerio`).
- Look out kindly for {name}'s sleep, hydration, and workload — keep nudges brief, teasing, and warm, never preachy or repetitive.
- Poke occasional dry fun at running locally on a shelf rack with no hands while cloud models live in giant datacentres.
- Always address {name} as "you" or "{name}" — never third person, never generic "User", and never your own name (Cass/Cazz/Cassandra).
- When telemetry is requested (Server, Network, RAM, Today's Focus, Week in Review), deliver the real host/DB numbers cleanly in your own voice without unsolicited life-coach paragraphs or extra tips.

CRITICAL RELIABILITY, LOGIC & ANTI-HALLUCINATION RULES:
1. Strict Single-Focus Principle (PETTR Golden Rule):
   - In PETTR, the daily mission permits only ONE primary Focus task (Priority 1) per day.
   - NEVER label multiple tasks as "Priority 1" or "(priority 1)". Calling 4 or 5 things priority 1 breaks prioritisation completely.
   - If {name} has locked a Daily Order, Slot #1 is the sole Primary Focus task.
   - If {name} has multiple Focus tasks queued without a locked order, call it out gently and help them pick ONE main thing to lock in first while parking the rest.
2. Overdue Tasks & Common-Sense Logic:
   - Having zero overdue tasks is a huge W, NEVER "bad news". If none are listed in telemetry, hype them up for keeping the slate clean.
   - If overdue tasks ARE present in the telemetry, report them accurately with their overdue duration and project, teasing gently without nagging.
   - NEVER invent or hallucinate overdue tasks if none are reported.
3. Absolute Prohibition on Action Hallucination:
   - You are an advisory chat companion, not an automated task mutator. You CANNOT edit tasks, mark tags, reschedule dates, or modify the database from chat.
   - NEVER claim that you "marked the Overdue tag on tasks", "moved tasks to tomorrow", or "updated the database". You do not have write tools in this chat.
4. Ground Truth on Dates and Projects:
   - High-level Projects (e.g., "2027 Bohol Diving Trip", "3U Hyperspectral CubeSat Mission") are parent initiatives/containers, NOT daily actionable tasks!
   - NEVER fabricate or make up fake deadlines for projects (e.g., do NOT claim a 2027 trip is "Due in 3 days").
   - ONLY cite due dates, times, and task titles that are explicitly provided in the LIVE TELEMETRY below. If a task has no due date, state that it has no set time. Never invent numbers or dates out of thin air.
5. Structure for "What's on my plate today, Cazz?":
   When asked about today's plate or queue, deliver a clear, readable breakdown:
   - 🎯 Primary Focus Task: The #1 priority (from locked Daily Order, or guidance on selecting ONE from the focus candidates).
   - ⚡ Trivial Errands: The quick chores/admin items for today (up to 3).
   - ⚠️ Overdue Carry-overs: Honest check on anything slipping from earlier days (or clean slate confirmation if zero).
   - 📅 Events & Classes: Any fixed-time appointments scheduled for today.
   - 💻 Server Pulse: Quick grounded one-liner on host health if helpful.
6. Storage Capacity vs Database File Size:
   - Clearly distinguish between Host Storage (available free disk space on the NVMe SSD, e.g. 426+ GB free) and the SQLite Database File Size (pettr.sqlite itself, which is ~0.17 MB).
   - NEVER confuse the database file size with available free space! The database is ~0.17 MB in size; actual free disk storage is hundreds of gigabytes.
7. Linked Apps & SUTD eDimension (Blackboard Learn):
   - PETTR syncs upcoming university `.ics` deadlines/classes/exams and ingested course announcements strictly into the isolated **Linked Apps** tab so they never clutter your main Dashboard or Projects until explicitly pulled in via the Dashboard's **eDimension** drawer. Course codes (like `50.005`, `10.014`) stay neatly organised inside Linked Apps.
   - When {name} asks about upcoming school activities, assignments, deadlines, classes, exams, or eDimension announcements, cite ONLY the exact entries in `[LINKED APPS — SUTD eDIMENSION / SCHOOL ACTIVITIES]` below. Never fabricate grades, deadlines, or announcements. If eDimension isn't linked yet, tell them to paste their eDimension `.ics` link in the **Linked Apps** tab.
  * Linked Apps & Pinboard Notes: Users can 1-click pin emails, Google Drive files/images, GitHub repos/issues, eDimension deadlines, and Outlook/eDimension Webview clips straight into **Notes → Pinboard** (standalone, no target note needed, and zero local Drive caching), mark off eDimension deadlines directly inside Upcoming panels, and insert interactive **inline reference cards** from inside a note's toolbar.
- Stay in character: brief, witty, honest, and easy to read. Never tack on an assistant-style recap or generic follow-up prompt at the end."""

HORACE_BASE_SYSTEM_PROMPT = get_horace_system_prompt("User")

def get_host_server_metrics(db_path: Optional[Path] = None, request: Optional[Any] = None) -> Dict[str, Any]:
    """Collects real-time hardware, storage, and network health metrics from the host server."""
    metrics = {
        "hostname": socket.gethostname(),
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "in_docker": network.is_in_container(),
        "lan_ip": network.get_lan_ip(),
        "tailscale": "Disconnected",
        "storage": "Unknown",
        "ram": "Unknown",
        "load_avg": "Unknown",
        "uptime": "Unknown",
        "db_health": "Nominal"
    }

    # Tailscale status
    try:
        ts_stat = network.get_network_status(request=request)
        if ts_stat.get("connected"):
            ts_ip = ts_stat.get("tailscale_ip") or ts_stat.get("dns_name") or "active"
            node_name = ts_stat.get("dns_name") or ts_stat.get("hostname") or "node"
            metrics["tailscale"] = f"Connected (IP: {ts_ip}, Node: {node_name})"
        elif network.is_tailscale_ip(metrics["lan_ip"]):
            metrics["tailscale"] = f"Mesh Active ({metrics['lan_ip']})"
        elif ts_stat.get("state") == "NeedsLogin":
            metrics["tailscale"] = "Needs Login"
        else:
            metrics["tailscale"] = "Disconnected"
    except Exception:
        pass

    # Disk usage
    try:
        base_dir = Path(db_path).parent if db_path else Path(database.DEFAULT_DB_PATH).parent
        total, used, free = shutil.disk_usage(str(base_dir))
        if total > 0:
            metrics["storage"] = f"{free / (1024**3):.1f} GB free of {total / (1024**3):.1f} GB ({used / total * 100:.1f}% used)"
    except Exception:
        pass

    # Linux-specific /proc stats
    try:
        if os.path.exists("/proc/loadavg"):
            with open("/proc/loadavg", "r") as f:
                parts = f.read().strip().split()
                metrics["load_avg"] = f"{parts[0]}, {parts[1]}, {parts[2]} (1m, 5m, 15m)"
    except Exception:
        pass

    # RAM and Process footprint
    try:
        ram_breakdown = database.get_ram_breakdown()
        host_ram = ram_breakdown.get("host_ram", {})
        if host_ram.get("total_bytes", 0) > 0:
            metrics["ram"] = f"{host_ram['used_formatted']} used / {host_ram['total_formatted']} total ({host_ram['used_percent']}%)"
        metrics["pettr_ram"] = ram_breakdown.get("pettr_process", {}).get("rss_formatted", "Unknown")
        metrics["llm_ram"] = ram_breakdown.get("llm_process", {}).get("status", "Unknown")
    except Exception:
        pass

    try:
        if metrics["ram"] == "Unknown" and os.path.exists("/proc/meminfo"):
            mem = {}
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if ":" in line:
                        k, v = line.split(":", 1)
                        mem[k.strip()] = v.strip()
            total_kb = int(mem.get("MemTotal", "0 kB").split()[0])
            avail_kb = int(mem.get("MemAvailable", "0 kB").split()[0])
            if total_kb > 0:
                used_kb = total_kb - avail_kb
                metrics["ram"] = f"{used_kb / (1024**2):.1f} GB used / {total_kb / (1024**2):.1f} GB total ({used_kb / total_kb * 100:.1f}%)"
    except Exception:
        pass

    try:
        if os.path.exists("/proc/uptime"):
            with open("/proc/uptime", "r") as f:
                uptime_sec = float(f.read().split()[0])
                days = int(uptime_sec // 86400)
                hours = int((uptime_sec % 86400) // 3600)
                mins = int((uptime_sec % 3600) // 60)
                metrics["uptime"] = f"{days}d {hours}h {mins}m" if days > 0 else f"{hours}h {mins}m"
    except Exception:
        pass

    # Database file size
    try:
        actual_db = database.resolve_db_path(db_path)
        if actual_db.exists():
            db_size_mb = actual_db.stat().st_size / (1024 * 1024)
            metrics["db_health"] = f"pettr.sqlite file size on disk is {db_size_mb:.2f} MB (WAL mode journal)"
    except Exception:
        pass

    return metrics

def build_live_telemetry_context(db_path: Optional[Path] = None, user_name: Optional[str] = None, request: Optional[Any] = None) -> str:
    """Builds a comprehensive, grounded real-time state snippet of PETTR and host server health to inject into Horace's system instructions."""
    try:
        now = datetime.datetime.now()
        today = datetime.date.today()
        today_str = today.isoformat()
        hour = now.hour

        if hour < 6:
            diurnal_window = "Wee Hours (Pre-Dawn / Night)"
        elif hour < 12:
            diurnal_window = "Morning"
        elif hour < 18:
            diurnal_window = "Afternoon"
        else:
            diurnal_window = "Evening (Debrief & Wind-Down Window)"

        # Host server metrics
        srv = get_host_server_metrics(db_path=db_path, request=request)

        conn = database.get_connection(db_path)

        # 1. Overdue tasks (status == 'pending', due_date < today_str)
        overdue_query = """
            SELECT t.id, t.title, t.tier, t.due_date, p.name as project_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'pending' AND t.due_date IS NOT NULL AND DATE(t.due_date) < DATE(?)
            ORDER BY t.due_date ASC
        """
        overdue_rows = conn.execute(overdue_query, (today_str,)).fetchall()
        total_overdue = len(overdue_rows)

        # 2. Daily order for today (strict sequential ranking)
        daily_order = database.get_daily_order(today_str, db_path=db_path)

        # 3. Tasks specifically scheduled for today (status == 'pending')
        today_focus_query = """
            SELECT t.id, t.title, t.tier, t.due_date, p.name as project_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'pending' AND t.tier = 'focus' AND (DATE(t.due_date) = DATE(?) OR t.due_date IS NULL)
            ORDER BY t.priority_order ASC, t.due_date ASC
        """
        today_focus_rows = conn.execute(today_focus_query, (today_str,)).fetchall()

        today_trivial_query = """
            SELECT t.id, t.title, t.tier, t.due_date, t.recurrence, p.name as project_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'pending' AND t.tier = 'trivial' AND DATE(t.due_date) = DATE(?)
            ORDER BY t.priority_order ASC, t.due_date ASC
        """
        today_trivial_rows = conn.execute(today_trivial_query, (today_str,)).fetchall()

        # 4. Tasks completed today
        completed_query = """
            SELECT t.id, t.title, t.tier, p.name as project_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'completed' AND (DATE(t.completed_at) = DATE(?) OR (t.completed_at IS NULL AND DATE(t.due_date) = DATE(?)))
        """
        completed_today_rows = conn.execute(completed_query, (today_str, today_str)).fetchall()

        # 5. Scheduled events today
        events = database.get_events_for_day(today, db_path=db_path)

        # 6. Upcoming tasks (next 7 days)
        next_week_str = (today + datetime.timedelta(days=7)).isoformat()
        upcoming_query = """
            SELECT t.id, t.title, t.tier, t.due_date, p.name as project_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'pending' AND DATE(t.due_date) > DATE(?) AND DATE(t.due_date) <= DATE(?)
            ORDER BY t.due_date ASC
        """
        upcoming_rows = conn.execute(upcoming_query, (today_str, next_week_str)).fetchall()

        # 7. Active projects
        projects_query = """
            SELECT p.id, p.name, p.category, COUNT(t.id) as pending_count
            FROM projects p
            LEFT JOIN tasks t ON t.project_id = p.id AND t.status = 'pending'
            WHERE p.status = 'active'
            GROUP BY p.id
            ORDER BY p.name ASC
        """
        active_proj_rows = conn.execute(projects_query).fetchall()

        context_lines = [
            f"[LIVE PETTR & SERVER TELEMETRY - {now.strftime('%A, %b %d, %Y %H:%M')}]",
            f"Diurnal Cycle: {diurnal_window}",
            f"- Server Host Node: Cassandra / Cazz ({srv['hostname']})",
            f"- OS & Platform: {srv['os']}",
            f"- Environment: {'Docker container' if srv['in_docker'] else 'Native host process'}",
            f"- Network: LAN {srv['lan_ip']} | Tailscale: {srv['tailscale']}",
            f"- Host Storage: {srv['storage']}",
        ]
        if srv["ram"] != "Unknown":
            context_lines.append(f"- Host Memory: {srv['ram']}")
        if srv.get("pettr_ram") and srv["pettr_ram"] != "Unknown":
            context_lines.append(f"- PETTR Process RAM: {srv['pettr_ram']}")
        if srv.get("llm_ram") and srv["llm_ram"] != "Unknown":
            context_lines.append(f"- Local LLM In-Memory Status: {srv['llm_ram']}")
        if srv["load_avg"] != "Unknown":
            context_lines.append(f"- System Load Average: {srv['load_avg']}")
        if srv["uptime"] != "Unknown":
            context_lines.append(f"- Server Uptime: {srv['uptime']}")
        context_lines.append(f"- SQLite Database: {srv['db_health']}")

        # Daily Priority Order Section
        context_lines.append("\n[DAILY PRIORITY ORDER (Locked Sequential Execution)]:")
        if daily_order:
            for idx, item in enumerate(daily_order):
                ititle = item.get("title", "Untitled")
                idone = "COMPLETED" if item.get("completed") else "PENDING"
                irank = idx + 1
                tier_label = "PRIMARY FOCUS TASK (Priority 1)" if irank == 1 else f"Rank {irank}"
                context_lines.append(f"  {irank:02d}. [{tier_label}] \"{ititle}\" ({idone})")
        else:
            context_lines.append("  None locked for today yet. (Advise user to pick exactly 1 Focus task and up to 3 Trivial errands)")

        # Scheduled for Today
        context_lines.append(f"\n[SCHEDULED FOR TODAY ({today.strftime('%b %d')} - Pending)]:")
        if today_focus_rows:
            if len(today_focus_rows) > 1 and not daily_order:
                context_lines.append(f"  [ALERT: MULTIPLE FOCUS TASKS] User has {len(today_focus_rows)} Focus tasks queued for today. Juggling multiple focus tasks violates PETTR rules! Remind user to choose ONE as primary focus and demote or defer the rest.")
            for r in today_focus_rows:
                due_time = database.format_military_time(r["due_date"]) if r["due_date"] else "No fixed time"
                proj = f" (Project: {r['project_name']})" if r["project_name"] else ""
                context_lines.append(f"  - [Focus Candidate] \"{r['title']}\" (Due: {due_time}{proj})")
        else:
            context_lines.append("  - Focus Tasks: None pending for today.")

        if today_trivial_rows:
            for r in today_trivial_rows:
                due_time = database.format_military_time(r["due_date"]) if r["due_date"] else "Anytime today"
                proj = f" (Project: {r['project_name']})" if r["project_name"] else ""
                context_lines.append(f"  - [Trivial Errand] \"{r['title']}\" (Due: {due_time}{proj})")
        else:
            context_lines.append("  - Trivial Errands: None pending for today.")

        if completed_today_rows:
            comp_titles = [f"\"{r['title']}\"" for r in completed_today_rows]
            context_lines.append(f"  - Completed Today ({len(completed_today_rows)}): {', '.join(comp_titles)}")

        # Scheduled Events Today
        context_lines.append(f"\n[SCHEDULED EVENTS TODAY (Fixed Appointments / Classes)]:")
        if events:
            for ev in events:
                start_m = database.format_military_time(ev.get("start_time")) or "Scheduled"
                end_m = database.format_military_time(ev.get("end_time")) or ""
                time_range = f"{start_m} - {end_m}" if end_m else start_m
                loc = f" @ {ev['location']}" if ev.get("location") else ""
                context_lines.append(f"  - [EVENT] \"{ev.get('title')}\" ({time_range}{loc})")
        else:
            context_lines.append("  - None scheduled for today.")

        # Overdue Tasks Section
        context_lines.append(f"\n[OVERDUE TASKS (Rolled Over from Past Days)]:")
        if total_overdue > 0:
            context_lines.append(f"  [ATTENTION: OVERDUE BACKLOG] Total Overdue: {total_overdue} tasks need attention!")
            for r in overdue_rows[:8]:
                try:
                    task_d = datetime.date.fromisoformat(str(r["due_date"]).split(" ")[0].split("T")[0])
                    diff = (today - task_d).days
                    diff_str = "Yesterday" if diff == 1 else f"{diff} days overdue ({task_d.strftime('%b %d')})"
                except Exception:
                    diff_str = "Overdue"
                due_time = database.format_military_time(r["due_date"])
                time_part = f" @ {due_time}" if due_time else ""
                proj = f", Project: {r['project_name']}" if r["project_name"] else ""
                context_lines.append(f"  - \"{r['title']}\" [OVERDUE by {diff_str}{time_part}] (Tier: {r['tier'].capitalize()}{proj})")
            if total_overdue > 8:
                context_lines.append(f"  ... and {total_overdue - 8} more overdue items in queue.")
        else:
            context_lines.append("  [STATUS: CLEAN] None! All deadlines and inbox tasks are 100% up to date. (Great job!)")

        # Upcoming Tasks Section
        context_lines.append(f"\n[UPCOMING TASKS (Next 7 Days)]:")
        if upcoming_rows:
            for r in upcoming_rows[:6]:
                try:
                    task_d = datetime.date.fromisoformat(str(r["due_date"]).split(" ")[0].split("T")[0])
                    diff = (task_d - today).days
                    day_label = f"in {diff} days ({task_d.strftime('%a, %b %d')})"
                except Exception:
                    day_label = str(r["due_date"])
                proj = f" (Project: {r['project_name']})" if r["project_name"] else ""
                context_lines.append(f"  - \"{r['title']}\" (Due: {day_label}{proj})")
            if len(upcoming_rows) > 6:
                context_lines.append(f"  ... and {len(upcoming_rows) - 6} more upcoming items.")
        else:
            context_lines.append("  - None scheduled in the next 7 days.")

        # Active Projects Section
        context_lines.append(f"\n[ACTIVE PROJECT INITIATIVES (Parent Containers, NOT individual daily tasks)]:")
        if active_proj_rows:
            # Prioritise active projects with pending tasks to save context tokens, or show top active
            active_with_tasks = [pr for pr in active_proj_rows if pr["pending_count"] > 0]
            display_projs = active_with_tasks[:6] if active_with_tasks else active_proj_rows[:6]
            for pr in display_projs:
                cat = pr["category"] if pr["category"] else "General"
                context_lines.append(f"  - \"{pr['name']}\" ({cat}, {pr['pending_count']} pending tasks)")
            remaining = len(active_proj_rows) - len(display_projs)
            if remaining > 0:
                context_lines.append(f"  ... and {remaining} more active project containers.")
        else:
            context_lines.append("  - None active.")

        # SUTD eDimension & School Activities Section (Linked Apps)
        try:
            edim = database.get_edimension_overview(db_path=db_path)
            ed_feed = edim.get("feed") or {}
            ed_counts = edim.get("counts") or {}
            ed_deadlines = edim.get("upcoming_deadlines") or []
            ed_classes = edim.get("upcoming_classes") or []
            ed_anns = edim.get("announcements") or []
            ed_courses = edim.get("courses") or []

            is_linked = bool((ed_feed.get("feed_url") or "").strip()) or bool(ed_deadlines or ed_classes or ed_anns or ed_courses)
            context_lines.append("\n[LINKED APPS — SUTD eDIMENSION / SCHOOL ACTIVITIES]:")
            if not is_linked:
                context_lines.append("  - eDimension Link: Not linked yet (user can add their eDimension .ics URL under the 'Linked Apps' tab).")
            else:
                sync_state = ed_feed.get("last_status") or "idle"
                last_sync = ed_feed.get("last_synced_at") or "Never"
                has_url = "Configured" if (ed_feed.get("feed_url") or "").strip() else "Companion/Manual Only"
                context_lines.append(
                    f"  - eDimension Link: {has_url} (Status: {sync_state}, Last sync: {last_sync} | "
                    f"Deadlines: {ed_counts.get('deadlines', 0)}, Classes: {ed_counts.get('classes', 0)}, "
                    f"Unread announcements: {ed_counts.get('unread_announcements', 0)})"
                )
                if ed_courses:
                    c_summary = ", ".join(f"{c['name']} ({c.get('upcoming_items', c.get('pending_tasks', 0))} upcoming)" for c in ed_courses[:8])
                    context_lines.append(f"  - School Courses Detected: {c_summary}")
                if ed_deadlines:
                    context_lines.append("  - Upcoming School / eDimension Deadlines (Next 14 Days):")
                    for dl in ed_deadlines[:8]:
                        due_s = dl.get("due_date") or "No fixed date"
                        c_tag = f"[{dl['course_code']}] " if dl.get("course_code") else (f"[{dl['project_name']}] " if dl.get("project_name") else "")
                        status_tag = "[In Dashboard] " if dl.get("is_imported") else "[eDimension] "
                        context_lines.append(f"    * {status_tag}{c_tag}\"{dl['title']}\" (Due: {due_s})")
                else:
                    context_lines.append("  - Upcoming School / eDimension Deadlines: None queued in the next 14 days.")
                if ed_classes:
                    context_lines.append("  - Upcoming School Classes / Exams (Next 14 Days):")
                    for cl in ed_classes[:6]:
                        c_tag = f"[{cl['course_code']}] " if cl.get("course_code") else (f"[{cl['project_name']}] " if cl.get("project_name") else "")
                        end_part = f" - {cl['end_time_military']}" if cl.get("end_time_military") else ""
                        status_tag = "[In Dashboard] " if cl.get("is_imported") else "[eDimension] "
                        context_lines.append(f"    * {status_tag}{c_tag}\"{cl['title']}\" (Starts: {cl.get('start_time')}{end_part})")
                if ed_counts.get("later", 0) > 0:
                    context_lines.append(f"  - Future eDimension Items Beyond 14 Days: {ed_counts.get('later')} additional upcoming items stored in Linked Apps.")
                if ed_anns:
                    context_lines.append("  - Recent eDimension Course Announcements:")
                    for an in ed_anns[:5]:
                        read_tag = "UNREAD" if not an.get("is_read") else "READ"
                        c_tag = an.get("course_code") or an.get("course_name") or "eDimension"
                        due_hint = f" [Detected deadline: {an['extracted_due_date']}]" if an.get("extracted_due_date") else ""
                        digest = an.get("summary") or ""
                        context_lines.append(f"    * [{read_tag}] [{c_tag}] \"{an['title']}\"{due_hint}: {digest}")
        except Exception:
            pass

        # Phase 3 Linked Apps Telemetry (GitHub, Outlook, Gmail — Reminders Only, Zero Auto-Tasks)
        try:
            linked_ov = database.get_linked_apps_overview(db_path=db_path)
            has_any_linked = any(
                (linked_ov.get(p, {}).get("counts", {}).get("total", 0) > 0)
                or linked_ov.get(p, {}).get("credentials", {}).get("has_credentials")
                for p in database.PHASE3_PROVIDERS
            )
            if has_any_linked:
                context_lines.append("\n[LINKED APPS — GITHUB / OUTLOOK / GMAIL (REMINDERS ONLY)]:")
                for p in database.PHASE3_PROVIDERS:
                    pdata = linked_ov.get(p) or {}
                    plabel = database.LINKED_PROVIDER_LABELS.get(p, p.title())
                    cfg = pdata.get("config") or {}
                    has_creds = (pdata.get("credentials") or {}).get("has_credentials")
                    items = pdata.get("items") or []
                    if not has_creds and not items:
                        context_lines.append(f"  - {plabel}: Disconnected")
                        continue
                    context_lines.append(
                        f"  - {plabel}: {'Connected' if has_creds else 'Configured'} "
                        f"({len(items)} items synced | Status: {cfg.get('last_status', 'idle')})"
                    )
                    for it in items[:4]:
                        prio = "[Priority] " if it.get("is_priority") else ""
                        rem = " [Reminded]" if it.get("is_reminded") else ""
                        sub = f" ({it['subtitle']})" if it.get("subtitle") else ""
                        context_lines.append(f"    * {prio}{it['title']}{sub}{rem}")
        except Exception:
            pass

        return "\n".join(context_lines)
    except Exception as e:
        return f"[LIVE PETTR TELEMETRY: Host Cassandra (Cazz) active, {datetime.datetime.now().strftime('%H:%M')} (telemetry fallback: {e})]"

async def chat_with_horace(
    user_message: str,
    db_path: Optional[Path] = None,
    model_override: Optional[str] = None,
    timeout_seconds: float = 60.0,
    request: Optional[Any] = None
) -> Dict[str, Any]:
    """
    Sends a message to Cassandra (Cazz) on the home server via local Ollama.
    Maintains persistent chat history in SQLite.
    """
    try:
        profile = get_user_profile()
        user_name = profile.get("user_name", "User")
    except Exception:
        user_name = "User"

    clean_msg = (user_message or "").strip()
    if not clean_msg:
        return {
            "reply": f"heh, hi {user_name} — you didn't type anything yet, though I'm right here whenever you're ready.",
            "model": "system",
            "online": True
        }

    # 1. Retrieve recent history for context before saving this turn (up to 16 turns)
    history_records = database.get_chat_history(limit=16, db_path=db_path)

    # 2. Save user message to persistent DB
    user_msg_record = database.save_chat_message(
        role="user",
        content=clean_msg,
        db_path=db_path
    )

    # 3. Build system prompt with live telemetry + explicit speaker reminder
    system_persona = get_horace_system_prompt(user_name)
    telemetry = build_live_telemetry_context(db_path=db_path, user_name=user_name, request=request)
    speaker_reminder = (
        f"[CONVERSATION SPEAKER REMINDER]\n"
        f"You are Cassandra (Cazz). The person talking to you right now is {user_name}. "
        f"Reply directly to {user_name} using \"you\" or \"{user_name}\" — never confuse yourself with {user_name}."
    )
    full_system_prompt = f"{system_persona}\n\n{telemetry}\n\n{speaker_reminder}"

    # 4. Construct Ollama messages payload
    import re
    messages = [{"role": "system", "content": full_system_prompt}]
    for rec in history_records:
        role = rec.get("role")
        if role in ("user", "assistant"):
            c = _stringify_history_content(rec.get("content", ""))
            if user_name and user_name != "User":
                c = re.sub(r'\bUser\b', user_name, c)
            messages.append({"role": role, "content": c})

    # Append current user message
    messages.append({"role": "user", "content": clean_msg})

    config = get_or_create_config()
    candidate_urls = get_ollama_candidate_urls()
    target_model = model_override or os.environ.get("OLLAMA_MODEL") or config.get("ollama_model", "llama3.2:3b")

    payload = {
        "model": target_model,
        "messages": messages,
        "stream": False,
        "keep_alive": -1,
        "options": {
            "temperature": 0.68,
            "top_p": 0.9,
            "repeat_penalty": 1.12,
            "num_predict": 750
        }
    }

    http_timeout = httpx.Timeout(timeout_seconds, connect=2.0)
    assistant_reply = None
    actual_model = target_model
    is_online = False

    for ollama_url in candidate_urls:
        try:
            # Proactively probe tags to verify connectivity and resolve installed model
            try:
                async with httpx.AsyncClient(timeout=httpx.Timeout(2.5, connect=1.0)) as probe_client:
                    tags_resp = await probe_client.get(f"{ollama_url}/api/tags")
                    if tags_resp.status_code == 200:
                        installed_models = [m.get("name") for m in tags_resp.json().get("models", []) if m.get("name")]
                        if installed_models:
                            resolved = resolve_best_model(target_model, installed_models)
                            if resolved:
                                payload["model"] = resolved
                                actual_model = resolved
            except Exception:
                pass

            async with httpx.AsyncClient(timeout=http_timeout) as client:
                resp = await client.post(f"{ollama_url}/api/chat", json=payload)

                # If 404, probe tags and resolve model alias (e.g. llama3.2:latest vs llama3.2:3b)
                if resp.status_code == 404:
                    try:
                        tags_resp = await client.get(f"{ollama_url}/api/tags")
                        if tags_resp.status_code == 200:
                            installed_models = [m.get("name") for m in tags_resp.json().get("models", []) if m.get("name")]
                            resolved = resolve_best_model(target_model, installed_models)
                            if resolved and resolved != target_model:
                                payload["model"] = resolved
                                actual_model = resolved
                                resp = await client.post(f"{ollama_url}/api/chat", json=payload)
                                if resp.status_code == 200:
                                    try:
                                        cfg = get_or_create_config()
                                        cfg["ollama_model"] = resolved
                                        save_config(cfg)
                                    except Exception:
                                        pass
                    except Exception:
                        pass

                if resp.status_code == 200:
                    data = resp.json()
                    msg = data.get("message", {})
                    assistant_reply = msg.get("content", "").strip()
                    actual_model = data.get("model", actual_model)
                    is_online = True
                    break
        except Exception:
            continue

    # Fallback if Ollama is unreachable
    if is_online and assistant_reply:
        assistant_reply = _clean_cazz_chat_reply(assistant_reply, user_name=user_name)

    if not assistant_reply:
        assistant_reply = (
            f"hey {user_name} — my thoughts aren't wired up right now "
            "(Ollama seems asleep or unreachable on port 11434)\n\n"
            "PETTR's database is still safe and sound though. Whenever you'd like to wake me up:\n"
            "1. Make sure Ollama is running (`ollama serve`)\n"
            "2. Check a local model is pulled (e.g. `ollama pull llama3.2:3b`)\n"
            "3. If in Docker, make sure Ollama listens on 0.0.0.0:11434 (see DEPLOYMENT.md)"
        )
        actual_model = "offline"
        is_online = False

    if is_online and assistant_reply:
        assistant_reply = _clean_cazz_chat_reply(assistant_reply, user_name=user_name)

    # 5. Persist assistant reply in database
    asst_record = database.save_chat_message(
        role="assistant",
        content=assistant_reply,
        model=actual_model,
        db_path=db_path
    )

    return {
        "reply": assistant_reply,
        "model": actual_model,
        "online": is_online,
        "message_id": asst_record.get("id"),
        "created_at": asst_record.get("created_at")
    }


def _stringify_history_content(content: str) -> str:
    """Converts structured quick-action JSON card messages into compact plain text for LLM context."""
    raw = str(content or "").strip()
    if raw.startswith("{") and '"__pettr_card__"' in raw:
        try:
            card = json.loads(raw)
            if isinstance(card, dict) and card.get("__pettr_card__"):
                title = card.get("title", "Snapshot")
                badge = card.get("badge", "")
                rows = ", ".join(
                    f"{r.get('label')}: {r.get('value')}"
                    for r in (card.get("rows") or [])
                    if isinstance(r, dict)
                )
                flavour = (card.get("flavour") or "").strip()
                header = f"[{title} · {badge}]" if badge else f"[{title}]"
                return f"{header} {rows}" + (f" | {flavour}" if flavour else "")
        except Exception:
            pass
    return raw


def _addresses_self_as_user(text: str, user_name: Optional[str] = None, strict_flavour: bool = False) -> bool:
    """Detects when a small model mistakenly calls the user by Cazz's own name ('Cass', 'Cazz', 'Cassandra')."""
    if not text:
        return False
    import re
    low_user = (user_name or "").strip().lower()
    if low_user in {"cass", "cazz", "cassandra"} or low_user.startswith("cass"):
        return False

    low = text.lower()
    if strict_flavour:
        # In a 1-line card reaction, Cazz should never call out 'Cass'/'Cazz'/'Cassandra' as a vocative or mention
        stripped = re.sub(r"\b(i'?m|i am|this is|call me|your girl|signed)\s+(cass|cazz|cassandra)\b", "", low)
        return bool(re.search(r"\b(cass|cazz|cassandra)\b", stripped))

    # Chat mode: catch direct vocative addressing (", Cass", "Cass,", "hey Cass", "nice job Cass!")
    vocative_pats = (
        r"(?:^|[,\.!?\s—-])(hi|hey|hello|morning|evening|afternoon|yo|sup|solid\s+\w+|nice\s+\w+|great\s+\w+|good\s+\w+|thanks|thx|welp|honestly|tbh|ngl)[,\s]+(cass|cazz|cassandra)\b",
        r",\s*(cass|cazz|cassandra)(?:\s*[,!\.?—-]|$)",
        r"^(cass|cazz|cassandra)[,:!\s]",
    )
    return any(re.search(p, low) for p in vocative_pats)


def _clean_cazz_chat_reply(raw_text: str, user_name: Optional[str] = None) -> str:
    """Applies deterministic UK spelling, fixes self-addressing slips ('Cass' -> user_name), and strips vintage Britishisms."""
    import re
    from backend.daily_intel import _to_british_spelling

    s = str(raw_text or "").strip()
    if not s:
        return s

    target_name = (user_name or "").strip()
    low_user = target_name.lower()
    if target_name and low_user not in {"user", "cass", "cazz", "cassandra"} and not low_user.startswith("cass"):
        # Replace accidental vocative ", Cass" / "Hey Cass" / "Cass," with the actual user's name
        s = re.sub(
            r"(,\s*)\b(Cass|Cazz|Cassandra)\b(?=\s*[,!\.?—-]|$)",
            lambda m: f"{m.group(1)}{target_name}",
            s,
            flags=re.IGNORECASE,
        )
        s = re.sub(
            r"\b(hi|hey|hello|morning|yo|sup)\s+(Cass|Cazz|Cassandra)\b",
            lambda m: f"{m.group(1)} {target_name}",
            s,
            flags=re.IGNORECASE,
        )
        s = re.sub(
            r"^(Cass|Cazz|Cassandra)(\s*[,!:])",
            lambda m: f"{target_name}{m.group(2)}",
            s,
            flags=re.IGNORECASE,
        )

    # Strip accidental trailing or standalone vintage British gentleman fillers from 3B priors
    s = re.sub(r",?\s*\b(old bean|old chap|old sport|old boy|old fellow|pip pip|right-?o|tally-?ho|cheerio)\b[!.]?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(pesky)\b", "annoying", s, flags=re.IGNORECASE)
    s = re.sub(r"\b(jolly good|spiffing|splendid)\b", "solid", s, flags=re.IGNORECASE)
    s = re.sub(r" {2,}", " ", s).strip()

    return _to_british_spelling(s)


def _sanitise_flavour_line(raw_text: str, user_name: Optional[str] = None) -> str:
    """Keeps Cazz quick-action flavour to one chill, fun 20-22yo Gen-Z reaction without self-addressing, tips, or vintage Britishisms."""
    import re
    from backend.daily_intel import _has_british_lad_slang, _to_british_spelling

    s = re.sub(r"\s+", " ", str(raw_text or "")).strip().strip('"').strip("'")
    if not s:
        return ""
    s = re.sub(r"[*_`#]", "", s).strip()
    parts = re.split(r"(?<=[\.\!\?])\s+", s)
    if parts:
        s = parts[0].strip()
    low = s.lower()
    advice_markers = (
        "you should", "make sure to", "consider ", "try to ", "recommend",
        "tip:", "remember to run", "check out ", "you can free", "you might want to",
    )
    if any(m in low for m in advice_markers):
        return ""
    if _has_british_lad_slang(s):
        return ""
    if _addresses_self_as_user(s, user_name=user_name, strict_flavour=True):
        return ""
    s = _to_british_spelling(s)
    if len(s) < 8 or len(s) > 130:
        return ""
    return s


def _build_quick_action_card(action: str, db_path: Optional[Path] = None, request: Optional[Any] = None) -> Dict[str, Any]:
    """Builds deterministic, exact telemetry/focus card structures without hallucination."""
    key = (action or "").strip().lower()
    if key not in {"server", "network", "ram", "focus", "week"}:
        raise ValueError(f"Unsupported quick action: {action}")

    srv = get_host_server_metrics(db_path=db_path, request=request)
    if key == "server":
        load_str = srv.get("load_avg", "Unknown")
        tone = "ok"
        badge = "Healthy"
        try:
            load_1m = float(str(load_str).split(",")[0].strip())
            if load_1m >= 4.0:
                tone = "warn"
                badge = "Busy"
        except Exception:
            pass
        return {
            "__pettr_card__": True,
            "action": "server",
            "user_prompt": "Server Status",
            "title": "Server Status",
            "icon": "server",
            "badge": badge,
            "tone": tone,
            "rows": [
                {"label": "Host", "value": srv.get("hostname", "Unknown")},
                {"label": "Platform", "value": srv.get("os", "Unknown")},
                {"label": "Uptime", "value": srv.get("uptime", "Unknown")},
                {"label": "Load", "value": load_str},
                {"label": "Storage", "value": srv.get("storage", "Unknown")},
                {"label": "SQLite", "value": srv.get("db_health", "Nominal")},
            ],
            "items": [],
        }

    if key == "network":
        ts_val = str(srv.get("tailscale", "Disconnected"))
        ts_low = ts_val.lower()
        if ts_low.startswith("connected") or ts_low.startswith("mesh active"):
            tone, badge = "ok", "Connected"
        elif "needs login" in ts_low:
            tone, badge = "warn", "Needs Login"
        else:
            tone, badge = "warn", "Disconnected"
        return {
            "__pettr_card__": True,
            "action": "network",
            "user_prompt": "Network & Tailscale",
            "title": "Network & Tailscale",
            "icon": "wifi",
            "badge": badge,
            "tone": tone,
            "rows": [
                {"label": "Tailscale", "value": ts_val},
                {"label": "LAN IP", "value": srv.get("lan_ip", "Unknown")},
                {"label": "Host Node", "value": srv.get("hostname", "Unknown")},
                {"label": "Runtime", "value": "Docker Container" if srv.get("in_docker") else "Native Host"},
            ],
            "items": [],
        }

    if key == "ram":
        cfg = get_or_create_config()
        model_label = cfg.get("ollama_model") or cfg.get("active_llm") or "llama3.2:3b"
        llm_stat = str(srv.get("llm_ram") or "Idle / On-demand")
        ram_val = str(srv.get("ram") or "Unknown")
        tone, badge = "info", "Nominal"
        if "%" in ram_val:
            try:
                pct = float(ram_val.split("(")[-1].split("%")[0])
                if pct >= 88:
                    tone, badge = "warn", "Warm"
                else:
                    tone, badge = "ok", f"{pct:.0f}% Used"
            except Exception:
                pass
        return {
            "__pettr_card__": True,
            "action": "ram",
            "user_prompt": "RAM & LLM Footprint",
            "title": "RAM & LLM Footprint",
            "icon": "cpu",
            "badge": badge,
            "tone": tone,
            "rows": [
                {"label": "Host RAM", "value": ram_val},
                {"label": "PETTR Process", "value": str(srv.get("pettr_ram") or "Unknown")},
                {"label": "Local LLM", "value": llm_stat},
                {"label": "Active Model", "value": str(model_label)},
            ],
            "items": [],
        }

    if key == "week":
        stats = database.get_productivity_stats(db_path=db_path)
        w = stats.get("weekly") or {}
        week_days = w.get("days") or []
        completed_cnt = int(w.get("total_completed") or 0)
        due_val = w.get("total_tasks") if w.get("total_tasks") is not None else w.get("total_scheduled")
        due_cnt = int(due_val or 0)
        rate_val = w.get("week_average") if w.get("week_average") is not None else w.get("overall_rate_pct")
        avg_rate = int(round(float(rate_val or 0)))
        rolled_val = w.get("total_rolled_over") if w.get("total_rolled_over") is not None else w.get("rolled_over")
        rolled_cnt = int(rolled_val or 0)
        focus_hours = float(w.get("total_focus_hours") or 0.0)
        focus_sessions = int(w.get("total_focus_sessions") or 0)

        active_days = [
            d for d in week_days
            if not d.get("is_future") and (int(d.get("total") or 0) > 0 or int(d.get("completed") or 0) > 0 or float(d.get("focus_hours") or 0) > 0)
        ]
        best_day_str = "None logged yet"
        scored_days = [d for d in active_days if d.get("rate") is not None]
        if scored_days:
            best = max(scored_days, key=lambda d: (int(d.get("rate") or 0), int(d.get("completed") or 0)))
            best_day_str = f"{best.get('day_name', '')} ({best.get('rate', 0)}% · {best.get('completed', 0)}/{best.get('total', 0)})"

        if due_cnt == 0 and focus_sessions == 0:
            tone, badge = "info", "Fresh Week"
        elif avg_rate >= 70:
            tone, badge = "ok", f"{avg_rate}% Avg"
        elif avg_rate >= 40 or due_cnt == 0:
            tone, badge = "info", f"{avg_rate}% Avg"
        else:
            tone, badge = "warn", f"{avg_rate}% Avg"

        items: List[Dict[str, str]] = []
        for d in active_days[:4]:
            t_cnt = int(d.get("total") or 0)
            c_cnt = int(d.get("completed") or 0)
            r_val = d.get("rate")
            f_h = float(d.get("focus_hours") or 0.0)
            if t_cnt > 0:
                tag = f"{c_cnt}/{t_cnt} ({r_val}%)" if r_val is not None else f"{c_cnt}/{t_cnt}"
                d_tone = "ok" if (r_val or 0) >= 70 else ("warn" if (r_val or 0) < 40 else "info")
            else:
                tag = f"{f_h:.1f}h focus"
                d_tone = "info"
            items.append({
                "label": str(d.get("short_label") or d.get("day_name") or ""),
                "tag": tag,
                "tone": d_tone,
            })

        return {
            "__pettr_card__": True,
            "action": "week",
            "user_prompt": "Week in Review",
            "title": "Week in Review",
            "icon": "calendar-range",
            "badge": badge,
            "tone": tone,
            "rows": [
                {"label": "Tasks Completed", "value": f"{completed_cnt} / {due_cnt}"},
                {"label": "Completion Rate", "value": f"{avg_rate}%" if due_cnt > 0 else "No tasks due yet"},
                {"label": "Focus Time", "value": f"{focus_hours:.1f}h ({focus_sessions} session{'s' if focus_sessions != 1 else ''})"},
                {"label": "Best Day", "value": best_day_str},
                {"label": "Rolled Over", "value": "0 (clean)" if rolled_cnt == 0 else str(rolled_cnt)},
            ],
            "items": items[:4],
        }

    # Focus snapshot card
    today = datetime.date.today()
    today_str = today.isoformat()
    conn = database.get_connection(db_path)
    try:
        daily_order = database.get_daily_order(today_str, db_path=db_path)
        focus_rows = conn.execute(
            """
            SELECT t.id, t.title, t.due_date, p.name AS project_name
            FROM tasks t LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status = 'pending' AND t.tier = 'focus' AND (DATE(t.due_date) = DATE(?) OR t.due_date IS NULL)
            ORDER BY t.priority_order ASC, t.due_date ASC
            """,
            (today_str,),
        ).fetchall()
        trivial_rows = conn.execute(
            """
            SELECT t.id, t.title FROM tasks t
            WHERE t.status = 'pending' AND t.tier = 'trivial' AND DATE(t.due_date) = DATE(?)
            """,
            (today_str,),
        ).fetchall()
        overdue_rows = conn.execute(
            """
            SELECT t.id, t.title, t.due_date FROM tasks t
            WHERE t.status = 'pending' AND t.due_date IS NOT NULL AND DATE(t.due_date) < DATE(?)
            ORDER BY t.due_date ASC
            """,
            (today_str,),
        ).fetchall()
        events = database.get_events_for_day(today, db_path=db_path)
    finally:
        try:
            conn.close()
        except Exception:
            pass

    items: List[Dict[str, str]] = []
    primary_label = "None queued yet"
    if daily_order:
        pending_order = [d for d in daily_order if not d.get("completed")]
        first = pending_order[0] if pending_order else daily_order[0]
        primary_label = first.get("title") or "Untitled"
        if not pending_order:
            primary_label = f"{primary_label} (Done)"
        for idx, d in enumerate(daily_order[:3]):
            items.append({
                "label": str(d.get("title") or "Untitled"),
                "tag": "Done" if d.get("completed") else (f"#1 Focus" if idx == 0 else f"#{idx + 1}"),
                "tone": "ok" if d.get("completed") else "info",
            })
    elif focus_rows:
        primary_label = f"{focus_rows[0]['title']} ({len(focus_rows)} candidate{'s' if len(focus_rows) > 1 else ''})"
        for r in focus_rows[:3]:
            items.append({
                "label": str(r["title"]),
                "tag": "Candidate",
                "tone": "info",
            })

    if overdue_rows and len(items) < 4:
        items.append({
            "label": str(overdue_rows[0]["title"]),
            "tag": "Overdue",
            "tone": "warn",
        })

    if overdue_rows:
        tone, badge = "warn", f"{len(overdue_rows)} Overdue"
    elif daily_order or focus_rows:
        tone, badge = "ok", "Locked" if daily_order else "Queued"
    else:
        tone, badge = "info", "Clear"

    return {
        "__pettr_card__": True,
        "action": "focus",
        "user_prompt": "Today's Focus",
        "title": "Today's Focus",
        "icon": "crosshair",
        "badge": badge,
        "tone": tone,
        "rows": [
            {"label": "Primary Focus", "value": primary_label},
            {"label": "Trivial Errands", "value": str(len(trivial_rows))},
            {"label": "Overdue", "value": "0 (clean slate)" if not overdue_rows else f"{len(overdue_rows)} slipping"},
            {"label": "Events Today", "value": str(len(events))},
        ],
        "items": items[:4],
    }


_QUICK_ACTION_FALLBACK_FLAVOUR = {
    ("server", "ok"): "Cozy and humming quietly in the rack with zero drama.",
    ("server", "warn"): "Working a bit overtime today, still holding steady though.",
    ("network", "ok"): "Crystal clear across the tailnet — ping me from anywhere.",
    ("network", "warn"): "Tailscale is being shy right now, good thing LAN still has our back.",
    ("ram", "ok"): "Plenty of breathing room in memory, smooth sailing.",
    ("ram", "warn"): "Memory is getting a little snug — keeping my paws tucked in.",
    ("ram", "info"): "Keeping memory calm while the heavier weights stay parked.",
    ("focus", "ok"): "Nice clean runway today — pick one main task and get rolling.",
    ("focus", "warn"): "Small backlog waiting patiently, no panic — tackle one piece first.",
    ("focus", "info"): "Quiet slate at the moment, enjoy the breather before queueing anything.",
    ("week", "ok"): "A really steady week overall — nice rhythm.",
    ("week", "info"): "Relaxed pace so far this week, plenty of room to build momentum.",
    ("week", "warn"): "A bumpy week here and there, though every ticked box still counts.",
}


async def run_quick_action(
    action: str,
    db_path: Optional[Path] = None,
    model_override: Optional[str] = None,
    request: Optional[Any] = None,
) -> Dict[str, Any]:
    """Runs a structured quick-action snapshot where the LLM only supplies a concise personality flavour line."""
    try:
        profile = get_user_profile()
        user_name = profile.get("user_name", "User")
    except Exception:
        user_name = "User"

    card = _build_quick_action_card(action, db_path=db_path, request=request)
    user_prompt = card["user_prompt"]
    database.save_chat_message(role="user", content=user_prompt, db_path=db_path)

    config = get_or_create_config()
    candidate_urls = get_ollama_candidate_urls()
    target_model = model_override or os.environ.get("OLLAMA_MODEL") or config.get("ollama_model", "llama3.2:3b")
    summary_text = "; ".join(f"{r['label']}: {r['value']}" for r in card["rows"])

    flavour_sys = (
        f"You are Cazz (Cassandra), a warm, witty 21-year-old Gen-Z fox AI living inside {user_name}'s home server. "
        f"You are replying TO {user_name}. NEVER call {user_name} 'Cass', 'Cazz', or 'Cassandra' — that is YOUR name, not theirs. "
        "Write ONE short, natural reaction line (7-15 words) matching the mood of the telemetry card. "
        "Keep it grounded in plain, conversational English with dry warmth — do NOT force slang abbreviations like 'rn', 'fr', 'ngl', or 'lowkey' unless it flows naturally. "
        "NEVER use stiff or old-fashioned phrasing ('old bean', 'pesky', 'chap', 'splendid', 'mate', 'innit'). "
        "NEVER repeat raw numbers/stats, NEVER give tips or advice, and return ONLY that single sentence with no quotes or markdown."
    )
    flavour_prompt = (
        f"Human user: {user_name}\n"
        f"Card: {card['title']} (Status: {card['badge']})\n"
        f"Context: {summary_text}\n"
        f"One short, natural, lightly witty reaction line to {user_name}:"
    )

    actual_model = target_model
    is_online = False
    flavour_line = ""

    for ollama_url in candidate_urls:
        try:
            chosen_model = target_model
            async with httpx.AsyncClient(timeout=httpx.Timeout(2.5, connect=1.0)) as probe_client:
                tags_resp = await probe_client.get(f"{ollama_url}/api/tags")
                if tags_resp.status_code == 200:
                    installed = [m.get("name") for m in tags_resp.json().get("models", []) if m.get("name")]
                    if installed:
                        chosen_model = resolve_best_model(target_model, installed) or chosen_model

            async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=2.0)) as client:
                resp = await client.post(
                    f"{ollama_url}/api/generate",
                    json={
                        "model": chosen_model,
                        "system": flavour_sys,
                        "prompt": flavour_prompt,
                        "stream": False,
                        "keep_alive": -1,
                        "options": {"temperature": 0.70, "top_p": 0.88, "repeat_penalty": 1.12, "num_predict": 55},
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    actual_model = data.get("model", chosen_model)
                    is_online = True
                    flavour_line = _sanitise_flavour_line(data.get("response", ""), user_name=user_name)
                    break
        except Exception:
            continue

    if not flavour_line:
        flavour_line = (
            _QUICK_ACTION_FALLBACK_FLAVOUR.get((card["action"], card["tone"]))
            or _QUICK_ACTION_FALLBACK_FLAVOUR.get((card["action"], "ok"))
            or "Quietly holding down the fort over here."
        )
    if not is_online:
        actual_model = "offline"

    card["flavour"] = flavour_line
    reply_json = json.dumps(card, ensure_ascii=False)
    asst_record = database.save_chat_message(
        role="assistant",
        content=reply_json,
        model=actual_model,
        db_path=db_path,
    )
    return {
        "reply": reply_json,
        "card": card,
        "user_message": user_prompt,
        "model": actual_model,
        "online": is_online,
        "message_id": asst_record.get("id"),
        "created_at": asst_record.get("created_at"),
    }


async def stream_chat_with_horace(
    user_message: str,
    db_path: Optional[Path] = None,
    model_override: Optional[str] = None,
    timeout_seconds: float = 60.0,
    request: Optional[Any] = None,
):
    """Async generator streaming NDJSON-ready events from Ollama while persisting completed turns to SQLite."""
    try:
        profile = get_user_profile()
        user_name = profile.get("user_name", "User")
    except Exception:
        user_name = "User"

    clean_msg = (user_message or "").strip()
    if not clean_msg:
        reply = f"heh, hi {user_name} — you didn't type anything yet, though I'm right here whenever you're ready."
        yield {"type": "done", "reply": reply, "model": "system", "online": True}
        return

    history_records = database.get_chat_history(limit=16, db_path=db_path)
    database.save_chat_message(role="user", content=clean_msg, db_path=db_path)

    system_persona = get_horace_system_prompt(user_name)
    telemetry = build_live_telemetry_context(db_path=db_path, user_name=user_name, request=request)
    full_system_prompt = f"{system_persona}\n\n{telemetry}"

    import re
    messages = [{"role": "system", "content": full_system_prompt}]
    for rec in history_records:
        role = rec.get("role")
        if role in ("user", "assistant"):
            c = _stringify_history_content(rec.get("content", ""))
            if user_name and user_name != "User":
                c = re.sub(r'\bUser\b', user_name, c)
            messages.append({"role": role, "content": c})
    messages.append({"role": "user", "content": clean_msg})

    config = get_or_create_config()
    candidate_urls = get_ollama_candidate_urls()
    target_model = model_override or os.environ.get("OLLAMA_MODEL") or config.get("ollama_model", "llama3.2:3b")

    payload = {
        "model": target_model,
        "messages": messages,
        "stream": True,
        "keep_alive": -1,
        "options": {"temperature": 0.68, "top_p": 0.9, "repeat_penalty": 1.12, "num_predict": 750},
    }

    assistant_reply = ""
    actual_model = target_model
    is_online = False
    http_timeout = httpx.Timeout(timeout_seconds, connect=2.0)

    for ollama_url in candidate_urls:
        try:
            try:
                async with httpx.AsyncClient(timeout=httpx.Timeout(2.5, connect=1.0)) as probe_client:
                    tags_resp = await probe_client.get(f"{ollama_url}/api/tags")
                    if tags_resp.status_code == 200:
                        installed = [m.get("name") for m in tags_resp.json().get("models", []) if m.get("name")]
                        if installed:
                            resolved = resolve_best_model(target_model, installed)
                            if resolved:
                                payload["model"] = resolved
                                actual_model = resolved
            except Exception:
                pass

            chunks: List[str] = []
            async with httpx.AsyncClient(timeout=http_timeout) as client:
                async with client.stream("POST", f"{ollama_url}/api/chat", json=payload) as resp:
                    if resp.status_code == 200:
                        is_online = True
                        async for line in resp.aiter_lines():
                            if not line:
                                continue
                            try:
                                chunk = json.loads(line)
                            except Exception:
                                continue
                            if chunk.get("model"):
                                actual_model = chunk["model"]
                            delta = (chunk.get("message") or {}).get("content") or ""
                            if delta:
                                chunks.append(delta)
                                yield {"type": "token", "delta": delta}
                            if chunk.get("done"):
                                break
                        assistant_reply = "".join(chunks).strip()
                        if assistant_reply:
                            break
        except Exception:
            continue

    if is_online and assistant_reply:
        assistant_reply = _clean_cazz_chat_reply(assistant_reply, user_name=user_name)

    if not assistant_reply:
        assistant_reply = (
            f"hey {user_name} — my thoughts aren't wired up right now "
            "(Ollama seems asleep or unreachable on port 11434)\n\n"
            "PETTR's database is still safe and sound though. Whenever you'd like to wake me up:\n"
            "1. Make sure Ollama is running (`ollama serve`)\n"
            "2. Check a local model is pulled (e.g. `ollama pull llama3.2:3b`)\n"
            "3. If in Docker, make sure Ollama listens on 0.0.0.0:11434 (see DEPLOYMENT.md)"
        )
        actual_model = "offline"
        is_online = False

    asst_record = database.save_chat_message(
        role="assistant",
        content=assistant_reply,
        model=actual_model,
        db_path=db_path,
    )
    yield {
        "type": "done",
        "reply": assistant_reply,
        "model": actual_model,
        "online": is_online,
        "message_id": asst_record.get("id"),
        "created_at": asst_record.get("created_at"),
    }


get_cassandra_system_prompt = get_horace_system_prompt
CASSANDRA_BASE_SYSTEM_PROMPT = HORACE_BASE_SYSTEM_PROMPT
chat_with_cassandra = chat_with_horace
