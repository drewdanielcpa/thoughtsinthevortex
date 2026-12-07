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
:root{
  --bg:#fbf7ee;
  --paper:#fffdf7;
  --ink:#211d1c;
  --muted:#525f5d;
  --teal:#2f4a4c;
  --teal2:#466567;
  --line:#d8d0bb;
  --gold:#9a5b08;
  --gold-fill:#8f4f06;
  --gold-text:#7c3f00;
  --gold-bg:#fef3c7;
  --blue:#255b99;
  --red:#a82828;
  --green:#275c31;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Lora",Georgia,serif}
a{color:var(--teal);text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{color:var(--gold-text)}
:focus-visible{outline:3px solid var(--gold-fill);outline-offset:2px;border-radius:3px}
.skip-link{position:absolute;left:-9999px;top:6px;z-index:2000;background:var(--gold-fill);color:#fff;font-family:"Poppins",sans-serif;font-size:14px;font-weight:600;padding:10px 16px;border-radius:5px;text-decoration:none}
.skip-link:focus{left:12px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}

/* Unified Site Header & Primary Navigation */
header.top{background:var(--teal);color:#f2ead3;border-bottom:1px solid rgba(255,255,255,.12)}
header.top .top-in{display:flex;align-items:center;justify-content:space-between;gap:14px;padding-top:10px;padding-bottom:10px}
header.top .top-row1{display:contents}
.brand{display:inline-flex;align-items:center;gap:9px;font-family:"Poppins",sans-serif;font-weight:600;letter-spacing:.45px;color:#f2ead3;text-decoration:none;font-size:16px;white-space:nowrap;flex-shrink:0}
.brand:hover{color:#fff}
.brand-emblem{width:28px;height:28px;border-radius:50%;object-fit:cover;border:1.5px solid rgba(242,234,211,.55);display:block;flex-shrink:0}
nav.top-nav{display:flex;align-items:center;gap:18px;margin-left:auto}
nav.top-nav a{font-family:"Poppins",sans-serif;font-size:14px;font-weight:500;color:#dfe8e5;text-decoration:none;white-space:nowrap;padding:4px 0;border-bottom:2px solid transparent;transition:color .12s,border-color .12s}
nav.top-nav a:hover{color:#fff}
nav.top-nav a[aria-current="page"]{color:#fff;font-weight:600;border-bottom:2px solid #f4c676}
.nav-search-btn{order:3;display:inline-flex;align-items:center;gap:6px;font-family:"Poppins",sans-serif;font-size:13px;font-weight:500;color:#f2ead3;background:rgba(255,255,255,.11);border:1px solid rgba(242,234,211,.32);border-radius:5px;padding:5px 10px;cursor:pointer;white-space:nowrap;flex-shrink:0;transition:background .12s,border-color .12s}
.nav-search-btn:hover{background:rgba(255,255,255,.2);border-color:#f4c676;color:#fff}
.nav-search-btn kbd{font-family:ui-monospace,Menlo,monospace;font-size:11px;padding:0 5px;border-radius:3px;background:rgba(0,0,0,.24);color:#f2ead3;border:1px solid rgba(255,255,255,.22)}
.nav-search-btn svg{width:14px;height:14px;flex-shrink:0}

/* Shared Typography & Buttons */
.hero{padding:26px 0 6px}
.hero .fr{max-width:720px;background:var(--bg);border:2.5px solid var(--teal2);border-radius:4px;padding:6px}
.hero .fr div{border:1px solid #9fb6b2;padding:12px;border-radius:2px}
.hero img{width:100%;max-width:100%;display:block;border:0;border-radius:2px}
.kicker{font-family:"Poppins",sans-serif;font-size:12px;letter-spacing:2.4px;text-transform:uppercase;color:var(--teal2);font-weight:600;margin:28px 0 10px;display:flex;align-items:center;gap:12px}
.kicker:after{content:"";flex:1;height:1px;background:#9fb6b2}
h1,h2,h3{font-family:"Poppins",sans-serif;color:var(--teal);font-weight:600;letter-spacing:-.3px}
h1{font-size:clamp(28px,4.4vw,40px);line-height:1.12;margin:6px 0 4px}
.sub{font-style:italic;color:var(--teal2);font-size:clamp(18px,2.4vw,22px);margin:0 0 12px}
.lede{font-size:17px;max-width:760px;color:#3c3836}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.btn{font-family:"Poppins",sans-serif;font-size:14px;font-weight:500;background:var(--teal);color:#fff;text-decoration:none;padding:9px 14px;border-radius:5px;display:inline-block;transition:background .12s,border-color .12s,color .12s}
.btn:hover{background:var(--gold-fill);color:#fff}
.btn.alt{background:transparent;color:var(--teal);border:1.5px solid var(--teal)}
.btn.alt:hover{border-color:var(--gold-fill);color:var(--gold-text);background:var(--gold-bg)}
.meta{font-family:"Poppins",sans-serif;font-size:12px;color:var(--muted);letter-spacing:.3px}
code{font-family:ui-monospace,Menlo,monospace;font-size:.9em;background:#efe8d3;padding:1px 5px;border-radius:3px}
.about{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:18px 22px;margin:10px 0 30px;font-size:15.5px}
footer{border-top:1px solid var(--line);padding:18px 0 34px;color:var(--muted);font-size:14px}
.crumb{font-family:"Poppins",sans-serif;font-size:13px;margin:22px 0 0;color:var(--muted)}
.crumb a{color:var(--teal)}

/* Home Page */
.home{padding:10px 0 30px}
.home .hero{display:flex;justify-content:center;padding-top:26px}
.home .hero .fr{max-width:780px;width:100%}
.tagl{text-align:center;font-family:"Poppins",sans-serif;font-size:clamp(14px,2vw,16px);letter-spacing:2.2px;text-transform:uppercase;color:var(--teal2);font-weight:600;margin:18px 0 22px;line-height:1.4}
.spotlight{max-width:1040px;margin:0 auto 22px;display:grid;grid-template-columns:210px 1fr;gap:22px;align-items:center;background:var(--paper);border:1.5px solid var(--line);border-left:5px solid var(--gold-fill);border-radius:8px;padding:18px 20px;box-shadow:0 2px 10px rgba(33,29,28,.04)}
.spotlight-cover{display:block;border-radius:4px;overflow:hidden;border:1px solid var(--line);background:#fff}
.spotlight-cover img{width:100%;height:auto;display:block;aspect-ratio:17/22;object-fit:cover;object-position:top}
.spotlight-kicker{font-family:"Poppins",sans-serif;font-size:11.5px;font-weight:600;letter-spacing:1.6px;text-transform:uppercase;color:var(--gold-text);margin:0 0 4px}
.spotlight h2{margin:0 0 4px;font-size:clamp(20px,2.8vw,25px);line-height:1.2}
.spotlight h2 a{text-decoration:none;color:var(--teal)}
.spotlight h2 a:hover{color:var(--gold-text)}
.spotlight .spot-sub{font-style:italic;color:var(--teal2);font-size:15.5px;margin:0 0 8px}
.spotlight p.spot-sum{margin:0 0 12px;font-size:15px;color:#3c3836;line-height:1.55}
.tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;max-width:1040px;margin:0 auto}
.tiles .tile{grid-column:span 2;margin-left:0}
.tiles .tile:nth-child(n+4){grid-column:span 3}
.tile{display:flex;flex-direction:column;gap:8px;background:var(--teal);color:#f2ead3;text-decoration:none;border-radius:6px;padding:20px 18px 16px;border:2px solid var(--teal);transition:transform .12s,border-color .12s}
.tile:hover{transform:translateY(-2px);border-color:var(--gold-fill);color:#fff}
.tile .tk{font-family:"Poppins",sans-serif;font-weight:600;font-size:21px;color:#fff;letter-spacing:-.3px}
.tile .td{font-size:14px;line-height:1.48;color:#e6eeec;flex:1}
.tile .tg{font-family:"Poppins",sans-serif;font-weight:600;font-size:13.5px;color:#f4c676}
.tile.hot{background:var(--gold-fill);border-color:var(--gold-fill)}
.tile.hot .td{color:#fff8e8}
.tile.hot .tg{color:#fff}
.tile.hot:hover{border-color:var(--teal)}
.fbnote{text-align:center;font-size:15px;color:var(--muted);margin:22px auto 0;max-width:880px}

/* Write-ups, Cards & Report Overviews */
.feature{display:grid;grid-template-columns:250px 1fr;gap:26px;align-items:start;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:22px;margin:10px 0 8px}
.feature-media{display:flex;flex-direction:column;gap:12px}
.cover-frame{display:block;border:1px solid var(--line);border-radius:4px;overflow:hidden;background:#fff}
.cover-frame img{width:100%;height:auto;display:block;aspect-ratio:17/22;object-fit:cover;object-position:top}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:18px;margin:8px 0 12px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:14px;text-decoration:none;color:var(--ink);display:flex;flex-direction:column;gap:10px;transition:border-color .15s}
.card:hover{border-color:var(--gold-fill);color:var(--ink)}
.card h2,.card h3{margin:2px 0 0;font-size:17px;line-height:1.25}
.card p{margin:0;font-size:14.5px;color:#4a4644}
.card .meta{margin-top:auto;padding-top:4px}
.card-cover{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top center;display:block;border:1px solid var(--line);border-radius:4px;background:#fff}
.card .tcard{pointer-events:none;flex:1;display:flex;flex-direction:column}
.card .tcard .in{flex:1;display:flex;flex-direction:column}
.rp{display:grid;grid-template-columns:300px 1fr;align-items:start;gap:32px;margin:14px 0 30px}
.rp-side{display:flex;flex-direction:column;gap:14px}
.rp ul{padding-left:20px}
.rp li{margin-bottom:6px}
.rp h2{font-size:20px;margin:22px 0 8px}
.tcard{display:block;background:var(--bg);border:2.5px solid var(--teal2);border-radius:4px;padding:5px;text-decoration:none;color:var(--ink)}
.tcard .in{border:1px solid #9fb6b2;border-radius:2px;padding:15px 14px 14px;height:100%}
.tcard .ser{font-family:"Poppins",sans-serif;font-size:9.5px;letter-spacing:1.8px;text-transform:uppercase;color:var(--teal2);font-weight:600;line-height:1.5}
.tcard .tt{font-family:"Poppins",sans-serif;font-weight:600;color:var(--teal);font-size:20px;line-height:1.14;letter-spacing:-.4px;margin:7px 0 4px}
.tcard .st{font-style:italic;color:var(--teal2);font-size:14px;line-height:1.35;margin-bottom:10px}
.tcard .ch{border-radius:4px;padding:7px 10px;color:#fff;font-family:"Poppins",sans-serif;font-size:11.5px;line-height:1.4;margin-top:7px}
.tcard .ch b{display:block;font-size:12.5px;font-weight:600}
.ch.blue{background:var(--blue)}
.ch.gold{background:var(--gold-fill)}
.ch.red{background:var(--red)}
a.tcard:hover{border-color:var(--gold-fill)}

/* PDF Reader */
.rbar{position:sticky;top:0;z-index:8;display:flex;align-items:center;gap:10px 12px;flex-wrap:wrap;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:8px 12px;margin:14px 0 12px;font-family:"Poppins",sans-serif;font-size:13px;box-shadow:0 2px 8px rgba(33,29,28,.06)}
.rbar h1.rt{margin:0;font-size:14px;line-height:1.25;font-weight:600;color:var(--teal);flex:1;min-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rbar .rp2{color:var(--muted);white-space:nowrap;font-size:12.5px}
.rbar a.rb{text-decoration:none;white-space:nowrap;font-weight:500}
.rbar a.rb.is-disabled{color:var(--muted);opacity:.45;pointer-events:none;cursor:default}
.rbar a.art-pill{background:var(--gold-fill);color:#fff;padding:4px 11px;border-radius:14px;font-size:12px;font-weight:600;align-items:center;gap:4px}
.rbar a.art-pill:hover{background:var(--teal);color:#fff}
.rctrl-group{display:inline-flex;align-items:center;gap:4px}
.rbar button{font:600 14px "Poppins",sans-serif;min-width:30px;height:28px;padding:0 7px;border:1px solid var(--teal);background:transparent;color:var(--teal);border-radius:4px;cursor:pointer}
.rbar button:hover:not(:disabled){border-color:var(--gold-fill);color:var(--gold-text)}
.rbar button:disabled{opacity:.38;cursor:not-allowed}
.rbar button.rtrim{font-size:12px;font-weight:500;padding:0 9px}
.rbar button.rtrim.on{background:var(--teal);color:#fff;border-color:var(--teal)}
#rpgIn{width:46px;font:500 12.5px "Poppins",sans-serif;padding:2px 4px;border:1px solid var(--line);border-radius:4px;text-align:center;background:#fff;color:var(--ink)}
.rstatus{text-align:center;padding:26px 16px;font-family:"Poppins",sans-serif;font-size:14px;color:var(--muted)}
#pages{display:block;padding-bottom:40px;overflow-x:auto;-webkit-overflow-scrolling:touch}
.pg{position:relative;background:#fff;box-shadow:0 1px 5px rgba(0,0,0,.18);margin:0 auto 12px;overflow:hidden;border-radius:2px}
.pg-inner{position:relative}
.pg-loading{display:flex;align-items:center;justify-content:center;height:100%;font-family:"Poppins",sans-serif;font-size:13px;color:var(--muted);background:#f6f2e7}
.pg canvas{display:block}
.pg a.lk{position:absolute;display:block;border-radius:2px}
.pg a.lk:hover{background:rgba(143,79,6,.18)}

/* Feedback & Admin */
.notice{background:var(--paper);border:1px solid var(--line);border-left:4px solid var(--gold-fill);border-radius:6px;padding:14px 18px;margin:14px 0 6px;font-size:15.5px;max-width:880px}
.notice p{margin:0}
.notice p+p{margin-top:8px}
.fbgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:8px 0 34px}
.fbox{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:20px 20px 18px;scroll-margin-top:16px}
.fbox h2{margin:0 0 4px;font-size:21px}
.fbox>p{margin:0 0 14px;font-size:15px;color:#4a4644}
.fbox label{display:block;font-family:"Poppins",sans-serif;font-size:13px;font-weight:600;color:var(--teal);margin:12px 0 5px}
.fbox select,.fbox textarea,.akey input{width:100%;font:16px/1.5 "Lora",Georgia,serif;color:var(--ink);background:#fff;border:1.5px solid var(--line);border-radius:5px;padding:9px 11px}
.fbox textarea{min-height:170px;resize:vertical}
.fbox select:focus,.fbox textarea:focus,.akey input:focus{border-color:var(--teal)}
.fbox .row{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:12px;flex-wrap:wrap}
.fbox .cnt{font-family:"Poppins",sans-serif;font-size:12px;color:var(--muted)}
.fbox button,.akey button,.arow button{font-family:"Poppins",sans-serif;font-size:14px;font-weight:500;background:var(--teal);color:#fff;border:0;padding:10px 16px;border-radius:5px;cursor:pointer}
.fbox button:hover,.akey button:hover{background:var(--gold-fill)}
.fbox button:disabled{opacity:.6;cursor:default}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.fmsg{font-family:"Poppins",sans-serif;font-size:13.5px;margin-top:10px;min-height:1.4em}
.fmsg.ok{color:var(--green)}
.fmsg.err{color:var(--red)}
.akey{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.akey input{flex:1;min-width:220px}
.akey button.alt,.arow button.alt{background:transparent;color:var(--teal);border:1.5px solid var(--teal)}
.afil{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-family:"Poppins",sans-serif;font-size:13.5px;margin:10px 0}
.afil select{font:14px "Poppins",sans-serif;padding:6px 8px;border:1.5px solid var(--line);border-radius:5px;background:#fff}
.aitem{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:14px 16px;margin:10px 0}
.aitem.read{opacity:.75}
.aitem.archived{opacity:.5}
.aitem .meta b{color:var(--teal)}
.aitem .msg{white-space:pre-wrap;margin:8px 0 10px;overflow-wrap:anywhere}
.arow{display:flex;gap:8px;flex-wrap:wrap}
.arow button{font-size:12.5px;padding:6px 10px}

/* FOIA Tracker */
.foia-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0 12px}
button.fstat{appearance:none;text-align:left;font-family:inherit;background:var(--paper);border:1.5px solid var(--line);border-top:4px solid var(--teal);border-radius:6px;padding:13px 15px;cursor:pointer;transition:border-color .12s,box-shadow .12s,transform .12s}
button.fstat:hover{border-color:var(--teal2);transform:translateY(-1px)}
button.fstat[aria-pressed="true"]{border-color:var(--teal);box-shadow:0 0 0 2px rgba(47,74,76,.18);background:#fff}
button.fstat.gold{border-top-color:var(--gold-fill)}
button.fstat.blue{border-top-color:var(--blue)}
button.fstat.green{border-top-color:var(--green)}
button.fstat.red{border-top-color:var(--red)}
.fstat .num{font-family:"Poppins",sans-serif;font-size:28px;font-weight:600;color:var(--teal);line-height:1.1}
.fstat.gold .num{color:var(--gold-text)}
.fstat.blue .num{color:var(--blue)}
.fstat.green .num{color:var(--green)}
.fstat.red .num{color:var(--red)}
.fstat .lbl{font-family:"Poppins",sans-serif;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.7px;color:var(--muted);margin-top:4px}
.fstat .subl{font-size:12.5px;color:var(--muted);margin-top:3px;line-height:1.35}
.foia-live-note{font-family:"Poppins",sans-serif;font-size:12.5px;color:var(--muted);margin:0 0 14px;display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}
.foia-live-note b{color:var(--teal)}
.foia-bar{display:flex;flex-direction:column;gap:10px;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:12px 14px;margin:10px 0 16px;font-family:"Poppins",sans-serif;font-size:13px}
.foia-bar-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
.foia-pills{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.foia-pills-lbl{font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.7px;color:var(--muted);margin-right:2px}
.fpill{font-family:"Poppins",sans-serif;font-size:12.5px;font-weight:500;background:#efe8d3;color:var(--teal);border:1px solid transparent;border-radius:20px;padding:5px 12px;cursor:pointer;transition:all .12s}
.fpill:hover{border-color:var(--gold-fill);color:var(--ink)}
.fpill.active{background:var(--teal);color:#fff}
.foia-ctrls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;width:100%}
.foia-ctrls input,.foia-ctrls select{font:13px "Poppins",sans-serif;color:var(--ink);background:#fff;border:1.5px solid var(--line);border-radius:5px;padding:7px 10px}
.foia-ctrls input{flex:1;min-width:220px}
.foia-ctrls input:focus,.foia-ctrls select:focus{border-color:var(--teal)}
.foia-ctrls button{font:500 12.5px "Poppins",sans-serif;background:transparent;color:var(--teal);border:1.5px solid var(--teal);border-radius:5px;padding:7px 12px;cursor:pointer;white-space:nowrap}
.foia-ctrls button:hover{border-color:var(--gold-fill);color:var(--gold-text)}
.foia-list{display:flex;flex-direction:column;gap:14px;margin:10px 0 28px}
.fcard{background:var(--paper);border:1px solid var(--line);border-radius:6px;overflow:hidden;transition:border-color .15s;scroll-margin-top:20px}
.fcard:hover{border-color:#b8ad93}
.fcard.open{border-color:var(--teal2);box-shadow:0 2px 10px rgba(47,74,76,.07)}
.fhead{display:grid;grid-template-columns:1fr 205px;gap:18px;padding:16px 20px;align-items:center}
.fhead-main{min-width:0}
.fhead-btn{appearance:none;background:none;border:0;padding:0;margin:0;width:100%;text-align:left;font:inherit;color:inherit;cursor:pointer;display:block}
.fbadges{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin-bottom:8px;font-family:"Poppins",sans-serif;font-size:11.5px}
.fbadge{display:inline-flex;align-items:center;gap:5px;font-weight:600;padding:3px 9px;border-radius:4px;letter-spacing:.3px;text-transform:uppercase;font-size:11px;text-decoration:none}
.fbadge.gold{background:var(--gold-bg);color:var(--gold-text);border:1px solid #d99b26}
.fbadge.blue{background:#dbeafe;color:#1e40af;border:1px solid #93c5fd}
.fbadge.green{background:#dcfce7;color:#166534;border:1px solid #86efac}
.fbadge.red{background:#fee2e2;color:#991b1b;border:1px solid #fca5a5}
.fbadge.appeal{background:#fff1f2;color:#9f1239;border:1px solid #fda4af;text-transform:none;font-size:11.5px}
.fbadge.teal{background:#e6efee;color:var(--teal);border:1px solid #9fb6b2;text-transform:none;font-weight:500;font-size:11.5px}
a.fbadge.teal:hover{background:var(--teal);color:#fff}
.fhead h2{margin:0 0 5px;font-size:18px;line-height:1.3;color:var(--teal)}
.fhead .ftarget{font-family:"Poppins",sans-serif;font-size:12.5px;color:var(--muted);line-height:1.5}
.foipa-id{white-space:nowrap;font-weight:600;color:var(--ink)}
.fhead .fwhy-preview{margin:8px 0 0;font-size:14.5px;color:#4a4644;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.fcard.open .fhead .fwhy-preview{display:none}
.ftoggle{font-family:"Poppins",sans-serif;font-size:12.5px;font-weight:600;color:var(--teal);margin-top:9px;display:inline-flex;align-items:center;gap:5px}
.fhead-btn:hover .ftoggle{color:var(--gold-text)}
.fclock{background:var(--bg);border:1.5px solid var(--line);border-radius:6px;padding:12px 14px;text-align:center;display:flex;flex-direction:column;justify-content:center;gap:2px}
.fclock .days-num{font-family:"Poppins",sans-serif;font-size:27px;font-weight:600;color:var(--teal);line-height:1.05}
.fclock.warn .days-num{color:var(--gold-text)}
.fclock.overdue .days-num{color:var(--red)}
.fclock.done .days-num{color:var(--green)}
.fclock.denied .days-num{color:var(--red)}
.fclock .days-lbl{font-family:"Poppins",sans-serif;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.7px;color:var(--muted)}
.fclock .days-sub{font-family:"Poppins",sans-serif;font-size:11.5px;color:var(--muted);margin-top:3px;line-height:1.35}
.fclock .bar-wrap{height:5px;background:#e2dac7;border-radius:3px;overflow:hidden;margin-top:6px}
.fclock .bar-fill{height:100%;background:var(--teal);border-radius:3px;transition:width .3s}
.fclock.warn .bar-fill{background:var(--gold-fill)}
.fclock.overdue .bar-fill{background:var(--red)}
.fclock.done .bar-fill{background:var(--green)}
.fclock.denied .bar-fill{background:var(--red)}
.fbody{display:none;border-top:1px solid var(--line);background:#fdfbf5;padding:18px 20px 20px}
.fcard.open .fbody{display:block}
.fbody-grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-bottom:14px}
.fbody h3{font-family:"Poppins",sans-serif;font-size:12px;text-transform:uppercase;letter-spacing:1.2px;color:var(--teal2);margin:0 0 6px}
.fbody p{margin:0 0 10px;font-size:15px;line-height:1.55}
.fbody ol,.fbody ul{margin:0;padding-left:20px;font-size:14.5px;line-height:1.55}
.fbody li{margin-bottom:6px}
.foutcome{background:var(--paper);border:1px solid var(--line);border-left:3.5px solid var(--gold-fill);border-radius:5px;padding:11px 14px;margin-top:12px;font-size:14.5px}
.foutcome.blue{border-left-color:var(--blue)}
.foutcome.red{border-left-color:var(--red)}
.foutcome.green{border-left-color:var(--green)}
.foutcome b{font-family:"Poppins",sans-serif;font-size:12.5px;color:var(--teal);text-transform:uppercase;letter-spacing:.5px;display:block;margin-bottom:2px}
.fmeta-foot{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;margin-top:14px;padding-top:12px;border-top:1px dashed var(--line);font-family:"Poppins",sans-serif;font-size:12.5px;color:var(--muted)}
.foia-empty{text-align:center;padding:36px 20px;background:var(--paper);border:1px dashed var(--line);border-radius:6px;color:var(--muted);font-family:"Poppins",sans-serif;display:none}

/* FBI Files / Downloads Page */
.dl-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:14px 0 18px}
.dl-cards .card{padding:18px 20px;display:flex;flex-direction:column}
.dl-cards .card h2{font-size:19px;margin:2px 0 4px}
.dl-cards .card .btns{margin-top:auto;padding-top:12px}
.dl-subfiles-callout{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 20px;background:var(--paper);border:1.5px solid var(--line);border-left:4px solid var(--teal);border-radius:6px;padding:16px 20px;margin:8px 0 22px}
.dl-subfiles-callout h2{margin:0 0 3px;font-size:17.5px}
.dl-subfiles-callout p{margin:0;font-size:14.5px;color:#4a4644;max-width:680px}
.dl-filter{display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:12px 14px;margin:10px 0 14px;font-family:"Poppins",sans-serif;font-size:13px}
.dl-filter input{flex:1;min-width:220px;font:13.5px "Poppins",sans-serif;padding:7px 11px;border:1.5px solid var(--line);border-radius:5px;background:#fff;color:var(--ink)}
.dl-filter .dl-count{color:var(--muted);font-size:12.5px;white-space:nowrap}
.dl-chips{display:flex;flex-wrap:wrap;gap:6px;width:100%}
.dl-table-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;background:var(--paper);border:1px solid var(--line);border-radius:6px;margin:6px 0 30px}
.dl-table{width:100%;border-collapse:collapse;font-size:15px}
.dl-table th{font-family:"Poppins",sans-serif;font-size:12px;text-transform:uppercase;letter-spacing:.6px;text-align:left;padding:10px 12px;background:#f5f0e2;color:var(--teal);border-bottom:2px solid var(--teal)}
.dl-table td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:middle}
.dl-table tr:last-child td{border-bottom:0}
.dl-topic-tag{display:inline-block;font-family:"Poppins",sans-serif;font-size:11px;font-weight:500;background:#efe8d3;color:var(--teal);padding:2px 7px;border-radius:10px;margin:1px 4px 1px 0;white-space:nowrap}

/* Web Article Reader: Progress, TOC Shell, Controls & Themes */
.art-progress{position:fixed;top:0;left:0;right:0;height:3px;z-index:120;background:transparent;pointer-events:none}
.art-progress-bar{height:100%;width:0;background:var(--gold-fill);transition:width .08s linear}
.art-wrap{max-width:1220px;margin:0 auto;padding:0 20px}
.art-crumb-bar{max-width:920px;margin:16px auto 8px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;justify-content:space-between;font-family:"Poppins",sans-serif;font-size:13px;color:var(--muted)}
.art-crumb-bar a{color:var(--teal)}
.art-shell{display:grid;grid-template-columns:240px minmax(0,920px);gap:28px;align-items:start;justify-content:center}
.art-toc{position:sticky;top:20px;max-height:calc(100vh - 40px);overflow-y:auto;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:14px 14px 16px;font-family:"Poppins",sans-serif}
.art-toc-hdr{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:1.4px;color:var(--muted);margin:0 0 8px;padding-bottom:6px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}
.art-toc ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}
.art-toc a{display:block;font-size:12.5px;line-height:1.35;color:var(--muted);text-decoration:none;padding:5px 8px;border-left:2.5px solid transparent;border-radius:0 4px 4px 0;transition:color .12s,background .12s,border-color .12s}
.art-toc a:hover{color:var(--teal);background:#f3ede0}
.art-toc a.active{color:var(--teal);font-weight:600;border-left-color:var(--gold-fill);background:#f5efe0}
.art-main{min-width:0}

.abar{position:sticky;top:0;z-index:12;display:flex;align-items:center;gap:8px 10px;flex-wrap:wrap;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:8px 12px;margin:0 auto 14px;max-width:920px;font-family:"Poppins",sans-serif;font-size:13px;box-shadow:0 2px 8px rgba(33,29,28,.06)}
.abar select{font:500 13px "Poppins",sans-serif;color:var(--ink);background:#fff;border:1.5px solid var(--line);border-radius:5px;padding:5px 9px;flex:1;min-width:160px;max-width:340px}
.abar .asz,.abar .atheme{display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:5px;overflow:hidden;background:#fff;flex-shrink:0}
.abar .asz button,.abar .atheme button{font:600 12px "Poppins",sans-serif;border:0;background:transparent;color:var(--teal);padding:5px 8px;cursor:pointer;white-space:nowrap}
.abar .asz button+button,.abar .atheme button+button{border-left:1px solid var(--line)}
.abar .asz button.on,.abar .atheme button.on{background:var(--teal);color:#fff}
.abar .aread-time{font-size:12px;color:var(--muted);white-space:nowrap}
.abar .abar-right{display:inline-flex;flex-wrap:wrap;gap:6px;margin-left:auto;align-items:center}
a.apdf{font-family:"Poppins",sans-serif;font-size:12.5px;font-weight:500;text-decoration:none;padding:5px 10px;border:1.5px solid var(--teal);border-radius:4px;color:var(--teal);background:transparent;white-space:nowrap;display:inline-flex;align-items:center;gap:4px;transition:all .12s}
a.apdf:hover{border-color:var(--gold-fill);color:var(--gold-text);background:var(--gold-bg)}

.wart{background:var(--paper);border:1px solid var(--line);border-radius:8px;padding:30px 36px 38px;margin:0 auto 24px;max-width:920px;font-size:17.5px;line-height:1.68;color:var(--ink);overflow-wrap:break-word}
body.art-sm .wart{font-size:15.8px;line-height:1.62}
body.art-lg .wart{font-size:19.8px;line-height:1.72}
.wart-hero{border-bottom:2px solid var(--teal);padding-bottom:22px;margin-bottom:24px}
.wart-banner{margin:0 0 16px;background:var(--bg);border:2px solid var(--teal2);border-radius:5px;padding:5px}
.wart-banner img{width:100%;height:auto;display:block;border-radius:3px;cursor:zoom-in}
.wart-kicker{font-family:"Poppins",sans-serif;font-size:12px;font-weight:600;letter-spacing:2px;text-transform:uppercase;color:var(--gold-text);margin:0 0 6px}
.wart-title{font-size:clamp(26px,4vw,36px);line-height:1.12;margin:0 0 6px;color:var(--teal)}
.wart-sub{font-style:italic;color:var(--teal2);font-size:clamp(17px,2.3vw,21px);line-height:1.35;margin:0 0 14px}
.wart-lede p{margin:0 0 12px;font-size:1.02em;color:#2c2826}
.wart-series-note{background:#f3ede0;border-left:3.5px solid var(--teal2);border-radius:4px;padding:10px 14px;margin:12px 0;font-size:.92em;line-height:1.55}
.wart-chips{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0 14px}
.wart-chips.cols-2{grid-template-columns:repeat(2,1fr)}
.wart-chip{border-radius:6px;padding:10px 13px;color:#fff;font-family:"Poppins",sans-serif;font-size:13px;line-height:1.42}
.wart-chip b{display:block;font-size:14px;font-weight:600;margin-bottom:3px}
.wart-chip.blue{background:var(--blue)}
.wart-chip.gold{background:var(--gold-fill)}
.wart-chip.red{background:var(--red)}
.wart-cover-meta{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px 18px;border-top:1px solid var(--line);padding-top:10px;margin-top:10px;font-family:"Poppins",sans-serif;font-size:12px;color:var(--muted)}

.wart-body h2{font-size:clamp(21px,3vw,26px);line-height:1.22;color:var(--teal);border-bottom:1.5px solid var(--line);padding-bottom:6px;margin:34px 0 12px;scroll-margin-top:68px}
.wart-body h3{font-size:clamp(17.5px,2.2vw,20px);line-height:1.3;color:var(--teal2);margin:24px 0 8px}
.wart-body h4{font-family:"Poppins",sans-serif;font-size:13.5px;text-transform:uppercase;letter-spacing:.7px;margin:0 0 6px}
.wart-body p{margin:0 0 13px}
.wart-body ul,.wart-body ol{margin:0 0 15px;padding-left:22px}
.wart-body li{margin-bottom:7px}
.wart-body .wart-li{margin:0 0 11px;padding-left:14px;border-left:2.5px solid #e0d8c3}
.wart-body .kicker,.wart-body .sec-kicker{font-family:"Poppins",sans-serif;font-size:12px;font-weight:600;letter-spacing:1.8px;text-transform:uppercase;color:var(--gold-text);margin:32px 0 4px}
.wart-body .kicker:after{display:none}
.wart-body .lede,.wart-body .sec-intro{font-size:.98em;color:var(--muted);margin-bottom:14px}
.wart-body a{color:var(--blue);word-break:break-word}
.wart-body code,.wart-body .mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.86em;background:#efe8d3;padding:1px 5px;border-radius:3px;color:#263839}
.wart-body .cite,.wart-body .cite-sm,.wart-body a.cite-lk{font-family:"Poppins",sans-serif;font-size:.84em}

/* Callouts, Verdict Boxes & Findings */
.wart-body .findings,.wart-body .summary-rail{border-left:3.5px solid var(--gold-fill);padding:8px 14px 8px 16px;margin:16px 0 20px;background:#faf5e8;border-radius:0 6px 6px 0}
.wart-body .callout{background:#f3f5f8;border:1px solid #d5dde8;border-left:4px solid var(--teal2);border-radius:6px;padding:13px 16px;margin:16px 0;font-size:.95em}
.wart-body .callout.warn{background:#fdf3df;border-color:#e6c88a;border-left-color:var(--gold-fill)}
.wart-body .callout.verdictbox,.wart-body .callout.verdict{background:#e8f4ec;border-color:#b7dcc4;border-left:5px solid var(--green)}
.wart-body .callout.callout-red,.wart-body .callout.con-box{background:#fbeaea;border-color:#e4b9b9;border-left-color:var(--red)}
.wart-body .callout .t,.wart-body .callout .callout-title{font-family:"Poppins",sans-serif;font-weight:600;font-size:.96em;color:var(--teal);display:block;margin-bottom:5px}
.wart-body .callout p:last-child{margin-bottom:0}

/* Figures, Snippets & Lightbox Zoom */
.wart-body figure,.wart-body .docfig,.wart-body .snippet-card{background:#fff;border:1.5px solid var(--line);border-radius:6px;padding:11px 13px 9px;margin:18px 0}
.wart-body .docfig .hd,.wart-body .snippet-hdr{display:flex;justify-content:space-between;flex-wrap:wrap;gap:4px 12px;font-family:"Poppins",sans-serif;font-size:13px;border-bottom:1px solid #e6e0d0;padding-bottom:6px;margin-bottom:9px}
.wart-body .docfig .hd b,.wart-body .snippet-title{color:var(--teal);font-weight:600}
.wart-body .docfig .hd span,.wart-body .snippet-meta{color:var(--muted);font-size:12px}
.wart-body figure img,.wart-body .docfig img,.wart-body .snippet-card img{max-width:100%;height:auto;display:block;margin:0 auto;border-radius:3px;cursor:zoom-in}
.wart-body figcaption,.wart-body .wart-cap,.wart-body .fine{font-family:"Poppins",sans-serif;font-size:13px;line-height:1.48;color:var(--muted);margin-top:7px}

/* Scrollable Responsive Tables + Scroll Cue */
.wart-body .tbl-wrap{position:relative;overflow-x:auto;-webkit-overflow-scrolling:touch;margin:16px 0 20px;border:1px solid var(--line);border-radius:6px;background:#fff}
.wart-body .tbl-wrap.can-scroll{box-shadow:inset -16px 0 14px -14px rgba(33,29,28,.28)}
.wart-body .tbl-wrap.scrolled-end{box-shadow:none}
.tbl-swipe-hint{display:none;font-family:"Poppins",sans-serif;font-size:11.5px;font-weight:600;color:var(--gold-text);text-align:right;margin:10px 2px -12px;letter-spacing:.3px}
.tbl-swipe-hint.show{display:block}
.wart-body table{width:100%;border-collapse:collapse;font-size:14.5px;line-height:1.45;min-width:500px}
.wart-body table.kv-tbl{min-width:0}
.wart-body th{font-family:"Poppins",sans-serif;font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.5px;color:var(--teal);background:#f5f0e2;text-align:left;border-bottom:2px solid var(--teal);padding:9px 11px}
.wart-body td{border-bottom:1px solid #e7e1d1;padding:8px 11px;vertical-align:top}
.wart-body tr:last-child td{border-bottom:0}
.wart-body tr.hl td{background:#fdf6e3}
.wart-body .tag,.wart-body span.verdict,.wart-body .tag-inf{display:inline-block;font-family:"Poppins",sans-serif;font-size:11.5px;font-weight:600;padding:2px 8px;border-radius:10px;white-space:nowrap}
.wart-body .tag.b{background:#e6eef8;color:var(--blue)}
.wart-body .tag.a,.wart-body .tag-inf{background:var(--gold-bg);color:var(--gold-text)}
.wart-body .tag.g,.wart-body span.verdict.g{background:#e5f2ea;color:var(--green)}
.wart-body .verdict.r{background:#f8e6e6;color:var(--red)}
.wart-body .verdict.a{background:var(--gold-bg);color:var(--gold-text)}
.wart-body .verdict.gr,.wart-body .tag.gr{background:#ececf1;color:#4a4a52}
.wart-body .sw{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-2px;margin-right:5px;border:1.5px solid var(--teal)}
.wart-body .sw.b{background:var(--blue);border-color:var(--blue)}
.wart-body .sw.a{background:var(--gold-fill);border-color:var(--gold-fill)}
.wart-body .sw.g{background:var(--green);border-color:var(--green)}
.wart-body .sw.r{background:var(--red);border-color:var(--red)}
.wart-body .legend,.wart-body .maplegend{display:flex;flex-wrap:wrap;gap:10px 16px;font-family:"Poppins",sans-serif;font-size:12.5px;color:var(--muted);margin:8px 0 12px}

/* Multi-Column Cards & Profiles */
.wart-body .two,.wart-body .pc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;margin:14px 0}
.wart-body .two>*,.wart-body .pc>*,.wart-chips>*{min-width:0}
.wart-body .pc .pro{background:#eaf5ee;border:1px solid #b7dcc4;border-radius:6px;padding:12px 14px}
.wart-body .pc .con{background:#fbeaea;border:1px solid #e4b9b9;border-radius:6px;padding:12px 14px}
.wart-body .pc .pro h4{color:var(--green)}
.wart-body .pc .con h4{color:var(--red)}
.wart-body .exp{border:1px solid var(--line);border-radius:6px;padding:14px 16px;margin:14px 0;background:#fff}
.wart-body .exp .top{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap;border-bottom:1px solid #eae4d3;padding-bottom:6px;margin-bottom:8px;font-family:"Poppins",sans-serif}
.wart-body .exp .rank{font-weight:600;color:var(--gold-text);font-size:13px}
.wart-body .exp .ttl{font-weight:600;color:var(--teal);font-size:16px;flex:1}
.wart-body .wart-prof-row{display:grid;grid-template-columns:220px 1fr;gap:18px;align-items:start;margin:18px 0;padding:14px;background:#fff;border:1px solid var(--line);border-radius:6px}
.wart-body .wart-prof-media img{width:100%;height:auto;display:block;border-radius:4px;border:1px solid var(--line);margin-bottom:6px;cursor:zoom-in}

/* Related FOIA Box & Article Footer Nav */
.art-related-foia{max-width:920px;margin:0 auto 20px;background:var(--paper);border:1px solid var(--line);border-left:4px solid var(--teal);border-radius:6px;padding:16px 20px}
.art-related-foia h2{margin:0 0 10px;font-size:17px;color:var(--teal)}
.art-foia-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.art-foia-list li{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;font-family:"Poppins",sans-serif;font-size:13px;padding-bottom:8px;border-bottom:1px dashed var(--line)}
.art-foia-list li:last-child{border-bottom:0;padding-bottom:0}
.art-foia-list a{font-weight:500;color:var(--teal);text-decoration:none}
.art-foia-list a:hover{color:var(--gold-text);text-decoration:underline}
.art-foot-nav{max-width:920px;margin:0 auto 34px;background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:16px 20px;display:flex;flex-direction:column;gap:14px;font-family:"Poppins",sans-serif;font-size:13.5px}
.art-foot-actions{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between}
.art-prevnext{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;border-top:1px solid var(--line);padding-top:14px}
.pn-card{display:flex;flex-direction:column;gap:3px;padding:11px 14px;border:1px solid var(--line);border-radius:6px;text-decoration:none;background:var(--bg);color:var(--ink);transition:border-color .12s}
.pn-card:hover{border-color:var(--gold-fill)}
.pn-card.next{text-align:right}
.pn-dir{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:var(--gold-text)}
.pn-ttl{font-size:14px;font-weight:600;color:var(--teal);line-height:1.3}

/* Reading Themes (Sepia & Dark) */
body.theme-sepia{--bg:#f2e7cf;--paper:#f8f0dc;--ink:#2a2015;--muted:#5e503f;--line:#d2c2a3}
body.theme-sepia .wart-body figure,body.theme-sepia .wart-body .docfig,body.theme-sepia .wart-body .snippet-card,body.theme-sepia .wart-body .tbl-wrap,body.theme-sepia .wart-body .exp,body.theme-sepia .wart-body .wart-prof-row{background:#fbf5e6}
body.theme-dark{--bg:#151d1e;--paper:#1d2728;--ink:#e7e2d7;--muted:#a8b5b2;--teal:#9ad0cc;--teal2:#b7dbd7;--line:#334547;--gold:#f4c676;--gold-text:#f4c676;--gold-bg:#382a12;--blue:#8ec2ff;--green:#7ad197;--red:#f39292}
body.theme-dark header.top{background:#101819}
body.theme-dark .wart-lede p{color:#dcd7cb}
body.theme-dark .wart-series-note,body.theme-dark .wart-body .findings,body.theme-dark .wart-body .summary-rail{background:#243132}
body.theme-dark .wart-body .callout{background:#222e33;border-color:#35484f}
body.theme-dark .wart-body .callout.warn{background:#312819;border-color:#6b5226}
body.theme-dark .wart-body .callout.verdictbox,body.theme-dark .wart-body .callout.verdict{background:#1b2f24;border-color:#315d44}
body.theme-dark .wart-body .callout.callout-red,body.theme-dark .wart-body .callout.con-box{background:#331e20;border-color:#6b353a}
body.theme-dark .wart-body figure,body.theme-dark .wart-body .docfig,body.theme-dark .wart-body .snippet-card,body.theme-dark .wart-body .tbl-wrap,body.theme-dark .wart-body .exp,body.theme-dark .wart-body .wart-prof-row{background:#222e30}
body.theme-dark .wart-body th{background:#263638;color:#d2ebe8}
body.theme-dark .wart-body td{border-bottom-color:#334547}
body.theme-dark .wart-body tr.hl td{background:#332b19 !important;color:#f5ebd4}
body.theme-dark .wart-body code,body.theme-dark .wart-body .mono{background:#2a3a3c;color:#e7e2d7}
body.theme-dark .wart-body .pc .pro{background:#1b2f24;border-color:#315d44}
body.theme-dark .wart-body .pc .con{background:#331e20;border-color:#6b353a}
body.theme-dark .abar select,body.theme-dark .abar .asz,body.theme-dark .abar .atheme{background:#151d1e;color:#e7e2d7;border-color:#3b5052}
body.theme-dark .abar .asz button.on,body.theme-dark .abar .atheme button.on{background:#3a6466;color:#fff}
body.theme-dark .art-toc a:hover,body.theme-dark .art-toc a.active{background:#263638}
body.theme-dark .pn-card{background:#162021}

/* Tap-to-Zoom Lightbox */
#tv-lightbox{position:fixed;inset:0;z-index:999;background:rgba(16,20,21,.94);display:none;flex-direction:column;align-items:center;justify-content:center;padding:14px}
#tv-lightbox.open{display:flex}
#tv-lightbox .lb-top{width:100%;max-width:1100px;display:flex;justify-content:space-between;align-items:center;color:#f2ead3;font-family:"Poppins",sans-serif;font-size:13px;margin-bottom:10px;gap:10px}
#tv-lightbox #lb-cap{flex:1;min-width:0;line-height:1.35;color:#f2ead3}
#tv-lightbox .lb-btns{display:flex;flex-wrap:nowrap;gap:8px;flex-shrink:0}
#tv-lightbox .lb-close{font:600 13.5px "Poppins",sans-serif;background:var(--gold-fill);color:#fff;border:0;border-radius:5px;padding:7px 13px;cursor:pointer;white-space:nowrap}
#tv-lightbox .lb-zoom{background:#35585a}
#tv-lightbox .lb-close:hover{filter:brightness(1.12)}
#tv-lightbox .lb-stage{max-width:96vw;max-height:82vh;overflow:auto;-webkit-overflow-scrolling:touch;border-radius:4px;background:#fff}
#tv-lightbox .lb-stage img{display:block;max-width:100%;height:auto}
#tv-lightbox .lb-stage.zoomed img{max-width:none;width:175%}

/* Site-Wide Search Modal */
#tv-search-modal{position:fixed;inset:0;z-index:1100;background:rgba(18,26,27,.72);display:none;align-items:flex-start;justify-content:center;padding:64px 14px 20px}
#tv-search-modal.open{display:flex}
.smod-box{width:100%;max-width:640px;background:var(--paper);color:var(--ink);border:1.5px solid var(--teal2);border-radius:8px;box-shadow:0 16px 40px rgba(0,0,0,.32);overflow:hidden;font-family:"Poppins",sans-serif}
.smod-head{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid var(--line);background:#f7f2e4}
.smod-head input{flex:1;font:500 15px "Poppins",sans-serif;border:1.5px solid var(--line);border-radius:5px;padding:8px 11px;background:#fff;color:var(--ink)}
.smod-head button{font:600 13px "Poppins",sans-serif;background:var(--teal);color:#fff;border:0;border-radius:5px;padding:8px 12px;cursor:pointer;white-space:nowrap}
.smod-head button:hover{background:var(--gold-fill)}
.smod-meta{font-size:12px;color:var(--muted);padding:7px 14px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:8px}
.smod-results{max-height:58vh;overflow-y:auto;padding:8px 10px 12px}
.smod-grp{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:1.1px;color:var(--gold-text);padding:8px 8px 4px}
.smod-item{display:block;padding:8px 10px;border-radius:5px;text-decoration:none;color:var(--ink);border:1px solid transparent}
.smod-item:hover,.smod-item.sel{background:#f2ead6;border-color:var(--gold-fill)}
.smod-item-t{font-size:14px;font-weight:600;color:var(--teal);line-height:1.3}
.smod-item-m{font-size:12px;color:var(--muted);margin-top:2px;line-height:1.35}
.smod-empty{padding:24px 12px;text-align:center;color:var(--muted);font-size:13.5px}

/* Responsive Breakpoints */
@media (max-width:1119px){
  .art-shell{display:block}
  .art-toc{display:none}
}
@media (max-width:860px){
  .tiles{grid-template-columns:repeat(2,1fr)}
  .tiles .tile,.tiles .tile:nth-child(n+4){grid-column:auto;margin-left:0}
  .tiles .tile:last-child{grid-column:1/-1}
  .foia-stats{grid-template-columns:repeat(2,1fr)}
  .fhead{grid-template-columns:1fr}
  .fclock{flex-direction:row;align-items:baseline;justify-content:space-between;text-align:left;padding:10px 14px;gap:10px}
  .fclock .bar-wrap{display:none}
  .fbody-grid{grid-template-columns:1fr}
  .spotlight{grid-template-columns:160px 1fr;gap:16px}
}
@media (max-width:760px){
  body.reader-page main.wrap{padding:0 4px;max-width:100%}
  body.reader-page .rbar{margin:8px 2px 8px;padding:7px 9px;gap:7px 9px;font-size:12px}
  body.reader-page .rbar h1.rt{min-width:115px;font-size:13px}
  .fbgrid,.dl-cards,.art-prevnext{grid-template-columns:1fr}
  .art-wrap{padding:0 10px}
  .wart{padding:20px 15px 28px;font-size:17px;line-height:1.64;border-radius:6px}
  .wart-chips,.wart-chips.cols-2,.wart-body .two,.wart-body .pc,.wart-body .wart-prof-row{grid-template-columns:1fr}
  .wart-body .wart-prof-media{max-width:240px}
  .wart-body figure[style*="width"]{width:auto !important}
  .wart-body img[style*="width"]{width:100% !important;max-width:100% !important;height:auto !important}
  .wart-body p[style*="font-size"]{font-size:inherit !important}
  .wart-body table[style*="font-size"]{font-size:14px !important}
  .abar{padding:7px 9px;gap:7px}
  .abar select{min-width:140px;max-width:none;flex:1 1 180px}
  .abar .abar-right{margin-left:0}
}
@media (max-width:680px){
  header.top{position:static}
  header.top .top-in{flex-direction:column;align-items:stretch;gap:6px;padding:10px 14px 6px}
  header.top .top-row1{display:flex;align-items:center;justify-content:space-between;gap:10px}
  .brand{font-size:14.5px;gap:7px}
  .nav-search-btn{order:0;padding:5px 9px;font-size:12.5px}
  .nav-search-btn kbd{display:none}
  nav.top-nav{display:flex;flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;gap:14px;min-height:38px;align-items:center;margin-left:0;padding-bottom:2px;scrollbar-width:none}
  nav.top-nav::-webkit-scrollbar{display:none}
  nav.top-nav a{font-size:13.5px;padding:7px 0;white-space:nowrap}
}
@media (max-width:600px){
  .tiles{grid-template-columns:1fr}
  .tiles .tile{margin-left:0}
  .foia-stats{grid-template-columns:repeat(2,1fr);gap:10px}
  button.fstat{padding:11px 12px}
  .fstat .num{font-size:23px}
  .home .hero{padding-top:16px}
  .spotlight{grid-template-columns:1fr;padding:15px}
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

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,400&family=Poppins:wght@500;600&display=swap">'

SEARCH_SVG = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M13 13l4 4" stroke-linecap="round"/></svg>'

SEARCH_MODAL_HTML = r'''<div id="tv-search-modal" role="dialog" aria-modal="true" aria-label="Search site" data-root="__ROOT__">
  <div class="smod-box">
    <div class="smod-head">
      <input type="search" id="tv-search-in" placeholder="Search write-ups, sections, FOIA requests, files…" autocomplete="off" aria-label="Search Thoughts in the Vortex">
      <button type="button" id="tv-search-close">Close</button>
    </div>
    <div class="smod-meta"><span id="tv-search-stat">Type to search write-ups, sections, and FOIA filings</span><span>↑↓ navigate · Enter open · Esc close</span></div>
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
    var q = (inp.value || '').trim().toLowerCase();
    selIdx = -1;
    if (!q) {
      var featured = idxData.filter(function(x){ return x.type === 'Write-up' || x.type === 'Explore'; }).slice(0, 10);
      renderGroups(featured, 'Quick links across the archive');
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
        scored.push({ score: score, item: item });
      }
    }
    scored.sort(function(a, b){ return b.score - a.score; });
    var top = scored.slice(0, 18).map(function(x){ return x.item; });
    renderGroups(top, scored.length + (scored.length === 1 ? ' match' : ' matches'));
  }

  function renderGroups(list, summary){
    statEl.textContent = summary;
    if (!list.length) {
      resEl.innerHTML = '<div class="smod-empty">No matching pages, sections, or FOIA requests found.</div>';
      return;
    }
    var order = ['Write-up', 'Section', 'FOIA', 'Explore'];
    var labels = { 'Write-up': 'Write-ups', 'Section': 'Article Sections', 'FOIA': 'FOIA Requests', 'Explore': 'Archive & Tools' };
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
    var tag = document.activeElement && document.activeElement.tagName;
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey && tag !== 'INPUT' && tag !== 'TEXTAREA' && tag !== 'SELECT') {
      e.preventDefault();
      openModal();
    }
  });
})();
</script>'''


def page(title, desc, body, depth=0, og_img=None, active='', canonical='', og_type='website', json_ld=None, wrap_cls='wrap'):
  up = '../' * depth
  clean_desc = trunc_words(desc, 190)
  img_path = og_img or 'assets/vortex_logo.jpg'
  img_url = f'{BASE_URL}/{img_path}'
  canon_tag = ''
  og_url_tag = ''
  if canonical is not None:
    c_url = f'{BASE_URL}/{canonical}'
    canon_tag = f'<link rel="canonical" href="{E(c_url)}">'
    og_url_tag = f'<meta property="og:url" content="{E(c_url)}">'
  ld_tag = f'<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>' if json_ld else ''

  nav_items = [
    ('writeups', 'Write-ups', f'{up}writeups/'),
    ('timeline', 'Timeline', f'{up}timeline/'),
    ('subfiles', 'Subfiles', f'{up}subfiles/'),
    ('downloads', 'FBI Files', f'{up}downloads/'),
    ('foia', 'FOIA', f'{up}foia/'),
    ('feedback', 'Feedback', f'{up}feedback/'),
  ]
  nav_html = ''.join(
    f'<a href="{href}"' + (' aria-current="page"' if key == active else '') + f'>{label}</a>'
    for key, label, href in nav_items
  )
  search_html = SEARCH_MODAL_HTML.replace('__ROOT__', up)

  return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(clean_desc)}">
{canon_tag}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(clean_desc)}"><meta property="og:type" content="{E(og_type)}">{og_url_tag}<meta property="og:image" content="{E(img_url)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(clean_desc)}"><meta name="twitter:image" content="{E(img_url)}">
<link rel="icon" href="{up}favicon.ico" sizes="32x32"><link rel="icon" href="{up}assets/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png" sizes="180x180"><link rel="alternate" type="application/rss+xml" title="{E(S["site_title"])}" href="{up}feed.xml">
{FONTS}<link rel="stylesheet" href="{up}assets/site.css?v={CSS_HASH}">{ld_tag}</head><body>
<a class="skip-link" href="#main-content">Skip to content</a>
<header class="top"><div class="wrap top-in"><div class="top-row1"><a class="brand" href="{up or './'}"><img class="brand-emblem" src="{up}assets/favicon-32.png" alt="" width="28" height="28"><span>THOUGHTS IN THE VORTEX</span></a><button type="button" class="nav-search-btn" id="tv-search-open" aria-label="Search site">{SEARCH_SVG}<span>Search</span><kbd>/</kbd></button></div><nav class="top-nav" aria-label="Primary">{nav_html}</nav></div></header>
<main id="main-content" class="{wrap_cls}">{body}</main>
<footer><div class="wrap">Thoughts in the Vortex · Research on NORJAK / Northwest Orient Flight 305 from the <a href="https://vault.fbi.gov/D-B-Cooper%20" target="_blank" rel="noopener">FBI Vault D.B. Cooper files</a>. Citations read Vault part / PDF page / Bates number.</div></footer>
{search_html}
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

# Collect search index entries and sitemap URLs as we build
search_index = [
  {'t': 'Write-ups', 'type': 'Explore', 'u': 'writeups/', 'm': 'All long-form NORJAK investigative reports', 's': S.get('intro', '')},
  {'t': S['timeline']['title'], 'type': 'Explore', 'u': S['timeline']['href'], 'm': 'Interactive minute-by-minute Flight 305 timeline (246 entries)', 's': S['timeline']['summary']},
  {'t': 'Subfiles Explorer (1–1,062)', 'type': 'Explore', 'u': 'subfiles/', 'm': 'All 1,062 NORJAK suspect and investigative subfiles with 40 portraits and 5,368 FBI pages', 's': 'subfiles suspects portraits redaction finder cohorts 1062 work copy'},
  {'t': 'FBI Files (OCR Text & Database)', 'type': 'Explore', 'u': 'downloads/', 'm': 'All 123 FBI Vault parts, 44,755 pages searchable OCR text and SQLite downloads', 's': 'downloads ocr sqlite zip fbi vault 123 parts 44755 pages'},
  {'t': 'FOIA Tracker', 'type': 'Explore', 'u': 'foia/', 'm': f'{nfoia} primary-source FBI FOIA requests with live daily counters', 's': S.get('foia', {}).get('intro', '')},
  {'t': 'Feedback & Suggestions', 'type': 'Explore', 'u': 'feedback/', 'm': 'Submit anonymous corrections, leads, or future topic ideas', 's': 'feedback anonymous suggestions tips'},
]

sitemap_urls = [
  f'{BASE_URL}/',
  f'{BASE_URL}/writeups/',
  f'{BASE_URL}/timeline/',
  f'{BASE_URL}/subfiles/',
  f'{BASE_URL}/downloads/',
  f'{BASE_URL}/foia/',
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

# Build /index.html (Home)
home_spot_art = art_href(feat['slug']) if has_art(feat['slug']) else f'r/{feat["slug"]}/'
home_spot_btns = (f'<a class="btn" href="{art_href(feat["slug"])}">Read article</a>' if has_art(feat['slug']) else '') + f'<a class="btn alt" href="{rd(feat["files"][0][1], feat["title"])}">Print PDF</a><a class="btn alt" href="r/{feat["slug"]}/">Overview</a>'
home_spot_cov = f'<a class="spotlight-cover" href="{home_spot_art}"><img src="assets/covers/{E(feat["cover"])}" alt="{E(feat["title"])} cover"></a>' if feat.get('cover') else ''

body = f'''<section class="home"><div class="hero"><div class="fr"><div><img src="assets/vortex_logo.jpg" alt="Thoughts in the Vortex"></div></div></div>
<h1 class="tagl">D.B. Cooper research from the FBI Vault files</h1>
<section class="spotlight" aria-label="Latest investigation">
  {home_spot_cov}
  <div>
    <div class="spotlight-kicker">Latest Investigation · {E(feat["date"])}</div>
    <h2><a href="{home_spot_art}">{E(feat["title"])}</a></h2>
    <p class="spot-sub">{E(feat["subtitle"])}</p>
    <p class="spot-sum">{E(feat["summary"])}</p>
    <div class="btns">{home_spot_btns}</div>
  </div>
</section>
<nav class="tiles" aria-label="Explore the archive">
<a class="tile" href="writeups/"><span class="tk">Write-ups</span><span class="td">{len(reports)} long-form primary-source investigations on Flight 305, DNA testing, Elsinore, parachutes, and Tena Bar, each tied to FBI Vault pages</span><span class="tg">Read reports →</span></a>
<a class="tile hot" href="{S["timeline"]["href"]}"><span class="tk">Timeline</span><span class="td">Flight 305 minute by minute: 246 entries from Portland to Reno, each beside the FBI page it comes from</span><span class="tg">Open the wheel →</span></a>
<a class="tile" href="subfiles/"><span class="tk">Subfiles (1–1,062)</span><span class="td">Every NORJAK suspect and investigative subfile, named and searchable, with 40 suspect portraits and 5,368 linked FBI pages in an in-site viewer</span><span class="tg">Explore →</span></a>
<a class="tile" href="downloads/"><span class="tk">FBI Files</span><span class="td">All 44,755 pages of the FBI's Cooper file as searchable OCR text, with direct links to every scan on the FBI Vault</span><span class="tg">Download →</span></a>
<a class="tile" href="foia/"><span class="tk">FOIA Tracker</span><span class="td">{nfoia} FOIA requests hunting missing serials, DNA bench notes, radio tapes, and unredacted files, with live daily wait counters</span><span class="tg">Track requests →</span></a>
</nav>
<p class="fbnote">Thoughts on a write-up, or a topic you'd like covered next? <a href="feedback/">Leave feedback or a suggestion →</a></p></section>'''

home_ld = {
  '@context': 'https://schema.org',
  '@type': 'WebSite',
  'name': S['site_title'],
  'url': f'{BASE_URL}/',
  'description': S['tagline'],
}

os.makedirs(os.path.join(ROOT, 'assets'), exist_ok=True)
os.makedirs(os.path.join(ROOT, 'writeups'), exist_ok=True)
open(os.path.join(ROOT, 'assets', 'site.css'), 'w', encoding='utf-8').write(CSS)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(
  page(S['site_title'] + ' · D.B. Cooper research', S['tagline'], body, 0, 'assets/vortex_logo.jpg', active='', canonical='', json_ld=home_ld)
)
open(os.path.join(ROOT, 'writeups', 'index.html'), 'w', encoding='utf-8').write(
  page('Write-ups · Thoughts in the Vortex', S['intro'], wbody, 1, 'assets/vortex_logo.jpg', active='writeups', canonical='writeups/')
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

  // Reading theme toggle (Parchment / Sepia / Dark)
  var thBtns = document.querySelectorAll('[data-art-theme]');
  function applyTheme(th){
    document.body.classList.remove('theme-sepia','theme-dark');
    if (th === 'sepia') document.body.classList.add('theme-sepia');
    if (th === 'dark') document.body.classList.add('theme-dark');
    thBtns.forEach(function(b){
      var on = b.getAttribute('data-art-theme') === th;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    try { localStorage.setItem('tv_art_theme', th); } catch(e){}
  }
  var initTh = 'parchment';
  try { initTh = localStorage.getItem('tv_art_theme') || 'parchment'; } catch(e){}
  applyTheme(initTh);
  thBtns.forEach(function(b){
    b.addEventListener('click', function(){ applyTheme(b.getAttribute('data-art-theme')); });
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
    'image': f'{BASE_URL}/assets/covers/{it["cover"]}' if it.get('cover') else f'{BASE_URL}/assets/vortex_logo.jpg',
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
    <div style="display:flex;flex-wrap:wrap;gap:8px">{pdf_links}<a class="apdf" href="../../../feedback/?w={quote(it["slug"])}">Leave feedback →</a></div>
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
      'image': f'{BASE_URL}/assets/covers/{it["cover"]}' if it.get('cover') else f'{BASE_URL}/assets/vortex_logo.jpg',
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
    page('FOIA Tracker · Thoughts in the Vortex', foia_cfg.get('intro', ''), foia_body, 1, 'assets/vortex_logo.jpg', active='foia', canonical='foia/')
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
    page('Reader · Thoughts in the Vortex', 'Read Thoughts in the Vortex reports in your browser.', rb, 1, 'assets/vortex_logo.jpg', active='writeups', canonical='read/')
  )

# Inject unified semantic header bar into timeline/index.html if present
tlp = os.path.join(ROOT, 'timeline', 'index.html')
if os.path.exists(tlp):
  t = open(tlp, encoding='utf-8').read()
  t = _re.sub(r'<!--tv-bar-->.*?<!--/tv-bar-->', '', t, flags=_re.S)
  bar = (
    '<!--tv-bar-->'
    '<style>'
    '.tv-bar{background:#2f4a4c;color:#f2ead3;border-bottom:1px solid rgba(255,255,255,.12);font-family:"Poppins",sans-serif}'
    '.tv-bar-in{max-width:1240px;margin:0 auto;padding:10px 18px;display:flex;align-items:center;justify-content:space-between;gap:14px}'
    '.tv-brand{display:inline-flex;align-items:center;gap:9px;color:#f2ead3;text-decoration:none;font-weight:600;font-size:16px;letter-spacing:.45px;white-space:nowrap;flex-shrink:0}'
    '.tv-brand:hover{color:#fff}'
    '.tv-emblem{width:28px;height:28px;border-radius:50%;object-fit:cover;border:1.5px solid rgba(242,234,211,.55);display:block;flex-shrink:0}'
    '.tv-nav{display:flex;align-items:center;gap:18px;margin-left:auto}'
    '.tv-nav a{color:#dfe8e5;text-decoration:none;font-size:14px;font-weight:500;white-space:nowrap;padding:4px 0;border-bottom:2px solid transparent}'
    '.tv-nav a:hover{color:#fff}'
    '.tv-nav a[aria-current="page"]{color:#fff;font-weight:600;border-bottom:2px solid #f4c676}'
    '@media (max-width:680px){'
    '.tv-bar{position:static}'
    '.tv-bar-in{flex-direction:column;flex-wrap:nowrap;align-items:stretch;gap:6px;padding:10px 14px 6px}'
    '.tv-brand{font-size:14.5px;gap:7px}'
    '.tv-nav{display:flex;flex-wrap:nowrap;min-width:0;overflow-x:auto;-webkit-overflow-scrolling:touch;gap:14px;min-height:38px;align-items:center;margin-left:0;padding-bottom:2px;scrollbar-width:none}'
    '.tv-nav::-webkit-scrollbar{display:none}'
    '.tv-nav a{font-size:13.5px;padding:7px 0;white-space:nowrap}'
    '}'
    '</style>'
    '<header class="tv-bar"><div class="tv-bar-in">'
    '<a class="tv-brand" href="../"><img class="tv-emblem" src="../assets/favicon-32.png" alt="" width="28" height="28"><span>THOUGHTS IN THE VORTEX</span></a>'
    '<nav class="tv-nav" aria-label="Primary">'
    '<a href="../writeups/">Write-ups</a>'
    '<a href="../timeline/" aria-current="page">Timeline</a>'
    '<a href="../subfiles/">Subfiles</a>'
    '<a href="../downloads/">FBI Files</a>'
    '<a href="../foia/">FOIA</a>'
    '<a href="../feedback/">Feedback</a>'
    '</nav></div></header>'
    '<!--/tv-bar-->'
  )
  t = _re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + bar, t, count=1)
  open(tlp, 'w', encoding='utf-8').write(t)

# Build /downloads/index.html
parts_path = os.path.join(ROOT, '_src', 'parts.json')
if os.path.exists(parts_path):
  PARTS = json.load(open(parts_path, encoding='utf-8'))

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
    <h2>Looking for a specific suspect or subfile?</h2>
    <p>Browse all 1,062 NORJAK suspect and investigative subfiles, 40 suspect portraits, and 5,368 linked FBI Vault pages in the interactive Subfiles Explorer.</p>
  </div>
  <a class="btn" href="../subfiles/">Open Subfiles Explorer →</a>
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
    page('The FBI files, searchable · Thoughts in the Vortex', 'OCR text of all 44,755 pages of the FBI Vault D.B. Cooper file, labeled by Part, PDF page and Bates number.', dl, 1, 'assets/vortex_logo.jpg', active='downloads', canonical='downloads/')
  )

# Build /feedback/index.html and /feedback/admin/index.html
API = S.get('feedback_api', '')
opts = ''.join(f'<option value="{E(i["slug"])}">{E(i["title"])}</option>' for i in items if i['kind'] == 'report')
pk = [i for i in items if i['kind'] == 'packet']
if pk:
  opts += '<optgroup label="Source packets">' + ''.join(f'<option value="{E(i["slug"])}">{E(i["title"])}</option>' for i in pk) + '</optgroup>'
opts += (
  '<optgroup label="Elsewhere on the site">'
  f'<option value="timeline">{E(S["timeline"]["title"])}</option>'
  '<option value="subfiles">Subfiles Explorer (1–1,062)</option>'
  '<option value="downloads">FBI Files (OCR text and database)</option>'
  '<option value="foia">FOIA Tracker</option>'
  '<option value="site">The site in general</option>'
  '</optgroup>'
)

fb_path = os.path.join(ROOT, '_src', 'feedback_body.html')
if os.path.exists(fb_path):
  fb = open(fb_path, encoding='utf-8').read().replace('{{API}}', E(API)).replace('{{OPTIONS}}', opts)
  os.makedirs(os.path.join(ROOT, 'feedback'), exist_ok=True)
  open(os.path.join(ROOT, 'feedback', 'index.html'), 'w', encoding='utf-8').write(
    page('Feedback & suggestions · Thoughts in the Vortex', 'Leave anonymous feedback on a Thoughts in the Vortex write-up, or suggest a topic for a future one.', fb, 1, 'assets/vortex_logo.jpg', active='feedback', canonical='feedback/')
  )

fa_path = os.path.join(ROOT, '_src', 'feedback_admin_body.html')
if os.path.exists(fa_path):
  fa = open(fa_path, encoding='utf-8').read().replace('{{API}}', E(API))
  os.makedirs(os.path.join(ROOT, 'feedback', 'admin'), exist_ok=True)
  open(os.path.join(ROOT, 'feedback', 'admin', 'index.html'), 'w', encoding='utf-8').write(
    page('Feedback inbox · Thoughts in the Vortex', 'Private', fa, 2, 'assets/vortex_logo.jpg', active='feedback', canonical=None).replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">')
  )

# Build 404.html with root-relative paths
page_404 = page(
  'Not found · Thoughts in the Vortex',
  'Page not found',
  '<h1 style="margin-top:40px">Lost in the vortex</h1><p>That page isn\'t here. <a href="/">Back to the home page</a>.</p>',
  0,
  'assets/vortex_logo.jpg',
  active='',
  canonical=None,
)
for old_ref, new_ref in [
  ('href="assets/', 'href="/assets/'),
  ('src="assets/', 'src="/assets/'),
  ('href="favicon.ico"', 'href="/favicon.ico"'),
  ('href="feed.xml"', 'href="/feed.xml"'),
  ('href="timeline/', 'href="/timeline/'),
  ('href="subfiles/', 'href="/subfiles/'),
  ('href="writeups/', 'href="/writeups/'),
  ('href="downloads/', 'href="/downloads/'),
  ('href="foia/', 'href="/foia/'),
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
  f'User-agent: *\nAllow: /\nDisallow: /feedback/admin/\nSitemap: {BASE_URL}/sitemap.xml\n'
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
