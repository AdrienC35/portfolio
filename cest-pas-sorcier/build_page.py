import json
eps = json.load(open("/home/hatch/workspace/cest-pas-sorcier/catalog.json"))
catalog = json.dumps(eps, ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>C'est pas sorcier — toutes les émissions</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#0e1420;color:#eef2f8}
  header{position:sticky;top:0;z-index:20;background:rgba(14,20,32,.96);backdrop-filter:blur(6px);padding:14px 16px 10px;border-bottom:1px solid #22304a}
  h1{margin:0;font-size:clamp(1.4rem,4vw,2.2rem);letter-spacing:.02em}
  h1 .accent{color:#ffc53d}
  .sub{color:#9db2cc;margin:2px 0 12px;font-size:.95rem}
  .bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
  #search{flex:1 1 220px;min-width:180px;padding:14px 16px;font-size:1.05rem;border-radius:14px;border:1.5px solid #2b3d5c;background:#162136;color:#eef2f8}
  #search:focus{outline:2px solid #ffc53d;border-color:#ffc53d}
  .btn{padding:14px 18px;font-size:1.05rem;font-weight:700;border-radius:14px;border:1.5px solid #2b3d5c;background:#1b2a44;color:#eef2f8;cursor:pointer}
  .btn:hover{background:#24365a}
  .btn:focus{outline:2px solid #ffc53d}
  #btn-voice{background:#ffc53d;color:#1a1405;border-color:#e0a800}
  #btn-voice.listening{background:#ff5a5a;color:#fff;border-color:#d63c3c;animation:pulse 1.1s infinite}
  @keyframes pulse{50%{opacity:.65}}
  #voice-status{margin:10px 2px 0;color:#cfe0f5;font-size:1rem;min-height:1.2em}
  #alts{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
  .alt{padding:8px 12px;border-radius:999px;border:1px solid #35507c;background:#16263f;color:#dbe7f7;cursor:pointer;font-size:.92rem}
  .alt:hover{background:#1e3357}
  nav{display:flex;gap:8px;flex-wrap:wrap;padding:12px 16px 4px}
  .chip{padding:9px 14px;border-radius:999px;border:1.5px solid #2b3d5c;background:#141f33;color:#cfe0f5;cursor:pointer;font-size:.98rem;font-weight:600}
  .chip.active{background:#ffc53d;color:#1a1405;border-color:#e0a800}
  .chip .n{opacity:.65;font-weight:500}
  main{padding:14px 16px 40px}
  #player-wrap{display:none;margin:0 auto 18px;max-width:1100px}
  #player-wrap.open{display:block}
  .player-head{display:flex;gap:10px;align-items:center;margin-bottom:10px}
  #now-title{flex:1;font-size:clamp(1.05rem,2.6vw,1.5rem);font-weight:800}
  .frame{position:relative;width:100%;aspect-ratio:16/9;background:#000;border-radius:16px;overflow:hidden}
  .frame iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
  #grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}
  .card{background:#141f33;border:1px solid #22304a;border-radius:16px;overflow:hidden;cursor:pointer;text-align:left;padding:0;color:inherit;font:inherit}
  .card:hover{border-color:#ffc53d}
  .card:focus{outline:2px solid #ffc53d}
  .thumb{position:relative;aspect-ratio:16/9;background:#0a0f18}
  .thumb img{width:100%;height:100%;object-fit:cover;display:block}
  .dur{position:absolute;right:8px;bottom:8px;background:rgba(0,0,0,.78);color:#fff;padding:2px 8px;border-radius:8px;font-size:.85rem;font-weight:700}
  .meta{padding:12px 14px 14px}
  .meta .t{font-weight:700;line-height:1.3}
  .meta .th{color:#ffc53d;font-size:.85rem;font-weight:700;margin-top:6px;text-transform:uppercase;letter-spacing:.04em}
  footer{padding:0 16px 34px;color:#7e93b3;font-size:.92rem;line-height:1.5}
  #empty{display:none;color:#9db2cc;font-size:1.05rem;padding:24px 4px}
</style>
</head>
<body>
<header>
  <h1>C'est pas <span class="accent">sorcier</span></h1>
  <p class="sub" id="count"></p>
  <div class="bar">
    <button class="btn" id="btn-voice" type="button">🎤 Dis-moi ce que tu veux regarder</button>
    <input id="search" type="search" placeholder="Chercher : volcan, ver de terre, dinosaures…" autocomplete="off">
    <button class="btn" id="btn-random" type="button">🎲 Au hasard</button>
    <button class="btn" id="btn-full" type="button">⛶ Plein écran</button>
  </div>
  <p id="voice-status"></p>
  <div id="alts"></div>
</header>
<nav id="themes"></nav>
<main>
  <section id="player-wrap">
    <div class="player-head">
      <div id="now-title"></div>
      <button class="btn" id="btn-player-full" type="button">⛶</button>
      <button class="btn" id="btn-close" type="button">✕ Fermer</button>
    </div>
    <div class="frame" id="frame"></div>
  </section>
  <div id="empty">Aucune émission trouvée. Essaie un autre mot, ou parle-moi avec le bouton micro.</div>
  <div id="grid"></div>
</main>
<footer>
  Émissions lues depuis la chaîne YouTube officielle « C'est pas sorcier » (lecture intégrée, rien n'est hébergé ici).
  Pour l'écran du salon : lance la page sur ton téléphone, partage/caste l'écran vers la télé, puis bouton plein écran.
  Astuce voix : « je veux regarder l'émission sur les vers de terre ».
</footer>
<script>
var EPISODES = __CATALOG__;
var activeTheme = "Tous";
var query = "";

function norm(s){
  return (s||"").toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"")
    .replace(/['’]/g," ").replace(/[^a-z0-9 ]/g," ").replace(/\\s+/g," ").trim();
}
EPISODES.forEach(function(e){ e._n = norm(e.title); });
var themes = ["Tous"];
EPISODES.forEach(function(e){ if (themes.indexOf(e.theme) === -1) themes.push(e.theme); });
themes.sort(function(a,b){ return a==="Tous" ? -1 : b==="Tous" ? 1 : a.localeCompare(b,"fr"); });

function fmtDur(sec){ var m = Math.round(sec/60); return m + " min"; }
function $(id){ return document.getElementById(id); }

$("count").textContent = EPISODES.length + " émissions, classées par thème. Parle ou cherche, je lance.";

function renderThemes(){
  var nav = $("themes"); nav.innerHTML = "";
  themes.forEach(function(t){
    var n = t === "Tous" ? EPISODES.length : EPISODES.filter(function(e){return e.theme===t;}).length;
    var b = document.createElement("button");
    b.className = "chip" + (t === activeTheme ? " active" : "");
    b.innerHTML = "";
    b.appendChild(document.createTextNode(t + " "));
    var s = document.createElement("span"); s.className = "n"; s.textContent = n; b.appendChild(s);
    b.onclick = function(){ activeTheme = t; renderThemes(); renderGrid(); };
    nav.appendChild(b);
  });
}

function filtered(){
  var q = norm(query);
  var toks = q ? q.split(" ").filter(function(w){ return w.length > 2; }) : [];
  return EPISODES.filter(function(e){
    if (activeTheme !== "Tous" && e.theme !== activeTheme) return false;
    if (!toks.length) return true;
    return toks.every(function(w){ return e._n.indexOf(w) !== -1; });
  });
}

function renderGrid(){
  var list = filtered();
  var grid = $("grid"); grid.innerHTML = "";
  $("empty").style.display = list.length ? "none" : "block";
  list.forEach(function(e){
    var card = document.createElement("button");
    card.className = "card"; card.type = "button";
    var thumb = document.createElement("div"); thumb.className = "thumb";
    var img = document.createElement("img");
    img.loading = "lazy"; img.alt = "";
    img.src = "https://i.ytimg.com/vi/" + e.id + "/hqdefault.jpg";
    var dur = document.createElement("span"); dur.className = "dur"; dur.textContent = fmtDur(e.dur);
    thumb.appendChild(img); thumb.appendChild(dur);
    var meta = document.createElement("div"); meta.className = "meta";
    var t = document.createElement("div"); t.className = "t"; t.textContent = e.title;
    var th = document.createElement("div"); th.className = "th"; th.textContent = e.theme;
    meta.appendChild(t); meta.appendChild(th);
    card.appendChild(thumb); card.appendChild(meta);
    card.onclick = function(){ play(e); };
    grid.appendChild(card);
  });
}

function play(e){
  $("player-wrap").classList.add("open");
  $("now-title").textContent = e.title;
  $("frame").innerHTML = "";
  var f = document.createElement("iframe");
  f.src = "https://www.youtube-nocookie.com/embed/" + e.id + "?autoplay=1&rel=0";
  f.allow = "accelerometer; autoplay; encrypted-media; picture-in-picture; fullscreen";
  f.allowFullscreen = true;
  $("frame").appendChild(f);
  $("player-wrap").scrollIntoView({behavior:"smooth", block:"start"});
}
$("btn-close").onclick = function(){
  $("frame").innerHTML = "";
  $("player-wrap").classList.remove("open");
};
$("btn-random").onclick = function(){
  var list = filtered();
  if (list.length) play(list[Math.floor(Math.random()*list.length)]);
};
function goFull(el){
  var target = el || document.documentElement;
  if (target.requestFullscreen) target.requestFullscreen();
}
$("btn-full").onclick = function(){ goFull(document.documentElement); };
$("btn-player-full").onclick = function(){ goFull($("frame")); };
$("search").addEventListener("input", function(ev){ query = ev.target.value; renderGrid(); });

/* ---------- Voix ---------- */
var FILLER = ["je","veux","voudrais","aimerais","regarder","voir","mets","met","lance","lancer","joue","jouer",
  "emission","episode","video","sur","le","la","les","des","du","de","un","une","au","aux","a","en","dans",
  "avec","pour","qui","parle","parlant","concernant","stp","sil","te","plait","moi","nous","on","ce","cette",
  "celui","celle","cest","pas","sorcier","cherche","trouve","montre","donne","envie","ai","as","est","sont","faire","fais"];
function voiceTokens(text){
  return norm(text).split(" ").filter(function(w){
    return w.length > 2 && FILLER.indexOf(w) === -1;
  });
}
function scoreEpisode(e, toks){
  var score = 0;
  toks.forEach(function(w){
    if (e._n.indexOf(w) !== -1) score += w.length;
    else if (w.endsWith("s") && e._n.indexOf(w.slice(0,-1)) !== -1) score += w.length - 1;
    else if (e._n.indexOf(w + "s") !== -1) score += w.length;
  });
  return score;
}
function handleVoice(text){
  var toks = voiceTokens(text);
  var status = $("voice-status");
  var alts = $("alts"); alts.innerHTML = "";
  if (!toks.length){
    status.textContent = "J'ai entendu « " + text + " », mais je n'ai pas compris quoi lancer. Réessaie avec un sujet : volcan, dinosaures, ver de terre…";
    return;
  }
  var ranked = EPISODES.map(function(e){ return {e:e, s:scoreEpisode(e,toks)}; })
    .filter(function(r){ return r.s > 0; })
    .sort(function(a,b){ return b.s - a.s; });
  if (!ranked.length){
    status.textContent = "Rien trouvé pour « " + toks.join(" ") + " ». Je te montre la recherche :";
    query = toks.join(" "); $("search").value = query; activeTheme = "Tous";
    renderThemes(); renderGrid();
    return;
  }
  var best = ranked[0].e;
  status.textContent = "Je lance : " + best.title;
  play(best);
  ranked.slice(1,6).forEach(function(r){
    var b = document.createElement("button");
    b.className = "alt"; b.type = "button"; b.textContent = r.e.title;
    b.onclick = function(){ status.textContent = "Je lance : " + r.e.title; play(r.e); };
    alts.appendChild(b);
  });
  if (ranked.length > 1){
    var label = document.createElement("span");
    label.textContent = "Autres idées :";
    label.style.cssText = "align-self:center;color:#9db2cc";
    alts.insertBefore(label, alts.firstChild);
  }
}
var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
var recog = null;
$("btn-voice").onclick = function(){
  var btn = $("btn-voice"), status = $("voice-status");
  if (!SR){
    status.textContent = "La reconnaissance vocale n'est pas disponible sur ce navigateur. Utilise la recherche, ou Chrome sur Android.";
    return;
  }
  try { if (recog) recog.abort(); } catch(e){}
  recog = new SR();
  recog.lang = "fr-FR";
  recog.interimResults = false;
  recog.maxAlternatives = 3;
  btn.classList.add("listening");
  btn.textContent = "🎤 J'écoute… dis-moi le sujet";
  status.textContent = "";
  recog.onresult = function(ev){
    var best = "";
    for (var i = 0; i < ev.results[0].length; i++){
      var t = ev.results[0][i].transcript;
      if (t && t.length > best.length) best = t;
    }
    stopVoice();
    if (best) handleVoice(best);
  };
  recog.onerror = function(){
    stopVoice();
    status.textContent = "Micro non autorisé ou rien entendu. Autorise le micro, puis réessaie.";
  };
  recog.onend = stopVoice;
  function stopVoice(){
    btn.classList.remove("listening");
    btn.textContent = "🎤 Dis-moi ce que tu veux regarder";
  }
  try { recog.start(); } catch(e){ stopVoice(); }
};

renderThemes();
renderGrid();
</script>
</body>
</html>
"""

html = html.replace("__CATALOG__", catalog)
open("/home/hatch/workspace/cest-pas-sorcier/index.html", "w", encoding="utf-8").write(html)
print("index.html bytes:", len(html), "| episodes:", len(eps))
