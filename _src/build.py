#!/usr/bin/env python3
"""Build thoughtsinthevortex.com from _src/site.json.
Run from the repo root: python3 _src/build.py
Writes index.html, writeups/index.html, r/<slug>/index.html, r/<slug>/read/index.html,
foia/index.html, read/index.html, downloads/index.html, feedback/index.html,
feedback/admin/index.html, 404.html, _search-index.json, sitemap.xml, robots.txt, feed.xml.
PDFs live in files/, cover thumbnails in assets/covers/.
"""
import datetime
import hashlib
import html
import json
import os
import re as _re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, '_src', 'site.json'), encoding='utf-8'))
E = lambda x: html.escape(str(x), quote=True)
XML_E = lambda x: html.escape(str(x), quote=False)
DOMAIN = S['domain']
BASE_URL = 'https://' + DOMAIN


def clean_heading(raw_html):
  txt = _re.sub(r'<[^>]+>', '', str(raw_html))
  txt = html.unescape(txt)
  return _re.sub(r'\s+', ' ', txt).strip()


def trunc_words(text, limit=160):
  s = _re.sub(r'\s+', ' ', html.unescape(str(text))).strip()
  if len(s) <= limit:
    return s
  cut = s[:limit].rsplit(' ', 1)[0]
  if len(cut) < int(limit * 0.55):
    cut = s[:limit].rstrip()
  cut = cut.rstrip(' ,;:-—–/')
  return cut + '…'


def estimate_read_minutes(raw_html):
  txt = _re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw_html, flags=_re.S | _re.I)
  txt = _re.sub(r'<[^>]+>', ' ', txt)
  words = _re.findall(r'\b\w+\b', html.unescape(txt))
  return max(1, round(len(words) / 220))


def parse_rfc2822_date(date_str):
  months = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
    'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
  }
  m = _re.search(r'([A-Za-z]+)\s+(\d{4})', str(date_str))
  if m and m.group(1).lower() in months:
    d = datetime.date(int(m.group(2)), months[m.group(1).lower()], 1)
    return d.strftime('%a, %d %b %Y 00:00:00 +0000')
  return datetime.datetime.now(datetime.timezone.utc).strftime('%a, %d %b %Y 00:00:00 +0000')


