import os
import json
import asyncio
import datetime
import zoneinfo
import uuid
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response, HTTPException, Depends, status, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, StreamingResponse
from pydantic import BaseModel

import httpx
from config.config import get_or_create_config, update_pin, verify_pin, get_user_profile, update_user_name, get_current_pin, save_config, get_ollama_candidate_urls
from backend import database, auth, network, daily_intel, edimension_sync, edimension_webview, linked_providers, gcal_sync, gdrive_sync
from backend.parser.pipeline import process_user_input
from backend.backup import run_backup, backup_scheduler_loop

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
MEDIA_DIR = Path(os.environ.get("PETTR_DATA_DIR", BASE_DIR / "data")) / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

def get_client_now(request: Request) -> datetime.datetime:
    """Returns the current datetime in the client's local timezone if passed in headers."""
    tz_name = request.headers.get("x-client-timezone")
    if tz_name:
        try:
            tz = zoneinfo.ZoneInfo(tz_name)
            return datetime.datetime.now(tz).replace(tzinfo=None)
        except Exception:
            pass
    return datetime.datetime.now()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database schema, replay/verify WAL after unclean shutdown, & start background schedulers
    database.init_db()
    recovery = database.check_and_recover_db()
    print(f"[PETTR] DB recovery check: ok={recovery.get('ok')} integrity={recovery.get('integrity')}")
    backup_task = asyncio.create_task(backup_scheduler_loop())
    midnight_typewriter_task = asyncio.create_task(daily_intel.midnight_typewriter_scheduler_loop())
    edimension_sync_task = asyncio.create_task(edimension_sync.edimension_sync_scheduler_loop())
    linked_providers_task = asyncio.create_task(linked_providers.linked_providers_scheduler_loop())
    gcal_sync_task = asyncio.create_task(gcal_sync.gcal_sync_scheduler_loop())
    try:
        yield
    finally:
        # Graceful shutdown: cancel schedulers and checkpoint WAL cleanly
        backup_task.cancel()
        midnight_typewriter_task.cancel()
        edimension_sync_task.cancel()
        linked_providers_task.cancel()
        gcal_sync_task.cancel()
        try:
            await edimension_webview.webview_manager.stop()
        except Exception as e:
            print(f"[PETTR] Webview shutdown warning: {e}")
        try:
            database.checkpoint_db(mode="PASSIVE")
        except Exception as e:
            print(f"[PETTR] Shutdown WAL checkpoint warning: {e}")

app = FastAPI(title="PETTR", description="Personal Errands, Task Tracker & Repository", version="10.0.0", lifespan=lifespan)

@app.middleware("http")
async def add_no_cache_headers(request: Request, call_next):
    network.record_request_traffic(request)
    response = await call_next(request)
    if request.url.path.startswith("/static") or request.url.path == "/":
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

# --- Pydantic Request Models ---

class LoginRequest(BaseModel):
    pin: str

class SetPinRequest(BaseModel):
    new_pin: str

class IngestRequest(BaseModel):
    text: str

class ReorderRequest(BaseModel):
    task_ids: List[int]

class UpdateTaskRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    tier: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = None
    project_name: Optional[str] = None

class AppendReminderRequest(BaseModel):
    task_id: int

class SaveNoteRequest(BaseModel):
    title: str = "Quick Note"
    content: str
    id: Optional[int] = None
    project_name: Optional[str] = None
    event_id: Optional[int] = None
    event_title: Optional[str] = None
    folder_name: Optional[str] = None
    update_links: bool = False

class CreateNoteFolderRequest(BaseModel):
    name: str

class BulkMoveNotesRequest(BaseModel):
    note_ids: List[int]
    project_name: Optional[str] = None
    folder_name: Optional[str] = None
    event_id: Optional[int] = None
    event_title: Optional[str] = None

class BulkDeleteNotesRequest(BaseModel):
    note_ids: List[int]

class NotePinCreateRequest(BaseModel):
    note_id: Optional[int] = None
    provider: str
    item_kind: str = "item"
    linked_item_id: Optional[int] = None
    external_id: str = ""
    title: str
    subtitle: str = ""
    snippet: str = ""
    external_url: str = ""
    mime_type: str = ""
    meta: Optional[Dict[str, Any]] = None

class PinToNoteQuickRequest(BaseModel):
    note_id: Optional[int] = None
    new_note_title: Optional[str] = None
    project_name: Optional[str] = None
    folder_name: Optional[str] = None
    item_source: str = "linked_item"
    file_meta: Optional[Dict[str, Any]] = None

class CreateUnorganizedRequest(BaseModel):
    raw_input: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    parsed_date: Optional[str] = None
    project_name: Optional[str] = None
    suggested_project: Optional[str] = None
    tier: Optional[str] = None
    suggested_tier: Optional[str] = None
    reasoning: Optional[str] = "Manual entry"

class ResolveUnorganizedRequest(BaseModel):
    entity_type: str # task, event, reminder, project
    title: str
    tier: Optional[str] = "focus"
    project_name: Optional[str] = None
    due_date: Optional[str] = None
    end_time: Optional[str] = None

class UpdateUnorganizedRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    project_name: Optional[str] = None
    tier: Optional[str] = None

class DailyOrderRequest(BaseModel):
    date: str
    order: Optional[List[Dict[str, Any]]] = None
    items: Optional[List[Dict[str, Any]]] = None

    def get_order_list(self) -> List[Dict[str, Any]]:
        return self.order if self.order is not None else (self.items or [])

class SnapshotLockRequest(BaseModel):
    date: Optional[str] = None
    locked: bool = True
    hour: Optional[int] = None
    refresh_remark: bool = False

class ReclassifyRequest(BaseModel):
    from_type: str
    from_id: int
    to_type: str
    title: str
    description: Optional[str] = ""
    project_name: Optional[str] = None
    tier: Optional[str] = "focus"
    due_date: Optional[str] = None
    end_time: Optional[str] = None
    status: Optional[str] = "pending"
    recurrence: Optional[str] = None
    color: Optional[str] = None
    category: Optional[str] = None
    is_time_sensitive: Optional[bool] = None
    course_id: Optional[int] = None
    clear_course: bool = False

class FocusSessionLogRequest(BaseModel):
    task_id: Optional[int] = None
    task_title: Optional[str] = "Deep Work Sprint"
    project_name: Optional[str] = "General"
    duration_seconds: int = 0
    target_seconds: Optional[int] = 0
    completed_task: Optional[bool] = False
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

class ProfileUpdateRequest(BaseModel):
    user_name: str

class CreateProjectRequest(BaseModel):
    name: str
    description: Optional[str] = ""
    color: Optional[str] = None
    category: Optional[str] = "External"
    initial_task: Optional[str] = None
    course_id: Optional[int] = None

class CreateTaskRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    project_name: Optional[str] = None
    tier: Optional[str] = "focus"
    due_date: Optional[str] = None
    is_time_sensitive: Optional[bool] = None
    course_id: Optional[int] = None

class CreateEventRequest(BaseModel):
    title: str
    start_time: str
    end_time: Optional[str] = None
    description: Optional[str] = ""
    project_name: Optional[str] = None
    recurrence: Optional[str] = None

class UpdateEventStatusRequest(BaseModel):
    status: str # "scheduled", "completed", "cancelled"

class CreateReminderRequest(BaseModel):
    title: str
    details: Optional[str] = ""
    reminder_date: Optional[str] = None
    task_id: Optional[int] = None

class SelectLlmModelRequest(BaseModel):
    model: str

class HoraceChatRequest(BaseModel):
    message: str
    model: Optional[str] = None

class HoraceQuickActionRequest(BaseModel):
    action: str
    model: Optional[str] = None

# --- Auth Routes ---

@app.get("/api/auth/status")
async def auth_status(request: Request):
    ip = auth.get_client_ip(request)
    allowed, lockout = auth.check_rate_limit(ip)
    is_authenticated = auth.validate_session(request)
    is_host = auth.is_host_client(ip)
    return {
        "authenticated": is_authenticated,
        "locked": not allowed,
        "lockout_seconds": lockout,
        "is_host": is_host
    }

@app.post("/api/auth/login")
async def login(req: LoginRequest, request: Request, response: Response):
    ip = auth.get_client_ip(request)
    allowed, lockout = auth.check_rate_limit(ip)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many incorrect attempts. Locked out for {lockout} seconds."
        )

    if not verify_pin(req.pin):
        lockout_duration = auth.record_failed_attempt(ip)
        if lockout_duration > 0:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Incorrect PIN. Rate limit exceeded! Locked out for {lockout_duration} seconds."
            )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect 4-digit PIN.")

    token = auth.record_successful_login(ip)
    response.set_cookie(
        key="pettr_session",
        value=token,
        max_age=auth.SESSION_EXPIRY_SECONDS,
        httponly=True,
        samesite="lax",
        secure=False # allows HTTP over local Tailscale mesh
    )
    return {"status": "authenticated", "token": token}

@app.post("/api/auth/logout")
async def logout(response: Response):
    response.delete_cookie("pettr_session")
    return {"status": "logged_out"}

@app.post("/api/auth/set-pin", dependencies=[Depends(auth.require_auth), Depends(auth.require_host_only)])
async def change_pin(req: SetPinRequest):
    """Can ONLY be invoked directly on the hosting PC (localhost)."""
    success, msg = update_pin(req.new_pin)
    if not success:
        raise HTTPException(status_code=400, detail=msg)
    return {"status": "success", "message": msg}

@app.get("/api/settings/pin-info", dependencies=[Depends(auth.require_auth), Depends(auth.require_host_only)])
async def get_pin_info():
    """Returns the current active PIN for host-only verification in the security panel."""
    return {"current_pin": get_current_pin()}

# --- User Profile Routes ---

@app.get("/api/profile")
async def get_profile(user=Depends(auth.require_auth)):
    return get_user_profile()

@app.post("/api/profile")
async def update_profile(req: ProfileUpdateRequest, user=Depends(auth.require_auth)):
    success, msg = update_user_name(req.user_name)
    if not success:
        raise HTTPException(status_code=400, detail=msg)
    
    # Invalidate cached daily typewriter lines so the new name takes effect immediately
    try:
        conn = database.get_connection()
        with conn:
            conn.execute("DELETE FROM daily_typewriter_cache")
    except Exception as e:
        logger.warning(f"Could not clear daily_typewriter_cache on profile update: {e}")

    # Synchronise Horace persona base system prompt with the newly configured user name and update chat history
    try:
        from backend import horace
        clean_name = req.user_name.strip()
        horace.HORACE_BASE_SYSTEM_PROMPT = horace.get_horace_system_prompt(clean_name)
        conn = database.get_connection()
        with conn:
            conn.execute("UPDATE llm_chat_messages SET content = replace(content, 'User', ?) WHERE content LIKE '%User%'", (clean_name,))
    except Exception as e:
        logger.warning(f"Could not refresh Horace base prompt or chat history: {e}")

    return {"status": "success", "message": msg, "profile": get_user_profile()}

# --- Core Ingestion Route ---

def _schedule_gcal_push(entity: Optional[Dict[str, Any]]) -> None:
    if not isinstance(entity, dict) or not entity.get("id"):
        return
    try:
        asyncio.create_task(gcal_sync.push_pettr_event_to_gcal(dict(entity)))
    except RuntimeError:
        pass


def _schedule_gcal_delete(gcal_event_id: str, calendar_id: str = "") -> None:
    if not (gcal_event_id or "").strip():
        return
    try:
        asyncio.create_task(gcal_sync.delete_pettr_event_from_gcal(gcal_event_id, calendar_id))
    except RuntimeError:
        pass


@app.post("/api/ingest", dependencies=[Depends(auth.require_auth)])
async def ingest_entry(req: IngestRequest, request: Request):
    """Processes natural language input through the 3-stage hybrid parsing engine."""
    client_now = get_client_now(request)
    result = await process_user_input(req.text, ref_datetime=client_now)
    if isinstance(result, dict) and result.get("entity_type") == "event" and result.get("entity"):
        _schedule_gcal_push(result["entity"])
    return result

# --- Dashboard & Task Routes ---

@app.get("/api/briefing", dependencies=[Depends(auth.require_auth)])
async def get_briefing(request: Request, date: Optional[str] = None):
    client_now = get_client_now(request)
    target = datetime.date.fromisoformat(date) if date else client_now.date()
    return database.get_daily_briefing(target, today_date=client_now.date())

