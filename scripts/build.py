#!/usr/bin/env python3
"""Builds the Device Test pages into docs/. Run: python3 scripts/build.py

Every page shares the header, footer, SEO + structured data, a "quick answer" summary
(for search engines and AI assistants), FAQ, and the tools grid.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs"
BASE = "https://veyndesk.github.io/device-test/"
UPDATED = "2026-12-11"
UPDATED_TXT = "December 2026"

TOOLS = [
    ("mic-test/", "🎤", "Mic test", "Check your microphone, see the level and hear a recording."),
    ("webcam-test/", "📷", "Webcam test", "See your camera, its resolution and frame rate."),
    ("speaker-test/", "🔊", "Speaker test", "Left and right speaker or headphone check with test tones."),
    ("keyboard-test/", "⌨️", "Keyboard test", "Press every key to find dead, stuck or double-typing keys."),
    ("mouse-test/", "🖱️", "Mouse test", "Test buttons, double-click, scroll wheel and polling rate."),
    ("screen-test/", "🖥️", "Screen & dead pixel test", "Full-screen colours to find dead or stuck pixels."),
]
SISTER = [("https://veyndesk.github.io/", "🖧", "Veyndesk remote desktop", "Free, open-source remote desktop for Windows, macOS and Linux."),
          ("https://veyndesk.github.io/lk-calculators/", "🧮", "Sri Lanka calculators", "NIC, salary and APIT, CEB bill, loan instalments."),
          ("https://veyndesk.github.io/sinhala/", "අ", "Sinhala tools", "Singlish to Sinhala typing and keyboard.")]

LOGO = ('<svg class="logo" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#2f6bff"/>'
        '<path d="M9 16.5l5 5 9-10" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
MOON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>')
GRID = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
        'stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>')

CSS = """
@font-face{font-family:"Noto Sans Sinhala";font-weight:400;font-display:swap;src:url(%(up)svendor/fonts/noto-sans-sinhala-sinhala-400-normal.woff2) format("woff2")}
@font-face{font-family:"Noto Sans Sinhala";font-weight:700;font-display:swap;src:url(%(up)svendor/fonts/noto-sans-sinhala-sinhala-700-normal.woff2) format("woff2")}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Sinhala","Iskoola Pota",sans-serif}
.si{font-family:"Noto Sans Sinhala","Iskoola Pota","Nirmala UI",sans-serif}
textarea{font:inherit;font-size:18px;line-height:1.7;width:100%%;min-height:150px;padding:14px;border:1px solid var(--border);border-radius:14px;background:var(--surface-2);color:var(--text);resize:vertical}
textarea:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.out{font-size:clamp(20px,4.6vw,26px);line-height:1.75;min-height:120px;white-space:pre-wrap;overflow-wrap:anywhere;padding:14px;border-radius:14px;background:var(--surface);border:1px dashed var(--border)}
.out:empty::before{content:attr(data-empty);color:var(--muted);font-size:16px}
.answer{border-left:4px solid var(--accent);background:var(--surface);border-radius:12px;padding:14px 16px;box-shadow:var(--shadow)}
.answer p{margin:0}
.map-table{width:100%%;border-collapse:collapse;font-size:15px}
.map-table th,.map-table td{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left}
.map-table th{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.map-table td.si{font-size:22px}
.map-table code{font-size:14px}
.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
.cols{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%%,300px),1fr))}
.updated{font-size:13px;color:var(--muted);margin:6px 0 0}
"""


def href(slug, depth):
    if slug.startswith("http"):
        return slug
    up = "../" * depth
    return up + slug if slug else (up or "./")


def tools_grid(current, depth, sister=True):
    items = TOOLS + (SISTER if sister else [])
    out = []
    for slug, icon, name, desc in items:
        cur = ' aria-current="page"' if slug == current else ""
        out.append(f'<a class="tool" href="{href(slug, depth)}"{cur}><span class="ic si" aria-hidden="true">{icon}</span>'
                   f'<div><b>{html.escape(name)}</b><span>{html.escape(desc)}</span></div></a>')
    return '<div class="tools">' + "".join(out) + "</div>"


def page(p):
    slug, depth = p["slug"], (1 if p["slug"] else 0)
    up = "../" * depth
    url = BASE + slug
    faq = p.get("faq", [])
    graph = [
        {"@type": "WebApplication", "@id": url + "#app", "name": p["app_name"], "alternateName": p.get("alt_names", []),
         "url": url, "description": p["description"], "inLanguage": "en",
         "applicationCategory": p.get("category", "UtilitiesApplication"), "operatingSystem": "Any (web browser)", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "dateModified": UPDATED,
         "featureList": p.get("features", []),
         "publisher": {"@type": "Organization", "name": "Veyndesk", "url": "https://veyndesk.github.io/", "sameAs": ["https://github.com/veyndesk"]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Device Test", "item": BASE}] + (
            [{"@type": "ListItem", "position": 2, "name": p["app_name"], "item": url}] if slug else [])},
    ]
    if p.get("steps"):
        graph.append({"@type": "HowTo", "name": p.get("steps_title", "How to use " + p["app_name"]),
                      "step": [{"@type": "HowToStep", "position": i, "name": t, "text": html.unescape(d)} for i, (t, d) in enumerate(p["steps"], 1)]})
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld = {"@context": "https://schema.org", "@graph": graph}

    steps = "".join(f'<div class="card"><h3><b>{i}</b>{html.escape(t)}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(p.get("steps", []), 1))
    faq_html = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)
    info = f'<div class="answer"><p><b>Quick answer:</b> {p["answer"]}</p><p class="updated">{p.get("basis", "")}Updated {UPDATED_TXT} · Free · No sign-up · Nothing is uploaded</p></div>'
    if steps:
        info += f'<div><h2>{html.escape(p.get("steps_title", "How to use it"))}</h2></div><div class="steps">{steps}</div>'
    info += p.get("extra", "")
    if faq_html:
        info += f'<div class="card faq"><h2 style="font-size:18px;margin:0 0 14px">Frequently asked questions</h2>{faq_html}</div>'
    info += '<div><h2>More free device tests</h2></div>' + tools_grid(slug, depth)
    crumbs = "" if not slug else f'<p class="crumbs"><a href="{up}">Device Test</a> › {html.escape(p["app_name"])}</p>'
    scripts = "".join(f'<script src="{up}{s}"></script>' for s in p.get("scripts", []))

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["description"])}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#f5f6f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0d12" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website"><meta property="og:site_name" content="Veyndesk">
<meta property="og:title" content="{html.escape(p["title"])}"><meta property="og:description" content="{html.escape(p["description"])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}og-image.png"><meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml"><link rel="manifest" href="{up}site.webmanifest"><link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="preload" href="{up}vendor/fonts/noto-sans-sinhala-sinhala-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/tools.css">
<style>{CSS % {"up": up}}{p.get("css", "")}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{up or './'}">{LOGO}<span>Device Test<small>by Veyndesk</small></span></a>
    <div class="spacer"></div>
    <a class="btn small-btn" href="{up or './'}#tools" aria-label="All device tests">{GRID}<span>All</span></a>
    <button class="icon-btn" id="themeBtn" aria-label="Toggle dark mode">{MOON}</button>
  </div>
</header>
<main class="wrap">
  {crumbs}
  <div class="hero"><h1>{p["h1"]}</h1><p>{p["intro"]}</p></div>
  {p["body"]}
  <section class="info" id="tools">{info}</section>
</main>
<footer>
  <div class="wrap">
    <span>© <span id="year"></span> <a href="https://veyndesk.github.io/">Veyndesk</a></span>
    <a href="{up or './'}">All device tests</a>
    <a href="https://veyndesk.github.io/">Veyndesk remote desktop</a>
    <a href="https://veyndesk.github.io/lk-calculators/">Sri Lanka calculators</a>
    <a href="https://veyndesk.github.io/sinhala/">Sinhala tools</a>
    <a href="https://veyndesk.github.io/Locationtracker/tools/">Location tools</a>
    <a href="https://github.com/veyndesk/device-test" rel="noopener">Source on GitHub</a>
    <span>Tests run on your device. Nothing is recorded or uploaded.</span>
  </div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{up}assets/device.js"></script>
{scripts}
<script>
{p.get("js", "")}
</script>
</body>
</html>
"""



