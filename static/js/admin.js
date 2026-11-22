/* Wisdom School admin: one language switch for all translated fields.
 *
 * modeltranslation puts a small uz/ru/en tab group above every translated
 * field. Here a click on any tab switches every group on the page, and the
 * form opens on the tab of the current admin language. */
(function () {
  function ready(fn) {
    if (document.readyState === "complete") setTimeout(fn, 0);
    else window.addEventListener("load", function () { setTimeout(fn, 0); });
  }

  ready(function () {
    var $ = window.django && window.django.jQuery ? window.django.jQuery : window.jQuery;
    if (!$ || !$.fn.tabs) return;
    var $groups = $(".ui-tabs");
    if (!$groups.length) return;

    var codes = $groups.first().find(".ui-tabs-nav a").map(function () {
      return this.textContent.trim().toLowerCase();
    }).get();
    var labels = { uz: "O‘zbekcha", ru: "Русский", en: "English" };
    var current = (document.documentElement.lang || "uz").slice(0, 2);

    // Prominent switch at the top of the form.
    var bar = document.createElement("div");
    bar.className = "ws-lang-bar";
    var title = document.createElement("span");
    title.className = "ws-lang-bar__title";
    title.textContent = { uz: "Matn qaysi tilda:", ru: "Язык заполнения:", en: "Content language:" }[current] || "Content language:";
    bar.appendChild(title);
    var buttons = codes.map(function (code, idx) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "ws-lang-bar__btn";
      b.textContent = labels[code] || code.toUpperCase();
      b.addEventListener("click", function () { activate(idx); });
      bar.appendChild(b);
      return b;
    });
    var form = document.querySelector("#content form");
    if (form) form.insertBefore(bar, form.firstChild);

    var active = -1;
    function activate(idx) {
      if (idx < 0 || idx === active) return;
      active = idx;
      $(".ui-tabs").each(function () {
        var $t = $(this);
        if ($t.tabs("option", "active") !== idx) $t.tabs("option", "active", idx);
      });
      buttons.forEach(function (b, i) { b.classList.toggle("is-active", i === idx); });
    }

    // A click on any small tab switches all of them.
    $(document).on("click", ".ui-tabs-nav a", function () {
      active = -1;
      activate(codes.indexOf(this.textContent.trim().toLowerCase()));
    });

    // New inline rows get their tabs later; keep them in step.
    $(document).on("formset:added", function () {
      setTimeout(function () { var i = active; active = -1; activate(i); }, 50);
    });

    activate(Math.max(0, codes.indexOf(current)));
  });
})();
