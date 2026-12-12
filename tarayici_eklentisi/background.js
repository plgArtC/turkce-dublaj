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
