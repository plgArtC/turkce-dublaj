const BASE = "http://127.0.0.1:47321";
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.kind === "word" || msg.kind === "word_add") {
    fetch(BASE + "/" + msg.kind, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(msg) })
      .then(r => r.json()).then(j => sendResponse(j)).catch(() => sendResponse({ offline: true }));
    return true;   // cevap sonra gelecek
  }
  const path = msg.kind === "subs" ? "/subs" : "/state";
  fetch(BASE + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(msg) })
    .then(r => r.text())
    .then(t => { if (t === "need_subs" && sender.tab) chrome.tabs.sendMessage(sender.tab.id, { needSubs: true }).catch(() => {}); })
    .catch(() => {});
});

// Eklenti güncellenince / tarayıcı açılınca: açık YouTube sekmelerine betikleri yeniden yükle
// (eskiden sekmeyi F5 ile yenilemek gerekiyordu; artık gerekmiyor)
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