CSS = r'''
/* ============================================================
   THOUGHTS IN THE VORTEX — B2 DUAL-THEME DESIGN SYSTEM
   Warm Archival Parchment (Light Default) <-> Ocean Slate (Dark)
   ============================================================ */
:root,
:root[data-theme="light"]{
  /* Core Surfaces */
  --bg:#fbf7ee;
  --paper:#fffdf8;
  --paper-alt:#f2ebdc;
  --bg-footer:#efe8d8;
  --bg-header:rgba(251,247,238,.94);
  --bg-banner:
    radial-gradient(circle at 22% 52%, rgba(110,166,164,.24) 0%, transparent 46%),
    radial-gradient(circle at 82% 20%, rgba(217,92,66,.08) 0%, transparent 42%),
    linear-gradient(180deg,#f3ece0 0%,#fbf7ee 100%);
  --banner-dots:rgba(24,52,59,.055);
  --bg-ledger:#f2ebdc;
  --bg-canvas-glow:radial-gradient(ellipse at 50% 0%, rgba(167,211,206,.16) 0%, transparent 52%);
  --bg-card:linear-gradient(135deg,#fffdf8 0%,#faf5e9 100%);
  --bg-tile:linear-gradient(160deg,#fffdf8 0%,#f8f2e4 100%);
  --bg-chip:#f4eee0;
  --bg-issue:#fffdf8;
  --bg-issue-hover:#ffffff;
  --bg-cover-frame:#f2ebdc;
  --bg-feedback:linear-gradient(90deg,#f5efe1,#efe8d7);
  --bg-pill:rgba(24,52,59,.055);
  --bg-pill-hover:rgba(47,74,76,.12);
  --bg-kbd:rgba(24,52,59,.1);
  --bg-mini-logo:radial-gradient(circle,#d9ece9 0%,#fbf7ee 100%);
  --bg-input:#ffffff;
  --bg-th:#f2ebdc;
  --bg-code:#efe8d3;
  --bg-hover:#f2ead6;
  --bg-nav-fade:#fbf7ee;

  /* Ink & Typography Colors */
  --ink:#232b2d;
  --text-title:#142d35;
  --text-body:#364143;
  --muted:#58696b;
  --text-nav:#2c464b;
  --teal:#1c474d;
  --teal2:#3c7276;
  --text-accent:#2b5e63;
  --text-accent-soft:#3d7377;

  /* Coral Primary & Archival Gold Interactive Accents */
  --coral:#c94e35;
  --coral-hi:#d95c42;
  --text-coral:#b1412a;
  --stamp-bg:rgba(201,78,53,.11);
  --stamp-border:rgba(201,78,53,.55);
  --stamp-text:#a53b25;

  --gold:#b68122;
  --gold-fill:#9c6b14;
  --gold-text:#8c5e0b;
  --gold-bg:#fef3c7;
  --gold-border:#c4912f;
  --gold-top:#b68122;
  --gold-badge-bg:rgba(196,145,47,.13);
  --gold-glow:0 10px 24px rgba(182,129,34,.16);

  /* Semantic Status Colors */
  --blue:#255b99;
  --red:#a82828;
  --green:#275c31;

  /* Borders & Depth */
  --line:#dcd3be;
  --line-strong:#c9bea4;
  --tile-top:#3c7276;
  --shadow-card:0 12px 30px rgba(24,44,50,.07);
  --shadow-cover:0 8px 20px rgba(24,44,50,.12);
  --shadow-hover:0 12px 26px rgba(24,44,50,.11);

  /* Custom Vortex "O" & Brain Glow */
  --o-ring:#142d35;
  --o-swirl-1:#2f6e73;
  --o-swirl-2:#589390;
  --o-dot:#c94e35;
  --brain-shadow-base:rgba(15,36,44,.34);
  --brain-glow-base:rgba(59,122,124,.14);
  --brain-glow-peak:rgba(59,122,124,.38);

  /* Font Stacks */
  --font-display:"Rokkitt",Georgia,serif;
  --font-ui:"Inter",system-ui,-apple-system,sans-serif;
  --font-serif:"Lora",Georgia,serif;
  --font-mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace;
  --play-state:running;
  color-scheme:light;
}

:root[data-theme="dark"]{
  --bg:#0a131c;
  --paper:#11202d;
  --paper-alt:#0d1924;
  --bg-footer:#070e16;
  --bg-header:rgba(10,19,28,.92);
  --bg-banner:
    radial-gradient(circle at 22% 52%, rgba(47,108,114,.36) 0%, transparent 48%),
    radial-gradient(circle at 80% 18%, rgba(217,92,66,.11) 0%, transparent 42%),
    linear-gradient(180deg,#0e1b26 0%,#0a131c 100%);
  --banner-dots:rgba(250,245,234,.038);
  --bg-ledger:#0d1924;
  --bg-canvas-glow:radial-gradient(ellipse at 50% 0%, rgba(47,74,76,.16) 0%, transparent 55%);
  --bg-card:linear-gradient(135deg,#132432 0%,#0f1d29 100%);
  --bg-tile:linear-gradient(160deg,#132533 0%,#0e1c27 100%);
  --bg-chip:rgba(8,17,25,.65);
  --bg-issue:#101e2a;
  --bg-issue-hover:#152837;
  --bg-cover-frame:#0a141d;
  --bg-feedback:linear-gradient(90deg, rgba(22,41,57,.72), rgba(16,30,42,.72));
  --bg-pill:rgba(255,255,255,.055);
  --bg-pill-hover:rgba(167,211,206,.14);
  --bg-kbd:rgba(0,0,0,.4);
  --bg-mini-logo:radial-gradient(circle,#17343f 0%,#0a151e 100%);
  --bg-input:#0d1924;
  --bg-th:#152635;
  --bg-code:#172a39;
  --bg-hover:#172b3b;
  --bg-nav-fade:#0a131c;

  --ink:#d7e5e7;
  --text-title:#faf5ea;
  --text-body:#c7d9dc;
  --muted:#8fa6b0;
  --text-nav:#bdd0d8;
  --teal:#a7d3ce;
  --teal2:#7cb3b0;
  --text-accent:#a7d3ce;
  --text-accent-soft:#6ba3a0;

  --coral:#d95c42;
  --coral-hi:#e66d53;
  --text-coral:#f4a28e;
  --stamp-bg:rgba(217,92,66,.18);
  --stamp-border:rgba(217,92,66,.72);
  --stamp-text:#f7ae9b;

  --gold:#d6a64a;
  --gold-fill:#b68122;
  --gold-text:#e5bc68;
  --gold-bg:rgba(214,166,74,.16);
  --gold-border:rgba(214,166,74,.68);
  --gold-top:#d6a64a;
  --gold-badge-bg:rgba(214,166,74,.14);
  --gold-glow:0 12px 28px rgba(214,166,74,.14), 0 8px 22px rgba(4,10,16,.42);

  --blue:#7cb7ff;
  --red:#f28b82;
  --green:#7ad197;

  --line:rgba(167,211,206,.16);
  --line-strong:rgba(167,211,206,.3);
  --tile-top:rgba(107,163,160,.48);
  --shadow-card:0 18px 42px rgba(4,10,16,.45);
  --shadow-cover:0 12px 28px rgba(0,0,0,.5);
  --shadow-hover:0 14px 30px rgba(4,10,16,.45);

  --o-ring:#faf5ea;
  --o-swirl-1:#a7d3ce;
  --o-swirl-2:#6ba3a0;
  --o-dot:#d95c42;
  --brain-shadow-base:rgba(5,12,18,.65);
  --brain-glow-base:rgba(167,211,206,.25);
  --brain-glow-peak:rgba(167,211,206,.66);
  color-scheme:dark;
}

:root[data-motion="paused"]{--play-state:paused}

*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.62 var(--font-serif);-webkit-font-smoothing:antialiased;overflow-x:clip;transition:background-color .22s ease,color .22s ease}
a{color:var(--text-accent);text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{color:var(--coral)}
:focus-visible{outline:3px solid var(--gold-top);outline-offset:2px;border-radius:3px}
.skip-link{position:absolute;left:-9999px;top:6px;z-index:2000;background:var(--coral);color:#fff;font-family:var(--font-ui);font-size:14px;font-weight:600;padding:10px 16px;border-radius:6px;text-decoration:none}
.skip-link:focus{left:12px}
.wrap{max-width:1100px;margin:0 auto;padding:0 24px}

/* ============================================================
   UNIFIED B2 STICKY HEADER WITH LAYERED MINI VORTEX + BRAIN LOGO
   ============================================================ */
header.top{position:sticky;top:0;z-index:60;background:var(--bg-header);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid var(--line);transition:background-color .25s ease,border-color .25s ease}
header.top .top-in{max-width:1260px;display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:66px;padding-top:8px;padding-bottom:8px}
header.top .top-row1{display:contents}
.brand{display:inline-flex;align-items:center;gap:11px;font-family:var(--font-display);font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--text-title);text-decoration:none;font-size:19px;white-space:nowrap;flex-shrink:0}
.brand:hover{color:var(--coral)}
.brand-logo-mini{position:relative;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:var(--bg-mini-logo);border:1px solid var(--line-strong);box-shadow:0 2px 8px rgba(10,22,30,.18);overflow:hidden;flex-shrink:0}
.brand-mini-vortex{position:absolute;inset:-2px;width:calc(100% + 4px);height:calc(100% + 4px);object-fit:contain;will-change:transform;animation:vortex-spin 38s linear infinite reverse;animation-play-state:var(--play-state)}
.brand-mini-brain{position:relative;z-index:2;width:58%;height:58%;object-fit:contain;filter:drop-shadow(0 1px 2px rgba(5,12,18,.55))}

.top-nav-wrap{display:contents}
nav.top-nav{display:flex;align-items:center;gap:13px;margin-left:auto}
nav.top-nav a{font-family:var(--font-ui);font-size:13px;font-weight:500;color:var(--text-nav);text-decoration:none;white-space:nowrap;padding:5px 0;border-bottom:2px solid transparent;transition:color .14s,border-color .14s}
nav.top-nav a:hover{color:var(--coral)}
nav.top-nav a[aria-current="page"]{color:var(--text-title);font-weight:600;border-bottom:2px solid var(--coral)}
.nav-more-cue{display:none}

.header-actions{order:3;display:inline-flex;align-items:center;gap:6px;flex-shrink:0}
.nav-pill{display:inline-flex;align-items:center;gap:5px;font-family:var(--font-ui);font-size:12.5px;font-weight:600;color:var(--text-title);background:var(--bg-pill);border:1px solid var(--line-strong);border-radius:8px;padding:6px 10px;cursor:pointer;white-space:nowrap;flex-shrink:0;transition:background .14s,border-color .14s,color .14s}
.nav-pill:hover{background:var(--bg-pill-hover);border-color:var(--text-accent)}
.nav-pill.theme-btn{border-color:var(--stamp-border);background:var(--stamp-bg);color:var(--stamp-text)}
.nav-pill.theme-btn:hover{background:var(--coral);color:#fff;border-color:var(--coral)}
.nav-pill kbd{font-family:var(--font-mono);font-size:11px;padding:1px 5px;border-radius:4px;background:var(--bg-kbd);color:var(--text-accent)}
.nav-pill svg{width:14px;height:14px;flex-shrink:0}

@keyframes vortex-spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes brain-pulse{
  0%,100%{transform:translateY(0) scale(1);filter:drop-shadow(0 8px 16px var(--brain-shadow-base)) drop-shadow(0 0 10px var(--brain-glow-base))}
  50%{transform:translateY(-5px) scale(1.045);filter:drop-shadow(0 14px 22px var(--brain-shadow-base)) drop-shadow(0 0 22px var(--brain-glow-peak))}
}

/* ============================================================
   SHARED TYPOGRAPHY, SECTION RULES & BUTTONS
   ============================================================ */
.kicker,.section-rule{font-family:var(--font-mono);font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--text-accent);font-weight:600;margin:30px 0 14px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.kicker:after,.section-rule:after{content:"";flex:1;min-width:40px;height:1px;background:linear-gradient(90deg,var(--line-strong),transparent)}
.prov-badge{font-family:var(--font-mono);font-size:10px;letter-spacing:.12em;text-transform:uppercase;font-weight:600;padding:3px 9px;border-radius:4px;background:var(--bg-chip);border:1px solid var(--line-strong);color:var(--muted);white-space:nowrap}
h1,h2,h3{font-family:var(--font-display);color:var(--text-title);font-weight:800;letter-spacing:.01em}
h1{font-size:clamp(30px,4.4vw,44px);line-height:1.08;margin:6px 0 6px}
.sub{font-style:italic;color:var(--text-accent);font-size:clamp(17px,2.2vw,20px);margin:0 0 12px}
.lede{font-size:16.5px;max-width:780px;color:var(--text-body)}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}
.btn{font-family:var(--font-ui);font-size:13.5px;font-weight:600;background:var(--coral);color:#fffdf9;text-decoration:none;padding:9px 17px;border-radius:7px;display:inline-flex;align-items:center;gap:6px;border:1px solid transparent;box-shadow:0 6px 16px rgba(201,78,53,.2);transition:background .14s,border-color .14s,color .14s,transform .14s}
.btn:hover{background:var(--coral-hi);color:#fff;transform:translateY(-1px)}
.btn.alt{background:var(--bg-pill);color:var(--text-title);border:1px solid var(--line-strong);box-shadow:none}
.btn.alt:hover{background:var(--bg-pill-hover);border-color:var(--text-accent);color:var(--text-title)}
.btn.gold-btn{background:var(--gold-badge-bg);color:var(--gold-text);border:1.5px solid var(--gold-border);box-shadow:none}
.btn.gold-btn:hover{background:var(--gold-top);color:#fff;border-color:var(--gold-top)}
.meta{font-family:var(--font-mono);font-size:11.5px;color:var(--muted);letter-spacing:.04em}
code{font-family:var(--font-mono);font-size:.88em;background:var(--bg-code);color:var(--text-title);padding:1px 6px;border-radius:4px}
.about{background:var(--bg-card);border:1px solid var(--line);border-radius:10px;padding:20px 24px;margin:10px 0 34px;font-size:15.5px;color:var(--text-body);box-shadow:var(--shadow-card)}
footer{background:var(--bg-footer);border-top:1px solid var(--line);padding:22px 0 32px;color:var(--muted);font-family:var(--font-ui);font-size:13.5px;transition:background-color .25s ease}
footer a{color:var(--text-accent)}
.foot-nav{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;margin-bottom:12px;padding-bottom:12px;border-bottom:1px dashed var(--line-strong);font-size:13px;font-weight:500}
.foot-nav a{color:var(--text-title);text-decoration:none}
.foot-nav a:hover{color:var(--coral);text-decoration:underline}
.foot-sep{color:var(--line-strong);user-select:none}
.foot-copy{line-height:1.55}
.crumb{font-family:var(--font-mono);font-size:12px;letter-spacing:.05em;margin:22px 0 6px;color:var(--muted)}
.crumb a{color:var(--text-accent);text-decoration:none}
.crumb a:hover{text-decoration:underline}

/* ============================================================
   HOME PAGE — B2 DUAL-THEME (GOLD INTERACTIVE)
   ============================================================ */
main.home-main{padding:0;max-width:none}
.masthead-banner{position:relative;background:var(--bg-banner);color:var(--text-title);overflow:hidden;padding:38px 0 42px;transition:background .28s ease}
.masthead-banner:after{content:"";position:absolute;inset:0;background-image:radial-gradient(var(--banner-dots) 1px,transparent 0);background-size:16px 16px;pointer-events:none}
.banner-grid{position:relative;z-index:2;display:grid;grid-template-columns:306px 1fr;gap:42px;align-items:center}
.banner-grid>*{min-width:0}
.emblem-stage{position:relative;width:300px;aspect-ratio:1/1;display:grid;place-items:center;margin:0 auto;user-select:none}
.emblem-vortex{position:absolute;inset:0;will-change:transform;animation:vortex-spin 34s linear infinite reverse;animation-play-state:var(--play-state)}
.emblem-vortex img{width:100%;height:100%;object-fit:contain;display:block;pointer-events:none}
.emblem-brain{position:relative;z-index:4;width:53%;height:53%;will-change:transform,filter;animation:brain-pulse 3.8s ease-in-out infinite;animation-play-state:var(--play-state)}
.emblem-brain img{width:100%;height:100%;object-fit:contain;display:block;pointer-events:none}

.stamp-line{display:flex;flex-wrap:wrap;align-items:center;gap:10px;font-family:var(--font-mono);font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--text-accent);margin-bottom:12px;font-weight:600}
.stamp-tag{background:var(--stamp-bg);border:1px solid var(--stamp-border);color:var(--stamp-text);padding:2px 8px;border-radius:3px;font-weight:600}
.masthead-h1{font-family:var(--font-display);font-size:clamp(46px,5.6vw,68px);font-weight:800;line-height:.94;text-transform:uppercase;letter-spacing:.03em;margin:0 0 14px;color:var(--text-title)}
.masthead-h1 .word-top{display:block;font-size:.44em;letter-spacing:.26em;color:var(--text-accent);margin-bottom:4px;font-weight:700}
.vortex-word{display:inline-flex;align-items:baseline;letter-spacing:.025em}
.vortex-o-glyph{display:inline-block;width:.66em;height:.66em;margin:0 .03em 0 .01em;transform:translateY(.055em);vertical-align:baseline;overflow:visible}
.vortex-o-ring{stroke:var(--o-ring);transition:stroke .25s ease}
.vortex-o-s1{stroke:var(--o-swirl-1);transition:stroke .25s ease}
.vortex-o-s2{stroke:var(--o-swirl-2);transition:stroke .25s ease}
.vortex-o-dot{fill:var(--o-dot);transition:fill .25s ease}
.vortex-o-swirl{transform-origin:50px 50px;animation:vortex-spin 24s linear infinite reverse;animation-play-state:var(--play-state)}

.masthead-lead{font-family:var(--font-serif);font-size:16.5px;line-height:1.62;color:var(--text-body);max-width:580px;margin:0 0 22px}
.banner-actions{display:flex;flex-wrap:wrap;gap:10px}

/* Telemetry Ledger Ribbon (Primary FBI Vault + Community & Partner) */
.ledger-bar{background:var(--bg-ledger);border-top:1px solid var(--line-strong);border-bottom:1px solid var(--line);padding:11px 0;transition:background-color .25s ease}
.ledger-stack{display:flex;flex-direction:column;gap:8px}
.ledger-inner{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 16px;font-family:var(--font-mono);font-size:12px;color:var(--muted)}
.ledger-sub{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;padding-top:8px;border-top:1px dashed var(--line-strong);font-family:var(--font-mono);font-size:12px;color:var(--muted)}
.ledger-badge{display:inline-flex;align-items:center;font-family:var(--font-mono);font-size:10px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;padding:2px 8px;border-radius:4px;background:var(--gold-badge-bg);border:1px solid var(--gold-border);color:var(--gold-text);white-space:nowrap}
.ledger-item{display:inline-flex;align-items:baseline;gap:6px}
.ledger-item:before{content:"◆";color:var(--coral);font-size:9px;transform:translateY(-1px)}
.ledger-sub .ledger-item:before{color:var(--gold-top)}
.ledger-item b{color:var(--text-title);font-size:13.5px;font-weight:600}

/* Home Main Canvas */
.home-canvas{background:var(--bg-canvas-glow),var(--bg);padding:38px 0 56px}
.home-canvas .section-rule:first-child{margin-top:0}

/* Spotlight Dossier Card */
.spotlight{position:relative;display:grid;grid-template-columns:225px 1fr;gap:28px;align-items:center;background:var(--bg-card);border:1px solid var(--line-strong);border-left:4px solid var(--coral);border-radius:12px;padding:24px 26px;box-shadow:var(--shadow-card);margin-bottom:38px}
.spotlight-cover{display:block;border-radius:7px;padding:5px;background:var(--bg-cover-frame);border:1px solid var(--line-strong);box-shadow:var(--shadow-cover)}
.spotlight-cover img{width:100%;height:auto;display:block;aspect-ratio:17/22;object-fit:cover;object-position:top;border-radius:4px}
.spotlight-kicker{display:inline-flex;align-items:center;gap:8px;font-family:var(--font-mono);font-size:11px;font-weight:600;letter-spacing:.15em;text-transform:uppercase;color:var(--text-coral);margin:0 0 6px}
.spotlight-kicker .dot{width:6px;height:6px;border-radius:50%;background:var(--coral)}
.spotlight h2{margin:0 0 5px;font-size:clamp(26px,3.2vw,35px);line-height:1.08}
.spotlight h2 a{text-decoration:none;color:var(--text-title)}
.spotlight h2 a:hover{color:var(--coral)}
.spotlight .spot-sub{font-style:italic;color:var(--text-accent);font-size:16px;margin:0 0 11px}
.spotlight p.spot-sum{margin:0 0 16px;font-size:15px;color:var(--text-body);line-height:1.62}
.evidence-chips{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:18px}
.ev-chip{background:var(--bg-chip);border:1px solid var(--line);border-top:2px solid var(--text-accent-soft);border-radius:7px;padding:9px 11px}
.ev-chip.red{border-top-color:var(--coral)}
.ev-chip.gold{border-top-color:var(--gold-top)}
.ev-chip b{display:block;font-family:var(--font-mono);font-size:11px;color:var(--text-title);margin-bottom:3px}
.ev-chip span{display:block;font-family:var(--font-ui);font-size:12px;line-height:1.38;color:var(--muted)}

/* Balanced 5+2 Archive Hub + Gold Interactive Convention */
.tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;margin-bottom:42px}
.tiles .tile{grid-column:span 2}
.tiles.tiles-primary{margin-bottom:28px}
.tiles.tiles-primary .tile:nth-child(4),
.tiles.tiles-primary .tile:nth-child(5){grid-column:span 3}
.tiles.tiles-community{margin-bottom:42px}
.tiles.tiles-community .tile{grid-column:span 3}
.tile{position:relative;display:flex;flex-direction:column;gap:9px;background:var(--bg-tile);color:var(--ink);text-decoration:none;border-radius:10px;padding:21px 20px 18px;border:1px solid var(--line);border-top:3px solid var(--tile-top);box-shadow:0 4px 14px rgba(10,22,30,.05);transition:transform .16s ease,border-color .16s ease,box-shadow .16s ease}
.tile:hover{transform:translateY(-3px);border-color:var(--line-strong);border-top-color:var(--coral);box-shadow:var(--shadow-hover);color:var(--ink)}
.tile.interactive{border:1.5px solid var(--gold-border);border-top:3px solid var(--gold-top);box-shadow:0 4px 16px rgba(196,145,47,.08)}
.tile.interactive:hover{border-color:var(--gold-top);border-top-color:var(--gold-top);box-shadow:var(--gold-glow)}
.tile-idx{display:flex;align-items:center;justify-content:space-between;gap:8px;font-family:var(--font-mono);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--text-accent-soft);font-weight:600}
.tile.interactive .tile-idx{color:var(--gold-text)}
.interactive-pill{font-size:9.5px;letter-spacing:.12em;padding:2px 7px;border-radius:999px;background:var(--gold-badge-bg);border:1px solid var(--gold-border);color:var(--gold-text);font-weight:600}
.tile .tk{font-family:var(--font-display);font-weight:800;font-size:25px;line-height:1.08;color:var(--text-title)}
.tile .td{font-size:14.5px;line-height:1.54;color:var(--text-body);flex:1}
.tile .tg{font-family:var(--font-mono);font-weight:600;font-size:12px;color:var(--text-accent);padding-top:3px}
.tile.interactive .tg{color:var(--gold-text)}

/* Published Issues Gallery Strip */
.cover-strip{display:grid;grid-template-columns:repeat(7,1fr);gap:12px;margin-bottom:34px}
.issue-card{background:var(--bg-issue);border:1px solid var(--line);border-radius:9px;padding:9px;text-decoration:none;color:var(--ink);display:flex;flex-direction:column;gap:8px;transition:transform .16s ease,border-color .16s ease,background .16s ease,box-shadow .16s ease}
.issue-card:hover{transform:translateY(-4px);border-color:var(--coral);background:var(--bg-issue-hover);box-shadow:var(--shadow-hover);color:var(--ink)}
.issue-head{display:flex;justify-content:space-between;font-family:var(--font-mono);font-size:10px;letter-spacing:.06em;color:var(--muted);text-transform:uppercase}
.issue-img-wrap{border-radius:4px;overflow:hidden;border:1px solid var(--line);background:var(--bg-cover-frame)}
.issue-card img{width:100%;aspect-ratio:17/22;object-fit:cover;object-position:top;display:block;transition:transform .24s ease}
.issue-card:hover img{transform:scale(1.03)}
.issue-title{font-family:var(--font-ui);font-size:12px;font-weight:600;color:var(--text-title);line-height:1.3}

/* Home Feedback Band */
.feedback-band{background:var(--bg-feedback);border:1px solid var(--line);border-radius:10px;padding:18px 22px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px}
.feedback-band p{margin:0;font-size:15px;color:var(--text-body)}
.feedback-band a{font-family:var(--font-mono);font-size:12.5px;font-weight:600;color:var(--text-accent);text-decoration:none;border:1px solid var(--line-strong);padding:7px 14px;border-radius:7px;transition:all .14s}
.feedback-band a:hover{background:var(--coral);color:#fff;border-color:var(--coral)}

/* ============================================================
   WRITE-UPS, CARDS & REPORT OVERVIEWS
   ============================================================ */
.feature{display:grid;grid-template-columns:250px 1fr;gap:26px;align-items:start;background:var(--bg-card);border:1px solid var(--line-strong);border-left:4px solid var(--coral);border-radius:10px;padding:24px;margin:10px 0 12px;box-shadow:var(--shadow-card)}
.feature-media{display:flex;flex-direction:column;gap:12px}
.cover-frame{display:block;border:1px solid var(--line-strong);border-radius:6px;padding:4px;overflow:hidden;background:var(--bg-cover-frame);box-shadow:var(--shadow-cover)}
.cover-frame img{width:100%;height:auto;display:block;aspect-ratio:17/22;object-fit:cover;object-position:top;border-radius:3px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:18px;margin:8px 0 18px}
.card{background:var(--bg-tile);border:1px solid var(--line);border-top:3px solid var(--tile-top);border-radius:10px;padding:16px;text-decoration:none;color:var(--ink);display:flex;flex-direction:column;gap:10px;transition:transform .15s,border-color .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);border-color:var(--line-strong);border-top-color:var(--coral);box-shadow:var(--shadow-hover);color:var(--ink)}
.card h2,.card h3{margin:2px 0 0;font-size:20px;line-height:1.18}
.card p{margin:0;font-size:14.5px;color:var(--text-body)}
.card .meta{margin-top:auto;padding-top:4px}
.card-cover{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top center;display:block;border:1px solid var(--line);border-radius:5px;background:var(--bg-cover-frame)}
.card .tcard{pointer-events:none;flex:1;display:flex;flex-direction:column}
.card .tcard .in{flex:1;display:flex;flex-direction:column}
.rp{display:grid;grid-template-columns:300px 1fr;align-items:start;gap:32px;margin:16px 0 34px}
.rp-side{display:flex;flex-direction:column;gap:14px}
.rp ul{padding-left:20px}
.rp li{margin-bottom:7px;color:var(--text-body)}
.rp h2{font-size:23px;margin:24px 0 8px}
.tcard{display:block;background:var(--bg-chip);border:1.5px solid var(--line-strong);border-radius:7px;padding:5px;text-decoration:none;color:var(--ink)}
.tcard .in{border:1px solid var(--line);border-radius:4px;padding:14px 13px;height:100%;background:var(--paper)}
.tcard .ser{font-family:var(--font-mono);font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--text-accent);font-weight:600;line-height:1.5}
.tcard .tt{font-family:var(--font-display);font-weight:800;color:var(--text-title);font-size:22px;line-height:1.1;margin:6px 0 4px}
.tcard .st{font-style:italic;color:var(--text-accent-soft);font-size:13.5px;line-height:1.35;margin-bottom:10px}
.tcard .ch{border-radius:5px;padding:7px 10px;color:#fff;font-family:var(--font-ui);font-size:11.5px;line-height:1.4;margin-top:7px}
.tcard .ch b{display:block;font-size:12px;font-weight:600}
.ch.blue{background:#23538a}
.ch.gold{background:#94620f}
.ch.red{background:#9f3827}
a.tcard:hover{border-color:var(--coral)}

/* ============================================================
   PDF READER
   ============================================================ */
.rbar{position:sticky;top:67px;z-index:8;display:flex;align-items:center;gap:10px 12px;flex-wrap:wrap;background:var(--paper);border:1px solid var(--line-strong);border-radius:8px;padding:8px 12px;margin:14px 0 12px;font-family:var(--font-ui);font-size:13px;box-shadow:var(--shadow-card)}
.rbar h1.rt{margin:0;font-family:var(--font-ui);font-size:14px;line-height:1.25;font-weight:600;color:var(--text-title);flex:1;min-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rbar .rp2{color:var(--muted);white-space:nowrap;font-size:12.5px}
.rbar a.rb{text-decoration:none;white-space:nowrap;font-weight:500}
.rbar a.rb.is-disabled{color:var(--muted);opacity:.45;pointer-events:none;cursor:default}
.rbar a.art-pill{background:var(--coral);color:#fff;padding:4px 11px;border-radius:14px;font-size:12px;font-weight:600;align-items:center;gap:4px}
.rbar a.art-pill:hover{background:var(--coral-hi);color:#fff}
.rctrl-group{display:inline-flex;align-items:center;gap:4px}
.rbar button{font:600 13.5px var(--font-ui);min-width:30px;height:28px;padding:0 7px;border:1px solid var(--line-strong);background:var(--bg-pill);color:var(--text-title);border-radius:5px;cursor:pointer}
.rbar button:hover:not(:disabled){border-color:var(--coral);color:var(--coral)}
.rbar button:disabled{opacity:.38;cursor:not-allowed}
.rbar button.rtrim{font-size:12px;font-weight:500;padding:0 9px}
.rbar button.rtrim.on{background:var(--coral);color:#fff;border-color:var(--coral)}
#rpgIn{width:46px;font:500 12.5px var(--font-mono);padding:2px 4px;border:1px solid var(--line-strong);border-radius:4px;text-align:center;background:var(--bg-input);color:var(--ink)}
.rstatus{text-align:center;padding:26px 16px;font-family:var(--font-ui);font-size:14px;color:var(--muted)}
#pages{display:block;padding-bottom:40px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.pg{position:relative;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.22);margin:0 auto 12px;overflow:hidden;border-radius:3px}
.pg-inner{position:relative}
.pg-loading{display:flex;align-items:center;justify-content:center;height:100%;font-family:var(--font-ui);font-size:13px;color:var(--muted);background:var(--paper-alt)}
.pg canvas{display:block}
.pg a.lk{position:absolute;display:block;border-radius:2px}
.pg a.lk:hover{background:rgba(214,166,74,.22)}

/* ============================================================
   FEEDBACK & ADMIN
   ============================================================ */
.notice{background:var(--bg-card);border:1px solid var(--line);border-left:4px solid var(--gold-top);border-radius:8px;padding:15px 18px;margin:14px 0 12px;font-size:15.5px;max-width:880px;color:var(--text-body)}
.notice p{margin:0}
.notice p+p{margin-top:8px}
.fbgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:10px 0 36px}
.fbox{background:var(--bg-card);border:1px solid var(--line);border-top:3px solid var(--tile-top);border-radius:10px;padding:22px 22px 20px;scroll-margin-top:76px;box-shadow:var(--shadow-card)}
.fbox h2{margin:0 0 5px;font-size:24px}
.fbox>p{margin:0 0 14px;font-size:15px;color:var(--text-body)}
.fbox label{display:block;font-family:var(--font-ui);font-size:13px;font-weight:600;color:var(--text-accent);margin:12px 0 5px}
.fbox select,.fbox textarea,.akey input{width:100%;font:15.5px/1.5 var(--font-serif);color:var(--ink);background:var(--bg-input);border:1.5px solid var(--line-strong);border-radius:6px;padding:9px 11px}
.fbox textarea{min-height:170px;resize:vertical}
.fbox select:focus,.fbox textarea:focus,.akey input:focus{border-color:var(--coral);outline:none}
.fbox .row{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:12px;flex-wrap:wrap}
.fbox .cnt{font-family:var(--font-mono);font-size:12px;color:var(--muted)}
.fbox button,.akey button,.arow button{font-family:var(--font-ui);font-size:14px;font-weight:600;background:var(--coral);color:#fff;border:0;padding:10px 18px;border-radius:7px;cursor:pointer;transition:background .14s}
.fbox button:hover,.akey button:hover{background:var(--coral-hi)}
.fbox button:disabled{opacity:.6;cursor:default}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.fmsg{font-family:var(--font-ui);font-size:13.5px;margin-top:10px;min-height:1.4em}
.fmsg.ok{color:var(--green)}
.fmsg.err{color:var(--red)}
.akey{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.akey input{flex:1;min-width:220px}
.akey button.alt,.arow button.alt{background:var(--bg-pill);color:var(--text-title);border:1.5px solid var(--line-strong)}
.afil{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-family:var(--font-ui);font-size:13.5px;margin:10px 0}
.afil select{font:14px var(--font-ui);padding:6px 8px;border:1.5px solid var(--line-strong);border-radius:6px;background:var(--bg-input);color:var(--ink)}
.aitem{background:var(--bg-card);border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:10px 0}
.aitem.read{opacity:.75}
.aitem.archived{opacity:.5}
.aitem .meta b{color:var(--text-accent)}
.aitem .msg{white-space:pre-wrap;margin:8px 0 10px;overflow-wrap:anywhere}
.arow{display:flex;gap:8px;flex-wrap:wrap}
.arow button{font-size:12.5px;padding:6px 10px}

/* ============================================================
   FOIA TRACKER
   ============================================================ */
.foia-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0 12px}
button.fstat{appearance:none;text-align:left;font-family:inherit;background:var(--bg-tile);border:1.5px solid var(--line);border-top:3.5px solid var(--tile-top);border-radius:9px;padding:14px 16px;cursor:pointer;transition:border-color .14s,box-shadow .14s,transform .14s}
button.fstat:hover{border-color:var(--line-strong);transform:translateY(-2px);box-shadow:var(--shadow-hover)}
button.fstat[aria-pressed="true"]{border-color:var(--coral);box-shadow:0 0 0 2px rgba(201,78,53,.22)}
button.fstat.gold{border-top-color:var(--gold-top)}
button.fstat.blue{border-top-color:var(--blue)}
button.fstat.green{border-top-color:var(--green)}
button.fstat.red{border-top-color:var(--coral)}
.fstat .num{font-family:var(--font-display);font-size:32px;font-weight:800;color:var(--text-title);line-height:1.05}
.fstat.gold .num{color:var(--gold-text)}
.fstat.blue .num{color:var(--blue)}
.fstat.green .num{color:var(--green)}
.fstat.red .num{color:var(--text-coral)}
.fstat .lbl{font-family:var(--font-mono);font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);margin-top:4px}
.fstat .subl{font-family:var(--font-ui);font-size:12px;color:var(--muted);margin-top:3px;line-height:1.35}
.foia-live-note{font-family:var(--font-mono);font-size:12px;color:var(--muted);margin:0 0 14px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
.foia-live-note b{color:var(--text-title)}
.foia-bar{display:flex;flex-direction:column;gap:10px;background:var(--bg-card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0 18px;font-family:var(--font-ui);font-size:13px}
.foia-bar-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
.foia-pills{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.foia-pills-lbl{font-family:var(--font-mono);font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);margin-right:4px}
.fpill{font-family:var(--font-ui);font-size:12.5px;font-weight:500;background:var(--bg-pill);color:var(--text-title);border:1px solid var(--line);border-radius:999px;padding:5px 12px;cursor:pointer;transition:all .14s}
.fpill:hover{border-color:var(--coral);color:var(--coral)}
.fpill.active{background:var(--coral);color:#fff;border-color:var(--coral)}
.foia-ctrls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;width:100%}
.foia-ctrls input,.foia-ctrls select{font:13px var(--font-ui);color:var(--ink);background:var(--bg-input);border:1.5px solid var(--line-strong);border-radius:6px;padding:7px 11px}
.foia-ctrls input{flex:1;min-width:220px}
.foia-ctrls input:focus,.foia-ctrls select:focus{border-color:var(--coral);outline:none}
.foia-ctrls button{font:600 12.5px var(--font-ui);background:var(--bg-pill);color:var(--text-title);border:1.5px solid var(--line-strong);border-radius:6px;padding:7px 13px;cursor:pointer;white-space:nowrap}
.foia-ctrls button:hover{border-color:var(--coral);color:var(--coral)}
.foia-list{display:flex;flex-direction:column;gap:14px;margin:10px 0 30px}
.fcard{background:var(--bg-card);border:1px solid var(--line);border-radius:10px;overflow:hidden;transition:border-color .15s,box-shadow .15s;scroll-margin-top:80px}
.fcard:hover{border-color:var(--line-strong)}
.fcard.open{border-color:var(--text-accent);box-shadow:var(--shadow-card)}
.fhead{display:grid;grid-template-columns:1fr 210px;gap:18px;padding:18px 20px;align-items:center}
.fhead-main{min-width:0}
.fhead-btn{appearance:none;background:none;border:0;padding:0;margin:0;width:100%;text-align:left;font:inherit;color:inherit;cursor:pointer;display:block}
.fbadges{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:8px;font-family:var(--font-mono);font-size:11px}
.fbadge{display:inline-flex;align-items:center;gap:5px;font-weight:600;padding:3px 9px;border-radius:4px;letter-spacing:.04em;text-transform:uppercase;font-size:10.5px;text-decoration:none}
.fbadge.gold{background:var(--gold-bg);color:var(--gold-text);border:1px solid var(--gold-border)}
.fbadge.blue{background:rgba(37,91,153,.13);color:var(--blue);border:1px solid rgba(37,91,153,.35)}
.fbadge.green{background:rgba(39,92,49,.13);color:var(--green);border:1px solid rgba(39,92,49,.35)}
.fbadge.red{background:rgba(201,78,53,.14);color:var(--text-coral);border:1px solid rgba(201,78,53,.4)}
.fbadge.appeal{background:rgba(201,78,53,.18);color:var(--text-coral);border:1px solid var(--coral);text-transform:none;font-size:11px}
.fbadge.teal{background:var(--bg-pill);color:var(--text-accent);border:1px solid var(--line-strong);text-transform:none;font-weight:500;font-size:11px}
a.fbadge.teal:hover{background:var(--coral);color:#fff;border-color:var(--coral)}
:root[data-theme="dark"] .fbadge.blue{background:rgba(124,183,255,.14);border-color:rgba(124,183,255,.35)}
:root[data-theme="dark"] .fbadge.green{background:rgba(122,209,151,.14);border-color:rgba(122,209,151,.35)}
.fhead h2{margin:0 0 5px;font-size:21px;line-height:1.22;color:var(--text-title)}
.fhead .ftarget{font-family:var(--font-ui);font-size:12.5px;color:var(--muted);line-height:1.5}
.foipa-id{white-space:nowrap;font-weight:600;color:var(--text-title)}
.fhead .fwhy-preview{margin:8px 0 0;font-size:14.5px;color:var(--text-body);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.fcard.open .fhead .fwhy-preview{display:none}
.ftoggle{font-family:var(--font-mono);font-size:12px;font-weight:600;color:var(--text-accent);margin-top:9px;display:inline-flex;align-items:center;gap:5px}
.fhead-btn:hover .ftoggle{color:var(--coral)}
.fclock{background:var(--bg-chip);border:1px solid var(--line-strong);border-radius:8px;padding:12px 14px;text-align:center;display:flex;flex-direction:column;justify-content:center;gap:2px}
.fclock .days-num{font-family:var(--font-display);font-size:30px;font-weight:800;color:var(--text-title);line-height:1.05}
.fclock.warn .days-num{color:var(--gold-text)}
.fclock.overdue .days-num,.fclock.denied .days-num{color:var(--text-coral)}
.fclock.done .days-num{color:var(--green)}
.fclock .days-lbl{font-family:var(--font-mono);font-size:10.5px;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}
.fclock .days-sub{font-family:var(--font-ui);font-size:11.5px;color:var(--muted);margin-top:3px;line-height:1.35}
.fclock .bar-wrap{height:5px;background:var(--line);border-radius:3px;overflow:hidden;margin-top:6px}
.fclock .bar-fill{height:100%;background:var(--text-accent);border-radius:3px;transition:width .3s}
.fclock.warn .bar-fill{background:var(--gold-top)}
.fclock.overdue .bar-fill,.fclock.denied .bar-fill{background:var(--coral)}
.fclock.done .bar-fill{background:var(--green)}
.fbody{display:none;border-top:1px solid var(--line);background:var(--paper-alt);padding:18px 20px 20px}
.fcard.open .fbody{display:block}
.fbody-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-bottom:14px}
.fbody h3{font-family:var(--font-mono);font-size:11.5px;text-transform:uppercase;letter-spacing:.14em;color:var(--text-accent);margin:0 0 8px}
.fbody p{margin:0 0 10px;font-size:15px;line-height:1.55;color:var(--text-body)}
.fbody ol,.fbody ul{margin:0;padding-left:20px;font-size:14.5px;line-height:1.55;color:var(--text-body)}
.fbody li{margin-bottom:6px}
.foutcome{background:var(--paper);border:1px solid var(--line);border-left:3.5px solid var(--gold-top);border-radius:6px;padding:11px 14px;margin-top:12px;font-size:14.5px;color:var(--text-body)}
.foutcome.blue{border-left-color:var(--blue)}
.foutcome.red{border-left-color:var(--coral)}
.foutcome.green{border-left-color:var(--green)}
.foutcome b{font-family:var(--font-mono);font-size:11.5px;color:var(--text-title);text-transform:uppercase;letter-spacing:.05em;display:block;margin-bottom:3px}
.fmeta-foot{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;margin-top:14px;padding-top:12px;border-top:1px dashed var(--line-strong);font-family:var(--font-ui);font-size:12.5px;color:var(--muted)}
.foia-empty{text-align:center;padding:36px 20px;background:var(--bg-card);border:1px dashed var(--line-strong);border-radius:8px;color:var(--muted);font-family:var(--font-ui);display:none}

/* ============================================================
   FBI FILES / DOWNLOADS PAGE
   ============================================================ */
.dl-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:14px 0 18px}
.dl-cards .card{padding:20px 22px;display:flex;flex-direction:column}
.dl-cards .card h2{font-size:22px;margin:2px 0 4px}
.dl-cards .card .btns{margin-top:auto;padding-top:14px}
/* Interactive Subfiles Cross-Link Callout — Gold Bordered! */
.dl-subfiles-callout{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 20px;background:var(--bg-tile);border:1.5px solid var(--gold-border);border-top:3px solid var(--gold-top);border-radius:10px;padding:18px 22px;margin:8px 0 24px;box-shadow:0 4px 16px rgba(196,145,47,.08)}
.dl-subfiles-callout h2{margin:4px 0 4px;font-size:22px}
.dl-subfiles-callout p{margin:0;font-size:14.5px;color:var(--text-body);max-width:660px}
.dl-filter{display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:var(--bg-card);border:1px solid var(--line);border-radius:10px;padding:13px 15px;margin:10px 0 14px;font-family:var(--font-ui);font-size:13px}
.dl-filter input{flex:1;min-width:220px;font:13.5px var(--font-ui);padding:8px 11px;border:1.5px solid var(--line-strong);border-radius:6px;background:var(--bg-input);color:var(--ink)}
.dl-filter input:focus{border-color:var(--coral);outline:none}
.dl-filter .dl-count{font-family:var(--font-mono);color:var(--muted);font-size:12px;white-space:nowrap}
.dl-chips{display:flex;flex-wrap:wrap;gap:6px;width:100%}
.dl-table-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;background:var(--paper);border:1px solid var(--line);border-radius:10px;margin:6px 0 34px}
.dl-table{width:100%;border-collapse:collapse;font-size:15px}
.dl-table th{font-family:var(--font-mono);font-size:11.5px;text-transform:uppercase;letter-spacing:.08em;text-align:left;padding:11px 13px;background:var(--bg-th);color:var(--text-title);border-bottom:2px solid var(--line-strong)}
.dl-table td{padding:9px 13px;border-bottom:1px solid var(--line);vertical-align:middle;color:var(--text-body)}
.dl-table td b{color:var(--text-title)}
.dl-table tr:last-child td{border-bottom:0}
.dl-topic-tag{display:inline-block;font-family:var(--font-mono);font-size:11px;font-weight:500;background:var(--bg-pill);color:var(--text-accent);border:1px solid var(--line);padding:2px 8px;border-radius:10px;margin:1px 4px 1px 0;white-space:nowrap}

/* ============================================================
   WEB ARTICLE READER (UNIFIED WITH GLOBAL THEME + SEPIA OPTION)
   ============================================================ */
.art-progress{position:fixed;top:0;left:0;right:0;height:3px;z-index:120;background:transparent;pointer-events:none}
.art-progress-bar{height:100%;width:0;background:var(--coral);transition:width .08s linear}
.art-wrap{max-width:1220px;margin:0 auto;padding:0 20px}
.art-crumb-bar{max-width:920px;margin:16px auto 8px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;justify-content:space-between;font-family:var(--font-mono);font-size:12px;color:var(--muted)}
.art-crumb-bar a{color:var(--text-accent);text-decoration:none}
.art-crumb-bar a:hover{text-decoration:underline}
.art-shell{display:grid;grid-template-columns:240px minmax(0,920px);gap:28px;align-items:start;justify-content:center}
.art-toc{position:sticky;top:82px;max-height:calc(100vh - 102px);overflow-y:auto;background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:14px 14px 16px;font-family:var(--font-ui)}
.art-toc-hdr{font-family:var(--font-mono);font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.14em;color:var(--muted);margin:0 0 8px;padding-bottom:6px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}
.art-toc ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}
.art-toc a{display:block;font-size:12.5px;line-height:1.35;color:var(--muted);text-decoration:none;padding:5px 8px;border-left:2.5px solid transparent;border-radius:0 4px 4px 0;transition:color .12s,background .12s,border-color .12s}
.art-toc a:hover{color:var(--text-title);background:var(--bg-hover)}
.art-toc a.active{color:var(--text-title);font-weight:600;border-left-color:var(--coral);background:var(--bg-hover)}
.art-main{min-width:0}

.abar{position:sticky;top:67px;z-index:12;display:flex;align-items:center;gap:8px 10px;flex-wrap:wrap;background:var(--paper);border:1px solid var(--line-strong);border-radius:9px;padding:8px 12px;margin:0 auto 14px;max-width:920px;font-family:var(--font-ui);font-size:13px;box-shadow:var(--shadow-card)}
.abar select{font:500 13px var(--font-ui);color:var(--ink);background:var(--bg-input);border:1.5px solid var(--line-strong);border-radius:6px;padding:5px 9px;flex:1;min-width:160px;max-width:340px}
.abar .asz,.abar .atheme{display:inline-flex;align-items:center;border:1px solid var(--line-strong);border-radius:6px;overflow:hidden;background:var(--bg-input);flex-shrink:0}
.abar .asz button,.abar .atheme button{font:600 12px var(--font-ui);border:0;background:transparent;color:var(--text-title);padding:5px 8px;cursor:pointer;white-space:nowrap}
.abar .asz button+button,.abar .atheme button+button{border-left:1px solid var(--line)}
.abar .asz button.on,.abar .atheme button.on{background:var(--coral);color:#fff}
.abar .aread-time{font-family:var(--font-mono);font-size:11.5px;color:var(--muted);white-space:nowrap}
.abar .abar-right{display:inline-flex;flex-wrap:wrap;gap:6px;margin-left:auto;align-items:center}
a.apdf{font-family:var(--font-ui);font-size:12.5px;font-weight:600;text-decoration:none;padding:5px 10px;border:1px solid var(--line-strong);border-radius:6px;color:var(--text-title);background:var(--bg-pill);white-space:nowrap;display:inline-flex;align-items:center;gap:4px;transition:all .12s}
a.apdf:hover{border-color:var(--coral);color:var(--coral)}

.wart{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:30px 36px 38px;margin:0 auto 24px;max-width:920px;font-size:17.5px;line-height:1.68;color:var(--ink);overflow-wrap:break-word;box-shadow:var(--shadow-card)}
body.art-sm .wart{font-size:15.8px;line-height:1.62}
body.art-lg .wart{font-size:19.8px;line-height:1.72}
.wart-hero{border-bottom:2px solid var(--line-strong);padding-bottom:22px;margin-bottom:24px}
.wart-banner{margin:0 0 16px;background:var(--bg-cover-frame);border:1.5px solid var(--line-strong);border-radius:7px;padding:5px}
.wart-banner img{width:100%;height:auto;display:block;border-radius:4px;cursor:zoom-in}
.wart-kicker{font-family:var(--font-mono);font-size:11.5px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--text-coral);margin:0 0 6px}
.wart-title{font-family:var(--font-display);font-size:clamp(28px,4.2vw,40px);line-height:1.08;margin:0 0 6px;color:var(--text-title)}
.wart-sub{font-style:italic;color:var(--text-accent);font-size:clamp(17px,2.3vw,21px);line-height:1.35;margin:0 0 14px}
.wart-lede p{margin:0 0 12px;font-size:1.02em;color:var(--text-body)}
.wart-series-note{background:var(--bg-chip);border-left:3.5px solid var(--text-accent);border-radius:5px;padding:10px 14px;margin:12px 0;font-size:.92em;line-height:1.55}
.wart-chips{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0 14px}
.wart-chips.cols-2{grid-template-columns:repeat(2,1fr)}
.wart-chip{border-radius:7px;padding:10px 13px;color:#fff;font-family:var(--font-ui);font-size:13px;line-height:1.42}
.wart-chip b{display:block;font-size:14px;font-weight:600;margin-bottom:3px}
.wart-chip.blue{background:#23538a}
.wart-chip.gold{background:#94620f}
.wart-chip.red{background:#9f3827}
.wart-cover-meta{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px 18px;border-top:1px solid var(--line);padding-top:10px;margin-top:10px;font-family:var(--font-mono);font-size:11.5px;color:var(--muted)}

.wart-body h2{font-family:var(--font-display);font-size:clamp(23px,3.2vw,29px);line-height:1.18;color:var(--text-title);border-bottom:1.5px solid var(--line);padding-bottom:6px;margin:34px 0 12px;scroll-margin-top:128px}
.wart-body h3{font-family:var(--font-display);font-size:clamp(19px,2.3vw,22px);line-height:1.25;color:var(--text-accent);margin:24px 0 8px}
.wart-body h4{font-family:var(--font-mono);font-size:12.5px;text-transform:uppercase;letter-spacing:.08em;margin:0 0 6px}
.wart-body p{margin:0 0 13px}
.wart-body ul,.wart-body ol{margin:0 0 15px;padding-left:22px}
.wart-body li{margin-bottom:7px}
.wart-body .wart-li{margin:0 0 11px;padding-left:14px;border-left:2.5px solid var(--line-strong)}
.wart-body .kicker,.wart-body .sec-kicker{font-family:var(--font-mono);font-size:11.5px;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--text-coral);margin:32px 0 4px}
.wart-body .kicker:after{display:none}
.wart-body .lede,.wart-body .sec-intro{font-size:.98em;color:var(--muted);margin-bottom:14px}
.wart-body a{color:var(--blue);word-break:break-word}
.wart-body code,.wart-body .mono{font-family:var(--font-mono);font-size:.86em;background:var(--bg-code);padding:1px 5px;border-radius:3px;color:var(--text-title)}
.wart-body .cite,.wart-body .cite-sm,.wart-body a.cite-lk{font-family:var(--font-ui);font-size:.84em}

/* Callouts, Verdict Boxes & Findings */
.wart-body .findings,.wart-body .summary-rail{border-left:3.5px solid var(--gold-top);padding:10px 14px 10px 16px;margin:16px 0 20px;background:var(--bg-chip);border-radius:0 6px 6px 0}
.wart-body .callout{background:#f3f5f8;border:1px solid #d5dde8;border-left:4px solid var(--teal2);border-radius:6px;padding:13px 16px;margin:16px 0;font-size:.95em}
.wart-body .callout.warn{background:#fdf3df;border-color:#e6c88a;border-left-color:var(--gold-top)}
.wart-body .callout.verdictbox,.wart-body .callout.verdict{background:#e8f4ec;border-color:#b7dcc4;border-left:5px solid var(--green)}
.wart-body .callout.callout-red,.wart-body .callout.con-box{background:#fbeaea;border-color:#e4b9b9;border-left-color:var(--coral)}
.wart-body .callout .t,.wart-body .callout .callout-title{font-family:var(--font-ui);font-weight:600;font-size:.96em;color:var(--text-title);display:block;margin-bottom:5px}
.wart-body .callout p:last-child{margin-bottom:0}

/* Figures, Snippets & Lightbox Zoom */
.wart-body figure,.wart-body .docfig,.wart-body .snippet-card{background:var(--bg-input);border:1.5px solid var(--line);border-radius:8px;padding:11px 13px 9px;margin:18px 0}
.wart-body .docfig .hd,.wart-body .snippet-hdr{display:flex;justify-content:space-between;flex-wrap:wrap;gap:4px 12px;font-family:var(--font-ui);font-size:13px;border-bottom:1px solid var(--line);padding-bottom:6px;margin-bottom:9px}
.wart-body .docfig .hd b,.wart-body .snippet-title{color:var(--text-title);font-weight:600}
.wart-body .docfig .hd span,.wart-body .snippet-meta{color:var(--muted);font-size:12px}
.wart-body figure img,.wart-body .docfig img,.wart-body .snippet-card img{max-width:100%;height:auto;display:block;margin:0 auto;border-radius:3px;cursor:zoom-in}
.wart-body figcaption,.wart-body .wart-cap,.wart-body .fine{font-family:var(--font-ui);font-size:13px;line-height:1.48;color:var(--muted);margin-top:7px}

/* Scrollable Responsive Tables */
.wart-body .tbl-wrap{position:relative;overflow-x:auto;-webkit-overflow-scrolling:touch;margin:16px 0 20px;border:1px solid var(--line);border-radius:8px;background:var(--paper)}
.wart-body .tbl-wrap.can-scroll{box-shadow:inset -16px 0 14px -14px rgba(10,20,28,.3)}
.wart-body .tbl-wrap.scrolled-end{box-shadow:none}
.tbl-swipe-hint{display:none;font-family:var(--font-mono);font-size:11px;font-weight:600;color:var(--gold-text);text-align:right;margin:10px 2px -12px;letter-spacing:.05em}
.tbl-swipe-hint.show{display:block}
.wart-body table{width:100%;border-collapse:collapse;font-size:14.5px;line-height:1.45;min-width:500px}
.wart-body table.kv-tbl{min-width:0}
.wart-body th{font-family:var(--font-mono);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.06em;color:var(--text-title);background:var(--bg-th);text-align:left;border-bottom:2px solid var(--line-strong);padding:9px 11px}
.wart-body td{border-bottom:1px solid var(--line);padding:8px 11px;vertical-align:top}
.wart-body tr:last-child td{border-bottom:0}
.wart-body tr.hl td{background:rgba(214,166,74,.16)}
.wart-body .tag,.wart-body span.verdict,.wart-body .tag-inf{display:inline-block;font-family:var(--font-ui);font-size:11.5px;font-weight:600;padding:2px 8px;border-radius:10px;white-space:nowrap}
.wart-body .tag.b{background:rgba(37,91,153,.14);color:var(--blue)}
.wart-body .tag.a,.wart-body .tag-inf{background:var(--gold-bg);color:var(--gold-text)}
.wart-body .tag.g,.wart-body span.verdict.g{background:rgba(39,92,49,.14);color:var(--green)}
.wart-body .verdict.r{background:rgba(201,78,53,.15);color:var(--text-coral)}
.wart-body .verdict.a{background:var(--gold-bg);color:var(--gold-text)}
.wart-body .verdict.gr,.wart-body .tag.gr{background:var(--bg-pill);color:var(--muted)}
.wart-body .sw{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-2px;margin-right:5px;border:1.5px solid var(--teal)}
.wart-body .sw.b{background:var(--blue);border-color:var(--blue)}
.wart-body .sw.a{background:var(--gold-top);border-color:var(--gold-top)}
.wart-body .sw.g{background:var(--green);border-color:var(--green)}
.wart-body .sw.r{background:var(--coral);border-color:var(--coral)}
.wart-body .legend,.wart-body .maplegend{display:flex;flex-wrap:wrap;gap:10px 16px;font-family:var(--font-ui);font-size:12.5px;color:var(--muted);margin:8px 0 12px}

/* Multi-Column Cards & Profiles */
.wart-body .two,.wart-body .pc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;margin:14px 0}
.wart-body .two>*,.wart-body .pc>*,.wart-chips>*{min-width:0}
.wart-body .pc .pro{background:#eaf5ee;border:1px solid #b7dcc4;border-radius:7px;padding:12px 14px}
.wart-body .pc .con{background:#fbeaea;border:1px solid #e4b9b9;border-radius:7px;padding:12px 14px}
.wart-body .pc .pro h4{color:var(--green)}
.wart-body .pc .con h4{color:var(--red)}
.wart-body .exp{border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:14px 0;background:var(--bg-input)}
.wart-body .exp .top{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:6px;margin-bottom:8px;font-family:var(--font-ui)}
.wart-body .exp .rank{font-weight:600;color:var(--gold-text);font-size:13px}
.wart-body .exp .ttl{font-weight:600;color:var(--text-title);font-size:16px;flex:1}
.wart-body .wart-prof-row{display:grid;grid-template-columns:220px 1fr;gap:18px;align-items:start;margin:18px 0;padding:14px;background:var(--bg-input);border:1px solid var(--line);border-radius:8px}
.wart-body .wart-prof-media img{width:100%;height:auto;display:block;border-radius:4px;border:1px solid var(--line);margin-bottom:6px;cursor:zoom-in}

/* Related FOIA Box & Article Footer Nav */
.art-related-foia{max-width:920px;margin:0 auto 20px;background:var(--bg-card);border:1px solid var(--line);border-left:4px solid var(--text-accent);border-radius:8px;padding:16px 20px}
.art-related-foia h2{margin:0 0 10px;font-size:20px;color:var(--text-title)}
.art-foia-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.art-foia-list li{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;font-family:var(--font-ui);font-size:13px;padding-bottom:8px;border-bottom:1px dashed var(--line)}
.art-foia-list li:last-child{border-bottom:0;padding-bottom:0}
.art-foia-list a{font-weight:500;color:var(--text-accent);text-decoration:none}
.art-foia-list a:hover{color:var(--coral);text-decoration:underline}
.art-foot-nav{max-width:920px;margin:0 auto 34px;background:var(--bg-card);border:1px solid var(--line);border-radius:8px;padding:16px 20px;display:flex;flex-direction:column;gap:14px;font-family:var(--font-ui);font-size:13.5px}
.art-foot-actions{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between}
.art-prevnext{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;border-top:1px solid var(--line);padding-top:14px}
.pn-card{display:flex;flex-direction:column;gap:3px;padding:11px 14px;border:1px solid var(--line);border-radius:8px;text-decoration:none;background:var(--bg-chip);color:var(--ink);transition:border-color .14s}
.pn-card:hover{border-color:var(--coral)}
.pn-card.next{text-align:right}
.pn-dir{font-family:var(--font-mono);font-size:10.5px;font-weight:600;text-transform:uppercase;letter-spacing:.1em;color:var(--text-coral)}
.pn-ttl{font-size:14px;font-weight:600;color:var(--text-title);line-height:1.3}

/* Article Sepia Option + Dark-Mode Callout Overrides */
body.theme-sepia{--bg:#f2e7cf;--paper:#f8f0dc;--paper-alt:#ece0c4;--ink:#2a2015;--text-title:#2a2015;--text-body:#382b1c;--muted:#5e503f;--line:#d2c2a3;--line-strong:#bfae8d;--bg-input:#fbf5e6;--bg-chip:#efe5cc}
:root[data-theme="dark"] .wart-body .callout{background:#152533;border-color:rgba(167,211,206,.24)}
:root[data-theme="dark"] .wart-body .callout.warn{background:#262014;border-color:rgba(214,166,74,.45)}
:root[data-theme="dark"] .wart-body .callout.verdictbox,:root[data-theme="dark"] .wart-body .callout.verdict{background:#13261e;border-color:rgba(122,209,151,.4)}
:root[data-theme="dark"] .wart-body .callout.callout-red,:root[data-theme="dark"] .wart-body .callout.con-box{background:#291819;border-color:rgba(217,92,66,.45)}
:root[data-theme="dark"] .wart-body .pc .pro{background:#13261e;border-color:rgba(122,209,151,.38)}
:root[data-theme="dark"] .wart-body .pc .con{background:#291819;border-color:rgba(217,92,66,.42)}

/* Tap-to-Zoom Lightbox */
#tv-lightbox{position:fixed;inset:0;z-index:999;background:rgba(7,14,22,.94);display:none;flex-direction:column;align-items:center;justify-content:center;padding:14px}
#tv-lightbox.open{display:flex}
#tv-lightbox .lb-top{width:100%;max-width:1100px;display:flex;justify-content:space-between;align-items:center;color:#faf5ea;font-family:var(--font-ui);font-size:13px;margin-bottom:10px;gap:10px}
#tv-lightbox #lb-cap{flex:1;min-width:0;line-height:1.35;color:#faf5ea}
#tv-lightbox .lb-btns{display:flex;flex-wrap:nowrap;gap:8px;flex-shrink:0}
#tv-lightbox .lb-close{font:600 13px var(--font-ui);background:var(--coral);color:#fff;border:0;border-radius:6px;padding:7px 13px;cursor:pointer;white-space:nowrap}
#tv-lightbox .lb-zoom{background:#2f4a4c}
#tv-lightbox .lb-close:hover{filter:brightness(1.12)}
#tv-lightbox .lb-stage{max-width:96vw;max-height:82vh;overflow:auto;-webkit-overflow-scrolling:touch;border-radius:5px;background:#fff}
#tv-lightbox .lb-stage img{display:block;max-width:100%;height:auto}
#tv-lightbox .lb-stage.zoomed img{max-width:none;width:175%}

/* Site-Wide Search Modal */
#tv-search-modal{position:fixed;inset:0;z-index:1100;background:rgba(7,14,22,.76);backdrop-filter:blur(4px);display:none;align-items:flex-start;justify-content:center;padding:64px 14px 20px}
#tv-search-modal.open{display:flex}
.smod-box{width:100%;max-width:640px;background:var(--paper);color:var(--ink);border:1.5px solid var(--line-strong);border-radius:12px;box-shadow:0 20px 48px rgba(0,0,0,.45);overflow:hidden;font-family:var(--font-ui)}
.smod-head{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid var(--line);background:var(--paper-alt)}
.smod-head input{flex:1;font:500 15px var(--font-ui);border:1.5px solid var(--line-strong);border-radius:7px;padding:8px 11px;background:var(--bg-input);color:var(--ink)}
.smod-head input:focus{border-color:var(--coral);outline:none}
.smod-head button{font:600 13px var(--font-ui);background:var(--coral);color:#fff;border:0;border-radius:7px;padding:8px 13px;cursor:pointer;white-space:nowrap}
.smod-head button:hover{background:var(--coral-hi)}
.smod-meta{font-family:var(--font-mono);font-size:11.5px;color:var(--muted);padding:7px 14px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:8px}
.smod-results{max-height:58vh;overflow-y:auto;padding:8px 10px 12px}
.smod-grp{font-family:var(--font-mono);font-size:10.5px;font-weight:600;text-transform:uppercase;letter-spacing:.14em;color:var(--text-coral);padding:8px 8px 4px}
.smod-item{display:block;padding:8px 10px;border-radius:7px;text-decoration:none;color:var(--ink);border:1px solid transparent}
.smod-item:hover,.smod-item.sel{background:var(--bg-hover);border-color:var(--gold-border)}
.smod-item.smod-jump{border:1px dashed var(--gold-border);background:var(--bg-chip);margin-bottom:5px}
.smod-item.smod-jump:hover,.smod-item.smod-jump.sel{background:var(--bg-hover);border-style:solid;border-color:var(--coral)}
.smod-item-t{font-size:14px;font-weight:600;color:var(--text-title);line-height:1.3}
.smod-item-m{font-size:12px;color:var(--muted);margin-top:2px;line-height:1.35}
.smod-empty{padding:24px 12px;text-align:center;color:var(--muted);font-size:13.5px}

/* ============================================================
   RESPONSIVE BREAKPOINTS
   ============================================================ */
@media (max-width:1160px){
  header.top{position:static}
  header.top .top-in{flex-direction:column;align-items:stretch;gap:6px;padding:10px 18px 6px}
  header.top .top-row1{display:flex;align-items:center;justify-content:space-between;gap:10px;min-width:0}
  .header-actions{order:0;gap:6px}
  .top-nav-wrap{position:relative;display:flex;align-items:center;min-width:0;width:100%}
  nav.top-nav{flex:1;min-width:0;display:flex;flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;gap:14px;min-height:38px;align-items:center;margin-left:0;padding:0 0 2px;scrollbar-width:none;scroll-behavior:smooth}
  .top-nav-wrap.has-overflow:not(.at-end) nav.top-nav{padding-right:64px}
  nav.top-nav::-webkit-scrollbar{display:none}
  nav.top-nav a{font-size:13.5px;padding:7px 0;white-space:nowrap;flex-shrink:0}
  .top-nav-wrap.has-overflow:not(.at-end):after{content:"";position:absolute;top:0;right:0;bottom:0;width:72px;background:linear-gradient(90deg,transparent 0%,var(--bg-nav-fade) 58%,var(--bg-nav-fade) 100%);pointer-events:none;z-index:1}
  .nav-more-cue{position:absolute;right:0;top:50%;transform:translateY(-50%);z-index:2;display:inline-flex;align-items:center;gap:2px;font-family:var(--font-ui);font-size:11.5px;font-weight:600;color:var(--stamp-text);background:var(--bg-nav-fade);border:1px solid var(--stamp-border);border-radius:999px;padding:3px 9px;cursor:pointer;white-space:nowrap;box-shadow:0 1px 6px rgba(10,22,30,.08);transition:background .14s,color .14s,border-color .14s}
  .nav-more-cue:hover{background:var(--coral);color:#fff;border-color:var(--coral)}
  .nav-more-cue[hidden]{display:none}
  .abar,.rbar{top:0}
}
@media (max-width:1119px){
  .art-shell{display:block}
  .art-toc{display:none}
}
@media (max-width:920px){
  .banner-grid{grid-template-columns:1fr;text-align:center;gap:24px}
  .emblem-stage{width:236px}
  .stamp-line,.banner-actions{justify-content:center}
  .masthead-lead{margin-left:auto;margin-right:auto}
  .spotlight{grid-template-columns:1fr;padding:22px}
  .spotlight-cover{max-width:210px}
  .evidence-chips{grid-template-columns:1fr}
  .tiles{grid-template-columns:repeat(2,1fr)}
  .tiles .tile{grid-column:auto}
  .tiles.tiles-primary .tile:nth-child(4){grid-column:auto}
  .tiles.tiles-primary .tile:nth-child(5){grid-column:1 / -1}
  .tiles.tiles-community .tile{grid-column:auto}
  .cover-strip{grid-template-columns:repeat(3,1fr)}
  .foia-stats{grid-template-columns:repeat(2,1fr)}
  .fhead{grid-template-columns:1fr}
  .fclock{flex-direction:row;align-items:baseline;justify-content:space-between;text-align:left;padding:10px 14px;gap:10px}
  .fclock .bar-wrap{display:none}
  .fbody-grid{grid-template-columns:1fr}
}
@media (max-width:760px){
  body.reader-page main.wrap{padding:0 4px;max-width:100%}
  body.reader-page .rbar{margin:8px 2px 8px;padding:7px 9px;gap:7px 9px;font-size:12px}
  body.reader-page .rbar h1.rt{min-width:115px;font-size:13px}
  .fbgrid,.dl-cards,.art-prevnext{grid-template-columns:1fr}
  .art-wrap{padding:0 10px}
  .wart{padding:20px 15px 28px;font-size:17px;line-height:1.64;border-radius:8px}
  .wart-chips,.wart-chips.cols-2,.wart-body .two,.wart-body .pc,.wart-body .wart-prof-row{grid-template-columns:1fr}
  .wart-body .wart-prof-media{max-width:240px}
  .wart-body figure[style*="width"]{width:auto !important}
  .wart-body img[style*="width"]{width:100% !important;max-width:100% !important;height:auto !important}
  .wart-body p[style*="font-size"]{font-size:inherit !important}
  .wart-body table[style*="font-size"]{font-size:14px !important}
  .abar{top:0;padding:7px 9px;gap:7px}
  .abar select{min-width:140px;max-width:none;flex:1 1 180px}
  .abar .abar-right{margin-left:0}
  .rbar{top:0}
}
@media (max-width:740px){
  header.top .top-in{padding:10px 14px 6px}
  header.top .top-row1{gap:8px}
  .brand{font-size:14.5px;letter-spacing:.05em;gap:7px;min-width:0}
  .brand-logo-mini{width:32px;height:32px}
  .header-actions{gap:5px}
  .nav-pill{padding:5px 8px;font-size:12px}
  .nav-pill kbd,.nav-pill.motion-btn{display:none}
}
@media (max-width:540px){
  .brand{font-size:13.5px;letter-spacing:.035em;gap:6px}
  .brand-logo-mini{width:28px;height:28px}
  #tv-search-open span{display:none}
  #tv-theme-lbl{display:none}
  .nav-pill{padding:5px 8px;min-width:34px;justify-content:center}
  .masthead-h1{font-size:clamp(36px,11vw,48px)}
  .stamp-line{font-size:10px;letter-spacing:.1em}
  .ledger-inner,.ledger-sub{justify-content:center;font-size:11.5px;gap:8px 14px}
}
@media (max-width:600px){
  .wrap{padding:0 16px}
  .tiles{grid-template-columns:1fr}
  .tiles.tiles-primary .tile:nth-child(5){grid-column:auto}
  .cover-strip{grid-template-columns:repeat(2,1fr)}
  .foia-stats{grid-template-columns:repeat(2,1fr);gap:10px}
  button.fstat{padding:11px 12px}
  .fstat .num{font-size:25px}
  .spotlight{padding:16px}
  .spotlight-cover{max-width:180px;margin:0 auto}
  .feature,.rp{grid-template-columns:1fr}
  .feature .tcard,.rp .tcard,.cover-frame{max-width:340px}
  .wart-body img[style*="width"]{width:100% !important;max-width:100% !important;height:auto !important}
  #tv-lightbox .lb-top{flex-direction:column;align-items:stretch;gap:8px}
  #tv-lightbox .lb-btns{justify-content:flex-end}
}

@media (prefers-reduced-motion: reduce){
  *,*::before,*::after{animation-duration:.01ms !important;animation-iteration-count:1 !important;transition-duration:.01ms !important;scroll-behavior:auto !important}
}

@media print{
  header.top,footer,.skip-link,.art-progress,.art-toc,.abar,.art-foot-nav,.art-crumb-bar,#tv-lightbox,#tv-search-modal,.foia-bar,.dl-filter,.dl-subfiles-callout,.btns{display:none !important}
  body{background:#fff !important;color:#000 !important;font-size:11pt;line-height:1.5}
  .wrap,.art-wrap,.wart{max-width:100% !important;padding:0 !important;margin:0 !important;border:0 !important;box-shadow:none !important;background:#fff !important}
  a{color:#000 !important;text-decoration:underline}
  .wart-body h2{break-after:avoid;page-break-after:avoid}
  .wart-body figure,.wart-body .callout,.wart-body .tbl-wrap{break-inside:avoid;page-break-inside:avoid}
}
'''

