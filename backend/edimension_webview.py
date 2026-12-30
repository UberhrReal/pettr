"""
PETTR Embedded eDimension Webview Engine (Pure Chrome DevTools Protocol)

Runs an isolated persistent Chromium/Edge instance on the PETTR host (Linux Docker
or Windows desktop), streams interactive JPEG screencast frames over `/ws/webview/edimension`,
forwards pointer & keyboard input, injects live PETTR world/diurnal CSS strictly onto
`edimension.sutd.edu.sg`, performs 1-click encrypted Microsoft SSO autofill (stopping cleanly
at 2FA), and auto-sleeps after 10 minutes of inactivity (0 MB idle RAM).
"""

import asyncio
import base64
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urlparse

import httpx
import websockets

from backend import database

BASE_DIR = Path(__file__).resolve().parent.parent

IDLE_SLEEP_SECONDS = 600  # 10 minutes of zero WS clients / activity -> sleep (0 MB RAM)

NAV_PRESETS: Dict[str, str] = {
    "home": "https://edimension.sutd.edu.sg/ultra/stream",
    "stream": "https://edimension.sutd.edu.sg/ultra/stream",
    "courses": "https://edimension.sutd.edu.sg/ultra/course",
    "announcements": "https://edimension.sutd.edu.sg/ultra/institution-page",
    "calendar": "https://edimension.sutd.edu.sg/ultra/calendar",
    "login": "https://edimension.sutd.edu.sg/",
    "outlook": "https://outlook.office.com/mail/",
    "outlook_calendar": "https://outlook.office.com/calendar/",
    "outlook_sent": "https://outlook.office.com/mail/sentitems",
}

ALLOWED_HOST_SUFFIXES = (
    "edimension.sutd.edu.sg",
    ".sutd.edu.sg",
    "sutd.edu.sg",
    "login.microsoftonline.com",
    "login.live.com",
    ".microsoftonline.com",
    ".msauth.net",
    ".msftauth.net",
    ".microsoft.com",
    "outlook.office.com",
    "outlook.office365.com",
    "outlook.live.com",
    ".office.com",
    ".office365.com",
)

_SAFE_CSS_RE = re.compile(r"^[#(),.%+\-\s\da-zA-Z/]+$")


