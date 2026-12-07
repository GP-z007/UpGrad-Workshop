(function () {
  function csrf() {
    var m = document.cookie.match(/csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  async function call(url, payload) {
    var res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
      body: JSON.stringify(payload || {}),
    });
    var data = {};
    try { data = await res.json(); } catch (e) {}
    if (!res.ok) throw new Error(data.error || "Request failed (" + res.status + ")");
    return data.result;
  }

  function show(el, text, isError) {
    el.hidden = false;
    el.textContent = text;           // textContent: never inject AI output as HTML
    el.classList.toggle("ai-error", !!isError);
  }

  // Excerpt generator (post editor)
  var exBtn = document.getElementById("ai-excerpt-btn");
  if (exBtn) {
    var status = document.getElementById("ai-excerpt-status");
    exBtn.addEventListener("click", async function () {
      var title = document.getElementById("id_title").value;
      var body = document.getElementById("id_body").value;
      exBtn.disabled = true; status.textContent = "thinking...";
      try {
        document.getElementById("id_excerpt").value = await call(exBtn.dataset.url, { title: title, body: body });
        status.textContent = "done - review before saving";
      } catch (e) { status.textContent = e.message; }
      exBtn.disabled = false;
    });
  }

  // TL;DR (post page)
  var sumBtn = document.getElementById("ai-summary-btn");
  if (sumBtn) {
    var sumOut = document.getElementById("ai-summary-out");
    sumBtn.addEventListener("click", async function () {
      sumBtn.disabled = true; show(sumOut, "thinking...");
      try { show(sumOut, await call(sumBtn.dataset.url)); }
      catch (e) { show(sumOut, e.message, true); }
      sumBtn.disabled = false;
    });
  }

  // Ask AI (post page)
  var form = document.getElementById("ai-ask-form");
  if (form) {
    var input = document.getElementById("ai-ask-input");
    var out = document.getElementById("ai-ask-out");
    form.addEventListener("submit", async function (ev) {
      ev.preventDefault();
      var q = input.value.trim();
      if (!q) return;
      show(out, "thinking...");
      try { show(out, await call(form.dataset.url, { question: q })); }
      catch (e) { show(out, e.message, true); }
    });
  }
})();