CSS_HASH = hashlib.sha256(CSS.encode('utf-8')).hexdigest()[:8]
_gp_path = os.path.join(ROOT, 'assets', 'global-player.js')
GP_HASH = hashlib.sha256(open(_gp_path, 'rb').read()).hexdigest()[:8] if os.path.exists(_gp_path) else '1'

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Lora:ital,wght@0,400;0,600;1,400&family=Rokkitt:wght@700;800&display=swap">'

THEME_BOOT_JS = '<script>(function(){try{var q=location.search.match(/[?&]theme=(dark|light)/);var s=localStorage.getItem("tv_site_theme")||localStorage.getItem("tv-timeline-theme");var t=(q&&q[1])||s||(window.matchMedia&&window.matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");document.documentElement.setAttribute("data-theme",t==="dark"?"dark":"light");if(localStorage.getItem("tv_motion")==="paused")document.documentElement.setAttribute("data-motion","paused");}catch(e){}})();</script>'

THEME_CTRL_JS = r'''<script>
(function(){
  var root = document.documentElement;
  var tBtn = document.getElementById('tv-theme-toggle');
  var tIco = document.getElementById('tv-theme-ico');
  var tLbl = document.getElementById('tv-theme-lbl');
  var mBtn = document.getElementById('tv-motion-toggle');
  var mIco = document.getElementById('tv-motion-ico');
  var mLbl = document.getElementById('tv-motion-lbl');

  function syncThemeUI(){
    var isDark = root.getAttribute('data-theme') === 'dark';
    if (tBtn) tBtn.setAttribute('aria-pressed', String(isDark));
    if (tIco) tIco.textContent = isDark ? '☀' : '☾';
    if (tLbl) tLbl.textContent = isDark ? 'Light' : 'Dark';
  }
  function setSiteTheme(mode, persist){
    var m = (mode === 'dark') ? 'dark' : 'light';
    root.setAttribute('data-theme', m);
    if (m === 'dark') document.body.classList.remove('theme-sepia');
    if (persist !== false) {
      try {
        localStorage.setItem('tv_site_theme', m);
        localStorage.setItem('tv-timeline-theme', m);
        if (m === 'dark') localStorage.setItem('tv_art_theme', 'dark');
        else if (localStorage.getItem('tv_art_theme') === 'dark') localStorage.setItem('tv_art_theme', 'parchment');
      } catch(e){}
    }
    syncThemeUI();
    window.dispatchEvent(new CustomEvent('tv-theme-change', { detail: m }));
  }
  window.tvSetSiteTheme = setSiteTheme;
  if (tBtn) {
    tBtn.addEventListener('click', function(){
      setSiteTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true);
    });
  }
  if (window.matchMedia) {
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    var onOsChange = function(ev){
      try {
        if (localStorage.getItem('tv_site_theme') || localStorage.getItem('tv-timeline-theme')) return;
      } catch(e){}
      setSiteTheme(ev.matches ? 'dark' : 'light', false);
    };
    if (mq.addEventListener) mq.addEventListener('change', onOsChange);
    else if (mq.addListener) mq.addListener(onOsChange);
  }
  syncThemeUI();

  function syncMotionUI(){
    var paused = root.getAttribute('data-motion') === 'paused';
    if (mBtn) mBtn.setAttribute('aria-pressed', String(paused));
    if (mIco) mIco.textContent = paused ? '▶' : '⏸';
    if (mLbl) mLbl.textContent = paused ? 'Paused' : 'Motion';
  }
  if (mBtn) {
    mBtn.addEventListener('click', function(){
      var next = root.getAttribute('data-motion') === 'paused' ? 'running' : 'paused';
      if (next === 'paused') root.setAttribute('data-motion', 'paused');
      else root.removeAttribute('data-motion');
      try { localStorage.setItem('tv_motion', next); } catch(e){}
      syncMotionUI();
    });
  }
  syncMotionUI();

  // Mobile/Tablet Top-Nav Option A: right-edge fade + clickable More cue + active-link auto-scroll
  var navWrap = document.querySelector('.top-nav-wrap');
  var topNav = navWrap && navWrap.querySelector('nav.top-nav');
  var moreBtn = navWrap && navWrap.querySelector('.nav-more-cue');
  if (navWrap && topNav) {
    function syncNavCue(){
      var hasOv = topNav.scrollWidth > topNav.clientWidth + 6;
      var atEnd = !hasOv || (topNav.scrollLeft + topNav.clientWidth >= topNav.scrollWidth - 8);
      navWrap.classList.toggle('has-overflow', hasOv);
      navWrap.classList.toggle('at-end', atEnd);
      if (moreBtn) moreBtn.hidden = (!hasOv || atEnd);
    }
    function revealActiveNav(){
      var cur = topNav.querySelector('a[aria-current="page"]');
      if (cur && topNav.scrollWidth > topNav.clientWidth + 6) {
        var target = Math.max(0, cur.offsetLeft - Math.round((topNav.clientWidth - cur.offsetWidth) / 2));
        topNav.scrollLeft = target;
      }
      syncNavCue();
    }
    if (moreBtn) {
      moreBtn.addEventListener('click', function(){
        var step = Math.max(160, Math.round(topNav.clientWidth * 0.65));
        topNav.scrollBy({ left: step, behavior: 'smooth' });
      });
    }
    topNav.addEventListener('scroll', syncNavCue, { passive: true });
    window.addEventListener('resize', syncNavCue, { passive: true });
    revealActiveNav();
    if (window.requestAnimationFrame) requestAnimationFrame(revealActiveNav);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(revealActiveNav);
  }
})();
</script>'''