EXTRA_CSS = """
.lines{display:grid;margin:0;min-width:0}
.lines>div{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid var(--border);font-size:15px}
.lines>div:last-child{border-bottom:0}.lines>div>span{min-width:0;color:var(--muted)}
.lines b{font-family:var(--mono);text-align:right;overflow-wrap:anywhere;font-size:14.5px}
.verdict{font-size:clamp(22px,5.5vw,30px);font-weight:750;letter-spacing:-.02em;margin:4px 0}
.err{color:var(--bad);font-size:14.5px;margin:10px 0 0}
.meter{height:22px;border-radius:99px;background:var(--surface-2);border:1px solid var(--border);overflow:hidden;position:relative}
.meter>i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--good),var(--good) 70%,var(--warn) 85%,var(--bad));transition:width .06s linear}
.meter>u{position:absolute;top:0;bottom:0;width:3px;background:var(--text);left:0;transition:left .3s}
canvas.wave{width:100%;height:110px;display:block;border-radius:12px;background:var(--surface-2);border:1px solid var(--border)}
video.cam{width:100%;max-height:62vh;border-radius:12px;background:#000;display:block;aspect-ratio:16/9;object-fit:contain}
video.cam.mirror{transform:scaleX(-1)}
.trouble details{border-top:1px solid var(--border);padding:12px 0}.trouble details:first-of-type{border-top:0;padding-top:0}
.trouble summary{cursor:pointer;font-weight:600}.trouble ol{margin:8px 0 0;padding-left:22px;color:var(--muted)}.trouble li{margin-bottom:5px}
.prose p{margin:0 0 10px;color:var(--muted)}.prose p:last-child{margin:0}.prose h3{margin:14px 0 6px;font-size:16px}
.kbwrap{overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:4px}
.kb{display:grid;gap:5px;min-width:760px;user-select:none}
.kbrow{display:flex;gap:5px}
.key{flex:1 1 0;min-width:0;height:44px;border-radius:8px;border:1px solid var(--border);background:var(--surface-2);display:grid;place-items:center;font-size:12px;font-family:var(--mono);color:var(--muted);transition:background .05s}
.key.done{background:color-mix(in srgb,var(--good) 22%,var(--surface));color:var(--text);border-color:var(--good)}
.key.down{background:var(--accent);color:#fff;border-color:var(--accent)}
.key.gap{visibility:hidden}
.pad{height:240px;border-radius:14px;border:2px dashed var(--border);background:var(--surface-2);display:grid;place-items:center;text-align:center;color:var(--muted);touch-action:none;user-select:none;padding:12px}
.btns{display:flex;gap:8px;flex-wrap:wrap}
.mbtn{flex:1 1 90px;padding:14px 8px;border-radius:12px;border:1px solid var(--border);background:var(--surface-2);text-align:center;font-size:14px}
.mbtn b{display:block;font-size:22px;font-family:var(--mono)}
.mbtn.done{border-color:var(--good);background:color-mix(in srgb,var(--good) 18%,var(--surface))}.mbtn.down{background:var(--accent);color:#fff}
.swatches{display:flex;gap:8px;flex-wrap:wrap}.swatches button{width:46px;min-height:46px;padding:0;border-radius:12px}
#full{position:fixed;inset:0;z-index:5000;display:none;cursor:pointer}#full.on{display:block}
#full span{position:absolute;left:50%;bottom:24px;transform:translateX(-50%);background:rgba(0,0,0,.6);color:#fff;padding:8px 14px;border-radius:10px;font-size:14px;transition:opacity .6s}
input[type=range]{width:100%;accent-color:var(--accent);min-height:36px}
"""


def trouble(title, groups):
    out = "".join(f"<details><summary>{html.escape(t)}</summary><ol>" + "".join(f"<li>{s}</li>" for s in steps) + "</ol></details>" for t, steps in groups)
    return f'<div class="card trouble"><h2 style="font-size:18px;margin:0 0 14px">{html.escape(title)}</h2>{out}</div>'


def prose(*blocks):
    return '<div class="card prose">' + "".join(blocks) + "</div>"


def sinhala(text):
    return f'<div class="note si" lang="si"><b>සිංහලෙන්</b>{text}</div>'


PRIVACY = ("Is anything recorded or uploaded?", "No. The test runs inside your browser on your own device. Audio, video and key presses are not sent to any server, and nothing is stored after you close the page.")
PAGES = []

# ------------------------------------------------------------------ hub
PAGES.append(dict(
    slug="", app_name="Device Test", alt_names=["Online device test", "Hardware test online"],
    title="Device Test Online – Mic, Webcam, Speaker, Keyboard, Screen",
    description="Free online tests for your microphone, webcam, speakers, keyboard, mouse and screen. Check your hardware in seconds before a call. No download, nothing recorded.",
    h1="Test your mic, camera, keyboard and screen",
    intro="Six quick hardware checks that run in your browser. Use them before a video call, a remote support session or when something stops working. Nothing is installed and nothing is recorded.",
    features=["Microphone test with level meter and playback", "Webcam test with resolution and frame rate", "Left/right speaker test", "Keyboard tester with rollover and chatter detection", "Mouse button and scroll test", "Dead pixel screen test"],
    body="%%GRID%%",
    answer="To check your hardware online, open the test for the device, press Start and allow access if the browser asks. The mic test shows a live level and lets you hear a recording, the webcam test shows your picture with its resolution, the speaker test plays left and right tones, and the keyboard, mouse and screen tests show each key, button or pixel working.",
    steps=[("Pick a test", "Choose the device you want to check from the list above."), ("Allow access if asked", "The mic and webcam tests need your permission. The other tests need none."),
           ("Read the result", "Each test tells you in plain words whether the device works and what to try if it does not.")],
    steps_title="How to test your device online",
    extra="%%HUB_EXTRA%%",
    faq=[("Which devices can I test here?", "Microphone, webcam, speakers or headphones, keyboard, mouse and screen. Every test is free and works on Windows, macOS, Linux, Android, iPhone and iPad."),
         ("Do I need to install anything?", "No. The tests use features built into modern browsers such as Chrome, Edge, Firefox and Safari."),
         PRIVACY,
         ("Why test before a remote support session?", "A working microphone, camera and keyboard save time when someone connects to help you. If you use Veyndesk remote desktop, run these tests first.")],
))

