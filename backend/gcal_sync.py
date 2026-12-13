"""
PETTR Timeline Google Calendar Two-Way Sync Engine (Events ONLY)

Integrates directly with PETTR's Timeline tab:
- Mode 1 (OAuth 2.0): Bidirectional sync between Google Calendar API v3 Events and PETTR `events`.
- Mode 2 (Private .ics): One-way read-only pull of scheduled Google Calendar events via private ICS URL.

Strict isolation guarantee: Google Calendar sync reads and writes ONLY scheduled `events`.
Personal PETTR `tasks`, Focus/Trivial queues, Reminders, and Courses never sync to Google.
"""

import asyncio
import datetime
import json
import secrets
import time
import urllib.parse
import zoneinfo
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from backend import database, edimension_sync

try:
    SGT_TZ: datetime.tzinfo = zoneinfo.ZoneInfo("Asia/Singapore")
except Exception:
    SGT_TZ = datetime.timezone(datetime.timedelta(hours=8))

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_CALENDAR_API = "https://www.googleapis.com/calendar/v3"
GCAL_SCOPES = (
    "https://www.googleapis.com/auth/calendar.events "
    "https://www.googleapis.com/auth/calendar.readonly"
)

_OAUTH_STATE_TTL_S = 900.0
_OAUTH_STATES: Dict[str, float] = {}


def create_oauth_state() -> str:
    now = time.monotonic()
    stale = [k for k, exp in _OAUTH_STATES.items() if exp <= now]
    for k in stale:
        _OAUTH_STATES.pop(k, None)
    st = secrets.token_urlsafe(24)
    _OAUTH_STATES[st] = now + _OAUTH_STATE_TTL_S
    return st


def consume_oauth_state(state: Optional[str]) -> bool:
    clean = (state or "").strip()
    if not clean:
        return False
    exp = _OAUTH_STATES.pop(clean, None)
    return bool(exp and exp > time.monotonic())


def _gcal_time_to_sgt(time_obj: Optional[Dict[str, Any]], is_end: bool = False) -> Optional[str]:
    """Converts a Google Calendar API `start`/`end` object (`dateTime` or `date`) to SGT `YYYY-MM-DD HH:MM:SS`."""
    if not isinstance(time_obj, dict):
        return None
    dt_raw = (time_obj.get("dateTime") or "").strip()
    if dt_raw:
        iso = dt_raw[:-1] + "+00:00" if dt_raw.endswith("Z") else dt_raw
        try:
            dt = datetime.datetime.fromisoformat(iso)
            if dt.tzinfo is not None:
                dt = dt.astimezone(SGT_TZ).replace(tzinfo=None)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return None

    date_raw = (time_obj.get("date") or "").strip()
    if date_raw:
        try:
            d = datetime.date.fromisoformat(date_raw[:10])
            if is_end:
                # Google all-day end date is exclusive
                d = d - datetime.timedelta(days=1)
                return f"{d.isoformat()} 23:59:00"
            return f"{d.isoformat()} 09:00:00"
        except Exception:
            return None
    return None


def _parse_local_sgt_dt(raw: Any) -> Optional[datetime.datetime]:
    if not raw:
        return None
    s = str(raw).strip().replace("T", " ").split(".")[0]
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


