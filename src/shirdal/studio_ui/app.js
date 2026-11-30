(() => {
  const chatLog = document.getElementById("chatLog");
  const emptyState = document.getElementById("emptyState");
  const composerForm = document.getElementById("composerForm");
  const msgInput = document.getElementById("msgInput");
  const chatIdInput = document.getElementById("chatId");
  const userIdInput = document.getElementById("userId");
  const chatTypeSelect = document.getElementById("chatType");
  const simModeSelect = document.getElementById("simMode");
  const quickCommands = document.getElementById("quickCommands");
  const clearChatBtn = document.getElementById("clearChatBtn");
  const refreshMetaBtn = document.getElementById("refreshMetaBtn");
  const routesList = document.getElementById("routesList");
  const rawLog = document.getElementById("rawLog");
  const toastEl = document.getElementById("toast");
  const alertModal = document.getElementById("alertModal");
  const alertBody = document.getElementById("alertBody");
  const alertCloseBtn = document.getElementById("alertCloseBtn");

  const kpiRpc = document.getElementById("kpiRpc");
  const kpiErrors = document.getElementById("kpiErrors");
  const kpiRoutes = document.getElementById("kpiRoutes");
  const kpiBackend = document.getElementById("kpiBackend");
  const routeCountBadge = document.getElementById("routeCountBadge");

  const messageNodes = new Map();
  const payloadHistory = [];
  let clientMsgSeq = 5000;
  let toastTimer = null;

  function nowTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // Render safe Telegram-style HTML subset including tg-emoji, tg-time, tg-spoiler
  function formatTelegramHtml(raw) {
    if (!raw) return "";
    let safe = escapeHtml(raw);
    const simpleTags = ["b", "strong", "i", "em", "u", "s", "code", "pre"];
    for (const tag of simpleTags) {
      const openRe = new RegExp(`&lt;${tag}&gt;`, "gi");
      const closeRe = new RegExp(`&lt;/${tag}&gt;`, "gi");
      safe = safe.replace(openRe, `<${tag}>`).replace(closeRe, `</${tag}>`);
    }
    safe = safe.replace(
      /&lt;tg-emoji(?:\s+[^&]*?)?&gt;(.*?)&lt;\/tg-emoji&gt;/gi,
      '<span class="tg-emoji" title="Custom Emoji">$1</span>'
    );
    safe = safe.replace(
      /&lt;tg-time(?:\s+[^&]*?)?&gt;(.*?)&lt;\/tg-time&gt;/gi,
      '<span class="tg-time">$1</span>'
    );
    safe = safe.replace(
      /&lt;tg-spoiler&gt;(.*?)&lt;\/tg-spoiler&gt;/gi,
      '<span class="tg-spoiler" onclick="this.classList.toggle(\'revealed\')">$1</span>'
    );
    safe = safe.replace(
      /&lt;a\s+href=(?:&quot;|')([^&'"]+)(?:&quot;|')&gt;(.*?)&lt;\/a&gt;/gi,
      (_, href, label) => {
        const cleanHref = /^(https?:|tg:)/i.test(href) ? href : "#";
        return `<a href="${cleanHref}" target="_blank" rel="noopener noreferrer">${label}</a>`;
      }
    );
    return safe.replace(/\n/g, "<br>");
  }

  function showToast(text) {
    if (!text) return;
    toastEl.textContent = text;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2600);
  }

  function showAlert(text) {
    alertBody.textContent = text || "";
    alertModal.hidden = false;
  }

  alertCloseBtn.addEventListener("click", () => {
    alertModal.hidden = true;
  });

  function hideEmptyState() {
    if (emptyState) emptyState.style.display = "none";
  }

  function renderQuickCommands() {
    const isSelfBot = simModeSelect.value === "outgoing";
    const cmds = isSelfBot ? [".ping", ".stats", ".note"] : ["/start"];
    quickCommands.innerHTML = cmds
      .map((c) => `<button type="button" class="cmd-chip" data-cmd="${escapeHtml(c)}">${escapeHtml(c)}</button>`)
      .join("");
    quickCommands.querySelectorAll(".cmd-chip").forEach((chip) => {
      chip.addEventListener("click", () => sendText(chip.dataset.cmd || ""));
    });
  }

  simModeSelect.addEventListener("change", renderQuickCommands);
  renderQuickCommands();

  function buildKeyboard(markup, messageId) {
    if (!markup || !Array.isArray(markup.inline_keyboard) || !markup.inline_keyboard.length) {
      return null;
    }
    const kb = document.createElement("div");
    kb.className = "kb";
    for (const row of markup.inline_keyboard) {
      const r = document.createElement("div");
      r.className = "kb-row";
      for (const b of row) {
        const styleClass = b.style ? ` style-${String(b.style).toLowerCase()}` : "";
        if (b.url) {
          const a = document.createElement("a");
          a.className = "kb-btn" + styleClass;
          a.href = b.url;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          a.textContent = b.text;
          r.appendChild(a);
        } else {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "kb-btn" + styleClass;
          btn.textContent = b.text;
          if (b.disabled) {
            btn.disabled = true;
          } else if (b.callback_data) {
            btn.addEventListener("click", () => sendCallback(b.callback_data, b.text, messageId));
          }
          r.appendChild(btn);
        }
      }
      kb.appendChild(r);
    }
    return kb;
  }

  function renderBubbleContent(bubble, output) {
    bubble.innerHTML = "";

    if (output.reply_to) {
      const rep = document.createElement("div");
      rep.className = "reply-ref";
      rep.textContent = `↩ Reply to #${output.reply_to}`;
      bubble.appendChild(rep);
    }

    if (output.media_type) {
      const card = document.createElement("div");
      card.className = "media-card";
      card.textContent = `[${output.media_type}] ${output.media_name || ""}`.trim();
      bubble.appendChild(card);
    }

    const body = document.createElement("div");
    body.className = "msg-body";
    body.setAttribute("dir", "auto");
    body.innerHTML = formatTelegramHtml(output.text || "");
    bubble.appendChild(body);

    const meta = document.createElement("div");
    meta.className = "msg-meta";
    const idTag = output.message_id ? `<span>#${output.message_id}</span>` : "";
    const editedTag = output.edited ? `<span class="edited-tag">edited</span>` : "";
    meta.innerHTML = `${idTag}${editedTag}<span>${nowTime()}</span>`;
    bubble.appendChild(meta);
  }

  function appendUserBubble(text, msgId) {
    hideEmptyState();
    const wrap = document.createElement("div");
    wrap.className = "msg-wrap user";
    wrap.dataset.msgId = String(msgId);
    messageNodes.set(msgId, wrap);

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    renderBubbleContent(bubble, { text, message_id: msgId });
    wrap.appendChild(bubble);
    chatLog.appendChild(wrap);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  function applyBotOutput(o) {
    hideEmptyState();

    if (o.action === "telegram_warning") {
      showToast(`⚠️ ${o.text || o.code}`);
      return;
    }

    if (o.action === "answer_callback") {
      if (o.show_alert) {
        showAlert(o.text || "Alert");
      } else if (o.text) {
        showToast(o.text);
      }
      return;
    }

    if (o.action === "delete_messages") {
      for (const mid of o.message_ids || []) {
        const node = messageNodes.get(mid);
        if (node) {
          node.remove();
          messageNodes.delete(mid);
        }
      }
      return;
    }

    if (o.action === "edit_message" && o.message_id && messageNodes.has(o.message_id)) {
      const wrap = messageNodes.get(o.message_id);
      const bubble = wrap.querySelector(".msg-bubble");
      renderBubbleContent(bubble, { ...o, edited: true });
      bubble.classList.remove("edited-flash");
      void bubble.offsetWidth;
      bubble.classList.add("edited-flash");

      const oldKb = wrap.querySelector(".kb");
      if (oldKb) oldKb.remove();
      const newKb = buildKeyboard(o.reply_markup, o.message_id);
      if (newKb) wrap.appendChild(newKb);
      chatLog.scrollTop = chatLog.scrollHeight;
      return;
    }

    if (o.action === "send_message" || o.action === "edit_message" || o.action === "send_media") {
      const wrap = document.createElement("div");
      wrap.className = "msg-wrap bot";
      if (o.message_id) {
        wrap.dataset.msgId = String(o.message_id);
        messageNodes.set(o.message_id, wrap);
      }
      const bubble = document.createElement("div");
      bubble.className = "msg-bubble";
      renderBubbleContent(bubble, { ...o, edited: o.action === "edit_message" });
      wrap.appendChild(bubble);

      const kb = buildKeyboard(o.reply_markup, o.message_id);
      if (kb) wrap.appendChild(kb);

      chatLog.appendChild(wrap);
      chatLog.scrollTop = chatLog.scrollHeight;
    }
  }

  async function simulate(payload) {
    try {
      const res = await fetch("/api/simulate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      payloadHistory.unshift({ time: nowTime(), request: payload, response: data });
      if (payloadHistory.length > 30) payloadHistory.pop();
      rawLog.textContent = JSON.stringify(payloadHistory, null, 2);

      for (const o of data.outputs || []) {
        applyBotOutput(o);
      }
      refreshMeta();
    } catch (err) {
      showToast("Connection error: " + err.message);
    }
  }

  function getContextPayload() {
    return {
      chat_id: Number(chatIdInput.value) || 1001,
      user_id: Number(userIdInput.value) || 1001,
      chat_type: chatTypeSelect.value || "private",
      is_outgoing: simModeSelect.value === "outgoing",
    };
  }

  function sendText(text) {
    const clean = text.trim();
    if (!clean) return;
    clientMsgSeq += 1;
    const msgId = clientMsgSeq;
    appendUserBubble(clean, msgId);
    simulate({ ...getContextPayload(), text: clean, message_id: msgId });
  }

  function sendCallback(callbackData, label, messageId) {
    showToast(`Clicked: ${label}`);
    simulate({
      ...getContextPayload(),
      callback_data: callbackData,
      message_id: messageId || 1,
    });
  }

  composerForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = msgInput.value;
    msgInput.value = "";
    sendText(val);
  });

  clearChatBtn.addEventListener("click", () => {
    messageNodes.clear();
    chatLog.innerHTML = "";
    if (emptyState) {
      emptyState.style.display = "";
      chatLog.appendChild(emptyState);
    }
  });

  // Mobile view tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      document.querySelectorAll(".tab-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-selected", String(b === btn));
      });
      document.getElementById("chatPanel").classList.toggle("active", target === "chat");
      document.getElementById("inspectorPanel").classList.toggle("active", target === "inspector");
    });
  });

  // Inspector subtabs
  document.querySelectorAll(".subtab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.subtab;
      document.querySelectorAll(".subtab-btn").forEach((b) => b.classList.toggle("active", b === btn));
      document.getElementById("routesPane").classList.toggle("active", target === "routes");
      document.getElementById("rawPane").classList.toggle("active", target === "raw");
    });
  });

  async function refreshMeta() {
    try {
      const [rRes, mRes] = await Promise.all([fetch("/api/routes"), fetch("/api/metrics")]);
      const rData = await rRes.json();
      const mData = await mRes.json();

      const routes = rData.routes || [];
      kpiRoutes.textContent = String(routes.length);
      routeCountBadge.textContent = String(routes.length);

      if (!routes.length) {
        routesList.innerHTML = `<div class="route-card"><div class="route-filter">No handlers registered. Pass your bot script: <code>shirdal studio main.py</code></div></div>`;
      } else {
        routesList.innerHTML = routes
          .map(
            (x) => `
          <div class="route-card">
            <div class="route-top">
              <span class="route-handler">${escapeHtml(x.handler)}</span>
              <span class="route-event">${escapeHtml(x.event_type)}</span>
            </div>
            <div class="route-filter">Filter: ${escapeHtml(x.filter)}${x.plugin ? ` • Plugin: ${escapeHtml(x.plugin)}` : ""}</div>
          </div>`
          )
          .join("");
      }

      kpiRpc.textContent = String(mData.rpc_total ?? 0);
      kpiErrors.textContent = String(mData.rpc_errors ?? 0);
      kpiBackend.textContent = String(mData.crypto_backend ?? "-");
    } catch (_) {
      // ignore transient refresh failure
    }
  }

  refreshMetaBtn.addEventListener("click", refreshMeta);

  async function pollAsync() {
    try {
      const res = await fetch("/api/poll");
      const data = await res.json();
      if (data.outputs && data.outputs.length) {
        for (const o of data.outputs) {
          applyBotOutput(o);
        }
        refreshMeta();
      }
    } catch (_) {
      // ignore transient poll error
    }
  }
  setInterval(pollAsync, 1200);
  refreshMeta();
})();
