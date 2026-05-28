const tbody = document.querySelector("#quotes-table tbody");
const statusEl = document.querySelector("#status");

function clsFromChange(v) {
  if (v > 0) return "pos";
  if (v < 0) return "neg";
  return "neu";
}

function renderQuotes(quotes = []) {
  tbody.innerHTML = "";

  quotes.forEach((item) => {
    const tr = document.createElement("tr");
    const cls = clsFromChange(item.change_percent);
    tr.innerHTML = `
      <td>${item.display_name}</td>
      <td>${item.price_text}</td>
      <td class="${cls}">${item.change_percent_text || item.change_percent}</td>
      <td class="${cls}">${item.direction}</td>
      <td>${item.timestamp_text || "-"}</td>
    `;
    tbody.appendChild(tr);
  });
}

const protocol = location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(`${protocol}://${location.host}/ws`);

ws.onopen = () => {
  statusEl.textContent = "Conectado";
};

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.type === "macro_snapshot") {
    renderQuotes(msg.quotes || []);
  } else if (msg.type === "error") {
    statusEl.textContent = "Erro: " + msg.message;
  }
};

ws.onclose = () => {
  statusEl.textContent = "Desconectado";
};