@app.get("/api/tasks", dependencies=[Depends(auth.require_auth)])
async def get_tasks(request: Request, date: Optional[str] = None):
    client_now = get_client_now(request)
    target = datetime.date.fromisoformat(date) if date else client_now.date()
    return database.get_tasks_for_day(target, today_date=client_now.date())

@app.post("/api/tasks/reorder", dependencies=[Depends(auth.require_auth)])
async def reorder_tasks(req: ReorderRequest):
    database.update_task_order(req.task_ids)
    return {"status": "success"}

@app.patch("/api/tasks/{task_id}", dependencies=[Depends(auth.require_auth)])
async def update_task(task_id: int, req: UpdateTaskRequest, request: Request):
    existing_task = database.get_task_by_id(task_id)
    if not existing_task:
        raise HTTPException(status_code=404, detail="Task not found")

    client_now = get_client_now(request)
    today_str = client_now.strftime("%Y-%m-%d")
    task_date_str = existing_task.get("due_date")
    completed_at_raw = existing_task.get("completed_at")
    completed_day = str(completed_at_raw).split("T")[0].split(" ")[0] if completed_at_raw else None
    is_completed_today = bool(existing_task.get("status") == "completed" and completed_day == today_str)

    # Protection: Sealed days are completely locked from any edits; past unsealed days lock status toggles
    if task_date_str:
        try:
            task_date = datetime.date.fromisoformat(task_date_str.split("T")[0].split(" ")[0])
            task_day_str = task_date.strftime("%Y-%m-%d")
            is_sealed = database.is_day_sealed(task_day_str)
            is_past = (task_date < client_now.date())

            # Check if this is an overdue rollover task completed today, being reopened on an active unsealed day
            is_overdue_rollover_reopen = bool(
                req.status == "pending"
                and is_completed_today
                and is_past
                and not database.is_day_sealed(today_str)
            )

            # Sealed day protection:
            # - If this task was completed on that sealed day, it cannot be edited or reopened.
            # - If this task was completed TODAY (overdue rollover completed today), it CAN be toggled/reopened!
            # - All other edits on sealed days (title, due_date, or pending status on sealed tasks) are locked.
            # - Pending tasks rolling over can be completed today (req.status == 'completed').
            if is_sealed:
                if is_overdue_rollover_reopen:
                    pass
                else:
                    if existing_task.get("status") == "completed" or req.title is not None or req.due_date is not None or req.status == "pending":
                        raise HTTPException(status_code=403, detail="The day has been sealed by Evening Debrief and is locked from further edits.")
            # Past day protection:
            # Historical completed records from past days cannot have their status toggled (reopened)
            elif is_past and existing_task.get("status") == "completed" and req.status == "pending":
                if not is_completed_today:
                    raise HTTPException(status_code=403, detail="Historical records from past days are locked and uneditable to preserve productivity score integrity.")
        except HTTPException:
            raise
        except (ValueError, TypeError):
            pass

    conn = database.get_connection()
    updates = []
    values = []
    
    if req.title is not None:
        updates.append("title = ?")
        values.append(req.title)
    if req.description is not None:
        updates.append("description = ?")
        values.append(req.description)
    if req.tier is not None:
        updates.append("tier = ?")
        values.append(req.tier)
    if req.due_date is not None:
        old_due = existing_task.get("due_date")
        if old_due:
            old_day = str(old_due).split("T")[0].split(" ")[0]
            new_day = str(req.due_date).split("T")[0].split(" ")[0] if req.due_date else None
            if old_day and new_day and old_day != new_day:
                database.remove_from_daily_order_for_date(task_id, "task", old_day)
                will_be_completed = (req.status == "completed") or (req.status is None and existing_task.get("status") == "completed")
                if not will_be_completed:
                    if new_day > old_day:
                        database.record_task_rollover(task_id, old_day, new_day)
                    elif new_day < old_day:
                        database.clear_task_rollovers_from(task_id, new_day)
        updates.append("due_date = ?")
        values.append(req.due_date)
    if req.status is not None:
        updates.append("status = ?")
        values.append(req.status)
        if req.status == "completed":
            updates.append("completed_at = ?")
            values.append(client_now.strftime("%Y-%m-%d %H:%M:%S"))
        else:
            updates.append("completed_at = NULL")
    if req.project_name is not None:
        proj = database.get_or_create_project(req.project_name)
        updates.append("project_id = ?")
        values.append(proj["id"])

    if updates:
        values.append(task_id)
        with conn:
            conn.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", tuple(values))

    updated_task = database.get_task_by_id(task_id)
    return {"status": "success", "task": updated_task}

@app.post("/api/tasks", dependencies=[Depends(auth.require_auth)])
async def create_task_endpoint(req: CreateTaskRequest):
    """Direct manual creation of a task without NLP parsing."""
    if req.due_date:
        due_d = req.due_date.split("T")[0].split(" ")[0]
        if database.is_day_sealed(due_d):
            raise HTTPException(status_code=403, detail="Cannot add tasks to a day that has already been sealed and wrapped up.")
    created = database.create_task(
        title=req.title,
        description=req.description or "",
        project_name=req.project_name,
        tier=req.tier or "focus",
        due_date=req.due_date,
        is_time_sensitive=req.is_time_sensitive,
        course_id=req.course_id,
    )
    return {"status": "success", "task": created}

@app.post("/api/tasks/{task_id}/reopen", dependencies=[Depends(auth.require_auth)])
async def reopen_task_endpoint(task_id: int, request: Request):
    """Restores a completed task back to pending."""
    existing_task = database.get_task_by_id(task_id)
    if existing_task and existing_task.get("due_date"):
        client_now = get_client_now(request)
        today_str = client_now.strftime("%Y-%m-%d")
        completed_at_raw = existing_task.get("completed_at")
        completed_day = str(completed_at_raw).split("T")[0].split(" ")[0] if completed_at_raw else None
        
        try:
            task_date = datetime.date.fromisoformat(existing_task["due_date"].split("T")[0].split(" ")[0])
            task_day_str = task_date.strftime("%Y-%m-%d")
            is_sealed = database.is_day_sealed(task_day_str)
            is_past = (task_date < client_now.date())

            is_overdue_rollover_reopen = bool(
                completed_day == today_str
                and is_past
                and not database.is_day_sealed(today_str)
            )

            if is_sealed and not is_overdue_rollover_reopen:
                raise HTTPException(status_code=403, detail="Cannot reopen tasks on a day that has already been sealed.")
            elif is_past and not is_overdue_rollover_reopen:
                raise HTTPException(status_code=403, detail="Historical records from past days are locked and uneditable to preserve productivity score integrity.")
        except HTTPException:
            raise
        except (ValueError, TypeError):
            pass
    database.reopen_task(task_id)
    return {"status": "success"}

@app.delete("/api/tasks/{task_id}", dependencies=[Depends(auth.require_auth)])
async def delete_task(task_id: int):
    existing_task = database.get_task_by_id(task_id)
    if existing_task and existing_task.get("due_date"):
        try:
            task_date = datetime.date.fromisoformat(existing_task["due_date"].split("T")[0].split(" ")[0])
            if database.is_day_sealed(task_date.strftime("%Y-%m-%d")):
                raise HTTPException(status_code=403, detail="Cannot delete tasks from a day that has been sealed.")
        except HTTPException:
            raise
        except (ValueError, TypeError):
            pass
    conn = database.get_connection()
    with conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    database.remove_from_daily_order(task_id, "task")
    return {"status": "success"}

