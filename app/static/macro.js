const tableBody = document.querySelector("#macro-table tbody");
const alertsList = document.querySelector("#alerts-list");
const macroScoreEl = document.querySelector("#macro-score");
const macroRegimeEl = document.querySelector("#macro-regime");
const updatedAtEl = document.querySelector("#updated-at");
const feedStatusEl = document.querySelector("#feed-status");
const notifyButton = document.querySelector("#enable-notifications");

function setThemeToggle() {
  const btn = document.querySelector("[data-theme-toggle]");
  const root = document.documentElement;
  let theme = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  root.setAttribute("data-theme", theme);

  if (btn) {
    btn.addEventListener("click", () => {
      theme = theme === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", theme);
    });
  }
}

function levelClass(level) {
  if (level === "crítico") return "critical";
  if (level === "alto") return "high";
  if (level === "médio") return "medium";
  return "low";
}

function clsFromNum(v) {
  if (v > 0) return "pos";
  if (v < 0) return "neg";
  return "neu";
}

function formatCompactDate(value) {
  if (!value) return "--";

  try {
    const normalized = String(value).replace(" ", "T");
    const d = new Date(normalized);

    if (isNaN(d.getTime())) return String(value);

    return d.toLocaleString("pt-BR", {
      day: "2-digit",
      month: "2-digit",
      hour: "2-digit",
      minute: "2-digit"
    });
  } catch (e) {
    return String(value);
  }
}

function renderAssets(assets = []) {
  if (!tableBody) return;

  tableBody.innerHTML = "";

  if (!assets.length) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td colspan="8" class="muted">Nenhum ativo disponível no momento.</td>
    `;
    tableBody.appendChild(tr);
    return;
  }

  assets.forEach((item) => {
    const tr = document.createElement("tr");
    const price = Number(item.price || 0);
    const change = Number(item.change_percent || 0);
    const vol = Number(item.recent_volatility || 0);
    const corr = Number(item.correlation_with_xauusd || 0);

    tr.innerHTML = `
      <td>${item.display_name || "-"}</td>
      <td>${price.toLocaleString("pt-BR")}</td>
      <td class="${clsFromNum(change)}">${change.toFixed(2)}%</td>
      <td>${item.force || "-"}</td>
      <td>${vol.toFixed(2)}</td>
      <td class="${clsFromNum(corr)}">${corr.toFixed(2)}</td>
      <td>${item.trend_short || "-"} / ${item.trend_medium || "-"} / ${item.trend_long || "-"}</td>
      <td>${item.classification || "-"}</td>
    `;
    tableBody.appendChild(tr);
  });
}

function renderAlerts(alerts = []) {
  if (!alertsList) return;

  alertsList.innerHTML = "";

  if (!alerts.length) {
    alertsList.innerHTML = `
      <div class="alert-inline-item">
        <span class="badge low">info</span>
        <span class="badge">monitoramento</span>
        <div class="alert-inline-text">Sem alertas relevantes no momento; o motor continua monitorando alinhamentos e divergências.</div>
        <div class="alert-inline-time">agora</div>
      </div>
    `;
    return;
  }

  alerts.forEach((alert) => {
    const div = document.createElement("div");
    div.className = "alert-inline-item";
    div.innerHTML = `
      <span class="badge ${levelClass(alert.level)}">${alert.level || "info"}</span>
      <span class="badge">${alert.symbol || "macro"}</span>
      <div class="alert-inline-text"><strong>${alert.title || "Alerta"}</strong> — ${alert.interpretation || "-"}</div>
      <div class="alert-inline-time">${formatCompactDate(alert.timestamp)}</div>
    `;
    alertsList.appendChild(div);
  });
}

function renderTraffic(score) {
  const sell = document.querySelector("#light-sell");
  const neutral = document.querySelector("#light-neutral");
  const buy = document.querySelector("#light-buy");

  if (!sell || !neutral || !buy) return;

  sell.className = "traffic-light";
  neutral.className = "traffic-light";
  buy.className = "traffic-light";

  if (score <= 40) {
    sell.classList.add("active", "sell");
  } else if (score < 60) {
    neutral.classList.add("active", "neutral");
  } else {
    buy.classList.add("active", "buy");
  }
}

function maybeNotify(alerts = []) {
  if (!("Notification" in window)) return;
  if (Notification.permission !== "granted") return;

  const critical = alerts.find(a => a.level === "crítico");
  if (critical) {
    new Notification(critical.title || "Alerta crítico", {
      body: critical.interpretation || ""
    });
  }
}

if (notifyButton) {
  notifyButton.addEventListener("click", async () => {
    if (!("Notification" in window)) {
      alert("Seu navegador não suporta notificações.");
      return;
    }

    const permission = await Notification.requestPermission();
    if (permission === "granted") {
      notifyButton.textContent = "Notificações ativadas";
    }
  });
}

setThemeToggle();

const protocol = location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(`${protocol}://${location.host}/ws`);

ws.onopen = () => {
  if (feedStatusEl) feedStatusEl.textContent = "Feed conectado";
};

ws.onmessage = (event) => {
  try {
    const msg = JSON.parse(event.data);

    if (msg.type === "error") {
      if (feedStatusEl) feedStatusEl.textContent = "Erro: " + msg.message;
      return;
    }

    if (msg.type !== "macro_snapshot") return;

    const snapshot = msg.snapshot || {};

    if (macroScoreEl) macroScoreEl.textContent = Number(snapshot.macro_score || 0).toFixed(0);
    if (macroRegimeEl) macroRegimeEl.textContent = snapshot.regime || "-";
    if (updatedAtEl) updatedAtEl.textContent = formatCompactDate(snapshot.updated_at);

    renderAssets(snapshot.assets || []);
    renderAlerts(snapshot.alerts || []);
    renderTraffic(Number(snapshot.macro_score || 50));
    maybeNotify(snapshot.alerts || []);
  } catch (err) {
    console.error("Erro ao processar mensagem WS:", err);
    if (feedStatusEl) feedStatusEl.textContent = "Erro ao renderizar dados";
  }
};

ws.onclose = () => {
  if (feedStatusEl) feedStatusEl.textContent = "Feed desconectado";
};

ws.onerror = () => {
  if (feedStatusEl) feedStatusEl.textContent = "Falha no WebSocket";
};