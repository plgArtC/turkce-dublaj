// Sayfanın içinde çalışır: YouTube oynatıcısının kendi altyazısını yakalar (en hızlı ve en sağlam yol).
(function () {
  if (window.__tdMain) return; window.__tdMain = 1;
  const post = o => window.postMessage(Object.assign({ __td: 1 }, o), "*");
  const isTD = u => typeof u === "string" && u.indexOf("/api/timedtext") !== -1;
  const vidOf = u => { const m = /[?&]v=([\w-]{11})/.exec(u); return m ? m[1] : null; };
  let lastBody = {};   // vid -> {url, body}
  let spokenBy = {};   // vid -> konuşulan dil

  // YouTube artık doğrudan istenen altyazıya çoğu zaman BOŞ cevap veriyor (imzasız istek). Boşsa kabul etme;
  // oynatıcının kendi (imzalı) isteğini tetikleyip onu yakala.
  // gerçek altyazı mı? (YouTube çok istek görünce "Sorry..." HTML sayfası döndürüyor -> o altyazı değil)
  const real = b => !!b && b.indexOf("<html") === -1 && (b.indexOf('"segs"') !== -1 || /<(text|p) [^>]*t(=|start=)/.test(b));
  let forced = {};     // vid -> altyazıyı biz açtık (yakalayınca kapatırız)
  function hideCC(on) {
    let st = document.getElementById("__td_cc");
    if (on && !st) {
      st = document.createElement("style"); st.id = "__td_cc";
      st.textContent = ".ytp-caption-window-container,.caption-window{display:none!important}";
      (document.head || document.documentElement).appendChild(st);
    } else if (!on && st) st.remove();
  }
  function got(url, body) {
    if (!real(body) || url.indexOf("tlang=") !== -1) return;
    const vid = vidOf(url);
    if (vid) lastBody[vid] = { url, body };
    post({ vid, url, body, spoken: spokenBy[vid] || "" });
    if (vid && forced[vid]) {          // gerçek altyazı elde: açtığımız YouTube altyazısını geri kapat
      delete forced[vid];
      setTimeout(() => { try { const p = pickPlayer(); p && p.setOption("captions", "track", {}); } catch (e) {} hideCC(false); }, 400);
    }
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
  function trigger(p, t) {   // altyazıyı kısa süre (görünmeden) açıp oynatıcının indirmesini sağla
    try {
      const v = p.getVideoData && p.getVideoData().video_id;
      if (v) forced[v] = 1;
      hideCC(true);
      setTimeout(() => hideCC(false), 8000);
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

  // --- B planı: "Transkripti göster" paneli. Altyazı adresi engellense bile çalışır (sayfanın kendi isteği).
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  function toMs(ts) { return ts.split(":").reduce((a, x) => a * 60 + (+x || 0), 0) * 1000; }
  const SEG = "transcript-segment-view-model, ytd-transcript-segment-renderer";
  function scrape(old) {
    const out = [];
    document.querySelectorAll(SEG).forEach(el => {
      if (old && old.has(el)) return;               // önceki videodan kalan satırları alma
      const tsEl = el.querySelector(".ytwTranscriptSegmentViewModelTimestamp, .segment-timestamp");
      const txEl = el.querySelector(".ytAttributedStringHost, .segment-text, yt-formatted-string.segment-text");
      const ts = tsEl ? tsEl.textContent.trim() : "", tx = txEl ? txEl.textContent.replace(/\s+/g, " ").trim() : "";
      if (/^\d+(:\d+)+$/.test(ts) && tx) out.push([toMs(ts), tx]);
    });
    return out;
  }
  async function transcript(vid, t) {
    try {
      const old = new Set(document.querySelectorAll(SEG));
      let segs = [];
      let opened = false;
      {
        let b = document.querySelector("ytd-video-description-transcript-section-renderer button");
        if (!b) {
          const ex = document.querySelector("#description-inline-expander #expand, tp-yt-paper-button#expand");
          if (ex) { ex.click(); await sleep(400); }
          b = document.querySelector("ytd-video-description-transcript-section-renderer button") ||
              [...document.querySelectorAll("button")].find(x => /transkript|transcript/i.test(x.getAttribute("aria-label") || x.textContent || ""));
        }
        if (!b) return false;
        b.click(); opened = true;
        for (let k = 0; k < 30 && !(segs = scrape(old)).length; k++) await sleep(250);
        await sleep(300); segs = scrape(old);
        if (!segs.length) segs = scrape();          // YouTube satırları yeniden kullandıysa: hepsini al (süre kontrolü aşağıda)
      }
      if (opened) {        // paneli geri kapat
        const pnl = document.querySelector('ytd-engagement-panel-section-list-renderer[target-id*="transcript"]');
        const x = pnl && pnl.querySelector("#visibility-button button, button[aria-label]");
        if (x) x.click();
      }
      if (segs.length < 2) return false;
      // doğru videonun mu? (süresinin en az yarısını kapsamalı; yoksa başka videonun/reklamın dökümüdür)
      try {
        const d = pickPlayer().getDuration();
        if (d > 90 && segs[segs.length - 1][0] / 1000 < d * 0.5) return false;
      } catch (e) {}
      const ev = segs.map(([ms, tx], i) => ({ tStartMs: ms, dDurationMs: Math.max(500, ((segs[i + 1] || [ms + 4000])[0]) - ms), segs: [{ utf8: tx }] }));
      const lang = (t && t.languageCode) || "en", kind = t && t.kind === "asr" ? "&kind=asr" : "";
      got("https://www.youtube.com/api/timedtext?v=" + vid + "&lang=" + lang + kind + "&src=transkript", JSON.stringify({ events: ev }));
      return true;
    } catch (e) { return false; }
  }

  let done = {}, busy = false, tries = {}, blockedUntil = 0;
  const info = (vid, st) => post({ vid, info: st });
  window.addEventListener("message", e => { if (e.source === window && e.data && e.data.__tdreq) { done = {}; } });

  setInterval(() => {
    if (busy) return;
    const ve = document.querySelector("video");
    if (document.hidden && (!ve || ve.paused)) return;      // arkadaki durmuş sekme hiçbir şey indirmez
    const p = pickPlayer();
    if (!p || !p.getVideoData) return;
    const vid = p.getVideoData().video_id;
    if (!vid || done[vid]) return;
    const tr = tries[vid] || (tries[vid] = { n: 0, at: 0 });
    if (Date.now() - tr.at < (tr.n >= 3 ? 60000 : 6000)) return;   // ilk 3 deneme 6 sn arayla, sonra dakikada bir

    const pr = p.getPlayerResponse && p.getPlayerResponse();
    if (!pr || (pr.videoDetails && pr.videoDetails.videoId !== vid)) return;
    done[vid] = 1;
    const ts = (((pr.captions || {}).playerCaptionsTracklistRenderer || {}).captionTracks) || [];
    spokenBy[vid] = spokenOf(ts);
    if (lastBody[vid]) { done[vid] = 1; post({ vid, url: lastBody[vid].url, body: lastBody[vid].body, spoken: spokenBy[vid] }); return; }
    if (!ts.length) { post({ vid, none: 1 }); return; }
    const t = choose(ts);
    busy = true; tr.n++; tr.at = Date.now();
    info(vid, "bak");
    // 1) altyazı adresi (engel biliniyorsa atla)  2) transkript paneli  3) oynatıcının altyazısını aç
    const direct = Date.now() < blockedUntil ? Promise.resolve("") :
      of(t.baseUrl + "&fmt=json3", { credentials: "include" }).then(r => r.text()).catch(() => "");
    direct.then(async b => {
        if (real(b)) { got(t.baseUrl + "&fmt=json3&v=" + vid, b); info(vid, "var"); return; }
        if (b && b.indexOf("<html") !== -1) { blockedUntil = Date.now() + 10 * 60000; post({ vid, blocked: 1 }); }
        if (await transcript(vid, t)) { info(vid, "transkript"); return; }
        if (Date.now() < blockedUntil) info(vid, "engel");
        trigger(p, t);
      })
      .finally(() => { busy = false; });
  }, 250);
})();