def _pettr_event_to_gcal_payload(ev: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    start_dt = _parse_local_sgt_dt(ev.get("start_time"))
    if not start_dt:
        return None
    end_dt = _parse_local_sgt_dt(ev.get("end_time"))
    if not end_dt or end_dt <= start_dt:
        end_dt = start_dt + datetime.timedelta(hours=1)

    start_iso = start_dt.strftime("%Y-%m-%dT%H:%M:%S+08:00")
    end_iso = end_dt.strftime("%Y-%m-%dT%H:%M:%S+08:00")
    payload: Dict[str, Any] = {
        "summary": str(ev.get("title") or "PETTR Event")[:240],
        "description": str(ev.get("description") or "")[:2000],
        "start": {"dateTime": start_iso, "timeZone": "Asia/Singapore"},
        "end": {"dateTime": end_iso, "timeZone": "Asia/Singapore"},
    }
    if ev.get("id"):
        payload["extendedProperties"] = {"private": {"pettr_event_id": str(ev["id"])}}
    return payload


def build_oauth_authorize_url(redirect_uri: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    client_creds = database.get_decrypted_webview_credentials("gcal_oauth_client", db_path=db_path)
    if not client_creds or not client_creds.get("username") or not client_creds.get("password"):
        return {
            "ok": False,
            "error": "Save your Google OAuth Client ID and Client Secret first",
        }
    state = create_oauth_state()
    params = {
        "client_id": client_creds["username"].strip(),
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": GCAL_SCOPES,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
        "state": state,
    }
    url = f"{GOOGLE_AUTH_ENDPOINT}?{urllib.parse.urlencode(params)}"
    return {"ok": True, "auth_url": url, "state": state}


async def _refresh_access_token(db_path: Optional[Path] = None) -> Optional[str]:
    client_creds = database.get_decrypted_webview_credentials("gcal_oauth_client", db_path=db_path)
    tok_creds = database.get_decrypted_webview_credentials("gcal_oauth_tokens", db_path=db_path)
    if not client_creds or not tok_creds:
        return None
    try:
        tok_data = json.loads(tok_creds["password"])
    except Exception:
        return None
    refresh_tok = (tok_data.get("refresh_token") or "").strip()
    if not refresh_tok:
        return (tok_data.get("access_token") or "").strip() or None

    async with httpx.AsyncClient(timeout=18.0, trust_env=False) as client:
        resp = await client.post(GOOGLE_TOKEN_ENDPOINT, data={
            "client_id": client_creds["username"].strip(),
            "client_secret": client_creds["password"].strip(),
            "refresh_token": refresh_tok,
            "grant_type": "refresh_token",
        })
        if resp.status_code != 200:
            return None
        refreshed = resp.json() or {}
        new_access = (refreshed.get("access_token") or "").strip()
        if not new_access:
            return None
        merged = dict(tok_data)
        merged["access_token"] = new_access
        merged["expires_at"] = time.time() + max(60, int(refreshed.get("expires_in") or 3600)) - 60
        database.save_webview_credentials(
            "gcal_oauth_tokens",
            tok_creds.get("username") or "google-calendar",
            json.dumps(merged),
            db_path=db_path,
        )
        return new_access


async def _get_valid_access_token(db_path: Optional[Path] = None) -> Optional[str]:
    tok_creds = database.get_decrypted_webview_credentials("gcal_oauth_tokens", db_path=db_path)
    if not tok_creds:
        return None
    try:
        tok_data = json.loads(tok_creds["password"])
    except Exception:
        return None
    access = (tok_data.get("access_token") or "").strip()
    exp = float(tok_data.get("expires_at") or 0.0)
    if access and exp > time.time() + 30:
        return access
    refreshed = await _refresh_access_token(db_path=db_path)
    return refreshed or (access or None)


async def exchange_oauth_code(code: str, redirect_uri: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    client_creds = database.get_decrypted_webview_credentials("gcal_oauth_client", db_path=db_path)
    if not client_creds or not client_creds.get("username") or not client_creds.get("password"):
        return {"ok": False, "error": "Google OAuth Client credentials missing"}

    async with httpx.AsyncClient(timeout=18.0, trust_env=False) as client:
        tok_resp = await client.post(GOOGLE_TOKEN_ENDPOINT, data={
            "code": code,
            "client_id": client_creds["username"].strip(),
            "client_secret": client_creds["password"].strip(),
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        })
        if tok_resp.status_code != 200:
            err_txt = tok_resp.text[:220]
            return {"ok": False, "error": f"Token exchange failed ({tok_resp.status_code}): {err_txt}"}
        tok_json = tok_resp.json() or {}
        access_tok = (tok_json.get("access_token") or "").strip()
        if not access_tok:
            return {"ok": False, "error": "No access_token returned by Google"}

        headers = {"Authorization": f"Bearer {access_tok}"}
        calendars: List[Dict[str, str]] = []
        primary_email = ""
        primary_name = "Primary"
        cal_resp = await client.get(f"{GOOGLE_CALENDAR_API}/users/me/calendarList", headers=headers)
        if cal_resp.status_code == 200:
            for c in (cal_resp.json() or {}).get("items") or []:
                cid = str(c.get("id") or "")
                summary = str(c.get("summary") or cid or "Calendar")
                is_prim = bool(c.get("primary"))
                if cid:
                    calendars.append({"id": cid, "summary": summary, "primary": is_prim})
                if is_prim:
                    primary_email = cid
                    primary_name = summary

        token_payload = {
            "access_token": access_tok,
            "refresh_token": (tok_json.get("refresh_token") or "").strip(),
            "expires_at": time.time() + max(60, int(tok_json.get("expires_in") or 3600)) - 60,
        }
        acct = primary_email or "Google Account"
        database.save_webview_credentials("gcal_oauth_tokens", acct, json.dumps(token_payload), db_path=db_path)
        database.save_gcal_config(
            mode="oauth",
            calendar_id="primary",
            calendar_name=primary_name,
            account_email=acct,
            calendars=calendars,
            sync_token="",
            enabled=True,
            push_enabled=True,
            db_path=db_path,
        )
    return {"ok": True, "account_email": acct, "calendars": calendars}


async def push_pettr_event_to_gcal(event: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Creates or updates a single PETTR `event` in Google Calendar when OAuth push is active (never pushes tasks)."""
    if not isinstance(event, dict) or not event.get("id"):
        return {"ok": False, "skipped": True}
    cfg = database.get_or_init_gcal_config(db_path=db_path)
    if cfg.get("mode") != "oauth" or not cfg.get("has_tokens") or not cfg.get("push_enabled"):
        return {"ok": False, "skipped": True}

    token = await _get_valid_access_token(db_path=db_path)
    if not token:
        return {"ok": False, "error": "OAuth token unavailable"}

    payload = _pettr_event_to_gcal_payload(event)
    if not payload:
        return {"ok": False, "skipped": True}

    cal_id = (event.get("gcal_calendar_id") or cfg.get("calendar_id") or "primary").strip()
    enc_cal = urllib.parse.quote(cal_id, safe="")
    gcal_id = (event.get("gcal_event_id") or "").strip()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient(timeout=15.0, headers=headers, trust_env=False) as client:
            if gcal_id:
                enc_ev = urllib.parse.quote(gcal_id, safe="")
                resp = await client.patch(f"{GOOGLE_CALENDAR_API}/calendars/{enc_cal}/events/{enc_ev}", json=payload)
            else:
                resp = await client.post(f"{GOOGLE_CALENDAR_API}/calendars/{enc_cal}/events", json=payload)
            if resp.status_code == 401:
                token = await _refresh_access_token(db_path=db_path)
                if token:
                    headers["Authorization"] = f"Bearer {token}"
                    if gcal_id:
                        enc_ev = urllib.parse.quote(gcal_id, safe="")
                        resp = await client.patch(f"{GOOGLE_CALENDAR_API}/calendars/{enc_cal}/events/{enc_ev}", json=payload)
                    else:
                        resp = await client.post(f"{GOOGLE_CALENDAR_API}/calendars/{enc_cal}/events", json=payload)
            resp.raise_for_status()
            created_ev = resp.json() or {}
            new_gid = str(created_ev.get("id") or gcal_id or "")
            if new_gid:
                database.mark_event_gcal_link(
                    int(event["id"]),
                    new_gid,
                    cal_id,
                    etag=str(created_ev.get("etag") or ""),
                    db_path=db_path,
                )
            return {"ok": True, "gcal_event_id": new_gid}
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:180]}


async def delete_pettr_event_from_gcal(
    gcal_event_id: str,
    calendar_id: str = "",
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Deletes a previously synced PETTR event from Google Calendar when deleted/reclassified away in PETTR."""
    gid = (gcal_event_id or "").strip()
    if not gid:
        return {"ok": False, "skipped": True}
    cfg = database.get_or_init_gcal_config(db_path=db_path)
    if cfg.get("mode") != "oauth" or not cfg.get("has_tokens") or not cfg.get("push_enabled"):
        return {"ok": False, "skipped": True}

    token = await _get_valid_access_token(db_path=db_path)
    if not token:
        return {"ok": False, "error": "OAuth token unavailable"}

    cal_id = (calendar_id or cfg.get("calendar_id") or "primary").strip()
    enc_cal = urllib.parse.quote(cal_id, safe="")
    enc_ev = urllib.parse.quote(gid, safe="")
    try:
        async with httpx.AsyncClient(timeout=15.0, headers={"Authorization": f"Bearer {token}"}, trust_env=False) as client:
            resp = await client.delete(f"{GOOGLE_CALENDAR_API}/calendars/{enc_cal}/events/{enc_ev}")
            if resp.status_code in (200, 204, 404, 410):
                return {"ok": True}
            resp.raise_for_status()
            return {"ok": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:180]}


async def sync_gcal_oauth(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Two-way Google Calendar API v3 sync: pulls events into `events` & pushes unpushed PETTR `events`."""
    cfg = database.get_or_init_gcal_config(db_path=db_path, include_sync_token=True)
    token = await _get_valid_access_token(db_path=db_path)
    if not token:
        err = "Connect your Google account via OAuth first"
        database.record_gcal_sync_status("error", error=err, db_path=db_path)
        return {"ok": False, "error": err}

    cal_id = (cfg.get("calendar_id") or "primary").strip()
    enc_cal = urllib.parse.quote(cal_id, safe="")
    sync_tok = (cfg.get("sync_token") or "").strip()
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

    pulled = 0
    created = 0
    updated = 0
    deleted = 0
    pushed = 0
    next_sync_tok: Optional[str] = None

    try:
        async with httpx.AsyncClient(timeout=20.0, headers=headers, trust_env=False) as client:
            # Refresh calendar list periodically
            clist_resp = await client.get(f"{GOOGLE_CALENDAR_API}/users/me/calendarList")
            if clist_resp.status_code == 401:
                new_tok = await _refresh_access_token(db_path=db_path)
                if new_tok:
                    client.headers["Authorization"] = f"Bearer {new_tok}"
                    clist_resp = await client.get(f"{GOOGLE_CALENDAR_API}/users/me/calendarList")
            if clist_resp.status_code == 200:
                cals = [
                    {
                        "id": str(c.get("id") or ""),
                        "summary": str(c.get("summary") or c.get("id") or "Calendar"),
                        "primary": bool(c.get("primary")),
                    }
                    for c in (clist_resp.json() or {}).get("items") or []
                    if c.get("id")
                ]
                if cals:
                    database.save_gcal_config(calendars=cals, db_path=db_path)

            async def _fetch_pages(use_token: str) -> List[Dict[str, Any]]:
                nonlocal next_sync_tok
                collected: List[Dict[str, Any]] = []
                page_tok: Optional[str] = None
                now_utc = datetime.datetime.now(datetime.timezone.utc)
                while True:
                    if use_token:
                        params: Dict[str, Any] = {"syncToken": use_token, "maxResults": 250}
                    else:
                        params = {
                            "singleEvents": "true",
                            "timeMin": (now_utc - datetime.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "timeMax": (now_utc + datetime.timedelta(days=180)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "maxResults": 250,
                        }
                    if page_tok:
                        params["pageToken"] = page_tok
                    resp = await client.get(f"{GOOGLE_CALENDAR_API}/calendars/{enc_cal}/events", params=params)
                    if resp.status_code == 410 and use_token:
                        raise LookupError("syncToken_expired")
                    resp.raise_for_status()
                    payload = resp.json() or {}
                    collected.extend(payload.get("items") or [])
                    page_tok = payload.get("nextPageToken")
                    if not page_tok:
                        if payload.get("nextSyncToken"):
                            next_sync_tok = str(payload["nextSyncToken"])
                        break
                return collected

            try:
                raw_items = await _fetch_pages(sync_tok)
            except LookupError:
                database.save_gcal_config(sync_token="", db_path=db_path)
                raw_items = await _fetch_pages("")

            for item in raw_items:
                gid = str(item.get("id") or "").strip()
                if not gid:
                    continue
                status = str(item.get("status") or "confirmed").lower()
                start_sgt = _gcal_time_to_sgt(item.get("start"), is_end=False)
                end_sgt = _gcal_time_to_sgt(item.get("end"), is_end=True)
                res = database.upsert_gcal_event_into_pettr(
                    gcal_event_id=gid,
                    calendar_id=cal_id,
                    title=str(item.get("summary") or "Untitled Google Event"),
                    start_time=start_sgt,
                    end_time=end_sgt,
                    description=str(item.get("description") or ""),
                    etag=str(item.get("etag") or ""),
                    status="cancelled" if status == "cancelled" else "scheduled",
                    db_path=db_path,
                )
                act = res.get("action")
                if act == "created":
                    created += 1
                    pulled += 1
                elif act == "updated":
                    updated += 1
                    pulled += 1
                elif act == "deleted":
                    deleted += 1
                elif act == "unchanged":
                    pulled += 1
    except Exception as exc:
        err = str(exc)[:220]
        database.record_gcal_sync_status("error", error=err, db_path=db_path)
        return {"ok": False, "error": err}

    if cfg.get("push_enabled"):
        for local_ev in database.list_unpushed_pettr_events(db_path=db_path):
            p_res = await push_pettr_event_to_gcal(local_ev, db_path=db_path)
            if p_res.get("ok"):
                pushed += 1

    database.record_gcal_sync_status(
        "success",
        error="",
        events_count=pulled + pushed,
        sync_token=next_sync_tok,
        db_path=db_path,
    )
    return {
        "ok": True,
        "mode": "oauth",
        "created": created,
        "updated": updated,
        "deleted": deleted,
        "pushed": pushed,
        "pulled": pulled,
    }


def sync_gcal_ics_text(ics_text: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """One-way read-only Google Calendar .ics pull strictly into PETTR `events` (never tasks)."""
    raw_events = edimension_sync.parse_ics_events(ics_text or "")
    today = datetime.date.today()
    min_day = today - datetime.timedelta(days=30)
    max_day = today + datetime.timedelta(days=180)

    created = 0
    updated = 0
    unchanged = 0
    for ev in raw_events:
        start_sgt = ev.get("dtstart")
        if not start_sgt:
            continue
        try:
            ev_d = datetime.date.fromisoformat(str(start_sgt).split(" ")[0])
        except Exception:
            continue
        if ev_d < min_day or ev_d > max_day:
            continue
        gid = f"ics-{ev.get('uid')}"
        res = database.upsert_gcal_event_into_pettr(
            gcal_event_id=gid,
            calendar_id="ics_feed",
            title=ev.get("summary") or "Google Calendar Event",
            start_time=start_sgt,
            end_time=ev.get("dtend"),
            description=ev.get("description") or "",
            status="scheduled",
            db_path=db_path,
        )
        act = res.get("action")
        if act == "created":
            created += 1
        elif act == "updated":
            updated += 1
        elif act == "unchanged":
            unchanged += 1

    total = created + updated + unchanged
    database.record_gcal_sync_status("success", error="", events_count=total, db_path=db_path)
    return {"ok": True, "mode": "ics", "created": created, "updated": updated, "unchanged": unchanged, "total": total}


async def sync_gcal_ics(db_path: Optional[Path] = None) -> Dict[str, Any]:
    cfg = database.get_or_init_gcal_config(db_path=db_path)
    url = (cfg.get("ics_url") or "").strip()
    if not url:
        err = "Paste your secret Google Calendar .ics address first"
        database.record_gcal_sync_status("error", error=err, db_path=db_path)
        return {"ok": False, "error": err}
    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True, trust_env=False) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return sync_gcal_ics_text(resp.text, db_path=db_path)
    except Exception as exc:
        err = str(exc)[:220]
        database.record_gcal_sync_status("error", error=err, db_path=db_path)
        return {"ok": False, "error": err}


async def sync_google_calendar(db_path: Optional[Path] = None) -> Dict[str, Any]:
    cfg = database.get_or_init_gcal_config(db_path=db_path)
    if cfg.get("mode") == "ics":
        return await sync_gcal_ics(db_path=db_path)
    return await sync_gcal_oauth(db_path=db_path)


async def gcal_sync_scheduler_loop() -> None:
    """Background sync loop for Timeline Google Calendar integration."""
    await asyncio.sleep(25)
    while True:
        try:
            cfg = database.get_or_init_gcal_config()
            if cfg.get("enabled") and cfg.get("connected"):
                rem = cfg.get("next_refresh_seconds")
                if rem is None or rem <= 0:
                    await sync_google_calendar()
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            print(f"[GCal] Scheduler warning: {exc}")
        await asyncio.sleep(60)
