// İbranice Türkçe Öğren Dublaj v3 — tarayıcıda kelime bilgisi + Alt ile alan çevirisi.
//  • Shift (varsayılan): farenin altındaki kelimenin İbranicesi/Türkçesi + sesli okuma. Shift basılıyken gezinince sıradaki kelime.
//    (Ayarlardan "Tıklama" ya da "Üzerine gelince" seçilebilir.)  Çift tık -> öğreticiye ekle.
//  • Alt basılı tut + fareyle alan çiz: o alandaki yazı çevrilir. Sayfa yazısıysa doğrudan okunur (en hızlı),
//    resim/video ise ekran görüntüsü alınır ve programdaki Windows OCR ile okunur.
//    İngilizce / İbranice -> Türkçe, Türkçe -> İbranice.
// Bilgi sadece bu bilgisayardaki İbranice Türkçe Öğren Dublaj programına gider.
(function () {
  if (window.__tdWordAlive && window.__tdWordAlive()) return;
  window.__tdWordAlive = () => { try { return !!(chrome.runtime && chrome.runtime.id); } catch (e) { return false; } };
  const alive = () => window.__tdWordAlive();
  const send = (m, cb) => { try { chrome.runtime.sendMessage(m, r => { void chrome.runtime.lastError; cb && cb(r); }); } catch (e) {} };

  let cfg = { word_mode: "shift", alt_snip: true, online: false };
  function loadCfg() { if (alive()) send({ kind: "cfg" }, r => { if (r) cfg = r; }); }
  loadCfg();
  setInterval(() => { if (document.visibilityState === "visible") loadCfg(); }, 4000);
  window.addEventListener("focus", loadCfg);

  // ---------------------------------------------------------------- kelime bilgisi kutusu
  let tip = null, hideT = null, last = "", mx = -1, my = -1;
  const esc = s => (s || "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  function ensureTip() {
    if (!tip || !tip.isConnected) { tip = document.createElement("div"); tip.id = "td-word-tip"; document.documentElement.appendChild(tip); }
    return tip;
  }
  function editable(el) {
    el = el || document.activeElement;
    return !!(el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)));
  }
  function skip(t) { return !t || !t.closest || t.closest("input,textarea,select,button,[contenteditable=true],#td-word-tip,#td-card,#td-snip"); }
  function wordRange(x, y) {
    const r = document.caretRangeFromPoint ? document.caretRangeFromPoint(x, y) : null;
    if (!r || !r.startContainer || r.startContainer.nodeType !== 3) return null;
    const n = r.startContainer, t = n.textContent, i = r.startOffset;
    const isW = c => /[\p{L}\p{M}'’-]/u.test(c);
    let a = i, b = i;
    while (a > 0 && isW(t[a - 1])) a--;
    while (b < t.length && isW(t[b])) b++;
    const w = t.slice(a, b).replace(/^['’-]+|['’-]+$/g, "");
    if (!w) return null;
    const rg = document.createRange(); rg.setStart(n, a); rg.setEnd(n, b);
    const box = rg.getBoundingClientRect();
    if (x < box.left - 2 || x > box.right + 2 || y < box.top - 2 || y > box.bottom + 2) return null;   // boşlukta değil
    return { w, box };
  }
  function place(el, box) {
    const w = el.offsetWidth || 200, h = el.offsetHeight || 90;
    const cx = box.left + box.width / 2;
    let top = box.top - h - 10;
    if (top < 6) top = box.bottom + 10;
    el.style.left = Math.max(6, Math.min(innerWidth - w - 6, cx - w / 2)) + "px";
    el.style.top = Math.max(6, Math.min(innerHeight - h - 6, top)) + "px";
  }
  function showTip(html, box, ms) {
    const el = ensureTip(); el.innerHTML = html; place(el, box);
    requestAnimationFrame(() => { place(el, box); el.classList.add("on"); });
    clearTimeout(hideT); hideT = setTimeout(hideTip, ms || 7000);
  }
  function hideTip() { if (tip) tip.classList.remove("on"); last = ""; }
  function hint() {
    const m = cfg.word_mode;
    return m === "click" ? "tıkla: sesli oku · çift tık: öğreticiye ekle"
         : m === "hover" ? "çift tık: öğreticiye ekle"
         : "Shift: sesli oku · çift tık: öğreticiye ekle";
  }
  function lookup(text, box, say, trig) {
    if (!text || text.length > 60 || !alive()) return;
    if (text === last && tip && tip.classList.contains("on")) { if (say) send({ kind: "word", text, say: true, trig }); return; }
    last = text;
    let got = false;
    // hazır değilse hemen iskelet göster (beklendiği hissedilmesin)
    setTimeout(() => { if (!got && text === last) showTip(`<div class="he sk">${esc(text)}</div><div class="hint">…</div>`, box, 4000); }, 90);
    send({ kind: "word", text, say: !!say, trig }, j => {
      got = true;
      if (!j || j.offline || j.error || j.off || !j.he || text !== last) { if (text === last && tip && tip.querySelector(".sk")) hideTip(); return; }
      showTip(`<div class="he">${esc(j.he)}</div>` + (j.rm ? `<div class="rm">${esc(j.rm)}</div>` : "") +
              `<div class="tr">${esc(j.tr)}</div>` + (j.root ? `<div class="rt">kök · ${esc(j.root)}</div>` : "") +
              `<div class="hint">${hint()}</div>`, box);
    });
  }
  function lookupAt(x, y, say, trig) {
    const sel = String(window.getSelection() || "").trim();
    if (sel && sel.length < 60) {
      const r = window.getSelection().getRangeAt(0).getBoundingClientRect();
      if (x >= r.left - 4 && x <= r.right + 4 && y >= r.top - 4 && y <= r.bottom + 4) { lookup(sel, r, say, trig); return; }
    }
    const wr = wordRange(x, y);
    if (wr && wr.w.length > 1) lookup(wr.w, wr.box, say, trig);
  }
  // Shift modunda: farenin durduğu kelimeyi sessizce önden hazırla -> Shift'e basınca anında çıkar ve okunur
  const pre = new Set();
  let preT = 0;
  function prefetch(w) {
    if (!w || w.length < 2 || w.length > 40 || pre.has(w) || !alive()) return;
    const now = Date.now();
    if (now - preT < 350) return;
    preT = now; pre.add(w);
    if (pre.size > 800) pre.clear();
    send({ kind: "word", text: w, pre: true });
  }

  // fare konumu + "üzerine gelince" ve "Shift basılıyken gezin"
  let dwellT = null, shiftDown = false, shownAt = "";
  document.addEventListener("mousemove", e => {
    mx = e.clientX; my = e.clientY;
    if (snip) { snipMove(e); return; }
    const m = cfg.word_mode;
    if (m !== "hover" && m !== "shift") return;
    clearTimeout(dwellT);
    if (skip(e.target)) return;
    const held = m === "shift" && e.shiftKey;
    dwellT = setTimeout(() => {
      const wr = wordRange(mx, my);
      if (!wr || wr.w.length < 2) return;
      if (m === "shift" && !held) { prefetch(wr.w); return; }        // Shift'e basılmadan: sadece hazırla, gösterme
      const k = wr.w + "|" + Math.round(wr.box.left) + "|" + Math.round(wr.box.top);
      if (k === shownAt) return;
      shownAt = k;
      lookup(wr.w, wr.box, m === "shift", m);
    }, m === "hover" ? 600 : (held ? 110 : 260));
  }, { passive: true, capture: true });

  document.addEventListener("keydown", e => {
    if (e.key === "Escape") { hideTip(); closeCard(); if (snip) cancelSnip(); return; }
    if (e.key === "Shift" && !e.repeat && cfg.word_mode === "shift" && !editable() && mx >= 0) {
      shiftDown = true; shownAt = "";
      lookupAt(mx, my, true, "shift");
    }
    if (e.key === "Alt" && cfg.alt_snip && !e.repeat) document.documentElement.classList.add("td-alt");
  }, true);
  document.addEventListener("keyup", e => {
    if (e.key === "Shift") shiftDown = false;
    if (e.key === "Alt") {
      document.documentElement.classList.remove("td-alt");
      if (snip) cancelSnip();                                     // Alt bırakıldı: seçim iptal (yanlış yer olmasın)
      if (usedAlt) { e.preventDefault(); usedAlt = false; }      // tarayıcı menüsü odaklanmasın
    }
  }, true);
  window.addEventListener("blur", () => { document.documentElement.classList.remove("td-alt"); if (snip) cancelSnip(); });

  // tıklama modu
  document.addEventListener("click", e => {
    if (e.altKey && cfg.alt_snip) { e.preventDefault(); e.stopPropagation(); return; }   // Alt+tık: indirme yapmasın
    if (cfg.word_mode !== "click" || e.button !== 0 || skip(e.target)) return;
    lookupAt(e.clientX, e.clientY, true, "click");
  }, true);
  document.addEventListener("dblclick", e => {
    if (cfg.word_mode === "off" || skip(e.target) || !alive()) return;
    const text = String(window.getSelection() || "").trim() || (wordRange(e.clientX, e.clientY) || {}).w;
    if (!text || text.length > 60) return;
    send({ kind: "word_add", text }, j => {
      if (!j || !j.ok) return;
      const el = ensureTip(), h = el.querySelector(".hint");
      if (h) { h.className = "ok"; h.textContent = "✓ öğreticiye eklendi"; }
      clearTimeout(hideT); hideT = setTimeout(hideTip, 2500);
    });
  }, true);
  window.addEventListener("scroll", () => { hideTip(); }, { passive: true });

  // ---------------------------------------------------------------- Alt + sürükle: alan çevirisi
  let snip = null, usedAlt = false;
  document.addEventListener("mousedown", e => {
    if (!e.altKey || !cfg.alt_snip || e.button !== 0 || !alive()) return;
    if (e.target && e.target.closest && e.target.closest("#td-card")) return;
    e.preventDefault(); e.stopPropagation();
    usedAlt = true;
    hideTip(); closeCard();
    const box = document.createElement("div"); box.id = "td-snip";
    document.documentElement.appendChild(box);
    snip = { x0: e.clientX, y0: e.clientY, box };
    snipMove(e);
  }, true);
  function snipRect(e) {
    const x = Math.min(snip.x0, e.clientX), y = Math.min(snip.y0, e.clientY);
    return { x, y, w: Math.abs(e.clientX - snip.x0), h: Math.abs(e.clientY - snip.y0) };
  }
  function snipMove(e) {
    const r = snipRect(e), s = snip.box.style;
    s.left = r.x + "px"; s.top = r.y + "px"; s.width = r.w + "px"; s.height = r.h + "px";
  }
  function cancelSnip() { if (snip) { snip.box.remove(); snip = null; } }
  document.addEventListener("mouseup", e => {
    if (!snip) return;
    e.preventDefault(); e.stopPropagation();
    const r = snipRect(e);
    cancelSnip();
    if (!e.altKey) return;                                       // Alt bırakılmışsa iptal
    try { window.getSelection().removeAllRanges(); } catch (x) {}
    if (r.w < 8 || r.h < 8) return;
    runSnip(r);
  }, true);

  // seçilen alandaki sayfa yazısı (resim/video değilse OCR'a gerek yok)
  function textInRect(r) {
    const inR = b => b.width > 0 && b.left + b.width / 2 >= r.x && b.left + b.width / 2 <= r.x + r.w &&
                     b.top + b.height / 2 >= r.y && b.top + b.height / 2 <= r.y + r.h;
    const hit = b => b.right >= r.x && b.left <= r.x + r.w && b.bottom >= r.y && b.top <= r.y + r.h;
    const tw = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        if (!n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        const p = n.parentElement;
        if (!p || p.closest("script,style,noscript,#td-word-tip,#td-card")) return NodeFilter.FILTER_REJECT;
        return hit(p.getBoundingClientRect()) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    const rg = document.createRange(), out = [];
    let n, lastTop = null, count = 0;
    while ((n = tw.nextNode()) && count < 800) {
      const t = n.nodeValue, re = /\S+/g;
      let m;
      while ((m = re.exec(t))) {
        rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
        const b = rg.getBoundingClientRect();
        if (!inR(b)) continue;
        if (lastTop !== null && Math.abs(b.top - lastTop) > b.height * 0.8) out.push("\n");
        out.push(m[0]); lastTop = b.top; count++;
      }
    }
    return out.join(" ").replace(/ ?\n ?/g, "\n").trim();
  }
  function mediaIn(r) {
    const pts = [[r.x + r.w / 2, r.y + r.h / 2], [r.x + 4, r.y + 4], [r.x + r.w - 4, r.y + r.h - 4]];
    return pts.some(([x, y]) => document.elementsFromPoint(x, y).some(el => /^(VIDEO|CANVAS|IMG|PICTURE|svg|IFRAME|EMBED|OBJECT)$/i.test(el.tagName)));
  }

  // ---------------------------------------------------------------- sonuç kartı
  let card = null, snipTok = 0;
  function closeCard() { if (card) { card.classList.remove("on"); const c = card; setTimeout(() => c.remove(), 220); card = null; } }
  // okuma bitince 1 sn sonra kibarca kapan; fare üstündeyse bekle; elle taşındıysa açık kalsın
  function autoClose(c, j) {
    const t0 = Date.now();
    const est = Math.min(14000, Math.max(3500, (j.tr || "").length * 75));
    const tick = () => {
      if (card !== c || c.dataset.moved) return;
      const go = done => {
        if (card !== c || c.dataset.moved) return;
        if (!done || c.matches(":hover")) { setTimeout(tick, 350); return; }
        setTimeout(() => { if (card === c && !c.dataset.moved && !c.matches(":hover")) closeCard(); else if (card === c) setTimeout(tick, 350); }, 1000);
      };
      if (j.speak_gen) send({ kind: "speaking", g: j.speak_gen }, r => go(!r || r.done !== false));
      else go(Date.now() - t0 > est);
    };
    setTimeout(tick, 600);
  }
  function showCard(r, html) {
    closeCard();
    card = document.createElement("div"); card.id = "td-card"; card.innerHTML = html;
    document.documentElement.appendChild(card);
    const w = card.offsetWidth, h = card.offsetHeight;
    let top = r.y + r.h + 10;
    if (top + h > innerHeight - 6) top = Math.max(6, r.y - h - 10);
    card.style.left = Math.max(6, Math.min(innerWidth - w - 6, r.x + r.w / 2 - w / 2)) + "px";
    card.style.top = top + "px";
    requestAnimationFrame(() => card && card.classList.add("on"));
    // herhangi bir yerinden tutup taşı (✕ ve kopyala hariç)
    card.addEventListener("mousedown", e => {
      e.stopPropagation();
      if (e.button !== 0 || (e.target.closest && e.target.closest(".x,.cp,.pin"))) return;
      e.preventDefault();
      const c = card, dx = e.clientX - c.offsetLeft, dy = e.clientY - c.offsetTop;
      c.classList.add("drag");
      let moved = false;
      const mv = ev => {
        if (!moved && Math.abs(ev.clientX - e.clientX) + Math.abs(ev.clientY - e.clientY) > 3) { moved = true; c.dataset.moved = "1"; }
        c.style.left = Math.max(0, Math.min(innerWidth - c.offsetWidth, ev.clientX - dx)) + "px";
        c.style.top = Math.max(0, Math.min(innerHeight - c.offsetHeight, ev.clientY - dy)) + "px";
      };
      const up = () => { c.classList.remove("drag"); document.removeEventListener("mousemove", mv, true); document.removeEventListener("mouseup", up, true); };
      document.addEventListener("mousemove", mv, true);
      document.addEventListener("mouseup", up, true);
    }, true);
    const x = card.querySelector(".x"); if (x) x.onclick = closeCard;
    return card;
  }
  const LANG = { en: "İngilizce", iw: "İbranice", he: "İbranice", tr: "Türkçe", auto: "?" };
  function resultHtml(j) {
    const dir = `${LANG[j.src] || j.src || "?"} → ${LANG[j.dst] || j.dst}`;
    const rtl = j.dst === "iw" || j.dst === "he";
    return `<div class="hd"><span class="tag">${j.ocr ? "✂ ekran alıntısı" : "✂ seçilen alan"}</span><span class="dir">${esc(dir)}</span>` +
           `<span class="x" title="Kapat (Esc)">✕</span></div>` +
           `<div class="out${rtl ? " rtl" : ""}">${esc(j.tr).replace(/\n/g, "<br>")}</div>` +
           (j.rm ? `<div class="rm">${esc(j.rm)}</div>` : "") +
           `<div class="src">${esc(j.text).replace(/\n/g, "<br>")}</div>`;
  }
  function runSnip(r) {
    const tok = ++snipTok;
    const text = textInRect(r);
    const useDom = text.replace(/\s/g, "").length >= 2 && !(mediaIn(r) && text.length < 4);
    const done = j => {
      if (tok !== snipTok) return;                                 // daha yeni bir alıntı başladı: bunu at
      if (!j || j.offline) { showCard(r, `<div class="hd"><span class="tag">İbranice Türkçe Öğren Dublaj programı kapalı</span><span class="x">✕</span></div>`); return; }
      if (j.error || !j.tr) { showCard(r, `<div class="hd"><span class="tag">${esc(j.error || "yazı bulunamadı")}</span><span class="x">✕</span></div>`); return; }
      const c = showCard(r, resultHtml(j) + `<div class="ft"><span class="cp">⧉ çeviriyi kopyala</span>` +
                         (j.id ? `<span class="pin">📌 arşive at</span>` : "") +
                         (j.clip ? `<span class="ok">görüntü panoda (Ctrl+V)</span>` : "") + `</div>`);
      const cp = c.querySelector(".cp");
      if (cp) cp.onclick = () => { navigator.clipboard.writeText(j.tr).then(() => { cp.textContent = "✓ kopyalandı"; }).catch(() => {}); };
      const pn = c.querySelector(".pin");
      if (pn) pn.onclick = () => send({ kind: "pin", id: j.id }, rr => { if (rr && rr.ok) { pn.textContent = "✓ arşivde"; c.dataset.moved = "1"; } });
      autoClose(c, j);
    };
    // seçim çerçevesi ekrandan kalksın diye iki kare bekle, sonra görüntü al (görüntü panoya da kopyalanır).
    // Sayfa yazısıysa yazı doğrudan okunur (OCR beklemez); resim/video ise program Windows OCR ile okur.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      send({ kind: "snip", r, vw: innerWidth, page: location.hostname, text: useDom ? text : "" }, done);
      setTimeout(() => { if (!card && tok === snipTok) showCard(r, `<div class="hd"><span class="tag">✂ çevriliyor…</span><span class="x">✕</span></div><div class="spin"></div>`); }, 300);
    }));
  }
})();
