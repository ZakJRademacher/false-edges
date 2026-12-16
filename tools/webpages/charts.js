(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent);
  var css = getComputedStyle(document.documentElement);
  function v(name) { return css.getPropertyValue(name).trim(); }
  var MS = D.multipliers || [], has = function (id) { return document.getElementById(id); };
  function at(rule, k) {                       // linear between the stored cost multipliers
    var i = 0;
    while (i < MS.length - 2 && k > MS[i + 1]) i++;
    var a = rule.at[String(MS[i])], b = rule.at[String(MS[i + 1])], t = (k - MS[i]) / (MS[i + 1] - MS[i]);
    t = Math.max(0, Math.min(1, t));
    function mix(key) { return a[key] + (b[key] - a[key]) * t; }
    return {mean: mix("mean"), low: mix("low"), high: mix("high"), n: a.n, won: mix("won")};
  }
  var lo = Infinity, hi = -Infinity;
  (D.options || []).forEach(function (r) { MS.forEach(function (k) { var s = r.at[String(k)]; lo = Math.min(lo, s.low); hi = Math.max(hi, s.high); }); });
  lo = Math.floor(lo * 10) / 10; hi = Math.ceil(hi * 10) / 10;
  function f3(x) { return (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(3); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }

  var svg = document.getElementById("forest"), wrap = document.getElementById("forest-wrap"), tip = wrap && wrap.querySelector(".tip");
  var slider = document.getElementById("cost"), out = document.getElementById("cost-out"), measuredBtn = document.getElementById("measured");
  var mode = "uniform";

  function kFor(rule) { return mode === "measured" ? (rule.measured == null ? 1 : rule.measured) : +slider.value; }

  function redraw(el, s) {                     // keeps a keyboard reader's place when the chart is drawn again
    var on = document.activeElement, i = on && el.contains(on) ? on.getAttribute("data-i") : null;
    el.innerHTML = s;
    if (i !== null) setTimeout(function () { var g = el.querySelector('g.row[data-i="' + i + '"]'); if (g) g.focus({preventScroll: true}); }, 0);
  }

  function drawForest() {
    var W = Math.max(260, wrap.clientWidth), narrow = W < 640;
    var L = narrow ? 12 : 330, R = W - 14, rowH = narrow ? 54 : 40, y = 6, s = "";
    function x(val) { return L + (Math.max(lo, Math.min(hi, val)) - lo) / (hi - lo) * (R - L); }
    var rows = [];
    Object.keys(D.groups).forEach(function (g) {
      var gt = D.groups[g][0].toUpperCase(), gd = D.groups[g][1];
      if (narrow) {
        s += '<text x="0" y="' + (y + 14) + '" font-size="12" font-weight="700" letter-spacing=".04em" fill="' + v("--accent") + '">' + esc(gt) + "</text>";
        s += '<text x="0" y="' + (y + 30) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(gd) + "</text>";
        y += 40;
      } else {
        s += '<text x="0" y="' + (y + 14) + '" font-size="12" font-weight="700" letter-spacing=".04em" fill="' + v("--accent") + '">' + esc(gt) + ' <tspan font-weight="400" letter-spacing="0" fill="' + v("--sub") + '">' + esc(gd) + "</tspan></text>";
        y += 24;
      }
      D.options.filter(function (r) { return r.group === g; }).forEach(function (r) { rows.push([y, r]); y += rowH; });
      y += 8;
    });
    var top = 2, bot = y;
    for (var t = Math.ceil(lo * 10) / 10; t <= hi + 1e-9; t += 0.1) {
      var tv = Math.round(t * 10) / 10;
      if (Math.abs(tv) < 1e-9) continue;
      s += '<line x1="' + x(tv) + '" x2="' + x(tv) + '" y1="' + top + '" y2="' + bot + '" stroke="' + v("--grid") + '" stroke-dasharray="2,4"/>';
      s += '<text x="' + x(tv) + '" y="' + (bot + 16) + '" text-anchor="middle" font-size="11" fill="' + v("--sub") + '">' + (tv > 0 ? "+" : "−") + Math.abs(tv).toFixed(1) + "</text>";
    }
    s += '<line x1="' + x(0) + '" x2="' + x(0) + '" y1="' + top + '" y2="' + bot + '" stroke="' + v("--zero") + '" stroke-width="1.5"/>';
    s += '<text x="' + x(0) + '" y="' + (bot + 16) + '" text-anchor="middle" font-size="11" font-weight="600" fill="' + v("--ink") + '">0</text>';
    s += '<text x="' + L + '" y="' + (bot + 34) + '" font-size="12" fill="' + v("--sub") + '">◄ loses money</text>';
    s += '<text x="' + R + '" y="' + (bot + 34) + '" text-anchor="end" font-size="12" fill="' + v("--sub") + '">makes money ►</text>';
    rows.forEach(function (row, i) {
      var yy = row[0], r = row[1], st = at(r, kFor(r)), cy = narrow ? yy + 36 : yy + 12;
      var col = st.mean > 0 ? v("--gain") : v("--loss");
      s += '<g class="row" data-i="' + i + '" tabindex="0" role="listitem" aria-label="' + esc(r.name + ": " + f3(st.mean) + ", range " + f3(st.low) + " to " + f3(st.high)) + '">';
      s += '<rect x="0" y="' + (yy - 4) + '" width="' + W + '" height="' + rowH + '" fill="transparent"/>';
      s += '<text x="0" y="' + (yy + 10) + '" font-size="14" font-family="Georgia,serif" fill="' + v("--ink") + '">' + esc(r.name) + "</text>";
      s += '<text x="0" y="' + (yy + 26) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(narrow ? "" : r.desc) + "</text>";
      s += '<line x1="' + x(st.low) + '" x2="' + x(st.high) + '" y1="' + cy + '" y2="' + cy + '" stroke="' + v("--range") + '" stroke-width="2.5" stroke-linecap="round"/>';
      s += '<circle class="dot" cx="' + x(st.mean) + '" cy="' + cy + '" r="6" fill="' + col + '" stroke="' + v("--paper") + '" stroke-width="2"/>';
      s += "</g>";
    });
    svg.setAttribute("viewBox", "0 0 " + W + " " + (bot + 42));
    svg.setAttribute("width", W); svg.setAttribute("height", bot + 42);
    redraw(svg, s);
    svg.querySelectorAll("g.row").forEach(function (g) {
      var r = rows[+g.dataset.i][1];
      function show(ev) {
        var st = at(r, kFor(r));
        tip.innerHTML = "<b>" + esc(r.name) + "</b><br>" + esc(r.fund) + " " + r.period[0].slice(0, 4) + "–" + r.period[1].slice(0, 4) +
          ", " + st.n.toLocaleString() + " trades, " + Math.round(st.won * 100) + "% won<br>Average " + f3(st.mean) + " a $1 risked<br>95% range " + f3(st.low) + " to " + f3(st.high);
        var box = wrap.getBoundingClientRect(), gy = g.getBoundingClientRect();
        var px = ev && ev.clientX ? ev.clientX - box.left + 14 : 40;
        tip.style.left = Math.min(px, box.width - 290) + "px";
        tip.style.top = (gy.bottom - box.top + 4) + "px";
        tip.style.opacity = 1;
      }
      g.addEventListener("pointermove", show); g.addEventListener("focus", function () { show(null); });
      g.addEventListener("pointerleave", function () { tip.style.opacity = 0; }); g.addEventListener("blur", function () { tip.style.opacity = 0; });
    });
  }

  function label() {
    if (mode === "measured") { out.textContent = "spreads measured 10 Dec 2026"; return; }
    var k = +slider.value;
    out.textContent = k === 1 ? "as assumed in each test" : k === 0 ? "zero (free trading)" : k.toFixed(2) + "× the assumed cost";
  }
  if (slider) {
    slider.addEventListener("input", function () { mode = "uniform"; label(); drawForest(); });
    measuredBtn.addEventListener("click", function () { mode = "measured"; label(); drawForest(); });
  }

  function drawStory() {
    var st = document.getElementById("story"), W = Math.max(260, st.parentNode.clientWidth), narrow = W < 640;
    var L = narrow ? 12 : 330, R = W - 60, rowH = narrow ? 54 : 46, slo = -0.1, shi = 0.25, s = "";
    function x(val) { return L + (Math.max(slo, Math.min(shi, val)) - slo) / (shi - slo) * (R - L); }
    var n = D.story.length, bot = n * rowH + 4;
    s += '<line x1="' + x(0) + '" x2="' + x(0) + '" y1="0" y2="' + bot + '" stroke="' + v("--zero") + '" stroke-width="1.5"/>';
    var prev = null;
    D.story.forEach(function (p, i) {
      var yy = i * rowH + 6, cy = narrow ? yy + 36 : yy + 14, col = p.mean > 0 ? v("--gain") : v("--loss");
      s += '<text x="0" y="' + (yy + 12) + '" font-size="14" font-family="Georgia,serif" fill="' + v("--ink") + '">' + (i + 1) + ". " + esc(p.label) + "</text>";
      if (!narrow) s += '<text x="0" y="' + (yy + 29) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(p.note) + "</text>";
      if (prev) s += '<line x1="' + x(prev[0]) + '" y1="' + prev[1] + '" x2="' + x(p.mean) + '" y2="' + cy + '" stroke="' + v("--accent") + '" stroke-dasharray="3,3"/>';
      s += '<line x1="' + x(p.low) + '" x2="' + x(p.high) + '" y1="' + cy + '" y2="' + cy + '" stroke="' + v("--range") + '" stroke-width="2.5" stroke-linecap="round"/>';
      s += '<circle cx="' + x(p.mean) + '" cy="' + cy + '" r="6" fill="' + col + '" stroke="' + v("--paper") + '" stroke-width="2"><title>' + esc(p.label + ": " + f3(p.mean) + " (" + f3(p.low) + " to " + f3(p.high) + "), " + p.n + " trades") + "</title></circle>";
      s += '<text x="' + (x(p.high) + 8) + '" y="' + (cy + 4) + '" font-size="12" font-weight="600" fill="' + v("--ink") + '">' + f3(p.mean) + "</text>";
      prev = [p.mean, cy];
    });
    st.setAttribute("viewBox", "0 0 " + W + " " + bot); st.setAttribute("width", W); st.setAttribute("height", bot);
    st.innerHTML = s;
  }

  // The two stock charts share one row layout: a label on the left (above, on a phone) and marks on the right.
  function rowChart(id, groups, o) {
    var el = document.getElementById(id), box = el.parentNode, pop = box.querySelector(".tip");
    var W = Math.max(260, box.clientWidth), narrow = W < 640, L = narrow ? 12 : 330, R = W - 14, rowH = narrow ? 54 : 40, y = 6, s = "", rows = [];
    function x(val) { return L + (val - o.lo) / (o.hi - o.lo) * (R - L); }
    groups.forEach(function (g) {
      if (g.title) { s += '<text x="0" y="' + (y + 14) + '" font-size="12" font-weight="700" letter-spacing=".04em" fill="' + v("--accent") + '">' + esc(g.title.toUpperCase()) + "</text>"; y += 24; }
      g.rows.forEach(function (r) { rows.push([y, r]); y += rowH; });
      y += g.title ? 8 : 0;
    });
    for (var t = o.lo; t <= o.hi + 1e-9; t += o.step) {
      var zero = Math.abs(t) < 1e-9;
      s += '<line x1="' + x(t) + '" x2="' + x(t) + '" y1="2" y2="' + y + '" stroke="' + v(zero ? "--zero" : "--grid") + '"' + (zero ? ' stroke-width="1.5"' : ' stroke-dasharray="2,4"') + "/>";
      s += '<text x="' + x(t) + '" y="' + (y + 16) + '" text-anchor="' + (zero && o.lo === 0 ? "start" : t > o.hi - 1e-9 ? "end" : "middle") + '" font-size="11" fill="' + v(zero ? "--ink" : "--sub") + '">' + o.tick(Math.round(t * 100)) + "</text>";
    }
    s += '<text x="' + L + '" y="' + (y + 34) + '" font-size="12" fill="' + v("--sub") + '">' + o.left + '</text><text x="' + R + '" y="' + (y + 34) + '" text-anchor="end" font-size="12" fill="' + v("--sub") + '">' + o.right + "</text>";
    function dot(val, cy, col, hollow) {
      return '<circle class="dot" cx="' + x(val) + '" cy="' + cy + '" r="' + (hollow ? 5 : 6) + '" fill="' + (hollow ? v("--paper") : col) + '" stroke="' + (hollow ? v("--ink") : v("--paper")) + '" stroke-width="2"/>';
    }
    function bar(a, b, cy) { return '<line x1="' + x(a) + '" x2="' + x(b) + '" y1="' + cy + '" y2="' + cy + '" stroke="' + v("--range") + '" stroke-width="2.5" stroke-linecap="round"/>'; }
    rows.forEach(function (row, i) {
      var yy = row[0], r = row[1], cy = narrow ? yy + 32 : yy + 12, tipText = o.tip(r);
      s += '<g class="row" data-i="' + i + '" tabindex="0" role="listitem" aria-label="' + esc(tipText.replace(/<br>/g, ". ").replace(/<[^>]+>/g, "")) + '">';
      s += '<rect x="0" y="' + (yy - 4) + '" width="' + W + '" height="' + rowH + '" fill="transparent"/>';
      s += '<text x="0" y="' + (yy + 10) + '" font-size="14" font-family="Georgia,serif" fill="' + v("--ink") + '">' + esc(r.name) + "</text>";
      if (!narrow) s += '<text x="0" y="' + (yy + 26) + '" font-size="11.5" fill="' + v("--sub") + '">' + esc(r.desc) + "</text>";
      s += o.marks(r, cy, dot, bar) + "</g>";
    });
    el.setAttribute("viewBox", "0 0 " + W + " " + (y + 42)); el.setAttribute("width", W); el.setAttribute("height", y + 42);
    redraw(el, s);
    el.querySelectorAll("g.row").forEach(function (g) {
      function show(ev) {
        pop.innerHTML = o.tip(rows[+g.dataset.i][1]);
        var b = box.getBoundingClientRect(), gy = g.getBoundingClientRect();
        pop.style.left = Math.max(0, Math.min(ev && ev.clientX ? ev.clientX - b.left + 14 : 40, b.width - 290)) + "px";
        pop.style.top = (gy.bottom - b.top + 4) + "px"; pop.style.opacity = 1;
      }
      function hide() { pop.style.opacity = 0; }
      g.addEventListener("pointermove", show); g.addEventListener("focus", function () { show(null); });
      g.addEventListener("pointerleave", hide); g.addEventListener("blur", hide);
    });
  }
  var S = D.stocks || {one_stock: []}, solo = {};
  S.one_stock.forEach(function (o) { solo[o.rule] = o; });
  function p1(x) { return (x >= 0 ? "+" : "−") + Math.abs(x * 100).toFixed(1); }
  function p0(x) { return Math.round(x * 100) + "%"; }
  function years(r) { return r.period[0].slice(0, 4) + "–" + r.period[1].slice(0, 4); }
  // Both charts of rules against an index; the hollow dot is the rule without its best stock, or its second test.
  function drawRules(id, names, step, hollow, says) {
    var all = [], groups = names.map(function (g) { return {title: S.groups[g], rows: S.rules.filter(function (r) { return r.group === g; })}; });
    groups.forEach(function (g) { g.rows.forEach(function (r) { all.push(r.low, r.high); if (hollow(r) != null) all.push(hollow(r)); }); });
    rowChart(id, groups, {
      lo: Math.floor(Math.min.apply(null, all) / step) * step, hi: Math.ceil(Math.max.apply(null, all) / step) * step, step: step,
      left: "◄ behind the index", right: "ahead of the index ►", tick: function (t) { return t === 0 ? "0" : (t > 0 ? "+" : "−") + Math.abs(t); },
      marks: function (r, cy, dot, bar) {
        return bar(r.low, r.high, cy) + (hollow(r) != null ? dot(hollow(r), cy, null, true) : "") + dot(r.mean, cy, v(r.mean > 0 ? "--gain" : "--loss"));
      },
      tip: function (r) {
        return "<b>" + esc(r.name) + "</b><br>" + years(r) + ", against " + esc(r.market === "SPY" ? "SPY" : "the " + r.market.replace(/^Foreign/, "foreign")) + "<br>" + p1(r.mean) + " points a year<br>95% range " + p1(r.low) + " to " + p1(r.high) +
          "<br>Grew " + (r.per_year * 100).toFixed(1) + "% a year, the index " + (r.market_per_year * 100).toFixed(1) + "%" +
          says(r) + "<br>Worst fall " + p0(r.worst_drop) + ", the index " + p0(r.market_worst_drop);
      }});
  }
  function without(r) { return solo[r.id] ? solo[r.id].without : null; }
  function again(r) { return S.second_tests[r.id] ? S.second_tests[r.id].mean : null; }
  function drawStocks() {
    drawRules("stocks", Object.keys(S.groups).filter(function (g) { return S.textbook.indexOf(g) < 0; }), 0.1, without,
      function (r) { return solo[r.id] ? "<br>Without " + esc(solo[r.id].stock) + ": " + p1(solo[r.id].without) : ""; });
    drawRules("textbook", S.textbook, 0.05, again,
      function (r) { return S.second_tests[r.id] ? "<br>Second test, from " + S.second_tests[r.id].from.slice(0, 4) + ": " + p1(again(r)) : ""; });
  }
  function drawFalls() {
    var kinds = D.falls ? [[null, null]] : [["Trend rules, mixes and calm stocks", null], [S.groups.timing, "timing"], [S.groups.options, "options"]];
    function kind(r) { if (D.falls) return null; var m = S.rules.filter(function (x) { return x.id === r.id; })[0]; return m && (m.group === "timing" || m.group === "options") ? m.group : null; }
    rowChart("falls", kinds.map(function (k) { return {title: k[0], rows: (D.falls || S.softeners).filter(function (r) { return kind(r) === k[1]; })}; }), {
      lo: 0, hi: 0.9, step: 0.1, left: "◄ smaller worst fall", right: "bigger worst fall ►", tick: function (t) { return t + "%"; },
      marks: function (r, cy, dot, bar) {
        return bar(r.worst_drop, r.market_worst_drop, cy) + dot(r.market_worst_drop, cy, v("--range")) + dot(r.worst_drop, cy, v(r.verdict === "does its job" ? "--gain" : "--loss"));
      },
      tip: function (r) {
        return "<b>" + esc(r.name) + "</b><br>" + years(r) + "<br>Worst fall " + p0(r.worst_drop) + ", the market " + p0(r.market_worst_drop) + "<br>Return " + (r.per_year * 100).toFixed(1) + "% a year, the market " + (r.market_per_year * 100).toFixed(1) + "%";
      }});
  }

  // One dot for each rule, a row for each family.
  function drawDots() {
    var el = has("dots"), box = el.parentNode, pop = box.querySelector(".tip"), W = Math.max(260, box.clientWidth), narrow = W < 640;
    var L = narrow ? 8 : 300, gap = 17, per = Math.floor((W - L) / gap), y = 4, s = "", all = [];
    var paint = {"cleared the bar": "--gain", "reliably worse": "--loss", "can't tell": "--range"};
    Object.keys(D.families).forEach(function (f) {
      var rows = D.rules.filter(function (r) { return r.family === f; }), order = ["cleared the bar", "reliably worse", "can't tell", "not judged"];
      rows.sort(function (a, b) { return order.indexOf(a.verdict) - order.indexOf(b.verdict); });
      var top = narrow ? y + 22 : y, n = order.map(function (o) { return rows.filter(function (r) { return r.verdict === o; }).length + " " + o; }).join(", ");
      s += '<g role="listitem" aria-label="' + esc(D.families[f] + ": " + rows.length + " rules; " + n) + '"><text x="0" y="' + (y + 13) + '" font-size="14" font-family="Georgia,serif" fill="' + v("--ink") + '">' + esc(D.families[f]) + ' <tspan fill="' + v("--sub") + '" font-size="12">' + rows.length + "</tspan></text>";
      rows.forEach(function (r, i) {
        var c = paint[r.verdict];
        s += '<circle class="dot" data-i="' + all.length + '" cx="' + (L + gap / 2 + (i % per) * gap) + '" cy="' + (top + 9 + Math.floor(i / per) * gap) + '" r="6" fill="' + (c ? v(c) : v("--paper")) + '" stroke="' + v(c || "--range") + '" stroke-width="' + (c ? 0 : 2) + '"/>';
        all.push(r);
      });
      s += "</g>";
      y = top + Math.ceil(rows.length / per) * gap + 14;
    });
    el.setAttribute("viewBox", "0 0 " + W + " " + y); el.setAttribute("width", W); el.setAttribute("height", y); el.innerHTML = s;
    var at = 0;
    function show(i, px, py) {
      var r = all[i];
      pop.innerHTML = "<b>" + esc(r.name) + "</b><br>" + esc(r.verdict) + (r.why ? "<br>" + esc(r.why) : "");
      pop.style.left = Math.max(0, Math.min(px + 12, box.clientWidth - 290)) + "px"; pop.style.top = (py + 14) + "px"; pop.style.opacity = 1;
    }
    function mark(on) { var c = el.querySelector('[data-i="' + at + '"]'); c.setAttribute("r", on ? 8 : 6); if (on) show(at, +c.getAttribute("cx"), +c.getAttribute("cy")); }
    el.onpointermove = function (ev) {
      var i = ev.target.getAttribute("data-i"), b = box.getBoundingClientRect();
      if (i === null) pop.style.opacity = 0; else show(+i, ev.clientX - b.left, ev.clientY - b.top);
    };
    el.onpointerleave = function () { pop.style.opacity = 0; };
    el.onfocus = function () { mark(true); };
    el.onblur = function () { mark(false); pop.style.opacity = 0; };
    el.onkeydown = function (ev) {
      var d = {ArrowRight: 1, ArrowLeft: -1}[ev.key]; if (!d) return;
      ev.preventDefault(); mark(false); at = Math.max(0, Math.min(all.length - 1, at + d)); mark(true);
    };
  }
  // Every rule measured against an index, worst average to best, on one scale.
  function drawAgainst() {
    var el = has("against"), box = el.parentNode, pop = box.querySelector(".tip"), W = Math.max(260, box.clientWidth), rowH = 6, top = 6;
    var rows = D.rules.filter(function (r) { return r.unit === D.yearly && r.mean !== null; }).sort(function (a, b) { return b.mean - a.mean; });
    var a = Math.floor(Math.min.apply(null, rows.map(function (r) { return r.low; })) * 10) / 10, b = Math.ceil(Math.max.apply(null, rows.map(function (r) { return r.high; })) * 10) / 10;
    var bot = top + rows.length * rowH + 4, s = "";
    function x(t) { return 8 + (t - a) / (b - a) * (W - 16); }
    for (var i = Math.round(a * 10); i <= Math.round(b * 10); i++) {
      if (W < 640 && i % 2) continue;
      s += '<line x1="' + x(i / 10) + '" x2="' + x(i / 10) + '" y1="0" y2="' + bot + '" stroke="' + v(i ? "--grid" : "--zero") + '"' + (i ? ' stroke-dasharray="2,4"' : ' stroke-width="1.5"') + "/>";
      s += '<text x="' + x(i / 10) + '" y="' + (bot + 15) + '" text-anchor="' + (i === Math.round(a * 10) ? "start" : i === Math.round(b * 10) ? "end" : "middle") + '" font-size="11" fill="' + v(i ? "--sub" : "--ink") + '">' + (i > 0 ? "+" : i < 0 ? "\u2212" : "") + Math.abs(i * 10) + "</text>";
    }
    rows.forEach(function (r, i) {
      var y = top + i * rowH + rowH / 2, c = v(r.low > 0 ? "--gain" : r.high < 0 ? "--loss" : "--range");
      s += '<line x1="' + x(r.low) + '" x2="' + x(r.high) + '" y1="' + y + '" y2="' + y + '" stroke="' + c + '" stroke-width="2"/><circle class="dot" cx="' + x(r.mean) + '" cy="' + y + '" r="2.6" fill="' + (r.low > 0 || r.high < 0 ? c : v("--ink")) + '"/>';
    });
    s += '<text x="8" y="' + (bot + 33) + '" font-size="12" fill="' + v("--sub") + '">\u25C4 behind the index</text><text x="' + (W - 8) + '" y="' + (bot + 33) + '" text-anchor="end" font-size="12" fill="' + v("--sub") + '">ahead of the index \u25BA</text>';
    el.setAttribute("viewBox", "0 0 " + W + " " + (bot + 40)); el.setAttribute("width", W); el.setAttribute("height", bot + 40); el.innerHTML = s;
    function show(i, px) {
      var r = rows[Math.max(0, Math.min(rows.length - 1, i))];
      pop.innerHTML = "<b>" + esc(r.name) + "</b><br>" + r.years[0].slice(0, 4) + "\u2013" + r.years[1].slice(0, 4) + "<br>" + p1(r.mean) + " points a year<br>95% range " + p1(r.low) + " to " + p1(r.high) + "<br>" + esc(r.verdict);
      pop.style.left = Math.max(0, Math.min(px, W - 290)) + "px"; pop.style.top = (top + i * rowH + 12) + "px"; pop.style.opacity = 1;
    }
    var at = 0;
    el.onpointermove = function (ev) { var q = el.getBoundingClientRect(); show(Math.floor((ev.clientY - q.top - top) / rowH), ev.clientX - q.left + 14); };
    el.onpointerleave = el.onblur = function () { pop.style.opacity = 0; };
    el.onfocus = function () { show(at, 40); };
    el.onkeydown = function (ev) {
      var d = {ArrowDown: 1, ArrowUp: -1}[ev.key]; if (!d) return;
      ev.preventDefault(); at = Math.max(0, Math.min(rows.length - 1, at + d)); show(at, 40);
    };
  }
  function wireTable() {
    var t = has("rules"), body = t.tBodies[0], rows = [].slice.call(body.rows), q = has("q"), fam = has("fam"), ver = has("ver"), n = has("shown");
    function filter() {
      var words = q.value.toLowerCase().split(/\s+/), k = 0;
      rows.forEach(function (r) {
        var text = r.textContent.toLowerCase(), ok = words.every(function (w) { return text.indexOf(w) >= 0; }) && (!fam.value || r.dataset.f === fam.value) && (!ver.value || r.dataset.v === ver.value);
        r.hidden = !ok; k += ok;
      });
      n.textContent = k + " of " + rows.length + " rules";
    }
    [q, fam, ver].forEach(function (e) { e.addEventListener("input", filter); });
    [].forEach.call(t.tHead.rows[0].cells, function (th, c) {
      var b = th.querySelector("button"); if (!b) return;
      b.addEventListener("click", function () {
        var up = th.getAttribute("aria-sort") !== "ascending";
        [].forEach.call(t.tHead.rows[0].cells, function (o) { o.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", up ? "ascending" : "descending");
        function val(r) { var d = r.cells[c].dataset.s; return d === undefined ? r.cells[c].textContent : d === "" ? null : +d; }
        rows.sort(function (p, o) {
          var m = val(p), w = val(o);
          if (m === null || w === null) return (m === null) - (w === null);              // rules with no figure go last either way
          return (m > w ? 1 : m < w ? -1 : 0) * (up ? 1 : -1);
        }).forEach(function (r) { body.appendChild(r); });
      });
    });
    filter();
  }
  var DRAW = {forest: drawForest, story: drawStory, stocks: drawStocks, falls: drawFalls, dots: drawDots, against: drawAgainst};
  function drawAll() { Object.keys(DRAW).forEach(function (id) { if (has(id)) DRAW[id](); }); }
  if (slider) label();
  if (has("rules")) wireTable();
  drawAll();
  var t; window.addEventListener("resize", function () { clearTimeout(t); t = setTimeout(drawAll, 120); });
  if (window.matchMedia) window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () { css = getComputedStyle(document.documentElement); drawAll(); });
})();