# ------------------------------------------------------------------ mic
PAGES.append(dict(
    slug="mic-test/", app_name="Mic test", alt_names=["Microphone test", "Online mic check", "Test my microphone"],
    title="Mic Test – Check Your Microphone Online & Hear Yourself",
    description="Free online mic test. See your microphone level live, record a few seconds and play it back to hear yourself. Shows device name and settings. Nothing is uploaded.",
    h1="Mic test",
    intro="Press Start and speak. You will see the level move if your microphone works, and you can record a short clip to hear how you sound.",
    features=["Live level meter and waveform", "Record and play back", "Microphone picker", "Device name, sample rate, channels, noise suppression"],
    body="""
<div class="grid2">
  <div class="card">
    <div class="row"><button class="primary big-btn" id="start">🎤 Start mic test</button><button id="stop" disabled>Stop</button></div>
    <p class="err" id="err" role="alert"></p>
    <div style="margin-top:14px"><div class="label" style="margin-bottom:6px">Level</div><div class="meter" aria-hidden="true"><i id="lvl"></i><u id="peak"></u></div></div>
    <canvas class="wave" id="wave" width="600" height="110" style="margin-top:12px" aria-label="Microphone waveform"></canvas>
    <label class="field" style="margin-top:12px">Microphone<select id="dev" disabled><option>Start the test to list microphones</option></select></label>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite"><div class="k">Result</div><div class="verdict" id="verdict">Not started</div><p class="sub" id="vsub">Press Start and say a few words.</p>
      <div class="row"><button class="big-btn" id="rec" disabled>⏺ Record 5 seconds</button><button class="big-btn hidden" id="dl">⬇ Save</button></div>
      <audio id="play" controls class="hidden" style="width:100%;margin-top:12px"></audio></div>
    <div class="card"><div class="card-h"><h2>Your microphone</h2></div><div class="lines" id="info"><div><span>Status</span><b>Waiting</b></div></div></div>
  </div>
</div>""",
    js=r"""
const { $, lines, mediaError, fillDevices, download, toast } = DT;
let stream, ctx, an, raf, peak = 0, peakT = 0, maxSeen = 0, heard = false, clipped = false, t0 = 0, blob = null;
const cv = $('wave'), g = cv.getContext('2d');
function css(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }
async function start(id) {
  stop(); $('err').textContent = '';
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: id ? { deviceId: { exact: id } } : true });
  } catch (e) { $('err').textContent = mediaError(e, 'microphone'); $('verdict').textContent = 'Could not start'; $('vsub').textContent = 'See the message on the left, then try again.'; return; }
  const tr = stream.getAudioTracks()[0], s = tr.getSettings ? tr.getSettings() : {};
  await fillDevices($('dev'), 'audioinput', s.deviceId);
  ctx = new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === 'suspended') await ctx.resume();
  an = ctx.createAnalyser(); an.fftSize = 2048; ctx.createMediaStreamSource(stream).connect(an);
  const onoff = (v) => v === undefined ? 'not reported' : v ? 'on' : 'off';
  lines($('info'), [['Device', tr.label || 'Microphone'], ['Sample rate', (s.sampleRate || ctx.sampleRate) + ' Hz'], ['Channels', s.channelCount ? (s.channelCount === 1 ? '1 (mono)' : s.channelCount + ' (stereo)') : 'not reported'],
    ['Echo cancellation', onoff(s.echoCancellation)], ['Noise suppression', onoff(s.noiseSuppression)], ['Auto gain', onoff(s.autoGainControl)], ['Muted by system', tr.muted ? 'yes' : 'no']]);
  $('start').disabled = true; $('stop').disabled = false; $('rec').disabled = !window.MediaRecorder;
  maxSeen = 0; heard = false; clipped = false; t0 = performance.now(); $('verdict').textContent = 'Listening…'; $('vsub').textContent = 'Say a few words at your normal voice.';
  const buf = new Float32Array(an.fftSize);
  (function draw() {
    raf = requestAnimationFrame(draw); an.getFloatTimeDomainData(buf);
    let sum = 0, mx = 0; for (let i = 0; i < buf.length; i++) { const a = Math.abs(buf[i]); sum += buf[i] * buf[i]; if (a > mx) mx = a; }
    const rms = Math.sqrt(sum / buf.length), db = 20 * Math.log10(rms || 1e-7), pct = Math.max(0, Math.min(100, (db + 60) / 60 * 100));
    $('lvl').style.width = pct + '%'; const now = performance.now();
    if (pct > peak || now - peakT > 1500) { peak = pct; peakT = now; $('peak').style.left = 'calc(' + pct + '% - 2px)'; }
    if (rms > maxSeen) maxSeen = rms; if (rms > 0.02) heard = true; if (mx > 0.98) clipped = true;
    g.clearRect(0, 0, cv.width, cv.height); g.strokeStyle = css('--accent') || '#2f6bff'; g.lineWidth = 2; g.beginPath();
    for (let x = 0; x < cv.width; x++) { const v = buf[Math.floor(x / cv.width * buf.length)]; const y = cv.height / 2 - v * cv.height / 2 * 0.95; x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    const el = (now - t0) / 1000;
    if (clipped) { $('verdict').innerHTML = '<span class="warn">Working, but too loud</span>'; $('vsub').textContent = 'The sound is clipping. Lower the input volume or move back from the mic.'; }
    else if (heard) { $('verdict').innerHTML = '<span class="good">✓ Your mic is working</span>'; $('vsub').textContent = maxSeen < 0.06 ? 'It is a little quiet. Move closer or raise the input volume.' : 'The level looks good. Record a clip to hear how you sound.'; }
    else if (el > 4) { $('verdict').innerHTML = '<span class="bad">No sound detected</span>'; $('vsub').textContent = maxSeen < 0.0005 ? 'The mic is sending silence. It may be muted or the wrong microphone is selected.' : 'Only very faint sound. Speak up, or choose another microphone below.'; }
  })();
}
function stop() { cancelAnimationFrame(raf); if (stream) stream.getTracks().forEach((t) => t.stop()); if (ctx) ctx.close().catch(() => {}); stream = ctx = null; $('start').disabled = false; $('stop').disabled = true; $('rec').disabled = true; $('lvl').style.width = '0'; }
$('start').addEventListener('click', () => start());
$('stop').addEventListener('click', () => { stop(); if (!heard) { $('verdict').textContent = 'Stopped'; } });
$('dev').addEventListener('change', () => start($('dev').value));
$('rec').addEventListener('click', () => {
  if (!stream) return; const chunks = []; const mr = new MediaRecorder(stream); let left = 5;
  mr.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  mr.onstop = () => { blob = new Blob(chunks, { type: mr.mimeType || 'audio/webm' }); const a = $('play'); a.src = URL.createObjectURL(blob); a.classList.remove('hidden'); $('dl').classList.remove('hidden'); $('rec').textContent = '⏺ Record again'; $('rec').disabled = !stream; a.play().catch(() => {}); };
  mr.start(); $('rec').disabled = true; $('rec').textContent = 'Recording… ' + left;
  const iv = setInterval(() => { left--; if (left <= 0) { clearInterval(iv); mr.state !== 'inactive' && mr.stop(); } else $('rec').textContent = 'Recording… ' + left; }, 1000);
});
$('dl').addEventListener('click', () => blob && download(blob, 'mic-test.' + (blob.type.includes('mp4') ? 'm4a' : blob.type.includes('ogg') ? 'ogg' : 'webm')));
if (navigator.mediaDevices) navigator.mediaDevices.addEventListener && navigator.mediaDevices.addEventListener('devicechange', () => stream && fillDevices($('dev'), 'audioinput', $('dev').value));
""",
    answer="To test your microphone online, press Start, allow microphone access and speak. If the level bar moves, your mic works. Record five seconds and play it back to hear yourself. If the bar stays flat, the mic is muted, blocked by a permission, or a different microphone is selected.",
    steps=[("Press “Start mic test”", "Your browser asks for permission once. Choose Allow."), ("Speak normally", "The bar and the wave move when sound reaches the microphone."),
           ("Record and listen", "Press Record, talk for five seconds and play it back to hear exactly what others hear.")],
    steps_title="How to test your microphone",
    extra="%%MIC_EXTRA%%",
    faq=[("How do I know if my mic is working?", "Press Start and talk. A moving level bar and the message “Your mic is working” mean the microphone is picking up your voice."),
         ("How can I hear myself?", "Press “Record 5 seconds”, speak, and the clip plays back automatically. This is what the other person hears on a call."),
         ("Why is my mic not working in the browser?", "The usual causes are a blocked permission, the wrong microphone selected, a mute switch on the headset, or another app using the mic. The troubleshooting steps on this page cover each one."),
         ("Why does the test say my mic is too quiet?", "The input volume is low or you are far from the microphone. Raise the input level in your sound settings and stay 10 to 20 cm from the mic."),
         ("Can I test AirPods or a Bluetooth headset?", "Yes. Connect it first, press Start, then pick it in the Microphone list if it is not already selected."),
         ("Does this mic test record my voice?", "Only if you press Record, and the clip stays in your browser. It is never uploaded, and it disappears when you close the page.")],
))

# ------------------------------------------------------------------ webcam
PAGES.append(dict(
    slug="webcam-test/", app_name="Webcam test", alt_names=["Camera test online", "Test my webcam"],
    title="Webcam Test – Check Your Camera Online (Resolution & FPS)",
    description="Free online webcam test. See your camera picture, resolution and frame rate, switch cameras and take a snapshot. Works on laptops and phones. Nothing is uploaded.",
    h1="Webcam test",
    intro="Press Start to see yourself. The test shows your camera's resolution and frame rate so you know how you will look on a call.",
    features=["Live camera preview", "Resolution, frame rate and aspect ratio", "Camera picker and mirror view", "Snapshot download"],
    body="""
<div class="grid2">
  <div class="card">
    <video class="cam mirror" id="vid" autoplay playsinline muted></video>
    <div class="row" style="margin-top:12px"><button class="primary big-btn" id="start">📷 Start webcam test</button><button id="stop" disabled>Stop</button><button id="snap" disabled>Take photo</button></div>
    <p class="err" id="err" role="alert"></p>
    <label class="field" style="margin-top:12px">Camera<select id="dev" disabled><option>Start the test to list cameras</option></select></label>
    <label class="row" style="margin-top:10px;font-size:15px"><input type="checkbox" id="mir" checked style="width:20px;height:20px"> Mirror view</label>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite"><div class="k">Result</div><div class="verdict" id="verdict">Not started</div><p class="sub" id="vsub">Press Start and allow camera access.</p></div>
    <div class="card"><div class="card-h"><h2>Your camera</h2></div><div class="lines" id="info"><div><span>Status</span><b>Waiting</b></div></div></div>
  </div>
</div>""",
    js=r"""
const { $, lines, mediaError, fillDevices, download } = DT;
let stream, timer; const v = $('vid');
async function start(id) {
  stop(); $('err').textContent = '';
  try { stream = await navigator.mediaDevices.getUserMedia({ video: id ? { deviceId: { exact: id }, width: { ideal: 1920 }, height: { ideal: 1080 } } : { width: { ideal: 1920 }, height: { ideal: 1080 } } }); }
  catch (e) { $('err').textContent = mediaError(e, 'camera'); $('verdict').textContent = 'Could not start'; $('vsub').textContent = 'See the message on the left, then try again.'; return; }
  v.srcObject = stream; await v.play().catch(() => {});
  const tr = stream.getVideoTracks()[0], s = tr.getSettings ? tr.getSettings() : {};
  await fillDevices($('dev'), 'videoinput', s.deviceId);
  $('start').disabled = true; $('stop').disabled = false; $('snap').disabled = false;
  let frames = 0, last = performance.now(), fps = 0, dark = false;
  const count = () => { frames++; if (stream && v.requestVideoFrameCallback) v.requestVideoFrameCallback(count); };
  if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(count);
  const c = document.createElement('canvas'); c.width = 32; c.height = 18; const g = c.getContext('2d', { willReadFrequently: true });
  timer = setInterval(() => {
    const now = performance.now(); fps = v.requestVideoFrameCallback ? Math.round(frames * 1000 / (now - last)) : Math.round(s.frameRate || 0); frames = 0; last = now;
    const w = v.videoWidth, h = v.videoHeight; if (!w) return;
    try { g.drawImage(v, 0, 0, 32, 18); const d = g.getImageData(0, 0, 32, 18).data; let sum = 0; for (let i = 0; i < d.length; i += 4) sum += d[i] + d[i + 1] + d[i + 2]; dark = sum / (d.length / 4 * 3) < 12; } catch {}
    const gcd = (a, b) => b ? gcd(b, a % b) : a, k = gcd(w, h), mp = (w * h / 1e6).toFixed(1);
    const name = h >= 2160 ? '4K' : h >= 1440 ? '1440p' : h >= 1080 ? '1080p Full HD' : h >= 720 ? '720p HD' : h >= 480 ? '480p' : 'low resolution';
    lines($('info'), [['Device', tr.label || 'Camera'], ['Resolution', w + ' × ' + h + ' (' + name + ')'], ['Megapixels', mp + ' MP'], ['Frame rate', fps ? fps + ' fps' : 'measuring…'], ['Aspect ratio', (w / k) + ':' + (h / k)], ['Facing', s.facingMode || 'not reported']]);
    if (dark) { $('verdict').innerHTML = '<span class="warn">Camera is on, but the picture is black</span>'; $('vsub').textContent = 'Check for a privacy shutter or cover over the lens, or a camera-off key on the keyboard.'; }
    else { $('verdict').innerHTML = '<span class="good">✓ Your webcam is working</span>'; $('vsub').textContent = name + (fps ? ' at ' + fps + ' fps' : '') + (h < 720 ? '. The picture is low resolution; a call may look soft.' : fps && fps < 20 ? '. The frame rate is low; add more light to the room.' : '. Good for video calls.'); }
  }, 1000);
}
function stop() { clearInterval(timer); if (stream) stream.getTracks().forEach((t) => t.stop()); stream = null; v.srcObject = null; $('start').disabled = false; $('stop').disabled = true; $('snap').disabled = true; }
$('start').addEventListener('click', () => start()); $('stop').addEventListener('click', () => { stop(); $('verdict').textContent = 'Stopped'; $('vsub').textContent = ''; });
$('dev').addEventListener('change', () => start($('dev').value));
$('mir').addEventListener('change', () => v.classList.toggle('mirror', $('mir').checked));
$('snap').addEventListener('click', () => { const c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight; const g = c.getContext('2d'); if ($('mir').checked) { g.translate(c.width, 0); g.scale(-1, 1); } g.drawImage(v, 0, 0); c.toBlob((b) => b && download(b, 'webcam-test.jpg'), 'image/jpeg', 0.92); });
""",
    answer="To test your webcam online, press Start and allow camera access. If you see yourself, the camera works. The test also shows the resolution, such as 1280 × 720 (720p HD), and the frame rate. A black picture usually means a privacy shutter is closed or another app is using the camera.",
    steps=[("Press “Start webcam test”", "Allow camera access when your browser asks."), ("Check the picture", "You should see yourself within a second or two."), ("Read the details", "Resolution and frame rate tell you how sharp and smooth you will look on a call.")],
    steps_title="How to test your webcam",
    extra="%%CAM_EXTRA%%",
    faq=[("How do I check if my webcam is working?", "Press Start and allow access. If your picture appears and the result says the webcam is working, the camera is fine."),
         ("Why is my webcam showing a black screen?", "Most often a privacy shutter covers the lens, the camera is switched off with a keyboard key, or another app such as Zoom or Teams is using it. Close other apps and check the shutter."),
         ("What resolution is my webcam?", "The test shows it under “Your camera”. 1280 × 720 is HD, 1920 × 1080 is Full HD. The browser reports the best mode the camera offers up to 1080p."),
         ("What is a good frame rate for video calls?", "30 fps looks smooth. Below 20 fps the picture looks choppy, which usually happens in a dark room because the camera slows down to gather light."),
         ("Can I test my phone camera?", "Yes. Open this page on the phone, press Start, and use the Camera list to switch between the front and back cameras."),
         ("Is my camera picture uploaded?", "No. The video stays on your device. Photos you take are saved only to your own downloads.")],
))