SEARCH_SVG = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M13 13l4 4" stroke-linecap="round"/></svg>'

SEARCH_MODAL_HTML = r'''<div id="tv-search-modal" role="dialog" aria-modal="true" aria-label="Search site" data-root="__ROOT__">
  <div class="smod-box">
    <div class="smod-head">
      <input type="search" id="tv-search-in" placeholder="Search write-ups, sections, FOIA, podcast episodes, or Dropzone…" autocomplete="off" aria-label="Search Thoughts in the Vortex">
      <button type="button" id="tv-search-close">Close</button>
    </div>
    <div class="smod-meta"><span id="tv-search-stat">Type to search write-ups, sections, FOIA filings, 105 podcast episodes, or Dropzone</span><span>↑↓ navigate · Enter open · Esc close</span></div>
    <div class="smod-results" id="tv-search-res"></div>
  </div>
</div>
<script>
(function(){
  var modal = document.getElementById('tv-search-modal');
  var openBtn = document.getElementById('tv-search-open');
  var closeBtn = document.getElementById('tv-search-close');
  var inp = document.getElementById('tv-search-in');
  var resEl = document.getElementById('tv-search-res');
  var statEl = document.getElementById('tv-search-stat');
  if (!modal || !openBtn || !inp) return;
  var root = modal.getAttribute('data-root') || '';
  var idxData = null;
  var loading = false;
  var selIdx = -1;
  var lastFocus = null;

  function escHtml(s){
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }

  function loadIndex(){
    if (idxData || loading) return;
    loading = true;
    statEl.textContent = 'Loading search index…';
    fetch(root + '_search-index.json')
      .then(function(r){ if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function(data){
        idxData = Array.isArray(data) ? data : [];
        loading = false;
        runSearch();
      })
      .catch(function(){
        loading = false;
        statEl.textContent = 'Search index could not be loaded.';
      });
  }

  function openModal(){
    lastFocus = document.activeElement;
    modal.classList.add('open');
    loadIndex();
    setTimeout(function(){ inp.focus(); inp.select(); }, 20);
  }

  function closeModal(){
    modal.classList.remove('open');
    if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus();
  }

  function updateSel(newIdx){
    var links = resEl.querySelectorAll('a.smod-item');
    if (!links.length) { selIdx = -1; return; }
    selIdx = ((newIdx % links.length) + links.length) % links.length;
    links.forEach(function(a, i){
      a.classList.toggle('sel', i === selIdx);
      if (i === selIdx) a.scrollIntoView({ block: 'nearest' });
    });
  }

  function runSearch(){
    if (!idxData) return;
    var rawQ = (inp.value || '').trim();
    var q = rawQ.toLowerCase();
    selIdx = -1;
    if (!q) {
      var featured = idxData.filter(function(x){ return x.type === 'Write-up' || x.type === 'Explore'; }).slice(0, 12);
      renderGroups(featured, 'Quick links across the archive (105 podcast episodes & Dropzone searchable)', '');
      return;
    }
    var toks = q.split(/\s+/).filter(Boolean);
    var scored = [];
    for (var i = 0; i < idxData.length; i++) {
      var item = idxData[i];
      var tLow = (item.t || '').toLowerCase();
      var sLow = (item.s || '').toLowerCase();
      var mLow = (item.m || '').toLowerCase();
      var allTxt = tLow + ' ' + mLow + ' ' + sLow;
      var ok = true;
      var score = 0;
      for (var j = 0; j < toks.length; j++) {
        var tk = toks[j];
        if (allTxt.indexOf(tk) === -1) { ok = false; break; }
        if (tLow.indexOf(tk) !== -1) score += 6;
        if (mLow.indexOf(tk) !== -1) score += 3;
        if (sLow.indexOf(tk) !== -1) score += 1;
      }
      if (ok) {
        if (item.type === 'Write-up') score += 4;
        else if (item.type === 'Explore') score += 2;
        else if (item.type === 'Podcast') score += 1;
        scored.push({ score: score, item: item });
      }
    }
    scored.sort(function(a, b){ return b.score - a.score; });
    var top = scored.slice(0, 20).map(function(x){ return x.item; });
    renderGroups(top, scored.length + (scored.length === 1 ? ' direct match' : ' direct matches'), rawQ);
  }

  function renderGroups(list, summary, rawQ){
    statEl.textContent = summary;
    var order = ['Write-up', 'Section', 'FOIA', 'Podcast', 'Explore'];
    var labels = {
      'Write-up': 'Write-ups',
      'Section': 'Article Sections',
      'FOIA': 'FOIA Requests',
      'Podcast': 'Cooper Vortex Podcast (Partner Archive)',
      'Explore': 'Archive & Tools'
    };
    var byType = {};
    list.forEach(function(it){
      if (!byType[it.type]) byType[it.type] = [];
      byType[it.type].push(it);
    });
    var htmlOut = '';
    order.forEach(function(tp){
      if (!byType[tp] || !byType[tp].length) return;
      htmlOut += '<div class="smod-grp">' + labels[tp] + '</div>';
      byType[tp].forEach(function(it){
        var href = root + it.u;
        htmlOut += '<a class="smod-item" href="' + escHtml(href) + '"><div class="smod-item-t">' + escHtml(it.t) + '</div><div class="smod-item-m">' + escHtml(it.m) + '</div></a>';
      });
    });
    if (rawQ) {
      if (!list.length) {
        htmlOut += '<div class="smod-empty">No direct title matches in write-ups, FOIA filings, or episode summaries.</div>';
      }
      var encQ = encodeURIComponent(rawQ);
      htmlOut += '<div class="smod-grp">Deep Archive Search (Community &amp; Partner)</div>';
      htmlOut += '<a class="smod-item smod-jump" href="' + escHtml(root + 'dropzone/?q=' + encQ) + '"><div class="smod-item-t">Search Dropzone Archive for &ldquo;' + escHtml(rawQ) + '&rdquo; &rarr;</div><div class="smod-item-m">Search 64,378 archived Dropzone.com posts (2008&ndash;2025) &middot; Separate from primary FBI files</div></a>';
      htmlOut += '<a class="smod-item smod-jump" href="' + escHtml(root + 'podcast/?q=' + encQ) + '"><div class="smod-item-t">Search all 105 Cooper Vortex transcripts for &ldquo;' + escHtml(rawQ) + '&rdquo; &rarr;</div><div class="smod-item-m">Full-text search across 1.88M spoken words &middot; Partner archive</div></a>';
    } else if (!list.length) {
      htmlOut = '<div class="smod-empty">No matching pages, sections, or FOIA requests found.</div>';
    }
    resEl.innerHTML = htmlOut;
  }

  openBtn.addEventListener('click', openModal);
  closeBtn.addEventListener('click', closeModal);
  modal.addEventListener('click', function(e){ if (e.target === modal) closeModal(); });
  inp.addEventListener('input', runSearch);
  inp.addEventListener('keydown', function(e){
    if (e.key === 'ArrowDown') { e.preventDefault(); updateSel(selIdx + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); updateSel(selIdx - 1); }
    else if (e.key === 'Enter') {
      var links = resEl.querySelectorAll('a.smod-item');
      var target = selIdx >= 0 ? links[selIdx] : links[0];
      if (target) { e.preventDefault(); window.location.href = target.getAttribute('href'); }
    }
  });
  document.addEventListener('keydown', function(e){
    if (modal.classList.contains('open')) {
      if (e.key === 'Escape') { e.preventDefault(); closeModal(); }
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openModal();
      return;
    }
    var ae = document.activeElement;
    var tag = ae && ae.tagName;
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && tag !== 'INPUT' && tag !== 'TEXTAREA' && tag !== 'SELECT' && !(ae && ae.isContentEditable)) {
      e.preventDefault();
      openModal();
    }
  });
})();
</script>'''


def page(title, desc, body, depth=0, og_img=None, active='', canonical='', og_type='website', json_ld=None, wrap_cls='wrap'):
  up = '../' * depth
  clean_desc = trunc_words(desc, 190)
  img_path = og_img or 'assets/og-share.jpg'
  img_url = f'{BASE_URL}/{img_path}'
  og_img_extra = '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Thoughts in the Vortex — D.B. Cooper FBI Vault research">' if img_path == 'assets/og-share.jpg' else ''
  canon_tag = ''
  og_url_tag = ''
  if canonical is not None:
    c_url = f'{BASE_URL}/{canonical}'
    canon_tag = f'<link rel="canonical" href="{E(c_url)}">'
    og_url_tag = f'<meta property="og:url" content="{E(c_url)}">'
  ld_tag = f'<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>' if json_ld else ''

  nav_items = [
    ('starter', 'Starter Pack', f'{up}db-cooper-starter-pack/'),
    ('writeups', 'Write-ups', f'{up}writeups/'),
    ('timeline', 'Timeline', f'{up}timeline/'),
    ('subfiles', 'Subfiles', f'{up}subfiles/'),
    ('downloads', 'FBI Files', f'{up}downloads/'),
    ('foia', 'FOIA', f'{up}foia/'),
    ('dropzone', 'Dropzone', f'{up}dropzone/'),
    ('podcast', 'Podcast', f'{up}podcast/'),
    ('feedback', 'Feedback', f'{up}feedback/'),
  ]
  nav_html = ''.join(
    f'<a href="{href}"' + (' aria-current="page"' if key == active else '') + f'>{label}</a>'
    for key, label, href in nav_items
  )
  search_html = SEARCH_MODAL_HTML.replace('__ROOT__', up)

  gp_tag = '' if active == 'podcast' else f'<script src="{up}assets/global-player.js?v={GP_HASH}" defer></script>'

  return f'''<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(clean_desc)}"><meta name="robots" content="index, follow, max-image-preview:large">
{canon_tag}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(clean_desc)}"><meta property="og:type" content="{E(og_type)}">{og_url_tag}<meta property="og:image" content="{E(img_url)}">{og_img_extra}
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(clean_desc)}"><meta name="twitter:image" content="{E(img_url)}">
<link rel="icon" href="{up}favicon.ico" sizes="32x32"><link rel="icon" href="{up}assets/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png" sizes="180x180"><link rel="alternate" type="application/rss+xml" title="{E(S["site_title"])}" href="{up}feed.xml">
{THEME_BOOT_JS}{FONTS}<link rel="stylesheet" href="{up}assets/site.css?v={CSS_HASH}">{ld_tag}</head><body>
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="top"><div class="wrap top-in"><div class="top-row1"><a class="brand" href="{up or './'}"><span class="brand-logo-mini" aria-hidden="true"><img class="brand-mini-vortex" src="{up}assets/vortex_medallion.webp" alt="" width="40" height="40"><img class="brand-mini-brain" src="{up}assets/brain_emblem.webp" alt="" width="24" height="24"></span><span>Thoughts in the Vortex</span></a><div class="header-actions"><button type="button" class="nav-pill theme-btn" id="tv-theme-toggle" aria-pressed="false" aria-label="Switch light or dark theme"><span id="tv-theme-ico" aria-hidden="true">☾</span><span id="tv-theme-lbl">Dark</span></button><button type="button" class="nav-pill motion-btn" id="tv-motion-toggle" aria-pressed="false" aria-label="Pause or resume logo animation"><span id="tv-motion-ico" aria-hidden="true">⏸</span><span id="tv-motion-lbl">Motion</span></button><button type="button" class="nav-pill" id="tv-search-open" aria-label="Search site">{SEARCH_SVG}<span>Search</span><kbd>/</kbd></button></div></div><div class="top-nav-wrap"><nav class="top-nav" aria-label="Primary">{nav_html}</nav><button type="button" class="nav-more-cue" aria-label="Scroll navigation to more sections" hidden>More ›</button></div></div></header>
<main id="main-content" class="{wrap_cls}">{body}</main>
<footer><div class="wrap"><nav class="foot-nav" aria-label="Footer navigation"><a href="{up or './'}">Home</a><a href="{up}db-cooper-starter-pack/">Starter Pack</a><a href="{up}writeups/">Write-ups</a><a href="{up}timeline/">Timeline</a><a href="{up}subfiles/">Subfiles</a><a href="{up}downloads/">FBI Files</a><a href="{up}foia/">FOIA</a><span class="foot-sep" aria-hidden="true">·</span><a href="{up}dropzone/">Dropzone Archive</a><a href="{up}podcast/">Cooper Vortex Podcast</a><span class="foot-sep" aria-hidden="true">·</span><a href="{up}feedback/">Feedback</a></nav><div class="foot-copy">Thoughts in the Vortex · Research on NORJAK / Northwest Orient Flight 305 from the <a href="https://vault.fbi.gov/D-B-Cooper%20" target="_blank" rel="noopener">FBI Vault D.B. Cooper files</a>. Citations read Vault part / PDF page / Bates number.</div></div></footer>
{search_html}{THEME_CTRL_JS}{gp_tag}
</body></html>'''


def rd(f, title, up=''):
  return f'{up}read/?f={quote(f)}&t={quote(title)}'


def has_art(slug):
  return os.path.exists(os.path.join(ROOT, '_src', 'articles', f'{slug}.html'))


def art_href(slug, up=''):
  return f'{up}r/{quote(slug)}/read/'


def tcard(it, href=None, cls='tcard'):
  ch = ''.join(f'<div class="ch {c}"><b>{E(a)}</b>{E(b)}</div>' for a, b, c in it.get('chips', []))
  tag = 'a' if href else 'div'
  h = f' href="{href}"' if href else ''
  return f'<{tag} class="{cls}"{h}><div class="in"><div class="ser">{E(it.get("series",""))}</div><div class="tt">{E(it["title"])}</div><div class="st">{E(it["subtitle"])}</div>{ch}</div></{tag}>'


def card(it, up=''):
  cov = it.get('cover', '')
  cov_img = f'<img class="card-cover" src="{up}assets/covers/{E(cov)}" alt="{E(it["title"])} cover preview" loading="lazy">' if cov else ''
  return f'''<a class="card" href="{up}r/{it["slug"]}/">{cov_img}{tcard(it)}<div class="meta">{"Report" if it["kind"]=="report" else "Source packet"} · {E(it["date"])}</div></a>'''


items = S['items']
reports = [i for i in items if i['kind'] == 'report']
feat = next((i for i in items if i.get('featured')), items[0])
reqs_all = S.get('foia', {}).get('requests', [])
nfoia = len(reqs_all)
parts_path = os.path.join(ROOT, '_src', 'parts.json')
PARTS_ALL = json.load(open(parts_path, encoding='utf-8')) if os.path.exists(parts_path) else []
TOTAL_VAULT_PAGES = sum(n for _, _, n in PARTS_ALL) if PARTS_ALL else 44755
TOTAL_VAULT_PARTS = len(PARTS_ALL) if PARTS_ALL else 123

# Load Cooper Vortex Podcast metadata & episodes for homepage ledger and global search index
podcast_json_path = os.path.join(ROOT, 'podcast', 'episodes.json')
PODCAST_DATA = json.load(open(podcast_json_path, encoding='utf-8')) if os.path.exists(podcast_json_path) else {}
PODCAST_EPS = PODCAST_DATA.get('episodes', []) if isinstance(PODCAST_DATA, dict) else []
PODCAST_META = PODCAST_DATA.get('meta', {}) if isinstance(PODCAST_DATA, dict) else {}
PODCAST_COUNT = int(PODCAST_META.get('episode_count') or len(PODCAST_EPS) or 105)
PODCAST_HOURS = float(PODCAST_META.get('total_hours') or 189.1)
PODCAST_WORDS = int(PODCAST_META.get('total_words') or 1881422)
PODCAST_WORDS_SHORT = f'{PODCAST_WORDS / 1_000_000:.2f}M'

