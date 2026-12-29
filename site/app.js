(() => {
  const D = window.DATA, E = D.epc;
  const BLUE = "#005eb8", LIGHT = "#b9cde6";
  const NS = "http://www.w3.org/2000/svg";
  const $ = (s) => document.querySelector(s);
  const fmt = (n) => (n == null ? "n/a" : Math.round(n).toLocaleString("en-GB"));
  const pct = (x, d = 1) => (x == null ? "n/a" : (x * 100).toFixed(d) + "%");

  function svg(tag, attrs = {}, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, attrs = {}, text) {
    const e = document.createElement(tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- tooltip ---------- */
  const tip = $("#tip");
  function showTip(ev, title, rows) {
    tip.replaceChildren();
    tip.appendChild(h("div", { class: "t" }, title));
    rows.forEach(([name, val, color]) => {
      const r = h("div", { class: "r" });
      const l = h("span");
      if (color) { const k = h("i"); k.style.borderColor = color; l.appendChild(k); }
      l.appendChild(document.createTextNode(name));
      r.appendChild(l); r.appendChild(h("b", {}, val));
      tip.appendChild(r);
    });
    tip.hidden = false;
    const w = tip.offsetWidth, hh = tip.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + w > innerWidth - 8) x = ev.clientX - w - 14;
    if (y + hh > innerHeight - 8) y = ev.clientY - hh - 14;
    tip.style.left = Math.max(8, x) + "px"; tip.style.top = Math.max(8, y) + "px";
  }
  const hideTip = () => { tip.hidden = true; };
  function attachTip(node, fn) {
    node.addEventListener("pointermove", (e) => fn(e));
    node.addEventListener("pointerleave", hideTip);
    node.addEventListener("focus", () => { const r = node.getBoundingClientRect(); fn({ clientX: r.left + r.width / 2, clientY: r.top }); });
    node.addEventListener("blur", hideTip);
  }

  const hasE = !!$("#epc-tiles");

  function nice(max) {
    const p = Math.pow(10, Math.floor(Math.log10(max))), f = max / p;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 4 ? 4 : f <= 8 ? 8 : 10) * p;
  }

  function hbar(host, rows, max, opts = {}) {
    // rows: {name, value, label, tip:[title, rows], mark}
    host.replaceChildren();
    rows.forEach((r) => {
      const row = h("div", { class: "hrow", tabindex: 0 });
      const n = h("span", { class: "n", title: r.name }, r.name);
      const bar = h("span", { class: "bar" });
      const b = h("b"); b.style.width = Math.max(0.5, (r.value / max) * 100) + "%"; if (r.color) b.style.background = r.color;
      bar.appendChild(b);
      if (r.mark != null) { const u = h("u"); u.style.left = (r.mark / max) * 100 + "%"; bar.appendChild(u); }
      row.append(n, bar, h("span", { class: "v" }, r.label));
      attachTip(row, (ev) => showTip(ev, r.tip[0], r.tip[1]));
      host.appendChild(row);
    });
  }

  /* ---------- energy certificates ---------- */
  const AGE_ORDER = ["Before 1900", "1900-1929", "1930-1949", "1950-1966", "1967-1975", "1976-1982", "1983-1990", "1991-1995", "1996-2002", "2003-2006", "2007 onwards", "Unknown"];
  const BANDS = "ABCDEFG".split("");
  const districts = Object.keys(E).filter((k) => k !== "NG").sort((a, b) => (+a.slice(2)) - (+b.slice(2)));
  const sel = $("#district-select") || h("select");
  [["NG", "All NG postcodes (29 districts)"], ...districts.map((d) => [d, d + " (" + E[d].las.split("; ").join(", ") + ")"])].forEach(([v, t]) => { const o = h("option", {}, t); o.value = v; sel.appendChild(o); });
  const ES = { d: "NG" };
  sel.addEventListener("change", () => { ES.d = sel.value; renderEpc(); });

  const shares = districts.map((d) => E[d].below / E[d].n);
  const sLo = Math.min(...shares), sHi = Math.max(...shares);
  if (hasE) { $(".ramp span:first-child").textContent = pct(sLo, 0); $(".ramp span:last-child").textContent = pct(sHi, 0); }
  const mix = (a, b, t) => a.map((c, i) => Math.round(c + (b[i] - c) * t));
  const ramp = (t) => "rgb(" + mix([219, 231, 245], [0, 58, 120], t).join(",") + ")";

  function drawMap() {
    const host = $("#map"); host.replaceChildren();
    const W = Math.max(300, host.clientWidth), H = Math.round(W * 0.82), P = 34;
    const lats = districts.map((d) => E[d].lat), lons = districts.map((d) => E[d].lon);
    const la0 = Math.min(...lats), la1 = Math.max(...lats), lo0 = Math.min(...lons), lo1 = Math.max(...lons);
    const k = Math.cos(((la0 + la1) / 2) * Math.PI / 180); // keep the shape true at this latitude
    const sx = (W - 2 * P) / ((lo1 - lo0) * k), sy = (H - 2 * P) / (la1 - la0), sc = Math.min(sx, sy);
    const ox = (W - (lo1 - lo0) * k * sc) / 2, oy = (H - (la1 - la0) * sc) / 2;
    const X = (lo) => ox + (lo - lo0) * k * sc, Y = (la) => H - oy - (la - la0) * sc;
    const maxN = Math.max(...districts.map((d) => E[d].n));
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": "District map" }, host);
    // circle size shrinks on narrow screens; overlapping circles are pushed apart
    const k2 = Math.min(1, W / 560);
    const P2 = districts.map((d) => ({ d, x: X(E[d].lon), y: Y(E[d].lat), r: (7 + 17 * Math.sqrt(E[d].n / maxN)) * k2 }));
    for (let it = 0; it < 300; it++) {
      for (let i = 0; i < P2.length; i++) for (let j = i + 1; j < P2.length; j++) {
        const a = P2[i], b = P2[j];
        let dx = b.x - a.x, dy = b.y - a.y, dist = Math.hypot(dx, dy) || 0.01;
        const gap = a.r + b.r + 1.5 - dist;
        if (gap <= 0) continue;
        dx *= gap / dist / 2; dy *= gap / dist / 2;
        a.x -= dx; a.y -= dy; b.x += dx; b.y += dy;
      }
      P2.forEach((p) => { p.x = Math.min(W - p.r - 2, Math.max(p.r + 2, p.x)); p.y = Math.min(H - p.r - 2, Math.max(p.r + 2, p.y)); });
    }
    const at = Object.fromEntries(P2.map((p) => [p.d, p]));
    [...districts].sort((a, b) => E[b].n - E[a].n).forEach((d) => {
      const e = E[d], { x, y, r } = at[d], sh = e.below / e.n;
      const c = svg("circle", { cx: x, cy: y, r, fill: ramp((sh - sLo) / (sHi - sLo || 1)), "fill-opacity": 0.92, tabindex: 0, role: "button", "aria-label": d + ", " + pct(sh) + " below band C", class: d === ES.d ? "sel" : "" }, s);
      const go = () => { ES.d = d; sel.value = d; renderEpc(); };
      c.addEventListener("click", go);
      c.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); go(); } });
      attachTip(c, (ev) => showTip(ev, d + " · " + e.las.split("; ").join(", "), [["Homes", fmt(e.n)], ["Below band C", pct(sh)], ["Est. yearly cost", e.cost ? "£" + fmt(e.cost) : "n/a"]]));
    });
    // label every circle that is big enough to hold its name
    P2.filter((p) => p.r >= 11).forEach(({ d, x, y }) => {
      const t = svg("text", { x, y: y + 3.5, "text-anchor": "middle", style: "font-size:8.5px;font-weight:600;fill:#fff;pointer-events:none" }, s);
      const sh = (E[d].below / E[d].n - sLo) / (sHi - sLo || 1);
      t.style.fill = sh > 0.45 ? "#fff" : "#16202b"; t.textContent = d;
    });
  }

  function renderEpc() {
    const e = E[ES.d], ng = E.NG;
    const tiles = $("#epc-tiles"); tiles.replaceChildren();
    [
      ["Homes with an EPC", fmt(e.n), ES.d === "NG" ? "29 districts" : e.las.split("; ").join(", ")],
      ["Below band C", pct(e.below / e.n), fmt(e.below) + " homes" + (ES.d === "NG" ? "" : "; NG " + pct(ng.below / ng.n))],
      ["Est. yearly energy cost", e.cost ? "£" + fmt(e.cost) : "n/a", "per home, Oct-Dec 2026 cap" + (ES.d === "NG" ? "" : "; NG £" + fmt(ng.cost))],
      ["Below-C homes that could reach C", pct(e.reach / e.below), "by the certificate's own estimate"],
    ].forEach(([k, v, d]) => { const x = h("div", { class: "tile" }); x.append(h("div", { class: "k" }, k), h("div", { class: "v" }, v), h("div", { class: "d" }, d)); tiles.appendChild(x); });
    drawMap(); bandChart(e); ageChart(e, ng); heatChart(e);
  }

  function bandChart(e) {
    const host = $("#band-chart"); host.replaceChildren();
    $("#band-sub").textContent = "Homes in each band (A best, G worst), " + (ES.d === "NG" ? "all NG" : ES.d);
    const W = Math.max(280, host.clientWidth), H = 190, L = 8, R = 8, T = 18, B = 24;
    const max = Math.max(...e.bands), bw = (W - L - R) / 7;
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "group", "aria-label": "Homes by energy band" }, host);
    BANDS.forEach((b, i) => {
      const v = e.bands[i], bh = (v / max) * (H - T - B), x = L + i * bw + bw * 0.2, w = bw * 0.6, y = H - B - bh;
      const r = svg("path", { d: `M${x} ${H - B}V${y + 4}Q${x} ${y} ${x + 4} ${y}H${x + w - 4}Q${x + w} ${y} ${x + w} ${y + 4}V${H - B}Z`, fill: i < 3 ? LIGHT : BLUE, tabindex: 0, "aria-label": `Band ${b}: ${fmt(v)} homes` }, s);
      attachTip(r, (ev) => showTip(ev, "Band " + b, [["Homes", fmt(v)], ["Share", pct(v / e.n)]]));
      const t = svg("text", { x: x + w / 2, y: H - 8, "text-anchor": "middle", class: "lbl" }, s); t.textContent = b;
      const lbl = svg("text", { x: x + w / 2, y: y - 5, "text-anchor": "middle", class: "lbl" }, s); lbl.textContent = pct(v / e.n, 0);
    });
  }

  function ageChart(e, ng) {
    const rows = AGE_ORDER.filter((a) => e.age[a] && e.age[a][0] >= 30).map((a) => {
      const [n, b] = e.age[a], g = ng.age[a];
      return { name: a, value: b / n, mark: g[1] / g[0], label: pct(b / n, 0), tip: [a, [["Homes", fmt(n)], ["Below band C", pct(b / n)], ["NG average for this age", pct(g[1] / g[0])]]] };
    });
    hbar($("#age-chart"), rows, 1);
  }

  function heatChart(e) {
    $("#heat-sub").textContent = "Share of homes by main heating system, " + (ES.d === "NG" ? "all NG" : ES.d);
    const rows = Object.entries(e.heat).slice(0, 8).map(([k, v]) => ({ name: k, value: v / e.n, label: pct(v / e.n, 1), tip: [k, [["Homes", fmt(v)], ["Share", pct(v / e.n, 2)]]] }));
    hbar($("#heat-chart"), rows, rows[0].value);
  }

  /* ---------- screenshots lightbox ---------- */
  const lb = $("#lightbox") || h("dialog"), lbi = lb.querySelector("img") || h("img");
  document.querySelectorAll(".shot").forEach((b) => b.addEventListener("click", () => { lbi.src = b.dataset.src; lbi.alt = b.dataset.alt; lb.showModal(); }));
  lb.addEventListener("click", (ev) => { if (ev.target === lb || ev.target.classList.contains("close")) lb.close(); });

  /* ---------- go ---------- */
  const all = () => { renderEpc(); };
  all();
  let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(all, 150); });
})();
