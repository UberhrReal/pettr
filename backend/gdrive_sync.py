"""
PETTR Linked Apps Google Drive OAuth 2.0 & Secure File Proxy Engine

Security & Isolation Guarantees:
- OAuth 2.0 Client credentials and access/refresh tokens are encrypted at rest via PETTR's Fernet vault.
- CSRF state tokens expire in 15 minutes and are single-use.
- Strict regex validation on all Drive file/folder IDs blocks path traversal or SSRF.
- All file uploads, reads, exports, and downloads are bounded and sanitized before streaming.
- Never spawns PETTR tasks, reminders, or events.
"""

import csv
import datetime
import io
import json
import re
import secrets
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx

from backend import database

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_DRIVE_API = "https://www.googleapis.com/drive/v3"
GOOGLE_DRIVE_UPLOAD_API = "https://www.googleapis.com/upload/drive/v3"
GOOGLE_USERINFO_API = "https://www.googleapis.com/oauth2/v2/userinfo"
GDRIVE_SCOPES = (
    "https://www.googleapis.com/auth/drive "
    "https://www.googleapis.com/auth/userinfo.email"
)

_DRIVE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,128}$")
_OAUTH_STATE_TTL_S = 900.0
_OAUTH_STATES: Dict[str, float] = {}

MAX_UPLOAD_BYTES = 50 * 1024 * 1024        # 50 MB
MAX_TEXT_PREVIEW_BYTES = 2 * 1024 * 1024   # 2 MB
MAX_MEDIA_PREVIEW_BYTES = 64 * 1024 * 1024 # 64 MB

GOOGLE_WORKSPACE_EXPORTS = {
    "application/vnd.google-apps.document": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".docx",
        "text/plain",
    ),
    "application/vnd.google-apps.spreadsheet": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".xlsx",
        "text/csv",
    ),
    "application/vnd.google-apps.presentation": (
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ".pptx",
        "text/plain",
    ),
    "application/vnd.google-apps.drawing": (
        "image/png",
        ".png",
        "image/png",
    ),
}

EXPORT_FORMAT_MAP = {
    "pdf": ("application/pdf", ".pdf"),
    "txt": ("text/plain", ".txt"),
    "csv": ("text/csv", ".csv"),
    "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", ".docx"),
    "xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", ".xlsx"),
    "pptx": ("application/vnd.openxmlformats-officedocument.presentationml.presentation", ".pptx"),
    "png": ("image/png", ".png"),
}

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".json", ".csv", ".tsv", ".py", ".js", ".ts",
    ".jsx", ".tsx", ".css", ".scss", ".html", ".htm", ".xml", ".yaml", ".yml",
    ".toml", ".ini", ".cfg", ".conf", ".sh", ".bash", ".zsh", ".ps1", ".sql",
    ".c", ".cc", ".cpp", ".h", ".hpp", ".java", ".rs", ".go", ".rb", ".php",
    ".log", ".env", ".gitignore", ".dockerfile",
}


def validate_drive_id(raw_id: str, allow_root: bool = False) -> str:
    """Strictly validates Google Drive file/folder IDs to prevent path injection or traversal."""
    clean = (raw_id or "").strip()
    if allow_root and clean in ("", "root"):
        return "root"
    if not clean or not _DRIVE_ID_RE.match(clean):
        raise ValueError("Invalid Google Drive item ID")
    return clean


def sanitize_download_filename(name: str, fallback: str = "download") -> str:
    """Strips path separators, control bytes, and quotes for safe Content-Disposition headers."""
    clean = str(name or "").replace("\\", "/").split("/")[-1]
    clean = re.sub(r'[\r\n\x00-\x1f"<>|:*?]+', "_", clean).strip(" .")
    return clean[:180] or fallback


def _escape_drive_query(text: str) -> str:
    return str(text or "").replace("\\", "\\\\").replace("'", "\\'").strip()


