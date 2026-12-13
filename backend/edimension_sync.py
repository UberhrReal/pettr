"""
SUTD eDimension (Blackboard Learn) ICS Calendar Sync & Browser Companion Ingest Service.

- Phase 1: Polls the student's tokenized personal eDimension `.ics` feed URL (zero SSO/password storage),
  normalizes timezones into Asia/Singapore (SGT), classifies deadline assignments vs class/exam events,
  maps SUTD module codes (`50.005`, `10.014`, etc.) to PETTR `School` projects, and creates 24h reminders.
- Phase 2: Accepts structured course/announcement/gradebook payloads pushed from an authenticated
  eDimension browser session via a scoped ingest bearer token (`POST /api/integrations/edimension/ingest`).
"""

import asyncio
import datetime
import hashlib
import html
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import zoneinfo

import httpx

from backend import database

try:
    SGT_TZ: datetime.tzinfo = zoneinfo.ZoneInfo("Asia/Singapore")
except Exception:
    SGT_TZ = datetime.timezone(datetime.timedelta(hours=8))

SUTD_COURSE_RE = re.compile(r"(?<![A-Za-z0-9])(\d{2}\.\d{3}[A-Z]?)(?![A-Za-z0-9])", re.IGNORECASE)
COURSE_TITLE_RE = re.compile(
    r"[\[(]?(?<![A-Za-z0-9])(\d{2}\.\d{3}[A-Z]?)(?![A-Za-z0-9])(?:\s*[-:|]\s*([A-Za-z0-9 &/'+\-]{3,52}))?[\])]?",
    re.IGNORECASE,
)

DEADLINE_KEYWORDS_RE = re.compile(
    r"\b(due|assignment|homework|hw|lab|quiz|submission|submit|pset|problem\s*set|report|deliverable|checkpoint|milestone|project\s*due|peer\s*review)\b",
    re.IGNORECASE,
)
EVENT_KEYWORDS_RE = re.compile(
    r"\b(lecture|cohort|studio|tutorial|exam|midterm|final|seminar|workshop|recitation|office\s*hours|class|briefing)\b",
    re.IGNORECASE,
)


def _unfold_ics_lines(ics_text: str) -> List[str]:
    """Unfolds RFC 5545 folded lines (CRLF/LF followed by linear whitespace)."""
    text = (ics_text or "").replace("\r\n", "\n").replace("\r", "\n")
    raw_lines = text.split("\n")
    unfolded: List[str] = []
    for line in raw_lines:
        if (line.startswith(" ") or line.startswith("\t")) and unfolded:
            unfolded[-1] += line[1:]
        else:
            unfolded.append(line)
    return unfolded


def _unescape_ics_text(val: str) -> str:
    if not val:
        return ""
    return (
        val.replace("\\n", "\n")
        .replace("\\N", "\n")
        .replace("\\,", ",")
        .replace("\\;", ";")
        .replace("\\\\", "\\")
        .strip()
    )