# Collect search index entries and sitemap URLs as we build
search_index = [
  {'t': 'D.B. Cooper Starter Pack (Who Was D.B. Cooper?)', 'type': 'Explore', 'u': 'db-cooper-starter-pack/', 'm': 'Plain-English front door to Flight 305, sketches A & B, evidence, myths vs. reality, and site tools', 's': 'db cooper starter pack who was db cooper norjak flight 305 composite sketch a b parachutes tena bar money tie clip myths reality tina mucklow florence schaffner beginner guide'},
  {'t': 'Write-ups', 'type': 'Explore', 'u': 'writeups/', 'm': 'All long-form NORJAK investigative reports', 's': S.get('intro', '')},
  {'t': S['timeline']['title'], 'type': 'Explore', 'u': S['timeline']['href'], 'm': 'Interactive minute-by-minute Flight 305 timeline (246 entries)', 's': S['timeline']['summary']},
  {'t': 'Subfiles Explorer (1–1,062)', 'type': 'Explore', 'u': 'subfiles/', 'm': 'All 1,062 NORJAK suspect and investigative subfiles with 40 portraits and 5,368 FBI pages', 's': 'subfiles suspects portraits redaction finder cohorts 1062 work copy'},
  {'t': 'FBI Files (OCR Text & Database)', 'type': 'Explore', 'u': 'downloads/', 'm': f'All {TOTAL_VAULT_PARTS} FBI Vault parts, {TOTAL_VAULT_PAGES:,} pages searchable OCR text and SQLite downloads', 's': f'downloads ocr sqlite zip fbi vault {TOTAL_VAULT_PARTS} parts {TOTAL_VAULT_PAGES} pages'},
  {'t': 'FOIA Tracker', 'type': 'Explore', 'u': 'foia/', 'm': f'{nfoia} primary-source FBI FOIA requests with live daily counters', 's': S.get('foia', {}).get('intro', '')},
  {'t': 'Dropzone Archive (2008–2025)', 'type': 'Explore', 'u': 'dropzone/', 'm': 'Search 64,378 archived community posts from the original Dropzone.com D.B. Cooper thread (separate from FBI files)', 's': 'dropzone skydiveforum forum archive 64378 posts georger skyjack71 ckret 377 snowmman community history'},
  {'t': 'The Cooper Vortex Podcast Archive', 'type': 'Explore', 'u': 'podcast/', 'm': f'Search all {PODCAST_COUNT} episodes and full speaker-labeled transcripts of Darren Schaefer\'s The Cooper Vortex podcast with suspect % badges and Podbean playback', 's': 'cooper vortex podcast darren schaefer transcripts episodes audio guests suspects podbean russell colbert'},
  {'t': 'Feedback & Suggestions', 'type': 'Explore', 'u': 'feedback/', 'm': 'Submit anonymous corrections, leads, or future topic ideas', 's': 'feedback anonymous suggestions tips'},
]

# Index all Cooper Vortex Podcast episodes into _search-index.json
for ep in PODCAST_EPS:
  ep_num = ep.get('ep')
  ep_title = (ep.get('title') or '').strip()
  if not ep_num or not ep_title:
    continue
  ep_guests = [g.strip() for g in (ep.get('guests') or []) if g and str(g).strip()]
  ep_suspects = [sd.get('name', '').strip() for sd in (ep.get('suspect_details') or [])[:5] if sd.get('name')]
  if not ep_suspects:
    ep_suspects = [str(x).strip() for x in (ep.get('suspects') or [])[:5] if str(x).strip()]
  ep_topics = [str(x).strip() for x in (ep.get('topics') or [])[:4] if str(x).strip()]
  ep_dur = (ep.get('dur') or '').strip()
  ep_summary = trunc_words(ep.get('summary') or '', 160)
  meta_parts = [f'Ep. {ep_num}']
  if ep_guests:
    meta_parts.append(', '.join(ep_guests[:2]))
  if ep_dur:
    meta_parts.append(ep_dur)
  if ep_suspects:
    meta_parts.append('Suspects: ' + ', '.join(ep_suspects[:3]))
  search_index.append({
    't': f'EP {ep_num}: {ep_title}',
    'type': 'Podcast',
    'u': f'podcast/?ep={ep_num}',
    'm': ' · '.join(meta_parts),
    's': ' '.join(filter(None, [
      f'episode {ep_num} ep {ep_num}',
      ' '.join(ep_guests),
      ' '.join(ep_suspects),
      ' '.join(ep_topics),
      ep_summary,
    ])),
  })

sitemap_urls = [
  f'{BASE_URL}/',
  f'{BASE_URL}/db-cooper-starter-pack/',
  f'{BASE_URL}/writeups/',
  f'{BASE_URL}/timeline/',
  f'{BASE_URL}/subfiles/',
  f'{BASE_URL}/downloads/',
  f'{BASE_URL}/foia/',
  f'{BASE_URL}/dropzone/',
  f'{BASE_URL}/podcast/',
  f'{BASE_URL}/feedback/',
]

# Build /writeups/index.html
U = '../'
fbtn = (f'<a class="btn" href="{art_href(feat["slug"], U)}">Read article (mobile-friendly)</a>' if has_art(feat['slug']) else '') + ''.join(
  f'<a class="btn{" alt" if (k or has_art(feat["slug"])) else ""}" href="{rd(f, feat["title"] if k==0 else feat["title"]+" · Companion", U)}">{E(lbl.replace("Read the report", "Print edition") if has_art(feat["slug"]) and k==0 else lbl)}</a>'
  for k, (lbl, f) in enumerate(feat['files'])
)
other_reports = [i for i in reports if i['slug'] != feat['slug']]
other_kicker = 'Earlier reports' if other_reports else 'All reports'
other_grid = ''.join(card(i, U) for i in other_reports)
packets = (
  '<div class="kicker" id="packets">Source packets: the FBI pages, highlighted</div><div class="grid">'
  + ''.join(card(i, U) for i in items if i['kind'] == 'packet')
  + '</div>'
) if any(i['kind'] == 'packet' for i in items) else ''

feat_cov_html = f'<a class="cover-frame" href="../r/{feat["slug"]}/"><img src="../assets/covers/{E(feat["cover"])}" alt="{E(feat["title"])} cover"></a>' if feat.get('cover') else ''

other_reports_section = f'<div class="kicker" id="reports">{other_kicker}</div><div class="grid">{other_grid}</div>' if other_reports else ''

wbody = f'''<div class="crumb"><a href="../">Home</a> › Write-ups</div>
<h1>Write-ups</h1><p class="lede">{E(S["intro"])}</p>
<div class="kicker">Latest report</div>
<div class="feature"><div class="feature-media">{feat_cov_html}{tcard(feat, "../r/"+feat["slug"]+"/")}</div><div>
<div class="meta">Featured Report · {E(feat["date"])}</div><h2 style="margin:4px 0 2px;font-size:26px"><a href="../r/{feat["slug"]}/" style="text-decoration:none">{E(feat["title"])}</a></h2><p class="sub">{E(feat["subtitle"])}</p>
<p>{E(feat["summary"])}</p><div class="btns">{fbtn}<a class="btn alt" href="../r/{feat["slug"]}/">More about this report</a></div></div></div>
{other_reports_section}
{packets}
<div class="kicker" id="about">About the write-ups</div>
<div class="about"><p style="margin-top:0">Everything here comes from the FBI's own NORJAK file as released on the <a href="https://vault.fbi.gov/D-B-Cooper%20" target="_blank" rel="noopener">FBI Vault</a>, plus clearly marked outside sources. A citation like <code>110 / 267 / 566</code> means Vault Part 110, PDF page 267, Bates stamp DB Cooper-566, so you can open the page and read it yourself.</p>
<p style="margin-bottom:0">Every report links directly to the FBI Vault pages it cites, and selected reports also include companion PDFs reproducing every cited FBI page labeled with its Vault Part, PDF page, and Bates number.</p></div>'''

# Build /index.html (Home — Locked B2 Dual-Theme Gold-Interactive Design)
home_spot_art = art_href(feat['slug']) if has_art(feat['slug']) else f'r/{feat["slug"]}/'
home_spot_btns = (
  (f'<a class="btn" href="{art_href(feat["slug"])}">Read Mobile Article</a>' if has_art(feat['slug']) else '')
  + f'<a class="btn alt" href="{rd(feat["files"][0][1], feat["title"])}">Print PDF</a>'
  + f'<a class="btn alt" href="r/{feat["slug"]}/">Report Overview</a>'
)
home_spot_cov = f'<a class="spotlight-cover" href="{home_spot_art}"><img src="assets/covers/{E(feat["cover"])}" alt="{E(feat["title"])} cover"></a>' if feat.get('cover') else ''
home_spot_chips = ''.join(
  f'<div class="ev-chip {E(c)}"><b>{E(a)}</b><span>{E(b)}</span></div>'
  for a, b, c in feat.get('chips', [])[:3]
)
home_spot_chips_html = f'<div class="evidence-chips">{home_spot_chips}</div>' if home_spot_chips else ''

def short_month_year(dstr):
  m = _re.search(r'([A-Za-z]+)\s+(\d{4})', str(dstr))
  return f'{m.group(1)[:3]} {m.group(2)}' if m else str(dstr)

n_rep = len(reports)
gallery_cards = ''.join(
  f'<a class="issue-card" href="{art_href(r["slug"]) if has_art(r["slug"]) else "r/" + r["slug"] + "/"}">'
  f'<div class="issue-head"><span>No. {n_rep - k:02d}</span><span>{E(short_month_year(r.get("date","")))}</span></div>'
  f'<div class="issue-img-wrap"><img src="assets/covers/{E(r["cover"])}" alt="{E(r["title"])} cover" loading="lazy"></div>'
  f'<div class="issue-title">{E(r["title"])}</div></a>'
  for k, r in enumerate(reports) if r.get('cover')
)

vortex_o_svg = (
  '<svg class="vortex-o-glyph" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" role="presentation">'
  '<circle class="vortex-o-ring" cx="50" cy="50" r="39" stroke-width="16.5"/>'
  '<g class="vortex-o-swirl" stroke-linecap="round">'
  '<path class="vortex-o-s1" d="M 50 24 C 66 24, 76 36, 74 51 C 72 64, 60 72, 48 69 C 38 66, 33 56, 37 47 C 40 41, 47 39, 53 42 C 57 44, 58 49, 55 53" stroke-width="4.4" opacity="0.95"/>'
  '<path class="vortex-o-s2" d="M 50 76 C 34 76, 24 64, 26 49 C 28 36, 40 28, 52 31 C 62 34, 67 44, 63 53 C 60 59, 53 61, 47 58" stroke-width="3.6" opacity="0.85"/>'
  '<circle class="vortex-o-dot" cx="50" cy="50" r="3.8"/>'
  '</g></svg>'
)

body = f'''<section class="masthead-banner" aria-label="Thoughts in the Vortex">
  <div class="wrap banner-grid">
    <div class="emblem-stage" aria-label="Animated Thoughts in the Vortex medallion">
      <div class="emblem-vortex" aria-hidden="true"><img src="assets/vortex_medallion.webp" alt="" width="300" height="300"></div>
      <div class="emblem-brain"><img src="assets/brain_emblem.webp" alt="Thoughts in the Vortex brain emblem" width="160" height="132"></div>
    </div>
    <div>
      <div class="stamp-line"><span class="stamp-tag">NORJAK</span><span>Northwest Orient Flight 305 · Nov 24, 1971 · FBI File 164A-SE-59</span></div>
      <h1 class="masthead-h1" aria-label="Thoughts in the Vortex"><span class="word-top">Thoughts in the</span><span class="vortex-word" aria-hidden="true">V{vortex_o_svg}RTEX</span></h1>
      <p class="masthead-lead">Forensic D.B. Cooper research built directly from the FBI Vault archive. Every timeline minute, lab sheet, and suspect subfile is tied to its Vault part, PDF page, and Bates stamp.</p>
      <div class="banner-actions">
        <a class="btn gold-btn" href="db-cooper-starter-pack/">New Here? D.B. Cooper Starter Pack →</a>
        <a class="btn" href="{home_spot_art}">Read Latest: {E(feat["title"].split(" - ")[0])}</a>
        <a class="btn alt" href="{S["timeline"]["href"]}">Open Flight 305 Timeline</a>
        <a class="btn alt" href="subfiles/">Browse 1,062 Subfiles</a>
      </div>
    </div>
  </div>
</section>
<div class="ledger-bar">
  <div class="wrap ledger-stack">
    <div class="ledger-inner">
      <span class="ledger-item"><b>{TOTAL_VAULT_PAGES:,}</b> FBI Vault Pages</span>
      <span class="ledger-item"><b>1,062</b> Indexed Subfiles</span>
      <span class="ledger-item"><b>246</b> Timeline Entries</span>
      <span class="ledger-item"><b>{n_rep}</b> Reports</span>
      <span class="ledger-item"><b>{nfoia}</b> FOIA Filings</span>
    </div>
    <div class="ledger-sub">
      <span class="ledger-badge">Community &amp; Partner</span>
      <span class="ledger-item"><b>64,378</b> Dropzone Posts (2008–2025)</span>
      <span class="ledger-item"><b>{PODCAST_COUNT}</b> Podcast Episodes</span>
      <span class="ledger-item"><b>{PODCAST_WORDS_SHORT}</b> Spoken Words</span>
    </div>
  </div>
</div>
<div class="home-canvas">
  <div class="wrap">
    <section class="feedback-band" style="margin-bottom:34px;border-color:var(--gold-border);border-left:4px solid var(--gold-top)" aria-label="D.B. Cooper Starter Pack">
      <p><b>New to D.B. Cooper?</b> Start with the condensed, plain-English <b>D.B. Cooper Starter Pack</b> covering Flight 305, Composite Sketches A &amp; B, the physical evidence, and common myths vs. reality.</p>
      <a href="db-cooper-starter-pack/" style="border-color:var(--gold-border);color:var(--gold-text)">Open the Starter Pack →</a>
    </section>

    <div class="section-rule"><span>Latest Investigation · {E(feat["date"])}</span></div>
    <section class="spotlight" aria-label="Latest investigation">
      {home_spot_cov}
      <div>
        <div class="spotlight-kicker"><span class="dot"></span><span>{E(feat.get("series","NORJAK · Flight 305"))}</span></div>
        <h2><a href="{home_spot_art}">{E(feat["title"])}</a></h2>
        <p class="spot-sub">{E(feat["subtitle"])}</p>
        <p class="spot-sum">{E(feat["summary"])}</p>
        {home_spot_chips_html}
        <div class="btns">{home_spot_btns}</div>
      </div>
    </section>

    <div class="section-rule"><span>Primary FBI Vault Research · 01–05</span></div>
    <nav class="tiles tiles-primary" aria-label="Primary FBI Vault research">
      <a class="tile" href="writeups/"><span class="tile-idx"><span>01 · {n_rep} Investigations</span></span><span class="tk">Write-ups</span><span class="td">{n_rep} long-form primary-source investigations on Flight 305, DNA testing, Elsinore, parachutes, and Tena Bar, each tied directly to FBI Vault scans.</span><span class="tg">Read reports →</span></a>
      <a class="tile interactive" href="{S["timeline"]["href"]}"><span class="tile-idx"><span>02 · 246 Entries</span><span class="interactive-pill">Interactive</span></span><span class="tk">Flight 305 Timeline</span><span class="td">Minute by minute from Portland boarding to Reno touchdown, each entry paired beside the source FBI page it comes from.</span><span class="tg">Open the wheel →</span></a>
      <a class="tile interactive" href="subfiles/"><span class="tile-idx"><span>03 · Folders 1–1,062</span><span class="interactive-pill">Interactive</span></span><span class="tk">Subfiles Explorer</span><span class="td">Every NORJAK suspect and investigative subfile, named and searchable, with 40 suspect portraits and 5,368 linked FBI pages.</span><span class="tg">Explore subfiles →</span></a>
      <a class="tile" href="downloads/"><span class="tile-idx"><span>04 · {TOTAL_VAULT_PARTS} Vault Parts · {TOTAL_VAULT_PAGES:,} Pages</span></span><span class="tk">Searchable FBI Files</span><span class="td">Full OCR text pack and SQLite database across all {TOTAL_VAULT_PAGES:,} released pages, with direct links to every scan on vault.fbi.gov.</span><span class="tg">Download &amp; search →</span></a>
      <a class="tile" href="foia/"><span class="tile-idx"><span>05 · {nfoia} Active Filings</span></span><span class="tk">FOIA Tracker</span><span class="td">{nfoia} active FOIA requests hunting missing serials, DNA bench notes, radio tapes, and unredacted files, with live daily wait counters.</span><span class="tg">Track requests →</span></a>
    </nav>

    <div class="section-rule section-rule-prov"><span>Community &amp; Partner Archives · 06–07</span><span class="prov-badge">Separate from Primary FBI Files</span></div>
    <nav class="tiles tiles-community" aria-label="Community and partner archives">
      <a class="tile interactive" href="dropzone/"><span class="tile-idx"><span>06 · 2008–2025 · 64,378 Posts</span><span class="interactive-pill">Community</span></span><span class="tk">Dropzone Archive</span><span class="td">Preserved Dropzone.com D.B. Cooper mega-thread (2,576 pages). Searchable offline with 628 personal details redacted inline.</span><span class="tg">Search forum history →</span></a>
      <a class="tile interactive" href="podcast/"><span class="tile-idx"><span>07 · {PODCAST_COUNT} Episodes · {PODCAST_HOURS:.1f} Hrs</span><span class="interactive-pill">Partner</span></span><span class="tk">The Cooper Vortex Archive</span><span class="td">Speaker-labeled transcripts of Darren Schaefer's podcast with suspect % shares, FBI Subfile links, and direct Podbean audio.</span><span class="tg">Search podcast transcripts →</span></a>
    </nav>

    <div class="section-rule"><span>Published Investigations · Issues 01–{n_rep:02d}</span></div>
    <section class="cover-strip" aria-label="Published investigations">{gallery_cards}</section>

    <section class="feedback-band">
      <p>Thoughts on a write-up, a Vault serial worth auditing, or a topic you would like covered next?</p>
      <a href="feedback/">Leave feedback or a lead →</a>
    </section>
  </div>
</div>'''

home_ld = {
  '@context': 'https://schema.org',
  '@type': 'WebSite',
  'name': S['site_title'],
  'url': f'{BASE_URL}/',
  'description': S['tagline'],
  'about': {'@type': 'Person', 'name': 'D. B. Cooper', 'sameAs': 'https://www.wikidata.org/wiki/Q299807'},
}

os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
os.makedirs(os.path.join(ROOT, 'writeups'), exist_ok=True)
open(os.path.join(ROOT, 'assets', 'site.css'), 'w', encoding='utf-8').write(CSS)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(
  page(S['site_title'] + ' · D.B. Cooper research', S['tagline'], body, 0, 'assets/og-share.jpg', active='', canonical='', json_ld=home_ld, wrap_cls='home-main')
)
open(os.path.join(ROOT, 'writeups', 'index.html'), 'w', encoding='utf-8').write(
  page('Write-ups · Thoughts in the Vortex', S['intro'], wbody, 1, 'assets/og-share.jpg', active='writeups', canonical='writeups/')
)

ART_WIDGET_JS = r'''<div id="tv-lightbox" role="dialog" aria-modal="true" aria-label="Document image viewer">
  <div class="lb-top">
    <span id="lb-cap">Tap image to toggle 175% zoom</span>
    <div class="lb-btns">
      <button type="button" class="lb-close lb-zoom" id="lb-zoom">Toggle Zoom</button>
      <button type="button" class="lb-close" id="lb-close">Close ×</button>
    </div>
  </div>
  <div class="lb-stage" id="lb-stage"><img id="lb-img" src="" alt="Enlarged figure"></div>
</div>
<script>
(function(){
  var sel = document.getElementById('art-sec-jump');
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.art-toc a[href^="#"]'));
  var progBar = document.getElementById('art-progress-bar');
  var artEl = document.querySelector('.wart');

  if (sel) {
    sel.addEventListener('change', function(){
      var id = sel.value;
      if (!id) return;
      var el = document.getElementById(id);
      if (el) el.scrollIntoView({behavior:'smooth', block:'start'});
    });
  }

  function setActiveSec(id){
    if (!id) return;
    tocLinks.forEach(function(a){
      var match = a.getAttribute('href') === '#' + id;
      a.classList.toggle('active', match);
      if (match) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
    if (sel && document.activeElement !== sel) {
      for (var i = 0; i < sel.options.length; i++) {
        if (sel.options[i].value === id) { sel.selectedIndex = i; break; }
      }
    }
  }

  var secTargets = [];
  var topCov = document.getElementById('top-cover');
  if (topCov) secTargets.push(topCov);
  document.querySelectorAll('.wart h2[id]').forEach(function(h){ secTargets.push(h); });
  if (secTargets.length && 'IntersectionObserver' in window) {
    var secObs = new IntersectionObserver(function(entries){
      var vis = entries.filter(function(en){ return en.isIntersecting; });
      if (vis.length) {
        vis.sort(function(a, b){ return a.boundingClientRect.top - b.boundingClientRect.top; });
        setActiveSec(vis[0].target.id);
      }
    }, { rootMargin: '-64px 0px -65% 0px', threshold: 0 });
    secTargets.forEach(function(el){ secObs.observe(el); });
  }

  function updateProgress(){
    if (!progBar || !artEl) return;
    var r = artEl.getBoundingClientRect();
    var total = Math.max(1, artEl.offsetHeight - window.innerHeight * 0.7);
    var pct = Math.max(0, Math.min(100, ((-r.top) / total) * 100));
    progBar.style.width = pct.toFixed(1) + '%';
  }
  window.addEventListener('scroll', updateProgress, { passive: true });
  window.addEventListener('resize', updateProgress);
  updateProgress();

  // Text size toggle
  var szBtns = document.querySelectorAll('[data-art-sz]');
  function applySz(sz){
    document.body.classList.remove('art-sm','art-lg');
    if (sz === 'sm') document.body.classList.add('art-sm');
    if (sz === 'lg') document.body.classList.add('art-lg');
    szBtns.forEach(function(b){
      var on = b.getAttribute('data-art-sz') === sz;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try { localStorage.setItem('tv_art_sz', sz); } catch(e){}
  }
  var initSz = 'md';
  try { initSz = localStorage.getItem('tv_art_sz') || 'md'; } catch(e){}
  applySz(initSz);
  szBtns.forEach(function(b){
    b.addEventListener('click', function(){ applySz(b.getAttribute('data-art-sz')); });
  });

  // Reading theme toggle (Parchment / Sepia / Dark — synced with global site theme)
  var thBtns = document.querySelectorAll('[data-art-theme]');
  function syncArtThemeUI(th){
    document.body.classList.remove('theme-sepia');
    if (th === 'sepia') document.body.classList.add('theme-sepia');
    thBtns.forEach(function(b){
      var on = b.getAttribute('data-art-theme') === th;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }
  function applyTheme(th){
    try { localStorage.setItem('tv_art_theme', th); } catch(e){}
    if (typeof window.tvSetSiteTheme === 'function') {
      window.tvSetSiteTheme(th === 'dark' ? 'dark' : 'light');
    } else {
      document.documentElement.setAttribute('data-theme', th === 'dark' ? 'dark' : 'light');
    }
    syncArtThemeUI(th);
  }
  var initTh = 'parchment';
  try {
    var at = localStorage.getItem('tv_art_theme');
    if (document.documentElement.getAttribute('data-theme') === 'dark') initTh = 'dark';
    else if (at === 'sepia') initTh = 'sepia';
    else initTh = 'parchment';
  } catch(e){}
  syncArtThemeUI(initTh);
  thBtns.forEach(function(b){
    b.addEventListener('click', function(){ applyTheme(b.getAttribute('data-art-theme')); });
  });
  window.addEventListener('tv-theme-change', function(ev){
    var m = ev && ev.detail;
    syncArtThemeUI(m === 'dark' ? 'dark' : (document.body.classList.contains('theme-sepia') ? 'sepia' : 'parchment'));
  });

  // Table horizontal scroll cues
  function checkTables(){
    document.querySelectorAll('.wart-body .tbl-wrap').forEach(function(tw){
      var canScroll = tw.scrollWidth > tw.clientWidth + 6;
      tw.classList.toggle('can-scroll', canScroll);
      var hint = tw.previousElementSibling;
      if (!hint || !hint.classList.contains('tbl-swipe-hint')) {
        hint = document.createElement('div');
        hint.className = 'tbl-swipe-hint';
        hint.textContent = 'Swipe table →';
        tw.parentNode.insertBefore(hint, tw);
      }
      hint.classList.toggle('show', canScroll);
      if (!tw._tvBound) {
        tw._tvBound = true;
        tw.addEventListener('scroll', function(){
          var atEnd = tw.scrollLeft + tw.clientWidth >= tw.scrollWidth - 8;
          tw.classList.toggle('scrolled-end', atEnd);
        }, { passive: true });
      }
    });
  }
  checkTables();
  window.addEventListener('resize', checkTables);

  // Related FOIA appeal countdown badges
  document.querySelectorAll('[data-appeal-badge]').forEach(function(el){
    var str = el.getAttribute('data-appeal-badge');
    if (!str) return;
    var p = str.split('-');
    var target = new Date(parseInt(p[0],10), parseInt(p[1],10)-1, parseInt(p[2],10));
    var now = new Date();
    var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var left = Math.ceil((target - today) / 86400000);
    if (left > 0) el.textContent = left + (left === 1 ? ' day left to appeal' : ' days left to appeal');
    else if (left === 0) el.textContent = 'Appeal deadline today';
    else el.textContent = 'Appeal window closed';
  });

  // Accessible Tap-to-Zoom Lightbox with dynamic captions & focus restoration
  var lb = document.getElementById('tv-lightbox');
  var lbImg = document.getElementById('lb-img');
  var lbCap = document.getElementById('lb-cap');
  var lbStage = document.getElementById('lb-stage');
  var lbClose = document.getElementById('lb-close');
  var lbZoom = document.getElementById('lb-zoom');
  var lastTrigger = null;

  function findCaption(im){
    var fig = im.closest('figure');
    if (fig) {
      var fc = fig.querySelector('figcaption');
      if (fc && fc.textContent.trim()) return fc.textContent.trim();
      var hd = fig.querySelector('.hd b, .snippet-title');
      if (hd && hd.textContent.trim()) return hd.textContent.trim();
    }
    var alt = (im.getAttribute('alt') || '').trim();
    return alt || 'Tap image to toggle 175% zoom';
  }

  function openLb(im){
    lastTrigger = document.activeElement;
    lbImg.src = im.src;
    lbImg.alt = im.alt || 'Enlarged figure';
    lbCap.textContent = findCaption(im);
    lbStage.classList.remove('zoomed');
    lbZoom.textContent = 'Zoom 175%';
    lb.classList.add('open');
    lbClose.focus();
  }

  function closeLb(){
    lb.classList.remove('open');
    lbImg.src = '';
    if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus();
  }

  document.querySelectorAll('.wart img[data-zoomable]').forEach(function(im){
    im.setAttribute('tabindex', '0');
    im.setAttribute('role', 'button');
    if (!im.getAttribute('aria-label')) {
      im.setAttribute('aria-label', 'Inspect enlarged image: ' + (im.alt || 'figure'));
    }
    im.addEventListener('click', function(){ openLb(im); });
    im.addEventListener('keydown', function(e){
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openLb(im); }
    });
  });

  function toggleZoom(){
    var z = lbStage.classList.toggle('zoomed');
    lbZoom.textContent = z ? 'Fit Screen' : 'Zoom 175%';
  }

  lbClose.addEventListener('click', closeLb);
  lbZoom.addEventListener('click', toggleZoom);
  lbImg.addEventListener('click', toggleZoom);
  lb.addEventListener('click', function(e){ if (e.target === lb) closeLb(); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && lb.classList.contains('open')) closeLb(); });
})();
</script>'''

