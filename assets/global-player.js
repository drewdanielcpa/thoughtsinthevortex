(function () {
  "use strict";

  // Never render inside the seamless navigation iframe shell or on /podcast/ itself
  if (window.self !== window.top) return;
  if (/(^|\/)podcast(\/index\.html|\/)?$/i.test(window.location.pathname)) return;

  const ACTIVE_KEY = "tv_cv_active_v1";
  const PROGRESS_KEY = "tv_cv_progress_v1";
  const SPEEDS = [0.8, 1, 1.25, 1.5, 2];

  const scriptEl = document.currentScript || document.querySelector('script[src*="global-player.js"]');
  const SITE_ROOT = scriptEl && scriptEl.src
    ? new URL("../", scriptEl.src).href
    : new URL("/", window.location.href).href;
  const ART_URL = new URL("assets/cooper_vortex_logo.jpg", SITE_ROOT).href;
  const PODCAST_URL = new URL("podcast/", SITE_ROOT).href;

  function normPath(p) {
    return String(p || "/").replace(/\/index\.html$/i, "/").replace(/\/+$/, "") || "/";
  }
  const PODCAST_PATH_NORM = normPath(new URL(PODCAST_URL).pathname);

  function readSession() {
    try {
      const raw = localStorage.getItem(ACTIVE_KEY);
      if (!raw) return null;
      const obj = JSON.parse(raw);
      if (!obj || typeof obj !== "object" || obj.dismissed || !obj.id || !obj.audio) return null;
      // Expire stale sessions older than 7 days
      if (obj.updatedAt && Date.now() - obj.updatedAt > 7 * 86400 * 1000) return null;
      return obj;
    } catch {
      return null;
    }
  }

  let session = readSession();
  if (!session) return;

  /* ---------- Exact FFmpeg Xing TOC Seek-Drift Engine ---------- */
  let cachedToc = null;
  function getXingToc(b64) {
    if (cachedToc) return cachedToc;
    if (!b64) return null;
    try {
      const bin = atob(b64);
      if (bin.length !== 100) return null;
      const arr = new Array(101);
      for (let i = 0; i < 100; i++) arr[i] = bin.charCodeAt(i);
      arr[100] = 256;
      cachedToc = arr;
      return arr;
    } catch {
      return null;
    }
  }
  function xingMp3LandedTime(toc, dur, seekSec) {
    const s = Math.max(0, Math.min(dur, seekSec));
    const i = Math.max(0, Math.min(99, Math.floor((s / dur) * 100)));
    return s + ((toc[i] / 256) - (i / 100)) * dur;
  }
  function xingExactSeek(toc, dur, trueSec) {
    if (!toc || !dur || trueSec <= 2 || trueSec >= dur - 2) {
      return { seekSec: trueSec, landedTrue: trueSec };
    }
    const bucketWidth = dur / 100;
    const padLo = Math.min(0.6, bucketWidth * 0.08);
    const padHi = Math.min(1.5, bucketWidth * 0.15);
    let bestSeek = trueSec;
    let bestLanded = trueSec;
    let bestScore = Infinity;
    for (let i = 0; i < 100; i++) {
      const bias = ((toc[i] / 256) - (i / 100)) * dur;
      const loS = (i / 100) * dur + (i === 0 ? 0 : padLo);
      const hiS = ((i + 1) / 100) * dur - padHi;
      if (hiS <= loS) continue;
      const cand = Math.max(loS, Math.min(hiS, trueSec - bias));
      const landed = cand + bias;
      const diff = landed - trueSec;
      const score = diff > 1.5 ? diff * 1.35 : Math.abs(diff);
      if (score < bestScore) {
        bestScore = score;
        bestSeek = cand;
        bestLanded = landed;
      }
    }
    return { seekSec: bestSeek, landedTrue: bestLanded };
  }

  function fmtTime(sec) {
    const s = Math.max(0, Math.floor(sec || 0));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const r = s % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h > 0 ? `${h}:${pad(m)}:${pad(r)}` : `${m}:${pad(r)}`;
  }

  /* ---------- Self-Contained B2 Dual-Theme Styles ---------- */
  const style = document.createElement("style");
  style.id = "tv-gp-style";
  style.textContent = `
    #tv-gp-bar{
      --gp-paper:#fbf7ee;--gp-paper-alt:#f1eadb;--gp-line:#c5b89e;--gp-gold:#b9872b;
      --gp-gold-bg:rgba(185,135,43,.14);--gp-gold-txt:#875d12;--gp-coral:#c94e35;--gp-coral-hi:#a93d27;
      --gp-title:#10222f;--gp-body:#2c3a44;--gp-muted:#5a656e;--gp-hover:#ece3cf;--gp-green:#2b7a4b;
      position:fixed;bottom:0;left:0;right:0;z-index:990;
      background:var(--gp-paper);color:var(--gp-title);
      border-top:2px solid var(--gp-gold);box-shadow:0 -8px 28px rgba(10,19,28,.22);
      padding:8px 16px;font-family:"Inter",system-ui,-apple-system,sans-serif;box-sizing:border-box;
    }
    :root[data-theme="dark"] #tv-gp-bar{
      --gp-paper:#0f1c28;--gp-paper-alt:#152534;--gp-line:rgba(167,211,206,.24);--gp-gold:rgba(214,166,74,.65);
      --gp-gold-bg:rgba(214,166,74,.16);--gp-gold-txt:#e8c474;--gp-coral:#d95c42;--gp-coral-hi:#ea6c52;
      --gp-title:#f2ead8;--gp-body:#d5dfde;--gp-muted:#9bb0b6;--gp-hover:#1c3144;--gp-green:#5fd08a;
      box-shadow:0 -8px 28px rgba(0,0,0,.55);
    }
    #tv-gp-bar *{box-sizing:border-box}
    body.tv-gp-open{padding-bottom:84px}
    .tv-gp-in{max-width:1240px;margin:0 auto;display:grid;grid-template-columns:minmax(180px,265px) auto minmax(180px,1fr) auto;gap:14px;align-items:center}
    .tv-gp-id{display:flex;align-items:center;gap:10px;min-width:0;text-decoration:none;color:inherit}
    .tv-gp-id:hover .tv-gp-title{color:var(--gp-coral)}
    .tv-gp-art{width:40px;height:40px;border-radius:7px;object-fit:cover;border:1.5px solid var(--gp-gold);background:#fcfbf7;flex-shrink:0;display:block}
    .tv-gp-meta{min-width:0;flex:1}
    .tv-gp-kicker{display:flex;align-items:center;gap:5px;font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--gp-gold-txt);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .tv-gp-dot{width:6px;height:6px;border-radius:50%;background:var(--gp-green);flex-shrink:0}
    .tv-gp-title{font-size:13px;font-weight:700;color:var(--gp-title);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}
    .tv-gp-transport{display:inline-flex;align-items:center;gap:7px}
    .tv-gp-skip{height:30px;padding:0 9px;border-radius:999px;border:1px solid var(--gp-line);background:var(--gp-paper-alt);color:var(--gp-title);font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:11.5px;font-weight:600;cursor:pointer;white-space:nowrap}
    .tv-gp-skip:hover{border-color:var(--gp-gold);background:var(--gp-hover)}
    .tv-gp-play{width:38px;height:38px;border-radius:50%;border:0;background:var(--gp-coral);color:#fff;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 3px 10px rgba(201,78,53,.32);flex-shrink:0}
    .tv-gp-play:hover{background:var(--gp-coral-hi)}
    .tv-gp-play svg{width:16px;height:16px;fill:currentColor}
    .tv-gp-track{display:flex;align-items:center;gap:9px;min-width:0}
    .tv-gp-time{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:11.5px;font-weight:600;color:var(--gp-title);white-space:nowrap;min-width:42px}
    .tv-gp-time-dur{color:var(--gp-muted);text-align:right}
    .tv-gp-scrub{position:relative;flex:1;height:20px;display:flex;align-items:center;cursor:pointer;touch-action:none}
    .tv-gp-rail{position:relative;width:100%;height:5px;border-radius:99px;background:var(--gp-line)}
    .tv-gp-fill{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:99px;background:var(--gp-coral);pointer-events:none}
    .tv-gp-thumb{position:absolute;top:50%;left:0;width:13px;height:13px;border-radius:50%;background:var(--gp-coral);border:2px solid var(--gp-paper);box-shadow:0 1px 4px rgba(0,0,0,.35);transform:translate(-50%,-50%);pointer-events:none}
    .tv-gp-utils{display:inline-flex;align-items:center;gap:6px}
    .tv-gp-btn{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:11.5px;padding:6px 9px;border-radius:7px;border:1px solid var(--gp-line);background:var(--gp-paper-alt);color:var(--gp-title);cursor:pointer;font-weight:600;white-space:nowrap;text-decoration:none;display:inline-flex;align-items:center;gap:4px}
    .tv-gp-btn:hover{border-color:var(--gp-gold);background:var(--gp-hover)}
    .tv-gp-btn-pod{background:var(--gp-gold-bg);border-color:var(--gp-gold);color:var(--gp-gold-txt)}
    .tv-gp-btn-pod:hover{background:var(--gp-gold);color:#fff}
    .tv-gp-close{width:30px;height:30px;border-radius:7px;border:1px solid var(--gp-line);background:var(--gp-paper-alt);color:var(--gp-muted);font-size:17px;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer}
    .tv-gp-close:hover{border-color:var(--gp-coral);color:var(--gp-coral)}
    .tv-gp-close-mob{display:none}
    #tv-gp-frame{position:fixed;top:0;left:0;right:0;bottom:var(--tv-gp-h,74px);width:100%;height:calc(100dvh - var(--tv-gp-h,74px));border:0;background:var(--bg,#f6f1e4);z-index:980}
    #tv-gp-frame.hidden{display:none}
    body.tv-gp-shell{overflow:hidden !important;padding-bottom:0 !important}
    body.tv-gp-shell > *:not(#tv-gp-frame):not(#tv-gp-bar):not(#tv-gp-audio){visibility:hidden;pointer-events:none}
    @media (max-width:740px){
      body.tv-gp-open{padding-bottom:104px}
      #tv-gp-bar{padding:7px 12px 9px}
      .tv-gp-in{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center}
      .tv-gp-id{flex:1 1 150px;min-width:0;gap:8px;order:1}
      .tv-gp-art{width:34px;height:34px}
      .tv-gp-transport{order:2;gap:5px;flex-shrink:0}
      .tv-gp-skip{height:28px;padding:0 7px;font-size:11px}
      .tv-gp-play{width:34px;height:34px}
      .tv-gp-close-mob{display:inline-flex;order:3;width:28px;height:28px;flex-shrink:0}
      .tv-gp-track{order:4;flex:1 1 calc(100% - 150px);min-width:150px;gap:7px}
      .tv-gp-time{font-size:11px;min-width:auto}
      .tv-gp-utils{order:5;flex:0 0 auto;gap:5px}
      .tv-gp-close-desk{display:none}
      .tv-gp-btn{padding:4px 7px;font-size:11px}
    }
  `;
  document.head.appendChild(style);

  /* ---------- Build DOM ---------- */
  const frame = document.createElement("iframe");
  frame.id = "tv-gp-frame";
  frame.className = "hidden";
  frame.title = "Thoughts in the Vortex";

  const audio = document.createElement("audio");
  audio.id = "tv-gp-audio";
  audio.preload = "metadata";
  audio.style.display = "none";

  const bar = document.createElement("div");
  bar.id = "tv-gp-bar";
  bar.setAttribute("role", "region");
  bar.setAttribute("aria-label", "The Cooper Vortex persistent podcast player");

  const startSec = Math.max(0, Number(session.trueTime || 0));
  const durSec = Math.max(0, Number(session.dur_s || 0));
  let speedIdx = Math.max(0, SPEEDS.indexOf(Number(session.speed || 1)));
  if (speedIdx < 0) speedIdx = 1;

  function makePodcastLink(sec) {
    const u = new URL(PODCAST_URL);
    u.searchParams.set("ep", session.id);
    const t = Math.max(0, Math.floor(sec || 0));
    if (t > 0) u.searchParams.set("t", String(t));
    return u.href;
  }

  bar.innerHTML = `
    <div class="tv-gp-in">
      <a class="tv-gp-id" id="tv-gp-jump" href="${makePodcastLink(startSec)}" title="Open episode transcript on The Cooper Vortex Archive">
        <img class="tv-gp-art" src="${ART_URL}" alt="The Cooper Vortex logo" width="40" height="40">
        <div class="tv-gp-meta">
          <span class="tv-gp-kicker"><span class="tv-gp-dot" aria-hidden="true"></span><span>EP ${String(session.ep || "?")} · The Cooper Vortex</span></span>
          <div class="tv-gp-title" id="tv-gp-title"></div>
        </div>
      </a>
      <div class="tv-gp-transport">
        <button type="button" class="tv-gp-skip" id="tv-gp-back" aria-label="Rewind 15 seconds">-15s</button>
        <button type="button" class="tv-gp-play" id="tv-gp-play" aria-label="Play">
          <svg id="tv-gp-ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5L13.5 8 4 13.5z"/></svg>
        </button>
        <button type="button" class="tv-gp-skip" id="tv-gp-fwd" aria-label="Forward 30 seconds">+30s</button>
      </div>
      <button type="button" class="tv-gp-close tv-gp-close-mob" id="tv-gp-close-mob" aria-label="Close podcast player">×</button>
      <div class="tv-gp-track">
        <span class="tv-gp-time" id="tv-gp-cur">${fmtTime(startSec)}</span>
        <div class="tv-gp-scrub" id="tv-gp-scrub" role="slider" tabindex="0" aria-label="Podcast playback position" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
          <div class="tv-gp-rail">
            <div class="tv-gp-fill" id="tv-gp-fill"></div>
            <div class="tv-gp-thumb" id="tv-gp-thumb"></div>
          </div>
        </div>
        <span class="tv-gp-time tv-gp-time-dur" id="tv-gp-dur">${fmtTime(durSec)}</span>
      </div>
      <div class="tv-gp-utils">
        <button type="button" class="tv-gp-btn" id="tv-gp-speed" title="Playback speed">${SPEEDS[speedIdx]}x</button>
        <a class="tv-gp-btn tv-gp-btn-pod" id="tv-gp-transcript" href="${makePodcastLink(startSec)}" title="Return to full transcript">↩ Transcript</a>
        <button type="button" class="tv-gp-close tv-gp-close-desk" id="tv-gp-close-desk" aria-label="Close podcast player">×</button>
      </div>
    </div>
  `;

  document.body.appendChild(frame);
  document.body.appendChild(audio);
  document.body.appendChild(bar);
  document.body.classList.add("tv-gp-open");

  const titleEl = document.getElementById("tv-gp-title");
  const jumpEl = document.getElementById("tv-gp-jump");
  const transcriptEl = document.getElementById("tv-gp-transcript");
  const playBtn = document.getElementById("tv-gp-play");
  const playIco = document.getElementById("tv-gp-ico");
  const backBtn = document.getElementById("tv-gp-back");
  const fwdBtn = document.getElementById("tv-gp-fwd");
  const curEl = document.getElementById("tv-gp-cur");
  const durEl = document.getElementById("tv-gp-dur");
  const scrubEl = document.getElementById("tv-gp-scrub");
  const fillEl = document.getElementById("tv-gp-fill");
  const thumbEl = document.getElementById("tv-gp-thumb");
  const speedBtn = document.getElementById("tv-gp-speed");
  const closeDesk = document.getElementById("tv-gp-close-desk");
  const closeMob = document.getElementById("tv-gp-close-mob");

  titleEl.textContent = session.title || `Episode ${session.ep || ""}`;

  function syncBarHeight() {
    const h = Math.ceil(bar.getBoundingClientRect().height || 74);
    document.documentElement.style.setProperty("--tv-gp-h", `${h}px`);
  }
  if (typeof ResizeObserver !== "undefined") new ResizeObserver(syncBarHeight).observe(bar);
  window.addEventListener("resize", syncBarHeight, { passive: true });
  syncBarHeight();

  /* ---------- Playback & Drift State ---------- */
  let audioLoaded = false;
  let autoDrift = 0;
  let pendingSeek = null;
  let displayTrue = startSec;
  let isScrubbing = false;
  let lastSaved = 0;
  let isDismissed = false;

  function getDur() {
    return Number(session.dur_s || audio.duration || 0);
  }
  function getTrueTime() {
    if (!audioLoaded) return displayTrue;
    const dur = getDur();
    const t = Math.max(0, (audio.currentTime || 0) - autoDrift);
    return dur > 0 ? Math.min(dur, t) : t;
  }
  function updateUI(trueSec) {
    displayTrue = Math.max(0, Number(trueSec || 0));
    const dur = getDur();
    const pct = dur > 0 ? Math.max(0, Math.min(100, (displayTrue / dur) * 100)) : 0;
    curEl.textContent = fmtTime(displayTrue);
    if (dur > 0) durEl.textContent = fmtTime(dur);
    fillEl.style.width = `${pct.toFixed(2)}%`;
    thumbEl.style.left = `${pct.toFixed(2)}%`;
    scrubEl.setAttribute("aria-valuenow", String(Math.round(pct)));
    const href = makePodcastLink(displayTrue);
    jumpEl.href = href;
    transcriptEl.href = href;
  }
  function updateIcon() {
    const playing = audioLoaded && !audio.paused && !audio.ended;
    playBtn.setAttribute("aria-label", playing ? "Pause" : "Play");
    playIco.innerHTML = playing
      ? '<rect x="3.5" y="2.5" width="3.5" height="11" rx="1"/><rect x="9" y="2.5" width="3.5" height="11" rx="1"/>'
      : '<path d="M4 2.5L13.5 8 4 13.5z"/>';
  }
  function saveState(dismissed) {
    if (isDismissed && !dismissed) return;
    try {
      const t = Math.max(0, Math.floor(getTrueTime()));
      const dur = getDur();
      const next = Object.assign({}, session, {
        trueTime: t,
        dur_s: dur,
        playing: !dismissed && audioLoaded && !audio.paused,
        speed: SPEEDS[speedIdx] || 1,
        dismissed: Boolean(dismissed),
        updatedAt: Date.now()
      });
      session = next;
      localStorage.setItem(ACTIVE_KEY, JSON.stringify(next));
      if (t >= 10 && (!dur || t < dur - 25)) {
        const raw = localStorage.getItem(PROGRESS_KEY);
        const prog = raw ? JSON.parse(raw) : {};
        prog[session.id] = { t, dur, updated: Date.now() };
        localStorage.setItem(PROGRESS_KEY, JSON.stringify(prog));
      }
    } catch {}
  }

  function seekTo(targetTrue, autoPlay) {
    const dur = getDur();
    let target = Math.max(0, Number(targetTrue || 0));
    if (dur > 2) target = Math.min(dur - 1, target);
    const toc = getXingToc(session.x);
    const res = xingExactSeek(toc, dur, target);
    autoDrift = target > 0 ? (res.seekSec - res.landedTrue) : 0;
    updateUI(res.landedTrue);

    if (!audioLoaded) {
      audioLoaded = true;
      audio.src = session.audio;
      pendingSeek = { setAt: Date.now() };
      const onMeta = () => {
        pendingSeek = { setAt: Date.now() };
        audio.currentTime = res.seekSec;
        audio.playbackRate = SPEEDS[speedIdx];
        if (autoPlay) audio.play().catch(() => {});
        updateIcon();
        audio.removeEventListener("loadedmetadata", onMeta);
      };
      audio.addEventListener("loadedmetadata", onMeta);
      audio.load();
      return;
    }

    pendingSeek = { setAt: Date.now() };
    audio.currentTime = res.seekSec;
    audio.playbackRate = SPEEDS[speedIdx];
    if (autoPlay) audio.play().catch(() => {});
    saveState(false);
  }

  audio.addEventListener("seeked", () => {
    const dur = getDur();
    const toc = getXingToc(session.x);
    const cur = audio.currentTime || 0;
    pendingSeek = null;
    if (toc && dur > 0 && cur > 2) {
      autoDrift = cur - xingMp3LandedTime(toc, dur, cur);
    } else if (cur <= 2) {
      autoDrift = 0;
    }
    updateUI(getTrueTime());
  });
  audio.addEventListener("play", () => { updateIcon(); saveState(false); });
  audio.addEventListener("pause", () => { updateIcon(); saveState(false); });
  audio.addEventListener("ended", () => { updateIcon(); saveState(true); });
  audio.addEventListener("timeupdate", () => {
    if (audio.seeking || (pendingSeek && Date.now() - pendingSeek.setAt < 6000)) return;
    const t = getTrueTime();
    if (!isScrubbing) updateUI(t);
    const now = Date.now();
    if (now - lastSaved > 5000) {
      lastSaved = now;
      saveState(false);
    }
  });

  playBtn.addEventListener("click", () => {
    if (!audioLoaded) {
      seekTo(displayTrue, true);
      return;
    }
    if (audio.paused) audio.play().catch(() => {});
    else audio.pause();
  });
  backBtn.addEventListener("click", () => seekTo(getTrueTime() - 15, audioLoaded && !audio.paused));
  fwdBtn.addEventListener("click", () => seekTo(getTrueTime() + 30, audioLoaded && !audio.paused));
  speedBtn.addEventListener("click", () => {
    speedIdx = (speedIdx + 1) % SPEEDS.length;
    if (audioLoaded) audio.playbackRate = SPEEDS[speedIdx];
    speedBtn.textContent = `${SPEEDS[speedIdx]}x`;
    saveState(false);
  });

  function scrubAt(clientX, commit) {
    const dur = getDur();
    if (!dur) return;
    const r = scrubEl.getBoundingClientRect();
    const frac = Math.max(0, Math.min(1, (clientX - r.left) / Math.max(1, r.width)));
    const t = frac * dur;
    updateUI(t);
    if (commit) seekTo(t, audioLoaded && !audio.paused);
  }
  scrubEl.addEventListener("pointerdown", (e) => {
    isScrubbing = true;
    scrubEl.setPointerCapture(e.pointerId);
    scrubAt(e.clientX, false);
  });
  scrubEl.addEventListener("pointermove", (e) => { if (isScrubbing) scrubAt(e.clientX, false); });
  scrubEl.addEventListener("pointerup", (e) => {
    if (!isScrubbing) return;
    isScrubbing = false;
    scrubAt(e.clientX, true);
  });
  scrubEl.addEventListener("pointercancel", () => { isScrubbing = false; });

  /* ---------- Seamless Navigation Shell When Playing on Non-Podcast Pages ---------- */
  let shellActive = false;
  let shellUrl = "";
  let frameObs = null;

  function openInShell(urlStr) {
    const sm = document.getElementById("tv-search-modal");
    if (sm && sm.classList.contains("open")) sm.classList.remove("open");
    syncBarHeight();
    shellActive = true;
    shellUrl = urlStr;
    document.body.classList.add("tv-gp-shell");
    frame.classList.remove("hidden");
    try { history.pushState({ tvGpShell: true, url: urlStr }, "", urlStr); } catch {}
    frame.src = urlStr;
  }

  frame.addEventListener("load", () => {
    if (!shellActive) return;
    let fw, fd, fh;
    try {
      fw = frame.contentWindow;
      fd = frame.contentDocument || fw.document;
      fh = fw.location.href;
    } catch { return; }
    if (!fh || fh === "about:blank") return;
    if (fd.title) document.title = fd.title;
    if (fh !== shellUrl) {
      shellUrl = fh;
      try { history.pushState({ tvGpShell: true, url: fh }, "", fh); } catch {}
    }
    try {
      const syncT = () => {
        const dt = fd.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
        if (document.documentElement.getAttribute("data-theme") !== dt) {
          document.documentElement.setAttribute("data-theme", dt);
        }
      };
      syncT();
      if (frameObs) frameObs.disconnect();
      frameObs = new MutationObserver(syncT);
      frameObs.observe(fd.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
      fw.addEventListener("hashchange", () => {
        try {
          shellUrl = fw.location.href;
          history.replaceState({ tvGpShell: true, url: shellUrl }, "", shellUrl);
        } catch {}
      });
      fd.addEventListener("click", (ev) => {
        if (ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
        const a = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
        if (!a) return;
        const rh = a.getAttribute("href");
        if (!rh || rh.startsWith("#") || rh.startsWith("javascript:")) return;
        let u;
        try { u = new URL(rh, fw.location.href); } catch { return; }
        if (u.origin !== window.location.origin) {
          if (!a.getAttribute("target")) { a.setAttribute("target", "_blank"); a.setAttribute("rel", "noopener"); }
          return;
        }
        if (normPath(u.pathname) === PODCAST_PATH_NORM) {
          ev.preventDefault();
          saveState(false);
          window.location.href = u.search ? u.href : makePodcastLink(getTrueTime());
        }
      }, true);
    } catch {}
  });

  document.addEventListener("click", (e) => {
    if (shellActive || !audioLoaded || audio.paused) return;
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a || a.hasAttribute("download") || a.closest("#tv-gp-bar")) return;
    const tgt = (a.getAttribute("target") || "").trim().toLowerCase();
    if (tgt && tgt !== "_self") return;
    const rh = a.getAttribute("href");
    if (!rh || rh.startsWith("#") || rh.startsWith("javascript:") || rh.startsWith("mailto:") || rh.startsWith("tel:")) return;
    let u;
    try { u = new URL(rh, window.location.href); } catch { return; }
    if (u.origin !== window.location.origin) return;
    if (/\.(pdf|zip|db|sqlite|json|xml|txt|csv|mp3|wav|m4a|png|jpe?g|webp|gif|svg)$/i.test(u.pathname)) return;
    if (normPath(u.pathname) === PODCAST_PATH_NORM) {
      saveState(false);
      return;
    }
    e.preventDefault();
    openInShell(u.href);
  }, true);

  function dismissBar() {
    const dest = shellActive ? shellUrl : "";
    isDismissed = true;
    audio.pause();
    saveState(true);
    bar.remove();
    frame.remove();
    audio.remove();
    document.body.classList.remove("tv-gp-open", "tv-gp-shell");
    if (dest) window.location.replace(dest);
  }
  closeDesk.addEventListener("click", dismissBar);
  closeMob.addEventListener("click", dismissBar);

  jumpEl.addEventListener("click", () => saveState(false));
  transcriptEl.addEventListener("click", () => saveState(false));
  window.addEventListener("pagehide", () => { if (!isDismissed) saveState(false); });

  updateUI(startSec);
  updateIcon();
})();