def _normalize_ics_datetime(raw_val: str, params_str: str = "") -> Optional[str]:
    """Normalizes ICS DTSTART/DTEND strings into local Asia/Singapore YYYY-MM-DD HH:MM:SS."""
    val = (raw_val or "").strip()
    if not val:
        return None

    # All-day / date-only format: YYYYMMDD
    if re.fullmatch(r"\d{8}", val):
        dt = datetime.datetime.strptime(val, "%Y%m%d")
        return dt.strftime("%Y-%m-%d 23:59:00") if "END" in params_str.upper() else dt.strftime("%Y-%m-%d 09:00:00")

    is_utc = val.endswith("Z")
    clean_digits = val[:-1] if is_utc else val
    dt_obj: Optional[datetime.datetime] = None
    for fmt in ("%Y%m%dT%H%M%S", "%Y%m%dT%H%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            dt_obj = datetime.datetime.strptime(clean_digits, fmt)
            break
        except ValueError:
            continue
    if dt_obj is None:
        return None

    if is_utc:
        dt_obj = dt_obj.replace(tzinfo=datetime.timezone.utc).astimezone(SGT_TZ).replace(tzinfo=None)
    else:
        tz_match = re.search(r"TZID=([^;:]+)", params_str or "", re.IGNORECASE)
        if tz_match:
            tz_name = tz_match.group(1).strip().strip('"')
            try:
                src_tz = zoneinfo.ZoneInfo(tz_name)
                dt_obj = dt_obj.replace(tzinfo=src_tz).astimezone(SGT_TZ).replace(tzinfo=None)
            except Exception:
                pass
    return dt_obj.strftime("%Y-%m-%d %H:%M:%S")


def parse_ics_events(ics_text: str) -> List[Dict[str, Any]]:
    """Parses RFC 5545 VEVENT entries cleanly with SGT timezone normalization."""
    lines = _unfold_ics_lines(ics_text)
    events: List[Dict[str, Any]] = []
    cur: Optional[Dict[str, Any]] = None

    for line in lines:
        upper = line.strip().upper()
        if upper == "BEGIN:VEVENT":
            cur = {"categories": "", "status": "CONFIRMED", "location": "", "url": "", "description": "", "summary": ""}
            continue
        if upper == "END:VEVENT":
            if cur is not None and str(cur.get("status", "")).upper() != "CANCELLED":
                if not cur.get("uid"):
                    seed = f"{cur.get('summary','')}|{cur.get('dtstart','')}"
                    cur["uid"] = hashlib.sha256(seed.encode("utf-8")).hexdigest()[:24]
                if cur.get("summary") and cur.get("dtstart"):
                    events.append(cur)
            cur = None
            continue
        if cur is None or ":" not in line:
            continue

        prop_part, value_part = line.split(":", 1)
        if ";" in prop_part:
            prop_name, params_str = prop_part.split(";", 1)
        else:
            prop_name, params_str = prop_part, ""
        key = prop_name.strip().upper()
        val = value_part.strip()

        if key == "UID":
            cur["uid"] = _unescape_ics_text(val)
        elif key == "SUMMARY":
            cur["summary"] = _unescape_ics_text(val)
        elif key == "DESCRIPTION":
            cur["description"] = _unescape_ics_text(val)
        elif key == "LOCATION":
            cur["location"] = _unescape_ics_text(val)
        elif key == "URL":
            cur["url"] = val
        elif key == "STATUS":
            cur["status"] = val.upper()
        elif key == "CATEGORIES":
            prev = cur.get("categories", "")
            unesc = _unescape_ics_text(val)
            cur["categories"] = f"{prev}, {unesc}".strip(", ") if prev else unesc
        elif key == "DTSTART":
            cur["dtstart"] = _normalize_ics_datetime(val, params_str)
            cur["dtstart_is_date_only"] = bool(re.fullmatch(r"\d{8}", val))
        elif key == "DTEND":
            cur["dtend"] = _normalize_ics_datetime(val, params_str + ";END")

    return events


def normalize_course_info(raw_code: str = "", raw_name: str = "") -> Tuple[str, str, str]:
    """Delegates to database._canonical_edimension_course for single-source normalization."""
    return database._canonical_edimension_course(raw_code, raw_name)


def normalize_announcement_timestamp(raw_val: Any) -> Optional[str]:
    """
    Parses ISO-8601, epoch seconds/ms, or Blackboard Classic date strings into SGT `YYYY-MM-DD HH:MM:SS`.
    Returns None when absent or unparseable — NEVER fabricates today's timestamp.
    """
    if raw_val is None:
        return None
    if isinstance(raw_val, (int, float)):
        ts = float(raw_val)
        if ts > 1e11:
            ts /= 1000.0
        if 1e8 < ts < 4.5e9:
            return datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc).astimezone(SGT_TZ).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M:%S")
        return None

    s = re.sub(r"\s+", " ", str(raw_val)).strip()
    if not s or s.lower() in {"none", "null", "undefined", "date unknown", "unknown"}:
        return None

    if re.fullmatch(r"\d+(?:\.\d+)?", s):
        return normalize_announcement_timestamp(float(s))

    # Strip leading weekday name and trailing short TZ labels like SGT/UTC/EST
    cleaned = re.sub(r"^(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,\s*", "", s, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+(?:SGT|UTC|GMT|EST|EDT|PST|PDT)\b", "", cleaned, flags=re.IGNORECASE).strip()

    # ISO-8601 fast path
    if re.match(r"^\d{4}-\d{2}-\d{2}", cleaned):
        iso_candidate = cleaned[:-1] + "+00:00" if cleaned.endswith("Z") else cleaned
        try:
            dt = datetime.datetime.fromisoformat(iso_candidate)
            if dt.tzinfo is not None:
                dt = dt.astimezone(SGT_TZ).replace(tzinfo=None)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            pass

    for fmt in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%B %d, %Y %I:%M:%S %p",
        "%B %d, %Y %I:%M %p",
        "%b %d, %Y %I:%M:%S %p",
        "%b %d, %Y %I:%M %p",
        "%B %d, %Y %H:%M:%S",
        "%B %d, %Y %H:%M",
        "%B %d, %Y",
        "%b %d, %Y",
        "%d %B %Y %H:%M:%S",
        "%d %b %Y %H:%M:%S",
        "%d %B %Y %H:%M",
        "%d %b %Y %H:%M",
        "%d %B %Y",
        "%d %b %Y",
    ):
        try:
            return datetime.datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue

    # Fallback to dateparser only when string contains an explicit 4-digit year
    if re.search(r"\b(?:19|20)\d{2}\b", cleaned):
        try:
            import dateparser
            parsed = dateparser.parse(
                cleaned,
                settings={"TIMEZONE": "Asia/Singapore", "RETURN_AS_TIMEZONE_AWARE": False},
            )
            if parsed:
                return parsed.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            pass
    return None


