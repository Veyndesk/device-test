/* Device Test by Veyndesk — shared UI helpers. All tests run locally in the browser. */
(() => {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const root = document.documentElement;
  try { const t = localStorage.getItem('theme'); if (t) root.dataset.theme = t; } catch {}
  document.addEventListener('click', (e) => {
    if (!e.target.closest('#themeBtn')) return;
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
  });
  document.addEventListener('DOMContentLoaded', () => { const y = $('year'); if (y) y.textContent = new Date().getFullYear(); });
  let tt;
  function toast(msg) { const t = $('toast'); if (!t) return; t.textContent = msg; t.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('show'), 1800); }
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function lines(el, rows) { el.innerHTML = rows.filter(Boolean).map(([k, v]) => '<div><span>' + esc(k) + '</span><b>' + esc(v) + '</b></div>').join(''); }
  function download(blob, name) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 800); }

  /** Plain-language reason for a getUserMedia failure. */
  function mediaError(e, what) {
    const n = e && e.name;
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return 'This browser cannot access the ' + what + '. Open the page in Chrome, Edge, Firefox or Safari over https.';
    if (n === 'NotAllowedError' || n === 'SecurityError') return 'Access to the ' + what + ' was blocked. Click the icon at the left of the address bar, allow the ' + what + ', then press Start again.';
    if (n === 'NotFoundError' || n === 'OverconstrainedError') return 'No ' + what + ' was found. Check that it is plugged in and switched on, then press Start again.';
    if (n === 'NotReadableError' || n === 'AbortError') return 'The ' + what + ' is being used by another app, or the system blocked it. Close Zoom, Teams or other apps using it and try again.';
    return 'Could not start the ' + what + ' (' + (n || 'unknown error') + ').';
  }
  /** Fill a <select> with devices of one kind; keeps the current choice. */
  async function fillDevices(select, kind, currentId) {
    const list = (await navigator.mediaDevices.enumerateDevices()).filter((d) => d.kind === kind);
    select.innerHTML = list.map((d, i) => '<option value="' + esc(d.deviceId) + '">' + esc(d.label || (kind === 'audioinput' ? 'Microphone ' : 'Camera ') + (i + 1)) + '</option>').join('');
    if (currentId) select.value = currentId;
    select.disabled = list.length < 2;
    return list;
  }
  window.DT = { $, toast, esc, lines, download, mediaError, fillDevices };
})();