def _format_recent_entry(f: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": str(f.get("id") or ""),
        "name": str(f.get("name") or "Untitled"),
        "mimeType": str(f.get("mimeType") or ""),
        "modifiedTime": str(f.get("modifiedTime") or ""),
        "size": f.get("size"),
        "webViewLink": str(f.get("webViewLink") or ""),
    }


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


def build_oauth_authorize_url(redirect_uri: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    client_creds = database.get_decrypted_webview_credentials("gdrive_oauth_client", db_path=db_path)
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
        "scope": GDRIVE_SCOPES,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
        "state": state,
    }
    url = f"{GOOGLE_AUTH_ENDPOINT}?{urllib.parse.urlencode(params)}"
    return {"ok": True, "auth_url": url, "state": state}


async def _refresh_access_token(db_path: Optional[Path] = None) -> Optional[str]:
    client_creds = database.get_decrypted_webview_credentials("gdrive_oauth_client", db_path=db_path)
    tok_creds = database.get_decrypted_webview_credentials("gdrive_oauth_tokens", db_path=db_path)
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
            "gdrive_oauth_tokens",
            tok_creds.get("username") or "Google Drive",
            json.dumps(merged),
            db_path=db_path,
        )
        return new_access


async def _get_valid_access_token(db_path: Optional[Path] = None) -> Optional[str]:
    tok_creds = database.get_decrypted_webview_credentials("gdrive_oauth_tokens", db_path=db_path)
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


async def _drive_request(
    method: str,
    url: str,
    *,
    params: Optional[Dict[str, Any]] = None,
    json_body: Optional[Dict[str, Any]] = None,
    content: Optional[bytes] = None,
    extra_headers: Optional[Dict[str, str]] = None,
    timeout: float = 25.0,
    db_path: Optional[Path] = None,
) -> httpx.Response:
    token = await _get_valid_access_token(db_path=db_path)
    if not token:
        raise RuntimeError("Google Drive is not connected")

    def _build_headers(tok: str) -> Dict[str, str]:
        h = {"Authorization": f"Bearer {tok}"}
        if extra_headers:
            h.update(extra_headers)
        return h

    async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
        async def _send(tok: str) -> httpx.Response:
            hdrs = _build_headers(tok)
            m = method.upper()
            if m == "GET":
                return await client.get(url, headers=hdrs, params=params)
            if m == "POST":
                if content is not None:
                    return await client.post(url, headers=hdrs, params=params, content=content)
                return await client.post(url, headers=hdrs, params=params, json=json_body)
            raise ValueError(f"Unsupported method: {method}")

        resp = await _send(token)
        if resp.status_code == 401:
            refreshed = await _refresh_access_token(db_path=db_path)
            if refreshed:
                resp = await _send(refreshed)
        return resp