def extract_course_info(summary: str, categories: str = "", description: str = "") -> Tuple[str, str]:
    """Detects SUTD module codes (`50.005`, etc.) and returns normalized `(course_code, display_name)`."""
    for source in (categories, summary, description):
        if not source:
            continue
        m = SUTD_COURSE_RE.search(source)
        if not m:
            continue
        code = m.group(1).upper()
        cat_clean = (categories or "").strip()
        if cat_clean and code in cat_clean.upper():
            parts = re.split(r"[:|,]", cat_clean)[0].strip()
            _, norm_code, norm_disp = normalize_course_info(code, parts)
            if norm_disp:
                return norm_code or code, norm_disp
        cm = COURSE_TITLE_RE.search(source)
        if cm and cm.group(2):
            candidate = cm.group(2).strip(" -:|")
            if candidate and not DEADLINE_KEYWORDS_RE.search(candidate) and len(candidate.split()) <= 5:
                _, norm_code, norm_disp = normalize_course_info(code, f"{code} {candidate}")
                if norm_disp:
                    return norm_code or code, norm_disp
        return code, code

    cat_fallback = (categories or "").strip()
    if cat_fallback:
        first = cat_fallback.split(",")[0].strip()
        _, norm_code, norm_disp = normalize_course_info("", first)
        if norm_disp and len(norm_disp) <= 64:
            return norm_code, norm_disp
    return "", ""


def classify_ics_vevent(ev: Dict[str, Any]) -> str:
    """Distinguishes deadline assignments (`task`) from timed classes/exams (`event`)."""
    summary = ev.get("summary") or ""
    desc = ev.get("description") or ""
    dtstart = ev.get("dtstart") or ""
    dtend = ev.get("dtend") or ""

    text_blob = f"{summary} {desc}"
    has_deadline_kw = bool(DEADLINE_KEYWORDS_RE.search(text_blob))
    has_event_kw = bool(EVENT_KEYWORDS_RE.search(summary))

    if has_event_kw and not re.search(r"\b(due|submit|submission|deadline)\b", summary, re.IGNORECASE):
        return "event"
    if has_deadline_kw or ev.get("dtstart_is_date_only"):
        return "task"
    if dtstart and dtend and dtstart != dtend:
        try:
            s_dt = datetime.datetime.strptime(dtstart, "%Y-%m-%d %H:%M:%S")
            e_dt = datetime.datetime.strptime(dtend, "%Y-%m-%d %H:%M:%S")
            mins = (e_dt - s_dt).total_seconds() / 60.0
            if 10 <= mins <= 480:
                return "event"
        except Exception:
            pass
    return "task"


