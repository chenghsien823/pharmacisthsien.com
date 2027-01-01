// 複製按鈕：data-copy 指向要複製的元素，複製後按鈕短暫顯示完成文字
(function () {
  var status = document.getElementById("copy-status");
  var english = document.documentElement.lang === "en";
  var done = english ? "Copied" : "已複製";
  var fail = english ? "Select the text to copy it" : "請手動選取文字";

  function textOf(el) {
    var rows = el.querySelectorAll("dt");
    if (!rows.length) return el.innerText.trim();
    return Array.prototype.map.call(rows, function (dt) {
      return dt.innerText.trim() + "：" + dt.nextElementSibling.innerText.trim();
    }).join("\n");
  }

  function fallback(text) {
    var box = document.createElement("textarea");
    box.value = text;
    box.style.position = "fixed";
    box.style.opacity = "0";
    document.body.appendChild(box);
    box.select();
    var ok = document.execCommand("copy");
    document.body.removeChild(box);
    return ok ? Promise.resolve() : Promise.reject();
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return fallback(text); });
    }
    return fallback(text);
  }

  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    var label = btn.textContent;
    var timer;
    btn.addEventListener("click", function () {
      copy(textOf(document.querySelector(btn.dataset.copy)))
        .then(function () { return done; }, function () { return fail; })
        .then(function (message) {
          btn.textContent = message;
          if (status) status.textContent = message;
          clearTimeout(timer);
          timer = setTimeout(function () {
            btn.textContent = label;
            if (status) status.textContent = "";
          }, 2000);
        });
    });
  });
})();
