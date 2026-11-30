(() => {
  const $ = (id) => document.getElementById(id);
  const HISTORY_KEY = "mathsolve-pages-history-v1";
  let currentAnswer = "";
  const readHistory = () => { try { return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]"); } catch { return []; } };
  function error(message) {
    $("result-content").classList.add("hidden");
    $("empty-state").classList.add("hidden");
    $("error-message").textContent = message;
    $("error-message").classList.remove("hidden");
    $("result-status").textContent = "CHECK INPUT";
    $("result-status").classList.remove("success");
  }
  function renderHistory() {
    const list = $("history-list");
    const items = readHistory();
    list.replaceChildren();
    if (!items.length) {
      const empty = document.createElement("div");
      empty.className = "history-empty";
      empty.textContent = "No saved calculations yet. Solve a problem to add it here.";
      list.appendChild(empty);
      return;
    }
    items.forEach((item) => {
      const row = document.createElement("div"); row.className = "history-row";
      const left = document.createElement("div");
      const question = document.createElement("strong"); question.textContent = item.question;
      const meta = document.createElement("small"); meta.textContent = `${item.operation} · ${new Date(item.date).toLocaleString()}`;
      left.append(question, meta);
      const answer = document.createElement("strong"); answer.textContent = item.answer;
      row.append(left, answer); list.appendChild(row);
    });
  }
  function calculate(expression, operation) {
    if (typeof nerdamer === "undefined") throw new Error("The math engine did not load. Check your internet connection and refresh the page.");
    const variable = (expression.match(/[a-zA-Z]/) || ["x"])[0];
    let answer;
    if (operation === "solve") {
      if (expression.includes("=")) {
        const sides = expression.split("=");
        if (sides.length !== 2 || !sides[0].trim() || !sides[1].trim()) throw new Error("Enter an equation with one equals sign, such as 2*x + 5 = 15.");
        const equation = `(${sides[0]})-(${sides[1]})`;
        const solutions = nerdamer.solve(equation, variable).toString();
        if (!solutions || solutions === "[]") throw new Error(`No solution for ${variable} was found.`);
        answer = `${variable} = ${solutions.replace(/^\[|\]$/g, "")}`;
      } else {
        answer = nerdamer(expression).evaluate().toString();
      }
    } else if (operation === "simplify") answer = nerdamer(expression).simplify().toString();
    else if (operation === "factor") answer = nerdamer(`factor(${expression})`).toString();
    else if (operation === "expand") answer = nerdamer(`expand(${expression})`).toString();
    else if (operation === "differentiate") answer = nerdamer.diff(expression, variable).toString();
    else if (operation === "integrate") answer = `${nerdamer.integrate(expression, variable).toString()} + C`;
    else throw new Error("Choose a supported operation.");
    if (!answer || answer === "undefined") throw new Error("The expression could not be calculated. Check its syntax and try again.");
    return { answer, variable, operation };
  }
  function showResult(expression, result) {
    $("empty-state").classList.add("hidden"); $("error-message").classList.add("hidden"); $("result-content").classList.remove("hidden");
    $("result-status").textContent = "SOLVED"; $("result-status").classList.add("success");
    $("answer").textContent = result.answer; currentAnswer = result.answer;
    const steps = [ `Input: ${expression}`, `Operation: ${$("operation").selectedOptions[0].textContent}.`, result.operation === "solve" && expression.includes("=") ? `Solve the equation for ${result.variable}.` : `Apply the selected operation to the expression.`, `Result: ${result.answer}` ];
    const list = $("steps-list"); list.replaceChildren();
    steps.forEach((text) => { const li = document.createElement("li"); li.textContent = text; list.appendChild(li); });
    const history = readHistory(); history.unshift({ question: expression, operation: result.operation, answer: result.answer, date: new Date().toISOString() });
    try { localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, 30))); } catch { /* Calculations still work if storage is unavailable. */ }
  }
  $("solve-button").addEventListener("click", () => {
    const expression = $("expression").value.trim();
    if (!expression) { error("Please enter a mathematical problem first."); return; }
    const button = $("solve-button"); button.disabled = true; button.textContent = "Working on your solution…";
    try { showResult(expression, calculate(expression, $("operation").value)); }
    catch (e) { error(e.message || "Unable to calculate this expression. Check the syntax and try again."); }
    finally { button.disabled = false; button.innerHTML = '<span>✦</span> Solve problem <span class="button-arrow">→</span>'; }
  });
  $("expression").addEventListener("keydown", (event) => { if ((event.ctrlKey || event.metaKey) && event.key === "Enter") $("solve-button").click(); });
  document.querySelectorAll(".example-chip").forEach((chip) => chip.addEventListener("click", () => { $("expression").value = chip.dataset.example; $("expression").focus(); }));
  $("copy-answer").addEventListener("click", async () => { if (!currentAnswer) return; try { await navigator.clipboard.writeText(currentAnswer); $("copy-answer").textContent = "Copied ✓"; } catch { $("copy-answer").textContent = "Copy unavailable"; } });
  $("theme-toggle").addEventListener("click", () => { document.body.classList.toggle("dark"); localStorage.setItem("mathsolve-dark", document.body.classList.contains("dark") ? "1" : "0"); });
  if (localStorage.getItem("mathsolve-dark") === "1") document.body.classList.add("dark");
  document.querySelectorAll(".nav-item").forEach((button) => button.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((item) => item.classList.remove("active")); button.classList.add("active");
    const history = button.dataset.view === "history"; $("solver-view").classList.toggle("hidden", history); $("history-view").classList.toggle("hidden", !history);
    $("page-title").textContent = history ? "Your learning journey." : "Let's solve something."; if (history) renderHistory();
  }));
  $("history-clear").addEventListener("click", () => { localStorage.removeItem(HISTORY_KEY); renderHistory(); });
})();
