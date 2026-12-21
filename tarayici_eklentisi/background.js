// İbranice Türkçe Öğren Dublaj köprüsü v3 — sayfa <-> bilgisayardaki program (127.0.0.1). Hiçbir bilgi başka yere gitmez.
const BASE = "http://127.0.0.1:47321";
const wcache = new Map();          // kelime önbelleği (tüm sekmeler ortak, anında cevap)
const pending = new Set();         // önden hazırlanan kelimeler (aynısı iki kez istenmesin)
let cfg = { word_mode: "shift", alt_snip: true, t: 0, online: false };

function post(path, body) {
  return fetch(BASE + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
}

async function getCfg() {
  if (Date.now() - cfg.t < 3000) return cfg;
  try {
    const j = await (await fetch(BASE + "/cfg", { cache: "no-store" })).json();
    cfg = Object.assign({}, j, { t: Date.now(), online: true });
  } catch (e) { cfg = Object.assign({}, cfg, { t: Date.now(), online: false }); }
  return cfg;
}

// Görünen sekmenin ekran görüntüsünü al, seçilen alanı kes, programa (Windows OCR) yolla
async function snipOcr(msg, tab) {
  const url = await chrome.tabs.captureVisibleTab(tab.windowId, { format: "png" });
  const bmp = await createImageBitmap(await (await fetch(url)).blob());
  const k = bmp.width / msg.vw;                       // sayfa pikseli -> görüntü pikseli (zoom + ekran ölçeği)
  const x = Math.max(0, Math.round(msg.r.x * k)), y = Math.max(0, Math.round(msg.r.y * k));
  const w = Math.min(bmp.width - x, Math.round(msg.r.w * k)), h = Math.min(bmp.height - y, Math.round(msg.r.h * k));
  if (w < 4 || h < 4) return { error: "alan çok küçük" };
  const c = new OffscreenCanvas(w, h);
  c.getContext("2d").drawImage(bmp, x, y, w, h, 0, 0, w, h);
  const blob = await c.convertToBlob({ type: "image/png" });
  const buf = new Uint8Array(await blob.arrayBuffer());
  let bin = "";
  for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  const r = await post("/ocr", { png: btoa(bin), page: msg.page || "", text: msg.text || "" });
  return await r.json();
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.kind === "cfg") {
    getCfg().then(sendResponse);
    return true;
  }
  if (msg.kind === "word") {
    const key = msg.text;
    if (wcache.has(key)) {                                   // anında (önbellekten)
      const j = wcache.get(key);
      if (msg.say && !msg.pre) post("/say", { text: j.he }).catch(() => {});
      sendResponse(j);
      return false;
    }
    if (msg.pre && pending.has(key)) { sendResponse({ pending: true }); return false; }
    if (msg.pre) pending.add(key);
    post("/word", msg).then(r => r.json()).then(j => {
      pending.delete(key);
      if (j && j.he && !j.error && !j.off) {
        wcache.set(key, j);
        if (wcache.size > 3000) wcache.delete(wcache.keys().next().value);
      }
      sendResponse(j);
    }).catch(() => { pending.delete(key); sendResponse({ offline: true }); });
    return true;
  }
  if (msg.kind === "speaking") {
    fetch(BASE + "/speaking?g=" + (msg.g | 0), { cache: "no-store" }).then(r => r.json()).then(sendResponse)
      .catch(() => sendResponse({ done: true }));
    return true;
  }
  if (msg.kind === "word_add" || msg.kind === "text_tr" || msg.kind === "pin") {
    post("/" + msg.kind, msg).then(r => r.json()).then(sendResponse).catch(() => sendResponse({ offline: true }));
    return true;
  }
  if (msg.kind === "snip") {
    snipOcr(msg, sender.tab).then(sendResponse).catch(e => sendResponse({ error: String(e && e.message || e) }));
    return true;
  }
  if (msg.kind === "subinfo") {            // altyazı durumu: simgede net göster
    if (sender.tab) badge(sender.tab.id, msg.st);
    if (sender.tab && sender.tab.id === owner) post("/subinfo", msg).catch(() => {});
    return false;
  }
  if (msg.kind === "subs") {
    if (sender.tab) badge(sender.tab.id, msg.none ? "yok" : msg.blocked ? "engel" : "var");
    post("/subs", Object.assign(msg, { owner: !!sender.tab && sender.tab.id === owner })).catch(() => {});
    return false;
  }
  if (msg.kind === "state" && sender.tab) {
    if (!pickOwner(sender.tab, msg)) return false;      // dublaj sadece TEK sekmeyi takip eder
    post("/state", msg)
      .then(r => r.text())
      .then(t => { if (t === "need_subs") chrome.tabs.sendMessage(sender.tab.id, { needSubs: true }).catch(() => {}); })
      .catch(() => {});
  }
});