# ------------------------------------------------------------------ speaker
PAGES.append(dict(
    slug="speaker-test/", app_name="Speaker test", alt_names=["Left right speaker test", "Headphone test", "Sound test online"],
    title="Speaker Test – Left & Right Sound Check for Speakers & Headphones",
    description="Free online speaker test. Play a tone in the left, right or both speakers to check stereo, balance and wiring on speakers, headphones and earbuds. No download.",
    h1="Speaker test (left / right)",
    intro="Play a test tone in the left or right channel to check that both speakers or earbuds work and are the right way round.",
    features=["Left, right and both-channel tones", "Adjustable pitch and volume", "Frequency sweep from 20 Hz to 16 kHz"],
    body="""
<div class="grid2">
  <div class="card stack">
    <div class="btns"><button class="big-btn grow" id="left">◀ Left</button><button class="big-btn grow primary" id="both">Both</button><button class="big-btn grow" id="right">Right ▶</button></div>
    <div class="row"><button class="grow" id="sweep">Play sweep (20 Hz – 16 kHz)</button><button class="grow" id="stopBtn">Stop</button></div>
    <label class="field">Tone pitch: <span id="fv">440 Hz</span><input type="range" id="freq" min="60" max="4000" value="440"></label>
    <label class="field">Volume: <span id="vv">30%</span><input type="range" id="vol" min="0" max="100" value="30"></label>
    <p class="msg">Start at a low volume, especially with headphones.</p>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite"><div class="k">Now playing</div><div class="verdict" id="verdict">Nothing yet</div><p class="sub" id="vsub">Press Left, Right or Both.</p></div>
    <div class="card"><div class="card-h"><h2>What should you hear?</h2></div><div class="lines">
      <div><span>Left</span><b>Sound only from the left side</b></div><div><span>Right</span><b>Sound only from the right side</b></div>
      <div><span>Both</span><b>Sound centred between the two</b></div><div><span>Sweep</span><b>A tone rising smoothly, no buzzing</b></div></div></div>
  </div>
</div>""",
    js=r"""
const { $ } = DT; let ctx, osc, gain, pan, sweeping;
function ensure() { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); gain = ctx.createGain(); pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null; if (pan) { pan.connect(gain); } gain.connect(ctx.destination); } if (ctx.state === 'suspended') ctx.resume(); gain.gain.value = $('vol').value / 100 * 0.5; }
function stop() { clearTimeout(sweeping); if (osc) { try { osc.stop(); } catch {} osc.disconnect(); osc = null; } $('verdict').textContent = 'Stopped'; $('vsub').textContent = 'Press Left, Right or Both.'; }
function play(p, label) { ensure(); if (osc) { try { osc.stop(); } catch {} osc.disconnect(); } clearTimeout(sweeping);
  osc = ctx.createOscillator(); osc.type = 'sine'; osc.frequency.value = +$('freq').value; osc.connect(pan || gain); if (pan) pan.pan.value = p; osc.start();
  $('verdict').textContent = label; $('vsub').textContent = p < 0 ? 'You should hear this only on the left.' : p > 0 ? 'You should hear this only on the right.' : 'You should hear this in the middle.' + (pan ? '' : ' (This browser cannot separate left and right.)'); }
$('left').addEventListener('click', () => play(-1, '◀ Left speaker')); $('right').addEventListener('click', () => play(1, 'Right speaker ▶')); $('both').addEventListener('click', () => play(0, 'Both speakers'));
$('stopBtn').addEventListener('click', stop);
$('freq').addEventListener('input', () => { $('fv').textContent = $('freq').value + ' Hz'; if (osc && !sweeping) osc.frequency.value = +$('freq').value; });
$('vol').addEventListener('input', () => { $('vv').textContent = $('vol').value + '%'; if (gain) gain.gain.value = $('vol').value / 100 * 0.5; });
$('sweep').addEventListener('click', () => { play(0, 'Sweep 20 Hz → 16 kHz'); const t = ctx.currentTime; osc.frequency.setValueAtTime(20, t); osc.frequency.exponentialRampToValueAtTime(16000, t + 10); $('vsub').textContent = 'Listen for rattles, buzzing or gaps as the tone rises.'; sweeping = setTimeout(() => { sweeping = 0; stop(); }, 10200); });
""",
    answer="To test left and right speakers, press Left and check that sound comes only from the left side, then press Right. If the sides are swapped, the speaker cables or earbuds are reversed. If one side is silent, check the balance setting and the cable. The sweep plays 20 Hz to 16 kHz to reveal rattles or missing bass.",
    steps=[("Turn the volume down", "Start low, especially on headphones."), ("Press Left, then Right", "Each tone should come from one side only."), ("Play the sweep", "Listen for buzzing, rattles or sudden drops in loudness.")],
    steps_title="How to test your speakers or headphones",
    extra="%%SPK_EXTRA%%",
    faq=[("How do I know which speaker is left and right?", "Press Left. The speaker or earbud that plays is your left channel. If it is on your right-hand side, swap the speakers or earbuds."),
         ("Why does sound come from only one side?", "Check the balance slider in your sound settings, push the plug in fully, and try another cable. On Bluetooth earbuds, re-pair them or check that mono audio is switched off."),
         ("Why do I hear both speakers when I press Left?", "Mono audio is switched on in your accessibility settings, or the speakers are a single mono unit such as most phone and laptop speakers placed close together."),
         ("What does the frequency sweep test?", "It plays every pitch from deep bass to high treble. Small speakers go quiet at the low end, and a damaged speaker buzzes or rattles at certain pitches."),
         ("No sound at all. What should I check?", "The volume and mute key, the output device selected in your sound settings, and the site-mute icon on the browser tab.")],
))