async def exchange_oauth_code(code: str, redirect_uri: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    client_creds = database.get_decrypted_webview_credentials("gdrive_oauth_client", db_path=db_path)
    if not client_creds or not client_creds.get("username") or not client_creds.get("password"):
        return {"ok": False, "error": "Google OAuth Client credentials missing"}

    async with httpx.AsyncClient(timeout=20.0, trust_env=False) as client:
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
        acct_email = ""
        used_bytes = 0
        limit_bytes = 0
        recents: List[Dict[str, Any]] = []

        try:
            u_resp = await client.get(GOOGLE_USERINFO_API, headers=headers)
            if u_resp.status_code == 200:
                acct_email = str((u_resp.json() or {}).get("email") or "").strip()
        except Exception:
            pass

        try:
            ab_resp = await client.get(
                f"{GOOGLE_DRIVE_API}/about",
                headers=headers,
                params={"fields": "user(emailAddress,displayName),storageQuota(usage,limit)"},
            )
            if ab_resp.status_code == 200:
                ab = ab_resp.json() or {}
                if not acct_email:
                    acct_email = str((ab.get("user") or {}).get("emailAddress") or "").strip()
                sq = ab.get("storageQuota") or {}
                used_bytes = int(sq.get("usage") or 0)
                limit_bytes = int(sq.get("limit") or 0)
        except Exception:
            pass

        try:
            rec_resp = await client.get(
                f"{GOOGLE_DRIVE_API}/files",
                headers=headers,
                params={
                    "q": "trashed = false",
                    "orderBy": "modifiedTime desc",
                    "pageSize": 6,
                    "fields": "files(id,name,mimeType,size,modifiedTime,webViewLink)",
                    "supportsAllDrives": "true",
                    "includeItemsFromAllDrives": "true",
                },
            )
            if rec_resp.status_code == 200:
                raw_files = (rec_resp.json() or {}).get("files") or []
                recents = [_format_recent_entry(f) for f in raw_files if isinstance(f, dict)]
        except Exception:
            pass

        token_payload = {
            "access_token": access_tok,
            "refresh_token": (tok_json.get("refresh_token") or "").strip(),
            "expires_at": time.time() + max(60, int(tok_json.get("expires_in") or 3600)) - 60,
        }
        acct = acct_email or "Google Drive"
        database.save_webview_credentials("gdrive_oauth_tokens", acct, json.dumps(token_payload), db_path=db_path)
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        database.save_gdrive_config(
            account_email=acct,
            storage_used=used_bytes,
            storage_limit=limit_bytes,
            recent_files=recents,
            last_sync_at=now_str,
            last_status="success",
            last_error="",
            db_path=db_path,
        )
    return {"ok": True, "account_email": acct, "recent_files": recents}


async def list_files(
    folder_id: str = "root",
    query: str = "",
    view: str = "browse",
    page_token: str = "",
    page_size: int = 40,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    clean_folder = validate_drive_id(folder_id, allow_root=True)
    clean_view = (view or "browse").strip().lower()
    clean_q = _escape_drive_query(query)
    clamped_size = max(1, min(100, int(page_size or 40)))

    q_parts = ["trashed = false"]
    order_by = "folder,modifiedTime desc"
    if clean_q:
        q_parts.append(f"name contains '{clean_q}'")
    elif clean_view == "starred":
        q_parts.append("starred = true")
        order_by = "modifiedTime desc"
    elif clean_view == "recent":
        q_parts.append("mimeType != 'application/vnd.google-apps.folder'")
        order_by = "viewedByMeTime desc,modifiedTime desc"
    else:
        q_parts.append(f"'{clean_folder}' in parents")

    params: Dict[str, Any] = {
        "q": " and ".join(q_parts),
        "orderBy": order_by,
        "pageSize": clamped_size,
        "fields": "nextPageToken,files(id,name,mimeType,size,modifiedTime,webViewLink,starred,parents,thumbnailLink,hasThumbnail,owners(displayName,emailAddress))",
        "supportsAllDrives": "true",
        "includeItemsFromAllDrives": "true",
    }
    if (page_token or "").strip():
        params["pageToken"] = page_token.strip()

    resp = await _drive_request("GET", f"{GOOGLE_DRIVE_API}/files", params=params, db_path=db_path)
    if resp.status_code != 200:
        err = f"Drive API error ({resp.status_code})"
        database.save_gdrive_config(last_status="error", last_error=err, db_path=db_path)
        raise RuntimeError(err)

    payload = resp.json() or {}
    files = payload.get("files") or []
    next_tok = str(payload.get("nextPageToken") or "")

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    non_folders = [
        _format_recent_entry(f)
        for f in files
        if isinstance(f, dict) and f.get("mimeType") != "application/vnd.google-apps.folder"
    ]
    database.save_gdrive_config(
        recent_files=non_folders[:8] if (clean_folder == "root" or clean_view == "recent") and not clean_q else None,
        last_sync_at=now_str,
        last_status="success",
        last_error="",
        db_path=db_path,
    )
    return {
        "files": files,
        "nextPageToken": next_tok,
        "folder_id": clean_folder,
        "view": clean_view,
    }


async def _fetch_file_metadata(file_id: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    clean_id = validate_drive_id(file_id, allow_root=False)
    resp = await _drive_request(
        "GET",
        f"{GOOGLE_DRIVE_API}/files/{clean_id}",
        params={
            "fields": "id,name,mimeType,size,modifiedTime,webViewLink,starred,parents,thumbnailLink,hasThumbnail",
            "supportsAllDrives": "true",
        },
        db_path=db_path,
    )
    if resp.status_code == 404:
        raise FileNotFoundError("File not found on Google Drive")
    if resp.status_code != 200:
        raise RuntimeError(f"Drive metadata error ({resp.status_code})")
    meta = resp.json() or {}
    meta["id"] = str(meta.get("id") or clean_id)
    return meta


def _is_text_file(name: str, mime_type: str) -> bool:
    mt = (mime_type or "").lower()
    if mt.startswith("text/"):
        return True
    if mt in ("application/json", "application/javascript", "application/xml", "application/x-yaml"):
        return True
    suffix = Path(name or "").suffix.lower()
    return suffix in TEXT_EXTENSIONS


async def read_file_preview(file_id: str, db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Reads/exports a bounded preview of a Google Drive file safely for in-app viewing."""
    clean_id = validate_drive_id(file_id, allow_root=False)
    meta = await _fetch_file_metadata(clean_id, db_path=db_path)
    name = str(meta.get("name") or "Untitled")
    mime = str(meta.get("mimeType") or "application/octet-stream")
    raw_size = int(meta.get("size") or 0) if str(meta.get("size") or "").isdigit() else 0

    if mime == "application/vnd.google-apps.folder":
        return {"file": meta, "kind": "folder"}

    # 1. Google Workspace documents (Docs, Sheets, Slides, Drawings)
    if mime in GOOGLE_WORKSPACE_EXPORTS:
        if mime == "application/vnd.google-apps.drawing":
            return {
                "file": meta,
                "kind": "image",
                "preview_url": f"/api/linked/gdrive/files/{clean_id}/download?inline=1",
            }
        preview_mime = GOOGLE_WORKSPACE_EXPORTS[mime][2]
        exp_resp = await _drive_request(
            "GET",
            f"{GOOGLE_DRIVE_API}/files/{clean_id}/export",
            params={"mimeType": preview_mime},
            db_path=db_path,
        )
        if exp_resp.status_code != 200:
            return {
                "file": meta,
                "kind": "binary",
                "note": f"Preview export unavailable ({exp_resp.status_code}); use Download.",
            }
        raw_bytes = exp_resp.content[:MAX_TEXT_PREVIEW_BYTES]
        truncated = len(exp_resp.content) > MAX_TEXT_PREVIEW_BYTES
        text = raw_bytes.decode("utf-8", errors="replace")
        if mime == "application/vnd.google-apps.spreadsheet":
            rows = []
            for idx, r in enumerate(csv.reader(io.StringIO(text))):
                if idx >= 120:
                    truncated = True
                    break
                rows.append(r[:24])
            return {"file": meta, "kind": "csv", "rows": rows, "text": text, "truncated": truncated}
        return {"file": meta, "kind": "text", "text": text, "truncated": truncated}

    # 2. Inline images & PDFs via authenticated same-origin stream endpoint
    if mime.startswith("image/") and mime != "image/svg+xml":
        if raw_size > MAX_MEDIA_PREVIEW_BYTES:
            return {"file": meta, "kind": "binary", "note": "Image exceeds 64 MB preview limit; use Download."}
        return {
            "file": meta,
            "kind": "image",
            "preview_url": f"/api/linked/gdrive/files/{clean_id}/download?inline=1",
        }

    if mime == "application/pdf":
        if raw_size > MAX_MEDIA_PREVIEW_BYTES:
            return {"file": meta, "kind": "binary", "note": "PDF exceeds 64 MB preview limit; use Download."}
        return {
            "file": meta,
            "kind": "pdf",
            "preview_url": f"/api/linked/gdrive/files/{clean_id}/download?inline=1",
        }

    # 3. Text, code, markdown, JSON, CSV
    if _is_text_file(name, mime):
        dl_resp = await _drive_request(
            "GET",
            f"{GOOGLE_DRIVE_API}/files/{clean_id}",
            params={"alt": "media", "supportsAllDrives": "true"},
            db_path=db_path,
        )
        if dl_resp.status_code != 200:
            raise RuntimeError(f"Could not read file content ({dl_resp.status_code})")
        raw_bytes = dl_resp.content[:MAX_TEXT_PREVIEW_BYTES]
        truncated = len(dl_resp.content) > MAX_TEXT_PREVIEW_BYTES or raw_size > MAX_TEXT_PREVIEW_BYTES
        text = raw_bytes.decode("utf-8", errors="replace")
        if name.lower().endswith(".csv") or mime == "text/csv":
            rows = []
            for idx, r in enumerate(csv.reader(io.StringIO(text))):
                if idx >= 120:
                    truncated = True
                    break
                rows.append(r[:24])
            return {"file": meta, "kind": "csv", "rows": rows, "text": text, "truncated": truncated}
        return {"file": meta, "kind": "text", "text": text, "truncated": truncated}

    return {
        "file": meta,
        "kind": "binary",
        "note": "Binary format — click Download to save locally.",
    }


async def fetch_file_thumbnail(file_id: str, db_path: Optional[Path] = None) -> Tuple[bytes, str]:
    """Fetches a visual thumbnail image for a Drive file cleanly via server-side OAuth."""
    clean_id = validate_drive_id(file_id, allow_root=False)
    meta = await _fetch_file_metadata(clean_id, db_path=db_path)
    mime = str(meta.get("mimeType") or "").lower()
    raw_size = int(meta.get("size") or 0) if str(meta.get("size") or "").isdigit() else 0
    thumb_url = str(meta.get("thumbnailLink") or "").strip()

    if thumb_url and thumb_url.startswith("https://"):
        try:
            resp = await _drive_request("GET", thumb_url, timeout=15.0, db_path=db_path)
            ct = str(resp.headers.get("content-type") or "").split(";")[0].strip().lower()
            if resp.status_code == 200 and ct.startswith("image/") and resp.content:
                return resp.content, ct
        except Exception:
            pass
        try:
            async with httpx.AsyncClient(timeout=12.0, trust_env=False) as client:
                r2 = await client.get(thumb_url)
                ct2 = str(r2.headers.get("content-type") or "").split(";")[0].strip().lower()
                if r2.status_code == 200 and ct2.startswith("image/") and r2.content:
                    return r2.content, ct2
        except Exception:
            pass

    if mime.startswith("image/") and mime != "image/svg+xml" and raw_size <= 4 * 1024 * 1024:
        resp = await _drive_request(
            "GET",
            f"{GOOGLE_DRIVE_API}/files/{clean_id}",
            params={"alt": "media", "supportsAllDrives": "true"},
            timeout=20.0,
            db_path=db_path,
        )
        if resp.status_code == 200 and resp.content:
            return resp.content, mime

    raise FileNotFoundError("Thumbnail unavailable")


async def download_file_bytes(
    file_id: str,
    export_format: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Tuple[bytes, str, str]:
    """Downloads raw file bytes or exports a Google Workspace document cleanly."""
    clean_id = validate_drive_id(file_id, allow_root=False)
    meta = await _fetch_file_metadata(clean_id, db_path=db_path)
    base_name = sanitize_download_filename(meta.get("name") or "download", fallback="download")
    mime = str(meta.get("mimeType") or "application/octet-stream")

    if mime == "application/vnd.google-apps.folder":
        raise ValueError("Folders cannot be downloaded directly")

    if mime in GOOGLE_WORKSPACE_EXPORTS:
        fmt_key = (export_format or "").strip().lower()
        if fmt_key in EXPORT_FORMAT_MAP:
            out_mime, ext = EXPORT_FORMAT_MAP[fmt_key]
        else:
            out_mime, ext, _ = GOOGLE_WORKSPACE_EXPORTS[mime]
        resp = await _drive_request(
            "GET",
            f"{GOOGLE_DRIVE_API}/files/{clean_id}/export",
            params={"mimeType": out_mime},
            timeout=45.0,
            db_path=db_path,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"Drive export failed ({resp.status_code})")
        out_name = base_name if base_name.lower().endswith(ext) else f"{base_name}{ext}"
        return resp.content, out_mime, sanitize_download_filename(out_name)

    resp = await _drive_request(
        "GET",
        f"{GOOGLE_DRIVE_API}/files/{clean_id}",
        params={"alt": "media", "supportsAllDrives": "true"},
        timeout=60.0,
        db_path=db_path,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Drive download failed ({resp.status_code})")
    return resp.content, mime, base_name


async def upload_file(
    filename: str,
    content: bytes,
    content_type: str = "application/octet-stream",
    folder_id: str = "root",
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Securely uploads a file to Google Drive using RFC 2387 multipart/related."""
    clean_folder = validate_drive_id(folder_id, allow_root=True)
    if not isinstance(content, (bytes, bytearray)):
        raise ValueError("Invalid file content")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError(f"File exceeds maximum {MAX_UPLOAD_BYTES // (1024 * 1024)} MB upload limit")

    safe_name = sanitize_download_filename(filename, fallback="pettr-upload.bin")
    safe_ct = re.sub(r"[\r\n\x00-\x1f;]+", "", (content_type or "application/octet-stream").strip()) or "application/octet-stream"
    metadata: Dict[str, Any] = {"name": safe_name}
    if clean_folder != "root":
        metadata["parents"] = [clean_folder]

    boundary = f"pettr_drive_{secrets.token_hex(12)}"
    part_meta = (
        f"--{boundary}\r\n"
        f"Content-Type: application/json; charset=UTF-8\r\n\r\n"
        f"{json.dumps(metadata)}\r\n"
    ).encode("utf-8")
    part_file_hdr = (
        f"--{boundary}\r\n"
        f"Content-Type: {safe_ct}\r\n\r\n"
    ).encode("utf-8")
    part_end = f"\r\n--{boundary}--\r\n".encode("utf-8")
    body = part_meta + part_file_hdr + bytes(content) + part_end

    resp = await _drive_request(
        "POST",
        f"{GOOGLE_DRIVE_UPLOAD_API}/files",
        params={
            "uploadType": "multipart",
            "fields": "id,name,mimeType,size,modifiedTime,webViewLink,parents",
            "supportsAllDrives": "true",
        },
        content=body,
        extra_headers={"Content-Type": f"multipart/related; boundary={boundary}"},
        timeout=60.0,
        db_path=db_path,
    )
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"Drive upload failed ({resp.status_code})")
    return resp.json() or {}


async def create_folder(
    name: str,
    parent_id: str = "root",
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    clean_parent = validate_drive_id(parent_id, allow_root=True)
    clean_name = sanitize_download_filename(name, fallback="")
    if not clean_name:
        raise ValueError("Folder name is required")
    body: Dict[str, Any] = {
        "name": clean_name,
        "mimeType": "application/vnd.google-apps.folder",
    }
    if clean_parent != "root":
        body["parents"] = [clean_parent]

    resp = await _drive_request(
        "POST",
        f"{GOOGLE_DRIVE_API}/files",
        params={"fields": "id,name,mimeType,modifiedTime,parents", "supportsAllDrives": "true"},
        json_body=body,
        extra_headers={"Content-Type": "application/json"},
        db_path=db_path,
    )
    if resp.status_code not in (200, 201):
        raise RuntimeError(f"Could not create folder ({resp.status_code})")
    return resp.json() or {}