# Build per-item Overview pages (/r/<slug>/) and Web Articles (/r/<slug>/read/)
for idx_it, it in enumerate(items):
  has_w = has_art(it['slug'])
  item_foia = [r for r in reqs_all if r.get('related_slug') == it['slug']]

  # Index this write-up for static search
  chip_txt = ' '.join(f'{a} {b}' for a, b, _ in it.get('chips', []))
  search_index.append({
    't': it['title'],
    'type': 'Write-up',
    'u': f'r/{it["slug"]}/read/' if has_w else f'r/{it["slug"]}/',
    'm': f'{"Report" if it["kind"]=="report" else "Source packet"} · {it["date"]} · {it["subtitle"]}',
    's': f'{it["subtitle"]} {it["summary"]} {chip_txt}',
  })

  pts = ''.join(f'<li><b>{E(a)}.</b> {E(b)}</li>' for a, b in it.get('points', []))
  btn = (f'<a class="btn" href="read/">Read article (mobile-friendly)</a>' if has_w else '') + ''.join(
    f'<a class="btn{" alt" if (k or has_w) else ""}" href="{rd(f, it["title"] if k==0 else it["title"]+" · "+lbl.split(" (")[0], "../../")}">{E(lbl.replace("Read the report", "Print edition") if has_w and k==0 else lbl)}</a>'
    for k, (lbl, f) in enumerate(it['files'])
  )
  dls = ' · '.join(f'<a href="../../files/{f}" download>{E(lbl.split(" (")[0].replace("Read the report","the report"))}</a>' for lbl, f in it['files'])
  lnk = ''.join(f'<a class="btn alt" href="{E(u)}" target="_blank" rel="noopener">{E(l)}</a>' for l, u in it.get('links', []))
  lnk += f'<a class="btn alt" href="../../feedback/?w={quote(it["slug"])}">Leave feedback on this report</a>'
  card_target = 'read/' if has_w else rd(it['files'][0][1], it['title'], '../../')
  ov_cov = f'<a class="cover-frame" href="{card_target}"><img src="../../assets/covers/{E(it["cover"])}" alt="{E(it["title"])} cover"></a>' if it.get('cover') else ''

  ov_foia_html = ''
  if item_foia:
    flist = ''.join(
      f'<li><span class="fbadge teal">{E(r.get("ref",""))}</span><span class="fbadge {E(r.get("status_tone","gold"))}">{E(r["status"])}</span><a href="../../foia/#{E(r["id"])}">{E(r["title"])}</a></li>'
      for r in item_foia
    )
    ov_foia_html = f'<section class="art-related-foia" style="margin:18px 0 0" aria-label="Related FOIA requests"><h2>Related FOIA requests ({len(item_foia)})</h2><ul class="art-foia-list">{flist}</ul></section>'

  pts_html = f'<h2>Key findings</h2><ul>{pts}</ul>' if pts else ''
  b = f'''<div class="crumb"><a href="../../">Home</a> › <a href="../../writeups/">Write-ups</a></div>
<div class="rp"><div class="rp-side">{ov_cov}{tcard(it, card_target)}</div><div>
<div class="meta">{"Report" if it["kind"]=="report" else "Source packet"} · {E(it["date"])}</div><h1>{E(it["title"])}</h1><p class="sub">{E(it["subtitle"])}</p>
<p>{E(it["summary"])}</p>{pts_html}<div class="btns">{btn}{lnk}</div>
<p class="meta" style="margin-top:18px">Download the PDF: {dls}.<br>Citations read Vault part / PDF page / Bates number; every FBI page is in the <a href="https://vault.fbi.gov/D-B-Cooper%20" target="_blank" rel="noopener">FBI Vault</a>.</p>{ov_foia_html}</div></div>'''

  ov_ld = {
    '@context': 'https://schema.org',
    '@type': 'Article',
    'headline': it['title'],
    'description': trunc_words(it['summary'], 190),
    'image': f'{BASE_URL}/assets/covers/{it["cover"]}' if it.get('cover') else f'{BASE_URL}/assets/og-share.jpg',
    'author': {'@type': 'Person', 'name': 'Drew Daniel'},
    'publisher': {'@type': 'Organization', 'name': S['site_title']},
    'url': f'{BASE_URL}/r/{it["slug"]}/',
  }

  d = os.path.join(ROOT, 'r', it['slug'])
  os.makedirs(d, exist_ok=True)
  og_cover = ('assets/covers/' + it['cover']) if it.get('cover') else None
  open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(
    page(f'{it["title"]} · Thoughts in the Vortex', it['summary'], b, 2, og_cover, active='writeups', canonical=f'r/{it["slug"]}/', og_type='article', json_ld=ov_ld)
  )
  sitemap_urls.append(f'{BASE_URL}/r/{it["slug"]}/')

  if has_w:
    art_raw = open(os.path.join(ROOT, '_src', 'articles', f'{it["slug"]}.html'), encoding='utf-8').read()
    read_mins = estimate_read_minutes(art_raw)
    sec_matches = _re.findall(r'<h2[^>]*id="([^"]+)"[^>]*>(.*?)</h2>', art_raw, flags=_re.S)
    sec_clean = [(sid, clean_heading(stxt)) for sid, stxt in sec_matches]

    for sid, stxt_clean in sec_clean:
      search_index.append({
        't': stxt_clean,
        'type': 'Section',
        'u': f'r/{it["slug"]}/read/#{sid}',
        'm': f'{it["title"]} · Section',
        's': f'{it["title"]} {stxt_clean}',
      })

    sec_opts = '<option value="top-cover">Cover &amp; Summary</option>' + ''.join(
      f'<option value="{E(sid)}">{E(trunc_words(stxt_clean, 64))}</option>'
      for sid, stxt_clean in sec_clean
    )
    toc_links = '<li><a href="#top-cover" class="active">Cover &amp; Summary</a></li>' + ''.join(
      f'<li><a href="#{E(sid)}">{E(trunc_words(stxt_clean, 56))}</a></li>'
      for sid, stxt_clean in sec_clean
    )
    pdf_links = ''.join(
      f'<a class="apdf" href="{rd(f, it["title"] if k==0 else it["title"]+" · Companion", "../../../")}">{"Print PDF" if k==0 else "Companion PDF"}</a>'
      for k, (_, f) in enumerate(it['files'])
    )

    crumb_top = f'<div class="art-progress" aria-hidden="true"><div class="art-progress-bar" id="art-progress-bar"></div></div><div class="art-crumb-bar"><span><a href="../../../">Home</a> › <a href="../../../writeups/">Write-ups</a> › <a href="../">{E(it["title"])}</a></span><span class="meta">{read_mins} min read</span></div>'

    abar = f'''<div class="abar">
  <select id="art-sec-jump" aria-label="Jump to report section">{sec_opts}</select>
  <div class="asz" role="group" aria-label="Text size"><button type="button" data-art-sz="sm" title="Compact text" aria-pressed="false">A−</button><button type="button" data-art-sz="md" class="on" title="Standard text" aria-pressed="true">A</button><button type="button" data-art-sz="lg" title="Large text" aria-pressed="false">A+</button></div>
  <div class="atheme" role="group" aria-label="Reading theme"><button type="button" data-art-theme="parchment" class="on" aria-pressed="true">Parchment</button><button type="button" data-art-theme="sepia" aria-pressed="false">Sepia</button><button type="button" data-art-theme="dark" aria-pressed="false">Dark</button></div>
  <div class="abar-right"><span class="aread-time">{read_mins} min read</span>{pdf_links}</div>
</div>'''

    rel_foia_box = ''
    if item_foia:
      rf_items = []
      for r in item_foia:
        ap_span = f'<span class="fbadge appeal" data-appeal-badge="{E(r["appeal_deadline"])}">Appeal due {E(r["appeal_deadline"])}</span>' if r.get('appeal_deadline') else ''
        rf_items.append(
          f'<li><span class="fbadge teal">{E(r.get("ref",""))}</span><span class="fbadge {E(r.get("status_tone","gold"))}">{E(r["status"])}</span>{ap_span}<a href="../../../foia/#{E(r["id"])}">{E(r["title"])}</a></li>'
        )
      rf_joined = ''.join(rf_items)
      rel_foia_box = f'<section class="art-related-foia" aria-label="Related FOIA requests"><h2>Related FOIA requests ({len(item_foia)})</h2><ul class="art-foia-list">{rf_joined}</ul></section>'

    # Previous / Next investigation cards among reports
    rep_pos = next((k for k, r in enumerate(reports) if r['slug'] == it['slug']), None)
    pn_html = ''
    if rep_pos is not None and len(reports) > 1:
      prev_rep = reports[rep_pos - 1] if rep_pos > 0 else None
      next_rep = reports[rep_pos + 1] if rep_pos < len(reports) - 1 else None
      p_card = f'<a class="pn-card prev" href="../../{prev_rep["slug"]}/{"read/" if has_art(prev_rep["slug"]) else ""}"><span class="pn-dir">← Newer investigation</span><span class="pn-ttl">{E(prev_rep["title"])}</span></a>' if prev_rep else '<div></div>'
      n_card = f'<a class="pn-card next" href="../../{next_rep["slug"]}/{"read/" if has_art(next_rep["slug"]) else ""}"><span class="pn-dir">Earlier investigation →</span><span class="pn-ttl">{E(next_rep["title"])}</span></a>' if next_rep else '<div></div>'
      pn_html = f'<nav class="art-prevnext" aria-label="Adjacent investigations">{p_card}{n_card}</nav>'

    foot_nav = f'''<div class="art-foot-nav">
  <div class="art-foot-actions">
    <div><a href="../"><b>← Back to {E(it["title"])} overview</b></a></div>
    <div style="display:flex;flex-wrap:wrap;gap:8px">{pdf_links}<a class="apdf" href="../../../db-cooper-starter-pack/">D.B. Cooper Starter Pack</a><a class="apdf" href="../../../feedback/?w={quote(it["slug"])}">Leave feedback →</a></div>
  </div>
  {pn_html}
</div>'''

    toc_aside = f'<aside class="art-toc" aria-label="Table of contents"><div class="art-toc-hdr"><span>Contents</span><span>{read_mins} min</span></div><ol>{toc_links}</ol></aside>'
    art_page_body = f'{crumb_top}<div class="art-shell">{toc_aside}<div class="art-main">{abar}{art_raw}{rel_foia_box}{foot_nav}</div></div>{ART_WIDGET_JS}'

    art_ld = {
      '@context': 'https://schema.org',
      '@type': 'Article',
      'headline': it['title'],
      'description': trunc_words(it['summary'], 190),
      'image': f'{BASE_URL}/assets/covers/{it["cover"]}' if it.get('cover') else f'{BASE_URL}/assets/og-share.jpg',
      'author': {'@type': 'Person', 'name': 'Drew Daniel'},
      'publisher': {'@type': 'Organization', 'name': S['site_title']},
      'url': f'{BASE_URL}/r/{it["slug"]}/read/',
    }

    rd_dir = os.path.join(d, 'read')
    os.makedirs(rd_dir, exist_ok=True)
    open(os.path.join(rd_dir, 'index.html'), 'w', encoding='utf-8').write(
      page(f'{it["title"]} (Web Article) · Thoughts in the Vortex', it['summary'], art_page_body, 3, og_cover, active='writeups', canonical=f'r/{it["slug"]}/read/', og_type='article', json_ld=art_ld, wrap_cls='art-wrap')
    )
    sitemap_urls.append(f'{BASE_URL}/r/{it["slug"]}/read/')

