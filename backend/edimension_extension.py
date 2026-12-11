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
        "version": "1.1.0",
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
  const titleDedup = new Map();
  const diagnostics = [];
  const courseById = new Map();
  const codeRegex = /\\b(\\d{2}\\.\\d{3}[A-Z]?)\\b/i;

  const extractCode = (str) => {
    const m = String(str || '').match(codeRegex);
    return m ? m[1].toUpperCase() : '';
  };

  const stableHash = (str) => {
    let h = 2166136261;
    const s = String(str || '');
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return (h >>> 0).toString(36);
  };

  const parseNumericCourseId = (cid) => {
    const m = String(cid || '').match(/_(\\d+)_/);
    return m ? parseInt(m[1], 10) : 0;
  };

  const currentUrlCourseMatch = location.href.match(/(?:\\/courses\\/|course_id=)(_\\d+_\\d+)/i);
  const currentCourseId = currentUrlCourseMatch ? currentUrlCourseMatch[1] : '';

  const visibleCourseIds = new Set();
  try {
    document.querySelectorAll('a[href*="/courses/"], a[href*="course_id="], [data-course-id]').forEach((el) => {
      const href = el.getAttribute('href') || '';
      const dcid = el.getAttribute('data-course-id') || '';
      const m = (dcid || href).match(/(_\\d+_\\d+)/);
      if (m) visibleCourseIds.add(m[1]);
    });
  } catch (_) {}

  const pushCourse = (cid, courseIdStr, name, meta = {}) => {
    if (!cid) return;
    const cleanCid = String(cid).trim();
    const code = extractCode(courseIdStr) || extractCode(name) || extractCode(meta.courseCode);
    const existing = courseById.get(cleanCid);
    if (existing) {
      if (!existing.course_code && code) existing.course_code = code;
      if ((!existing.course_name || existing.course_name === cleanCid) && name) existing.course_name = name;
      existing.visibleOnPage = existing.visibleOnPage || visibleCourseIds.has(cleanCid) || cleanCid === currentCourseId;
      return;
    }
    const entry = {
      id: cleanCid,
      course_code: code,
      course_name: name || courseIdStr || cleanCid,
      available: meta.available !== 'No',
      ts: Date.parse(meta.modified || meta.created || '') || 0,
      numId: parseNumericCourseId(cleanCid),
      visibleOnPage: visibleCourseIds.has(cleanCid) || cleanCid === currentCourseId,
    };
    courseById.set(cleanCid, entry);
    courses.push(entry);
  };

  const normText = (s) => String(s || '').replace(/\\s+/g, ' ').trim();
  const isUiChromeTitle = (t) => {
    const low = t.toLowerCase();
    return !low || low === 'announcements' || low === 'create announcement' || low === 'no announcements found' || low === 'course announcements';
  };

  const pushAnnouncement = (raw, fallbackCourse) => {
    if (!raw || !raw.title) return;
    const cleanTitle = normText(raw.title);
    if (cleanTitle.length < 3 || isUiChromeTitle(cleanTitle)) return;

    const cid = raw.courseId || (fallbackCourse && fallbackCourse.id) || '';
    const cname = normText((fallbackCourse && fallbackCourse.course_name) || raw.courseName || '');
    const code = extractCode(raw.courseCode || cname || cleanTitle) || (fallbackCourse && fallbackCourse.course_code) || '';
    const normTitle = cleanTitle.toLowerCase();
    const scopeKey = (code || cid || cname || 'global').toLowerCase();
    const semanticKey = `${scopeKey}::${normTitle}`;

    // Deduplicate identical titles across DOM/API/Stream regardless of DOM index or path
    if (titleDedup.has(semanticKey)) {
      const prevKey = titleDedup.get(semanticKey);
      const prev = annMap.get(prevKey);
      const nextBody = String(raw.body || raw.bodyHtml || '').trim();
      if (prev && nextBody.length > (prev.body_html || '').length) {
        prev.body_html = nextBody;
      }
      return;
    }

    const uid = raw.id
      ? String(raw.id).trim()
      : `edim-${stableHash(`${scopeKey}|${normTitle}|${String(raw.created || '').slice(0, 10)}`)}`;
    if (annMap.has(uid)) return;

    titleDedup.set(semanticKey, uid);
    annMap.set(uid, {
      id: uid,
      course_code: code,
      course_name: cname,
      title: cleanTitle,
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

  // Step B: Full paginated enrolled courses (memberships -> public v1 fallback -> DOM links)
  try {
    let nextUrl = `/learn/api/v1/users/${encodeURIComponent(userId)}/memberships?expand=course.name,course.courseId,course.created,course.modified,course.availability&limit=100`;
    let page = 0;
    while (nextUrl && page < 4) {
      const memRes = await fetch(nextUrl, { credentials: 'include' });
      diagnostics.push(`memberships[p${page}] -> ${memRes.status}`);
      if (!memRes.ok) break;
      const memData = await memRes.json();
      for (const m of (memData.results || [])) {
        const c = m.course || {};
        pushCourse(m.courseId || c.id, c.courseId, c.name, {
          available: c.availability && c.availability.available,
          created: c.created,
          modified: c.modified,
        });
      }
      nextUrl = memData.paging && memData.paging.nextPage ? memData.paging.nextPage : '';
      page += 1;
    }
  } catch (e) {
    diagnostics.push(`memberships err: ${e.message}`);
  }

  if (courses.length === 0) {
    try {
      const pubRes = await fetch('/learn/api/public/v1/users/me/courses?fields=courseId,course.courseId,course.name&limit=100', { credentials: 'include' });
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

  for (const vCid of visibleCourseIds) {
    if (!courseById.has(vCid)) pushCourse(vCid, '', vCid);
  }

  // Prioritize active/current-term/visible courses instead of slicing oldest term first
  courses.sort((a, b) => {
    if ((a.id === currentCourseId) !== (b.id === currentCourseId)) return a.id === currentCourseId ? -1 : 1;
    if (a.visibleOnPage !== b.visibleOnPage) return a.visibleOnPage ? -1 : 1;
    if (a.available !== b.available) return a.available ? -1 : 1;
    if (b.ts !== a.ts) return b.ts - a.ts;
    return b.numId - a.numId;
  });
  const activeCourses = courses.filter(c => c.available || c.visibleOnPage).slice(0, 35);
  const scanCourses = activeCourses.length ? activeCourses : courses.slice(0, 35);
  diagnostics.push(`courses total=${courses.length}, scanning=${scanCourses.length}`);

  // Step B2: Blackboard Ultra Activity Stream (surfaces announcements across ALL modules)
  for (const streamPath of [
    '/learn/api/v1/streams/timeline?streamName=alerts&limit=40',
    '/learn/api/v1/streams/stream?limit=40',
  ]) {
    try {
      const sRes = await fetch(streamPath, { credentials: 'include' });
      diagnostics.push(`${streamPath.split('?')[0].split('/').slice(-2).join('/')} -> ${sRes.status}`);
      if (!sRes.ok) continue;
      const sd = await sRes.json();
      const entries = sd.sv_streamEntries || sd.results || sd.entries || [];
      for (const item of entries) {
        const evType = String(item.se_eventType || item.eventType || item.se_providerId || '').toLowerCase();
        const itemUri = String(item.se_itemUri || item.itemUri || '').toLowerCase();
        const ext = item.extraAttribs || {};
        const isAnn = evType.includes('ann') || itemUri.includes('announcement') || Boolean(ext.announcementTitle);
        if (!isAnn) continue;
        const cid = item.se_courseId || item.courseId || '';
        const course = courseById.get(cid);
        const title = ext.announcementTitle || ext.title || item.se_context || item.title || '';
        const body = ext.announcementBody || item.se_details || item.body || '';
        pushAnnouncement({
          id: item.se_id || item.id,
          courseId: cid,
          courseName: ext.courseName || (course && course.course_name) || '',
          title,
          body,
          created: item.se_timestamp || item.created,
        }, course);
      }
      if (annMap.size > 0) break;
    } catch (_) {}
  }

  // Step C: Cross-course announcements via Blackboard REST APIs + Classic HTML fallback
  let restOkCourses = 0;
  let restFailCourses = 0;
  let classicHtmlAnnCount = 0;
  const parseClassicAnnouncementsHtml = (htmlText, courseObj) => {
    try {
      const doc = new DOMParser().parseFromString(htmlText, 'text/html');
      const items = doc.querySelectorAll('#announcementList > li, li[id^="announcement_"], .announcement');
      items.forEach((li) => {
        if (li.parentElement && li.parentElement.closest('#announcementList > li, li[id^="announcement_"]')) return;
        const hEl = li.querySelector('h3, h2, h4, .announcementTitle, .item h3, span[id*="title"]');
        const title = normText(hEl ? hEl.textContent : '');
        if (!title) return;
        const bodyEl = li.querySelector('.details, .vtbegenerated, [class*="description"], [class*="body"]');
        const bodyHtml = bodyEl ? bodyEl.innerHTML : li.innerHTML;
        const dateEl = li.querySelector('.announcementInfo, .details > p, time, [class*="date"]');
        const dateMatch = normText(dateEl ? dateEl.textContent : '').match(/(\\d{4}-\\d{2}-\\d{2}|\\d{1,2}\\s+[A-Za-z]{3,9}\\s+20\\d{2})/);
        const rawId = li.getAttribute('id') || '';
        pushAnnouncement({
          id: rawId && !rawId.startsWith('dom-') ? `${courseObj.id}-${rawId}` : `cls-${stableHash(`${courseObj.id}|${title.toLowerCase()}`)}`,
          courseId: courseObj.id,
          courseCode: courseObj.course_code,
          courseName: courseObj.course_name,
          title,
          body: bodyHtml,
          created: dateMatch ? dateMatch[0] : '',
          url: `${location.origin}/webapps/blackboard/execute/announcement?method=search&context=course_entry&course_id=${encodeURIComponent(courseObj.id)}`,
        }, courseObj);
        classicHtmlAnnCount += 1;
      });
    } catch (_) {}
  };

  for (let i = 0; i < scanCourses.length; i += 5) {
    const batch = scanCourses.slice(i, i + 5);
    await Promise.all(batch.map(async (c) => {
      let apiHandled = false;
      for (const path of [
        `/learn/api/v1/courses/${encodeURIComponent(c.id)}/announcements?sort=created%3Adesc&limit=10`,
        `/learn/api/v1/courses/${encodeURIComponent(c.id)}/announcements?limit=10`,
        `/learn/api/public/v1/courses/${encodeURIComponent(c.id)}/announcements?limit=10`,
      ]) {
        try {
          const ar = await fetch(path, { credentials: 'include' });
          if (ar.ok) {
            const ad = await ar.json();
            for (const a of (ad.results || [])) pushAnnouncement(a, c);
            apiHandled = true;
            restOkCourses += 1;
            break;
          }
        } catch (_) {}
      }
      if (!apiHandled) {
        restFailCourses += 1;
        // Fallback: fetch the Classic Blackboard announcements page directly for this course
        try {
          const hRes = await fetch(`/webapps/blackboard/execute/announcement?method=search&context=course_entry&course_id=${encodeURIComponent(c.id)}`, { credentials: 'include' });
          if (hRes.ok) {
            const hText = await hRes.text();
            parseClassicAnnouncementsHtml(hText, c);
          }
        } catch (_) {}
      }
    }));
  }
  diagnostics.push(`course apis ok=${restOkCourses}, fallback=${restFailCourses}, classicHtml=${classicHtmlAnnCount}`);

  // Global announcement stream fallback
  for (const globPath of ['/learn/api/v1/announcements?limit=25', '/learn/api/public/v1/announcements?limit=25']) {
    try {
      const globRes = await fetch(globPath, { credentials: 'include' });
      diagnostics.push(`${globPath.includes('/public/') ? 'public/' : ''}announcements -> ${globRes.status}`);
      if (globRes.ok) {
        const gd = await globRes.json();
        for (const a of (gd.results || [])) {
          const course = courseById.get(a.courseId);
          pushAnnouncement(a, course);
        }
        break;
      }
    } catch (_) {}
  }

  // Step D: Strictly deduplicated DOM fallback (scans top document + same-origin iframes) only when APIs returned 0
  if (annMap.size === 0) {
    const docs = [document];
    document.querySelectorAll('iframe').forEach((ifr) => {
      try {
        if (ifr.contentDocument) docs.push(ifr.contentDocument);
      } catch (_) {}
    });

    const curCourse = courseById.get(currentCourseId) || null;
    const containerSelector = '#announcementList > li, bb-course-announcement, [data-announcement-id], article[class*="announcement"], [class*="announcement-item"], [class*="announcementCard"], .listElement, article, [class*="announcement"]';

    for (const doc of docs) {
      const matched = Array.from(doc.querySelectorAll(containerSelector));
      const matchedSet = new Set(matched);
      for (const node of matched) {
        if (node.closest('nav, header, footer, [role="navigation"]')) continue;
        // Skip nested descendants whose ancestor was also matched to avoid multi-node duplicates
        let hasMatchedAncestor = false;
        let p = node.parentElement;
        while (p) {
          if (matchedSet.has(p)) {
            hasMatchedAncestor = true;
            break;
          }
          p = p.parentElement;
        }
        if (hasMatchedAncestor) continue;

        const heading = node.querySelector('h1, h2, h3, h4, .item_title, [class*="title"], a');
        const title = normText(heading ? heading.textContent : '');
        const body = normText(node.textContent || '');
        if (!title || title.length < 4 || title.length > 160 || body.length <= title.length || isUiChromeTitle(title)) continue;

        const code = extractCode(doc.title + ' ' + document.title + ' ' + body) || (curCourse && curCourse.course_code) || '';
        const normKey = `${code || currentCourseId || 'dom'}|${title.toLowerCase()}`;
        pushAnnouncement({
          id: `dom-${stableHash(normKey)}`,
          courseId: currentCourseId,
          courseCode: code,
          courseName: (curCourse && curCourse.course_name) || '',
          title,
          body: body.slice(0, 2000),
        }, curCourse);
      }
    }
    diagnostics.push(`dom fallback -> ${annMap.size} unique`);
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
    <details id="diagDetails" style="display:none;">
      <summary>Sync Diagnostics</summary>
      <pre id="diagBox" style="margin:6px 0 0; font-size:10px; line-height:1.35; white-space:pre-wrap; color:#94b8d4;"></pre>
    </details>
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
  const diagDetails = document.getElementById('diagDetails');
  const diagBox = document.getElementById('diagBox');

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
      if (diagDetails && diagBox && Array.isArray(payload.diagnostics) && payload.diagnostics.length) {
        diagDetails.style.display = 'block';
        diagBox.textContent = payload.diagnostics.join('\\n');
      }
      statusBox.textContent = `Found ${payload.courses.length} courses & ${payload.announcements.length} unique announcements. Uploading to PETTR...`;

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
