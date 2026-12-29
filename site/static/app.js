// Menu, table filter (kept in the address, so a search can be shared) and table sort. No dependencies.
(function () {
  var b = document.querySelector(".burger"), n = document.querySelector(".top nav");
  if (b) b.addEventListener("click", function () { var o = n.classList.toggle("open"); b.setAttribute("aria-expanded", o); });

  document.querySelectorAll("form.filter").forEach(function (f) {
    var t = document.getElementById(f.dataset.table), rows = Array.prototype.slice.call(t.tBodies[0].rows), c = f.querySelector(".count");
    var p = new URLSearchParams(location.search);
    ["s", "q", "g"].forEach(function (k) { if (f.elements[k] && p.get(k)) f.elements[k].value = p.get(k); });
    function run() {
      var s = (f.elements.s.value || "").toLowerCase().trim().split(/\s+/).filter(Boolean), q = f.elements.q ? f.elements.q.value : "", g = f.elements.g ? f.elements.g.value : "", k = 0;
      rows.forEach(function (r) {
        var ok = (!q || r.dataset.q === q) && (!g || r.dataset.g === g) && s.every(function (w) { return r.dataset.s.indexOf(w) > -1; });
        r.hidden = !ok; if (ok) k++;
      });
      c.textContent = k + " of " + rows.length;
      var u = new URLSearchParams();
      ["s", "q", "g"].forEach(function (k) { if (f.elements[k] && f.elements[k].value) u.set(k, f.elements[k].value); });
      var qs = u.toString(); history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
    }
    f.addEventListener("input", run); f.addEventListener("submit", function (e) { e.preventDefault(); }); run();
  });

  document.querySelectorAll("table.sortable").forEach(function (t) {
    Array.prototype.forEach.call(t.tHead.rows[0].cells, function (th, i) {
      th.tabIndex = 0;
      function sort() {
        var d = th.getAttribute("aria-sort") === "ascending" ? -1 : 1, b = t.tBodies[0], rows = Array.prototype.slice.call(b.rows);
        Array.prototype.forEach.call(t.tHead.rows[0].cells, function (x) { x.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", d === 1 ? "ascending" : "descending");
        var num = th.classList.contains("n");
        function v(r) { var c = r.cells[i]; return num ? parseFloat(c.dataset.v || c.textContent) || 0 : c.textContent.trim().toLowerCase(); }
        rows.sort(function (x, y) { var a = v(x), c = v(y); return (num ? a - c : a.localeCompare(c, undefined, { numeric: true })) * d; });
        rows.forEach(function (r) { b.appendChild(r); });
      }
      th.addEventListener("click", sort); th.addEventListener("keydown", function (e) { if (e.key === "Enter") sort(); });
    });
  });
})();