# Build /foia/index.html if foia section exists in site.json
if 'foia' in S:
  foia_cfg = S['foia']
  reqs = foia_cfg.get('requests', [])
  live_slugs = {i['slug'] for i in items}
  cards_html = []

  def foia_bucket(r):
    if r.get('closed_date'):
      return 'closed' if r.get('status_tone') == 'red' else 'released'
    if r.get('status_tone') == 'blue':
      return 'processing'
    return 'intake'

  for r in reqs:
    bkt = foia_bucket(r)
    search_index.append({
      't': f'{r.get("ref","")}: {r["title"]}' if r.get('ref') else r['title'],
      'type': 'FOIA',
      'u': f'foia/#{r["id"]}',
      'm': f'{r.get("case_no","Pending")} · {r["status"]}',
      's': f'{r.get("ref","")} {r.get("case_no","")} {r.get("target_file","")} {r.get("category","")} {r.get("why","")}',
    })
    req_items_html = ''.join(f'<li>{E(x)}</li>' for x in r.get('requested_items', []))
    rslug = r.get('related_slug', '')
    rtitle = r.get('related_title', '')
    if rslug and rslug in live_slugs:
      rel_link = f'<a class="fbadge teal" href="../r/{E(rslug)}/">Report: {E(rtitle)} ↗</a>'
      foot_rel = f'<a href="../r/{E(rslug)}/">Read {E(rtitle)} →</a> · '
    elif rtitle:
      rel_link = f'<span class="fbadge teal">Series: {E(rtitle)} (Forthcoming)</span>'
      foot_rel = f'<span>Series: {E(rtitle)} (Forthcoming)</span> · '
    else:
      rel_link = ''
      foot_rel = ''
    tone = r.get('status_tone', 'gold')
    ref_tag = f'<span class="fbadge teal" style="font-weight:600">{E(r["ref"])}</span>' if r.get('ref') else ''
    appeal_str = r.get('appeal_deadline', '')
    appeal_badge = f'<span class="fbadge appeal" data-appeal-pill>Appeal due {E(appeal_str)}</span>' if appeal_str else ''
    appeal_meta = f' · <b>OIP Appeal Deadline:</b> {E(appeal_str)}' if appeal_str else ''
    cards_html.append(f'''<article class="fcard" id="{E(r["id"])}" data-filed="{E(r["filed_date"])}" data-closed="{E(r.get("closed_date",""))}" data-appeal="{E(appeal_str)}" data-tone="{E(tone)}" data-bucket="{E(bkt)}" data-slug="{E(rslug)}" data-track="{E(r.get("track",""))}" data-status="{E(r.get("status",""))}" data-title="{E(r["title"])}">
  <div class="fhead">
    <div class="fhead-main">
      <div class="fbadges">
        {ref_tag}
        <span class="fbadge {E(tone)}">{E(r["status"])}</span>
        {appeal_badge}
        <span class="fbadge blue">{E(r["agency"])} · {E(r.get("track",""))}</span>
        {rel_link}
      </div>
      <button type="button" class="fhead-btn" aria-expanded="false" aria-controls="fbody-{E(r["id"])}" onclick="toggleFoiaCard('{E(r["id"])}')">
        <h2>{E(r["title"])}</h2>
        <div class="ftarget"><b>Target File:</b> <code>{E(r["target_file"])}</code> · <b>Case #:</b> <span class="foipa-id">{E(r.get("case_no","Pending"))}</span></div>
        <p class="fwhy-preview">{E(r["why"])}</p>
        <span class="ftoggle"><span class="ftoggle-lbl">Why we filed &amp; exact records requested ↓</span></span>
      </button>
    </div>
    <div class="fclock" data-clock-for="{E(r["id"])}">
      <div>
        <div class="days-num" data-days-num>—</div>
        <div class="days-lbl" data-days-lbl>Days Since Submission</div>
      </div>
      <div>
        <div class="days-sub" data-days-sub>Filed {E(r["filed_date"])}</div>
        <div class="bar-wrap" title="Progress against 20-business-day statutory FOIA response window"><div class="bar-fill" data-days-bar style="width:0%"></div></div>
      </div>
    </div>
  </div>
  <div class="fbody" id="fbody-{E(r["id"])}">
    <div class="fbody-grid">
      <div>
        <h3>Why This Request Was Filed</h3>
        <p>{E(r["why"])}</p>
        <div class="foutcome {E(tone)}">
          <b>Current Status &amp; Latest FBI Response ({E(r.get("updated_date", r["filed_date"]))})</b>
          {E(r["outcome"])}
        </div>
      </div>
      <div>
        <h3>Exact Records &amp; Serials Requested</h3>
        <ol>{req_items_html}</ol>
      </div>
    </div>
    <div class="fmeta-foot">
      <span><b>Date Submitted:</b> {E(r["filed_date"])} · <b>Last Updated:</b> {E(r.get("updated_date", r["filed_date"]))}{appeal_meta} · <b>Queue:</b> {E(r.get("track",""))}</span>
      <span>{foot_rel}<a href="../feedback/?w=foia">Have a tip on these records? →</a></span>
    </div>
  </div>
</article>''')

  n_total = len(reqs)
  n_ack = sum(1 for r in reqs if foia_bucket(r) == 'processing')
  n_intake = sum(1 for r in reqs if foia_bucket(r) == 'intake')
  n_denied = sum(1 for r in reqs if foia_bucket(r) == 'closed')
  n_released = sum(1 for r in reqs if foia_bucket(r) == 'released')
  n_closed_all = n_denied + n_released
  n_norec = sum(1 for r in reqs if foia_bucket(r) == 'closed' and 'No CRS' in r.get('status', ''))
  n_refused = n_denied - n_norec
  closed_sub = f'{n_norec} no CRS records · {n_refused} reprocessing refused' if (n_norec and n_refused) else (f'{n_denied} closed / appealable · {n_released} released' if n_closed_all else 'No closed requests yet')

  pill_labels = {
    'elsinore-ghost': 'Elsinore Ghost',
    'splitting-hairs-slides': 'Splitting Hair(s) Slides / DNA',
    'oscillations': 'Oscillations / Flight 305 Tape',
    'tena-bar-seven-gates-to-pass': 'Tena Bar',
  }
  item_titles = {i['slug']: i['title'] for i in items}
  pill_order = ['elsinore-ghost', 'splitting-hairs-slides', 'oscillations']
  for r in reqs:
    s = r.get('related_slug', '')
    if s and s not in pill_order:
      pill_order.append(s)
  pills_html = ''
  for s in pill_order:
    cnt = sum(1 for r in reqs if r.get('related_slug') == s)
    if not cnt:
      continue
    label = pill_labels.get(s) or item_titles.get(s) or next((r.get('related_title') for r in reqs if r.get('related_slug') == s), s)
    pills_html += f'\n    <button type="button" class="fpill" data-filter-slug="{E(s)}" onclick="setFoiaSlug(\'{E(s)}\', this)">{E(label)} ({cnt})</button>'

  foia_script = r'''<script>
(function(){
  var activeSlug = 'all';
  var activeStatus = 'all';
  var allOpen = false;

  function parseLocalDate(str) {
    if (!str) return null;
    var p = str.split('-');
    return new Date(parseInt(p[0],10), parseInt(p[1],10)-1, parseInt(p[2],10));
  }

  function countBusinessDays(d1, d2) {
    if (!d1 || !d2 || d2 < d1) return 0;
    var cnt = 0, cur = new Date(d1.getTime());
    cur.setDate(cur.getDate() + 1);
    while (cur <= d2) {
      var day = cur.getDay();
      if (day !== 0 && day !== 6) cnt++;
      cur.setDate(cur.getDate() + 1);
    }
    return cnt;
  }

  function fmtDateShort(str) {
    var d = parseLocalDate(str);
    if (!d) return str;
    var m = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][d.getMonth()];
    return m + ' ' + d.getDate() + ', ' + d.getFullYear();
  }

  function updateClocks() {
    var now = new Date();
    var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var cards = document.querySelectorAll('.fcard');
    var maxActiveDays = 0, sumActiveDays = 0, activeCount = 0;

    cards.forEach(function(card) {
      var filedStr = card.getAttribute('data-filed');
      var closedStr = card.getAttribute('data-closed');
      var appealStr = card.getAttribute('data-appeal');
      var tone = card.getAttribute('data-tone');
      var filed = parseLocalDate(filedStr);
      var end = closedStr ? parseLocalDate(closedStr) : today;
      var diffDays = filed ? Math.max(0, Math.round((end - filed) / 86400000)) : 0;
      var bizDays = countBusinessDays(filed, end);
      card.setAttribute('data-days', diffDays);

      var clock = card.querySelector('.fclock');
      var numEl = card.querySelector('[data-days-num]');
      var lblEl = card.querySelector('[data-days-lbl]');
      var subEl = card.querySelector('[data-days-sub]');
      var barEl = card.querySelector('[data-days-bar]');
      var apPill = card.querySelector('[data-appeal-pill]');

      if (appealStr) {
        var apDate = parseLocalDate(appealStr);
        var apLeft = apDate ? Math.ceil((apDate - today) / 86400000) : null;
        if (apPill && apLeft !== null) {
          if (apLeft > 0) apPill.textContent = apLeft + (apLeft === 1 ? ' day left to appeal' : ' days left to appeal');
          else if (apLeft === 0) apPill.textContent = 'Appeal deadline today';
          else apPill.textContent = 'Appeal window closed';
        }
      }

      if (closedStr) {
        numEl.textContent = diffDays + (diffDays === 1 ? ' day' : ' days');
        if (tone === 'red') {
          var stTxt = card.getAttribute('data-status') || '';
          lblEl.textContent = stTxt.indexOf('No CRS') !== -1 ? 'Closed (No Records)' : 'Closed (Denied)';
          if (appealStr) {
            var apD = parseLocalDate(appealStr);
            var left = apD ? Math.ceil((apD - today) / 86400000) : 0;
            subEl.textContent = left > 0 ? ('Appeal due ' + fmtDateShort(appealStr) + ' · ' + left + 'd left') : ('Appeal due ' + fmtDateShort(appealStr));
          } else {
            subEl.textContent = 'Closed ' + fmtDateShort(closedStr);
          }
          clock.className = 'fclock denied';
        } else {
          lblEl.textContent = 'Total Turnaround';
          subEl.textContent = 'Closed ' + fmtDateShort(closedStr);
          clock.className = 'fclock done';
        }
        if (barEl) barEl.style.width = '100%';
      } else {
        numEl.textContent = diffDays + (diffDays === 1 ? ' day' : ' days');
        lblEl.textContent = 'Days Since Submission';
        subEl.textContent = bizDays + ' business ' + (bizDays === 1 ? 'day' : 'days') + ' · Filed ' + fmtDateShort(filedStr);
        var pct = Math.min(100, Math.round((bizDays / 20) * 100));
        if (barEl) barEl.style.width = Math.max(6, pct) + '%';
        clock.className = 'fclock' + (bizDays > 20 ? ' overdue' : (bizDays >= 15 ? ' warn' : ''));
        if (diffDays > maxActiveDays) maxActiveDays = diffDays;
        sumActiveDays += diffDays;
        activeCount++;
      }
    });

    var maxEl = document.getElementById('stat-max-days');
    var avgEl = document.getElementById('stat-avg-days');
    if (maxEl) maxEl.textContent = activeCount ? (maxActiveDays + (maxActiveDays === 1 ? ' day' : ' days')) : '0 days';
    if (avgEl && activeCount) {
      var avg = (sumActiveDays / activeCount).toFixed(1).replace(/\.0$/, '');
      avgEl.textContent = 'Average ' + avg + ' days across ' + activeCount + ' active requests';
    }
  }

  window.toggleFoiaCard = function(id, forceOpen) {
    var card = document.getElementById(id);
    if (!card) return;
    var isOpen = typeof forceOpen === 'boolean' ? forceOpen : !card.classList.contains('open');
    card.classList.toggle('open', isOpen);
    var btn = card.querySelector('.fhead-btn');
    var lbl = card.querySelector('.ftoggle-lbl');
    if (btn) btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    if (lbl) lbl.textContent = isOpen ? 'Hide request details ↑' : 'Why we filed & exact records requested ↓';
  };

  window.toggleAllFoia = function() {
    allOpen = !allOpen;
    document.querySelectorAll('.fcard').forEach(function(card) {
      window.toggleFoiaCard(card.id, allOpen);
    });
    var btn = document.getElementById('foia-exp-btn');
    if (btn) btn.textContent = allOpen ? 'Collapse all' : 'Expand all';
  };

  function syncStatusUI() {
    document.querySelectorAll('button.fstat[data-kpi-status]').forEach(function(b) {
      var st = b.getAttribute('data-kpi-status');
      var pressed = (st === activeStatus) || (st === 'closed-all' && (activeStatus === 'closed' || activeStatus === 'released'));
      b.setAttribute('aria-pressed', pressed ? 'true' : 'false');
    });
    document.querySelectorAll('.fpill[data-filter-status]').forEach(function(p) {
      var ps = p.getAttribute('data-filter-status');
      var on = (ps === activeStatus) || (activeStatus === 'closed-all' && ps === 'closed');
      p.classList.toggle('active', on);
    });
  }

  window.setFoiaStatus = function(status) {
    activeStatus = (activeStatus === status && status !== 'all') ? 'all' : status;
    syncStatusUI();
    filterFoia();
  };

  window.setFoiaSlug = function(slug, btn) {
    activeSlug = slug;
    document.querySelectorAll('.fpill[data-filter-slug]').forEach(function(p) { p.classList.remove('active'); });
    if (btn) btn.classList.add('active');
    filterFoia();
  };

  window.filterFoia = function() {
    var q = (document.getElementById('foia-q').value || '').toLowerCase().trim();
    var visible = 0;
    document.querySelectorAll('.fcard').forEach(function(card) {
      var slugMatch = (activeSlug === 'all') || (card.getAttribute('data-slug') === activeSlug);
      var bkt = card.getAttribute('data-bucket');
      var statusMatch = (activeStatus === 'all')
        || (activeStatus === 'closed-all' && (bkt === 'closed' || bkt === 'released'))
        || (bkt === activeStatus);
      var textMatch = !q || card.textContent.toLowerCase().indexOf(q) !== -1;
      var show = slugMatch && statusMatch && textMatch;
      card.style.display = show ? '' : 'none';
      if (show) visible++;
    });
    var emp = document.getElementById('foia-empty');
    if (emp) emp.style.display = visible === 0 ? 'block' : 'none';
  };

  window.sortFoia = function() {
    var mode = document.getElementById('foia-sort').value;
    var list = document.getElementById('foia-list');
    var cards = Array.prototype.slice.call(list.querySelectorAll('.fcard'));
    var toneRank = {'blue': 1, 'red': 2, 'gold': 3, 'green': 4};
    cards.sort(function(a, b) {
      if (mode === 'wait-desc') {
        var ca = a.getAttribute('data-closed') ? -1 : parseInt(a.getAttribute('data-days')||'0',10);
        var cb = b.getAttribute('data-closed') ? -1 : parseInt(b.getAttribute('data-days')||'0',10);
        if (cb !== ca) return cb - ca;
        return (b.getAttribute('data-filed') || '').localeCompare(a.getAttribute('data-filed') || '');
      } else if (mode === 'date-desc') {
        return (b.getAttribute('data-filed') || '').localeCompare(a.getAttribute('data-filed') || '');
      } else if (mode === 'status-asc') {
        var ta = toneRank[a.getAttribute('data-tone')] || 9;
        var tb = toneRank[b.getAttribute('data-tone')] || 9;
        if (ta !== tb) return ta - tb;
        return (a.getAttribute('data-title') || '').localeCompare(b.getAttribute('data-title') || '');
      } else {
        return (a.getAttribute('data-title') || '').localeCompare(b.getAttribute('data-title') || '');
      }
    });
    cards.forEach(function(c) { list.appendChild(c); });
  };

  function openHashCard() {
    var h = (window.location.hash || '').replace(/^#/, '');
    if (!h) return;
    var target = document.getElementById(h);
    if (target && target.classList.contains('fcard')) {
      activeSlug = 'all';
      activeStatus = 'all';
      syncStatusUI();
      document.querySelectorAll('.fpill[data-filter-slug]').forEach(function(p) {
        p.classList.toggle('active', p.getAttribute('data-filter-slug') === 'all');
      });
      var qEl = document.getElementById('foia-q');
      if (qEl) qEl.value = '';
      filterFoia();
      window.toggleFoiaCard(h, true);
      setTimeout(function() { target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 60);
    }
  }

  updateClocks();
  sortFoia();
  syncStatusUI();
  openHashCard();
  window.addEventListener('hashchange', openHashCard);
  setInterval(updateClocks, 60000);
})();
</script>'''

  cards_joined = ''.join(cards_html)
  foia_body = f'''<div class="crumb"><a href="../">Home</a> › FOIA Tracker</div>
<h1>FOIA Tracker</h1>
<p class="sub">Primary-source requests for unreleased NORJAK serials, lab bench notes, physical exhibits, and unredacted files</p>
<p class="lede">{E(foia_cfg.get("intro",""))}</p>

<div class="foia-stats" role="group" aria-label="Filter by request status summary">
  <button type="button" class="fstat" data-kpi-status="all" aria-pressed="true" onclick="setFoiaStatus('all')">
    <div class="num" id="stat-total">{n_total}</div>
    <div class="lbl">All Requests Filed</div>
    <div class="subl">{n_ack} processing · {n_intake} intake · {n_closed_all} closed</div>
  </button>
  <button type="button" class="fstat blue" data-kpi-status="processing" aria-pressed="false" onclick="setFoiaStatus('processing')">
    <div class="num" id="stat-ack">{n_ack}</div>
    <div class="lbl">In Processing</div>
    <div class="subl">Acknowledged by FBI RIDS</div>
  </button>
  <button type="button" class="fstat gold" data-kpi-status="intake" aria-pressed="false" onclick="setFoiaStatus('intake')">
    <div class="num" id="stat-intake">{n_intake}</div>
    <div class="lbl">Awaiting Intake</div>
    <div class="subl">Submitted via eFOIPA · pending #</div>
  </button>
  <button type="button" class="fstat {"red" if n_denied and not n_released else "green"}" data-kpi-status="closed-all" aria-pressed="false" onclick="setFoiaStatus('closed-all')">
    <div class="num" id="stat-resolved">{n_closed_all}</div>
    <div class="lbl">{"Closed / Appealable" if n_denied and not n_released else "Closed / Resolved"}</div>
    <div class="subl">{closed_sub}</div>
  </button>
</div>
<div class="foia-live-note"><span>Longest active wait: <b id="stat-max-days">—</b></span> · <span id="stat-avg-days">Calculated live each day</span></div>

<div class="foia-bar">
  <div class="foia-bar-row">
    <div class="foia-pills" role="group" aria-label="Filter by investigation">
      <span class="foia-pills-lbl">Topic</span>
      <button type="button" class="fpill active" data-filter-slug="all" onclick="setFoiaSlug('all', this)">All ({n_total})</button>{pills_html}
    </div>
  </div>
  <div class="foia-bar-row">
    <div class="foia-pills" role="group" aria-label="Filter by status">
      <span class="foia-pills-lbl">Status</span>
      <button type="button" class="fpill active" data-filter-status="all" onclick="setFoiaStatus('all')">All ({n_total})</button>
      <button type="button" class="fpill" data-filter-status="processing" onclick="setFoiaStatus('processing')">In Processing ({n_ack})</button>
      <button type="button" class="fpill" data-filter-status="intake" onclick="setFoiaStatus('intake')">Awaiting Intake ({n_intake})</button>
      <button type="button" class="fpill" data-filter-status="closed" onclick="setFoiaStatus('closed')">Closed / Appealable ({n_denied})</button>
      <button type="button" class="fpill" data-filter-status="released" onclick="setFoiaStatus('released')">Released ({n_released})</button>
    </div>
  </div>
  <div class="foia-ctrls">
    <input type="search" id="foia-q" placeholder="Search FOIPA #, Bates, serial, name…" aria-label="Search FOIA requests" oninput="filterFoia()">
    <select id="foia-sort" aria-label="Sort requests" onchange="sortFoia()">
      <option value="wait-desc">Sort: Longest wait first</option>
      <option value="date-desc">Sort: Newest filed first</option>
      <option value="status-asc">Sort: Acknowledged / Status first</option>
      <option value="title-asc">Sort: Title (A–Z)</option>
    </select>
    <button type="button" id="foia-exp-btn" onclick="toggleAllFoia()">Expand all</button>
  </div>
</div>

<div class="foia-list" id="foia-list">
{cards_joined}
</div>
<div class="foia-empty" id="foia-empty">No FOIA requests match that filter or search query.</div>

<div class="kicker" id="about-foia">How the FOIA clock &amp; privacy waivers work</div>
<div class="about">
  <p style="margin-top:0"><b>Live "Days Since Submission" Counter:</b> Under the Freedom of Information Act (<code>5 U.S.C. § 552(a)(6)(A)(i)</code>), federal agencies have <b>20 business days</b> (roughly 28 calendar days, excluding weekends and federal holidays) to make an initial determination on a request. Each card above calculates the exact elapsed calendar days and estimated business days in your browser every day until a final determination is logged.</p>
  <p><b>Why Requests Are Split by Track:</b> The FBI's Record/Information Dissemination Section (RIDS) routes requests by page volume and subject type. Narrow paper requests under 50 pages qualify for the <b>Small Track</b> queue, whereas requests for physical evidence envelopes (such as Bulky Exhibit <code>LA 164-497-1B1</code>) or Laboratory bench-note packets (<code>SE 164A-81-1D890</code>) require a manual Evidence Control Center or case-file pull. Deceased-individual requests attach official proof of death or birth records over 100 years old so RIDS analysts can lift Exemption <code>(b)(6)</code> and <code>(b)(7)(C)</code> personal-privacy redactions.</p>
  <p style="margin-bottom:0">Spot an unreleased serial citation in the Vault that should be requested next? <a href="../feedback/?w=foia">Send a suggestion →</a></p>
</div>
{foia_script}'''

  os.makedirs(os.path.join(ROOT, 'foia'), exist_ok=True)
  open(os.path.join(ROOT, 'foia', 'index.html'), 'w', encoding='utf-8').write(
    page('FOIA Tracker · Thoughts in the Vortex', foia_cfg.get('intro', ''), foia_body, 1, 'assets/og-share.jpg', active='foia', canonical='foia/')
  )

# Build /read/index.html with auto-generated ARTICLE_MAP and SLUG_BACK_MAP
rb_path = os.path.join(ROOT, '_src', 'reader_body.html')
if os.path.exists(rb_path):
  art_map = {}
  slug_back_map = {}
  for it in items:
    slug = it['slug']
    ov_href = f'../r/{slug}/'
    slug_back_map[slug] = ov_href
    for k, (_, fname) in enumerate(it.get('files', [])):
      slug_back_map[fname] = ov_href
      stem = fname[:-4] if fname.lower().endswith('.pdf') else fname
      slug_back_map[stem] = ov_href
      if k == 0 and has_art(slug):
        art_map[fname] = f'../r/{slug}/read/'
  rb = open(rb_path, encoding='utf-8').read()
  rb = rb.replace('{{ARTICLE_MAP_JSON}}', json.dumps(art_map, ensure_ascii=False))
  rb = rb.replace('{{SLUG_BACK_MAP_JSON}}', json.dumps(slug_back_map, ensure_ascii=False))
  os.makedirs(os.path.join(ROOT, 'read'), exist_ok=True)
  open(os.path.join(ROOT, 'read', 'index.html'), 'w', encoding='utf-8').write(
    page('Reader · Thoughts in the Vortex', 'Read Thoughts in the Vortex reports in your browser.', rb, 1, 'assets/og-share.jpg', active='writeups', canonical='read/')
  )

# Inject unified B2 Dual-Theme sticky header bar + Global Search Modal into timeline/index.html if present
tlp = os.path.join(ROOT, 'timeline', 'index.html')
if os.path.exists(tlp):
  t = open(tlp, encoding='utf-8').read()
  t = _re.sub(r'<!--tv-bar-->.*?<!--/tv-bar-->', '', t, flags=_re.S)
  tl_search_html = SEARCH_MODAL_HTML.replace('__ROOT__', '../')
  bar = (
    '<!--tv-bar-->'
    '<style>'
    '@keyframes tv-vspin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}'
    ':root[data-motion="paused"] .tv-mini-vortex{animation-play-state:paused!important}'
    '.tv-bar{position:sticky;top:0;z-index:60;background:rgba(251,247,238,.94);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);color:#142d35;border-bottom:1px solid #dcd3be;font-family:"Inter",system-ui,sans-serif;transition:background-color .22s,border-color .22s}'
    ':root[data-theme="dark"] .tv-bar{background:rgba(10,19,28,.92);color:#faf5ea;border-bottom-color:rgba(167,211,206,.16)}'
    '.tv-bar-in{max-width:1360px;margin:0 auto;padding:8px max(18px, env(safe-area-inset-left, 0px));min-height:66px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:nowrap}'
    '.tv-row1{display:contents}'
    '.tv-brand{display:inline-flex;align-items:center;gap:11px;color:#142d35;text-decoration:none;font-family:"Rokkitt",Georgia,serif;font-weight:800;font-size:19px;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;flex-shrink:0}'
    ':root[data-theme="dark"] .tv-brand{color:#faf5ea}'
    '.tv-brand:hover{color:#c94e35}'
    ':root[data-theme="dark"] .tv-brand:hover{color:#d95c42}'
    '.tv-logo-mini{position:relative;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle,#d9ece9 0%,#fbf7ee 100%);border:1px solid #c9bea4;box-shadow:0 2px 8px rgba(10,22,30,.18);overflow:hidden;flex-shrink:0}'
    ':root[data-theme="dark"] .tv-logo-mini{background:radial-gradient(circle,#17343f 0%,#0a151e 100%);border-color:rgba(167,211,206,.32)}'
    '.tv-mini-vortex{position:absolute;inset:-2px;width:calc(100% + 4px);height:calc(100% + 4px);object-fit:contain;animation:tv-vspin 38s linear infinite reverse}'
    '.tv-mini-brain{position:relative;z-index:2;width:58%;height:58%;object-fit:contain;filter:drop-shadow(0 1px 2px rgba(5,12,18,.55))}'
    '.tv-nav-wrap{display:contents}'
    '.tv-nav{display:flex;align-items:center;gap:16px;margin-left:auto;flex-wrap:nowrap}'
    '.tv-nav a{color:#2c464b;text-decoration:none;font-size:13.5px;font-weight:500;white-space:nowrap;padding:5px 0;border-bottom:2px solid transparent;transition:color .14s,border-color .14s;flex-shrink:0}'
    ':root[data-theme="dark"] .tv-nav a{color:#bdd0d8}'
    '.tv-nav a:hover{color:#c94e35}'
    ':root[data-theme="dark"] .tv-nav a:hover{color:#d95c42}'
    '.tv-nav a[aria-current="page"]{color:#142d35;font-weight:600;border-bottom:2px solid #c94e35}'
    ':root[data-theme="dark"] .tv-nav a[aria-current="page"]{color:#faf5ea;border-bottom-color:#d95c42}'
    '.tv-more-cue{display:none}'
    '.tv-actions{order:3;display:inline-flex;align-items:center;gap:6px;flex-shrink:0}'
    '.tv-pill{display:inline-flex;align-items:center;gap:5px;font-family:"Inter",sans-serif;font-size:12.5px;font-weight:600;color:#142d35;background:rgba(24,52,59,.055);border:1px solid #c9bea4;border-radius:8px;padding:6px 10px;cursor:pointer;white-space:nowrap;flex-shrink:0;transition:background .14s,border-color .14s,color .14s}'
    '.tv-pill:hover{background:rgba(47,74,76,.12);border-color:#2b5e63}'
    '.tv-pill kbd{font-family:"JetBrains Mono",monospace;font-size:11px;padding:1px 5px;border-radius:4px;background:rgba(24,52,59,.1);color:#2b5e63}'
    '.tv-pill svg{width:14px;height:14px;flex-shrink:0}'
    '.tv-pill.theme-p{background:rgba(201,78,53,.11);border-color:rgba(201,78,53,.55);color:#a53b25}'
    ':root[data-theme="dark"] .tv-pill{color:#faf5ea;background:rgba(255,255,255,.055);border-color:rgba(167,211,206,.28)}'
    ':root[data-theme="dark"] .tv-pill:hover{background:rgba(167,211,206,.14);border-color:#a7d3ce}'
    ':root[data-theme="dark"] .tv-pill kbd{background:rgba(0,0,0,.4);color:#a7d3ce}'
    ':root[data-theme="dark"] .tv-pill.theme-p{background:rgba(217,92,66,.18);border-color:rgba(217,92,66,.72);color:#f7ae9b}'
    '.tv-pill.theme-p:hover{background:#c94e35;color:#fff;border-color:#c94e35}'
    '#tv-search-modal{position:fixed;inset:0;z-index:1100;background:rgba(7,14,22,.76);backdrop-filter:blur(4px);display:none;align-items:flex-start;justify-content:center;padding:64px 14px 20px}'
    '#tv-search-modal.open{display:flex}'
    '#tv-search-modal .smod-box{width:100%;max-width:640px;background:#fffdf8;color:#232b2d;border:1.5px solid #c9bea4;border-radius:12px;box-shadow:0 20px 48px rgba(0,0,0,.45);overflow:hidden;font-family:"Inter",system-ui,sans-serif}'
    ':root[data-theme="dark"] #tv-search-modal .smod-box{background:#11202d;color:#d7e5e7;border-color:rgba(167,211,206,.3)}'
    '#tv-search-modal .smod-head{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid #dcd3be;background:#f2ebdc}'
    ':root[data-theme="dark"] #tv-search-modal .smod-head{border-bottom-color:rgba(167,211,206,.16);background:#0d1924}'
    '#tv-search-modal .smod-head input{flex:1;font:500 15px "Inter",sans-serif;border:1.5px solid #c9bea4;border-radius:7px;padding:8px 11px;background:#fff;color:#232b2d}'
    ':root[data-theme="dark"] #tv-search-modal .smod-head input{border-color:rgba(167,211,206,.3);background:#0d1924;color:#d7e5e7}'
    '#tv-search-modal .smod-head input:focus{border-color:#c94e35;outline:none}'
    '#tv-search-modal .smod-head button{font:600 13px "Inter",sans-serif;background:#c94e35;color:#fff;border:0;border-radius:7px;padding:8px 13px;cursor:pointer;white-space:nowrap}'
    '#tv-search-modal .smod-head button:hover{background:#d95c42}'
    '#tv-search-modal .smod-meta{font-family:"JetBrains Mono",monospace;font-size:11.5px;color:#58696b;padding:7px 14px;border-bottom:1px solid #dcd3be;display:flex;justify-content:space-between;gap:8px}'
    ':root[data-theme="dark"] #tv-search-modal .smod-meta{color:#8fa6b0;border-bottom-color:rgba(167,211,206,.16)}'
    '#tv-search-modal .smod-results{max-height:58vh;overflow-y:auto;padding:8px 10px 12px}'
    '#tv-search-modal .smod-grp{font-family:"JetBrains Mono",monospace;font-size:10.5px;font-weight:600;text-transform:uppercase;letter-spacing:.14em;color:#b1412a;padding:8px 8px 4px}'
    ':root[data-theme="dark"] #tv-search-modal .smod-grp{color:#f4a28e}'
    '#tv-search-modal .smod-item{display:block;padding:8px 10px;border-radius:7px;text-decoration:none;color:#232b2d;border:1px solid transparent}'
    ':root[data-theme="dark"] #tv-search-modal .smod-item{color:#d7e5e7}'
    '#tv-search-modal .smod-item:hover,#tv-search-modal .smod-item.sel{background:#f2ead6;border-color:#c4912f}'
    ':root[data-theme="dark"] #tv-search-modal .smod-item:hover,:root[data-theme="dark"] #tv-search-modal .smod-item.sel{background:#172b3b;border-color:rgba(214,166,74,.68)}'
    '#tv-search-modal .smod-item.smod-jump{border:1px dashed #c4912f;background:#f4eee0;margin-bottom:5px}'
    ':root[data-theme="dark"] #tv-search-modal .smod-item.smod-jump{border-color:rgba(214,166,74,.68);background:rgba(8,17,25,.65)}'
    '#tv-search-modal .smod-item-t{font-size:14px;font-weight:600;color:#142d35;line-height:1.3}'
    ':root[data-theme="dark"] #tv-search-modal .smod-item-t{color:#faf5ea}'
    '#tv-search-modal .smod-item-m{font-size:12px;color:#58696b;margin-top:2px;line-height:1.35}'
    ':root[data-theme="dark"] #tv-search-modal .smod-item-m{color:#8fa6b0}'
    '#tv-search-modal .smod-empty{padding:24px 12px;text-align:center;color:#58696b;font-size:13.5px}'
    ':root[data-theme="dark"] #tv-search-modal .smod-empty{color:#8fa6b0}'
    '@media (prefers-reduced-motion:reduce){.tv-mini-vortex{animation:none!important}}'
    '@media (max-width:1160px){'
    '.tv-bar{position:static}'
    '.tv-bar-in{flex-direction:column;flex-wrap:nowrap;align-items:stretch;gap:6px;padding:10px 16px 6px}'
    '.tv-row1{display:flex;align-items:center;justify-content:space-between;gap:8px;min-width:0}'
    '.tv-actions{order:0}'
    '.tv-nav-wrap{position:relative;display:flex;align-items:center;min-width:0;width:100%}'
    '.tv-nav{flex:1;display:flex;flex-wrap:nowrap;min-width:0;overflow-x:auto;-webkit-overflow-scrolling:touch;gap:14px;min-height:38px;align-items:center;margin-left:0;padding:0 0 2px;scrollbar-width:none;scroll-behavior:smooth}'
    '.tv-nav-wrap.has-overflow:not(.at-end) .tv-nav{padding-right:64px}'
    '.tv-nav::-webkit-scrollbar{display:none}'
    '.tv-nav a{font-size:13.5px;padding:7px 0;white-space:nowrap}'
    '.tv-nav-wrap.has-overflow:not(.at-end):after{content:"";position:absolute;top:0;right:0;bottom:0;width:72px;background:linear-gradient(90deg,transparent 0%,#fbf7ee 58%,#fbf7ee 100%);pointer-events:none;z-index:1}'
    ':root[data-theme="dark"] .tv-nav-wrap.has-overflow:not(.at-end):after{background:linear-gradient(90deg,transparent 0%,#0a131c 58%,#0a131c 100%)}'
    '.tv-more-cue{position:absolute;right:0;top:50%;transform:translateY(-50%);z-index:2;display:inline-flex;align-items:center;gap:2px;font-family:"Inter",sans-serif;font-size:11.5px;font-weight:600;color:#a53b25;background:#fbf7ee;border:1px solid rgba(201,78,53,.55);border-radius:999px;padding:3px 9px;cursor:pointer;white-space:nowrap}'
    ':root[data-theme="dark"] .tv-more-cue{color:#f7ae9b;background:#0a131c;border-color:rgba(217,92,66,.72)}'
    '.tv-more-cue:hover{background:#c94e35;color:#fff;border-color:#c94e35}'
    '.tv-more-cue[hidden]{display:none}'
    '}'
    '@media (max-width:740px){'
    '.tv-bar-in{padding:10px 14px 6px}'
    '.tv-brand{font-size:14.5px;letter-spacing:.05em;gap:7px}.tv-logo-mini{width:32px;height:32px}'
    '.tv-pill{padding:5px 8px;font-size:12px}'
    '.tv-pill kbd,.tv-pill.motion-p{display:none}'
    '}'
    '@media (max-width:540px){'
    '.tv-brand{font-size:13.5px;letter-spacing:.035em;gap:6px}.tv-logo-mini{width:28px;height:28px}'
    '#tv-search-open span,#tv-bar-tlbl{display:none}'
    '.tv-pill{padding:5px 8px;min-width:34px;justify-content:center}'
    '}'
    '</style>'
    '<header class="tv-bar"><div class="tv-bar-in"><div class="tv-row1">'
    '<a class="tv-brand" href="../"><span class="tv-logo-mini" aria-hidden="true"><img class="tv-mini-vortex" src="../assets/vortex_medallion.webp" alt="" width="40" height="40"><img class="tv-mini-brain" src="../assets/brain_emblem.webp" alt="" width="24" height="24"></span><span>Thoughts in the Vortex</span></a>'
    '<div class="tv-actions">'
    '<button type="button" class="tv-pill theme-p" id="tv-bar-theme" aria-label="Switch light or dark theme"><span id="tv-bar-tico">☾</span><span id="tv-bar-tlbl">Dark</span></button>'
    '<button type="button" class="tv-pill motion-p" id="tv-bar-motion" aria-label="Pause or resume motion"><span id="tv-bar-mico">⏸</span><span id="tv-bar-mlbl">Motion</span></button>'
    f'<button type="button" class="tv-pill" id="tv-search-open" aria-label="Search site">{SEARCH_SVG}<span>Search</span><kbd>/</kbd></button>'
    '</div></div>'
    '<div class="tv-nav-wrap"><nav class="tv-nav" aria-label="Primary">'
    '<a href="../db-cooper-starter-pack/">Starter Pack</a>'
    '<a href="../writeups/">Write-ups</a>'
    '<a href="../timeline/" aria-current="page">Timeline</a>'
    '<a href="../subfiles/">Subfiles</a>'
    '<a href="../downloads/">FBI Files</a>'
    '<a href="../foia/">FOIA</a>'
    '<a href="../dropzone/">Dropzone</a>'
    '<a href="../podcast/">Podcast</a>'
    '<a href="../feedback/">Feedback</a>'
    '</nav><button type="button" class="tv-more-cue" aria-label="Scroll navigation to more sections" hidden>More ›</button></div></div></header>'
    + tl_search_html +
    '<script>(function(){var r=document.documentElement,tb=document.getElementById("tv-bar-theme"),ti=document.getElementById("tv-bar-tico"),tl=document.getElementById("tv-bar-tlbl"),mb=document.getElementById("tv-bar-motion"),mi=document.getElementById("tv-bar-mico"),ml=document.getElementById("tv-bar-mlbl");function st(){var d=r.getAttribute("data-theme")==="dark";if(ti)ti.textContent=d?"☀":"☾";if(tl)tl.textContent=d?"Light":"Dark";if(tb)tb.setAttribute("aria-pressed",String(d));}if(tb)tb.addEventListener("click",function(){var n=r.getAttribute("data-theme")==="dark"?"light":"dark";if(n==="dark")r.setAttribute("data-theme","dark");else r.removeAttribute("data-theme");try{localStorage.setItem("tv_site_theme",n);localStorage.setItem("tv-timeline-theme",n);}catch(e){}st();});if(window.matchMedia){var mq=window.matchMedia("(prefers-color-scheme: dark)");var oc=function(ev){try{if(localStorage.getItem("tv_site_theme")||localStorage.getItem("tv-timeline-theme"))return;}catch(e){}if(ev.matches)r.setAttribute("data-theme","dark");else r.removeAttribute("data-theme");st();};if(mq.addEventListener)mq.addEventListener("change",oc);else if(mq.addListener)mq.addListener(oc);}new MutationObserver(st).observe(r,{attributes:true,attributeFilter:["data-theme"]});st();function sm(){var p=r.getAttribute("data-motion")==="paused";if(mi)mi.textContent=p?"▶":"⏸";if(ml)ml.textContent=p?"Paused":"Motion";}if(mb)mb.addEventListener("click",function(){var n=r.getAttribute("data-motion")==="paused"?"running":"paused";if(n==="paused")r.setAttribute("data-motion","paused");else r.removeAttribute("data-motion");try{localStorage.setItem("tv_motion",n);}catch(e){}sm();});sm();var nw=document.querySelector(".tv-nav-wrap"),nv=nw&&nw.querySelector(".tv-nav"),mc=nw&&nw.querySelector(".tv-more-cue");if(nw&&nv){function sn(){var ov=nv.scrollWidth>nv.clientWidth+6,ae=!ov||(nv.scrollLeft+nv.clientWidth>=nv.scrollWidth-8);nw.classList.toggle("has-overflow",ov);nw.classList.toggle("at-end",ae);if(mc)mc.hidden=(!ov||ae);}function ra(){var c=nv.querySelector("a[aria-current=\'page\']");if(c&&nv.scrollWidth>nv.clientWidth+6){nv.scrollLeft=Math.max(0,c.offsetLeft-Math.round((nv.clientWidth-c.offsetWidth)/2));}sn();}if(mc)mc.addEventListener("click",function(){nv.scrollBy({left:Math.max(160,Math.round(nv.clientWidth*0.65)),behavior:"smooth"});});nv.addEventListener("scroll",sn,{passive:true});window.addEventListener("resize",sn,{passive:true});ra();if(window.requestAnimationFrame)requestAnimationFrame(ra);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(ra);}})();</script>'
    f'<script src="../assets/global-player.js?v={GP_HASH}" defer></script>'
    '<!--/tv-bar-->'
  )
  t = _re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + bar, t, count=1)
  open(tlp, 'w', encoding='utf-8').write(t)

