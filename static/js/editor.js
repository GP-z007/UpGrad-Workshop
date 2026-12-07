(function () {
  var textarea = document.getElementById("id_body");
  if (!textarea) return;

  function csrf() {
    var m = document.cookie.match(/csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  var bar = document.createElement("div");
  bar.className = "md-tabs";
  bar.innerHTML =
    '<button type="button" class="md-tab active" data-mode="write">Write</button>' +
    '<button type="button" class="md-tab" data-mode="preview">Preview</button>' +
    '<span class="meta ms-auto">Markdown supported</span>';

  var preview = document.createElement("div");
  preview.className = "article-body markdown-body md-preview";
  preview.hidden = true;

  textarea.classList.add("md-editor");
  textarea.parentNode.insertBefore(bar, textarea);
  textarea.parentNode.insertBefore(preview, textarea.nextSibling);

  bar.addEventListener("click", async function (ev) {
    var btn = ev.target.closest(".md-tab");
    if (!btn) return;
    bar.querySelectorAll(".md-tab").forEach(function (b) { b.classList.toggle("active", b === btn); });
    if (btn.dataset.mode === "write") {
      preview.hidden = true; textarea.hidden = false; return;
    }
    textarea.hidden = true; preview.hidden = false;
    preview.textContent = "rendering...";
    try {
      var res = await fetch(window.MD_PREVIEW_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
        body: JSON.stringify({ text: textarea.value }),
      });
      var data = await res.json();
      // HTML is sanitised server-side (nh3) before it reaches the browser.
      preview.innerHTML = data.html || "<p class='meta'>Nothing to preview.</p>";
    } catch (e) {
      preview.textContent = "Preview failed.";
    }
  });
})();
