#!/usr/bin/env python3
"""Génère index.html depuis catalog.json.

L'identifiant d'application Chromecast (Google Cast) se passe par la variable
d'environnement CAST_APP_ID ou par l'option --cast-app-id. Sans identifiant, le
bouton Cast reste visible mais propose le repli « Ouvrir dans YouTube ».
"""

import argparse
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(BASE_DIR, "catalog.json")
OUT_PATH = os.path.join(BASE_DIR, "index.html")
CAST_APP_ID = os.environ.get("CAST_APP_ID", "").strip()

HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0d1220">
<meta name="description" content="Tous les épisodes de C'est pas sorcier : recherche par thème ou à la voix, lecture immédiate et diffusion sur Chromecast.">
<title>C'est pas sorcier — toutes les émissions</title>
<style>
  *{box-sizing:border-box}
  :root{
    --bg:#0d1220; --card:#141e32; --card-2:#18233a; --line:#25324a; --line-2:#324563;
    --text:#f2f5fa; --muted:#9fb0c8; --accent:#ffc53d; --accent-ink:#1a1405;
    --header-h:104px;
  }
  html{scroll-behavior:smooth}
  body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);-webkit-font-smoothing:antialiased}
  button,input{font:inherit}
  button{-webkit-tap-highlight-color:transparent}
  [hidden]{display:none !important}
  svg{display:block}
  .sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}

  /* ---------- Header compact ---------- */
  header{position:sticky;top:0;z-index:30;background:rgba(13,18,32,.94);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line);padding:8px 12px 10px}
  .topbar-row{display:flex;align-items:center;justify-content:space-between;gap:8px;max-width:1200px;margin:0 auto}
  h1{margin:0;font-size:1.12rem;line-height:1.1;letter-spacing:.01em;font-weight:800;white-space:nowrap}
  h1 .accent{color:var(--accent)}
  .actions{display:flex;align-items:center;gap:6px}
  .icon-btn{width:40px;height:40px;padding:0;border-radius:12px;border:1px solid var(--line-2);background:#1a2740;color:#eaf0fa;display:grid;place-items:center;cursor:pointer;flex:0 0 auto}
  .icon-btn svg{width:20px;height:20px}
  .icon-btn:hover{background:#22345a}
  .icon-btn:focus-visible,.chip:focus-visible,.card:focus-visible,.voice-btn:focus-visible,.btn-more:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
  #btn-cast{position:relative}
  #btn-cast.available{color:var(--accent);border-color:#6b5516}
  #btn-cast.connected{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
  #btn-cast.connected::after{content:"";position:absolute;top:5px;right:5px;width:7px;height:7px;border-radius:50%;background:#1b7f3b;box-shadow:0 0 0 2px var(--accent)}
  .search-row{position:relative;max-width:1200px;margin:8px auto 0}
  #search{width:100%;height:44px;padding:0 48px 0 40px;border-radius:12px;border:1.5px solid #2a3a58;background:var(--card-2);color:var(--text);font-size:16px;outline:none;-webkit-appearance:none}
  #search::placeholder{color:#8196b5}
  #search:focus{border-color:var(--accent)}
  .search-ico{position:absolute;left:12px;top:50%;transform:translateY(-50%);color:#8196b5;pointer-events:none}
  .search-ico svg{width:19px;height:19px}
  #btn-voice{position:absolute;right:4px;top:4px;width:36px;height:36px;padding:0;border:0;border-radius:9px;background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;cursor:pointer}
  #btn-voice svg{width:19px;height:19px}
  #btn-voice.listening{background:#ff5a5a;color:#fff;animation:pulse 1.1s infinite}
  @keyframes pulse{50%{opacity:.65}}

  /* ---------- Zone voix (hors header, ne mange pas l'écran) ---------- */
  .voice-zone{padding:10px 14px 0;max-width:1200px;margin:0 auto;color:#cfe0f5;font-size:.92rem;line-height:1.4}
  #voice-status{margin:0}
  #alts{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
  .alt{padding:7px 11px;border-radius:999px;border:1px solid #35507c;background:#16263f;color:#dbe7f7;cursor:pointer;font-size:.84rem;text-align:left}
  .alt:hover{background:#1e3357}

  /* ---------- Thèmes : une seule rangée défilante ---------- */
  .themes{display:flex;gap:8px;overflow-x:auto;padding:10px 12px 6px;margin:0 auto;max-width:1200px;scrollbar-width:none;-webkit-overflow-scrolling:touch;scroll-snap-type:x proximity}
  .themes::-webkit-scrollbar{display:none}
  .chip{flex:0 0 auto;padding:8px 12px;border-radius:999px;border:1.5px solid var(--line-2);background:#131e33;color:#d7e2f2;font-size:.87rem;font-weight:600;white-space:nowrap;cursor:pointer;scroll-snap-align:start}
  .chip:hover{border-color:#4a6591}
  .chip.active{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
  .chip .n{opacity:.65;font-weight:600;margin-left:4px;font-size:.86em}

  main{padding:0 0 28px}
  .list-head{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:2px 14px 8px;max-width:1200px;margin:0 auto;color:var(--muted);font-size:.8rem}
  #shown{font-variant-numeric:tabular-nums}

  /* ---------- Lecteur ---------- */
  .player{display:none;margin:10px auto 6px;padding:0 12px;width:100%;max-width:980px;scroll-margin-top:112px}
  .player.open{display:block}
  .player-head{display:flex;gap:8px;align-items:center;margin-bottom:8px}
  .player-title-wrap{flex:1;min-width:0}
  .player-kicker{display:block;font-size:.66rem;text-transform:uppercase;letter-spacing:.09em;color:var(--accent);font-weight:800;margin-bottom:2px}
  #now-title{font-size:.98rem;font-weight:800;line-height:1.25;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .frame{position:relative;width:100%;aspect-ratio:16/9;background:#000;border-radius:14px;overflow:hidden}
  .frame iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
  .cast-screen{padding:22px 16px;border-radius:14px;border:1px solid #2b3f63;background:radial-gradient(120% 140% at 50% 0%,#1d3154 0%,#111b30 70%);text-align:center}
  .cast-screen .cast-ico{width:46px;height:46px;margin:0 auto 8px;color:var(--accent)}
  .cast-screen .cast-ico svg{width:100%;height:100%}
  #cast-now{font-weight:800;font-size:1rem;line-height:1.3;margin-bottom:4px}
  .cast-screen p{margin:0 0 12px;color:var(--muted);font-size:.86rem}
  .player-foot{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px}
  .btn-secondary{display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 12px;border-radius:10px;border:1.5px solid #2f4266;background:#172540;color:#e8eef8;font-weight:600;font-size:.85rem;cursor:pointer;text-decoration:none}
  .btn-secondary:hover{background:#203356}
  .btn-secondary svg{width:16px;height:16px}
  .btn-secondary.accent{color:var(--accent);border-color:#6b5516}

  /* ---------- Grille de cartes : liste horizontale sur mobile ---------- */
  .grid{display:grid;grid-template-columns:1fr;gap:10px;padding:0 12px;max-width:1200px;margin:0 auto}
  .card{display:flex;gap:10px;width:100%;align-items:stretch;padding:8px;border-radius:14px;border:1px solid var(--line);background:var(--card);color:inherit;text-align:left;cursor:pointer;overflow:hidden;transition:border-color .15s,background .15s}
  .card:hover{border-color:#4b638c;background:#17233a}
  .card:active{transform:scale(.995)}
  .thumb{position:relative;flex:0 0 132px;aspect-ratio:16/9;align-self:center;border-radius:10px;overflow:hidden;background:#0a0f18}
  .thumb img{width:100%;height:100%;object-fit:cover;display:block}
  .dur{position:absolute;right:5px;bottom:5px;background:rgba(0,0,0,.82);color:#fff;padding:1px 5px;border-radius:5px;font-size:.68rem;font-weight:700;font-variant-numeric:tabular-nums}
  .meta{display:flex;flex-direction:column;justify-content:space-between;flex:1;min-width:0;padding:1px 2px 1px 0}
  .meta .t{font-weight:700;font-size:.92rem;line-height:1.28;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
  .meta .th{color:var(--accent);font-size:.7rem;font-weight:700;margin-top:4px;text-transform:uppercase;letter-spacing:.04em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #empty{display:none;padding:22px 4px;color:var(--muted);font-size:.98rem}
  .more-wrap{display:flex;justify-content:center;padding:16px 12px 0}
  .btn-more{padding:11px 18px;border-radius:12px;border:1.5px solid var(--line-2);background:#172540;color:var(--text);font-weight:700;font-size:.9rem;cursor:pointer}
  .btn-more:hover{background:#203356}

  footer{padding:16px 16px 34px;max-width:900px;margin:0 auto;color:#7f93b1;font-size:.82rem;line-height:1.5;text-align:center}

  /* ---------- Feuille Cast ---------- */
  .sheet-backdrop{position:fixed;inset:0;z-index:60;background:rgba(4,8,16,.72);display:flex;align-items:flex-end;justify-content:center;padding:12px}
  .sheet{width:100%;max-width:440px;background:#16223a;border:1px solid var(--line-2);border-radius:18px;padding:18px 16px calc(16px + env(safe-area-inset-bottom));box-shadow:0 20px 60px rgba(0,0,0,.55)}
  .sheet h2{margin:0 0 8px;font-size:1.05rem}
  .sheet p{margin:0 0 14px;color:#c6d5ea;font-size:.92rem;line-height:1.45}
  .sheet-actions{display:flex;flex-direction:column;gap:8px}
  .sheet-actions button,.sheet-actions a{width:100%;padding:12px 14px;border-radius:12px;font-weight:700;font-size:.94rem;cursor:pointer;text-align:center;text-decoration:none;display:flex;align-items:center;justify-content:center;gap:8px}
  .sheet-actions .primary{background:var(--accent);color:var(--accent-ink);border:0}
  .sheet-actions .secondary{background:#1b2a46;color:#e8eef8;border:1.5px solid #33496d}
  .sheet-actions .danger{background:#3a1c22;color:#ffd7dc;border:1.5px solid #7a3340}

  @media (min-width:640px){
    header{padding:10px 16px 12px}
    h1{font-size:1.35rem}
    .icon-btn{width:42px;height:42px}
    .themes{padding:12px 16px 6px}
    .list-head{padding:2px 16px 10px}
    .grid{grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;padding:0 16px}
    .card{display:block;padding:0}
    .card:hover{transform:translateY(-1px)}
    .thumb{flex:none;border-radius:14px 14px 0 0;aspect-ratio:16/9}
    .meta{padding:10px 12px 12px}
    .meta .t{font-size:.93rem;-webkit-line-clamp:2}
    .meta .th{font-size:.72rem}
    .sheet-backdrop{align-items:center}
    .player{margin-top:14px}
    #now-title{font-size:1.1rem}
  }
  @media (prefers-reduced-motion:reduce){
    html{scroll-behavior:auto}
    *{animation:none !important;transition:none !important}
  }
</style>
</head>
<body>
<header>
  <div class="topbar-row">
    <h1>C'est pas <span class="accent">sorcier</span></h1>
    <div class="actions">
      <button class="icon-btn" id="btn-cast" type="button" aria-label="Diffuser sur Chromecast" title="Diffuser sur Chromecast">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M1 18v3h3c0-1.66-1.34-3-3-3zm0-4v2c2.76 0 5 2.24 5 5h2c0-3.87-3.13-7-7-7zm0-4v2c4.97 0 9 4.03 9 9h2C12 14.93 7.07 10 1 10zm20-7H3c-1.1 0-2 .9-2 2v3h2V5h18v14h-7v2h7c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z"/></svg>
      </button>
      <button class="icon-btn" id="btn-random" type="button" aria-label="Épisode au hasard" title="Épisode au hasard">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 3h5v5M4 20 21 3M21 16v5h-5M15 15l6 6M4 4l5 5"/></svg>
      </button>
      <button class="icon-btn" id="btn-full" type="button" aria-label="Plein écran" title="Plein écran">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/></svg>
      </button>
    </div>
  </div>
  <div class="search-row">
    <span class="search-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg></span>
    <input id="search" type="search" placeholder="Chercher : volcan, requin…" autocomplete="off" aria-label="Chercher un épisode">
    <button id="btn-voice" type="button" aria-label="Recherche vocale" title="Recherche vocale">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v4M8 21h8"/></svg>
    </button>
  </div>
</header>

<div class="voice-zone" id="voice-zone" hidden>
  <p id="voice-status" role="status" aria-live="polite"></p>
  <div id="alts"></div>
</div>

<main>
  <section class="player" id="player-wrap" aria-label="Lecteur">
    <div class="player-head">
      <div class="player-title-wrap">
        <span class="player-kicker" id="player-kicker">En lecture</span>
        <div id="now-title"></div>
      </div>
      <button class="icon-btn" id="btn-player-full" type="button" aria-label="Plein écran" title="Plein écran">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"/></svg>
      </button>
      <button class="icon-btn" id="btn-close" type="button" aria-label="Fermer le lecteur" title="Fermer">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>
      </button>
    </div>
    <div class="frame" id="frame"></div>
    <div class="cast-screen" id="cast-screen" hidden>
      <div class="cast-ico" aria-hidden="true"><svg viewBox="0 0 24 24"><path fill="currentColor" d="M1 18v3h3c0-1.66-1.34-3-3-3zm0-4v2c2.76 0 5 2.24 5 5h2c0-3.87-3.13-7-7-7zm0-4v2c4.97 0 9 4.03 9 9h2C12 14.93 7.07 10 1 10zm20-7H3c-1.1 0-2 .9-2 2v3h2V5h18v14h-7v2h7c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z"/></svg></div>
      <div id="cast-now"></div>
      <p>La vidéo est envoyée sur votre TV.</p>
      <button class="btn-secondary danger" id="btn-cast-stop2" type="button">Arrêter la diffusion</button>
    </div>
    <div class="player-foot">
      <button class="btn-secondary accent" id="btn-cast-player" type="button">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M1 18v3h3c0-1.66-1.34-3-3-3zm0-4v2c2.76 0 5 2.24 5 5h2c0-3.87-3.13-7-7-7zm0-4v2c4.97 0 9 4.03 9 9h2C12 14.93 7.07 10 1 10zm20-7H3c-1.1 0-2 .9-2 2v3h2V5h18v14h-7v2h7c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z"/></svg>
        <span id="cast-player-label">Diffuser sur Chromecast</span>
      </button>
      <a class="btn-secondary" id="yt-link" href="https://www.youtube.com" target="_blank" rel="noopener">Ouvrir dans YouTube</a>
    </div>
  </section>

  <nav class="themes" id="themes" aria-label="Thèmes"></nav>
  <div class="list-head">
    <span id="count"></span>
    <span id="shown"></span>
  </div>
  <div id="empty">Aucune émission trouvée. Essaie un autre mot, ou parle avec le bouton micro.</div>
  <div id="grid" class="grid"></div>
  <div class="more-wrap">
    <button class="btn-more" id="btn-more" type="button" hidden>Charger plus d'épisodes</button>
  </div>
</main>

<footer>
  Émissions lues depuis la chaîne YouTube officielle « C'est pas sorcier » (lecture intégrée, rien n'est hébergé ici).
  Pour regarder sur la TV : bouton Cast (Chromecast), ou « Ouvrir dans YouTube » pour utiliser le bouton Cast de YouTube.
  Astuce voix : « je veux regarder l'émission sur les vers de terre ».
</footer>

<script>
var EPISODES = __CATALOG__;
var CAST_APP_ID = __CAST_APP_ID__;
var CAST_NS = "urn:x-cast:fr.cest-pas-sorcier";
var PAGE_SIZE = 24;

var activeTheme = "Tous";
var query = "";
var filteredList = [];
var renderedCount = 0;
var currentEp = null;
var playerOpen = false;
var searchTimer = null;

function norm(s){
  return (s || "").toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "")
    .replace(/['’]/g, " ").replace(/[^a-z0-9 ]/g, " ").replace(/\\s+/g, " ").trim();
}
function $(id){ return document.getElementById(id); }

EPISODES.forEach(function(e){ e._n = norm(e.title); });
var themeCounts = {};
var themes = ["Tous"];
EPISODES.forEach(function(e){
  themeCounts[e.theme] = (themeCounts[e.theme] || 0) + 1;
  if (themes.indexOf(e.theme) === -1) themes.push(e.theme);
});
themes.sort(function(a, b){ return a === "Tous" ? -1 : b === "Tous" ? 1 : a.localeCompare(b, "fr"); });

function fmtDur(sec){
  var m = Math.round((sec || 0) / 60);
  return m + " min";
}
function watchUrl(ep){
  return "https://www.youtube.com/watch?v=" + encodeURIComponent(ep.id);
}
function thumbSrc(id, size){
  return "https://i.ytimg.com/vi/" + encodeURIComponent(id) + "/" + size + ".jpg";
}

/* ---------- Thèmes ---------- */
function renderThemes(){
  var nav = $("themes");
  nav.innerHTML = "";
  themes.forEach(function(t){
    var n = t === "Tous" ? EPISODES.length : (themeCounts[t] || 0);
    var b = document.createElement("button");
    b.type = "button";
    b.className = "chip" + (t === activeTheme ? " active" : "");
    b.setAttribute("aria-pressed", t === activeTheme ? "true" : "false");
    b.appendChild(document.createTextNode(t));
    var s = document.createElement("span");
    s.className = "n";
    s.textContent = n;
    b.appendChild(s);
    b.onclick = function(){
      activeTheme = t;
      renderThemes();
      applyFilters();
      var active = nav.querySelector(".chip.active");
      if (active && active.scrollIntoView) active.scrollIntoView({block:"nearest", inline:"nearest", behavior:"smooth"});
    };
    nav.appendChild(b);
  });
}

/* ---------- Filtre + chargement progressif ---------- */
function filtered(){
  var q = norm(query);
  var toks = q ? q.split(" ").filter(function(w){ return w.length > 2; }) : [];
  return EPISODES.filter(function(e){
    if (activeTheme !== "Tous" && e.theme !== activeTheme) return false;
    if (!toks.length) return true;
    return toks.every(function(w){ return e._n.indexOf(w) !== -1; });
  });
}

function hasMore(){ return renderedCount < filteredList.length; }

function updateListHead(){
  var total = filteredList.length;
  var isDefault = activeTheme === "Tous" && !query.trim();
  $("count").textContent = isDefault
    ? total + " émissions, classées par thème"
    : total + (total > 1 ? " émissions trouvées" : " émission trouvée");
  $("shown").textContent = total > PAGE_SIZE ? renderedCount + " / " + total : "";
}

function makeCard(e){
  var card = document.createElement("button");
  card.type = "button";
  card.className = "card";
  card.setAttribute("aria-label", "Lire : " + e.title);

  var thumb = document.createElement("div");
  thumb.className = "thumb";
  var img = document.createElement("img");
  img.alt = "";
  img.width = 320;
  img.height = 180;
  img.loading = "lazy";
  img.decoding = "async";
  img.sizes = "(max-width: 639px) 132px, 260px";
  img.srcset = thumbSrc(e.id, "mqdefault") + " 320w, " + thumbSrc(e.id, "hqdefault") + " 480w";
  img.src = thumbSrc(e.id, "mqdefault");
  img.onerror = function(){
    if (img.dataset.fallback) return;
    img.dataset.fallback = "1";
    img.removeAttribute("srcset");
    img.src = thumbSrc(e.id, "hqdefault");
  };
  var dur = document.createElement("span");
  dur.className = "dur";
  dur.textContent = fmtDur(e.dur);
  thumb.appendChild(img);
  thumb.appendChild(dur);

  var meta = document.createElement("div");
  meta.className = "meta";
  var t = document.createElement("div");
  t.className = "t";
  t.textContent = e.title;
  var th = document.createElement("div");
  th.className = "th";
  th.textContent = e.theme;
  meta.appendChild(t);
  meta.appendChild(th);

  card.appendChild(thumb);
  card.appendChild(meta);
  card.onclick = function(){ play(e); };
  return card;
}

function renderNextPage(){
  if (!hasMore()) return;
  var grid = $("grid");
  var frag = document.createDocumentFragment();
  var end = Math.min(renderedCount + PAGE_SIZE, filteredList.length);
  for (var i = renderedCount; i < end; i++){
    frag.appendChild(makeCard(filteredList[i]));
  }
  grid.appendChild(frag);
  renderedCount = end;
  $("btn-more").hidden = !hasMore();
  updateListHead();
}

function applyFilters(){
  filteredList = filtered();
  renderedCount = 0;
  $("grid").innerHTML = "";
  $("empty").style.display = filteredList.length ? "none" : "block";
  $("btn-more").hidden = true;
  updateListHead();
  renderNextPage();
}

var loadObserver = null;
if ("IntersectionObserver" in window){
  loadObserver = new IntersectionObserver(function(entries){
    for (var i = 0; i < entries.length; i++){
      if (entries[i].isIntersecting && hasMore()) renderNextPage();
    }
  }, {rootMargin: "800px 0px"});
  loadObserver.observe($("btn-more"));
}
$("btn-more").onclick = renderNextPage;

/* ---------- Lecteur local (embed YouTube nocookie) ---------- */
function setPlayerScroll(){
  if (!playerOpen) return;
  var top = $("player-wrap").getBoundingClientRect().top + window.pageYOffset - 112;
  window.scrollTo({top: Math.max(0, top), behavior: "smooth"});
}

function stopLocalFrame(){
  $("frame").innerHTML = "";
}

function playLocal(e){
  currentEp = e;
  playerOpen = true;
  $("player-wrap").classList.add("open");
  $("cast-screen").hidden = true;
  $("frame").hidden = false;
  $("player-kicker").textContent = "En lecture";
  $("now-title").textContent = e.title;
  $("yt-link").href = watchUrl(e);
  $("yt-link").hidden = false;
  stopLocalFrame();
  var f = document.createElement("iframe");
  f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(e.id) + "?autoplay=1&rel=0";
  f.title = e.title;
  f.allow = "accelerometer; autoplay; encrypted-media; picture-in-picture; fullscreen";
  f.allowFullscreen = true;
  $("frame").appendChild(f);
  setPlayerScroll();
}

function play(e){
  if (castConnected) {
    currentEp = e;
    playerOpen = true;
    $("player-wrap").classList.add("open");
    $("now-title").textContent = e.title;
    $("player-kicker").textContent = "Sur la TV";
    $("yt-link").href = watchUrl(e);
    $("yt-link").hidden = false;
    stopLocalFrame();
    $("frame").hidden = true;
    showCastScreen(e);
    sendToCast(e);
    setPlayerScroll();
    return;
  }
  playLocal(e);
}

function closePlayer(){
  playerOpen = false;
  currentEp = null;
  stopLocalFrame();
  $("cast-screen").hidden = true;
  $("frame").hidden = false;
  $("player-wrap").classList.remove("open");
  if (castConnected) stopCast();
}
$("btn-close").onclick = closePlayer;
$("btn-player-full").onclick = function(){ goFull($("player-wrap")); };

/* ---------- Plein écran ---------- */
function goFull(el){
  var target = el || document.documentElement;
  if (target.requestFullscreen) target.requestFullscreen().catch(function(){});
  else if (target.webkitRequestFullscreen) target.webkitRequestFullscreen();
}
$("btn-full").onclick = function(){ goFull(document.documentElement); };

/* ---------- Au hasard ---------- */
$("btn-random").onclick = function(){
  var list = filtered();
  if (list.length) play(list[Math.floor(Math.random() * list.length)]);
};

/* ---------- Recherche texte ---------- */
$("search").addEventListener("input", function(ev){
  query = ev.target.value;
  clearTimeout(searchTimer);
  searchTimer = setTimeout(applyFilters, 120);
});

/* ---------- Voix (Web Speech API, fr-FR) ---------- */
var FILLER = ["je","veux","voudrais","aimerais","regarder","voir","mets","met","lance","lancer","joue","jouer",
  "emission","episode","video","sur","le","la","les","des","du","de","un","une","au","aux","a","en","dans",
  "avec","pour","qui","parle","parlant","concernant","stp","sil","te","plait","moi","nous","on","ce","cette",
  "celui","celle","cest","pas","sorcier","cherche","trouve","montre","donne","envie","ai","as","est","sont","faire","fais"];

function setVoiceStatus(text){
  var zone = $("voice-zone");
  $("voice-status").textContent = text || "";
  zone.hidden = !text;
}
function voiceTokens(text){
  return norm(text).split(" ").filter(function(w){
    return w.length > 2 && FILLER.indexOf(w) === -1;
  });
}
function scoreEpisode(e, toks){
  var score = 0;
  toks.forEach(function(w){
    if (e._n.indexOf(w) !== -1) score += w.length;
    else if (w.endsWith("s") && e._n.indexOf(w.slice(0, -1)) !== -1) score += w.length - 1;
    else if (e._n.indexOf(w + "s") !== -1) score += w.length;
  });
  return score;
}
function handleVoice(text){
  var toks = voiceTokens(text);
  var alts = $("alts");
  alts.innerHTML = "";
  if (!toks.length){
    setVoiceStatus("J'ai entendu « " + text + " », mais je n'ai pas compris quoi lancer. Réessaie avec un sujet : volcan, dinosaures, ver de terre…");
    return;
  }
  var ranked = EPISODES.map(function(e){ return {e: e, s: scoreEpisode(e, toks)}; })
    .filter(function(r){ return r.s > 0; })
    .sort(function(a, b){ return b.s - a.s; });
  if (!ranked.length){
    setVoiceStatus("Rien trouvé pour « " + toks.join(" ") + " ». Je te montre la recherche :");
    query = toks.join(" ");
    $("search").value = query;
    activeTheme = "Tous";
    renderThemes();
    applyFilters();
    return;
  }
  var best = ranked[0].e;
  setVoiceStatus("Je lance : " + best.title + (castConnected ? " (sur votre TV)" : ""));
  play(best);
  if (ranked.length > 1){
    var label = document.createElement("span");
    label.textContent = "Autres idées :";
    label.style.cssText = "align-self:center;color:#9fb0c8;font-size:.84rem";
    alts.appendChild(label);
    ranked.slice(1, 6).forEach(function(r){
      var b = document.createElement("button");
      b.type = "button";
      b.className = "alt";
      b.textContent = r.e.title;
      b.onclick = function(){ setVoiceStatus("Je lance : " + r.e.title); play(r.e); };
      alts.appendChild(b);
    });
  }
}
var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
var recog = null;
function resetVoiceButton(){
  var btn = $("btn-voice");
  btn.classList.remove("listening");
  btn.setAttribute("aria-label", "Recherche vocale");
}
$("btn-voice").onclick = function(){
  var btn = $("btn-voice");
  if (!SR){
    setVoiceStatus("La reconnaissance vocale n'est pas disponible sur ce navigateur. Utilise la recherche, ou Chrome sur Android.");
    return;
  }
  try { if (recog) recog.abort(); } catch(e){}
  recog = new SR();
  recog.lang = "fr-FR";
  recog.interimResults = false;
  recog.maxAlternatives = 3;
  $("alts").innerHTML = "";
  btn.classList.add("listening");
  btn.setAttribute("aria-label", "Arrêter l'écoute");
  setVoiceStatus("🎤 J'écoute… dis-moi le sujet");
  recog.onresult = function(ev){
    var best = "";
    for (var i = 0; i < ev.results[0].length; i++){
      var t = ev.results[0][i].transcript;
      if (t && t.length > best.length) best = t;
    }
    resetVoiceButton();
    if (best) handleVoice(best);
  };
  recog.onerror = function(){
    resetVoiceButton();
    setVoiceStatus("Micro non autorisé ou rien entendu. Autorise le micro, puis réessaie.");
  };
  recog.onend = resetVoiceButton;
  try { recog.start(); } catch(e){ resetVoiceButton(); }
};

/* ---------- Chromecast (Google Cast SDK) ---------- */
var castSdkState = "off"; // off | loading | ready | unsupported | error
var castContext = null;
var castConnected = false;
var castState = "NO_DEVICES_AVAILABLE";
var castLoadTimer = null;

function updateCastUi(){
  var btn = $("btn-cast");
  btn.classList.toggle("connected", !!castConnected);
  btn.classList.toggle("available", !castConnected && castSdkState === "ready" && castState !== "NO_DEVICES_AVAILABLE");
  btn.setAttribute("aria-label", castConnected ? "Connecté au Chromecast — gérer la diffusion" : "Diffuser sur Chromecast");
  $("cast-player-label").textContent = castConnected ? "Sur la TV (connecté)" : "Diffuser sur Chromecast";
}

function openCastSheet(opts){
  var old = document.getElementById("cast-host");
  if (old) old.remove();
  var host = document.createElement("div");
  host.id = "cast-host";
  host.className = "sheet-backdrop";
  host.setAttribute("role", "dialog");
  host.setAttribute("aria-modal", "true");
  host.setAttribute("aria-label", opts.title || "Chromecast");
  var sheet = document.createElement("div");
  sheet.className = "sheet";
  var h = document.createElement("h2");
  h.textContent = opts.title || "Chromecast";
  var p = document.createElement("p");
  p.textContent = opts.msg || "";
  var acts = document.createElement("div");
  acts.className = "sheet-actions";
  (opts.actions || []).forEach(function(a){
    var el;
    if (a.href){
      el = document.createElement("a");
      el.href = a.href;
      el.target = "_blank";
      el.rel = "noopener";
    } else {
      el = document.createElement("button");
      el.type = "button";
    }
    el.className = a.kind || "secondary";
    el.textContent = a.label;
    if (a.then){
      var base = a.then;
      el.addEventListener("click", function(e){
        if (!a.href) e.preventDefault();
        closeCastSheet();
        base();
      });
    } else {
      el.addEventListener("click", closeCastSheet);
    }
    acts.appendChild(el);
  });
  sheet.appendChild(h);
  sheet.appendChild(p);
  sheet.appendChild(acts);
  host.appendChild(sheet);
  host.addEventListener("click", function(ev){ if (ev.target === host) closeCastSheet(); });
  document.body.appendChild(host);
  var first = acts.querySelector("button,a");
  if (first) first.focus();
}
function closeCastSheet(){
  var old = document.getElementById("cast-host");
  if (old) old.remove();
}
document.addEventListener("keydown", function(ev){
  if (ev.key === "Escape") closeCastSheet();
});

function fallbackActions(extraLabel, extraFn){
  var acts = [];
  if (extraLabel && extraFn){
    acts.push({label: extraLabel, kind: "primary", then: extraFn});
  }
  if (currentEp){
    acts.push({label: "Ouvrir dans YouTube (bouton Cast intégré)", kind: currentEp && !extraFn ? "primary" : "secondary", href: watchUrl(currentEp)});
  }
  acts.push({label: "Fermer", kind: "secondary"});
  return acts;
}

function openNoConfigSheet(){
  var acts = [];
  if (currentEp){
    acts.push({label: "Ouvrir dans YouTube (bouton Cast intégré)", kind: "primary", href: watchUrl(currentEp)});
  } else {
    acts.push({label: "Choisir un épisode", kind: "primary"});
  }
  acts.push({label: "Fermer", kind: "secondary"});
  openCastSheet({
    title: "Diffuser sur la TV",
    msg: currentEp
      ? "La diffusion Chromecast n'est pas encore activée sur ce site. En attendant, ouvrez l'épisode dans YouTube : le bouton Cast de YouTube fonctionne sur tous les appareils."
      : "La diffusion Chromecast n'est pas encore activée sur ce site. Choisissez un épisode, puis « Ouvrir dans YouTube » pour utiliser le bouton Cast de YouTube.",
    actions: acts
  });
}

function openUnsupportedSheet(){
  openCastSheet({
    title: "Chromecast indisponible sur ce navigateur",
    msg: "Pour envoyer une vidéo vers une TV depuis ce site, utilisez Chrome sur ordinateur ou Android. Sinon, ouvrez l'épisode dans l'application YouTube : son bouton Cast fonctionne aussi.",
    actions: fallbackActions(null, null)
  });
}

function openConnectedSheet(){
  var acts = [];
  if (currentEp){
    acts.push({label: "Envoyer « " + currentEp.title + " » sur la TV", kind: "primary", then: function(){ play(currentEp); }});
  }
  acts.push({label: "Arrêter la diffusion", kind: "danger", then: stopCast});
  acts.push({label: "Fermer", kind: "secondary"});
  var dev = "votre Chromecast";
  try {
    var session = castContext && castContext.getCurrentSession();
    if (session && session.getCastDevice() && session.getCastDevice().friendlyName) dev = session.getCastDevice().friendlyName;
  } catch(e){}
  openCastSheet({
    title: "Connecté à " + dev,
    msg: currentEp ? "L'épisode choisi peut être envoyé sur la TV." : "Choisissez un épisode : il s'affichera sur votre TV.",
    actions: acts
  });
}

function onCastSessionState(ev){
  var S = cast.framework.SessionState;
  if (ev.sessionState === S.SESSION_STARTED){
    castConnected = true;
    var session = castContext.getCurrentSession();
    if (session && session.addMessageListener) session.addMessageListener(CAST_NS, function(){});
    updateCastUi();
    closeCastSheet();
    if (currentEp){
      if (!playerOpen){
        playerOpen = true;
        $("player-wrap").classList.add("open");
        $("now-title").textContent = currentEp.title;
        $("yt-link").href = watchUrl(currentEp);
        $("yt-link").hidden = false;
      }
      stopLocalFrame();
      $("frame").hidden = true;
      $("player-kicker").textContent = "Sur la TV";
      showCastScreen(currentEp);
      sendToCast(currentEp);
    } else {
      openConnectedSheet();
    }
  } else if (ev.sessionState === S.SESSION_RESUMED){
    castConnected = true;
    updateCastUi();
    if (currentEp && playerOpen) showCastScreen(currentEp);
  } else if (ev.sessionState === S.SESSION_ENDED){
    var wasOpen = playerOpen;
    castConnected = false;
    updateCastUi();
    closeCastSheet();
    $("cast-screen").hidden = true;
    if (wasOpen && currentEp){
      playLocal(currentEp);
    } else {
      $("frame").hidden = false;
    }
  } else if (ev.sessionState === S.SESSION_START_FAILED){
    castConnected = false;
    updateCastUi();
    openCastSheet({
      title: "Connexion impossible",
      msg: "La connexion à la TV a échoué. Rapprochez-vous du Wi-Fi, vérifiez que la TV est allumée, puis réessayez.",
      actions: fallbackActions("Réessayer", requestCast)
    });
  }
}

function showCastScreen(ep){
  $("cast-screen").hidden = false;
  $("cast-now").textContent = ep ? "Lecture sur votre TV : " + ep.title : "Choisissez un épisode sur votre téléphone.";
}

function sendToCast(ep){
  if (!castContext) return;
  var session = castContext.getCurrentSession();
  if (!session) return;
  try {
    var p = session.sendMessage(CAST_NS, {type: "load", videoId: ep.id, title: ep.title, dur: ep.dur});
    if (p && p.catch){
      p.catch(function(){
        openCastSheet({
          title: "Envoi impossible",
          msg: "La TV n'a pas reçu l'épisode. Réessayez ou ouvrez la vidéo dans YouTube.",
          actions: fallbackActions("Réessayer l'envoi", function(){ sendToCast(ep); })
        });
      });
    }
  } catch(e){
    openCastSheet({
      title: "Envoi impossible",
      msg: "La TV n'a pas reçu l'épisode. Réessayez ou ouvrez la vidéo dans YouTube.",
      actions: fallbackActions("Réessayer l'envoi", function(){ sendToCast(ep); })
    });
  }
}

function stopCast(){
  if (!castContext) return;
  try {
    if (castContext.endCurrentSession) castContext.endCurrentSession(true);
    else {
      var s = castContext.getCurrentSession();
      if (s) s.endSession(true);
    }
  } catch(e){}
}

function requestCast(){
  if (!CAST_APP_ID){ openNoConfigSheet(); return; }
  if (castConnected){ openConnectedSheet(); return; }
  if (castSdkState === "loading"){
    openCastSheet({
      title: "Patientez un instant",
      msg: "Le service Chromecast est en cours de chargement. Réessayez dans une seconde.",
      actions: [{label: "Fermer", kind: "secondary"}]
    });
    return;
  }
  if (castSdkState !== "ready"){ openUnsupportedSheet(); return; }
  openCastSheet({
    title: "Recherche d'appareils",
    msg: "Choisissez votre Chromecast dans la fenêtre qui s'ouvre.",
    actions: [{label: "Annuler", kind: "secondary"}]
  });
  castContext.requestSession().then(function(){
    // L'événement SESSION_STARTED termine la connexion.
  }).catch(function(err){
    var code = err && err.code ? String(err.code) : "";
    if (code === "cancel"){ closeCastSheet(); return; }
    openCastSheet({
      title: "Chromecast introuvable",
      msg: "Aucun appareil trouvé. Vérifiez que la TV est allumée et connectée au même Wi-Fi que cet appareil, puis réessayez.",
      actions: fallbackActions("Réessayer", requestCast)
    });
  });
}

function initCast(){
  if (!CAST_APP_ID){ castSdkState = "off"; updateCastUi(); return; }
  castSdkState = "loading";
  window.__onGCastApiAvailable = function(available){
    clearTimeout(castLoadTimer);
    if (!available){
      castSdkState = "unsupported";
      updateCastUi();
      return;
    }
    try {
      castContext = cast.framework.CastContext.getInstance();
      castContext.setOptions({
        receiverApplicationId: CAST_APP_ID,
        autoJoinPolicy: chrome.cast.AutoJoinPolicy.ORIGIN_SCOPED
      });
      castContext.addEventListener(cast.framework.CastContextEventType.SESSION_STATE_CHANGED, onCastSessionState);
      castContext.addEventListener(cast.framework.CastContextEventType.CAST_STATE_CHANGED, function(ev){
        castState = ev.castState;
        updateCastUi();
      });
      castSdkState = "ready";
    } catch(e){
      castSdkState = "error";
    }
    updateCastUi();
  };
  var s = document.createElement("script");
  s.src = "https://www.gstatic.com/cv/js/sender/v1/cast_sender.js?loadCastFramework=1";
  s.async = true;
  s.onerror = function(){ clearTimeout(castLoadTimer); castSdkState = "unsupported"; updateCastUi(); };
  document.head.appendChild(s);
  castLoadTimer = setTimeout(function(){
    if (castSdkState === "loading"){ castSdkState = "unsupported"; updateCastUi(); }
  }, 8000);
}
$("btn-cast").onclick = requestCast;
$("btn-cast-player").onclick = requestCast;
$("btn-cast-stop2").onclick = stopCast;

/* ---------- Démarrage ---------- */
renderThemes();
applyFilters();
initCast();
</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", default=CATALOG_PATH)
    parser.add_argument("--out", default=OUT_PATH)
    parser.add_argument("--cast-app-id", default=CAST_APP_ID)
    args = parser.parse_args()

    with open(args.catalog, encoding="utf-8") as f:
        eps = json.load(f)
    catalog = json.dumps(eps, ensure_ascii=False)
    cast_id = (args.cast_app_id or "").strip()

    html = HTML.replace("__CATALOG__", catalog).replace("__CAST_APP_ID__", json.dumps(cast_id))
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    print("index.html bytes:", len(html.encode("utf-8")), "| episodes:", len(eps), "| cast app id:", cast_id or "(non configuré)")


if __name__ == "__main__":
    main()
