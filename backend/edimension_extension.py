"""
Generates a pre-configured Manifest V3 Chrome / Edge Companion Extension (.zip)
for syncing SUTD eDimension (Blackboard Learn) courses & announcements cleanly
into PETTR without page CSP or Private Network Access blocks.
"""

import io
import json
import zipfile
from typing import Dict


def _normalize_origin(origin: str) -> str:
    clean = (origin or "").strip().rstrip("/")
    if not (clean.startswith("https://") or clean.startswith("http://")):
        raise ValueError("PETTR origin must begin with https:// or http://")
    return clean


def build_extension_zip(pettr_origin: str, ingest_token: str) -> bytes:
    """Packages a ready-to-load unpacked MV3 extension pre-filled with PETTR URL & scoped token."""
    origin = _normalize_origin(pettr_origin)
    token = (ingest_token or "").strip()

    manifest = {
        "manifest_version": 3,
        "name": "PETTR eDimension Bridge",
        "version": "1.0.0",
        "description": "Sync SUTD eDimension (Blackboard) announcements & courses into your self-hosted PETTR server.",
        "permissions": ["activeTab", "scripting", "storage"],
        "host_permissions": [
            "https://edimension.sutd.edu.sg/*",
            f"{origin}/*",
        ],
        "background": {
            "service_worker": "background.js",
        },
        "action": {
            "default_popup": "popup.html",
            "default_title": "Sync eDimension to PETTR",
        },
    }

    config_json = {
        "pettrOrigin": origin,
        "ingestToken": token,
    }

    background_js = """async function getSettings() {
  let bundled = { pettrOrigin: '', ingestToken: '' };
  try {
    const resp = await fetch(chrome.runtime.getURL('config.json'));
    if (resp.ok) bundled = await resp.json();
  } catch (_) {}
  const stored = await chrome.storage.local.get(['pettrOrigin', 'ingestToken']);
  return {
    pettrOrigin: (stored.pettrOrigin || bundled.pettrOrigin || '').replace(/\\/+$/, ''),
    ingestToken: (stored.ingestToken || bundled.ingestToken || '').trim(),
  };
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (!msg || msg.type !== 'PETTR_SYNC_PAYLOAD') return false;
  (async () => {
    try {
      const cfg = await getSettings();
      if (!cfg.pettrOrigin || !cfg.ingestToken) {
        sendResponse({ ok: false, status: 0, error: 'Missing PETTR URL or ingest token.' });
        return;
      }
      const res = await fetch(`${cfg.pettrOrigin}/api/integrations/edimension/ingest`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-PETTR-Ingest-Token': cfg.ingestToken,
        },
        body: JSON.stringify(msg.payload || {}),
      });
      const text = await res.text();
      let data = {};
      try { data = JSON.parse(text); } catch (_) {}
      if (!res.ok) {
        sendResponse({ ok: false, status: res.status, error: data.detail || text || `HTTP ${res.status}` });
        return;
      }
      sendResponse({ ok: true, status: res.status, data });
    } catch (err) {
      sendResponse({ ok: false, status: 0, error: String(err && err.message ? err.message : err) });
    }
  })();
  return true;
});
"""

    content_js = """async function extractEdimensionData() {
  const courses = [];
  const annMap = new Map();
  const diagnostics = [];
  const seenCourseIds = new Set();
  const codeRegex = /\\b(\\d{2}\\.\\d{3}[A-Z]?)\\b/i;

  const extractCode = (str) => {
    const m = String(str || '').match(codeRegex);
    return m ? m[1].toUpperCase() : '';
  };

  const pushCourse = (cid, courseIdStr, name) => {
    if (!cid || seenCourseIds.has(cid)) return;
    seenCourseIds.add(cid);
    const code = extractCode(courseIdStr) || extractCode(name);
    courses.push({ id: cid, course_code: code, course_name: name || courseIdStr || cid });
  };

  const pushAnnouncement = (raw, fallbackCourse) => {
    if (!raw || !raw.title) return;
    const cid = raw.courseId || (fallbackCourse && fallbackCourse.id) || '';
    const cname = (fallbackCourse && fallbackCourse.course_name) || raw.courseName || '';
    const code = extractCode(raw.courseCode || cname || raw.title) || (fallbackCourse && fallbackCourse.course_code) || '';
    const key = String(raw.id || `${code}|${raw.title}|${raw.created || ''}`);
    if (annMap.has(key)) return;
    annMap.set(key, {
      id: raw.id || key,
      course_code: code,
      course_name: cname,
      title: String(raw.title).trim(),
      body_html: String(raw.body || raw.bodyHtml || ''),
      posted_at: String(raw.created || raw.modified || new Date().toISOString()).slice(0, 19).replace('T', ' '),
      url: raw.url || (cid ? `${location.origin}/ultra/courses/${cid}/announcements` : location.href),
    });
  };

  // Step A: Current user identity
  let userId = 'me';
  try {
    const meRes = await fetch('/learn/api/v1/users/me', { credentials: 'include' });
    diagnostics.push(`users/me -> ${meRes.status}`);
    if (meRes.ok) {
      const me = await meRes.json();
      if (me && me.id) userId = me.id;
    }
  } catch (e) {
    diagnostics.push(`users/me err: ${e.message}`);
  }

  // Step B: Enrolled courses (student internal memberships -> public v1 fallback)
  try {
    const memRes = await fetch(`/learn/api/v1/users/${encodeURIComponent(userId)}/memberships?expand=course.name,course.courseId&limit=30`, { credentials: 'include' });
    diagnostics.push(`memberships -> ${memRes.status}`);
    if (memRes.ok) {
      const memData = await memRes.json();
      for (const m of (memData.results || [])) {
        const c = m.course || {};
        pushCourse(m.courseId || c.id, c.courseId, c.name);
      }
    }
  } catch (e) {
    diagnostics.push(`memberships err: ${e.message}`);
  }

  if (courses.length === 0) {
    try {
      const pubRes = await fetch('/learn/api/public/v1/users/me/courses?fields=courseId,course.courseId,course.name', { credentials: 'include' });
      diagnostics.push(`public/courses -> ${pubRes.status}`);
      if (pubRes.ok) {
        const pubData = await pubRes.json();
        for (const m of (pubData.results || [])) {
          const c = m.course || {};
          pushCourse(m.courseId || c.id, c.courseId, c.name);
        }
      }
    } catch (e) {
      diagnostics.push(`public/courses err: ${e.message}`);
    }
  }

  // Step C: Course announcements (v1 internal -> public v1 per course)
  for (const c of courses.slice(0, 15)) {
    let loaded = false;
    for (const path of [
      `/learn/api/v1/courses/${encodeURIComponent(c.id)}/announcements?limit=8`,
      `/learn/api/public/v1/courses/${encodeURIComponent(c.id)}/announcements?limit=8`,
    ]) {
      try {
        const ar = await fetch(path, { credentials: 'include' });
        if (ar.ok) {
          const ad = await ar.json();
          for (const a of (ad.results || [])) pushAnnouncement(a, c);
          loaded = true;
          break;
        }
      } catch (_) {}
    }
    if (!loaded) diagnostics.push(`course ${c.course_code || c.id} ann skipped`);
  }

  // Global announcement stream fallback
  try {
    const globRes = await fetch('/learn/api/v1/announcements?limit=20', { credentials: 'include' });
    diagnostics.push(`global/announcements -> ${globRes.status}`);
    if (globRes.ok) {
      const gd = await globRes.json();
      for (const a of (gd.results || [])) {
        const course = courses.find(x => x.id === a.courseId);
        pushAnnouncement(a, course);
      }
    }
  } catch (_) {}

  // Step D: Visible DOM fallback if API endpoints are restricted
  if (annMap.size === 0) {
    const domNodes = document.querySelectorAll('article, [class*="announcement"], .listElement, #announcementList > li');
    domNodes.forEach((node, idx) => {
      const heading = node.querySelector('h1, h2, h3, h4, .item_title, [class*="title"], a');
      const title = heading ? heading.textContent.trim() : '';
      const body = node.textContent ? node.textContent.trim() : '';
      if (title && title.length >= 4 && title.length <= 160 && body.length > title.length) {
        pushAnnouncement({
          id: `dom-${location.pathname}-${idx}-${title.slice(0, 24)}`,
          title,
          body: body.slice(0, 2000),
          courseCode: extractCode(document.title + ' ' + body),
        }, null);
      }
    });
    if (annMap.size > 0) diagnostics.push(`dom fallback -> ${annMap.size} found`);
  }

  return {
    courses: courses.map(({ course_code, course_name }) => ({ course_code, course_name })),
    announcements: Array.from(annMap.values()),
    diagnostics,
  };
}
"""

    popup_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>PETTR eDimension Bridge</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      width: 328px;
      padding: 14px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #08121f;
      color: #e2f1ff;
    }
    .card {
      background: rgba(16, 34, 56, 0.85);
      border: 1px solid rgba(103, 232, 249, 0.24);
      border-radius: 14px;
      padding: 14px;
    }
    .head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
    .title { font-size: 14px; font-weight: 700; }
    .pill {
      font-size: 10px; font-weight: 700; padding: 2px 8px; border-radius: 999px;
      background: rgba(45, 212, 191, 0.16); color: #5eead4; border: 1px solid rgba(45, 212, 191, 0.35);
    }
    .meta { font-size: 11px; color: #94b8d4; margin-bottom: 12px; word-break: break-all; }
    button.primary {
      width: 100%; border: none; border-radius: 10px; padding: 10px 12px; cursor: pointer;
      font-size: 12.5px; font-weight: 700; color: #04182b;
      background: linear-gradient(135deg, #2dd4bf, #38bdf8);
    }
    button.primary:disabled { opacity: 0.5; cursor: not-allowed; }
    .status {
      margin-top: 10px; font-size: 11.5px; line-height: 1.45; padding: 8px 10px;
      border-radius: 9px; background: rgba(4, 14, 28, 0.65); border: 1px solid rgba(125, 211, 252, 0.16);
      color: #bae6fd; white-space: pre-wrap;
    }
    .status.is-err { color: #fca5a5; border-color: rgba(248, 113, 113, 0.35); }
    .status.is-ok { color: #6ee7b7; border-color: rgba(52, 211, 153, 0.35); }
    details { margin-top: 10px; font-size: 11px; color: #94b8d4; }
    summary { cursor: pointer; font-weight: 600; color: #bae6fd; }
    input {
      width: 100%; margin-top: 6px; padding: 6px 8px; border-radius: 7px; font-size: 11px;
      background: #06101c; color: #e2f1ff; border: 1px solid rgba(125, 211, 252, 0.24);
    }
    button.secondary {
      margin-top: 8px; padding: 5px 10px; border-radius: 7px; font-size: 11px; font-weight: 600;
      cursor: pointer; background: rgba(56, 189, 248, 0.14); color: #7dd3fc;
      border: 1px solid rgba(56, 189, 248, 0.3);
    }
  </style>
</head>
<body>
  <div class="card">
    <div class="head">
      <span class="title">PETTR · eDimension</span>
      <span class="pill" id="tabBadge">Checking tab</span>
    </div>
    <div class="meta" id="targetMeta">Target: loading...</div>
    <button class="primary" id="syncBtn">Sync Announcements to PETTR</button>
    <div class="status" id="statusBox">Open your signed-in edimension.sutd.edu.sg tab and click Sync.</div>
    <details>
      <summary>Connection Settings</summary>
      <input type="url" id="originInput" placeholder="https://pettr.tailnet.ts.net">
      <input type="password" id="tokenInput" placeholder="Ingest token">
      <button class="secondary" id="saveCfgBtn">Save Override</button>
    </details>
  </div>
  <script src="content.js"></script>
  <script src="popup.js"></script>
</body>
</html>
"""

    popup_js = """async function loadPopupConfig() {
  let bundled = { pettrOrigin: '', ingestToken: '' };
  try {
    const r = await fetch(chrome.runtime.getURL('config.json'));
    if (r.ok) bundled = await r.json();
  } catch (_) {}
  const stored = await chrome.storage.local.get(['pettrOrigin', 'ingestToken']);
  return {
    pettrOrigin: (stored.pettrOrigin || bundled.pettrOrigin || '').replace(/\\/+$/, ''),
    ingestToken: (stored.ingestToken || bundled.ingestToken || '').trim(),
  };
}

document.addEventListener('DOMContentLoaded', async () => {
  const syncBtn = document.getElementById('syncBtn');
  const statusBox = document.getElementById('statusBox');
  const tabBadge = document.getElementById('tabBadge');
  const targetMeta = document.getElementById('targetMeta');
  const originInput = document.getElementById('originInput');
  const tokenInput = document.getElementById('tokenInput');
  const saveCfgBtn = document.getElementById('saveCfgBtn');

  const cfg = await loadPopupConfig();
  targetMeta.textContent = `Target: ${cfg.pettrOrigin || 'Unconfigured'}`;
  originInput.value = cfg.pettrOrigin;
  tokenInput.value = cfg.ingestToken;

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const isEdim = Boolean(tab && tab.url && tab.url.startsWith('https://edimension.sutd.edu.sg'));
  tabBadge.textContent = isEdim ? 'eDimension Ready' : 'Wrong Tab';
  if (!isEdim) {
    statusBox.textContent = 'Switch to your signed-in edimension.sutd.edu.sg browser tab first.';
    statusBox.className = 'status is-err';
  }

  saveCfgBtn.addEventListener('click', async () => {
    await chrome.storage.local.set({
      pettrOrigin: originInput.value.trim().replace(/\\/+$/, ''),
      ingestToken: tokenInput.value.trim(),
    });
    targetMeta.textContent = `Target: ${originInput.value.trim()}`;
    statusBox.textContent = 'Saved connection settings.';
    statusBox.className = 'status is-ok';
  });

  syncBtn.addEventListener('click', async () => {
    if (!tab || !tab.id) return;
    if (!isEdim) {
      statusBox.textContent = 'Please open https://edimension.sutd.edu.sg and sign in before syncing.';
      statusBox.className = 'status is-err';
      return;
    }
    syncBtn.disabled = true;
    statusBox.className = 'status';
    statusBox.textContent = 'Reading courses & announcements from active eDimension session...';
    try {
      await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        files: ['content.js'],
      });
      const [{ result }] = await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: () => extractEdimensionData(),
      });
      const payload = result || { courses: [], announcements: [], diagnostics: [] };
      statusBox.textContent = `Found ${payload.courses.length} courses & ${payload.announcements.length} announcements. Uploading to PETTR...`;

      const pushRes = await chrome.runtime.sendMessage({
        type: 'PETTR_SYNC_PAYLOAD',
        payload: { courses: payload.courses, announcements: payload.announcements },
      });
      if (!pushRes || !pushRes.ok) {
        throw new Error((pushRes && pushRes.error) || 'Failed to reach PETTR server');
      }
      const ing = (pushRes.data && pushRes.data.ingest) || {};
      statusBox.className = 'status is-ok';
      statusBox.textContent =
        `Synced ${payload.announcements.length} announcements (${ing.announcements_created || 0} new, ${ing.announcements_updated || 0} updated) & ${payload.courses.length} courses to PETTR!`;
    } catch (err) {
      statusBox.className = 'status is-err';
      statusBox.textContent = `Sync error: ${err && err.message ? err.message : err}`;
    } finally {
      syncBtn.disabled = false;
    }
  });
});
"""

    files: Dict[str, str] = {
        "pettr-edimension-bridge/manifest.json": json.dumps(manifest, indent=2),
        "pettr-edimension-bridge/config.json": json.dumps(config_json, indent=2),
        "pettr-edimension-bridge/background.js": background_js,
        "pettr-edimension-bridge/content.js": content_js,
        "pettr-edimension-bridge/popup.html": popup_html,
        "pettr-edimension-bridge/popup.js": popup_js,
    }

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path, content in files.items():
            zf.writestr(rel_path, content.encode("utf-8"))
    return buf.getvalue()
