const $ = (id) => document.getElementById(id);
let authMode = "login";
let currentAnswer = "";

async function api(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    credentials: "same-origin",
    ...options
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}

function showResult(data) {
  $("empty-state").classList.add("hidden");
  $("error-message").classList.add("hidden");
  $("result-content").classList.remove("hidden");
  $("result-status").textContent = "SOLVED";
  $("result-status").classList.add("success");
  $("answer").textContent = data.answer;
  currentAnswer = data.answer;
  $("steps-list").replaceChildren();
  (data.steps || []).forEach((step) => {
    const li = document.createElement("li");
    li.textContent = step;
    $("steps-list").appendChild(li);
  });
}

function showError(message) {
  $("result-content").classList.add("hidden");
  $("empty-state").classList.add("hidden");
  $("error-message").textContent = message;
  $("error-message").classList.remove("hidden");
  $("result-status").textContent = "CHECK INPUT";
  $("result-status").classList.remove("success");
}

$("solve-button").addEventListener("click", async () => {
  const expression = $("expression").value.trim();
  if (!expression) return showError("Please enter a mathematical problem first.");
  const button = $("solve-button");
  button.disabled = true;
  button.innerHTML = "Working on your solution…";
  try {
    const result = await api("/api/solve", {
      method: "POST",
      body: JSON.stringify({ expression, operation: $("operation").value })
    });
    showResult(result);
  } catch (error) {
    showError(error.message);
  } finally {
    button.disabled = false;
    button.innerHTML = '<span>✦</span> Solve problem <span class="button-arrow">→</span>';
  }
});

$("expression").addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") $("solve-button").click();
});
document.querySelectorAll(".example-chip").forEach((chip) => {
  chip.addEventListener("click", () => { $("expression").value = chip.dataset.example; $("expression").focus(); });
});
$("copy-answer").addEventListener("click", async () => {
  if (!currentAnswer) return;
  try { await navigator.clipboard.writeText(currentAnswer); $("copy-answer").textContent = "Copied ✓"; }
  catch { $("copy-answer").textContent = "Copy unavailable"; }
});
$("theme-toggle").addEventListener("click", () => document.body.classList.toggle("dark"));

function openAuth(mode) {
  authMode = mode;
  $("auth-title").textContent = mode === "login" ? "Welcome back" : "Create your account";
  $("auth-description").textContent = mode === "login" ? "Sign in to save and revisit your solutions." : "Create an account to keep your math work together.";
  $("auth-submit").textContent = mode === "login" ? "Sign in →" : "Create account →";
  $("auth-switch").innerHTML = mode === "login" ? 'New here? <button id="switch-auth">Create an account</button>' : 'Already have an account? <button id="switch-auth">Sign in</button>';
  $("auth-message").textContent = "";
  $("auth-message").className = "auth-message";
  $("auth-modal").classList.remove("hidden");
  $("switch-auth").addEventListener("click", () => openAuth(mode === "login" ? "signup" : "login"));
}
$("login-open").addEventListener("click", () => openAuth("login"));
$("signup-open").addEventListener("click", () => openAuth("signup"));
$("modal-close").addEventListener("click", () => $("auth-modal").classList.add("hidden"));
$("auth-modal").addEventListener("click", (event) => { if (event.target === $("auth-modal")) $("auth-modal").classList.add("hidden"); });

$("auth-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = $("auth-message");
  const button = $("auth-submit");
  button.disabled = true;
  message.textContent = "Please wait…";
  try {
    const result = await api(`/api/auth/${authMode}`, {
      method: "POST",
      body: JSON.stringify({ email: $("auth-email").value, password: $("auth-password").value })
    });
    message.textContent = result.message;
    message.className = "auth-message ok";
    await refreshUser();
    if (authMode === "login") setTimeout(() => $("auth-modal").classList.add("hidden"), 700);
  } catch (error) {
    message.textContent = error.message;
  } finally { button.disabled = false; }
});

async function refreshUser() {
  try {
    const data = await api("/api/auth/me");
    if (data.user) {
      $("account-name").textContent = data.user.email.split("@")[0];
      $("account-status").textContent = data.user.email;
      $("login-open").textContent = "Sign out";
      $("login-open").onclick = async () => { await api("/api/auth/logout", {method:"POST", body:"{}"}); location.reload(); };
      $("signup-open").style.display = "none";
    }
  } catch (_) {}
}
refreshUser();

document.querySelectorAll(".nav-item").forEach((button) => {
  button.addEventListener("click", async () => {
    document.querySelectorAll(".nav-item").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    const history = button.dataset.view === "history";
    $("solver-view").classList.toggle("hidden", history);
    $("history-view").classList.toggle("hidden", !history);
    $("page-title").textContent = history ? "Your learning journey." : "Let's solve something.";
    if (history) loadHistory();
  });
});
async function loadHistory() {
  const list = $("history-list");
  list.innerHTML = '<div class="history-empty">Loading your saved solutions…</div>';
  try {
    const data = await api("/api/history/");
    list.replaceChildren();
    if (!data.history.length) {
      list.innerHTML = '<div class="history-empty">No saved solutions yet. Solve a problem while signed in.</div>';
      return;
    }
    data.history.forEach((item) => {
      const row = document.createElement("div");
      row.className = "history-row";
      const left = document.createElement("div");
      const title = document.createElement("strong");
      title.textContent = item.question;
      const meta = document.createElement("small");
      meta.textContent = `${item.operation} · ${new Date(item.created_at).toLocaleString()}`;
      left.append(title, meta);
      const answer = document.createElement("strong");
      answer.textContent = item.answer;
      row.append(left, answer);
      list.appendChild(row);
    });
  } catch (error) {
    list.innerHTML = "";
    const empty = document.createElement("div");
    empty.className = "history-empty";
    empty.textContent = error.message;
    list.appendChild(empty);
  }
}
$("history-refresh").addEventListener("click", loadHistory);