def clean_announcement_html(raw_html: str) -> str:
    """Converts Blackboard HTML announcement markup into readable plain text while preserving links & paragraphs."""
    text = raw_html or ""

    def _expand_anchor(match: re.Match) -> str:
        href = html.unescape((match.group(1) or "").strip())
        inner = re.sub(r"<[^>]+>", " ", match.group(2) or "")
        inner_clean = re.sub(r"\s+", " ", html.unescape(inner)).strip()
        if href.startswith(("http://", "https://")):
            if not inner_clean:
                return href
            if href in inner_clean or inner_clean.startswith(("http://", "https://")):
                return inner_clean
            return f"{inner_clean} ({href})"
        return inner_clean

    text = re.sub(r'<a\b[^>]*href=["\'](https?://[^"\']+)["\'][^>]*>(.*?)</a>', _expand_anchor, text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"<\s*br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</\s*(p|div|li|h[1-6]|tr)\s*>", "\n\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    raw_lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.split("\n")]
    out_lines: List[str] = []
    for ln in raw_lines:
        if not ln:
            if out_lines and out_lines[-1] != "":
                out_lines.append("")
        else:
            out_lines.append(ln)
    return "\n".join(out_lines).strip()


def extract_announcement_digest_and_due(title: str, body_text: str) -> Tuple[str, Optional[str]]:
    """Produces a concise 1-2 sentence digest and extracts any explicit deadline timestamp."""
    collapsed = re.sub(r"\s+", " ", (body_text or title or "")).strip()
    sentences = re.split(r"(?<=[.!?])\s+", collapsed)
    summary = " ".join(sentences[:2]).strip() if sentences else collapsed
    if len(summary) > 220:
        summary = summary[:217].rstrip() + "..."

    due_iso: Optional[str] = None
    full_blob = f"{title}. {body_text}"
    # Explicit YYYY-MM-DD match first
    iso_m = re.search(r"\b(20\d{2}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}))?\b", full_blob)
    if iso_m:
        t_part = iso_m.group(2) or "23:59"
        due_iso = f"{iso_m.group(1)} {t_part}:00"
    else:
        # Try textual deadline phrases like "due 18 Dec 2026 23:59" or "by 18 December 2026"
        due_phrase = re.search(
            r"\b(?:due(?:\s+on|\s+by)?|submit\s+by|deadline(?:\s*:)?|before)\s+([A-Za-z0-9,:\s/\-]{4,36})",
            full_blob,
            re.IGNORECASE,
        )
        if due_phrase:
            snippet = due_phrase.group(1).strip(" .;,")
            try:
                import dateparser

                parsed = dateparser.parse(
                    snippet,
                    settings={
                        "PREFER_DATES_FROM": "future",
                        "TIMEZONE": "Asia/Singapore",
                        "RETURN_AS_TIMEZONE_AWARE": False,
                    },
                )
                if parsed:
                    if parsed.hour == 0 and parsed.minute == 0 and not re.search(r"\d{1,2}:\d{2}|am|pm", snippet, re.IGNORECASE):
                        parsed = parsed.replace(hour=23, minute=59, second=0)
                    due_iso = parsed.strftime("%Y-%m-%d %H:%M:00")
            except Exception:
                due_iso = None

    return summary, due_iso


def _effective_ics_date(dtstart: str, dtend: Optional[str] = None) -> Optional[datetime.date]:
    """Extracts the effective end date (or start date if no end) for filtering out historical events."""
    candidates: List[datetime.date] = []
    for raw in (dtstart, dtend):
        if not raw:
            continue
        day_part = str(raw).strip().split(" ")[0].split("T")[0]
        try:
            candidates.append(datetime.date.fromisoformat(day_part))
        except Exception:
            continue
    return max(candidates) if candidates else None


def sync_edimension_ics_text(ics_text: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Parses raw `.ics` calendar text, skips historical events earlier than today,
    prunes stale unimported past entries, and stores upcoming items strictly in `edimension_items`.
    """
    database.get_or_init_edimension_feed(db_path=db_path)

    if "BEGIN:VEVENT" not in (ics_text or "") and "BEGIN:VCALENDAR" not in (ics_text or ""):
        database.update_edimension_sync_state("error", error="Invalid or empty ICS calendar payload", db_path=db_path)
        return {"ok": False, "status": "error", "error": "Invalid or empty ICS calendar payload"}

    today_d = datetime.date.today()
    events = parse_ics_events(ics_text)
    created = 0
    updated = 0
    unchanged = 0
    skipped_past = 0
    courses = set()

    for ev in events:
        eff_date = _effective_ics_date(ev.get("dtstart", ""), ev.get("dtend"))
        if eff_date is not None and eff_date < today_d:
            skipped_past += 1
            continue

        classified = classify_ics_vevent(ev)
        item_type = "event" if classified == "event" else "deadline"
        code, proj_name = extract_course_info(ev.get("summary", ""), ev.get("categories", ""), ev.get("description", ""))
        if proj_name:
            courses.add(proj_name)
        desc_parts = [ev.get("description", "").strip()]
        if ev.get("location"):
            desc_parts.append(f"Location: {ev['location']}")
        desc = "\n".join(p for p in desc_parts if p)

        res = database.upsert_edimension_isolated_item(
            provider=database.EDIMENSION_PROVIDER,
            external_uid=ev["uid"],
            item_type=item_type,
            title=ev["summary"],
            due_or_start=ev["dtstart"],
            end_time=ev.get("dtend"),
            description=desc,
            course_code=code,
            project_name=proj_name,
            source_url=ev.get("url", ""),
            db_path=db_path,
        )
        if res["action"] == "created":
            created += 1
        elif res["action"] == "updated":
            updated += 1
        else:
            unchanged += 1

    database.prune_past_edimension_items(cutoff_date_str=today_d.isoformat(), db_path=db_path)
    active_synced = created + updated + unchanged
    database.update_edimension_sync_state("ok", error="", items_synced_count=active_synced, db_path=db_path)
    return {
        "ok": True,
        "status": "ok",
        "total_parsed": len(events),
        "active_synced": active_synced,
        "skipped_past": skipped_past,
        "created": created,
        "updated": updated,
        "unchanged": unchanged,
        "courses_mapped": sorted(courses),
    }


async def sync_edimension_feed(db_path: Optional[Path] = None, force: bool = False) -> Dict[str, Any]:
    """Polls the configured SUTD eDimension `.ics` URL with HTTP cache headers and resilient error handling."""
    feed = database.get_or_init_edimension_feed(db_path=db_path)
    url = (feed.get("feed_url") or "").strip()
    if not url:
        return {"ok": False, "status": "unconfigured", "error": "No eDimension .ics URL configured"}
    if not (url.startswith("https://") or url.startswith("http://")):
        err = "ICS feed URL must begin with https:// or http://"
        database.update_edimension_sync_state("error", error=err, db_path=db_path)
        return {"ok": False, "status": "error", "error": err}

    headers: Dict[str, str] = {"User-Agent": "PETTR-eDimension-Sync/1.0"}
    if not force:
        if feed.get("etag"):
            headers["If-None-Match"] = feed["etag"]
        if feed.get("last_modified"):
            headers["If-Modified-Since"] = feed["last_modified"]

    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
            resp = await client.get(url, headers=headers)
        if resp.status_code == 304:
            database.update_edimension_sync_state("ok", error="", db_path=db_path)
            return {"ok": True, "status": "not_modified", "created": 0, "updated": 0, "unchanged": 0}
        if resp.status_code >= 400:
            err = f"eDimension calendar returned HTTP {resp.status_code}"
            database.update_edimension_sync_state("error", error=err, db_path=db_path)
            return {"ok": False, "status": "error", "error": err}

        result = sync_edimension_ics_text(resp.text, db_path=db_path)
        if result.get("ok"):
            database.update_edimension_sync_state(
                "ok",
                error="",
                etag=resp.headers.get("etag"),
                last_modified=resp.headers.get("last-modified"),
                items_synced_count=result.get("active_synced", result.get("total_parsed", 0)),
                db_path=db_path,
            )
        return result
    except Exception as exc:
        err = f"Sync error: {str(exc)[:180]}"
        database.update_edimension_sync_state("error", error=err, db_path=db_path)
        return {"ok": False, "status": "error", "error": err}


def ingest_edimension_payload(payload: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Ingests active courses, accurately dated recent announcements, and isolated deadlines (never creates PETTR projects)."""
    database.get_or_init_edimension_feed(db_path=db_path)
    today_d = datetime.date.today()
    replace_stale = bool(payload.get("replace_stale"))
    try:
        max_age_days = max(1, int(payload.get("max_age_days") or 90))
    except Exception:
        max_age_days = 90
    cutoff_d = today_d - datetime.timedelta(days=max_age_days)

    courses_in = payload.get("courses") or []
    announcements_in = payload.get("announcements") or []
    deadlines_in = payload.get("deadlines") or []

    course_lookup: Dict[str, str] = {}
    active_course_keys: List[str] = []
    courses_synced = 0
    for c in courses_in:
        if not isinstance(c, dict):
            continue
        raw_code = str(c.get("course_code") or "").strip()
        raw_name = str(c.get("course_name") or c.get("name") or "").strip()
        ckey, ccode, cdisp = normalize_course_info(raw_code, raw_name)
        if not ckey or not cdisp:
            continue
        term_name = str(c.get("term_name") or "").strip()
        saved = database.upsert_edimension_course(
            course_key=ckey,
            course_code=ccode,
            course_name=cdisp,
            term_name=term_name,
            is_active=True,
            db_path=db_path,
        )
        if saved:
            course_lookup[ckey] = saved["course_name"]
            if ckey not in active_course_keys:
                active_course_keys.append(ckey)
                courses_synced += 1

    ann_created = 0
    ann_updated = 0
    ann_skipped_old = 0
    kept_ann_uids: List[str] = []

    for ann in announcements_in:
        if not isinstance(ann, dict):
            continue
        title = re.sub(r"\s+", " ", str(ann.get("title") or "")).strip()
        if not title:
            continue
        raw_body = str(ann.get("body") or ann.get("body_html") or "")
        body_clean = clean_announcement_html(raw_body)

        raw_code = str(ann.get("course_code") or "").strip()
        raw_cname = str(ann.get("course_name") or "").strip()
        ckey, ccode, cdisp = normalize_course_info(raw_code, raw_cname)
        if not ckey:
            ex_code, ex_disp = extract_course_info(title, raw_cname, body_clean)
            ckey, ccode, cdisp = normalize_course_info(ex_code, ex_disp)
        if ckey and ckey in course_lookup:
            cdisp = course_lookup[ckey]
        elif ckey and cdisp:
            database.upsert_edimension_course(
                course_key=ckey,
                course_code=ccode,
                course_name=cdisp,
                is_active=True,
                db_path=db_path,
            )
            course_lookup[ckey] = cdisp

        posted_norm = normalize_announcement_timestamp(ann.get("posted_at") or ann.get("created") or ann.get("modified"))
        if posted_norm:
            try:
                p_date = datetime.date.fromisoformat(posted_norm.split(" ")[0])
                if p_date < cutoff_d:
                    ann_skipped_old += 1
                    continue
            except Exception:
                pass

        uid = str(ann.get("uid") or ann.get("id") or "").strip()
        if not uid:
            uid = hashlib.sha256(f"{ccode}|{title}|{posted_norm or ''}".encode("utf-8")).hexdigest()[:24]

        summary, extracted_due = extract_announcement_digest_and_due(title, body_clean)
        explicit_due = normalize_announcement_timestamp(ann.get("due_date")) or extracted_due
        res = database.upsert_edimension_announcement(
            external_uid=uid,
            title=title,
            body=body_clean,
            course_code=ccode,
            course_name=cdisp,
            posted_at=posted_norm,
            source_url=str(ann.get("url") or ann.get("source_url") or ""),
            summary=summary,
            extracted_due_date=explicit_due,
            overwrite_posted_at=replace_stale,
            db_path=db_path,
        )
        kept_ann_uids.append(uid)
        if res["action"] == "created":
            ann_created += 1
        else:
            ann_updated += 1

    if replace_stale:
        if active_course_keys:
            database.prune_stale_edimension_courses(active_course_keys, db_path=db_path)
        if kept_ann_uids or ann_skipped_old > 0:
            database.prune_stale_edimension_announcements(kept_ann_uids, max_age_days=max_age_days, db_path=db_path)

    dl_created = 0
    dl_updated = 0
    dl_skipped_past = 0
    for dl in deadlines_in:
        if not isinstance(dl, dict):
            continue
        title = str(dl.get("title") or "").strip()
        due = str(dl.get("due_date") or "").strip()
        if not title or not due:
            continue
        eff_date = _effective_ics_date(due)
        if eff_date is not None and eff_date < today_d:
            dl_skipped_past += 1
            continue
        ckey, code, proj_name = normalize_course_info(
            str(dl.get("course_code") or "").strip(),
            str(dl.get("course_name") or "").strip(),
        )
        if not proj_name:
            code, proj_name = extract_course_info(title)
        uid = str(dl.get("uid") or dl.get("id") or hashlib.sha256(f"{proj_name}|{title}|{due}".encode("utf-8")).hexdigest()[:24])
        res = database.upsert_edimension_isolated_item(
            provider=database.EDIMENSION_PROVIDER,
            external_uid=uid,
            item_type="deadline",
            title=title,
            due_or_start=due,
            description=str(dl.get("description") or ""),
            course_code=code,
            project_name=proj_name,
            source_url=str(dl.get("url") or ""),
            db_path=db_path,
        )
        if res["action"] == "created":
            dl_created += 1
        elif res["action"] == "updated":
            dl_updated += 1

    return {
        "ok": True,
        "courses_synced": courses_synced,
        "announcements_created": ann_created,
        "announcements_updated": ann_updated,
        "announcements_skipped_old": ann_skipped_old,
        "deadlines_created": dl_created,
        "deadlines_updated": dl_updated,
        "deadlines_skipped_past": dl_skipped_past,
    }


async def edimension_sync_scheduler_loop():
    """Background async loop polling enabled SUTD eDimension `.ics` feeds on the configured cadence."""
    await asyncio.sleep(15)
    while True:
        try:
            feed = database.get_or_init_edimension_feed()
            if feed.get("enabled") and (feed.get("feed_url") or "").strip():
                interval_mins = max(5, int(feed.get("sync_interval_minutes") or 30))
                last_raw = feed.get("last_synced_at")
                should_sync = True
                if last_raw:
                    try:
                        last_dt = datetime.datetime.fromisoformat(str(last_raw).replace("T", " ").split(".")[0])
                        elapsed_mins = (datetime.datetime.now() - last_dt).total_seconds() / 60.0
                        should_sync = elapsed_mins >= interval_mins
                    except Exception:
                        should_sync = True
                if should_sync:
                    await sync_edimension_feed(force=False)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"[PETTR] eDimension scheduler check warning: {e}")
        await asyncio.sleep(60)
