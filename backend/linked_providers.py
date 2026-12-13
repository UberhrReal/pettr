"""
PETTR Phase 3 Linked Providers Sync Engine (GitHub, Outlook, Gmail)

Reads Fernet-encrypted credentials/tokens strictly server-side, pulls read-only
priority feeds into isolated `linked_app_items` storage, and optionally creates
clearly labelled PETTR Reminders (NEVER tasks) for flagged/priority items.
"""

import asyncio
import datetime
import email
import email.header
import email.utils
import imaplib
import urllib.parse
import zoneinfo
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx

from backend import database

try:
    SGT_TZ: datetime.tzinfo = zoneinfo.ZoneInfo("Asia/Singapore")
except Exception:
    SGT_TZ = datetime.timezone(datetime.timedelta(hours=8))


def _normalize_timestamp_sgt(raw: Any) -> Optional[str]:
    if not raw:
        return None
    s = str(raw).strip()
    if not s:
        return None
    try:
        iso = s[:-1] + "+00:00" if s.endswith("Z") else s
        dt = datetime.datetime.fromisoformat(iso)
        if dt.tzinfo is not None:
            dt = dt.astimezone(SGT_TZ).replace(tzinfo=None)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        pass
    try:
        dt = email.utils.parsedate_to_datetime(s)
        if dt.tzinfo is not None:
            dt = dt.astimezone(SGT_TZ).replace(tzinfo=None)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return None


def _decode_mime_header(raw_val: Optional[str]) -> str:
    if not raw_val:
        return ""
    parts = []
    for chunk, charset in email.header.decode_header(str(raw_val)):
        if isinstance(chunk, bytes):
            enc = charset or "utf-8"
            try:
                parts.append(chunk.decode(enc, errors="replace"))
            except Exception:
                parts.append(chunk.decode("utf-8", errors="replace"))
        else:
            parts.append(str(chunk))
    return "".join(parts).strip()


def _apply_auto_reminders(provider: str, db_path: Optional[Path] = None, max_per_sync: int = 5) -> int:
    """Creates clearly labelled Reminders (NEVER tasks) for unreminded priority items when opted-in."""
    cfg = database.get_or_init_linked_config(provider, db_path=db_path)
    if not cfg.get("auto_reminders"):
        return 0
    conn = database.get_connection(db_path)
    rows = conn.execute("""
        SELECT id FROM linked_app_items
        WHERE provider = ? AND is_priority = 1 AND reminder_id IS NULL
        ORDER BY COALESCE(occurred_at, updated_at) DESC, id DESC
        LIMIT ?
    """, (provider, int(max_per_sync))).fetchall()
    created_count = 0
    for r in rows:
        res = database.create_linked_app_reminder(int(r["id"]), db_path=db_path)
        if res and not res.get("already_reminded"):
            created_count += 1
    return created_count


