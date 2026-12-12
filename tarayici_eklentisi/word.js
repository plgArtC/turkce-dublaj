// Tarayıcıda bir kelimeye tıkla -> farenin üstünde şeffaf İbranice bilgi. Çift tıkla -> öğreticiye ekle.
// (Sadece Türkçe Dublaj programı açıkken çalışır; bilgi yalnızca bu bilgisayardaki programa gider.)
(function () {
  if (window.__tdWord) return; window.__tdWord = 1;
  let tip = null, hideT = null, last = "";
  function ensure() {
    if (!tip) { tip = document.createElement("div"); tip.id = "td-word-tip"; document.documentElement.appendChild(tip); }
    return tip;
  }
  function wordAt(x, y) {
    let r = document.caretRangeFromPoint ? document.caretRangeFromPoint(x, y) : null;
    if (!r || !r.startContainer || r.startContainer.nodeType !== 3) return "";
    const t = r.startContainer.textContent, i = r.startOffset;
    const isW = c => /[\p{L}\p{M}'’-]/u.test(c);
    let a = i, b = i;
    while (a > 0 && isW(t[a - 1])) a--;
    while (b < t.length && isW(t[b])) b++;
    return t.slice(a, b).replace(/^['’-]+|['’-]+$/g, "");
  }
  function place(x, y) {
    const el = ensure();
    const w = el.offsetWidth || 200, h = el.offsetHeight || 90;
    el.style.left = Math.max(6, Math.min(window.innerWidth - w - 6, x - w / 2)) + "px";
    el.style.top = Math.max(6, y - h - 18) + "px";
  }
  function esc(s) { return (s || "").replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c])); }
  function show(html, x, y, ms) {
    const el = ensure(); el.innerHTML = html; place(x, y);
    requestAnimationFrame(() => { place(x, y); el.classList.add("on"); });
    clearTimeout(hideT); hideT = setTimeout(hide, ms || 6000);
  }
  function hide() { if (tip) tip.classList.remove("on"); }
  function skip(t) {
    return !t || t.closest("input,textarea,select,button,[contenteditable=true],a,video,#td-word-tip");
  }
  document.addEventListener("click", e => {
    if (e.button !== 0 || skip(e.target)) return;
    const sel = String(window.getSelection() || "").trim();
    let text = sel && sel.length < 60 && e.detail === 1 ? sel : wordAt(e.clientX, e.clientY);
    if (!text || text.length > 60) { hide(); return; }
    last = text;
    const x = e.clientX, y = e.clientY;
    chrome.runtime.sendMessage({ kind: "word", text }, j => {
      if (chrome.runtime.lastError || !j || j.offline || j.error || !j.he || text !== last) return;
      show(`<div class="he">${esc(j.he)}</div>` + (j.rm ? `<div class="rm">${esc(j.rm)}</div>` : "") +
           `<div class="tr">${esc(j.tr)}</div>` + (j.root ? `<div class="rt">kök ${esc(j.root)}</div>` : "") +
           `<div class="hint">çift tıkla → öğreticiye ekle</div>`, x, y);
    });
  }, true);
  document.addEventListener("dblclick", e => {
    if (skip(e.target)) return;
    const text = String(window.getSelection() || "").trim() || wordAt(e.clientX, e.clientY);
    if (!text || text.length > 60) return;
    chrome.runtime.sendMessage({ kind: "word_add", text }, j => {
      if (chrome.runtime.lastError || !j || !j.ok) return;
      const el = ensure();
      const ok = el.querySelector(".hint");
      if (ok) { ok.className = "ok"; ok.textContent = "✓ öğreticiye eklendi (Ekrandan)"; }
      clearTimeout(hideT); hideT = setTimeout(hide, 2500);
    });
  }, true);
  window.addEventListener("scroll", hide, { passive: true });
  document.addEventListener("keydown", hide, true);
})();