def find_browser_binary() -> Optional[str]:
    """Locates Chromium, Chrome, or Edge executable on Linux Docker or Windows."""
    env_bin = (os.environ.get("PETTR_WEBVIEW_BROWSER") or "").strip()
    if env_bin and Path(env_bin).exists():
        return env_bin

    candidates = [
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if Path(path).exists():
            return path

    for name in ("chromium", "chromium-browser", "google-chrome", "msedge", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def get_webview_profile_dir(provider: str = "edimension") -> Path:
    data_dir = Path(os.environ.get("PETTR_DATA_DIR", BASE_DIR / "data"))
    prof_dir = data_dir / "webview_profiles" / provider
    prof_dir.mkdir(parents=True, exist_ok=True)
    return prof_dir


def is_allowed_webview_url(url: str) -> bool:
    """Restricts webview navigation strictly to SUTD eDimension & Microsoft SSO domains."""
    raw = (url or "").strip()
    if not raw or len(raw) > 2048:
        return False
    try:
        parsed = urlparse(raw)
    except Exception:
        return False
    if parsed.scheme not in ("https", "http"):
        return False
    host = (parsed.hostname or "").lower().strip(".")
    if not host:
        return False
    for suffix in ALLOWED_HOST_SUFFIXES:
        clean = suffix.lstrip(".")
        if host == clean or host.endswith("." + clean):
            return True
    return False


def _sanitize_css_value(raw: Any, fallback: str) -> str:
    s = str(raw or "").strip()
    if not s or len(s) > 64:
        return fallback
    if any(bad in s.lower() for bad in (";", "{", "}", "<", ">", "url(", "expression(", "@import")):
        return fallback
    if not _SAFE_CSS_RE.match(s):
        return fallback
    return s


def build_edimension_theme_css(tokens: Optional[Dict[str, Any]] = None) -> str:
    """Generates smart hue-preserving dark mode & PETTR accent polish strictly for eDimension."""
    t = tokens or {}
    is_dark = bool(t.get("isDark", True))
    clean_chrome = bool(t.get("cleanChrome", False))

    bg = _sanitize_css_value(t.get("bg"), "#0b1220" if is_dark else "#f8fafc")
    surface = _sanitize_css_value(t.get("surface"), "rgba(18, 28, 46, 0.94)" if is_dark else "rgba(255, 255, 255, 0.96)")
    border = _sanitize_css_value(t.get("border"), "rgba(148, 163, 184, 0.34)" if is_dark else "rgba(15, 23, 42, 0.16)")
    accent = _sanitize_css_value(t.get("accent"), "#38bdf8" if is_dark else "#0284c7")
    text = _sanitize_css_value(t.get("text"), "#e2e8f0" if is_dark else "#0f172a")
    scheme = "dark" if is_dark else "light"

    clean_css = ""
    if clean_chrome:
        clean_css = """
        .bb-institution-banner,
        [data-analytics-id="institution-banner"],
        footer.global-footer,
        #copyright,
        .marketing-banner {
            display: none !important;
        }
        """

    dark_filter_css = ""
    if is_dark:
        dark_filter_css = """
    html {
        filter: invert(0.91) hue-rotate(180deg) brightness(0.97) contrast(0.96) !important;
        background-color: #ffffff !important;
    }
    img, video, picture, canvas, iframe, svg image {
        filter: invert(1) hue-rotate(180deg) !important;
    }
        """

    return f"""
    :root {{
        color-scheme: {scheme} !important;
        --pettr-edim-bg: {bg};
        --pettr-edim-surface: {surface};
        --pettr-edim-border: {border};
        --pettr-edim-text: {text};
        --pettr-edim-accent: {accent};
    }}
    {dark_filter_css}
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    ::-webkit-scrollbar-thumb {{
        background: {border};
        border-radius: 999px;
    }}
    {clean_css}
    """.strip()


def build_theme_injection_js(tokens: Optional[Dict[str, Any]] = None, enabled: bool = True) -> str:
    """Builds JS to inject/remove PETTR CSS strictly on edimension.sutd.edu.sg (NEVER Microsoft SSO)."""
    css_payload = build_edimension_theme_css(tokens) if enabled else ""
    cfg_json = json.dumps({"enabled": bool(enabled), "css": css_payload})
    return f"""
    (function() {{
        try {{
            var host = (window.location && window.location.hostname || '').toLowerCase();
            if (!/(^|\\.)edimension\\.sutd\\.edu\\.sg$/i.test(host)) {{
                var rogue = document.getElementById('pettr-edim-theme');
                if (rogue) rogue.remove();
                return 'skipped_non_edimension_host';
            }}
            var cfg = {cfg_json};
            var existing = document.getElementById('pettr-edim-theme');
            if (!cfg.enabled) {{
                if (existing) existing.remove();
                return 'removed';
            }}
            if (!existing) {{
                existing = document.createElement('style');
                existing.id = 'pettr-edim-theme';
                (document.head || document.documentElement).appendChild(existing);
            }}
            if (existing.textContent !== cfg.css) {{
                existing.textContent = cfg.css;
            }}
            return 'applied';
        }} catch (err) {{
            return 'error:' + String(err);
        }}
    }})();
    """.strip()


def build_link_guard_js() -> str:
    """Prevents target=_blank popups, window.open(), and external redirects from crashing headless Chromium."""
    allowed_json = json.dumps([s.lstrip(".").lower() for s in ALLOWED_HOST_SUFFIXES])
    return f"""
    (function() {{
        try {{
            if (window.__pettrLinkGuardInstalled) return 'already';
            window.__pettrLinkGuardInstalled = true;
            var ALLOWED = {allowed_json};
            function isAllowed(rawUrl) {{
                try {{
                    var u = new URL(rawUrl, location.href);
                    if (u.protocol !== 'http:' && u.protocol !== 'https:') return false;
                    var h = (u.hostname || '').toLowerCase();
                    if (/safelinks\\.protection\\.outlook\\.com$/i.test(h)) return false;
                    for (var i = 0; i < ALLOWED.length; i++) {{
                        var suf = ALLOWED[i];
                        if (h === suf || h.endsWith('.' + suf)) return true;
                    }}
                    return false;
                }} catch (_) {{ return false; }}
            }}
            function emitExternal(rawUrl) {{
                try {{
                    var u = new URL(rawUrl, location.href);
                    if (u.protocol === 'http:' || u.protocol === 'https:') {{
                        console.log('__PETTR_EXTERNAL_LINK__:' + u.href);
                    }}
                }} catch (_) {{}}
            }}
            var origOpen = window.open;
            window.open = function(url, target, features) {{
                if (!url) return null;
                var href = String(url);
                try {{ href = new URL(href, location.href).href; }} catch (_) {{}}
                if (isAllowed(href)) {{
                    location.assign(href);
                }} else {{
                    emitExternal(href);
                }}
                return null;
            }};
            document.addEventListener('click', function(ev) {{
                var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
                if (!a) return;
                var rawHref = a.getAttribute('href') || '';
                if (!rawHref || rawHref.charAt(0) === '#' || /^javascript:/i.test(rawHref) || /^mailto:/i.test(rawHref)) return;
                var resolved = a.href || rawHref;
                var tgt = (a.getAttribute('target') || '').toLowerCase();
                var isBlank = (tgt === '_blank' || tgt === '_new');
                if (!isAllowed(resolved)) {{
                    ev.preventDefault();
                    ev.stopPropagation();
                    emitExternal(resolved);
                }} else if (isBlank) {{
                    ev.preventDefault();
                    ev.stopPropagation();
                    location.assign(resolved);
                }}
            }}, true);
            return 'installed';
        }} catch (err) {{
            return 'error:' + String(err);
        }}
    }})();
    """.strip()


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class EdimensionWebviewManager:
    """Manages an interactive persistent Chromium instance over CDP for SUTD eDimension."""

    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        self._proc: Optional[subprocess.Popen] = None
        self._debug_port: Optional[int] = None
        self._ws = None
        self._reader_task: Optional[asyncio.Task] = None
        self._idle_task: Optional[asyncio.Task] = None
        self._cmd_id = 0
        self._pending: Dict[int, asyncio.Future] = {}
        self._clients: Set[Any] = set()
        self._frame_sending: Set[Any] = set()
        self._frame_latest: Dict[Any, bytes] = {}

        self.viewport_w = 1180
        self.viewport_h = 740
        self.current_url = NAV_PRESETS["courses"]
        self.current_title = "SUTD eDimension"
        self.theme_match = True
        self.clean_chrome = False
        self.theme_tokens: Dict[str, Any] = {}
        self._theme_script_id: Optional[str] = None
        self._link_guard_script_id: Optional[str] = None
        self._main_target_id: Optional[str] = None
        self.last_activity_at = time.monotonic()
        self._last_error = ""
        self._is_sleeping = False
        self._last_frame_packet: Optional[bytes] = None

    def is_running(self) -> bool:
        return bool(
            self._proc is not None
            and self._proc.poll() is None
            and self._ws is not None
        )

    def mark_activity(self) -> None:
        self.last_activity_at = time.monotonic()
        self._is_sleeping = False

    def get_status(self, db_path: Optional[Path] = None) -> Dict[str, Any]:
        binary = find_browser_binary()
        running = self.is_running()
        idle_elapsed = max(0.0, time.monotonic() - self.last_activity_at)
        remaining = max(0, int(IDLE_SLEEP_SECONDS - idle_elapsed)) if running else 0
        creds = database.get_webview_credentials_status("edimension", db_path=db_path)
        return {
            "available": bool(binary),
            "browser_path": binary or "",
            "running": running,
            "sleeping": self._is_sleeping or not running,
            "url": self.current_url,
            "title": self.current_title,
            "theme_match": self.theme_match,
            "clean_chrome": self.clean_chrome,
            "idle_seconds_remaining": remaining,
            "active_clients": len(self._clients),
            "last_error": self._last_error,
            "credentials": creds,
        }

    async def register_client(self, ws_client: Any) -> None:
        self._clients.add(ws_client)
        self.mark_activity()
        await self._send_client_state(ws_client)
        if self.is_running():
            if self._last_frame_packet:
                self._frame_latest[ws_client] = self._last_frame_packet
                if ws_client not in self._frame_sending:
                    self._frame_sending.add(ws_client)
                    asyncio.create_task(self._pump_client_frames(ws_client))
            else:
                asyncio.create_task(self.push_snapshot_frame())

    async def unregister_client(self, ws_client: Any) -> None:
        self._clients.discard(ws_client)
        self._frame_sending.discard(ws_client)
        self._frame_latest.pop(ws_client, None)

    async def _send_client_state(self, ws_client: Any) -> None:
        try:
            await ws_client.send_json({
                "type": "state",
                "status": self.get_status(),
            })
        except Exception:
            await self.unregister_client(ws_client)

    async def _broadcast_json(self, payload: Dict[str, Any]) -> None:
        if not self._clients:
            return
        dead: List[Any] = []
        for client in list(self._clients):
            try:
                await client.send_json(payload)
            except Exception:
                dead.append(client)
        for c in dead:
            await self.unregister_client(c)

    async def _pump_client_frames(self, client: Any) -> None:
        try:
            while client in self._clients:
                packet = self._frame_latest.pop(client, None)
                if not packet:
                    break
                await client.send_bytes(packet)
        except Exception:
            await self.unregister_client(client)
        finally:
            self._frame_sending.discard(client)
            if client in self._frame_latest and client in self._clients and client not in self._frame_sending:
                self._frame_sending.add(client)
                asyncio.create_task(self._pump_client_frames(client))

    def _broadcast_frame_bytes(self, packet: bytes) -> None:
        self._last_frame_packet = packet
        if not self._clients:
            return
        for client in list(self._clients):
            self._frame_latest[client] = packet
            if client not in self._frame_sending:
                self._frame_sending.add(client)
                asyncio.create_task(self._pump_client_frames(client))

    async def push_snapshot_frame(self) -> bool:
        """Captures an immediate JPEG snapshot over CDP so slow/static pages never leave a blank canvas."""
        if not self.is_running():
            return False
        try:
            res = await self._cdp("Page.captureScreenshot", {"format": "jpeg", "quality": 68}, timeout=6.0)
            b64 = (res.get("result") or {}).get("data") or ""
            if not b64:
                return False
            jpeg_bytes = base64.b64decode(b64)
            w = max(1, min(65535, int(self.viewport_w)))
            h = max(1, min(65535, int(self.viewport_h)))
            packet = struct.pack(">HH", w, h) + jpeg_bytes
            self._broadcast_frame_bytes(packet)
            return True
        except Exception:
            return False

    async def _cdp(self, method: str, params: Optional[Dict[str, Any]] = None, timeout: float = 10.0) -> Dict[str, Any]:
        if not self._ws:
            raise RuntimeError("Webview CDP socket is not connected")
        self._cmd_id += 1
        cid = self._cmd_id
        loop = asyncio.get_running_loop()
        fut = loop.create_future()
        self._pending[cid] = fut
        msg = {"id": cid, "method": method, "params": params or {}}
        try:
            await self._ws.send(json.dumps(msg))
            return await asyncio.wait_for(fut, timeout=timeout)
        finally:
            self._pending.pop(cid, None)

    async def _cdp_fire(self, method: str, params: Optional[Dict[str, Any]] = None) -> None:
        if not self._ws:
            return
        self._cmd_id += 1
        msg = {"id": self._cmd_id, "method": method, "params": params or {}}
        try:
            await self._ws.send(json.dumps(msg))
        except Exception:
            pass

    async def _sync_link_guard(self) -> None:
        if not self.is_running():
            return
        js = build_link_guard_js()
        try:
            if not self._link_guard_script_id:
                res = await self._cdp("Page.addScriptToEvaluateOnNewDocument", {"source": js}, timeout=4.0)
                self._link_guard_script_id = (res.get("result") or {}).get("identifier")
            await self._cdp("Runtime.evaluate", {"expression": js, "returnByValue": True}, timeout=4.0)
        except Exception:
            pass

    async def _handle_external_or_popup(self, raw_url: str, reason: str = "external") -> None:
        clean_url = (raw_url or "").strip()
        if not clean_url or clean_url == "about:blank":
            return
        try:
            parsed = urlparse(clean_url)
        except Exception:
            return
        if parsed.scheme not in ("http", "https"):
            return
        if reason != "download" and is_allowed_webview_url(clean_url) and "safelinks.protection.outlook.com" not in (parsed.hostname or "").lower():
            try:
                await self._cdp("Page.navigate", {"url": clean_url}, timeout=10.0)
            except Exception:
                pass
            return
        await self._broadcast_json({
            "type": "external_link",
            "url": clean_url,
            "reason": reason,
        })

    async def _on_page_loaded(self) -> None:
        if not self.is_running():
            return
        try:
            info = await self._cdp("Runtime.evaluate", {
                "expression": "({url: location.href, title: document.title})",
                "returnByValue": True,
            }, timeout=3.0)
            val = ((info.get("result") or {}).get("result") or {}).get("value") or {}
            if isinstance(val, dict):
                if val.get("url") and val["url"] != "about:blank":
                    self.current_url = val["url"]
                if val.get("title"):
                    self.current_title = str(val["title"])[:140]
        except Exception:
            pass
        await self._sync_link_guard()
        await self._sync_theme_on_document()
        await self._broadcast_json({"type": "state", "status": self.get_status()})
        await self.push_snapshot_frame()

    async def _start_screencast(self) -> None:
        if not self._ws:
            return
        try:
            await self._cdp("Page.stopScreencast")
        except Exception:
            pass
        await self._cdp("Page.startScreencast", {
            "format": "jpeg",
            "quality": 68,
            "maxWidth": min(1280, int(self.viewport_w)),
            "maxHeight": min(820, int(self.viewport_h)),
            "everyNthFrame": 1,
        })

    async def _sync_theme_on_document(self) -> None:
        if not self.is_running():
            return
        tokens = dict(self.theme_tokens or {})
        tokens["cleanChrome"] = self.clean_chrome
        js = build_theme_injection_js(tokens, enabled=self.theme_match)
        try:
            if self._theme_script_id:
                try:
                    await self._cdp("Page.removeScriptToEvaluateOnNewDocument", {"identifier": self._theme_script_id})
                except Exception:
                    pass
                self._theme_script_id = None
            if self.theme_match:
                res = await self._cdp("Page.addScriptToEvaluateOnNewDocument", {"source": js})
                self._theme_script_id = (res.get("result") or {}).get("identifier")
            await self._cdp("Runtime.evaluate", {"expression": js, "returnByValue": True})
        except Exception:
            pass

    async def apply_theme(
        self,
        theme_match: Optional[bool] = None,
        clean_chrome: Optional[bool] = None,
        tokens: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if theme_match is not None:
            self.theme_match = bool(theme_match)
        if clean_chrome is not None:
            self.clean_chrome = bool(clean_chrome)
        if isinstance(tokens, dict) and tokens:
            self.theme_tokens = tokens
        self.mark_activity()
        if self.is_running():
            await self._sync_theme_on_document()
        st = self.get_status()
        await self._broadcast_json({"type": "state", "status": st})
        return st

    async def _cdp_reader_loop(self) -> None:
        ws = self._ws
        if not ws:
            return
        try:
            async for raw in ws:
                try:
                    data = json.loads(raw)
                except Exception:
                    continue

                if "id" in data:
                    fut = self._pending.get(data["id"])
                    if fut and not fut.done():
                        if "error" in data:
                            fut.set_exception(RuntimeError(data["error"].get("message", "CDP error")))
                        else:
                            fut.set_result(data)
                    continue

                method = data.get("method")
                params = data.get("params") or {}

                if method == "Page.screencastFrame":
                    session_id = params.get("sessionId")
                    b64 = params.get("data") or ""
                    meta = params.get("metadata") or {}
                    await self._cdp_fire("Page.screencastFrameAck", {"sessionId": session_id})
                    if b64 and self._clients:
                        try:
                            jpeg_bytes = base64.b64decode(b64)
                            w = max(1, min(65535, int(meta.get("deviceWidth") or self.viewport_w)))
                            h = max(1, min(65535, int(meta.get("deviceHeight") or self.viewport_h)))
                            packet = struct.pack(">HH", w, h) + jpeg_bytes
                            self._broadcast_frame_bytes(packet)
                        except Exception:
                            pass
                elif method == "Page.frameNavigated":
                    frame = params.get("frame") or {}
                    if not frame.get("parentId"):
                        new_url = frame.get("url") or ""
                        if new_url and new_url != "about:blank":
                            self.current_url = new_url
                            asyncio.create_task(self._broadcast_json({"type": "state", "status": self.get_status()}))
                elif method in ("Page.domContentEventFired", "Page.loadEventFired"):
                    asyncio.create_task(self._on_page_loaded())
                elif method == "Page.windowOpen":
                    open_url = str(params.get("url") or "").strip()
                    if open_url:
                        asyncio.create_task(self._handle_external_or_popup(open_url, reason="popup"))
                elif method == "Page.downloadWillBegin":
                    dl_url = str(params.get("url") or "").strip()
                    dl_guid = params.get("guid")
                    if dl_guid:
                        asyncio.create_task(self._cdp_fire("Browser.cancelDownload", {"guid": dl_guid}))
                    if dl_url:
                        asyncio.create_task(self._handle_external_or_popup(dl_url, reason="download"))
                elif method == "Target.targetCreated":
                    t_info = params.get("targetInfo") or {}
                    t_id = t_info.get("targetId")
                    if t_info.get("type") == "page" and t_info.get("openerId") and t_id and t_id != self._main_target_id:
                        t_url = str(t_info.get("url") or "").strip()
                        asyncio.create_task(self._cdp_fire("Target.closeTarget", {"targetId": t_id}))
                        if t_url and t_url != "about:blank":
                            asyncio.create_task(self._handle_external_or_popup(t_url, reason="popup"))
                elif method == "Runtime.consoleAPICalled":
                    args = params.get("args") or []
                    if args:
                        val = str(args[0].get("value") or "")
                        if val.startswith("__PETTR_EXTERNAL_LINK__:"):
                            ext_url = val.split("__PETTR_EXTERNAL_LINK__:", 1)[1].strip()
                            if ext_url:
                                asyncio.create_task(self._handle_external_or_popup(ext_url, reason="external"))
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            self._last_error = str(exc)
        finally:
            for fut in self._pending.values():
                if not fut.done():
                    fut.cancel()
            self._pending.clear()

    async def _idle_watchdog_loop(self) -> None:
        try:
            while True:
                await asyncio.sleep(20)
                if not self.is_running():
                    break
                if not self._clients and (time.monotonic() - self.last_activity_at) >= IDLE_SLEEP_SECONDS:
                    await self.sleep()
                    break
        except asyncio.CancelledError:
            return

    async def start(
        self,
        viewport_w: Optional[int] = None,
        viewport_h: Optional[int] = None,
        start_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        async with self._lock:
            if viewport_w:
                self.viewport_w = max(360, min(1920, int(viewport_w)))
            if viewport_h:
                self.viewport_h = max(320, min(1200, int(viewport_h)))

            if self.is_running():
                self.mark_activity()
                if start_url and is_allowed_webview_url(start_url) and start_url != self.current_url:
                    self.current_url = start_url
                    try:
                        await self._cdp("Page.navigate", {"url": start_url}, timeout=20.0)
                    except Exception:
                        pass
                asyncio.create_task(self.push_snapshot_frame())
                return {"ok": True, "already_running": True, "status": self.get_status()}

            binary = find_browser_binary()
            if not binary:
                self._last_error = "No Chromium/Chrome/Edge binary found on PETTR host"
                return {"ok": False, "error": self._last_error, "status": self.get_status()}

            await self._cleanup_locked()
            self._last_error = ""
            self._is_sleeping = False

            port = _pick_free_port()
            profile_dir = get_webview_profile_dir("edimension")

            # Clean stale Chromium singleton locks left behind by unclean shutdown/power loss
            for lock_name in ("SingletonLock", "SingletonCookie", "SingletonSocket", "lockfile"):
                lp = profile_dir / lock_name
                if lp.exists() or lp.is_symlink():
                    try:
                        lp.unlink()
                    except Exception:
                        pass

            cmd = [
                binary,
                "--headless=new",
                f"--remote-debugging-port={port}",
                f"--user-data-dir={profile_dir}",
                f"--window-size={self.viewport_w},{self.viewport_h}",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-background-networking",
                "--disable-renderer-backgrounding",
                "--mute-audio",
                "about:blank",
            ]
            is_docker = os.environ.get("PETTR_IN_DOCKER") == "1"
            is_root = hasattr(os, "geteuid") and os.geteuid() == 0
            if is_docker or is_root:
                cmd.append("--no-sandbox")

            log_path = profile_dir / "webview_browser.log"
            log_file = None
            try:
                log_file = open(log_path, "w", encoding="utf-8", errors="replace")
                self._proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=log_file,
                )
                self._debug_port = port
            except Exception as exc:
                self._last_error = f"Failed to launch Chromium: {exc}"
                return {"ok": False, "error": self._last_error, "status": self.get_status()}
            finally:
                if log_file is not None:
                    try:
                        log_file.close()
                    except Exception:
                        pass

            ws_url = None
            async with httpx.AsyncClient(timeout=1.5, trust_env=False) as client:
                for _ in range(80):
                    if self._proc.poll() is not None:
                        break
                    try:
                        resp = await client.get(f"http://127.0.0.1:{port}/json/list")
                        if resp.status_code == 200:
                            targets = resp.json()
                            page = next((t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")), None)
                            if page:
                                ws_url = page["webSocketDebuggerUrl"]
                                self._main_target_id = page.get("id")
                                break
                    except Exception:
                        pass
                    await asyncio.sleep(0.15)

            if not ws_url:
                err_tail = ""
                try:
                    err_txt = log_path.read_text(encoding="utf-8", errors="replace").strip()
                    if err_txt:
                        err_tail = " | " + err_txt.splitlines()[-1][:180]
                except Exception:
                    pass
                rc = self._proc.poll() if self._proc else None
                self._last_error = f"Timed out connecting to Chromium CDP (rc={rc}){err_tail}"
                await self._cleanup_locked()
                return {"ok": False, "error": self._last_error, "status": self.get_status()}

            try:
                self._ws = await websockets.connect(ws_url, max_size=16 * 1024 * 1024)
            except Exception as exc:
                self._last_error = f"WebSocket connect failed: {exc}"
                await self._cleanup_locked()
                return {"ok": False, "error": self._last_error, "status": self.get_status()}

            self._reader_task = asyncio.create_task(self._cdp_reader_loop())
            self._idle_task = asyncio.create_task(self._idle_watchdog_loop())

            try:
                await self._cdp("Page.enable")
                await self._cdp("Runtime.enable")
                try:
                    await self._cdp("Target.setDiscoverTargets", {"discover": True}, timeout=4.0)
                except Exception:
                    pass
                await self._cdp("Emulation.setDeviceMetricsOverride", {
                    "width": self.viewport_w,
                    "height": self.viewport_h,
                    "deviceScaleFactor": 1,
                    "mobile": self.viewport_w < 680,
                })
                await self._sync_link_guard()
                await self._sync_theme_on_document()
                await self._start_screencast()

                target_url = start_url if (start_url and is_allowed_webview_url(start_url)) else self.current_url
                if not is_allowed_webview_url(target_url):
                    target_url = NAV_PRESETS["courses"]
                self.current_url = target_url
                await self._cdp("Page.navigate", {"url": target_url}, timeout=25.0)
            except Exception as exc:
                self._last_error = f"CDP initialization failed: {exc}"
                await self._cleanup_locked()
                return {"ok": False, "error": self._last_error, "status": self.get_status()}

            self.mark_activity()
            st = self.get_status()
            await self._broadcast_json({"type": "state", "status": st})
            asyncio.create_task(self.push_snapshot_frame())
            return {"ok": True, "status": st}

    async def _cleanup_locked(self) -> None:
        if self._idle_task:
            self._idle_task.cancel()
            try:
                await self._idle_task
            except (asyncio.CancelledError, Exception):
                pass
            self._idle_task = None
        if self._reader_task:
            self._reader_task.cancel()
            try:
                await self._reader_task
            except (asyncio.CancelledError, Exception):
                pass
            self._reader_task = None
        if self._ws:
            try:
                await self._ws.close()
            except Exception:
                pass
            self._ws = None
        if self._proc:
            try:
                if self._proc.poll() is None:
                    self._proc.terminate()
                    try:
                        self._proc.wait(timeout=3.0)
                    except Exception:
                        self._proc.kill()
            except Exception:
                pass
            self._proc = None
        self._debug_port = None
        self._theme_script_id = None
        self._link_guard_script_id = None
        self._main_target_id = None
        self._last_frame_packet = None

    async def sleep(self) -> Dict[str, Any]:
        """Stops Chromium cleanly to release RAM while preserving persistent 2FA cookies."""
        async with self._lock:
            self._is_sleeping = True
            await self._cleanup_locked()
        st = self.get_status()
        await self._broadcast_json({"type": "state", "status": st})
        return {"ok": True, "sleeping": True, "status": st}

    async def stop(self) -> None:
        async with self._lock:
            await self._cleanup_locked()

    async def navigate(self, target: str) -> Dict[str, Any]:
        clean = (target or "").strip()
        resolved = NAV_PRESETS.get(clean.lower(), clean)
        if not is_allowed_webview_url(resolved):
            return {"ok": False, "error": "URL host is outside the SUTD eDimension & Microsoft SSO allowlist"}
        if not self.is_running():
            return await self.start(start_url=resolved)
        self.mark_activity()
        self.current_url = resolved
        await self._cdp("Page.navigate", {"url": resolved})
        st = self.get_status()
        await self._broadcast_json({"type": "state", "status": st})
        return {"ok": True, "status": st}

    async def go_back(self) -> Dict[str, Any]:
        if not self.is_running():
            return {"ok": False, "error": "Webview is sleeping"}
        self.mark_activity()
        hist = await self._cdp("Page.getNavigationHistory")
        res = hist.get("result") or {}
        idx = int(res.get("currentIndex", 0))
        entries = res.get("entries") or []
        if idx > 0 and idx - 1 < len(entries):
            await self._cdp("Page.navigateToHistoryEntry", {"entryId": entries[idx - 1]["id"]})
        return {"ok": True, "status": self.get_status()}

    async def go_forward(self) -> Dict[str, Any]:
        if not self.is_running():
            return {"ok": False, "error": "Webview is sleeping"}
        self.mark_activity()
        hist = await self._cdp("Page.getNavigationHistory")
        res = hist.get("result") or {}
        idx = int(res.get("currentIndex", 0))
        entries = res.get("entries") or []
        if idx + 1 < len(entries):
            await self._cdp("Page.navigateToHistoryEntry", {"entryId": entries[idx + 1]["id"]})
        return {"ok": True, "status": self.get_status()}

    async def reload(self) -> Dict[str, Any]:
        if not self.is_running():
            return await self.start()
        self.mark_activity()
        await self._cdp("Page.reload", {"ignoreCache": False})
        return {"ok": True, "status": self.get_status()}

    async def resize(self, width: int, height: int) -> None:
        w = max(360, min(1920, int(width)))
        h = max(320, min(1200, int(height)))
        if w == self.viewport_w and h == self.viewport_h:
            return
        self.viewport_w = w
        self.viewport_h = h
        if not self.is_running():
            return
        try:
            await self._cdp("Emulation.setDeviceMetricsOverride", {
                "width": w,
                "height": h,
                "deviceScaleFactor": 1,
                "mobile": w < 680,
            })
            await self._start_screencast()
        except Exception:
            pass

    async def trigger_autofill(self, db_path: Optional[Path] = None) -> Dict[str, Any]:
        """Fills saved SUTD Network ID & password into SUTD portal / Microsoft SSO forms, stopping at 2FA."""
        is_outlook_url = "outlook" in (self.current_url or "").lower()
        creds = None
        if is_outlook_url:
            creds = database.get_decrypted_webview_credentials("outlook", db_path=db_path) or database.get_decrypted_webview_credentials("edimension", db_path=db_path)
        else:
            creds = database.get_decrypted_webview_credentials("edimension", db_path=db_path) or database.get_decrypted_webview_credentials("outlook", db_path=db_path)
        if not creds:
            return {"ok": False, "stage": "no_credentials", "error": "No saved SUTD Network ID in Login Vault"}

        if not self.is_running():
            started = await self.start()
            if not started.get("ok"):
                return started
            await asyncio.sleep(1.0)

        self.mark_activity()
        username = creds["username"]
        password = creds["password"]

        # Auto-dismiss Blackboard privacy notice if covering the sign-in screen
        try:
            dismiss_res = await self._cdp("Runtime.evaluate", {
                "expression": "(function(){ var b = document.getElementById('agree_button'); if (b && b.offsetParent !== null) { b.click(); return 'dismissed'; } return 'none'; })()",
                "returnByValue": True,
            }, timeout=3.0)
            if ((dismiss_res.get("result") or {}).get("result") or {}).get("value") == "dismissed":
                await asyncio.sleep(0.35)
        except Exception:
            pass

        # Step 1: Single-page Network ID + Password fast path OR 2-step SSO username/ID submit
        step1_js = f"""
        (function() {{
            var u = {json.dumps(username)};
            var p = {json.dumps(password)};
            function setVal(el, val) {{
                var proto = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value');
                if (proto && proto.set) proto.set.call(el, val);
                else el.value = val;
                el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            }}
            function isVis(el) {{
                return !!(el && el.offsetParent !== null && !el.disabled);
            }}
            var userEl = [
                'input#userNameInput',
                'input[name="UserName"]',
                'input#user_id',
                'input[name="user_id"]',
                'input[name="username"]',
                'input[name="j_username"]',
                'input[type="email"]',
                'input[name="loginfmt"]',
                'form input[type="text"]:not([type="hidden"])'
            ].map(function(sel) {{ return document.querySelector(sel); }}).find(isVis);

            var passEl = [
                'input#passwordInput',
                'input[name="Password"]',
                'input#password',
                'input[name="passwd"]',
                'input[name="j_password"]',
                'input[type="password"]'
            ].map(function(sel) {{ return document.querySelector(sel); }}).find(isVis);

            var submitBtn = [
                '#submitButton',
                '#idSIButton9',
                '#entry-login',
                'button[type="submit"]',
                'input[type="submit"]'
            ].map(function(sel) {{ return document.querySelector(sel); }}).find(isVis);

            if (userEl && passEl) {{
                setVal(userEl, u);
                setVal(passEl, p);
                if (submitBtn) setTimeout(function() {{ submitBtn.click(); }}, 80);
                return 'submitted_credentials_awaiting_2fa';
            }}

            if (passEl) {{
                setVal(passEl, p);
                if (submitBtn) setTimeout(function() {{ submitBtn.click(); }}, 80);
                return 'submitted_password_awaiting_2fa';
            }}

            if (userEl) {{
                setVal(userEl, u);
                if (submitBtn) setTimeout(function() {{ submitBtn.click(); }}, 80);
                return 'submitted_id';
            }}

            var ssoLinks = Array.from(document.querySelectorAll('a, button')).filter(function(el) {{
                var txt = (el.textContent || '').toLowerCase();
                var href = (el.getAttribute('href') || '').toLowerCase();
                return txt.includes('microsoft') || txt.includes('sutd') || txt.includes('sso') || href.includes('saml') || href.includes('oidc') || href.includes('microsoftonline');
            }});
            if (ssoLinks.length > 0) {{
                ssoLinks[0].click();
                return 'clicked_sso';
            }}
            return 'checking';
        }})();
        """
        r1 = await self._cdp("Runtime.evaluate", {"expression": step1_js, "returnByValue": True})
        stage1 = ((r1.get("result") or {}).get("result") or {}).get("value") or "checking"
        if stage1 in ("submitted_credentials_awaiting_2fa", "submitted_password_awaiting_2fa"):
            return {"ok": True, "stage": stage1, "status": self.get_status()}

        # Step 2: Poll briefly (up to 4s) for redirected password/single-page form, fill & submit, then STOP before 2FA
        step2_js = f"""
        (function() {{
            var u = {json.dumps(username)};
            var p = {json.dumps(password)};
            function setVal(el, val) {{
                var proto = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value');
                if (proto && proto.set) proto.set.call(el, val);
                else el.value = val;
                el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            }}
            function isVis(el) {{
                return !!(el && el.offsetParent !== null && !el.disabled);
            }}
            var userEl = [
                'input#userNameInput', 'input[name="UserName"]', 'input#user_id',
                'input[name="user_id"]', 'input[name="username"]', 'input[name="j_username"]',
                'input[type="email"]', 'input[name="loginfmt"]'
            ].map(function(sel) {{ return document.querySelector(sel); }}).find(isVis);
            var passEl = [
                'input#passwordInput', 'input[name="Password"]', 'input#password',
                'input[name="passwd"]', 'input[name="j_password"]', 'input[type="password"]'
            ].map(function(sel) {{ return document.querySelector(sel); }}).find(isVis);
            var signInBtn = [
                '#submitButton', '#idSIButton9', '#entry-login', 'button[type="submit"]', 'input[type="submit"]'
            ].map(function(sel) {{ return document.querySelector(sel); }}).find(isVis);

            if (passEl) {{
                if (userEl && !userEl.value) setVal(userEl, u);
                setVal(passEl, p);
                if (signInBtn) setTimeout(function() {{ signInBtn.click(); }}, 80);
                return 'submitted_password_awaiting_2fa';
            }}
            if ((location.hostname || '').includes('edimension.sutd.edu.sg') &&
                (location.pathname.includes('/ultra') || document.querySelector('.base-navigation'))) {{
                return 'already_signed_in';
            }}
            return 'waiting';
        }})();
        """
        for _ in range(10):
            await asyncio.sleep(0.4)
            r2 = await self._cdp("Runtime.evaluate", {"expression": step2_js, "returnByValue": True})
            stage2 = ((r2.get("result") or {}).get("result") or {}).get("value") or "waiting"
            if stage2 in ("submitted_password_awaiting_2fa", "already_signed_in"):
                return {"ok": True, "stage": stage2, "status": self.get_status()}

        return {"ok": True, "stage": stage1 if stage1 != "checking" else "no_login_form", "status": self.get_status()}

    async def handle_ws_message(self, msg: Dict[str, Any]) -> None:
        mtype = msg.get("type")
        self.mark_activity()
        if not self.is_running() and mtype in ("mouse", "key", "text"):
            await self.start()
        if not self.is_running():
            return

        try:
            if mtype == "mouse":
                ev_kind = msg.get("event")
                x = float(msg.get("x", 0))
                y = float(msg.get("y", 0))
                btn = msg.get("button", "left")
                if btn not in ("left", "right", "middle", "none"):
                    btn = "left"
                if ev_kind == "move":
                    await self._cdp("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y, "button": "none"}, timeout=3.0)
                elif ev_kind == "down":
                    await self._cdp("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": btn, "clickCount": int(msg.get("clickCount", 1))}, timeout=4.0)
                elif ev_kind == "up":
                    await self._cdp("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": btn, "clickCount": int(msg.get("clickCount", 1))}, timeout=4.0)
                elif ev_kind == "wheel":
                    await self._cdp("Input.dispatchMouseEvent", {
                        "type": "mouseWheel",
                        "x": x,
                        "y": y,
                        "deltaX": float(msg.get("deltaX", 0)),
                        "deltaY": float(msg.get("deltaY", 0)),
                    }, timeout=3.0)
            elif mtype == "key":
                ev_kind = "keyDown" if msg.get("event") == "down" else "keyUp"
                key = str(msg.get("key") or "")
                code = str(msg.get("code") or "")
                key_code = int(msg.get("keyCode") or 0)
                mods = int(msg.get("modifiers") or 0)
                payload: Dict[str, Any] = {
                    "type": ev_kind,
                    "modifiers": mods,
                    "key": key,
                    "code": code,
                    "windowsVirtualKeyCode": key_code,
                    "nativeVirtualKeyCode": key_code,
                }
                text = msg.get("text")
                if isinstance(text, str) and len(text) == 1 and ev_kind == "keyDown" and (mods & 2) == 0 and (mods & 4) == 0:
                    payload["text"] = text
                    payload["unmodifiedText"] = text
                await self._cdp("Input.dispatchKeyEvent", payload, timeout=4.0)
            elif mtype == "text":
                txt = str(msg.get("text") or "")
                if txt:
                    await self._cdp("Input.insertText", {"text": txt[:4000]}, timeout=4.0)
            elif mtype == "resize":
                await self.resize(int(msg.get("width", self.viewport_w)), int(msg.get("height", self.viewport_h)))
            elif mtype == "theme":
                await self.apply_theme(
                    theme_match=msg.get("themeMatch"),
                    clean_chrome=msg.get("cleanChrome"),
                    tokens=msg.get("tokens"),
                )
        except Exception as exc:
            self._last_error = str(exc)


webview_manager = EdimensionWebviewManager()
