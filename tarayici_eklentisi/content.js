// Köprü: sayfa <-> program. Sadece bu bilgisayardaki programa (127.0.0.1) bilgi gider.
(function () {
  // eklenti yeniden yüklenince eski betik ölür; canlı bir kopya varsa ikinciyi çalıştırma
  if (window.__tdAlive && window.__tdAlive()) return;
  window.__tdAlive = () => { try { return !!(chrome.runtime && chrome.runtime.id); } catch (e) { return false; } };
  function vidFromUrl() {
    const u = new URL(location.href);
    if (u.pathname === "/watch") return u.searchParams.get("v");
    const m = u.pathname.match(/^\/(shorts|live|embed)\/([\w-]{11})/);
    return m ? m[2] : null;
  }
  function sendMsg(m) { try { chrome.runtime.sendMessage(m); } catch (e) {} }
  let last = 0, booted = false;
  function send(force) {
    const vid = vidFromUrl();
    // Shorts: sayfada önceden yüklenmiş birçok video olur -> etkin (oynayan) olanı seç
    const isShorts = location.pathname.startsWith("/shorts/");
    let v = null, player = null;
    if (isShorts) {
      const act = document.querySelector("ytd-reel-video-renderer[is-active]") || document.querySelector("ytd-shorts");
      v = act && act.querySelector("video");
      if (!v) v = [...document.querySelectorAll("video")].find(x => !x.paused) || null;
      player = v && v.closest(".html5-video-player");
    }
    v = v || document.querySelector("video.html5-main-video") || document.querySelector("video");
    if (!vid || !v) return;
    const now = Date.now();
    if (!force && now - last < 240) return;
    last = now;
    player = player || document.querySelector(".html5-video-player");
    const ad = !!(player && (player.classList.contains("ad-showing") || player.classList.contains("ad-interrupting")));
    const paused = v.paused || v.ended || v.readyState < 3;
    const hidden = document.visibilityState !== "visible";
    if (paused && hidden) return;            // arkadaki durmuş sekme: hiç bildirme (oynayan/önündeki sekme öncelikli)
    sendMsg({ kind: "state", vid, t: v.currentTime, paused, hidden, rate: v.playbackRate, ad, title: document.title,
              boot: !booted });   // sayfa (yeniden) açıldı bilgisi
    booted = true;
  }
  setInterval(() => send(false), 250);
  document.addEventListener("visibilitychange", () => send(true));
  ["seeked", "play", "pause", "ratechange", "playing", "waiting"].forEach(ev =>
    document.addEventListener(ev, () => send(true), true));
  // sayfadaki main.js'ten gelen altyazılar -> programa
  window.addEventListener("message", e => {
    if (e.source !== window || !e.data || !e.data.__td) return;
    const d = e.data;
    if (d.info) { sendMsg({ kind: "subinfo", vid: d.vid || null, st: d.info }); return; }
    sendMsg({ kind: "subs", vid: d.vid || null, url: d.url || "", body: d.body || "", none: !!d.none, blocked: !!d.blocked, spoken: d.spoken || "" });
  });
  // program "altyazıyı tekrar yolla" derse
  chrome.runtime.onMessage.addListener(m => { if (m && m.needSubs) window.postMessage({ __tdreq: 1 }, "*"); });
})();
