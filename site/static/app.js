// Open Meroitic: theme, menu, table filter with pages and sort (kept in the address so a view can be shared),
// reader tools, role picker and task filter. No dependencies.
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = document.documentElement;

  // theme: system, light, dark
  var tb = $(".theme"), order = ["system", "light", "dark"];
  function theme(t) {
    if (t === "system") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", t);
    if (tb) tb.textContent = "Theme: " + t.charAt(0).toUpperCase() + t.slice(1);
  }
  var saved = "system";
  try { saved = localStorage.getItem("theme") || "system"; } catch (e) {}
  theme(saved);
  if (tb) tb.addEventListener("click", function () {
    saved = order[(order.indexOf(saved) + 1) % 3]; theme(saved);
    try { localStorage.setItem("theme", saved); } catch (e) {}
  });

  // menu and dropdowns
  var b = $(".burger"), n = $(".top nav");
  function closeAll() { $$(".grp.open").forEach(function (g) { g.classList.remove("open"); $("button", g).setAttribute("aria-expanded", "false"); }); }
  function menu(o) { n.classList.toggle("open", o); b.setAttribute("aria-expanded", o); }
  if (b) b.addEventListener("click", function () { menu(!n.classList.contains("open")); });
  $$(".grp > button").forEach(function (x) {
    x.addEventListener("click", function (e) {
      var g = x.parentNode, o = !g.classList.contains("open"); closeAll();
      if (o) { g.classList.add("open"); x.setAttribute("aria-expanded", "true"); } e.stopPropagation();
    });
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".top")) { closeAll(); if (b) menu(false); } else if (!e.target.closest(".grp")) closeAll(); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var g = $(".grp.open"); if (g) { closeAll(); $("button", g).focus(); return; }
    if (n && n.classList.contains("open")) { menu(false); b.focus(); }
  });

  // tables: filter, sort, pages
  $$("form.filter[data-table]").forEach(function (f) {
    var t = document.getElementById(f.dataset.table), body = t.tBodies[0], rows = $$("tr", body), c = $(".count", f);
    var empty = document.getElementById(f.dataset.table + "-empty"), pager = document.getElementById(f.dataset.table + "-pager");
    var ths = $$("th", t.tHead), p = new URLSearchParams(location.search), page = parseInt(p.get("p"), 10) || 1, sortCol = -1, sortDir = 1;
    ["s", "q", "g", "n"].forEach(function (k) { if (f.elements[k] && p.get(k)) f.elements[k].value = p.get(k); });
    function sortBy(i, d) {
      var th = ths[i], num = th.classList.contains("n");
      function v(r) { var x = r.cells[i]; return num ? parseFloat(x.dataset.v || x.textContent) || 0 : x.textContent.trim().toLowerCase(); }
      rows.sort(function (x, y) { var a = v(x), z = v(y); return (num ? a - z : a.localeCompare(z, undefined, { numeric: true })) * d; });
      rows.forEach(function (r) { body.appendChild(r); });
      ths.forEach(function (x) { x.removeAttribute("aria-sort"); }); th.setAttribute("aria-sort", d === 1 ? "ascending" : "descending");
      sortCol = i; sortDir = d;
    }
    function run(keep) {
      var s = (f.elements.s.value || "").toLowerCase().trim().split(/\s+/).filter(Boolean), q = f.elements.q ? f.elements.q.value : "", g = f.elements.g ? f.elements.g.value : "";
      var per = parseInt(f.elements.n ? f.elements.n.value : 50, 10) || 50;
      var ok = rows.filter(function (r) { return (!q || r.dataset.q === q) && (!g || r.dataset.g === g) && s.every(function (w) { return r.dataset.s.indexOf(w) > -1; }); });
      var pages = Math.max(1, Math.ceil(ok.length / per)); if (!keep) page = 1; page = Math.min(Math.max(1, page), pages);
      rows.forEach(function (r) { r.hidden = true; }); ok.slice((page - 1) * per, page * per).forEach(function (r) { r.hidden = false; });
      c.textContent = ok.length ? ((page - 1) * per + 1) + " to " + Math.min(page * per, ok.length) + " of " + ok.length : "0 of " + rows.length;
      if (empty) empty.hidden = ok.length > 0; t.hidden = ok.length === 0;
      if (pager) {
        pager.hidden = pages < 2; $(".pg", pager).textContent = "Page " + page + " of " + pages;
        $(".prev", pager).disabled = page < 2; $(".next", pager).disabled = page >= pages;
      }
      var u = new URLSearchParams();
      ["s", "q", "g"].forEach(function (k) { if (f.elements[k] && f.elements[k].value) u.set(k, f.elements[k].value); });
      if (per !== 50) u.set("n", per); if (page > 1) u.set("p", page); if (sortCol > -1) { u.set("o", sortCol); if (sortDir < 0) u.set("d", "desc"); }
      var qs = u.toString(); history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
      var cl = $(".clear", f); if (cl) cl.hidden = !(f.elements.s.value || q || g);
    }
    ths.forEach(function (th, i) {
      th.tabIndex = 0;
      function go() { sortBy(i, sortCol === i ? -sortDir : 1); run(); }
      th.addEventListener("click", go); th.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
    });
    if (p.get("o") && ths[+p.get("o")]) sortBy(+p.get("o"), p.get("d") === "desc" ? -1 : 1);
    function clear() { ["s", "q", "g"].forEach(function (k) { if (f.elements[k]) f.elements[k].value = ""; }); run(); f.elements.s.focus(); }
    f.addEventListener("input", function () { run(); }); f.addEventListener("submit", function (e) { e.preventDefault(); });
    $$(".clear", f).concat(empty ? $$(".clear", empty) : []).forEach(function (x) { x.addEventListener("click", clear); });
    if (pager) {
      $(".prev", pager).addEventListener("click", function () { page--; run(true); t.scrollIntoView(); });
      $(".next", pager).addEventListener("click", function () { page++; run(true); t.scrollIntoView(); });
    }
    run(true);
  });

  // reader
  var ml = $(".merline[data-reader]"), tk = $(".toks[data-reader]");
  if (ml && tk) {
    var size = 0;
    $$(".tool.sz").forEach(function (x) { x.addEventListener("click", function () { size = Math.max(-2, Math.min(4, size + (+x.dataset.sz))); ml.style.fontSize = (28 + size * 4) + "px"; }); });
    var cp = $(".tool.copy");
    if (cp) cp.addEventListener("click", function () {
      var done = function () { cp.textContent = "Copied"; setTimeout(function () { cp.textContent = "Copy transliteration"; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(cp.dataset.copy).then(done);
    });
    var dn = $(".tool.dense");
    if (dn) dn.addEventListener("click", function () { var o = tk.classList.toggle("dense"); dn.setAttribute("aria-pressed", o); });
    var more = $(".more");
    if (more) {
      function updateClamp() {
        more.hidden = ml.classList.contains("clamp") && ml.scrollHeight <= ml.clientHeight + 4;
      }
      updateClamp();
      if (document.fonts) document.fonts.ready.then(updateClamp);
      if (window.ResizeObserver) new ResizeObserver(updateClamp).observe(ml);
      more.addEventListener("click", function () { var o = ml.classList.toggle("clamp"); more.textContent = o ? "Show full inscription" : "Show less"; more.setAttribute("aria-expanded", !o); });
    }
    var spans = {}; $$("span[data-i]", ml).forEach(function (s) { spans[s.dataset.i] = s; });
    function hl(e, on) { var a = e.target.closest(".tk"); if (a && spans[a.dataset.i]) spans[a.dataset.i].classList.toggle("on", on); }
    tk.addEventListener("mouseover", function (e) { hl(e, true); }); tk.addEventListener("mouseout", function (e) { hl(e, false); });
    tk.addEventListener("focusin", function (e) { hl(e, true); }); tk.addEventListener("focusout", function (e) { hl(e, false); });
    ml.addEventListener("click", function (e) { var s = e.target.closest("span[data-i]"), a = s && document.getElementById("w" + s.dataset.i); if (a) { a.scrollIntoView({ block: "center" }); a.focus(); } });
  }

  // findings: open the claim named in the address
  function openHash() { var d = location.hash && document.getElementById(location.hash.slice(1)); if (d && d.tagName === "DETAILS") d.open = true; }
  window.addEventListener("hashchange", openHash); openHash();

  // contribute: role picker
  var roles = $$(".role");
  roles.forEach(function (r) {
    r.addEventListener("click", function () {
      roles.forEach(function (x) { x.setAttribute("aria-selected", x === r); });
      $$(".rolep").forEach(function (pn) { pn.hidden = pn.id !== r.getAttribute("aria-controls"); });
    });
  });

  // task board
  var tf = $("form.tfilter");
  if (tf) {
    var tasks = $$(".task"), state = "open", tc = $(".count", tf);
    function trun() {
      var s = (tf.elements.s.value || "").toLowerCase().trim(), m = tf.elements.m.value, k = 0;
      tasks.forEach(function (x) { var ok = x.dataset.st === state && (!m || x.dataset.m === m) && (!s || x.dataset.s.indexOf(s) > -1); x.hidden = !ok; if (ok) k++; });
      tc.textContent = k + " task" + (k === 1 ? "" : "s"); var e = document.getElementById("tasks-empty"); if (e) e.hidden = k > 0;
    }
    $$(".tabs .tool", tf).forEach(function (x) { x.addEventListener("click", function () { state = x.dataset.st; $$(".tabs .tool", tf).forEach(function (y) { y.setAttribute("aria-pressed", y === x); }); trun(); }); });
    tf.addEventListener("input", trun); tf.addEventListener("submit", function (e) { e.preventDefault(); }); trun();
  }
})();