# ------------------------------------------------------------------ keyboard
ROWS = [
    [("Escape", "Esc"), ("", ""), ("F1", "F1"), ("F2", "F2"), ("F3", "F3"), ("F4", "F4"), ("F5", "F5"), ("F6", "F6"), ("F7", "F7"), ("F8", "F8"), ("F9", "F9"), ("F10", "F10"), ("F11", "F11"), ("F12", "F12"), ("PrintScreen", "PrtSc"), ("ScrollLock", "ScrLk"), ("Pause", "Pause")],
    [("Backquote", "`"), ("Digit1", "1"), ("Digit2", "2"), ("Digit3", "3"), ("Digit4", "4"), ("Digit5", "5"), ("Digit6", "6"), ("Digit7", "7"), ("Digit8", "8"), ("Digit9", "9"), ("Digit0", "0"), ("Minus", "-"), ("Equal", "="), ("Backspace", "Bksp", 2), ("Insert", "Ins"), ("Home", "Home"), ("PageUp", "PgUp")],
    [("Tab", "Tab", 1.5), ("KeyQ", "Q"), ("KeyW", "W"), ("KeyE", "E"), ("KeyR", "R"), ("KeyT", "T"), ("KeyY", "Y"), ("KeyU", "U"), ("KeyI", "I"), ("KeyO", "O"), ("KeyP", "P"), ("BracketLeft", "["), ("BracketRight", "]"), ("Backslash", "\\", 1.5), ("Delete", "Del"), ("End", "End"), ("PageDown", "PgDn")],
    [("CapsLock", "Caps", 1.8), ("KeyA", "A"), ("KeyS", "S"), ("KeyD", "D"), ("KeyF", "F"), ("KeyG", "G"), ("KeyH", "H"), ("KeyJ", "J"), ("KeyK", "K"), ("KeyL", "L"), ("Semicolon", ";"), ("Quote", "'"), ("Enter", "Enter", 2.2), ("", ""), ("", ""), ("", "")],
    [("ShiftLeft", "Shift", 2.3), ("KeyZ", "Z"), ("KeyX", "X"), ("KeyC", "C"), ("KeyV", "V"), ("KeyB", "B"), ("KeyN", "N"), ("KeyM", "M"), ("Comma", ","), ("Period", "."), ("Slash", "/"), ("ShiftRight", "Shift", 2.7), ("", ""), ("ArrowUp", "↑"), ("", "")],
    [("ControlLeft", "Ctrl", 1.3), ("MetaLeft", "Win", 1.3), ("AltLeft", "Alt", 1.3), ("Space", "Space", 6), ("AltRight", "Alt", 1.3), ("MetaRight", "Win", 1.3), ("ContextMenu", "Menu", 1.3), ("ControlRight", "Ctrl", 1.3), ("ArrowLeft", "←"), ("ArrowDown", "↓"), ("ArrowRight", "→")],
]
KB = '<div class="kbwrap"><div class="kb" id="kb">' + "".join(
    '<div class="kbrow">' + "".join(
        (f'<div class="key gap" style="flex-grow:{k[2] if len(k) > 2 else 1}"></div>' if not k[0] else
         f'<div class="key" data-code="{k[0]}" style="flex-grow:{k[2] if len(k) > 2 else 1}">{html.escape(k[1])}</div>') for k in row) + "</div>" for row in ROWS) + "</div></div>"
NKEYS = sum(1 for r in ROWS for k in r if k[0])
PAGES.append(dict(
    slug="keyboard-test/", app_name="Keyboard test", alt_names=["Keyboard tester", "Key test online", "Keyboard checker"],
    title="Keyboard Test – Check Every Key Online (Free Keyboard Tester)",
    description="Free online keyboard tester. Press each key to see it light up and find dead, stuck or double-typing keys. Shows key codes, rollover and chatter. No download.",
    h1="Keyboard test",
    intro="Press every key on your keyboard. Working keys turn green. Keys that stay grey are not reaching the computer.",
    features=["Full on-screen keyboard that lights each key", "Key rollover (keys held at once) counter", "Double-typing (chatter) detection", "Key, code and location readout", "Press history"],
    body=f"""
<div class="stack">
  <div class="card" style="padding:12px">{KB}
    <div class="row" style="margin-top:12px"><button id="reset">Reset</button><span class="muted" id="count" style="font-size:14.5px">0 of {NKEYS} keys tested</span></div>
    <p class="msg">The test captures keys such as Tab, F5 and Space so they do not act on the page. Some keys (Fn, power, and shortcuts like the Windows key on some systems) are handled by the computer and cannot be seen by any website.</p>
  </div>
  <div class="grid2">
    <div class="result" aria-live="polite"><div class="k">Last key</div><div class="verdict" id="verdict">Press any key</div><p class="sub" id="vsub">Use a physical keyboard. On a phone, connect one by USB or Bluetooth.</p></div>
    <div class="card"><div class="lines" id="info"><div><span>Keys tested</span><b>0 of {NKEYS}</b></div><div><span>Most keys held at once</span><b>0</b></div><div><span>Double-typing (chatter)</span><b>none seen</b></div></div>
      <div class="label" style="margin:12px 0 6px">History</div><div id="hist" style="font-family:var(--mono);font-size:13.5px;color:var(--muted);min-height:1.5em;overflow-wrap:anywhere"></div></div>
  </div>
</div>""",
    js=r"""
const { $, lines } = DT; const TOTAL = %%NKEYS%%;
const done = new Set(), down = new Set(), lastUp = {}, chatter = {}; let maxDown = 0, hist = [];
const el = (code) => document.querySelector('.key[data-code="' + code + '"]');
const ALIAS = { NumpadEnter: 'Enter', OSLeft: 'MetaLeft', OSRight: 'MetaRight', IntlBackslash: 'Backslash' };
function render() {
  const bad = Object.keys(chatter);
  lines($('info'), [['Keys tested', done.size + ' of ' + TOTAL], ['Most keys held at once', String(maxDown)], ['Double-typing (chatter)', bad.length ? bad.join(', ') : 'none seen']]);
  $('count').textContent = done.size + ' of ' + TOTAL + ' keys tested' + (done.size >= TOTAL ? ' ✓ all keys work' : '');
  $('hist').textContent = hist.slice(-24).join('  ');
}
addEventListener('keydown', (e) => {
  if (e.target.closest && e.target.closest('input,textarea,select')) return;
  e.preventDefault(); const code = ALIAS[e.code] || e.code, k = el(code);
  if (!e.repeat) { const now = performance.now(); if (lastUp[code] && now - lastUp[code] < 25) chatter[code] = 1; down.add(code); if (down.size > maxDown) maxDown = down.size; hist.push(e.key === ' ' ? 'Space' : e.key); }
  if (k) { k.classList.add('down', 'done'); done.add(code); }
  const loc = ['', ' (left)', ' (right)', ' (numpad)'][e.location] || '';
  $('verdict').textContent = (e.key === ' ' ? 'Space' : e.key) + loc;
  $('vsub').textContent = 'code: ' + e.code + ' · key: ' + (e.key === ' ' ? '" "' : e.key) + (e.repeat ? ' · repeating' : '') + (k ? '' : ' · not on this layout picture, but it works');
  render();
}, { capture: true });
addEventListener('keyup', (e) => { const code = ALIAS[e.code] || e.code; lastUp[code] = performance.now(); down.delete(code); const k = el(code); if (k) k.classList.remove('down'); if (e.code === 'PrintScreen' && k) { k.classList.add('done'); done.add(code); render(); } }, { capture: true });
addEventListener('blur', () => { down.clear(); document.querySelectorAll('.key.down').forEach((k) => k.classList.remove('down')); });
$('reset').addEventListener('click', () => { done.clear(); down.clear(); maxDown = 0; hist = []; for (const k in chatter) delete chatter[k]; document.querySelectorAll('.key').forEach((k) => k.classList.remove('done', 'down')); $('verdict').textContent = 'Press any key'; $('vsub').textContent = ''; render(); $('reset').blur(); });
""".replace("%%NKEYS%%", str(NKEYS)),
    answer="To test a keyboard online, press each key and watch the on-screen keyboard. A key that turns green works. A key that stays grey is dead or blocked. If one press registers twice, the switch is chattering. Hold several keys together to see how many your keyboard can register at once, which is its rollover.",
    steps=[("Click on the page", "So the browser sends key presses to the test."), ("Press every key once", "Each working key turns green. The counter shows how many are left."), ("Check the problem keys", "Press a suspect key several times and watch for missed presses or double typing.")],
    steps_title="How to test your keyboard",
    extra="%%KB_EXTRA%%",
    faq=[("How do I test if all my keyboard keys are working?", "Press each key once. Working keys turn green on the picture, and the counter reaches the full number when every key has been seen."),
         ("Why does a key not light up when I press it?", "Either the key is faulty, or the system uses it before the browser sees it. Fn, power and media keys, and sometimes Print Screen or the Windows key, are handled by the computer itself."),
         ("What is key rollover or NKRO?", "Rollover is how many keys a keyboard can register at the same time. Hold down several keys and read “Most keys held at once”. Many office keyboards manage 2 to 6; gaming keyboards with NKRO register all of them."),
         ("What is keyboard ghosting?", "Ghosting is when holding some keys makes another key appear pressed, or blocks a key you really pressed. Hold three or four keys used in games, such as W, A and Space, and check that each one lights up."),
         ("What is key chatter?", "Chatter is one press registering as two or more. The test flags a key when it is released and pressed again within 25 milliseconds, faster than a finger can move."),
         ("Does it work with laptop, wireless and Bluetooth keyboards?", "Yes. Any keyboard connected to the device works. The picture shows a standard full-size layout, so some laptop keys will not appear, but the readout still shows them."),
         ("My keys type the wrong characters. Is the keyboard broken?", "Usually not. The keyboard language or layout setting is wrong. Compare the “code” (the physical key) with the “key” (the character) in the readout, then fix the layout in your system settings."),
         ("Are my key presses recorded?", "No. Key presses are shown on your screen only and are never sent anywhere. Do not type passwords into any test page all the same.")],
))