@app.patch("/api/tasks/{task_id}/toggle-time-sensitive", dependencies=[Depends(auth.require_auth)])
async def toggle_task_time_sensitive_endpoint(task_id: int):
    task = database.toggle_task_time_sensitive(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": "success", "task": task}

@app.get("/api/daily-intel", dependencies=[Depends(auth.require_auth)])
async def get_daily_intel_endpoint(date: Optional[str] = None, refresh: bool = False, hour: Optional[int] = None, minute: Optional[int] = None):
    profile = get_user_profile()
    user_name = profile.get("user_name", "User")
    target = datetime.date.fromisoformat(date) if date else datetime.date.today()
    return await daily_intel.get_or_generate_daily_intel(target, user_name, force_refresh=refresh, client_hour=hour, client_minute=minute)

# --- Events & Reminders Routes ---

@app.get("/api/events", dependencies=[Depends(auth.require_auth)])
async def get_events(date: Optional[str] = None):
    target = datetime.date.fromisoformat(date) if date else None
    return database.get_events_for_day(target)

@app.post("/api/events", dependencies=[Depends(auth.require_auth)])
async def create_event_endpoint(req: CreateEventRequest):
    """Direct manual creation of a scheduled event."""
    if req.start_time:
        ev_d = req.start_time.split("T")[0].split(" ")[0]
        if database.is_day_sealed(ev_d):
            raise HTTPException(status_code=403, detail="Cannot add events to a day that has already been sealed.")
    created = database.create_event(
        title=req.title,
        start_time=req.start_time,
        end_time=req.end_time,
        description=req.description or "",
        project_name=req.project_name,
        recurrence=req.recurrence
    )
    _schedule_gcal_push(created)
    return {"status": "success", "event": created}

@app.patch("/api/events/{event_id}/status", dependencies=[Depends(auth.require_auth)])
async def update_event_status_endpoint(event_id: int, req: UpdateEventStatusRequest):
    """Updates status of a scheduled event (e.g. check off as completed)."""
    conn = database.get_connection()
    ev_row = conn.execute("SELECT start_time FROM events WHERE id = ?", (event_id,)).fetchone()
    if ev_row and ev_row["start_time"]:
        ev_d = ev_row["start_time"].split("T")[0].split(" ")[0]
        if database.is_day_sealed(ev_d):
            raise HTTPException(status_code=403, detail="Cannot modify events on a day that has already been sealed.")
    updated = database.update_event_status(event_id, req.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"status": "success", "event": updated}

@app.delete("/api/events/{event_id}", dependencies=[Depends(auth.require_auth)])
async def delete_event_endpoint(event_id: int):
    """Deletes an event."""
    conn = database.get_connection()
    ev_row = conn.execute("SELECT gcal_event_id, gcal_calendar_id FROM events WHERE id = ?", (event_id,)).fetchone()
    with conn:
        conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    if ev_row and (ev_row["gcal_event_id"] or "").strip():
        _schedule_gcal_delete(ev_row["gcal_event_id"], ev_row["gcal_calendar_id"] or "")
    return {"status": "success"}

@app.get("/api/reminders", dependencies=[Depends(auth.require_auth)])
async def get_reminders(date: Optional[str] = None):
    target = datetime.date.fromisoformat(date) if date else None
    return database.get_reminders_for_day(target)

@app.post("/api/reminders", dependencies=[Depends(auth.require_auth)])
async def create_reminder_endpoint(req: CreateReminderRequest):
    """Direct manual creation of a reminder."""
    rem_d = None
    if req.reminder_date:
        rem_d = req.reminder_date.split("T")[0].split(" ")[0]
        if database.is_day_sealed(rem_d):
            raise HTTPException(status_code=403, detail="Cannot add reminders to a day that has already been sealed.")
    created = database.create_reminder(
        title=req.title,
        details=req.details or "",
        reminder_date=rem_d or req.reminder_date,
        task_id=req.task_id
    )
    return {"status": "success", "reminder": created}

@app.post("/api/reminders/{reminder_id}/append-to-task", dependencies=[Depends(auth.require_auth)])
async def append_reminder(reminder_id: int, req: AppendReminderRequest):
    database.append_reminder_to_task(reminder_id, req.task_id)
    return {"status": "success"}

@app.patch("/api/reminders/{reminder_id}/toggle", dependencies=[Depends(auth.require_auth)])
async def toggle_reminder(reminder_id: int):
    conn = database.get_connection()
    with conn:
        conn.execute("UPDATE reminders SET is_done = CASE WHEN is_done = 1 THEN 0 ELSE 1 END WHERE id = ?", (reminder_id,))
    return {"status": "success"}

@app.delete("/api/reminders/{reminder_id}", dependencies=[Depends(auth.require_auth)])
async def delete_reminder_endpoint(reminder_id: int):
    """Deletes a reminder."""
    conn = database.get_connection()
    with conn:
        conn.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
    return {"status": "success"}

# --- Exploded View & Projects Routes ---

@app.get("/api/exploded", dependencies=[Depends(auth.require_auth)])
async def exploded_view():
    return database.get_exploded_view()

@app.get("/api/projects", dependencies=[Depends(auth.require_auth)])
async def list_projects():
    return database.get_all_projects()

@app.post("/api/projects", dependencies=[Depends(auth.require_auth)])
async def create_project_endpoint(req: CreateProjectRequest):
    """Direct manual creation of a new project."""
    created = database.create_project(
        name=req.name,
        description=req.description or "",
        color=req.color,
        category=req.category or "External",
        initial_task=req.initial_task,
        course_id=req.course_id,
    )
    return {"status": "success", "project": created}

@app.delete("/api/projects/{project_id}", dependencies=[Depends(auth.require_auth)])
async def delete_project_endpoint(project_id: int):
    """Permanently deletes a project and unlinks subtasks."""
    database.delete_project(project_id)
    return {"status": "success", "success": True}

@app.post("/api/projects/{project_id}/complete", dependencies=[Depends(auth.require_auth)])
async def complete_project_endpoint(project_id: int):
    """Marks a project complete, wraps up subtasks, and records completion timestamp."""
    database.complete_project(project_id, complete_subtasks=True)
    return {"status": "success"}

@app.post("/api/projects/{project_id}/reopen", dependencies=[Depends(auth.require_auth)])
async def reopen_project_endpoint(project_id: int):
    """Restores a completed project back to active."""
    database.reopen_project(project_id)
    return {"status": "success"}

# --- Notes Routes ---

@app.get("/api/notes", dependencies=[Depends(auth.require_auth)])
async def list_notes():
    return database.get_notes()

@app.post("/api/notes", dependencies=[Depends(auth.require_auth)])
async def save_note_endpoint(req: SaveNoteRequest):
    saved = database.save_note(
        title=req.title,
        content=req.content,
        note_id=req.id,
        project_name=req.project_name,
        event_id=req.event_id,
        event_title=req.event_title,
        folder_name=req.folder_name,
        update_links=req.update_links,
    )
    return {"status": "success", "note": saved}

@app.get("/api/note-folders", dependencies=[Depends(auth.require_auth)])
async def list_note_folders():
    return database.get_note_folders()

@app.post("/api/note-folders", dependencies=[Depends(auth.require_auth)])
async def create_note_folder_endpoint(req: CreateNoteFolderRequest):
    clean = (req.name or "").strip()
    if not clean:
        raise HTTPException(status_code=400, detail="Folder name is required")
    folder = database.create_note_folder(clean)
    return {"status": "success", "folder": folder}

@app.delete("/api/note-folders/{folder_name}", dependencies=[Depends(auth.require_auth)])
async def delete_note_folder_endpoint(folder_name: str):
    deleted = database.delete_note_folder(folder_name)
    return {"status": "success", "deleted": deleted}

@app.post("/api/notes/bulk-move", dependencies=[Depends(auth.require_auth)])
async def bulk_move_notes_endpoint(req: BulkMoveNotesRequest):
    moved = database.bulk_move_notes(
        note_ids=req.note_ids,
        project_name=req.project_name,
        folder_name=req.folder_name,
        event_id=req.event_id,
        event_title=req.event_title,
    )
    return {"status": "success", "moved": moved}

@app.post("/api/notes/bulk-delete", dependencies=[Depends(auth.require_auth)])
async def bulk_delete_notes_endpoint(req: BulkDeleteNotesRequest):
    deleted = database.bulk_delete_notes(req.note_ids)
    return {"status": "success", "deleted": deleted}

@app.get("/api/notes/pins", dependencies=[Depends(auth.require_auth)])
async def list_all_note_pins(
    provider: Optional[str] = None,
    note_id: Optional[int] = None,
    q: Optional[str] = None,
):
    pins = database.get_all_note_pins(provider=provider, note_id=note_id, q=q)
    return {"pins": pins, "total": len(pins)}

@app.post("/api/notes/pins", dependencies=[Depends(auth.require_auth)])
async def create_standalone_note_pin(req: NotePinCreateRequest):
    try:
        pin = database.create_note_pin(
            note_id=req.note_id,
            provider=req.provider,
            title=req.title,
            item_kind=req.item_kind,
            linked_item_id=req.linked_item_id,
            external_id=req.external_id,
            subtitle=req.subtitle,
            snippet=req.snippet,
            external_url=req.external_url,
            mime_type=req.mime_type,
            meta=req.meta,
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    return {"status": "success", "pin": pin}

@app.delete("/api/notes/pins/{pin_id}", dependencies=[Depends(auth.require_auth)])
async def delete_note_pin_global(pin_id: int):
    deleted = database.delete_note_pin(pin_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Pin not found")
    return {"status": "success", "deleted": deleted}

@app.get("/api/notes/{note_id}/pins", dependencies=[Depends(auth.require_auth)])
async def list_note_pins(note_id: int):
    pins = database.get_note_pins(note_id)
    return {"note_id": note_id, "pins": pins}

@app.post("/api/notes/{note_id}/pins", dependencies=[Depends(auth.require_auth)])
async def create_note_pin_endpoint(note_id: int, req: NotePinCreateRequest):
    try:
        pin = database.create_note_pin(
            note_id=note_id,
            provider=req.provider,
            title=req.title,
            item_kind=req.item_kind,
            linked_item_id=req.linked_item_id,
            external_id=req.external_id,
            subtitle=req.subtitle,
            snippet=req.snippet,
            external_url=req.external_url,
            mime_type=req.mime_type,
            meta=req.meta,
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    return {"status": "success", "pin": pin, "pins": database.get_note_pins(note_id)}

@app.delete("/api/notes/{note_id}/pins/{pin_id}", dependencies=[Depends(auth.require_auth)])
async def delete_note_pin_scoped(note_id: int, pin_id: int):
    deleted = database.delete_note_pin(pin_id, note_id=note_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Pin not found for note")
    return {"status": "success", "deleted": deleted}

@app.delete("/api/notes/{note_id}", dependencies=[Depends(auth.require_auth)])
async def delete_note(note_id: int):
    conn = database.get_connection()
    with conn:
        conn.execute("DELETE FROM note_linked_pins WHERE note_id = ?", (note_id,))
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    return {"status": "success"}

# --- History & Unorganized Queue Routes ---

@app.get("/api/history", dependencies=[Depends(auth.require_auth)])
async def view_history():
    return database.get_history_archive()

@app.get("/api/unorganized", dependencies=[Depends(auth.require_auth)])
@app.get("/api/unorganised", dependencies=[Depends(auth.require_auth)])
async def list_unorganized():
    return database.get_unorganized_items()

@app.post("/api/unorganized", dependencies=[Depends(auth.require_auth)])
@app.post("/api/unorganised", dependencies=[Depends(auth.require_auth)])
async def create_unorganized_item_endpoint(req: CreateUnorganizedRequest):
    """Directly adds a new item to the unorganised queue via manual entry."""
    raw_text = (req.raw_input or req.title or "").strip()
    if not raw_text:
        raise HTTPException(status_code=400, detail="Text or title is required for unorganised item")
    if req.description and not req.description.startswith("[Unorganised Routing Note:"):
        raw_text = f"{raw_text}: {req.description.strip()}"
    date_val = req.due_date or req.parsed_date
    proj_val = req.project_name or req.suggested_project
    tier_val = req.tier or req.suggested_tier or "focus"
    item = database.add_to_unorganized_queue(
        raw_input=raw_text,
        parsed_date=date_val,
        suggested_type="task",
        suggested_tier=tier_val,
        suggested_project=proj_val,
        reasoning=req.reasoning or "Manual direct entry",
        confidence=1.0
    )
    return {"status": "success", "item": item}

@app.post("/api/unorganized/{item_id}/resolve", dependencies=[Depends(auth.require_auth)])
@app.post("/api/unorganised/{item_id}/resolve", dependencies=[Depends(auth.require_auth)])
async def resolve_unorganized(item_id: int, req: ResolveUnorganizedRequest):
    conn = database.get_connection()
    row = conn.execute("SELECT * FROM unorganized_queue WHERE id = ?", (item_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Item not found")

    today_str = datetime.date.today().strftime("%Y-%m-%d")
    effective_due_date = req.due_date or row["parsed_date"] or f"{today_str} 23:59:00"

    # Historical lock protection: cannot triage unorganized items into locked past days
    try:
        check_date = datetime.date.fromisoformat(effective_due_date.split("T")[0].split(" ")[0])
        if check_date < datetime.date.today():
            effective_due_date = f"{today_str} 23:59:00"
    except (ValueError, TypeError):
        pass

    assigned_project = req.project_name or row["suggested_project"]

    created = None
    if req.entity_type == "task":
        created = database.create_task(
            title=req.title,
            tier=req.tier or "focus",
            project_name=assigned_project,
            due_date=effective_due_date
        )
    elif req.entity_type == "event":
        created = database.create_event(
            title=req.title,
            start_time=effective_due_date,
            end_time=req.end_time,
            project_name=assigned_project
        )
    elif req.entity_type == "reminder":
        rem_date = effective_due_date.split(" ")[0] if effective_due_date else today_str
        created = database.create_reminder(
            title=req.title,
            reminder_date=rem_date
        )
    elif req.entity_type == "project":
        created = database.get_or_create_project(req.title)

    with conn:
        conn.execute("UPDATE unorganized_queue SET status = 'processed' WHERE id = ?", (item_id,))

    return {"status": "success", "entity": created}

@app.patch("/api/unorganized/{item_id}", dependencies=[Depends(auth.require_auth)])
@app.patch("/api/unorganised/{item_id}", dependencies=[Depends(auth.require_auth)])
async def update_unorganized_item_endpoint(item_id: int, req: UpdateUnorganizedRequest):
    """Directly updates title, notes, date, project, or tier of an item in the unorganised queue."""
    conn = database.get_connection()
    row = conn.execute("SELECT * FROM unorganized_queue WHERE id = ?", (item_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Unorganised item not found")

    raw_text = req.title.strip() if (req.title is not None and req.title.strip()) else row["raw_input"]
    if req.description and not req.description.startswith("[Unorganised Routing Note:"):
        raw_text = f"{raw_text}: {req.description.strip()}"

    parsed_date = req.due_date if req.due_date is not None else row["parsed_date"]
    suggested_project = req.project_name if req.project_name is not None else row["suggested_project"]
    suggested_tier = req.tier if req.tier is not None else row["suggested_tier"]

    with conn:
        conn.execute("""
            UPDATE unorganized_queue
            SET raw_input = ?, parsed_date = ?, suggested_project = ?, suggested_tier = ?
            WHERE id = ?
        """, (raw_text, parsed_date, suggested_project, suggested_tier, item_id))

    updated = conn.execute("SELECT * FROM unorganized_queue WHERE id = ?", (item_id,)).fetchone()
    return {"status": "success", "item": dict(updated)}

@app.delete("/api/unorganized/{item_id}", dependencies=[Depends(auth.require_auth)])
@app.delete("/api/unorganised/{item_id}", dependencies=[Depends(auth.require_auth)])
async def delete_unorganized_item_endpoint(item_id: int):
    success = database.delete_unorganized_item(item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Unorganised item not found")
    return {"status": "success", "message": "Item deleted from unorganised queue"}

def _classify_media_type(suffix: str) -> str:
    s = suffix.lower()
    if s in [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".avif", ".ico"]:
        return "image"
    elif s in [".mp4", ".webm", ".mov", ".avi", ".mkv", ".m4v"]:
        return "video"
    elif s in [".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac", ".wma"]:
        return "audio"
    elif s in [".pdf"]:
        return "pdf"
    elif s in [".zip", ".tar", ".gz", ".7z", ".rar"]:
        return "archive"
    return "file"

@app.get("/api/notes/media", dependencies=[Depends(auth.require_auth)])
async def list_notes_media():
    """Lists all uploaded media assets stored in the scratchpad media folder."""
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    media_items = []
    try:
        entries = sorted(MEDIA_DIR.iterdir(), key=lambda p: p.stat().st_mtime if p.exists() else 0, reverse=True)
        for item in entries:
            if item.is_file():
                try:
                    stat = item.stat()
                    name = item.name
                    display_name = name
                    parts = name.split("_", 1)
                    if len(parts) == 2 and len(parts[0]) == 12:
                        display_name = parts[1]
                    
                    media_type = _classify_media_type(item.suffix)
                    media_items.append({
                        "filename": name,
                        "display_name": display_name,
                        "url": f"/static/media/{name}",
                        "size_bytes": stat.st_size,
                        "size_formatted": database.format_bytes(stat.st_size),
                        "media_type": media_type,
                        "created_at": datetime.datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
                except Exception:
                    pass
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read media folder: {e}")

    total_bytes = sum(m["size_bytes"] for m in media_items)
    return {
        "status": "success",
        "media": media_items,
        "count": len(media_items),
        "total_bytes": total_bytes,
        "total_formatted": database.format_bytes(total_bytes)
    }

@app.post("/api/notes/upload-media", dependencies=[Depends(auth.require_auth)])
async def upload_notes_media(file: UploadFile = File(...)):
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    suffix = Path(file.filename or "upload").suffix
    safe_name = f"{uuid.uuid4().hex[:12]}_{Path(file.filename or 'file').stem}{suffix}"
    dest_path = MEDIA_DIR / safe_name
    contents = await file.read()
    with open(dest_path, "wb") as f:
        f.write(contents)
    media_type = _classify_media_type(suffix)
    return {
        "status": "success",
        "url": f"/static/media/{safe_name}",
        "filename": file.filename or safe_name,
        "safe_name": safe_name,
        "media_type": media_type,
        "size_bytes": len(contents),
        "size_formatted": database.format_bytes(len(contents))
    }

@app.delete("/api/notes/media/{filename}", dependencies=[Depends(auth.require_auth)])
async def delete_notes_media(filename: str):
    """Deletes a specific media asset from the scratchpad media folder."""
    safe_name = Path(filename).name
    target = MEDIA_DIR / safe_name
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Media file not found")
    try:
        target.unlink()
        return {"status": "success", "message": f"Deleted {safe_name}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete media file: {e}")

# --- Daily Sequence & Tasking Priority Order ---

@app.get("/api/daily-order", dependencies=[Depends(auth.require_auth)])
async def get_daily_order_endpoint(request: Request, date: Optional[str] = None):
    client_now = get_client_now(request)
    if not date:
        date = client_now.date().strftime("%Y-%m-%d")
    order = database.get_daily_order(date, today_date=client_now.date())
    return {"status": "success", "date": date, "order": order, "items": order}

@app.post("/api/daily-order", dependencies=[Depends(auth.require_auth)])
async def save_daily_order_endpoint(req: DailyOrderRequest):
    order = database.save_daily_order(req.date, req.get_order_list())
    return {"status": "success", "date": req.date, "order": order, "items": order}

# --- Backup Route ---

def _resolve_backup_dir(config: Dict[str, Any]) -> Path:
    raw = Path(config.get("backup_dir", "./backups"))
    if raw.is_absolute() or raw.exists():
        return raw
    return BASE_DIR / raw

@app.get("/api/backups", dependencies=[Depends(auth.require_auth)])
async def list_backups():
    """Lists available backup archives and current backup schedule/destination metadata."""
    config = get_or_create_config()
    backup_dir = _resolve_backup_dir(config)
    files: List[Path] = []
    if backup_dir.exists() and backup_dir.is_dir():
        candidates = list(backup_dir.glob("PETTR_*.zip")) + list(backup_dir.glob("PETTR_*.tar.gz"))
        files = sorted([p for p in candidates if p.is_file()], key=lambda p: (p.stat().st_mtime, p.name), reverse=True)

    archives = []
    for p in files:
        st = p.stat()
        size_bytes = st.st_size
        size_display = (
            f"{size_bytes / (1024 * 1024):.2f} MB"
            if size_bytes >= 1024 * 1024
            else f"{max(1, round(size_bytes / 1024))} KB"
        )
        archives.append({
            "filename": p.name,
            "size_bytes": size_bytes,
            "size_display": size_display,
            "modified_at": datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
            "mtime": st.st_mtime,
        })

    return {
        "backup_dir": str(backup_dir),
        "backup_interval_days": int(config.get("backup_interval_days", 7)),
        "gdrive_remote": config.get("gdrive_remote", "gdrive:PETTR_Backups"),
        "last_backup_timestamp": config.get("last_backup_timestamp"),
        "archives": archives,
    }

@app.post("/api/backup/now", dependencies=[Depends(auth.require_auth)])
async def manual_backup():
    res = run_backup()
    return res

@app.get("/api/backup/download/{filename}", dependencies=[Depends(auth.require_auth)])
async def download_backup(filename: str):
    config = get_or_create_config()
    backup_dir = _resolve_backup_dir(config)
    if filename in ("latest", "pettr_backup_latest.tar.gz", "pettr_backup_latest.zip"):
        backup_files = sorted(backup_dir.glob("PETTR_*"), key=lambda p: p.stat().st_mtime, reverse=True) if backup_dir.exists() else []
        if not backup_files:
            raise HTTPException(status_code=404, detail="No backup files exist yet")
        file_path = backup_files[0]
        filename = file_path.name
    else:
        if ".." in filename or "/" in filename or "\\" in filename:
            raise HTTPException(status_code=400, detail="Invalid backup filename")
        file_path = backup_dir / filename
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Backup file not found")
    media_type = "application/zip" if file_path.suffix == ".zip" else "application/gzip"
    return FileResponse(path=str(file_path), filename=filename, media_type=media_type)

# --- Server Storage Diagnostics ---

@app.get("/api/system/storage", dependencies=[Depends(auth.require_auth)])
async def get_storage_metrics():
    """Returns real-time server storage breakdown: database, media, backups, codebase, and disk usage."""
    return await asyncio.to_thread(database.get_storage_breakdown)

# --- Network & Tailscale Live Diagnostics ---

@app.get("/api/network/status")
async def get_network_diagnostics(request: Request):
    """Returns live Tailscale connection status, local LAN IP, and MagicDNS name."""
    return network.get_network_status(request=request)

# --- Rich Text Morning Briefing ---

@app.get("/api/briefing/text", dependencies=[Depends(auth.require_auth)])
async def get_rich_briefing_text(date: Optional[str] = None):
    """Returns structured markdown morning briefing for quick 20s reading."""
    target = datetime.date.fromisoformat(date) if date else None
    text = database.get_rich_text_briefing(target)
    return {"status": "success", "markdown": text}

@app.get("/api/snapshot/briefing", dependencies=[Depends(auth.require_auth)])
async def get_snapshot_briefing(request: Request, date: Optional[str] = None, hour: Optional[int] = None):
    """Returns lock-in status, procedural natural-language Snapshot briefing, and factual witty remark."""
    client_now = get_client_now(request)
    target = datetime.date.fromisoformat(date) if date else client_now.date()
    date_str = target.strftime("%Y-%m-%d")
    eff_hour = hour if hour is not None else client_now.hour
    profile = get_user_profile()
    user_name = profile.get("user_name", "User")

    lock_info = database.get_snapshot_lock(date_str)
    is_past_day = target < client_now.date()
    effective_locked = True if is_past_day else bool(lock_info.get("is_locked"))
    briefing = database.build_procedural_snapshot_briefing(target, today_date=client_now.date())
    remark_text = lock_info.get("llm_remark")
    remark_source = lock_info.get("remark_source") or "curated"
    if not remark_text:
        remark_text = daily_intel.get_curated_snapshot_remark(
            briefing.get("counts") or {},
            target_date=target,
            user_name=user_name,
            client_hour=eff_hour,
        )
        remark_source = "curated"
    briefing["remark"] = {"text": remark_text, "source": remark_source}
    briefing["copy_text"] = database.format_locked_snapshot_copy_text(briefing, remark_text=remark_text)
    return {
        "status": "success",
        "date": date_str,
        "is_locked": effective_locked,
        "auto_locked": is_past_day,
        "locked_at": lock_info.get("locked_at"),
        "briefing": briefing,
        "remark": briefing["remark"],
    }

@app.post("/api/snapshot/lock", dependencies=[Depends(auth.require_auth)])
async def toggle_snapshot_lock_endpoint(req: SnapshotLockRequest, request: Request):
    """Locks in or unlocks the procedural Snapshot briefing for the selected date and refreshes LLM outlook remark."""
    client_now = get_client_now(request)
    target = datetime.date.fromisoformat(req.date) if req.date else client_now.date()
    date_str = target.strftime("%Y-%m-%d")
    eff_hour = req.hour if req.hour is not None else client_now.hour
    profile = get_user_profile()
    user_name = profile.get("user_name", "User")

    briefing = database.build_procedural_snapshot_briefing(target, today_date=client_now.date())
    existing_lock = database.get_snapshot_lock(date_str)

    if req.locked:
        if req.refresh_remark or not existing_lock.get("llm_remark"):
            remark_obj = await daily_intel.generate_snapshot_witty_remark(
                briefing=briefing,
                target_date=target,
                user_name=user_name,
                client_hour=eff_hour,
            )
            remark_text = remark_obj.get("text", "")
            remark_source = remark_obj.get("source", "curated")
        else:
            remark_text = existing_lock.get("llm_remark")
            remark_source = existing_lock.get("remark_source") or "curated"
        lock_info = database.set_snapshot_lock(
            date_str,
            is_locked=True,
            llm_remark=remark_text,
            remark_source=remark_source,
        )
    else:
        lock_info = database.set_snapshot_lock(date_str, is_locked=False)
        remark_text = lock_info.get("llm_remark") or daily_intel.get_curated_snapshot_remark(
            briefing.get("counts") or {},
            target_date=target,
            user_name=user_name,
            client_hour=eff_hour,
        )
        remark_source = lock_info.get("remark_source") or "curated"

    briefing["remark"] = {"text": remark_text, "source": remark_source}
    briefing["copy_text"] = database.format_locked_snapshot_copy_text(briefing, remark_text=remark_text)
    return {
        "status": "success",
        "date": date_str,
        "is_locked": bool(lock_info.get("is_locked")),
        "locked_at": lock_info.get("locked_at"),
        "briefing": briefing,
        "remark": briefing["remark"],
    }

# --- Entity Detail & Re-sorting / Conversion ---

@app.get("/api/entities/{entity_type}/{entity_id}", dependencies=[Depends(auth.require_auth)])
async def get_entity(entity_type: str, entity_id: int):
    item = database.get_entity_detail(entity_type, entity_id)
    if not item:
        raise HTTPException(status_code=404, detail="Entity not found")
    return {"status": "success", "entity": item}

@app.post("/api/entities/reclassify", dependencies=[Depends(auth.require_auth)])
async def reclassify_item(req: ReclassifyRequest, request: Request):
    """Edits details or re-sorts item between Task (Focus/Trivial), Event, Reminder, Project, and Unorganised."""
    client_now = get_client_now(request)
    prev_gcal_id = ""
    prev_cal_id = ""
    if req.from_type.strip().lower() == "event" and req.to_type.strip().lower() != "event":
        conn = database.get_connection()
        row = conn.execute("SELECT gcal_event_id, gcal_calendar_id FROM events WHERE id = ?", (req.from_id,)).fetchone()
        if row:
            prev_gcal_id = row["gcal_event_id"] or ""
            prev_cal_id = row["gcal_calendar_id"] or ""
    result = database.reclassify_entity(
        from_type=req.from_type,
        from_id=req.from_id,
        to_type=req.to_type,
        title=req.title,
        description=req.description or "",
        project_name=req.project_name,
        tier=req.tier or "focus",
        due_date=req.due_date,
        end_time=req.end_time,
        status=req.status or "pending",
        recurrence=req.recurrence,
        color=req.color,
        category=req.category,
        is_time_sensitive=req.is_time_sensitive,
        completed_at_str=client_now.strftime("%Y-%m-%d %H:%M:%S"),
        course_id=req.course_id,
        clear_course=req.clear_course,
    )
    if prev_gcal_id:
        _schedule_gcal_delete(prev_gcal_id, prev_cal_id)
    if req.to_type.strip().lower() == "event" and isinstance(result, dict) and result.get("entity"):
        _schedule_gcal_push(result["entity"])
    return result

# --- Productivity & Focus Telemetry Metrics Routes ---

@app.get("/api/productivity", dependencies=[Depends(auth.require_auth)])
async def get_productivity():
    """Returns weekly (Monday-Sunday) and monthly task completion rates and streak stats."""
    return database.get_productivity_stats()

@app.post("/api/focus/log", dependencies=[Depends(auth.require_auth)])
async def log_focus_session_endpoint(req: FocusSessionLogRequest):
    """Logs a completed focus period into focus telemetry."""
    if req.duration_seconds < 1:
        raise HTTPException(status_code=400, detail="Duration must be at least 1 second.")
    session = database.log_focus_session(
        task_id=req.task_id,
        task_title=req.task_title or "Deep Work Focus Session",
        project_name=req.project_name or "General",
        duration_seconds=req.duration_seconds,
        target_seconds=req.target_seconds or 0,
        completed_task=bool(req.completed_task),
        started_at=req.started_at,
        completed_at=req.completed_at
    )
    return {"success": True, "session": session}

@app.get("/api/focus/metrics", dependencies=[Depends(auth.require_auth)])
async def get_focus_metrics_endpoint(weeks: int = 4):
    """Returns weekly focus hours and telemetry metrics."""
    return database.get_focus_metrics(weeks=weeks)

@app.get("/api/focus/sessions", dependencies=[Depends(auth.require_auth)])
async def get_focus_sessions_endpoint(limit: int = 50, offset: int = 0):
    """Returns recent focus sessions history."""
    return database.get_focus_sessions_history(limit=limit, offset=offset)

@app.post("/api/debrief/seal", dependencies=[Depends(auth.require_auth)])
async def seal_day_endpoint(request: Request):
    payload = await request.json()
    date_str = payload.get("date")
    if not date_str:
        today = get_effective_today(request)
        date_str = today.strftime("%Y-%m-%d")
    completion_rate = int(payload.get("completion_rate", 100))
    total_tasks = int(payload.get("total_tasks", 0))
    completed_tasks = int(payload.get("completed_tasks", 0))
    retro_notes = payload.get("retro_notes", "")
    res = database.seal_day(date_str, completion_rate, total_tasks, completed_tasks, retro_notes)
    return res

@app.get("/api/debrief/seal-status", dependencies=[Depends(auth.require_auth)])
async def get_seal_status(request: Request, date: Optional[str] = None):
    if not date:
        today = get_effective_today(request)
        date = today.strftime("%Y-%m-%d")
    is_sealed = database.is_day_sealed(date)
    seal = database.get_day_seal(date)
    return {
        "date": date,
        "is_sealed": is_sealed,
        "completion_rate": seal["completion_rate"] if seal else None,
        "seal": seal
    }

# --- Scalable Timeline Routes (Day, Month, Year) ---

@app.get("/api/timeline", dependencies=[Depends(auth.require_auth)])
async def timeline_data(scale: str = "day", year: Optional[int] = None, month: Optional[int] = None, day: Optional[int] = None, start_date: Optional[str] = None, end_date: Optional[str] = None, days_around: Optional[int] = None):
    return database.get_timeline_data(scale=scale, year=year, month=month, day=day, start_date=start_date, end_date=end_date, days_around=days_around)


# --- Timeline Google Calendar Sync Routes (Events ONLY — Never Tasks or Reminders) ---

class GCalConfigRequest(BaseModel):
    mode: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    ics_url: Optional[str] = None
    calendar_id: Optional[str] = None
    calendar_name: Optional[str] = None
    enabled: Optional[bool] = None
    push_enabled: Optional[bool] = None
    sync_interval_minutes: Optional[int] = None


class GCalSyncRequest(BaseModel):
    ics_content: Optional[str] = None


def _derive_gcal_redirect_uri(request: Request) -> str:
    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "http").split(",")[0].strip()
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc).split(",")[0].strip()
    return f"{proto}://{host}/api/integrations/gcal/callback"


@app.get("/api/integrations/gcal", dependencies=[Depends(auth.require_auth)])
async def get_gcal_integration_status(request: Request):
    """Returns Google Calendar Timeline sync config & connection status (no secrets)."""
    return {
        "status": "success",
        "events_only": True,
        "redirect_uri": _derive_gcal_redirect_uri(request),
        "gcal": database.get_or_init_gcal_config(),
    }


@app.put("/api/integrations/gcal/config", dependencies=[Depends(auth.require_auth)])
async def save_gcal_integration_config(req: GCalConfigRequest):
    """Saves encrypted Google OAuth Client credentials or .ics feed config cleanly."""
    if req.client_id is not None and req.client_secret is not None and req.client_id.strip() and req.client_secret.strip():
        database.save_webview_credentials("gcal_oauth_client", req.client_id.strip(), req.client_secret.strip())
    elif req.client_id is not None and req.client_id.strip():
        existing = database.get_decrypted_webview_credentials("gcal_oauth_client")
        if existing and existing.get("password"):
            database.save_webview_credentials("gcal_oauth_client", req.client_id.strip(), existing["password"])

    cfg = database.save_gcal_config(
        mode=req.mode,
        calendar_id=req.calendar_id,
        calendar_name=req.calendar_name,
        ics_url=req.ics_url,
        enabled=req.enabled,
        push_enabled=req.push_enabled,
        sync_interval_minutes=req.sync_interval_minutes,
    )
    return {"status": "success", "gcal": cfg}


@app.get("/api/integrations/gcal/auth-url", dependencies=[Depends(auth.require_auth)])
async def get_gcal_auth_url(request: Request):
    """Builds CSRF-protected Google OAuth 2.0 authorization URL using request origin as redirect URI."""
    redirect_uri = _derive_gcal_redirect_uri(request)
    res = gcal_sync.build_oauth_authorize_url(redirect_uri)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error") or "OAuth not configured")
    return {"status": "success", "auth_url": res["auth_url"], "redirect_uri": redirect_uri}


@app.get("/api/integrations/gcal/callback")
async def handle_gcal_oauth_callback(
    request: Request,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
):
    """Receives Google OAuth 2.0 callback, stores encrypted tokens, runs initial event sync & returns to Timeline."""
    if error:
        return RedirectResponse(url=f"/?tab=timeline&gcal=error&reason={error}")
    if not code or not gcal_sync.consume_oauth_state(state):
        return RedirectResponse(url="/?tab=timeline&gcal=error&reason=invalid_state")
    redirect_uri = _derive_gcal_redirect_uri(request)
    ex = await gcal_sync.exchange_oauth_code(code, redirect_uri)
    if not ex.get("ok"):
        database.record_gcal_sync_status("error", error=ex.get("error") or "OAuth exchange failed")
        return RedirectResponse(url="/?tab=timeline&gcal=error&reason=exchange_failed")
    await gcal_sync.sync_gcal_oauth()
    return RedirectResponse(url="/?tab=timeline&gcal=connected")


@app.post("/api/integrations/gcal/sync", dependencies=[Depends(auth.require_auth)])
async def sync_gcal_timeline_now(req: Optional[GCalSyncRequest] = None):
    """Triggers immediate Google Calendar sync into PETTR Timeline events (never creates tasks)."""
    if req and req.ics_content and req.ics_content.strip():
        sync_res = gcal_sync.sync_gcal_ics_text(req.ics_content.strip())
    else:
        sync_res = await gcal_sync.sync_google_calendar()
    return {"status": "success", "sync": sync_res, "gcal": database.get_or_init_gcal_config()}


@app.delete("/api/integrations/gcal", dependencies=[Depends(auth.require_auth)])
async def disconnect_gcal_timeline(purge_imported: bool = False):
    """Disconnects Google Calendar OAuth/.ics sync cleanly."""
    res = database.disconnect_gcal(purge_imported=purge_imported)
    return {"status": "success", "disconnected": res, "gcal": database.get_or_init_gcal_config()}

# --- Sample Data Seeder & Purger ---

@app.post("/api/sample-data/seed", dependencies=[Depends(auth.require_auth)])
async def seed_samples():
    return database.seed_sample_data()

@app.post("/api/sample-data/clear", dependencies=[Depends(auth.require_auth)])
async def clear_samples():
    """Wipes ALL tasks, events, reminders, projects, and the unorganised queue.
    This is a full clean-slate reset intended only for testing / demo purposes."""
    return database.clear_all_data()

# --- Ollama Local LLM Integration & Diagnostics ---

@app.get("/api/llm/status", dependencies=[Depends(auth.require_auth)])
async def get_llm_status():
    """Checks local Ollama server connectivity and installed models across candidate URLs."""
    from backend.parser.llm_classifier import resolve_best_model
    config = get_or_create_config()
    active_model = config.get("ollama_model", "llama3.2:3b")
    candidate_urls = get_ollama_candidate_urls()
    models = []
    online = False
    connected_url = candidate_urls[0] if candidate_urls else "http://localhost:11434"

    for url in candidate_urls:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(2.0, connect=1.0)) as client:
                resp = await client.get(f"{url}/api/tags")
                if resp.status_code == 200:
                    online = True
                    connected_url = url
                    data = resp.json()
                    models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                    break
        except Exception:
            continue

    if online and models and active_model not in models:
        resolved = resolve_best_model(active_model, models)
        if resolved and resolved in models:
            active_model = resolved
            try:
                config["ollama_model"] = resolved
                save_config(config)
            except Exception:
                pass

    return {
        "online": online,
        "ollama_url": connected_url,
        "active_model": active_model,
        "available_models": models,
        "candidate_urls": candidate_urls
    }

@app.post("/api/llm/select", dependencies=[Depends(auth.require_auth)])
async def select_llm_model(req: SelectLlmModelRequest):
    """Sets active Ollama model in config."""
    config = get_or_create_config()
    config["ollama_model"] = req.model
    save_config(config)
    return {"status": "success", "active_model": req.model}

@app.post("/api/llm/test", dependencies=[Depends(auth.require_auth)])
async def test_llm_ping():
    """Runs a test intent classification prompt to measure model latency and connectivity."""
    import time
    from backend.parser.llm_classifier import classify_with_llm
    t0 = time.time()
    res = await classify_with_llm(
        cleaned_text="Schedule engineering sprint review tomorrow at 14:00",
        has_date=True,
        extracted_date_str="tomorrow 14:00",
        active_projects=["IDEA-1 Concept"],
        timeout_seconds=45.0
    )
    elapsed_ms = round((time.time() - t0) * 1000)
    engine_name = res.get("engine", "unknown")
    is_model_online = str(engine_name).lower().startswith("ollama")
    return {
        "status": "success",
        "engine": engine_name,
        "is_model_online": is_model_online,
        "latency_ms": elapsed_ms,
        "sample_result": res,
        "diagnostics": res.get("diagnostics", {})
    }

@app.get("/api/llm/chat/history", dependencies=[Depends(auth.require_auth)])
async def get_horace_chat_history():
    """Returns persistent Cassandra (Cazz) LLM chat history in chronological order."""
    history = database.get_chat_history(limit=60)
    return {"status": "success", "messages": history}

@app.post("/api/llm/chat", dependencies=[Depends(auth.require_auth)])
async def post_horace_chat(req: HoraceChatRequest, request: Request):
    """Chats with Cassandra (Cazz) on the home server via local Ollama and persists the turns."""
    from backend.horace import chat_with_horace
    result = await chat_with_horace(user_message=req.message, model_override=req.model, request=request)
    return {
        "status": "success",
        "reply": result["reply"],
        "model": result.get("model", "unknown"),
        "online": result.get("online", False),
        "message_id": result.get("message_id"),
        "created_at": result.get("created_at")
    }

@app.post("/api/llm/chat/stream", dependencies=[Depends(auth.require_auth)])
async def post_horace_chat_stream(req: HoraceChatRequest, request: Request):
    """Streams Cassandra (Cazz) chat tokens over NDJSON and persists finished turns."""
    from backend.horace import stream_chat_with_horace

    async def _ndjson_gen():
        async for ev in stream_chat_with_horace(user_message=req.message, model_override=req.model, request=request):
            yield json.dumps(ev, ensure_ascii=False) + "\n"

    return StreamingResponse(_ndjson_gen(), media_type="application/x-ndjson")

@app.post("/api/llm/chat/quick-action", dependencies=[Depends(auth.require_auth)])
async def post_horace_quick_action(req: HoraceQuickActionRequest, request: Request):
    """Returns a structured telemetry/focus card with a short personality-flavoured reaction."""
    from backend.horace import run_quick_action
    try:
        result = await run_quick_action(action=req.action, model_override=req.model, request=request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {
        "status": "success",
        "reply": result["reply"],
        "card": result["card"],
        "user_message": result["user_message"],
        "model": result.get("model", "unknown"),
        "online": result.get("online", False),
        "message_id": result.get("message_id"),
        "created_at": result.get("created_at"),
    }

@app.delete("/api/llm/chat/history", dependencies=[Depends(auth.require_auth)])
async def clear_horace_chat_history():
    """Wipes Cassandra (Cazz) persistent chat history."""
    database.clear_chat_history()
    return {"status": "success", "message": "Cassandra (Cazz) chat history wiped"}

# --- Linked Apps: SUTD eDimension (Blackboard Learn) Integration ---

class EdimensionConfigRequest(BaseModel):
    feed_url: Optional[str] = None
    enabled: Optional[bool] = None
    sync_interval_minutes: Optional[int] = None
    auto_create_projects: Optional[bool] = None
    auto_reminders: Optional[bool] = None
    rotate_token: bool = False

class EdimensionSyncRequest(BaseModel):
    ics_content: Optional[str] = None

class EdimensionAnnReadRequest(BaseModel):
    is_read: bool = True

class EdimensionAnnPromoteRequest(BaseModel):
    target_type: str = "task"

class EdimensionPullItemRequest(BaseModel):
    target_tier: str = "focus"
    target_date: Optional[str] = None
    pin_to_daily_order: bool = False

def _edimension_cors_headers(request: Request) -> Dict[str, str]:
    origin = (request.headers.get("origin") or "").strip()
    allowed_origin = origin if origin else "https://edimension.sutd.edu.sg"
    return {
        "Access-Control-Allow-Origin": allowed_origin,
        "Access-Control-Allow-Methods": "POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization, X-PETTR-Ingest-Token",
        "Access-Control-Allow-Private-Network": "true",
        "Vary": "Origin",
    }

@app.get("/api/integrations/edimension", dependencies=[Depends(auth.require_auth)])
async def get_edimension_integration():
    """Returns SUTD eDimension feed config, upcoming synced school activities, announcements, and School courses."""
    return {"status": "success", **database.get_edimension_overview()}

@app.put("/api/integrations/edimension", dependencies=[Depends(auth.require_auth)])
async def update_edimension_integration(req: EdimensionConfigRequest):
    """Saves SUTD eDimension `.ics` feed configuration, sync cadence, toggles, or rotates the ingest bearer token."""
    if req.feed_url is not None:
        cleaned_url = req.feed_url.strip()
        if cleaned_url and not (cleaned_url.startswith("https://") or cleaned_url.startswith("http://")):
            raise HTTPException(status_code=400, detail="Feed URL must begin with https:// or http://")
    database.save_edimension_feed_config(
        feed_url=req.feed_url,
        enabled=req.enabled,
        sync_interval_minutes=req.sync_interval_minutes,
        auto_create_projects=req.auto_create_projects,
        auto_reminders=req.auto_reminders,
        rotate_token=req.rotate_token,
    )
    return {"status": "success", **database.get_edimension_overview()}

@app.post("/api/integrations/edimension/sync", dependencies=[Depends(auth.require_auth)])
async def trigger_edimension_sync(req: Optional[EdimensionSyncRequest] = None):
    """Triggers immediate `.ics` feed sync from eDimension URL or parses pasted/uploaded `ics_content`."""
    if req and req.ics_content:
        result = edimension_sync.sync_edimension_ics_text(req.ics_content)
    else:
        result = await edimension_sync.sync_edimension_feed(force=True)
    return {"sync": result, **database.get_edimension_overview()}

@app.options("/api/integrations/edimension/ingest")
async def options_edimension_ingest(request: Request):
    return Response(status_code=204, headers=_edimension_cors_headers(request))

@app.post("/api/integrations/edimension/ingest")
async def ingest_edimension_companion_payload(request: Request):
    """Receives announcements/courses/deadlines from eDimension browser bookmarklet or manual dialog."""
    has_session = auth.validate_session(request)
    token = (request.headers.get("x-pettr-ingest-token") or "").strip()
    if not token:
        auth_hdr = (request.headers.get("authorization") or "").strip()
        if auth_hdr.lower().startswith("bearer "):
            token = auth_hdr[7:].strip()
    has_token = database.verify_edimension_ingest_token(token) if token else False
    if not (has_session or has_token):
        raise HTTPException(status_code=401, detail="Authentication or valid eDimension ingest token required.")

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload.")
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Payload must be a JSON object.")

    ingest_res = edimension_sync.ingest_edimension_payload(payload)
    body = {"status": "success", "ingest": ingest_res, **database.get_edimension_overview()}
    return JSONResponse(content=body, headers=_edimension_cors_headers(request))

@app.post("/api/integrations/edimension/announcements/{ann_id}/read", dependencies=[Depends(auth.require_auth)])
async def mark_edimension_announcement(ann_id: int, req: EdimensionAnnReadRequest):
    updated = database.mark_edimension_announcement_read(ann_id, is_read=req.is_read)
    if not updated:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"status": "success", "announcement": updated, **database.get_edimension_overview()}

@app.post("/api/integrations/edimension/announcements/{ann_id}/promote", dependencies=[Depends(auth.require_auth)])
async def promote_edimension_announcement_endpoint(ann_id: int, req: EdimensionAnnPromoteRequest):
    res = database.promote_edimension_announcement(ann_id, target_type=req.target_type)
    if not res:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"status": "success", **res, **database.get_edimension_overview()}

@app.delete("/api/integrations/edimension/announcements", dependencies=[Depends(auth.require_auth)])
async def clear_edimension_announcements_endpoint():
    """Clears stored eDimension announcements cleanly."""
    deleted = database.clear_edimension_announcements()
    return {"status": "success", "deleted_announcements": deleted, **database.get_edimension_overview()}

@app.post("/api/integrations/edimension/items/{item_id}/pull", dependencies=[Depends(auth.require_auth)])
async def pull_edimension_item_endpoint(item_id: int, req: EdimensionPullItemRequest):
    """Explicitly pulls an isolated eDimension item onto the PETTR Dashboard (Focus Task, Trivial Task, Event, or Daily Priority)."""
    tier = (req.target_tier or "focus").strip().lower()
    if tier not in {"focus", "trivial", "event"}:
        raise HTTPException(status_code=400, detail="target_tier must be focus, trivial, or event")
    res = database.pull_edimension_item_to_dashboard(
        item_id=item_id,
        target_tier=tier,
        target_date=req.target_date,
        pin_to_daily_order=bool(req.pin_to_daily_order),
    )
    if not res:
        raise HTTPException(status_code=404, detail="eDimension item not found")
    return {"status": "success", **res, **database.get_edimension_overview()}


class CourseRequest(BaseModel):
    course_code: Optional[str] = ""
    course_name: Optional[str] = ""
    term_name: Optional[str] = ""
    color: Optional[str] = ""


class EdimensionItemCourseRequest(BaseModel):
    course_id: Optional[int] = None


@app.get("/api/courses", dependencies=[Depends(auth.require_auth)])
async def list_courses_endpoint():
    """Returns active SUTD/personal courses for tagging eDimension assignments, tasks, and projects."""
    return {"status": "success", "courses": database.list_courses()}


@app.post("/api/courses", dependencies=[Depends(auth.require_auth)])
async def create_course_endpoint(req: CourseRequest):
    try:
        course = database.create_course(
            course_code=req.course_code or "",
            course_name=req.course_name or "",
            term_name=req.term_name or "",
            color=req.color or "",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"status": "success", "course": course, "courses": database.list_courses(), **database.get_edimension_overview()}


@app.patch("/api/courses/{course_id}", dependencies=[Depends(auth.require_auth)])
async def update_course_endpoint(course_id: int, req: CourseRequest):
    try:
        course = database.update_course(
            course_id,
            course_code=req.course_code,
            course_name=req.course_name,
            term_name=req.term_name,
            color=req.color,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"status": "success", "course": course, "courses": database.list_courses(), **database.get_edimension_overview()}


@app.delete("/api/courses/{course_id}", dependencies=[Depends(auth.require_auth)])
async def delete_course_endpoint(course_id: int):
    ok = database.delete_course(course_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Course not found")
    return {"status": "success", "courses": database.list_courses(), **database.get_edimension_overview()}


@app.patch("/api/integrations/edimension/items/{item_id}/course", dependencies=[Depends(auth.require_auth)])
async def tag_edimension_item_course_endpoint(item_id: int, req: EdimensionItemCourseRequest):
    updated = database.tag_edimension_item_course(item_id, course_id=req.course_id)
    if not updated:
        raise HTTPException(status_code=404, detail="eDimension item or course not found")
    return {"status": "success", "item": updated, **database.get_edimension_overview()}


class EdimensionCompleteRequest(BaseModel):
    completed: Optional[bool] = None

@app.patch("/api/integrations/edimension/items/{item_id}/complete", dependencies=[Depends(auth.require_auth)])
async def toggle_edimension_item_complete_endpoint(item_id: int, req: Optional[EdimensionCompleteRequest] = None):
    updated = database.toggle_edimension_item_complete(item_id, completed=req.completed if req else None)
    if not updated:
        raise HTTPException(status_code=404, detail="eDimension item not found")
    return {"status": "success", "item": updated, **database.get_edimension_overview()}

@app.post("/api/integrations/edimension/items/{item_id}/dismiss", dependencies=[Depends(auth.require_auth)])
async def dismiss_edimension_item_endpoint(item_id: int):
    updated = database.dismiss_edimension_item(item_id, dismissed=True)
    if not updated:
        raise HTTPException(status_code=404, detail="eDimension item not found")
    return {"status": "success", "item": updated, **database.get_edimension_overview()}


@app.post("/api/integrations/edimension/items/{item_id}/restore", dependencies=[Depends(auth.require_auth)])
async def restore_edimension_item_endpoint(item_id: int):
    updated = database.dismiss_edimension_item(item_id, dismissed=False)
    if not updated:
        raise HTTPException(status_code=404, detail="eDimension item not found")
    return {"status": "success", "item": updated, **database.get_edimension_overview()}

@app.delete("/api/integrations/edimension", dependencies=[Depends(auth.require_auth)])
async def disconnect_edimension_integration(purge_items: bool = False):
    """Pauses and clears the SUTD eDimension link (optionally purging synced entities)."""
    res = database.purge_edimension_data(include_entities=purge_items)
    return {"status": "success", **res, **database.get_edimension_overview()}


class WebviewCredentialsRequest(BaseModel):
    username: str
    password: str


class WebviewActionRequest(BaseModel):
    action: str
    target: Optional[str] = None
    theme_match: Optional[bool] = None
    clean_chrome: Optional[bool] = None
    tokens: Optional[Dict[str, Any]] = None
    width: Optional[int] = None
    height: Optional[int] = None


@app.get("/api/integrations/edimension/webview/status", dependencies=[Depends(auth.require_auth)])
async def get_edimension_webview_status():
    """Returns embedded eDimension Chromium webview status, current URL/title, and masked credentials status."""
    return {"status": "success", **edimension_webview.webview_manager.get_status()}


@app.put("/api/integrations/edimension/webview/credentials", dependencies=[Depends(auth.require_auth)])
async def save_edimension_webview_credentials(req: WebviewCredentialsRequest):
    """Stores Fernet-encrypted SUTD login details locally for 1-click SSO autofill before 2FA."""
    existing = database.get_decrypted_webview_credentials("edimension") or {}
    username = (req.username or "").strip() or (existing.get("username") or "").strip()
    password = req.password or ""
    if not password.strip():
        password = existing.get("password") or ""
    if not username or not password:
        raise HTTPException(status_code=400, detail="Network ID and password are required")
    creds = database.save_webview_credentials("edimension", username, password)
    return {"status": "success", "credentials": creds, **edimension_webview.webview_manager.get_status()}


@app.delete("/api/integrations/edimension/webview/credentials", dependencies=[Depends(auth.require_auth)])
async def delete_edimension_webview_credentials():
    """Clears stored encrypted SUTD login details from the local vault."""
    deleted = database.delete_webview_credentials("edimension")
    return {"status": "success", "deleted": deleted, **edimension_webview.webview_manager.get_status()}


@app.post("/api/integrations/edimension/webview/action", dependencies=[Depends(auth.require_auth)])
async def trigger_edimension_webview_action(req: WebviewActionRequest):
    """Executes control actions against the persistent eDimension Chromium webview."""
    act = (req.action or "").strip().lower()
    mgr = edimension_webview.webview_manager

    if act == "start":
        resolved_start = edimension_webview.NAV_PRESETS.get((req.target or "").strip().lower(), req.target) if req.target else None
        res = await mgr.start(viewport_w=req.width, viewport_h=req.height, start_url=resolved_start)
    elif act == "snapshot":
        ok = await mgr.push_snapshot_frame()
        res = {"ok": ok, "status": mgr.get_status()}
    elif act == "sleep":
        res = await mgr.sleep()
    elif act == "navigate":
        res = await mgr.navigate(req.target or "courses")
    elif act == "back":
        res = await mgr.go_back()
    elif act == "forward":
        res = await mgr.go_forward()
    elif act == "reload":
        res = await mgr.reload()
    elif act == "autofill":
        res = await mgr.trigger_autofill()
    elif act == "set_theme":
        st = await mgr.apply_theme(
            theme_match=req.theme_match,
            clean_chrome=req.clean_chrome,
            tokens=req.tokens,
        )
        res = {"ok": True, "status": st}
    else:
        raise HTTPException(status_code=400, detail=f"Unknown webview action: {act}")

    if not res.get("ok") and act in ("navigate",) and res.get("error"):
        raise HTTPException(status_code=400, detail=res["error"])
    return {"status": "success", **res}


@app.websocket("/ws/webview/edimension")
async def edimension_webview_ws(websocket: WebSocket):
    """Interactive screencast & input WebSocket stream for the embedded eDimension webview."""
    token = websocket.cookies.get("pettr_session")
    if not token:
        auth_hdr = websocket.headers.get("authorization") or ""
        if auth_hdr.lower().startswith("bearer "):
            token = auth_hdr[7:].strip()

    is_authorized = auth.validate_session_token(token) or (auth.require_auth in app.dependency_overrides)
    if not is_authorized:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    mgr = edimension_webview.webview_manager
    await mgr.register_client(websocket)
    try:
        while True:
            msg = await websocket.receive_json()
            if not isinstance(msg, dict):
                continue
            if msg.get("type") == "start":
                res = await mgr.start(viewport_w=msg.get("width"), viewport_h=msg.get("height"))
                await websocket.send_json({"type": "state", "status": mgr.get_status(), "error": res.get("error", "")})
            else:
                await mgr.handle_ws_message(msg)
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        await mgr.unregister_client(websocket)


# --- Phase 3: Linked Apps (GitHub, Outlook, Gmail — Labelled Reminders Only) ---

class LinkedProviderConfigRequest(BaseModel):
    username: Optional[str] = None
    secret: Optional[str] = None
    enabled: Optional[bool] = None
    auto_reminders: Optional[bool] = None
    sync_interval_minutes: Optional[int] = None
    extra: Optional[Dict[str, Any]] = None


class LinkedReminderRequest(BaseModel):
    title: Optional[str] = None
    details: Optional[str] = ""
    reminder_date: Optional[str] = None


class LinkedSyncRequest(BaseModel):
    limit: int = 20
    offset: int = 0


def _validate_phase3_provider(provider: str) -> str:
    clean = (provider or "").strip().lower()
    if clean not in database.PHASE3_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider}")
    return clean


# --- Linked Apps: Google Drive OAuth 2.0 & Secure File Workspace (Isolated — Never Spawns Tasks) ---

class GDriveConfigRequest(BaseModel):
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    reuse_gcal_client: bool = False


class GDriveFolderRequest(BaseModel):
    name: str
    parent_id: str = "root"


def _derive_gdrive_redirect_uri(request: Request) -> str:
    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "http").split(",")[0].strip()
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc).split(",")[0].strip()
    return f"{proto}://{host}/api/linked/gdrive/callback"


@app.get("/api/linked/gdrive/status", dependencies=[Depends(auth.require_auth)])
async def get_gdrive_status(request: Request):
    """Returns Google Drive connection status, masked client info, storage quota, and cached recents."""
    return {
        "status": "success",
        "redirect_uri": _derive_gdrive_redirect_uri(request),
        "gdrive": database.get_or_init_gdrive_config(),
    }


@app.put("/api/linked/gdrive/config", dependencies=[Depends(auth.require_auth)])
async def save_gdrive_client_config(req: GDriveConfigRequest):
    """Saves Fernet-encrypted Google Drive OAuth client credentials or imports from Calendar OAuth client."""
    if req.reuse_gcal_client:
        gcal_client = database.get_decrypted_webview_credentials("gcal_oauth_client")
        if not gcal_client or not gcal_client.get("username") or not gcal_client.get("password"):
            raise HTTPException(status_code=400, detail="No saved Google Calendar OAuth client found to reuse")
        database.save_webview_credentials("gdrive_oauth_client", gcal_client["username"].strip(), gcal_client["password"].strip())
    elif req.client_id is not None and req.client_secret is not None and req.client_id.strip() and req.client_secret.strip():
        database.save_webview_credentials("gdrive_oauth_client", req.client_id.strip(), req.client_secret.strip())
    elif req.client_id is not None and req.client_id.strip():
        existing = database.get_decrypted_webview_credentials("gdrive_oauth_client")
        if not existing or not existing.get("password"):
            raise HTTPException(status_code=400, detail="Client Secret is required")
        database.save_webview_credentials("gdrive_oauth_client", req.client_id.strip(), existing["password"])
    return {"status": "success", "gdrive": database.get_or_init_gdrive_config()}


@app.get("/api/linked/gdrive/auth-url", dependencies=[Depends(auth.require_auth)])
async def get_gdrive_auth_url(request: Request):
    """Builds CSRF-protected Google Drive OAuth 2.0 consent URL."""
    redirect_uri = _derive_gdrive_redirect_uri(request)
    res = gdrive_sync.build_oauth_authorize_url(redirect_uri)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error") or "Google Drive OAuth not configured")
    return {"status": "success", "auth_url": res["auth_url"], "redirect_uri": redirect_uri}


@app.get("/api/linked/gdrive/callback")
async def handle_gdrive_oauth_callback(
    request: Request,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
):
    """Receives Google Drive OAuth 2.0 callback, stores encrypted tokens & returns to Linked Apps Drive view."""
    if error:
        if error == "access_denied":
            database.save_gdrive_config(
                last_status="error",
                last_error=(
                    "Google blocked sign-in (403 access_denied): personal Gmail accounts cannot set User Type to Internal (Workspace only). "
                    "Use External, keep Publishing status in 'Testing' (never Publish App), and add your Drive email under Google Auth Platform -> Audience -> Test users."
                ),
            )
        else:
            database.save_gdrive_config(last_status="error", last_error=f"Google OAuth error: {error}")
        return RedirectResponse(url=f"/?tab=linked&app=gdrive&gdrive=error&reason={error}")
    if not code or not gdrive_sync.consume_oauth_state(state):
        return RedirectResponse(url="/?tab=linked&app=gdrive&gdrive=error&reason=invalid_state")
    redirect_uri = _derive_gdrive_redirect_uri(request)
    ex = await gdrive_sync.exchange_oauth_code(code, redirect_uri)
    if not ex.get("ok"):
        database.save_gdrive_config(last_status="error", last_error=ex.get("error") or "OAuth exchange failed")
        return RedirectResponse(url="/?tab=linked&app=gdrive&gdrive=error&reason=exchange_failed")
    return RedirectResponse(url="/?tab=linked&app=gdrive&gdrive=connected")


@app.delete("/api/linked/gdrive", dependencies=[Depends(auth.require_auth)])
async def disconnect_gdrive_endpoint(clear_client: bool = False):
    """Disconnects Google Drive and clears encrypted OAuth tokens cleanly."""
    res = database.disconnect_gdrive(clear_client_creds=clear_client)
    return {"status": "success", "disconnected": res, "gdrive": database.get_or_init_gdrive_config()}


@app.get("/api/linked/gdrive/files", dependencies=[Depends(auth.require_auth)])
async def list_gdrive_files(
    folder_id: str = "root",
    q: str = "",
    view: str = "browse",
    page_token: str = "",
    page_size: int = 40,
):
    """Lists or searches Google Drive files/folders cleanly using encrypted server-side tokens."""
    try:
        res = await gdrive_sync.list_files(
            folder_id=folder_id,
            query=q,
            view=view,
            page_token=page_token,
            page_size=page_size,
        )
        return {"status": "success", **res, "gdrive": database.get_or_init_gdrive_config()}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except RuntimeError as re_err:
        raise HTTPException(status_code=400, detail=str(re_err))


@app.get("/api/linked/gdrive/files/{file_id}/read", dependencies=[Depends(auth.require_auth)])
async def read_gdrive_file(file_id: str):
    """Reads/exports a bounded preview of a Google Drive file for secure in-app viewing."""
    try:
        res = await gdrive_sync.read_file_preview(file_id)
        return {"status": "success", **res}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=404, detail=str(fnf))
    except RuntimeError as re_err:
        raise HTTPException(status_code=400, detail=str(re_err))


@app.get("/api/linked/gdrive/files/{file_id}/thumbnail", dependencies=[Depends(auth.require_auth)])
async def get_gdrive_file_thumbnail(file_id: str):
    """Proxies Google Drive image/document thumbnails over authenticated same-origin requests."""
    try:
        content, mime_type = await gdrive_sync.fetch_file_thumbnail(file_id)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=404, detail=str(fnf))
    except RuntimeError as re_err:
        raise HTTPException(status_code=400, detail=str(re_err))
    return Response(
        content=content,
        media_type=mime_type,
        headers={
            "Cache-Control": "private, max-age=600",
            "X-Content-Type-Options": "nosniff",
        },
    )


@app.get("/api/linked/gdrive/files/{file_id}/download", dependencies=[Depends(auth.require_auth)])
async def download_gdrive_file(
    file_id: str,
    inline: bool = False,
    export_format: Optional[str] = None,
):
    """Securely downloads raw bytes or exports a Google Workspace file from Drive."""
    try:
        content, mime_type, safe_name = await gdrive_sync.download_file_bytes(
            file_id,
            export_format=export_format,
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=404, detail=str(fnf))
    except RuntimeError as re_err:
        raise HTTPException(status_code=400, detail=str(re_err))

    disp = "inline" if inline else "attachment"
    # Prevent inline active HTML/SVG execution when previewing
    if inline and mime_type.lower() in ("text/html", "image/svg+xml", "application/javascript"):
        disp = "attachment"
    return Response(
        content=content,
        media_type=mime_type,
        headers={
            "Content-Disposition": f'{disp}; filename="{safe_name}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )


@app.post("/api/linked/gdrive/files/upload", dependencies=[Depends(auth.require_auth)])
async def upload_gdrive_file(
    file: UploadFile = File(...),
    folder_id: str = Form("root"),
):
    """Securely uploads a file into the target Google Drive folder."""
    raw = await file.read()
    try:
        created = await gdrive_sync.upload_file(
            filename=file.filename or "upload.bin",
            content=raw,
            content_type=file.content_type or "application/octet-stream",
            folder_id=folder_id,
        )
        return {"status": "success", "file": created}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except RuntimeError as re_err:
        raise HTTPException(status_code=400, detail=str(re_err))


@app.post("/api/linked/gdrive/folders", dependencies=[Depends(auth.require_auth)])
async def create_gdrive_folder(req: GDriveFolderRequest):
    """Creates a new folder inside Google Drive."""
    try:
        folder = await gdrive_sync.create_folder(name=req.name, parent_id=req.parent_id)
        return {"status": "success", "folder": folder}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except RuntimeError as re_err:
        raise HTTPException(status_code=400, detail=str(re_err))


@app.get("/api/linked/overview", dependencies=[Depends(auth.require_auth)])
async def get_phase3_linked_overview():
    """Returns isolated telemetry, masked credentials, and items for GitHub, Outlook, and Gmail."""
    return {"status": "success", "providers": database.get_linked_apps_overview()}


@app.put("/api/linked/{provider}/config", dependencies=[Depends(auth.require_auth)])
async def save_phase3_linked_config(provider: str, req: LinkedProviderConfigRequest):
    """Saves Fernet-encrypted token/credentials and sync options for GitHub, Outlook, or Gmail."""
    prov = _validate_phase3_provider(provider)
    if req.secret is not None and req.secret.strip():
        user_val = (req.username or "").strip() or (f"{prov}-token" if prov == "github" else "")
        if not user_val:
            raise HTTPException(status_code=400, detail="Account email or username is required")
        database.save_webview_credentials(prov, user_val, req.secret.strip())
    elif req.username is not None and req.username.strip():
        existing = database.get_decrypted_webview_credentials(prov)
        if existing and existing.get("password"):
            database.save_webview_credentials(prov, req.username.strip(), existing["password"])

    database.save_linked_config(
        prov,
        enabled=req.enabled,
        auto_reminders=req.auto_reminders,
        sync_interval_minutes=req.sync_interval_minutes,
        extra=req.extra,
    )
    return {"status": "success", "providers": database.get_linked_apps_overview()}


@app.post("/api/linked/{provider}/sync", dependencies=[Depends(auth.require_auth)])
async def sync_phase3_linked_provider(provider: str, req: Optional[LinkedSyncRequest] = None):
    """Triggers immediate sync for GitHub, Outlook, or Gmail (never creates PETTR tasks)."""
    prov = _validate_phase3_provider(provider)
    lim = max(1, min(100, int(req.limit if req else 20)))
    off = max(0, int(req.offset if req else 0))
    sync_res = await linked_providers.sync_provider(prov, limit=lim, offset=off)
    return {"status": "success", "sync": sync_res, "providers": database.get_linked_apps_overview()}


@app.get("/api/linked/items/{item_id}/body", dependencies=[Depends(auth.require_auth)])
async def get_phase3_linked_item_body(item_id: int):
    """Fetches/caches full readable body text for a Gmail or linked feed item and marks unread items read."""
    res = await linked_providers.fetch_gmail_item_body(item_id, mark_read=True)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error") or "Could not fetch email body")
    return {"status": "success", **res, "providers": database.get_linked_apps_overview()}


@app.post("/api/linked/items/{item_id}/read", dependencies=[Depends(auth.require_auth)])
async def mark_phase3_linked_item_read(item_id: int):
    """Marks a Gmail email or GitHub notification as read both locally and upstream when possible."""
    item = database.get_linked_app_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Linked app item not found")
    prov = (item.get("provider") or "").lower()
    if prov == "github":
        await linked_providers.mark_github_notification_read(item_id)
    elif prov == "gmail":
        was_unread = (str(item.get("category") or "").lower() == "unread") or bool((item.get("extra") or {}).get("is_unread"))
        database.mark_linked_item_read(item_id)
        if was_unread:
            imap_uid = linked_providers._resolve_gmail_imap_uid(item)
            creds = database.get_decrypted_webview_credentials("gmail")
            if imap_uid and creds and creds.get("username") and creds.get("password"):
                try:
                    await asyncio.to_thread(
                        linked_providers._mark_imap_message_seen_sync,
                        "imap.gmail.com",
                        993,
                        creds["username"],
                        creds["password"],
                        imap_uid,
                    )
                except Exception:
                    pass
    else:
        database.mark_linked_item_read(item_id)
    return {"status": "success", "item_id": item_id, "providers": database.get_linked_apps_overview()}


@app.get("/api/linked/github/repo/{owner}/{repo}", dependencies=[Depends(auth.require_auth)])
async def get_github_repo_quick_view(owner: str, repo: str):
    """Returns read-only quick reference data for a GitHub repo (commits, PRs, issues, README)."""
    res = await linked_providers.fetch_github_repo_overview(owner, repo)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error") or "Could not inspect repository")
    return {"status": "success", **res}


@app.get("/api/linked/items/{item_id}/detail", dependencies=[Depends(auth.require_auth)])
async def get_github_item_quick_detail(item_id: int):
    """Returns inline details and recent comments for a GitHub PR review, issue, or notification."""
    res = await linked_providers.fetch_github_item_detail(item_id)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("error") or "Could not inspect GitHub item")
    return {"status": "success", **res}


@app.delete("/api/linked/items/{item_id}/remind", dependencies=[Depends(auth.require_auth)])
async def unremind_from_linked_item(item_id: int):
    """Unchecks/removes the PETTR Reminder linked to a Phase 3 item."""
    res = database.unremind_linked_app_item(item_id)
    if not res:
        raise HTTPException(status_code=404, detail="Linked app item not found")
    return {"status": "success", **res, "providers": database.get_linked_apps_overview()}


@app.delete("/api/linked/{provider}", dependencies=[Depends(auth.require_auth)])
async def disconnect_phase3_linked_provider(provider: str):
    """Disconnects and clears credentials & cached items for a Phase 3 provider."""
    prov = _validate_phase3_provider(provider)
    res = database.disconnect_linked_provider(prov)
    return {"status": "success", "disconnected": res, "providers": database.get_linked_apps_overview()}


@app.post("/api/linked/items/{item_id}/remind", dependencies=[Depends(auth.require_auth)])
async def remind_from_linked_item(item_id: int, req: Optional[LinkedReminderRequest] = None):
    """Creates a clearly labelled PETTR Reminder (never a task) from a synced Linked App item."""
    res = database.create_linked_app_reminder(
        item_id,
        reminder_date=req.reminder_date if req else None,
    )
    if not res:
        raise HTTPException(status_code=404, detail="Linked app item not found")
    return {"status": "success", **res, "providers": database.get_linked_apps_overview()}


@app.post("/api/linked/{provider}/remind", dependencies=[Depends(auth.require_auth)])
async def create_manual_phase3_reminder(provider: str, req: LinkedReminderRequest):
    """Creates a clearly labelled manual Reminder scoped to GitHub, Outlook, or Gmail."""
    prov = _validate_phase3_provider(provider)
    clean_title = (req.title or "").strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Reminder title is required")
    rem = database.create_manual_linked_reminder(
        prov,
        title=clean_title,
        details=req.details or "",
        reminder_date=req.reminder_date,
    )
    return {"status": "success", "reminder": rem, "providers": database.get_linked_apps_overview()}


@app.post("/api/linked/items/{item_id}/pin-to-note", dependencies=[Depends(auth.require_auth)])
async def pin_linked_item_to_note(item_id: int, req: Optional[PinToNoteQuickRequest] = None):
    """Pins a Linked App item (Gmail/GitHub/eDimension) to an existing or newly created note."""
    source = (req.item_source if req else "linked_item") or "linked_item"
    target_note_id = req.note_id if req else None
    new_title = (req.new_note_title if req else None) or None
    proj_name = (req.project_name if req else None) or None
    folder_name = (req.folder_name if req else None) or None

    if source == "edimension_item":
        item = database.get_edimension_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="eDimension item not found")
        prov = "edimension"
        kind = "class" if (item.get("item_type") or "").lower() == "event" else "assignment"
        ext_id = str(item.get("external_uid") or f"edim-{item_id}")
        title = item.get("title") or "eDimension Item"
        course = item.get("joined_course_code") or item.get("course_code") or item.get("project_name") or ""
        due = item.get("due_or_start") or ""
        subtitle = " · ".join(p for p in (course, due) if p)
        snippet = item.get("description") or ""
        url = item.get("source_url") or ""
        meta = {
            "item_type": item.get("item_type") or "",
            "course_code": item.get("joined_course_code") or item.get("course_code") or "",
            "course_name": item.get("joined_course_name") or item.get("project_name") or "",
            "due_or_start": due,
        }
        linked_id = item_id
    else:
        item = database.get_linked_app_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Linked app item not found")
        prov = (item.get("provider") or "clip").lower()
        cat = (item.get("category") or "").lower()
        kind = "email" if prov == "gmail" else (cat if cat in ("repo", "issue", "pr", "notification") else "item")
        ext_id = str(item.get("external_uid") or f"{prov}-{item_id}")
        title = item.get("title") or "Linked Reference"
        subtitle = item.get("subtitle") or ""
        snippet = (item.get("body_text") or item.get("snippet") or "")[:900]
        url = item.get("source_url") or ""
        extra = item.get("extra") if isinstance(item.get("extra"), dict) else {}
        meta = {
            "category": item.get("category") or "",
            "occurred_at": item.get("occurred_at") or "",
            **{k: extra[k] for k in ("stars", "open_issues", "language", "default_branch", "private", "from") if k in extra},
        }
        linked_id = item_id

    if target_note_id is None and new_title:
        created_note = database.save_note(
            title=(new_title or title or "Pinned Note")[:180],
            content="",
            project_name=proj_name,
            folder_name=folder_name,
        )
        target_note_id = int(created_note["id"])

    try:
        pin = database.create_note_pin(
            note_id=int(target_note_id) if target_note_id is not None else None,
            provider=prov,
            title=title,
            item_kind=kind,
            linked_item_id=linked_id,
            external_id=ext_id,
            subtitle=subtitle,
            snippet=snippet,
            external_url=url,
            meta=meta,
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

    return {"status": "success", "note_id": int(target_note_id) if target_note_id is not None else None, "pin": pin}


@app.post("/api/linked/gdrive/files/{file_id}/pin-to-note", dependencies=[Depends(auth.require_auth)])
async def pin_gdrive_file_to_note(file_id: str, req: Optional[PinToNoteQuickRequest] = None):
    """Pins a live Google Drive file reference onto Pinboard or a Note (zero local media caching)."""
    try:
        clean_id = gdrive_sync.validate_drive_id(file_id, allow_root=False)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    fmeta = dict(req.file_meta) if (req and isinstance(req.file_meta, dict)) else {}
    if not fmeta.get("name"):
        try:
            fmeta = await gdrive_sync._fetch_file_metadata(clean_id)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not fetch Google Drive file metadata: {exc}")

    mime = str(fmeta.get("mimeType") or fmeta.get("mime_type") or "")
    title = str(fmeta.get("name") or fmeta.get("title") or clean_id)
    size_val = fmeta.get("size")
    mod_time = fmeta.get("modifiedTime") or ""
    web_link = fmeta.get("webViewLink") or f"https://drive.google.com/file/d/{clean_id}/view"
    kind = "image" if mime.lower().startswith("image/") else ("folder" if mime == "application/vnd.google-apps.folder" else "file")

    subtitle_parts = []
    if mime:
        subtitle_parts.append(mime.split("/")[-1].replace("vnd.google-apps.", "Google "))
    if size_val:
        try:
            s_num = int(size_val)
            subtitle_parts.append(f"{max(1, s_num // 1024)} KB" if s_num < 1048576 else f"{s_num / 1048576:.1f} MB")
        except Exception:
            pass
    subtitle = " · ".join(subtitle_parts)

    target_note_id = req.note_id if req else None
    new_note_title = (req.new_note_title if req else None) or None
    if target_note_id is None and new_note_title:
        created_note = database.save_note(
            title=(new_note_title or title or "Drive Reference")[:180],
            content="",
            project_name=(req.project_name if req else None),
            folder_name=(req.folder_name if req else None),
        )
        target_note_id = int(created_note["id"])

    try:
        pin = database.create_note_pin(
            note_id=int(target_note_id) if target_note_id is not None else None,
            provider="gdrive",
            title=title,
            item_kind=kind,
            linked_item_id=None,
            external_id=clean_id,
            subtitle=subtitle,
            snippet=str(fmeta.get("description") or ""),
            external_url=web_link,
            mime_type=mime,
            meta={
                "size": size_val,
                "modifiedTime": mod_time,
                "hasThumbnail": bool(fmeta.get("hasThumbnail") or fmeta.get("thumbnailLink")),
                "thumbnailLink": fmeta.get("thumbnailLink") or "",
                "iconLink": fmeta.get("iconLink") or "",
            },
        )
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))

    return {"status": "success", "note_id": int(target_note_id) if target_note_id is not None else None, "pin": pin}

# --- Static Frontend Serving ---

@app.middleware("http")
async def add_cache_control_headers(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.endswith((".css", ".js")) or request.url.path == "/":
        response.headers["Cache-Control"] = "no-cache, must-revalidate"
    return response

app.mount("/static/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
async def root():
    index_file = FRONTEND_DIR / "index.html"
    if not index_file.exists():
        return JSONResponse({"status": "PETTR backend online. Frontend initializing..."})
    return FileResponse(
        str(index_file),
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
    )
