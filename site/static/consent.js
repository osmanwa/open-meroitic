// Visit counting with Google Analytics, loaded only after the visitor agrees.
// Nothing is requested from Google before that. The choice is kept in localStorage under "consent".
(function () {
  var me = document.currentScript, id = me && me.getAttribute("data-ga");
  if (!id) return;
  var loaded = false, box = null;
  function get() { try { return localStorage.getItem("consent"); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem("consent", v); } catch (e) {} }
  function load() {
    window["ga-disable-" + id] = false;
    if (loaded) return; loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date()); window.gtag("config", id);
    var g = document.createElement("script"); g.async = true;
    g.src = "https://www.googletagmanager.com/gtag/js?id=" + id; document.head.appendChild(g);
  }
  function stop() {
    window["ga-disable-" + id] = true;
    var host = location.hostname, doms = ["", host, "." + host, "." + host.split(".").slice(-2).join(".")];
    document.cookie.split(";").forEach(function (c) {
      var n = c.split("=")[0].trim();
      if (n.indexOf("_ga") !== 0) return;
      doms.forEach(function (d) { document.cookie = n + "=; Max-Age=0; path=/" + (d ? "; domain=" + d : ""); });
    });
  }
  function close() { if (box) { box.parentNode.removeChild(box); box = null; } }
  function choose(v) { set(v); if (v === "yes") load(); else stop(); close(); }
  function btn(label, v) {
    var b = document.createElement("button"); b.type = "button"; b.textContent = label;
    b.addEventListener("click", function () { choose(v); }); return b;
  }
  function show(focus) {
    if (box) { if (focus) box.querySelector("button").focus(); return; }
    box = document.createElement("div"); box.className = "consent";
    box.setAttribute("role", "region"); box.setAttribute("aria-label", "Cookies");
    var p = document.createElement("p");
    p.textContent = "May this site count your visit with Google Analytics? It sets cookies and sends the page, referring site, rough location and device type to Google. The site works the same if you decline.";
    var d = document.createElement("div"); d.appendChild(btn("Decline", "no")); d.appendChild(btn("Accept", "yes"));
    box.appendChild(p); box.appendChild(d); document.body.appendChild(box);
    if (focus) d.firstChild.focus();
  }
  var c = get();
  if (c === "yes") load();
  function ready() {
    if (c !== "yes" && c !== "no") show(false);
    Array.prototype.forEach.call(document.querySelectorAll(".ck"), function (x) {
      x.addEventListener("click", function () { show(true); });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready); else ready();
})();
