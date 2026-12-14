// Sayfanın içinde çalışır: YouTube oynatıcısının kendi altyazısını yakalar (en hızlı ve en sağlam yol).
(function () {
  if (window.__tdMain) return; window.__tdMain = 1;
  const post = o => window.postMessage(Object.assign({ __td: 1 }, o), "*");
  const isTD = u => typeof u === "string" && u.indexOf("/api/timedtext") !== -1;
  const vidOf = u => { const m = /[?&]v=([\w-]{11})/.exec(u); return m ? m[1] : null; };
  let lastBody = {};   // vid -> {url, body}
  let spokenBy = {};   // vid -> konuşulan dil

  function got(url, body) {
    if (!body || body.length < 30 || url.indexOf("tlang=") !== -1) return;
    const vid = vidOf(url);
    if (vid) lastBody[vid] = { url, body };
    post({ vid, url, body, spoken: spokenBy[vid] || "" });
  }

  // oynatıcının altyazı isteklerini dinle
  const of = window.fetch;
  window.fetch = function (i, o) {
    const p = of.apply(this, arguments);
    try {
      const u = typeof i === "string" ? i : (i && i.url) || "";
      if (isTD(u)) p.then(r => r.clone().text()).then(b => got(u, b)).catch(() => {});
    } catch (e) {}
    return p;
  };
  const oo = XMLHttpRequest.prototype.open, os = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function (m, u) { this.__u = String(u); return oo.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function () {
    if (isTD(this.__u)) this.addEventListener("load", () => { try { got(this.__u, this.responseText); } catch (e) {} });
    return os.apply(this, arguments);
  };

  const c = l => (l || "").split("-")[0].toLowerCase();
  function spokenOf(ts) {           // videonun konuşulan dili = otomatik (asr) altyazının dili
    const a = ts.find(t => t.kind === "asr");
    return a ? c(a.languageCode) : "";
  }
  function choose(ts) {
    const spoken = spokenOf(ts);
    const man = ts.filter(t => t.kind !== "asr"), asr = ts.filter(t => t.kind === "asr");
    // Türkçe altyazı yalnızca video gerçekten Türkçeyse; yoksa konuşulan dilin / İngilizce / İbranice altyazısı
    const order = spoken === "tr" ? ["tr"] : [spoken, "en", "he", "iw"].filter(Boolean);
    for (const l of order) { const f = man.find(t => c(t.languageCode) === l); if (f) return f; }
    const nonTr = man.filter(t => c(t.languageCode) !== "tr" || spoken === "tr");
    return asr[0] || nonTr[0] || man[0];
  }
  function trigger(p, t) {   // altyazıyı kısa süre açıp oynatıcının indirmesini sağla
    try {
      p.loadModule && p.loadModule("captions");
      p.setOption("captions", "track", { languageCode: t.languageCode, kind: t.kind || "" });
    } catch (e) {}
  }

  function urlVid() {
    const u = new URL(location.href);
    if (u.pathname === "/watch") return u.searchParams.get("v");
    const m = u.pathname.match(/^\/(shorts|live|embed)\/([\w-]{11})/);
    return m ? m[2] : null;
  }
  function pickPlayer() {   // normal video: #movie_player; Shorts: adresteki videoyu oynatan #shorts-player
    const want = urlVid();
    const cands = [document.getElementById("movie_player"),
                   ...document.querySelectorAll("#shorts-player, .html5-video-player")].filter(Boolean);
    for (const p of cands) {
      try { if (p.getVideoData && p.getVideoData().video_id === want) return p; } catch (e) {}
    }
    return location.pathname.startsWith("/shorts/") ? null : document.getElementById("movie_player");
  }

  let done = {}, busy = false;
  window.addEventListener("message", e => { if (e.source === window && e.data && e.data.__tdreq) { done = {}; } });

  setInterval(() => {
    if (busy) return;
    const p = pickPlayer();
    if (!p || !p.getVideoData) return;
    const vid = p.getVideoData().video_id;
    if (!vid || done[vid]) return;
    const pr = p.getPlayerResponse && p.getPlayerResponse();
    if (!pr || (pr.videoDetails && pr.videoDetails.videoId !== vid)) return;
    done[vid] = 1;
    const ts = (((pr.captions || {}).playerCaptionsTracklistRenderer || {}).captionTracks) || [];
    spokenBy[vid] = spokenOf(ts);
    if (lastBody[vid]) { post({ vid, url: lastBody[vid].url, body: lastBody[vid].body, spoken: spokenBy[vid] }); return; }
    if (!ts.length) { post({ vid, none: 1 }); return; }
    const t = choose(ts);
    busy = true;
    of(t.baseUrl + "&fmt=json3", { credentials: "include" })
      .then(r => r.text())
      .then(b => { if (b && b.length > 50) got(t.baseUrl + "&fmt=json3&v=" + vid, b); else trigger(p, t); })
      .catch(() => trigger(p, t))
      .finally(() => { busy = false; });
  }, 500);
})();
