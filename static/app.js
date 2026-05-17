const form = document.getElementById("settings-form");
const statusEl = document.getElementById("status");
const testBtn = document.getElementById("test-btn");

function showStatus(message, ok) {
  statusEl.textContent = message;
  statusEl.className = "status " + (ok ? "ok" : "error");
}

async function loadSettings() {
  const resp = await fetch("/api/settings");
  const data = await resp.json();
  for (const [key, value] of Object.entries(data)) {
    const field = form.elements[key];
    if (field) field.value = value;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(form).entries());
  const resp = await fetch("/api/settings", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  showStatus(resp.ok ? "Настройки сохранены." : "Ошибка сохранения.", resp.ok);
});

testBtn.addEventListener("click", async () => {
  showStatus("Проверяем подключение…", true);
  const resp = await fetch("/api/settings/test", { method: "POST" });
  const data = await resp.json();
  if (data.ok) {
    showStatus("Подключение успешно.", true);
  } else {
    showStatus("Ошибка подключения: " + data.error, false);
  }
});

loadSettings();