// ---------------------------------------------------------------- hangi sekme takip edilir? (tek karar yeri)
// Kural: en son ÖNE getirdiğin ya da OYNATTIĞIN YouTube sekmesi. Arkadaki sekmeler dublajı karıştıramaz.
let owner = null, ownerSeen = 0, ownerVid = null;
const lastSt = new Map();                // tabId -> {playing, visible, at}
function score(st) { return (st.playing ? 2 : 0) + (st.visible ? 1 : 0); }
function pickOwner(tab, msg) {
  const now = Date.now(), id = tab.id;
  const me = { playing: !msg.paused && !msg.ad, visible: !msg.hidden, at: now };
  const was = lastSt.get(id);
  lastSt.set(id, me);
  if (owner === id) { ownerSeen = now; switchVid(msg); return true; }
  const o = owner != null ? lastSt.get(owner) : null;
  const stale = !o || now - o.at > 2500;                       // eski sahibi sustu / kapandı
  const startedHere = me.playing && !(was && was.playing);     // bu sekmede oynat'a basıldı
  if (stale || startedHere || score(me) > score(o)) {
    owner = id; ownerSeen = now; ownerVid = null;
    msg.switched = true;
    switchVid(msg);
    return true;
  }
  return false;
}
function switchVid(msg) {
  if (msg.vid !== ownerVid) { ownerVid = msg.vid; msg.switched = true; }
}
chrome.tabs.onActivated.addListener(({ tabId }) => {
  chrome.tabs.get(tabId).then(t => {
    if (t && /youtube\.com\/(watch|shorts|live|embed)/.test(t.url || "")) { owner = tabId; ownerVid = null; }
  }).catch(() => {});
});
chrome.tabs.onRemoved.addListener(id => { lastSt.delete(id); if (id === owner) owner = null; });

// ---------------------------------------------------------------- simgede altyazı durumu
const BADGE = { var: ["ALT", "#2E9E5B"], alindi: ["ALT", "#2E9E5B"], yok: ["YOK", "#8A8FA3"],
                engel: ["!", "#E5484D"], bak: ["…", "#C9A227"], transkript: ["TRS", "#2E7DD1"] };
function badge(tabId, st) {
  const b = BADGE[st];
  if (!b || !chrome.action) return;
  chrome.action.setBadgeText({ tabId, text: b[0] }).catch(() => {});
  chrome.action.setBadgeBackgroundColor({ tabId, color: b[1] }).catch(() => {});
  const tip = { var: "Altyazı var, alındı", alindi: "Altyazı alındı", yok: "Bu videoda altyazı YOK -> dinleyerek çeviri",
                engel: "YouTube altyazıyı kısıtladı -> transkript deneniyor", bak: "Altyazı aranıyor…",
                transkript: "Altyazı transkriptten alındı" }[st];
  chrome.action.setTitle({ tabId, title: "Dublaj köprüsü — " + tip }).catch(() => {});
}

// Eklenti güncellenince / tarayıcı açılınca: açık sekmelere betikleri yeniden yükle (F5 gerekmez)
async function reinject() {
  try {
    const tabs = await chrome.tabs.query({ url: ["*://www.youtube.com/*", "*://m.youtube.com/*"] });
    for (const t of tabs) {
      chrome.scripting.executeScript({ target: { tabId: t.id }, files: ["content.js"] }).catch(() => {});
      chrome.scripting.executeScript({ target: { tabId: t.id }, files: ["main.js"], world: "MAIN" }).catch(() => {});
    }
    const all = await chrome.tabs.query({ url: ["http://*/*", "https://*/*"] });
    for (const t of all) {
      chrome.scripting.insertCSS({ target: { tabId: t.id }, files: ["word.css"] }).catch(() => {});
      chrome.scripting.executeScript({ target: { tabId: t.id }, files: ["word.js"] }).catch(() => {});
    }
  } catch (e) {}
}
chrome.runtime.onInstalled.addListener(reinject);
chrome.runtime.onStartup.addListener(reinject);