# Build /downloads/index.html
if PARTS_ALL:
  PARTS = PARTS_ALL

  # Automatically derive verified topic tags per Vault Part from site.json items & FOIA requests
  part_topics = {}
  def add_part_topic(pnum, label):
    if 1 <= pnum <= 123:
      part_topics.setdefault(pnum, [])
      if label not in part_topics[pnum]:
        part_topics[pnum].append(label)

  topic_by_slug = {
    'tena-bar-seven-gates-to-pass': 'Tena Bar',
    '500-down-556-to-go': 'Subfile Audit / DNA',
    'splitting-hairs-slides': 'DNA & Trace',
    'elsinore-ghost': 'Elsinore',
    'oscillations': 'Radio & Drop Zone',
    'two-cards-one-chute': 'Parachute Cards',
  }
  for r in reqs_all:
    tlabel = topic_by_slug.get(r.get('related_slug', ''), r.get('category', ''))
    blob = ' '.join([r.get('target_file', ''), r.get('why', ''), ' '.join(r.get('requested_items', []))])
    for m in _re.findall(r'\bVault\s+Part\s+(\d{1,3})\b|\bPart\s+(\d{2,3})\b', blob):
      add_part_topic(int(m[0] or m[1]), tlabel)
    for m in _re.findall(r'(?<!\d)(\d{1,3})\s+/\s+\d{1,3}(?:[–\-]\d{1,3}|,\s*\d{1,3})*\s+/\s+\d{2,5}', blob):
      add_part_topic(int(m), tlabel)
  for it in items:
    tlabel = topic_by_slug.get(it['slug'], it['title'])
    blob = it.get('summary', '') + ' ' + ' '.join(f'{a} {b}' for a, b in it.get('points', []))
    for m in _re.findall(r'\bVault\s+Part\s+(\d{1,3})\b|\bPart\s+(\d{2,3})\b', blob):
      add_part_topic(int(m[0] or m[1]), tlabel)

  rows_list = []
  for p, u, n in PARTS:
    tlist = part_topics.get(p, [])
    tags_html = ''.join(f'<span class="dl-topic-tag">{E(t)}</span>' for t in tlist) if tlist else '<span class="meta">—</span>'
    search_blob = f'part {p} {p} ' + ' '.join(tlist).lower()
    rows_list.append(
      f'<tr data-part="{p}" data-search="{E(search_blob)}"><td><b>Part {p}</b></td><td>{n:,}</td><td>{tags_html}</td><td><a href="{E(u)}" target="_blank" rel="noopener">Scans on the FBI Vault ↗</a></td></tr>'
    )
  rows = ''.join(rows_list)
  total = sum(n for _, _, n in PARTS)

  dl_script = r'''<script>
(function(){
  var qIn = document.getElementById('dl-q');
  var cntEl = document.getElementById('dl-count');
  var rows = Array.prototype.slice.call(document.querySelectorAll('#dl-tbody tr'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('[data-dl-chip]'));

  function applyFilter(qRaw){
    var q = (qRaw || '').trim().toLowerCase();
    var rangeM = q.match(/^(\d{1,3})\s*[-–]\s*(\d{1,3})$/);
    var exactNum = q.match(/^(?:part\s*)?(\d{1,3})$/);
    var shown = 0;
    rows.forEach(function(tr){
      var p = parseInt(tr.getAttribute('data-part'), 10);
      var txt = tr.getAttribute('data-search') || '';
      var ok = true;
      if (rangeM) {
        var lo = Math.min(parseInt(rangeM[1],10), parseInt(rangeM[2],10));
        var hi = Math.max(parseInt(rangeM[1],10), parseInt(rangeM[2],10));
        ok = (p >= lo && p <= hi);
      } else if (exactNum) {
        ok = (p === parseInt(exactNum[1], 10));
      } else if (q) {
        ok = txt.indexOf(q) !== -1;
      }
      tr.style.display = ok ? '' : 'none';
      if (ok) shown++;
    });
    if (cntEl) cntEl.textContent = 'Showing ' + shown + ' of ' + rows.length + ' parts';
  }

  if (qIn) {
    qIn.addEventListener('input', function(){
      chips.forEach(function(c){ c.classList.remove('active'); });
      applyFilter(qIn.value);
    });
  }
  chips.forEach(function(c){
    c.addEventListener('click', function(){
      var val = c.getAttribute('data-dl-chip');
      chips.forEach(function(x){ x.classList.toggle('active', x === c); });
      if (qIn) qIn.value = val;
      applyFilter(val);
    });
  });
})();
</script>'''

  dl = f'''<div class="crumb"><a href="../">Home</a> › FBI Files</div>
<h1>The FBI files, searchable</h1><p class="sub">All {len(PARTS)} Vault parts, {total:,} pages, as OCR text</p>
<p class="lede">The FBI Vault's D.B. Cooper release is a set of scanned PDFs whose built-in text is unusable. Every page was re-read with OCR (Tesseract, 300 dpi). Two downloads hold the result; the scans themselves stay on the FBI Vault, linked below.</p>
<div class="dl-cards">
<div class="card"><div class="meta">ZIP · 19 MB · {len(PARTS)} text files</div><h2>OCR text pack</h2><p>One plain-text file per Vault part. Every page starts with a header line, <code>==== Part 64 · PDF page 304 · Bates DB Cooper-27170 ====</code>, so any search hit tells you exactly which page to open. Search it with any editor that searches across files, or with grep.</p><div class="btns"><a class="btn" href="norjak-fbi-ocr-text.zip">Download the OCR text</a></div></div>
<div class="card"><div class="meta">ZIP · 38 MB · SQLite</div><h2>Searchable database</h2><p>The same text in a SQLite database with a full-text index, plus a small Python search tool for phrases, words near each other, and sound-alike matches, e.g. <code>python3 search.py '"Tena Bar"'</code>. No extra packages needed.</p><div class="btns"><a class="btn alt" href="norjak-fbi-database.zip">Download the database</a></div></div>
</div>
<section class="dl-subfiles-callout" aria-label="Subfiles Explorer cross-link">
  <div>
    <span class="interactive-pill">Interactive Tool</span>
    <h2>Looking for a specific suspect or subfile?</h2>
    <p>Browse all 1,062 NORJAK suspect and investigative subfiles, 40 suspect portraits, and 5,368 linked FBI Vault pages in the interactive Subfiles Explorer.</p>
  </div>
  <a class="btn gold-btn" href="../subfiles/">Open Subfiles Explorer →</a>
</section>
<h2>Before you quote anything</h2><ul>
<li>OCR is imperfect. Much of the file is 1970s teletypes, carbons, and handwriting, and photos and clippings often come through poorly. A search that finds nothing doesn't prove the file is silent; try spelling variants.</li>
<li>"PDF page" is the page number in the Vault's PDF viewer. The Bates number is the FBI's stamp in the bottom-right corner. It was read by OCR, so it is missing on some pages and occasionally off by a digit.</li>
<li>Names the FBI redacted appear as blanks or exemption codes (b6, b7C).</li>
<li>Always check the scan on the FBI Vault before quoting.</li></ul>
<h2>The {len(PARTS)} parts</h2>
<div class="dl-filter">
  <input type="search" id="dl-q" placeholder="Filter by Part # (e.g. 64 or 50-70) or topic (DNA, Elsinore, Tena Bar, Radio)…" aria-label="Filter FBI Vault parts">
  <span class="dl-count" id="dl-count">Showing {len(PARTS)} of {len(PARTS)} parts</span>
  <div class="dl-chips" role="group" aria-label="Quick topic filters">
    <button type="button" class="fpill active" data-dl-chip="">All {len(PARTS)}</button>
    <button type="button" class="fpill" data-dl-chip="dna">DNA &amp; Trace</button>
    <button type="button" class="fpill" data-dl-chip="elsinore">Elsinore</button>
    <button type="button" class="fpill" data-dl-chip="tena bar">Tena Bar</button>
    <button type="button" class="fpill" data-dl-chip="radio">Radio &amp; Drop Zone</button>
    <button type="button" class="fpill" data-dl-chip="subfile">Subfile Audit</button>
  </div>
</div>
<div class="dl-table-wrap"><table class="dl-table"><thead><tr><th scope="col">Part</th><th scope="col">Pages</th><th scope="col">Cited Topics</th><th scope="col">Scans</th></tr></thead><tbody id="dl-tbody">{rows}</tbody></table></div>
{dl_script}'''

  os.makedirs(os.path.join(ROOT, 'downloads'), exist_ok=True)
  open(os.path.join(ROOT, 'downloads', 'index.html'), 'w', encoding='utf-8').write(
    page('The FBI files, searchable · Thoughts in the Vortex', 'OCR text of all 44,755 pages of the FBI Vault D.B. Cooper file, labeled by Part, PDF page and Bates number.', dl, 1, 'assets/og-share.jpg', active='downloads', canonical='downloads/')
  )

# Build /feedback/index.html and /feedback/admin/index.html
API = S.get('feedback_api', '')
opts = ''.join(f'<option value="{E(i["slug"])}">{E(i["title"])}</option>' for i in items if i['kind'] == 'report')
pk = [i for i in items if i['kind'] == 'packet']
if pk:
  opts += '<optgroup label="Source packets">' + ''.join(f'<option value="{E(i["slug"])}">{E(i["title"])}</option>' for i in pk) + '</optgroup>'
opts += (
  '<optgroup label="Elsewhere on the site">'
  '<option value="starter-pack">D.B. Cooper Starter Pack</option>'
  f'<option value="timeline">{E(S["timeline"]["title"])}</option>'
  '<option value="subfiles">Subfiles Explorer (1–1,062)</option>'
  '<option value="downloads">FBI Files (OCR text and database)</option>'
  '<option value="foia">FOIA Tracker</option>'
  '<option value="dropzone">Dropzone Archive (Community Forum)</option>'
  '<option value="podcast">The Cooper Vortex Podcast Archive</option>'
  '<option value="site">The site in general</option>'
  '</optgroup>'
)

fb_path = os.path.join(ROOT, '_src', 'feedback_body.html')
if os.path.exists(fb_path):
  fb = open(fb_path, encoding='utf-8').read().replace('{{API}}', E(API)).replace('{{OPTIONS}}', opts)
  os.makedirs(os.path.join(ROOT, 'feedback'), exist_ok=True)
  open(os.path.join(ROOT, 'feedback', 'index.html'), 'w', encoding='utf-8').write(
    page('Feedback & suggestions · Thoughts in the Vortex', 'Leave anonymous feedback on a Thoughts in the Vortex write-up, or suggest a topic for a future one.', fb, 1, 'assets/og-share.jpg', active='feedback', canonical='feedback/')
  )

fa_path = os.path.join(ROOT, '_src', 'feedback_admin_body.html')
if os.path.exists(fa_path):
  fa = open(fa_path, encoding='utf-8').read().replace('{{API}}', E(API))
  os.makedirs(os.path.join(ROOT, 'feedback', 'admin'), exist_ok=True)
  open(os.path.join(ROOT, 'feedback', 'admin', 'index.html'), 'w', encoding='utf-8').write(
    page('Feedback inbox · Thoughts in the Vortex', 'Private', fa, 2, 'assets/og-share.jpg', active='feedback', canonical=None).replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex,nofollow">')
  )

# Build /dropzone/index.html (Community Forum Archive — separate from FBI files)
dz_path = os.path.join(ROOT, '_src', 'dropzone_body.html')
if os.path.exists(dz_path):
  dz_body = open(dz_path, encoding='utf-8').read()
  os.makedirs(os.path.join(ROOT, 'dropzone'), exist_ok=True)
  open(os.path.join(ROOT, 'dropzone', 'index.html'), 'w', encoding='utf-8').write(
    page(
      'The Dropzone Archive (2008–2025) · Thoughts in the Vortex',
      'Searchable archive of 64,378 posts from the original Dropzone.com / Skydiveforum.com D.B. Cooper forum thread (2008–2025). Separate from primary FBI files.',
      dz_body,
      1,
      'assets/og-share.jpg',
      active='dropzone',
      canonical='dropzone/',
    )
  )

# Build /podcast/index.html (The Cooper Vortex Podcast Archive — official partner archive)
pc_path = os.path.join(ROOT, '_src', 'podcast_body.html')
if os.path.exists(pc_path):
  pc_body = open(pc_path, encoding='utf-8').read()
  os.makedirs(os.path.join(ROOT, 'podcast'), exist_ok=True)
  open(os.path.join(ROOT, 'podcast', 'index.html'), 'w', encoding='utf-8').write(
    page(
      'The Cooper Vortex Podcast Archive · Thoughts in the Vortex',
      'Official searchable episode catalog and speaker-labeled transcripts for all 105 episodes of Darren Schaefer\'s The Cooper Vortex podcast, with suspect coverage percentages and direct Podbean audio playback.',
      pc_body,
      1,
      'assets/cooper_vortex_logo.jpg',
      active='podcast',
      canonical='podcast/',
      wrap_cls='home-main',
    )
  )

# Build 404.html with root-relative paths
page_404 = page(
  'Not found · Thoughts in the Vortex',
  'Page not found',
  '<h1 style="margin-top:40px">Lost in the vortex</h1><p>That page isn\'t here. <a href="/">Back to the home page</a>.</p>',
  0,
  'assets/og-share.jpg',
  active='',
  canonical=None,
)
for old_ref, new_ref in [
  ('href="assets/', 'href="/assets/'),
  ('src="assets/', 'src="/assets/'),
  ('href="favicon.ico"', 'href="/favicon.ico"'),
  ('href="feed.xml"', 'href="/feed.xml"'),
  ('href="db-cooper-starter-pack/', 'href="/db-cooper-starter-pack/'),
  ('href="timeline/', 'href="/timeline/'),
  ('href="subfiles/', 'href="/subfiles/'),
  ('href="writeups/', 'href="/writeups/'),
  ('href="downloads/', 'href="/downloads/'),
  ('href="foia/', 'href="/foia/'),
  ('href="dropzone/', 'href="/dropzone/'),
  ('href="podcast/', 'href="/podcast/'),
  ('href="feedback/', 'href="/feedback/'),
  ('href="./"', 'href="/"'),
  ('data-root=""', 'data-root="/"'),
]:
  page_404 = page_404.replace(old_ref, new_ref)
open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(page_404)

# Write _search-index.json
open(os.path.join(ROOT, '_search-index.json'), 'w', encoding='utf-8').write(
  json.dumps(search_index, ensure_ascii=False, separators=(',', ':'))
)

# Write robots.txt
open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(
  f'User-agent: *\nAllow: /\nDisallow: /feedback/admin/\nDisallow: /dropzone/data/\nDisallow: /dropzone/idx/\nDisallow: /podcast/t/\nDisallow: /podcast/idx/\nSitemap: {BASE_URL}/sitemap.xml\n'
)

# Write sitemap.xml
today_iso = datetime.date.today().isoformat()
sm_items = ''.join(f'  <url><loc>{XML_E(u)}</loc><lastmod>{today_iso}</lastmod></url>\n' for u in sitemap_urls)
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
  '<?xml version="1.0" encoding="UTF-8"?>\n'
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + sm_items
  + '</urlset>\n'
)

# Write feed.xml (RSS 2.0)
rss_items = []
for it in items:
  link = f'{BASE_URL}/r/{it["slug"]}/read/' if has_art(it['slug']) else f'{BASE_URL}/r/{it["slug"]}/'
  rss_items.append(
    '    <item>\n'
    f'      <title>{XML_E(it["title"])}</title>\n'
    f'      <link>{XML_E(link)}</link>\n'
    f'      <guid isPermaLink="true">{XML_E(link)}</guid>\n'
    f'      <pubDate>{parse_rfc2822_date(it.get("date", ""))}</pubDate>\n'
    f'      <description>{XML_E(it["summary"])}</description>\n'
    '    </item>\n'
  )
open(os.path.join(ROOT, 'feed.xml'), 'w', encoding='utf-8').write(
  '<?xml version="1.0" encoding="UTF-8"?>\n'
  '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
  '  <channel>\n'
  f'    <title>{XML_E(S["site_title"])}</title>\n'
  f'    <link>{BASE_URL}/</link>\n'
  f'    <description>{XML_E(S["tagline"])}</description>\n'
  '    <language>en-us</language>\n'
  f'    <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml"/>\n'
  + ''.join(rss_items)
  + '  </channel>\n'
  '</rss>\n'
)

print('built', len(items), 'item pages, foia tracker, search index, sitemap, robots, and feed')
