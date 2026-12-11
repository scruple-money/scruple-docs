/* Scruple documentation site — navigation, search, copy buttons, theme, TOC progress. */
(function () {
  "use strict";

  var root = document.documentElement;
  var STORAGE_THEME = "scruple-docs-theme";

  /* ------------------------------------------------------------ theme */

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    try { localStorage.setItem(STORAGE_THEME, theme); } catch (e) {}
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) {
      meta.setAttribute("content", theme === "dark" ? "#17140d" : "#f3efe4");
    }
    var btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.setAttribute("aria-label", theme === "dark" ? "Switch to parchment light theme" : "Switch to dark ink theme");
      btn.innerHTML = theme === "dark" ? sunIcon() : moonIcon();
    }
  }

  function savedTheme() {
    try {
      var v = localStorage.getItem(STORAGE_THEME);
      if (v === "light" || v === "dark") return v;
    } catch (e) {}
    return "light";
  }

  function sunIcon() {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  }

  function moonIcon() {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A8.5 8.5 0 1 1 11.2 3a6.6 6.6 0 0 0 9.8 9.8Z"/></svg>';
  }

  applyTheme(savedTheme());

  var themeToggle = document.getElementById("theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      applyTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });
  }

  /* ------------------------------------------------------------ mobile nav */

  var sidebar = document.getElementById("sidebar");
  var scrim = document.getElementById("sidebar-scrim");
  var openBtn = document.getElementById("nav-open");
  var closeBtn = document.getElementById("nav-close");

  function setNav(open) {
    if (!sidebar) return;
    sidebar.classList.toggle("open", open);
    if (scrim) scrim.classList.toggle("open", open);
    if (openBtn) openBtn.setAttribute("aria-expanded", open ? "true" : "false");
    document.body.style.overflow = open ? "hidden" : "";
  }

  if (openBtn) openBtn.addEventListener("click", function () { setNav(true); });
  if (closeBtn) closeBtn.addEventListener("click", function () { setNav(false); });
  if (scrim) scrim.addEventListener("click", function () { setNav(false); });

  /* ------------------------------------------------------------ active nav */

  var path = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".nav-link").forEach(function (link) {
    var href = link.getAttribute("href") || "";
    if (href === path || (path === "" && href === "index.html")) {
      link.classList.add("active");
      link.setAttribute("aria-current", "page");
    }
  });

  /* ------------------------------------------------------------ copy buttons */

  function enhanceCodeBlocks() {
    document.querySelectorAll(".article pre").forEach(function (pre) {
      if (pre.closest(".code-block")) return;
      var code = pre.querySelector("code");
      if (!code) return;
      var wrapper = document.createElement("div");
      wrapper.className = "code-block";
      var lang = "";
      var cls = code.className || "";
      var m = cls.match(/language-([a-z0-9+#-]+)/i);
      if (m) lang = m[1];
      var head = document.createElement("div");
      head.className = "code-head";
      head.innerHTML =
        '<span class="code-dots" aria-hidden="true"><span></span><span></span><span></span></span>' +
        '<span class="lang">' + (lang || "text") + '</span>';
      var btn = document.createElement("button");
      btn.className = "copy-btn";
      btn.type = "button";
      btn.textContent = "Copy";
      head.appendChild(btn);
      pre.parentNode.insertBefore(wrapper, pre);
      wrapper.appendChild(head);
      wrapper.appendChild(pre);
      btn.addEventListener("click", function () {
        copyText(code.innerText, btn);
      });
    });
  }

  function copyText(text, btn) {
    function done() {
      var old = btn.textContent;
      btn.textContent = "Copied ✓";
      btn.classList.add("copied");
      setTimeout(function () { btn.textContent = old; btn.classList.remove("copied"); }, 1500);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); });
    } else {
      fallbackCopy(text);
      done();
    }
  }

  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(ta);
  }

  enhanceCodeBlocks();

  /* ------------------------------------------------------------ heading anchors */

  document.querySelectorAll(".article h2[id], .article h3[id]").forEach(function (h) {
    var a = document.createElement("a");
    a.className = "heading-anchor";
    a.href = "#" + h.id;
    a.setAttribute("aria-label", "Link to " + h.textContent.trim());
    a.textContent = "#";
    h.appendChild(a);
  });

  /* ------------------------------------------------------------ toc scrollspy & progress */

  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc-list a"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    tocLinks.forEach(function (a) {
      var id = decodeURIComponent((a.getAttribute("href") || "").replace(/^#/, ""));
      byId[id] = a;
    });
    var targets = Object.keys(byId).map(function (id) { return document.getElementById(id); }).filter(Boolean);
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        tocLinks.forEach(function (a) { a.classList.remove("active"); });
        var active = byId[entry.target.id];
        if (active) active.classList.add("active");
      });
    }, { rootMargin: "-15% 0px -70% 0px", threshold: 0.01 });
    targets.forEach(function (t) { observer.observe(t); });
  }

  var tocProgress = document.getElementById("toc-progress");
  var tocPct = document.getElementById("toc-pct");
  var articleEl = document.querySelector(".article");
  if (tocProgress && tocPct && articleEl) {
    var updateProgress = function () {
      var rect = articleEl.getBoundingClientRect();
      var start = rect.top + window.scrollY - 120;
      var end = start + articleEl.scrollHeight - window.innerHeight;
      var pct = end <= start ? 100 : ((window.scrollY - start) / (end - start)) * 100;
      pct = Math.min(100, Math.max(0, pct));
      tocProgress.style.width = pct + "%";
      tocPct.textContent = Math.round(pct) + "%";
    };
    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
  }

  /* ------------------------------------------------------------ search */

  var overlay = document.getElementById("search-overlay");
  var input = document.getElementById("search-input");
  var results = document.getElementById("search-results");
  var trigger = document.getElementById("search-trigger");
  var closeSearchBtn = document.getElementById("search-close");
  var index = window.SCRUPLE_SEARCH_INDEX || [];
  var selected = -1;

  function openSearch() {
    if (!overlay) return;
    overlay.classList.add("open");
    overlay.setAttribute("aria-hidden", "false");
    if (input) { input.value = ""; input.focus(); }
    renderResults("");
    document.body.style.overflow = "hidden";
  }

  function closeSearch() {
    if (!overlay) return;
    overlay.classList.remove("open");
    overlay.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    if (trigger) trigger.focus();
  }

  if (trigger) trigger.addEventListener("click", openSearch);
  if (closeSearchBtn) closeSearchBtn.addEventListener("click", closeSearch);
  if (overlay) {
    overlay.addEventListener("click", function (e) { if (e.target === overlay) closeSearch(); });
  }

  document.addEventListener("keydown", function (e) {
    var tag = (e.target && e.target.tagName) || "";
    var typing = tag === "INPUT" || tag === "TEXTAREA" || (e.target && e.target.isContentEditable);
    if ((e.key === "k" || e.key === "K") && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      openSearch();
    } else if (e.key === "/" && !typing) {
      e.preventDefault();
      openSearch();
    } else if (e.key === "Escape") {
      if (overlay && overlay.classList.contains("open")) closeSearch();
      else setNav(false);
    }
  });

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function scoreEntry(entry, terms) {
    var title = (entry.title || "").toLowerCase();
    var section = (entry.section || "").toLowerCase();
    var text = (entry.text || "").toLowerCase();
    var score = 0;
    for (var i = 0; i < terms.length; i++) {
      var t = terms[i];
      if (!t) continue;
      if (title.indexOf(t) !== -1) score += 40;
      if (section.indexOf(t) !== -1) score += 24;
      if (text.indexOf(t) !== -1) score += 6;
      if (title.split(/\s+/).some(function (w) { return w.indexOf(t) === 0; })) score += 18;
    }
    return score;
  }

  function snippetFor(entry, terms) {
    var text = entry.text || "";
    var lower = text.toLowerCase();
    var at = -1;
    for (var i = 0; i < terms.length; i++) {
      var p = lower.indexOf(terms[i]);
      if (p !== -1 && (at === -1 || p < at)) at = p;
    }
    if (at === -1) at = 0;
    var start = Math.max(0, at - 70);
    var s = text.slice(start, start + 190).replace(/\s+/g, " ").trim();
    if (start > 0) s = "…" + s;
    if (start + 190 < text.length) s += "…";
    return s;
  }

  function renderResults(query) {
    if (!results) return;
    var terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
    var matches;
    if (!terms.length) {
      matches = index.slice(0, 8);
    } else {
      matches = index
        .map(function (entry) { return { entry: entry, score: scoreEntry(entry, terms) }; })
        .filter(function (m) { return m.score > 0; })
        .sort(function (a, b) { return b.score - a.score; })
        .slice(0, 24)
        .map(function (m) { return m.entry; });
    }
    selected = -1;
    if (!matches.length) {
      results.innerHTML = '<div class="search-empty">No matches for “' + escapeHtml(query) + '”.</div>';
      return;
    }
    results.innerHTML = matches.map(function (entry, i) {
      return '<a class="search-result" href="' + escapeHtml(entry.url) + '" data-index="' + i + '">' +
        '<div class="sr-title">' + escapeHtml(entry.title || "") +
        (entry.badge ? ' <span class="badge">' + escapeHtml(entry.badge) + '</span>' : '') + '</div>' +
        (entry.section ? '<div class="sr-section">' + escapeHtml(entry.section) + '</div>' : '') +
        '<div class="sr-snippet">' + escapeHtml(snippetFor(entry, terms)) + '</div>' +
        '</a>';
    }).join("");
  }

  if (input) {
    input.addEventListener("input", function () { renderResults(input.value); });
    input.addEventListener("keydown", function (e) {
      var items = Array.prototype.slice.call(results.querySelectorAll(".search-result"));
      if (e.key === "ArrowDown") {
        e.preventDefault();
        selected = Math.min(items.length - 1, selected + 1);
        items.forEach(function (el, i) { el.classList.toggle("selected", i === selected); });
        if (items[selected]) items[selected].scrollIntoView({ block: "nearest" });
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        selected = Math.max(0, selected - 1);
        items.forEach(function (el, i) { el.classList.toggle("selected", i === selected); });
        if (items[selected]) items[selected].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter") {
        if (items[selected]) { window.location.href = items[selected].getAttribute("href"); }
        else if (items[0]) { window.location.href = items[0].getAttribute("href"); }
      }
    });
  }
})();