async def sync_github(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Syncs assigned issues, PR review requests, and unread notifications via GitHub REST API v3."""
    creds = database.get_decrypted_webview_credentials("github", db_path=db_path)
    token = (creds or {}).get("password") or ""
    if not token:
        err = "No GitHub token saved in settings"
        database.record_linked_sync_status("github", "error", error=err, db_path=db_path)
        return {"ok": False, "provider": "github", "error": err}

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "PETTR-Personal-Assistant",
    }

    collected: Dict[str, Dict[str, Any]] = {}
    try:
        async with httpx.AsyncClient(timeout=18.0, headers=headers, trust_env=False) as client:
            u_resp = await client.get("https://api.github.com/user")
            if u_resp.status_code == 401:
                raise RuntimeError("GitHub token unauthorized (401)")
            u_resp.raise_for_status()
            gh_user = u_resp.json() or {}
            login_handle = gh_user.get("login") or (creds or {}).get("username") or ""
            if login_handle:
                database.save_linked_config("github", extra={"handle": login_handle}, db_path=db_path)

            # 1. Open PR Review Requests (high priority)
            rev_resp = await client.get("https://api.github.com/search/issues", params={
                "q": "is:open review-requested:@me",
                "per_page": 20,
            })
            if rev_resp.status_code == 200:
                for it in (rev_resp.json() or {}).get("items") or []:
                    repo_url = it.get("repository_url") or ""
                    repo_name = "/".join(repo_url.split("/")[-2:]) if "/" in repo_url else "GitHub"
                    uid = f"gh-pr-rev-{it.get('id')}"
                    collected[uid] = {
                        "external_uid": uid,
                        "category": "pr_review",
                        "title": it.get("title") or "PR Review Requested",
                        "subtitle": f"{repo_name} · #{it.get('number')}",
                        "snippet": f"Review requested · @{((it.get('user') or {}).get('login') or 'author')}",
                        "source_url": it.get("html_url") or "",
                        "occurred_at": _normalize_timestamp_sgt(it.get("updated_at") or it.get("created_at")),
                        "is_priority": 1,
                    }

            # 2. Assigned Issues & PRs
            asg_resp = await client.get("https://api.github.com/issues", params={
                "filter": "assigned",
                "state": "open",
                "per_page": 25,
            })
            if asg_resp.status_code == 200:
                for it in (asg_resp.json() or []):
                    repo_full = ((it.get("repository") or {}).get("full_name")) or "GitHub"
                    uid = f"gh-issue-{it.get('id')}"
                    if uid in collected:
                        continue
                    labels = [str(lb.get("name") or "").lower() for lb in (it.get("labels") or [])]
                    is_prio = bool(it.get("pull_request")) or any(k in lb for lb in labels for k in ("urgent", "bug", "blocker", "high"))
                    collected[uid] = {
                        "external_uid": uid,
                        "category": "assigned",
                        "title": it.get("title") or "Assigned Item",
                        "subtitle": f"{repo_full} · #{it.get('number')}",
                        "snippet": "Pull Request" if it.get("pull_request") else "Assigned Issue",
                        "source_url": it.get("html_url") or "",
                        "occurred_at": _normalize_timestamp_sgt(it.get("updated_at") or it.get("created_at")),
                        "is_priority": 1 if is_prio else 0,
                    }

            # 3. Unread Notifications
            notif_resp = await client.get("https://api.github.com/notifications", params={"per_page": 20})
            if notif_resp.status_code == 200:
                for nf in (notif_resp.json() or []):
                    subj = nf.get("subject") or {}
                    repo_full = ((nf.get("repository") or {}).get("full_name")) or "GitHub"
                    reason = (nf.get("reason") or "").lower()
                    uid = f"gh-notif-{nf.get('id')}"
                    api_url = subj.get("url") or ""
                    html_url = f"https://github.com/{repo_full}/notifications"
                    if "github.com/repos/" in api_url:
                        html_url = api_url.replace("https://api.github.com/repos/", "https://github.com/").replace("/pulls/", "/pull/")
                    collected[uid] = {
                        "external_uid": uid,
                        "category": "notification",
                        "title": subj.get("title") or "GitHub Notification",
                        "subtitle": f"{repo_full} · {reason or 'activity'}",
                        "snippet": subj.get("type") or "Notification",
                        "source_url": html_url,
                        "occurred_at": _normalize_timestamp_sgt(nf.get("updated_at")),
                        "is_priority": 1 if reason in ("review_requested", "mention", "assign", "ci_activity") else 0,
                    }
    except Exception as exc:
        err = str(exc)[:220]
        database.record_linked_sync_status("github", "error", error=err, db_path=db_path)
        return {"ok": False, "provider": "github", "error": err}

    items = list(collected.values())
    database.replace_linked_app_items("github", items, db_path=db_path)
    reminded = _apply_auto_reminders("github", db_path=db_path)
    database.record_linked_sync_status("github", "success", error="", items_count=len(items), db_path=db_path)
    return {"ok": True, "provider": "github", "count": len(items), "auto_reminded": reminded}


def _fetch_imap_mailbox_sync(
    host: str,
    port: int,
    username: str,
    password: str,
    provider: str,
) -> List[Dict[str, Any]]:
    """Fetches flagged + unseen Inbox headers over IMAP SSL using stdlib imaplib."""
    results: Dict[str, Dict[str, Any]] = {}
    imap = imaplib.IMAP4_SSL(host, int(port), timeout=20)
    try:
        imap.login(username, password)
        status, _ = imap.select("INBOX", readonly=True)
        if status != "OK":
            raise RuntimeError("Could not open INBOX via IMAP")

        flagged_cat = "starred" if provider == "gmail" else "flagged"
        queries = [
            ("FLAGGED", flagged_cat, 1, 15),
            ("UNSEEN", "unread", 0, 15),
        ]
        for criteria, cat, is_prio, limit in queries:
            typ, data = imap.uid("search", None, criteria)
            if typ != "OK" or not data or not data[0]:
                continue
            uids = data[0].split()[-limit:]
            uids.reverse()
            for uid_b in uids:
                uid_str = uid_b.decode("ascii", errors="ignore")
                ext_uid = f"{provider}-imap-{uid_str}"
                if ext_uid in results:
                    continue
                ftyp, msg_data = imap.uid("fetch", uid_b, "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE MESSAGE-ID)])")
                if ftyp != "OK" or not msg_data:
                    continue
                raw_hdr = b""
                for part in msg_data:
                    if isinstance(part, tuple) and len(part) >= 2 and isinstance(part[1], (bytes, bytearray)):
                        raw_hdr = bytes(part[1])
                        break
                if not raw_hdr:
                    continue
                msg = email.message_from_bytes(raw_hdr)
                subj = _decode_mime_header(msg.get("Subject")) or "(No Subject)"
                sender = _decode_mime_header(msg.get("From"))
                dt_str = _normalize_timestamp_sgt(msg.get("Date"))
                src_url = (
                    f"https://mail.google.com/mail/u/0/#search/{urllib.parse.quote(subj[:80])}"
                    if provider == "gmail"
                    else f"https://outlook.office.com/mail/"
                )
                results[ext_uid] = {
                    "external_uid": ext_uid,
                    "category": cat,
                    "title": subj,
                    "subtitle": sender[:160],
                    "snippet": "Starred message" if cat == "starred" else ("Flagged message" if cat == "flagged" else "Unread in Inbox"),
                    "source_url": src_url,
                    "occurred_at": dt_str,
                    "is_priority": is_prio,
                }
    finally:
        try:
            imap.logout()
        except Exception:
            pass
    return list(results.values())


async def sync_gmail(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Syncs starred & unread Inbox threads from Gmail via IMAP SSL App Password."""
    creds = database.get_decrypted_webview_credentials("gmail", db_path=db_path)
    email_addr = (creds or {}).get("username") or ""
    app_pass = (creds or {}).get("password") or ""
    if not email_addr or not app_pass:
        err = "Save your Gmail address & Google App Password first"
        database.record_linked_sync_status("gmail", "error", error=err, db_path=db_path)
        return {"ok": False, "provider": "gmail", "error": err}

    try:
        items = await asyncio.to_thread(_fetch_imap_mailbox_sync, "imap.gmail.com", 993, email_addr, app_pass, "gmail")
    except Exception as exc:
        err = str(exc)[:220]
        database.record_linked_sync_status("gmail", "error", error=err, db_path=db_path)
        return {"ok": False, "provider": "gmail", "error": err}

    database.replace_linked_app_items("gmail", items, db_path=db_path)
    reminded = _apply_auto_reminders("gmail", db_path=db_path)
    database.record_linked_sync_status("gmail", "success", error="", items_count=len(items), db_path=db_path)
    return {"ok": True, "provider": "gmail", "count": len(items), "auto_reminded": reminded}


async def sync_outlook(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Syncs flagged & unread Outlook/Microsoft 365 messages via Graph Bearer token or IMAP SSL."""
    cfg = database.get_or_init_linked_config("outlook", db_path=db_path)
    creds = database.get_decrypted_webview_credentials("outlook", db_path=db_path)
    username = (creds or {}).get("username") or ""
    secret = (creds or {}).get("password") or ""
    if not secret:
        err = "Save an Outlook Graph token or IMAP credentials, or use Outlook Webview"
        database.record_linked_sync_status("outlook", "error", error=err, db_path=db_path)
        return {"ok": False, "provider": "outlook", "error": err}

    auth_mode = str((cfg.get("extra") or {}).get("auth_mode") or "").lower()
    use_graph = auth_mode == "graph_token" or secret.startswith("eyJ")
    items: List[Dict[str, Any]] = []
    try:
        if use_graph:
            headers = {"Authorization": f"Bearer {secret}", "Accept": "application/json"}
            params = {
                "$top": "25",
                "$filter": "isRead eq false or flag/flagStatus eq 'flagged'",
                "$select": "id,subject,from,receivedDateTime,bodyPreview,webLink,flag,isRead",
                "$orderby": "receivedDateTime desc",
            }
            async with httpx.AsyncClient(timeout=18.0, headers=headers, trust_env=False) as client:
                resp = await client.get("https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messages", params=params)
                if resp.status_code == 401:
                    raise RuntimeError("Outlook Graph token expired or unauthorized (401)")
                resp.raise_for_status()
                for m in (resp.json() or {}).get("value") or []:
                    is_flagged = ((m.get("flag") or {}).get("flagStatus") or "").lower() == "flagged"
                    sender_obj = ((m.get("from") or {}).get("emailAddress")) or {}
                    sender_str = sender_obj.get("name") or sender_obj.get("address") or ""
                    uid = f"outlook-graph-{m.get('id')}"
                    items.append({
                        "external_uid": uid,
                        "category": "flagged" if is_flagged else "unread",
                        "title": m.get("subject") or "(No Subject)",
                        "subtitle": sender_str[:160],
                        "snippet": str(m.get("bodyPreview") or "")[:240],
                        "source_url": m.get("webLink") or "https://outlook.office.com/mail/",
                        "occurred_at": _normalize_timestamp_sgt(m.get("receivedDateTime")),
                        "is_priority": 1 if is_flagged else 0,
                    })
        else:
            if not username:
                raise RuntimeError("Email/username is required for Outlook IMAP sync")
            imap_host = str((cfg.get("extra") or {}).get("imap_host") or "outlook.office365.com").strip()
            items = await asyncio.to_thread(_fetch_imap_mailbox_sync, imap_host, 993, username, secret, "outlook")
    except Exception as exc:
        err = str(exc)[:220]
        database.record_linked_sync_status("outlook", "error", error=err, db_path=db_path)
        return {"ok": False, "provider": "outlook", "error": err}

    database.replace_linked_app_items("outlook", items, db_path=db_path)
    reminded = _apply_auto_reminders("outlook", db_path=db_path)
    database.record_linked_sync_status("outlook", "success", error="", items_count=len(items), db_path=db_path)
    return {"ok": True, "provider": "outlook", "count": len(items), "auto_reminded": reminded}


async def sync_provider(provider: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    prov = (provider or "").strip().lower()
    if prov == "github":
        return await sync_github(db_path=db_path)
    if prov == "gmail":
        return await sync_gmail(db_path=db_path)
    if prov == "outlook":
        return await sync_outlook(db_path=db_path)
    raise ValueError(f"Unsupported linked provider: {provider}")


async def linked_providers_scheduler_loop() -> None:
    """Background polling loop for enabled Phase 3 providers (GitHub, Outlook, Gmail)."""
    await asyncio.sleep(20)
    while True:
        try:
            for prov in database.PHASE3_PROVIDERS:
                cfg = database.get_or_init_linked_config(prov)
                if not cfg.get("enabled"):
                    continue
                rem = cfg.get("next_refresh_seconds")
                if rem is None or rem <= 0:
                    await sync_provider(prov)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            print(f"[LinkedProviders] Scheduler warning: {exc}")
        await asyncio.sleep(60)