# ------------------------------------------------------------------ mouse
PAGES.append(dict(
    slug="mouse-test/", app_name="Mouse test", alt_names=["Mouse button test", "Double click test", "Scroll wheel test"],
    title="Mouse Test – Check Buttons, Double Click & Scroll Wheel Online",
    description="Free online mouse test. Check left, right, middle and side buttons, find accidental double clicks, test the scroll wheel and measure polling rate. No download.",
    h1="Mouse test",
    intro="Click, scroll and move inside the test area. Each button lights up when it works, and unwanted double clicks are counted.",
    features=["Left, right, middle, back and forward buttons", "Accidental double-click detection", "Scroll wheel up and down", "Polling rate estimate"],
    body="""
<div class="grid2">
  <div class="card stack">
    <div class="pad" id="pad">Click every mouse button here.<br>Scroll the wheel up and down.<br>Move the mouse quickly in circles.</div>
    <div class="btns">
      <div class="mbtn" data-b="0"><b id="c0">0</b>Left</div><div class="mbtn" data-b="1"><b id="c1">0</b>Middle</div><div class="mbtn" data-b="2"><b id="c2">0</b>Right</div>
      <div class="mbtn" data-b="3"><b id="c3">0</b>Back</div><div class="mbtn" data-b="4"><b id="c4">0</b>Forward</div></div>
    <div class="btns"><div class="mbtn" id="su"><b id="cu">0</b>Scroll up</div><div class="mbtn" id="sd"><b id="cd">0</b>Scroll down</div></div>
    <div class="row"><button id="reset">Reset</button></div>
  </div>
  <div class="stack">
    <div class="result" aria-live="polite"><div class="k">Result</div><div class="verdict" id="verdict">Waiting for a click</div><p class="sub" id="vsub">Use the test area on the left.</p></div>
    <div class="card"><div class="lines" id="info"></div></div>
  </div>
</div>""",
    js=r"""
const { $, lines } = DT; const pad = $('pad');
const cnt = [0, 0, 0, 0, 0], lastDown = {}, lastUpT = {}; let up = 0, dn = 0, fastest = null, bounce = 0, moves = 0, rate = 0, rateMax = 0, ptype = '';
const NAMES = ['Left', 'Middle', 'Right', 'Back', 'Forward'];
function render() {
  cnt.forEach((n, i) => { $('c' + i).textContent = n; }); $('cu').textContent = up; $('cd').textContent = dn;
  lines($('info'), [['Buttons seen', cnt.filter(Boolean).length + ' of 5'], ['Fastest double click', fastest ? Math.round(fastest) + ' ms' : '—'], ['Suspected bounce (under 40 ms)', String(bounce)],
    ['Scroll wheel', up && dn ? 'works both ways' : up || dn ? 'one direction seen' : 'not tested'], ['Polling rate (peak)', rateMax ? '~' + rateMax + ' Hz' : 'move the mouse fast'], ['Pointer type', ptype || '—']]);
}
pad.addEventListener('contextmenu', (e) => e.preventDefault());
pad.addEventListener('pointerdown', (e) => { e.preventDefault(); const b = e.button; if (b < 0 || b > 4) return; ptype = e.pointerType; const now = performance.now();
  if (lastDown[b]) { const gap = now - lastDown[b]; if (gap < 500 && (!fastest || gap < fastest)) fastest = gap; }
  if (lastUpT[b] && now - lastUpT[b] < 40) bounce++;
  lastDown[b] = now; cnt[b]++; const m = document.querySelector('.mbtn[data-b="' + b + '"]'); m.classList.add('done', 'down');
  $('verdict').innerHTML = bounce ? '<span class="warn">' + NAMES[b] + ' button: possible double-click fault</span>' : '<span class="good">✓ ' + NAMES[b] + ' button works</span>';
  $('vsub').textContent = bounce ? 'A second click arrived within 40 ms of release, faster than a finger. The switch may be wearing out.' : 'Try the other buttons and the scroll wheel.'; render(); });
addEventListener('pointerup', (e) => { lastUpT[e.button] = performance.now(); document.querySelectorAll('.mbtn.down').forEach((m) => m.classList.remove('down')); });
pad.addEventListener('mousedown', (e) => e.preventDefault()); pad.addEventListener('auxclick', (e) => e.preventDefault());
addEventListener('mouseup', (e) => { if (e.button === 3 || e.button === 4) e.preventDefault(); });
pad.addEventListener('wheel', (e) => { e.preventDefault(); if (e.deltaY < 0) { up++; $('su').classList.add('done'); } else if (e.deltaY > 0) { dn++; $('sd').classList.add('done'); } render(); }, { passive: false });
pad.addEventListener('pointermove', (e) => { moves += (e.getCoalescedEvents ? e.getCoalescedEvents().length || 1 : 1); });
setInterval(() => { rate = moves; moves = 0; if (rate > rateMax) { rateMax = rate; render(); } }, 1000);
$('reset').addEventListener('click', () => { cnt.fill(0); up = dn = bounce = rateMax = 0; fastest = null; for (const k in lastDown) delete lastDown[k]; document.querySelectorAll('.mbtn').forEach((m) => m.classList.remove('done')); $('verdict').textContent = 'Waiting for a click'; $('vsub').textContent = ''; render(); });
render();
""",
    answer="To test a mouse online, click each button inside the test area and scroll the wheel both ways. Each button lights up when the browser receives it. If a single click is counted twice within 40 milliseconds, the switch is bouncing, which is the usual cause of unwanted double clicks.",
    steps=[("Click inside the test area", "Press left, right, middle and any side buttons."), ("Scroll up and down", "Both directions should count steadily, without jumping backwards."), ("Move quickly in circles", "The polling rate shows how often the mouse reports its position.")],
    steps_title="How to test your mouse",
    extra="%%MOUSE_EXTRA%%",
    faq=[("How do I test if my mouse is double clicking?", "Click slowly, one click at a time, about 20 times. If “Suspected bounce” rises above zero, the mouse is sending extra clicks you did not make."),
         ("Why does my middle or side button not register?", "Some browsers reserve the back and forward buttons for navigation, and some mice need the maker's software to enable extra buttons. Try another browser before deciding the button is faulty."),
         ("What is polling rate?", "How many times a second the mouse reports its position. Office mice report about 125 times a second; gaming mice 500 to 1000 or more. The browser limits what it can measure, so treat the figure as a minimum."),
         ("My scroll wheel jumps up and down. Is it broken?", "A wheel that counts both directions when you roll one way has a worn or dusty encoder. Blowing air into the wheel gap often helps."),
         ("Can I test a laptop touchpad?", "Yes. Taps and clicks count as buttons, and two-finger scrolling counts as the wheel.")],
))

