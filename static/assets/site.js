(function () {
  "use strict";
  var index = null, loading = null;

  function load() {
    if (index) return Promise.resolve(index);
    if (!loading) {
      loading = fetch("/search-index.json").then(function (r) { return r.json(); })
        .then(function (d) { index = d; return d; })
        .catch(function () { index = []; return index; });
    }
    return loading;
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function find(q) {
    var words = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    return index.filter(function (a) {
      var hay = (a.t + " " + a.c + " " + a.d).toLowerCase();
      return words.every(function (w) { return hay.indexOf(w) !== -1; });
    });
  }

  // suggestions under the header search box
  var form = document.querySelector(".search");
  if (form) {
    var input = form.querySelector("input");
    var box = form.querySelector(".suggest");
    input.addEventListener("input", function () {
      var q = input.value.trim();
      if (q.length < 2) { box.hidden = true; return; }
      load().then(function () {
        var res = find(q).slice(0, 6);
        if (!res.length) { box.hidden = true; return; }
        box.innerHTML = res.map(function (a) {
          return '<a href="' + esc(a.u) + '">' + esc(a.t) + "</a>";
        }).join("");
        box.hidden = false;
      });
    });
    document.addEventListener("click", function (e) {
      if (!form.contains(e.target)) box.hidden = true;
    });
  }

  // search results page
  var out = document.getElementById("search-results");
  if (out) {
    var q = (new URLSearchParams(location.search).get("q") || "").trim();
    var status = document.getElementById("search-status");
    var box2 = document.querySelector(".search input");
    if (box2) box2.value = q;
    if (!q) return;
    load().then(function () {
      var res = find(q);
      status.textContent = res.length
        ? res.length + " article" + (res.length === 1 ? "" : "s") + ' found for "' + q + '"'
        : 'No article found for "' + q + '". Try a different word, for example "BISP", "result" or "visa".';
      out.innerHTML = res.map(function (a) {
        return '<article class="card"><a class="card-img" href="' + esc(a.u) + '" tabindex="-1" aria-hidden="true"><img src="' + esc(a.i) +
          '" alt="" width="600" height="315" loading="lazy"></a><div class="card-body"><span class="tag">' + esc(a.c) +
          '</span><h3><a href="' + esc(a.u) + '">' + esc(a.t) + '</a></h3><p class="meta">' + esc(a.dt) + " &middot; " + a.m +
          ' min read</p><p class="excerpt">' + esc(a.d) + "</p></div></article>";
      }).join("");
    });
  }
})();