# ------------------------------------------------------------------ screen
PAGES.append(dict(
    slug="screen-test/", app_name="Screen and dead pixel test", alt_names=["Dead pixel test", "Stuck pixel test", "Monitor test online", "Screen resolution checker"],
    title="Dead Pixel Test – Check Your Screen Online (Monitor Test)",
    description="Free dead pixel test. Fill your screen with black, white, red, green and blue to find dead or stuck pixels, and see your resolution and refresh rate. No download.",
    h1="Screen & dead pixel test",
    intro="Fill the whole screen with one colour at a time. A dead pixel shows as a dot that stays black; a stuck pixel stays one colour.",
    features=["Full-screen solid colours", "Screen resolution, pixel ratio and colour depth", "Refresh rate measurement", "Works on monitors, laptops, phones and TVs"],
    body="""
<div class="grid2">
  <div class="card stack">
    <button class="primary big-btn block" id="go">🖥️ Start full-screen test</button>
    <div><div class="label" style="margin-bottom:8px">Or start with a colour</div><div class="swatches" id="sw"></div></div>
    <p class="msg">Click or tap to change colour. Press Esc or tap with two fingers to exit. Clean the screen first, so dust is not mistaken for a dead pixel.</p>
  </div>
  <div class="stack">
    <div class="result"><div class="k">Your screen</div><div class="verdict" id="verdict">—</div><p class="sub" id="vsub"></p></div>
    <div class="card"><div class="lines" id="info"></div></div>
  </div>
</div>
<div id="full"><span id="hint"></span></div>""",
    js=r"""
const { $, lines } = DT;
const COLORS = [['Black', '#000000'], ['White', '#ffffff'], ['Red', '#ff0000'], ['Green', '#00ff00'], ['Blue', '#0000ff'], ['Grey', '#808080'], ['Yellow', '#ffff00'], ['Magenta', '#ff00ff'], ['Cyan', '#00ffff']];
let idx = 0, hz = 0; const full = $('full');
$('sw').innerHTML = COLORS.map(([n, c], i) => '<button data-i="' + i + '" title="' + n + '" aria-label="' + n + '" style="background:' + c + '"></button>').join('');
function show(i) { idx = (i + COLORS.length) % COLORS.length; const [n, c] = COLORS[idx]; full.style.background = c; const h = $('hint'); h.textContent = n + ' · click for next · Esc to exit'; h.style.opacity = 1; clearTimeout(show.t); show.t = setTimeout(() => { h.style.opacity = 0; }, 1800); }
function open(i) { full.classList.add('on'); show(i); const r = full.requestFullscreen || full.webkitRequestFullscreen; if (r) { try { const p = r.call(full); p && p.catch && p.catch(() => {}); } catch {} } }
function close() { full.classList.remove('on'); if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); }
$('go').addEventListener('click', () => open(0));
$('sw').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) open(+b.dataset.i); });
full.addEventListener('click', () => show(idx + 1));
full.addEventListener('touchstart', (e) => { if (e.touches.length > 1) { e.preventDefault(); close(); } }, { passive: false });
addEventListener('keydown', (e) => { if (!full.classList.contains('on')) return; if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') show(idx - 1); else if (e.key === 'ArrowRight' || e.key === ' ') { e.preventDefault(); show(idx + 1); } });
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) full.classList.remove('on'); });
function info() {
  const d = devicePixelRatio || 1, w = Math.round(screen.width * d), h = Math.round(screen.height * d);
  const name = Math.min(w, h) >= 2160 ? '4K UHD' : Math.min(w, h) >= 1440 ? 'QHD 1440p' : Math.min(w, h) >= 1080 ? 'Full HD 1080p' : Math.min(w, h) >= 720 ? 'HD 720p' : '';
  $('verdict').textContent = w + ' × ' + h; $('vsub').textContent = [name, hz ? hz + ' Hz' : 'measuring refresh rate…'].filter(Boolean).join(' · ');
  lines($('info'), [['Resolution (physical pixels)', w + ' × ' + h], ['Resolution (CSS pixels)', screen.width + ' × ' + screen.height], ['Browser window', innerWidth + ' × ' + innerHeight], ['Pixel ratio (scaling)', d.toFixed(2).replace(/\.?0+$/, '') + '×'],
    ['Colour depth', screen.colorDepth + ' bit'], ['Refresh rate', hz ? '~' + hz + ' Hz' : 'measuring…'], ['Orientation', (screen.orientation && screen.orientation.type || (w >= h ? 'landscape' : 'portrait')).replace('-primary', '')], ['Touch points', String(navigator.maxTouchPoints || 0)]]);
}
(function measure() { let n = 0, t0 = 0; const samples = []; function f(t) { if (!t0) t0 = t; n++; if (t - t0 >= 1000) { samples.push(n * 1000 / (t - t0)); n = 0; t0 = t; const best = Math.max(...samples); const std = [60, 75, 90, 100, 120, 144, 165, 240, 360]; hz = std.reduce((a, b) => Math.abs(b - best) < Math.abs(a - best) ? b : a); info(); if (samples.length >= 3) return; } requestAnimationFrame(f); } requestAnimationFrame(f); })();
addEventListener('resize', info); info();
""",
    answer="To find dead pixels, clean the screen, open the full-screen test and look closely at each solid colour. A dead pixel is a tiny dot that stays black on every colour. A stuck pixel stays red, green, blue or white. Check on black for bright stuck pixels and on white for dark dead ones.",
    steps=[("Clean the screen", "Wipe it with a soft dry cloth so dust is not mistaken for a pixel fault."), ("Start the full-screen test", "Click to step through black, white, red, green and blue."), ("Look closely at each colour", "Scan the screen slowly from corner to corner for a dot that does not match.")],
    steps_title="How to check for dead pixels",
    extra="%%SCREEN_EXTRA%%",
    faq=[("What is the difference between a dead pixel and a stuck pixel?", "A dead pixel receives no power and stays black. A stuck pixel is always on, so it shows as a red, green, blue or white dot. Stuck pixels sometimes recover; dead pixels do not."),
         ("How do I check my screen resolution?", "This page shows it at the top right: the physical pixel count, such as 1920 × 1080, along with the scaling your system applies."),
         ("How do I check my monitor's refresh rate?", "The test measures how often your browser redraws the screen and shows the nearest standard rate, such as 60, 120 or 144 Hz. If it shows 60 on a faster monitor, raise the refresh rate in your display settings."),
         ("Can a stuck pixel be fixed?", "Sometimes. Flashing colours rapidly over the spot for several minutes can free a stuck pixel. A dead pixel cannot be repaired; check your warranty, as many makers replace screens with several faulty pixels."),
         ("Can I use this to test a phone or TV screen?", "Yes. Open the page on the device's browser and start the full-screen test. On a phone, tap to change colour and tap with two fingers to exit.")],
))


BROWSER_PERM = ("Chrome, Edge or Firefox: allow the site", ["Click the icon at the left of the address bar (a padlock or sliders icon).", "Find <b>{d}</b> and set it to <b>Allow</b>.", "Reload the page and press Start again."])


def perm(d):
    return (BROWSER_PERM[0], [s.replace("{d}", d) for s in BROWSER_PERM[1]])


EXTRAS = {
    "%%HUB_EXTRA%%": prose(
        "<h2 style='font-size:18px;margin:0 0 10px'>When to run a device test</h2>",
        "<p><b>Before a video call or interview.</b> Check the mic, camera and speakers a few minutes early, so you are not fixing settings while people wait.</p>",
        "<p><b>Before a remote support session.</b> If someone is going to connect to your computer with <a href='https://veyndesk.github.io/'>Veyndesk remote desktop</a>, a quick keyboard, mouse and screen check tells them what already works.</p>",
        "<p><b>When buying or selling a used laptop, phone or monitor.</b> The keyboard, dead pixel and speaker tests take two minutes and show faults a quick look would miss.</p>",
        "<p><b>When something suddenly stops working.</b> Each test tells you whether the fault is the device, a permission or a setting, and what to try next.</p>")
    + sinhala("ඔබේ මයික්‍රෆෝනය, වෙබ් කැමරාව, ස්පීකර්, කීබෝඩ්, මවුස් සහ තිරය නිවැරදිව වැඩ කරනවාදැයි බ්‍රවුසරයෙන්ම නොමිලේ පරීක්ෂා කරන්න. කිසිවක් ඉන්ස්ටෝල් කිරීමට අවශ්‍ය නැත, කිසිවක් පටිගත හෝ අප්ලෝඩ් වන්නේ නැත."),

    "%%MIC_EXTRA%%": trouble("Mic not working? Fix it by device", [
        perm("Microphone"),
        ("Windows 11", ["Open <b>Settings → Privacy &amp; security → Microphone</b>.", "Turn on <b>Microphone access</b> and <b>Let desktop apps access your microphone</b>.", "Open <b>Settings → System → Sound</b>. Under Input, choose your microphone and raise <b>Input volume</b>.", "Speak and watch the bar next to the microphone move."]),
        ("Windows 10", ["Open <b>Settings → Privacy → Microphone</b> and turn on <b>Allow apps to access your microphone</b>.", "Open <b>Settings → System → Sound</b>. Under Input, choose your device.", "Click <b>Device properties</b> and raise the volume."]),
        ("Mac (macOS)", ["Open <b>System Settings → Privacy &amp; Security → Microphone</b> and switch on your browser.", "Quit and reopen the browser.", "Open <b>System Settings → Sound → Input</b>, select the microphone and raise <b>Input volume</b>."]),
        ("Android", ["In Chrome, tap the icon at the left of the address bar, then <b>Permissions → Microphone → Allow</b>.", "If it is still blocked, open <b>Settings → Apps → Chrome → Permissions → Microphone</b> and choose <b>Allow only while using the app</b>."]),
        ("iPhone and iPad", ["Open <b>Settings → Apps → Safari</b> (on older iOS: Settings → Safari).", "Tap <b>Microphone</b> and choose <b>Ask</b> or <b>Allow</b>.", "Reload this page and tap Start."]),
        ("Linux", ["Open your sound settings and select the right device under <b>Input</b>.", "Check that the input is not muted and the level is above half.", "If you use PipeWire or PulseAudio, <code>pavucontrol</code> shows which app is using the microphone."]),
        ("Headset or USB microphone", ["Check the mute switch on the cable or the microphone itself.", "Push the plug in fully, or try another USB port.", "Pick the headset in the Microphone list above; the computer may still be using the built-in mic."]),
    ]) + prose("<h2 style='font-size:18px;margin:0 0 10px'>Reading the result</h2>",
               "<p><b>Your mic is working</b> means sound is reaching the browser at a healthy level. <b>No sound detected</b> with a completely flat line means the microphone is muted or the wrong device is selected. <b>Too loud</b> means the signal is clipping and will sound distorted to others.</p>",
               "<p>The details panel shows what your browser applies to the microphone. <b>Echo cancellation</b> and <b>noise suppression</b> are normally on for calls. <b>Sample rate</b> is usually 44,100 or 48,000 Hz; both are fine for speech.</p>")
    + sinhala("Start ඔබා මයික්‍රෆෝනයට අවසර දී කතා කරන්න. තීරුව සෙලවෙනවා නම් ඔබේ මයික් එක වැඩ කරයි. තත්පර 5ක් පටිගත කර නැවත අසා බැලිය හැක. කිසිවක් අප්ලෝඩ් වන්නේ නැත."),

    "%%CAM_EXTRA%%": trouble("Webcam not working? Fix it by device", [
        perm("Camera"),
        ("Windows 11 and 10", ["Open <b>Settings → Privacy &amp; security → Camera</b> (Windows 10: Settings → Privacy → Camera).", "Turn on <b>Camera access</b> and <b>Let desktop apps access your camera</b>.", "Close other apps that use the camera, such as Zoom, Teams or the Camera app.", "Look for a camera key (often F8 or F10 with a camera icon) or a sliding privacy shutter above the screen."]),
        ("Mac (macOS)", ["Open <b>System Settings → Privacy &amp; Security → Camera</b> and switch on your browser.", "Quit and reopen the browser.", "Close FaceTime, Photo Booth or any other app using the camera."]),
        ("Android", ["In Chrome, tap the icon at the left of the address bar, then <b>Permissions → Camera → Allow</b>.", "Or open <b>Settings → Apps → Chrome → Permissions → Camera</b>."]),
        ("iPhone and iPad", ["Open <b>Settings → Apps → Safari</b> (on older iOS: Settings → Safari).", "Tap <b>Camera</b> and choose <b>Ask</b> or <b>Allow</b>.", "Reload this page and tap Start."]),
        ("External USB webcam", ["Plug it directly into the computer, not through a hub.", "Choose it in the Camera list above.", "Try another USB port or cable."]),
    ]) + prose("<h2 style='font-size:18px;margin:0 0 10px'>Looking better on camera</h2>",
               "<p>Face a window or lamp. Light from the front raises the frame rate and removes grain. Put the camera at eye level, and wipe the lens: a smeared lens is the most common reason a good webcam looks soft.</p>")
    + sinhala("Start ඔබා කැමරාවට අවසර දෙන්න. ඔබේ රූපය පෙනෙනවා නම් වෙබ් කැමරාව වැඩ කරයි. Resolution සහ frame rate එකද පෙන්වයි. වීඩියෝව ඔබේ උපාංගයෙන් පිටතට යන්නේ නැත."),

    "%%SPK_EXTRA%%": trouble("No sound, or only one side? Fix it by device", [
        ("Windows 11 and 10", ["Click the speaker icon in the taskbar and check the volume and the selected output device.", "Open <b>Settings → System → Sound</b>, select the output and open its properties.", "Set <b>Left</b> and <b>Right</b> balance to the same level.", "Turn off <b>Mono audio</b> under Settings → Accessibility → Audio."]),
        ("Mac (macOS)", ["Open <b>System Settings → Sound → Output</b> and pick the right device.", "Move the <b>Balance</b> slider to the middle.", "Turn off <b>Play stereo audio as mono</b> under Accessibility → Audio."]),
        ("Android and iPhone", ["Raise the media volume, not the ring volume.", "Check <b>Accessibility → Audio</b> for a balance slider and a Mono audio switch.", "For Bluetooth earbuds, put both back in the case and reconnect."]),
        ("Browser tab is muted", ["Right-click the tab and choose <b>Unmute site</b>.", "Check that the page is not muted in your system volume mixer."]),
    ]) + sinhala("Left සහ Right බොත්තම් ඔබා ඔබේ ස්පීකර් හෝ හෙඩ්ෆෝන් දෙපැත්තම වැඩ කරනවාදැයි බලන්න. මුලින් ශබ්දය අඩු කර තබා ගන්න."),

    "%%KB_EXTRA%%": trouble("Keys not working or typing wrong? Try these", [
        ("A key does nothing", ["Press it several times here. If it never turns green, the key is not reaching the computer.", "Turn the keyboard over and tap it, or blow air between the keys to clear dust.", "For a wireless keyboard, change the batteries and move the receiver closer.", "Test with another keyboard to rule out a software problem."]),
        ("Keys type the wrong characters", ["Windows: open <b>Settings → Time &amp; language → Language &amp; region</b>, and check the keyboard layout under your language.", "Mac: open <b>System Settings → Keyboard → Input Sources</b>.", "Press <b>Win + Space</b> (Windows) or <b>Ctrl + Space</b> (Mac) to switch layouts.", "If numbers appear instead of letters on a laptop, turn off <b>Num Lock</b>."]),
        ("Keys are slow or ignored", ["Windows: open <b>Settings → Accessibility → Keyboard</b> and turn off <b>Filter keys</b> and <b>Sticky keys</b>.", "Mac: open <b>System Settings → Accessibility → Keyboard</b> and turn off <b>Slow Keys</b> and <b>Sticky Keys</b>."]),
        ("One press types two letters", ["Check “Double-typing (chatter)” above after pressing the key about 20 times.", "Clean around the key. On a mechanical keyboard, the switch can be replaced.", "Windows Filter keys with a short repeat delay can hide the fault until you replace the keyboard."]),
        ("Spilled liquid", ["Unplug the keyboard, or switch the laptop off at once.", "Turn it upside down and let it dry for at least 24 hours before testing."]),
    ]) + sinhala("ඔබේ කීබෝඩ් එකේ සෑම යතුරක්ම එක් වරක් ඔබන්න. වැඩ කරන යතුරු කොළ පාටින් පෙන්වයි. අළු පාටින් ඉතිරි වන යතුරු වැඩ කරන්නේ නැත."),

    "%%MOUSE_EXTRA%%": trouble("Mouse problems and fixes", [
        ("Double clicks when you click once", ["Confirm it here: click slowly and watch “Suspected bounce”.", "Windows: open <b>Settings → Bluetooth &amp; devices → Mouse → Additional mouse settings</b> and lower the double-click speed.", "A bouncing switch is wear, not a setting. Under warranty, ask for a replacement."]),
        ("Pointer jumps or freezes", ["Clean the sensor window underneath and use a plain, non-reflective surface.", "For a wireless mouse, replace the battery and plug the receiver into a front USB port.", "Move other wireless devices away from the receiver."]),
        ("Scroll wheel skips", ["Blow air into the gap around the wheel while turning it.", "Check the scroll setting: Windows <b>Settings → Bluetooth &amp; devices → Mouse</b>; Mac <b>System Settings → Mouse</b>."]),
    ]) + sinhala("පරීක්ෂණ කොටුව තුළ මවුස් එකේ සෑම බොත්තමක්ම ඔබා, scroll wheel එක උඩට සහ පහළට කරකවන්න. වැඩ කරන බොත්තම් කොළ පාටින් පෙන්වයි."),

    "%%SCREEN_EXTRA%%": prose(
        "<h2 style='font-size:18px;margin:0 0 10px'>What to look for on each colour</h2>",
        "<p><b>Black:</b> bright dots are stuck pixels. Also look for light leaking in at the edges (backlight bleed) in a dark room.</p>",
        "<p><b>White:</b> black dots are dead pixels. Look for yellow or grey patches too, which point to uneven backlighting.</p>",
        "<p><b>Red, green, blue:</b> a dot that stays dark on one colour has a dead sub-pixel. A pixel is made of three sub-pixels, one for each colour.</p>",
        "<p><b>Grey:</b> shows uneven brightness, dirty-screen effect and faint lines most clearly.</p>")
    + trouble("Checking a new or used screen", [
        ("Buying a used laptop, phone or monitor", ["Run the test on every colour before you pay.", "Check the corners and edges, where damage from pressure usually appears.", "Set brightness to maximum for the white test and to about half for the black test."]),
        ("Found a faulty pixel on a new screen", ["Take a close photo with the test colour showing.", "Check the maker's pixel policy; many replace a panel with a few faulty pixels, or a single bright one near the centre.", "Return it within the shop's return period if you can. That is usually easier than a warranty claim."]),
    ]) + sinhala("තිරය පිරිසිදු කර, full-screen පරීක්ෂණය ආරම්භ කරන්න. සෑම වර්ණයකදීම කළු හෝ එකම පාටින් පවතින කුඩා තිතක් තිබේදැයි බලන්න. එය dead හෝ stuck pixel එකකි."),
}


def main():
    global CSS
    CSS = CSS + EXTRA_CSS.replace("%", "%%")
    for p in PAGES:
        p["body"] = p["body"].replace("%%GRID%%", tools_grid("", 0, sister=False))
        for k, v in EXTRAS.items():
            if k in p.get("extra", ""):
                p["extra"] = p["extra"].replace(k, v)
        out = ROOT / p["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(p), encoding="utf-8")
        print("wrote", out.relative_to(ROOT.parent))
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{BASE}{p['slug']}</loc><lastmod>{UPDATED}</lastmod><priority>{'1.0' if not p['slug'] else '0.8'}</priority></url>\n" for p in PAGES) + "</urlset>\n", encoding="utf-8")
    (ROOT / "site.webmanifest").write_text(json.dumps({"name": "Device Test by Veyndesk", "short_name": "Device Test", "description": "Test your mic, webcam, speakers, keyboard, mouse and screen.",
        "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#0b0d12", "theme_color": "#2f6bff",
        "icons": [{"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}]}, indent=2), encoding="utf-8")
    print("wrote sitemap + manifest")


if __name__ == "__main__":
    main()
