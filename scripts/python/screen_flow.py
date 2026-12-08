import argparse
import json
import re
from pathlib import Path

HREF = re.compile(r'href="#([^"]*)"')
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*\Z")
PAGES = [("flow", "Where each tap goes"), ("screens", "Screens"), ("parts", "Parts and states"),
         ("spec", "Spec: layout, spacing, radius")]

INDEX_CSS = """body{margin:0;background:var(--canvas);color:var(--fg)}
.sf-bar{position:sticky;top:0;z-index:10;display:flex;flex-wrap:wrap;gap:8px 28px;align-items:baseline;padding:14px 48px;background:var(--canvas);border-bottom:1px solid var(--border)}
.sf-bar h1{margin:0;font-size:17px}
.sf-bar nav{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px}
.sf-sec{padding:0 0 48px;scroll-margin-top:52px}
.sf-tools{display:flex;flex-wrap:wrap;gap:10px 22px;align-items:center;padding:20px 48px 0;font-size:13.5px;color:var(--muted)}
.sf-tools label{display:flex;gap:6px;align-items:center;color:var(--fg)}
.sf-zoombar{display:flex;gap:4px}
.sf-zoombar button{font:inherit;color:var(--fg);background:none;border:1px solid var(--border);border-radius:6px;padding:3px 10px;min-width:34px;cursor:pointer}
#sf-z100{min-width:62px;font-variant-numeric:tabular-nums}
.sf-key{display:flex;gap:6px;align-items:center}
.sf-key svg{margin-left:10px}
.sf-hint{flex-basis:100%}
.sf-mapwrap{position:relative;overflow:hidden;height:calc(100vh - 170px);min-height:420px;margin:14px 48px 0;border:1px solid var(--border);border-radius:8px;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none}
.sf-mapwrap:focus-visible{outline:2px solid var(--accent)}
.sf-mapwrap.sf-dragging{cursor:grabbing}
.sf-map{position:absolute;left:0;top:0;width:max-content;transform-origin:0 0}
.sf-wires{position:absolute;left:0;top:0;z-index:5;pointer-events:none;overflow:visible}
.sf-line{display:flex;gap:160px;align-items:flex-start}
.sf-line+.sf-line{margin-top:160px}
.sf-row{flex:none;width:max-content;padding:36px 44px 48px;border:1px solid var(--border);border-radius:16px;background:color-mix(in srgb,var(--fg) 3%,transparent)}
.sf-labels{position:absolute;inset:0;overflow:hidden;pointer-events:none}
.sf-labels h2{position:absolute;left:0;top:0;margin:0;font-size:15px;font-weight:600;white-space:nowrap}
.sf-flowname{all:unset;pointer-events:auto;cursor:pointer;color:var(--fg);padding:2px 0 8px}
.sf-flowname:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
body:has(.sf-frame:target) .sf-labels{display:none}
.sf-grid{display:grid;column-gap:150px;row-gap:56px;align-items:start}
.sf-frame{margin:0;flex:none}
.sf-frame figcaption{display:flex;gap:14px;align-items:baseline;margin-bottom:10px;font-size:14px;color:var(--muted)}
.sf-pin{all:unset;cursor:pointer;color:var(--fg);font-weight:600}
.sf-pin:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.sf-frame.sf-pinned .sf-pin{color:var(--accent)}
.sf-frame:not(:target) .sf-screen{cursor:pointer}
.sf-screen{position:relative;isolation:isolate;width:var(--w);height:var(--h);overflow:hidden;box-shadow:0 0 0 1px var(--border)}
.sf-frame.sf-on .sf-screen{box-shadow:0 0 0 2px var(--accent)}
.sf-frame.sf-on a.hot{outline:2px solid var(--accent);outline-offset:1px}
.sf-w{fill:none;stroke:var(--accent);stroke-width:2;opacity:.4}
.sf-k-back{stroke:var(--muted);stroke-dasharray:7 6}
.sf-k-auto{stroke-dasharray:1 6;stroke-linecap:round;stroke-width:2.5}
.sf-dot{fill:var(--accent);opacity:.6}
.sf-dot.sf-k-back{fill:var(--muted)}
.sf-lab{display:none}
.sf-lab rect{fill:var(--canvas);stroke:var(--accent)}
.sf-lab text{fill:var(--fg);font-size:13px}
.sf-focusing .sf-w,.sf-focusing .sf-dot{opacity:.06}
.sf-focusing .sf-out{opacity:1;stroke-width:3}
.sf-focusing .sf-dot.sf-out{opacity:1}
.sf-focusing .sf-in{opacity:.8}
.sf-focusing .sf-lab.sf-out{display:inline}
.sf-dup{display:none}
.sf-focusing .sf-dup.sf-out{display:inline}
.sf-map.no-back .sf-k-back,.sf-map.no-wires .sf-wires{display:none}
.sf-close{display:none}
.sf-frame:target{position:fixed;inset:0;z-index:100;display:flex;flex-direction:column;align-items:center;justify-content:safe center;overflow:auto;padding:24px;box-sizing:border-box;background:rgba(0,0,0,0.78)}
.sf-frame:target .sf-play{display:none}
.sf-frame:target .sf-close{display:inline}
body:has(.sf-frame:target){overflow:hidden}
body:has(.sf-frame:target) .sf-map{transform:none!important}
body:has(.sf-frame:target) .sf-mapwrap{touch-action:auto}
body:has(.sf-frame:target) .sf-wires{display:none}
.sf-sheets{display:flex;flex-direction:column;gap:48px;padding:48px 48px 0;overflow-x:auto}
.sf-sheets>div{position:relative;isolation:isolate;flex:none;width:var(--pw)}
@media (max-width:600px){.sf-bar,.sf-tools{padding-left:16px;padding-right:16px}.sf-mapwrap{margin:12px 16px 0}.sf-sheets{padding:24px 16px 0}}"""

INDEX_JS = r"""(() => {
  const map = document.querySelector(".sf-map"), svg = map.querySelector(".sf-wires"), NS = "http://www.w3.org/2000/svg";
  const data = JSON.parse(document.getElementById("sf-data").textContent);
  const frames = {};
  map.querySelectorAll(".sf-frame").forEach(f => { frames[f.id] = f; });
  const wrap = map.parentElement, pct = document.getElementById("sf-z100");
  const playing = () => !!document.querySelector(".sf-frame:target");
  let pinned = null;
  const add = (name, attrs, parent) => {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e);
    return e;
  };
  let s = 1, tx = 0, ty = 0, fitted = true;
  const MIN = 0.05, MAX = 4;
  const flows = [...map.querySelectorAll(".sf-row")], names = [...wrap.querySelectorAll(".sf-labels h2")];
  function apply() {
    map.style.transform = `translate(${tx}px,${ty}px) scale(${s})`;
    names.forEach((n, i) => { n.style.transform = `translate(${tx + flows[i].offsetLeft * s}px,${ty + flows[i].offsetTop * s}px) translateY(-100%)`; });
    pct.textContent = Math.round(s * 100) + "%";
  }
  function zoomAt(ns, cx, cy) {
    ns = Math.min(MAX, Math.max(MIN, ns));
    tx = cx - (cx - tx) * ns / s; ty = cy - (cy - ty) * ns / s; s = ns; fitted = false; apply();
  }
  const zoomCenter = ns => zoomAt(ns, wrap.clientWidth / 2, wrap.clientHeight / 2);
  function fitTo(x, y, w, h) {
    const pad = 40, W = wrap.clientWidth, H = wrap.clientHeight;
    s = Math.min(MAX, Math.max(MIN, Math.min((W - 2 * pad) / w, (H - 2 * pad) / h)));
    tx = (W - w * s) / 2 - x * s; ty = (H - h * s) / 2 - y * s; apply();
  }
  function fitAll() { fitTo(0, 0, map.offsetWidth, map.offsetHeight); fitted = true; }
  const fitBox = e => { fitTo(e.offsetLeft, e.offsetTop, e.offsetWidth, e.offsetHeight); fitted = false; };
  function fitScreen(id) {
    const f = frames[id];
    if (!f) return fitAll();
    fitTo(f.offsetLeft, f.offsetTop, f.offsetWidth, f.offsetHeight); fitted = false;
  }
  let stale = false;
  function draw() {
    if (playing()) { stale = true; return; }
    stale = false;
    const o = map.getBoundingClientRect();
    const box = e => { const r = e.getBoundingClientRect(); return { x: (r.left - o.left) / s, y: (r.top - o.top) / s, w: r.width / s, h: r.height / s }; };
    svg.replaceChildren();
    svg.setAttribute("width", map.offsetWidth);
    svg.setAttribute("height", map.offsetHeight);
    const defs = add("defs", {});
    for (const [kind, color] of [["tap", "var(--accent)"], ["auto", "var(--accent)"], ["back", "var(--muted)"]]) {
      const m = add("marker", { id: "sf-ah-" + kind, viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto" }, defs);
      add("path", { d: "M0,0 L10,5 L0,10 z", style: "fill:" + color }, m);
    }
    const wires = [], rank = { tap: 0, auto: 1, back: 2 }, seen = new Set();
    const path = (e, root) => { const p = []; for (; e !== root; e = e.parentElement) p.push([...e.parentElement.children].indexOf(e)); return p.join("."); };
    for (const f of map.querySelectorAll(".sf-frame")) {
      const id = f.id, scr = f.querySelector(".sf-screen"), sb = box(scr), byTarget = {}, flow = flows.indexOf(f.closest(".sf-row"));
      for (const w of data[id] || []) {
        const i = (byTarget[w.to] ||= { kind: w.kind, labels: [] });
        i.labels.push(w.label);
        if (rank[w.kind] < rank[i.kind]) i.kind = w.kind;
      }
      for (const a of scr.querySelectorAll("a.hot")) {
        const t = a.getAttribute("href").slice(1), info = byTarget[t];
        if (!info || t === id || !frames[t]) continue;
        const key = [flow, t, info.labels.join(" / "), path(a, scr)].join("|"), dup = info.kind === "tap" && seen.has(key);
        seen.add(key);
        const tb = box(frames[t].querySelector(".sf-screen"));
        let hs = box(a);
        if (hs.w * hs.h > 0.8 * sb.w * sb.h) hs = { x: sb.x, y: sb.y + sb.h / 2, w: sb.w, h: 0 };
        const sameCol = Math.abs(tb.x - sb.x) < 1, right = sameCol || tb.x + tb.w / 2 > hs.x + hs.w / 2;
        const sx = right ? hs.x + hs.w : hs.x, sy = hs.y + hs.h / 2;
        const side = !sameCol && tb.x > sb.x ? "L" : "R";
        wires.push({ s: id, t, info, sx, sy, right, tb, side, dup });
      }
    }
    const groups = {};
    wires.forEach((w, i) => (groups[w.dup ? i : w.t + w.side] ||= []).push(w));
    for (const g of Object.values(groups)) {
      const tb = g[0].tb;
      g.sort((a, b) => a.sy - b.sy);
      g.forEach((w, i) => {
        w.tx = w.side === "L" ? tb.x : tb.x + tb.w;
        w.ty = g.length === 1 ? Math.min(Math.max(w.sy, tb.y + 40), tb.y + tb.h - 40) : tb.y + 60 + (i + 0.5) * (tb.h - 120) / g.length;
      });
    }
    for (const w of wires) {
      const { s, t, info, sx, sy, tx, ty, side } = w;
      const c = Math.max(60, Math.abs(tx - sx) / 2), cx = side === "L" ? tx - c : tx + c;
      const d = `M${sx},${sy} C${sx + (w.right ? c : -c)},${sy} ${cx},${ty} ${tx},${ty}`;
      const ids = { "data-from": s, "data-to": t }, k = `sf-k-${info.kind}${w.dup ? " sf-dup" : ""}`;
      const p = add("path", { d, class: `sf-w ${k}`, "marker-end": `url(#sf-ah-${info.kind})`, ...ids });
      add("circle", { cx: sx, cy: sy, r: 4.5, class: `sf-dot ${k}`, ...ids });
      const mid = p.getPointAtLength(p.getTotalLength() / 2), text = info.labels.join(" / ");
      const g = add("g", { class: `sf-lab ${k}`, ...ids }), wdt = text.length * 7 + 18;
      add("rect", { x: mid.x - wdt / 2, y: mid.y - 13, width: wdt, height: 26, rx: 13 }, g);
      add("text", { x: mid.x, y: mid.y + 4.5, "text-anchor": "middle" }, g).textContent = text;
    }
    if (fitted) fitAll(); else apply();
  }
  function focus(id) {
    map.classList.toggle("sf-focusing", !!id);
    svg.querySelectorAll("[data-from]").forEach(n => {
      n.classList.toggle("sf-out", n.dataset.from === id);
      n.classList.toggle("sf-in", n.dataset.to === id && n.dataset.from !== id);
    });
    for (const k in frames) frames[k].classList.toggle("sf-on", k === id);
  }
  map.addEventListener("mouseover", e => { if (!pinned) { const f = e.target.closest(".sf-frame"); focus(f && f.id); } });
  map.addEventListener("mouseleave", () => { if (!pinned) focus(null); });
  function pin(id) {
    pinned = id;
    for (const k in frames) frames[k].classList.toggle("sf-pinned", k === id);
    focus(id);
  }
  let drag = null, moved = false, over = false;
  wrap.addEventListener("pointerenter", () => { over = true; });
  wrap.addEventListener("pointerleave", () => { over = false; });
  wrap.addEventListener("dragstart", e => e.preventDefault());
  wrap.addEventListener("pointerdown", e => {
    if (playing() || e.button === 2) return;
    if (e.button === 1) e.preventDefault();
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, tx, ty }; moved = false;
  });
  wrap.addEventListener("pointermove", e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!moved && Math.hypot(dx, dy) < 4) return;
    if (!moved) { moved = true; wrap.setPointerCapture(e.pointerId); wrap.classList.add("sf-dragging"); }
    tx = drag.tx + dx; ty = drag.ty + dy; fitted = false; apply();
  });
  const endDrag = () => { drag = null; wrap.classList.remove("sf-dragging"); };
  wrap.addEventListener("pointerup", endDrag);
  wrap.addEventListener("pointercancel", endDrag);
  wrap.addEventListener("wheel", e => {
    if (playing()) return;
    e.preventDefault();
    const k = e.deltaMode === 1 ? 16 : 1, r = wrap.getBoundingClientRect();
    let dx = e.deltaX * k, dy = e.deltaY * k;
    if (e.ctrlKey || e.metaKey) return zoomAt(s * Math.exp(-Math.max(-50, Math.min(50, dy)) * 0.006), e.clientX - r.left, e.clientY - r.top);
    if (e.shiftKey && !dx) [dx, dy] = [dy, 0];
    tx -= dx; ty -= dy; fitted = false; apply();
  }, { passive: false });
  let g0 = 1;
  wrap.addEventListener("gesturestart", e => { if (!playing()) { e.preventDefault(); g0 = s; } });
  wrap.addEventListener("gesturechange", e => {
    if (playing()) return;
    e.preventDefault();
    const r = wrap.getBoundingClientRect();
    zoomAt(g0 * e.scale, e.clientX - r.left, e.clientY - r.top);
  });
  wrap.addEventListener("scroll", () => {
    if (!playing()) { tx -= wrap.scrollLeft; ty -= wrap.scrollTop; fitted = false; apply(); }
    wrap.scrollLeft = 0; wrap.scrollTop = 0;
  });
  wrap.addEventListener("click", e => {
    if (playing() || e.target.closest(".sf-play")) return;
    const name = e.target.closest(".sf-flowname");
    if (name) { if (!moved) fitBox(flows[name.dataset.flow]); moved = false; return; }
    const f = e.target.closest(".sf-frame");
    if (f) e.preventDefault();
    if (moved) { moved = false; return; }
    pin(f && f.id);
  });
  document.getElementById("sf-zout").addEventListener("click", () => zoomCenter(s / 1.5));
  document.getElementById("sf-zin").addEventListener("click", () => zoomCenter(s * 1.5));
  pct.addEventListener("click", () => zoomCenter(1));
  document.getElementById("sf-zfit").addEventListener("click", fitAll);
  document.addEventListener("keydown", e => {
    if (playing()) return;
    if (e.key === "Escape" && pinned) return pin(null);
    if (!over && !wrap.contains(document.activeElement)) return;
    const ui = e.target.closest && e.target.closest("button, a, input, select, textarea");
    if (ui && (e.code === "Space" || e.key.startsWith("Arrow"))) return;
    const mod = e.metaKey || e.ctrlKey, step = e.shiftKey ? 240 : 60;
    const act = e.shiftKey && !mod && e.code === "Digit1" ? fitAll
      : e.shiftKey && !mod && e.code === "Digit2" ? () => fitScreen(pinned)
      : e.shiftKey && !mod && e.code === "Digit0" ? () => zoomCenter(1)
      : (e.shiftKey || mod) && (e.code === "Equal" || e.code === "NumpadAdd") ? () => zoomCenter(s * 1.5)
      : (e.shiftKey || mod) && (e.code === "Minus" || e.code === "NumpadSubtract") ? () => zoomCenter(s / 1.5)
      : mod ? null
      : e.key === "ArrowLeft" ? () => { tx += step; fitted = false; apply(); }
      : e.key === "ArrowRight" ? () => { tx -= step; fitted = false; apply(); }
      : e.key === "ArrowUp" ? () => { ty += step; fitted = false; apply(); }
      : e.key === "ArrowDown" ? () => { ty -= step; fitted = false; apply(); }
      : e.code === "Space" ? () => {}
      : null;
    if (act) { e.preventDefault(); act(); }
  });
  document.getElementById("sf-show").addEventListener("change", e => map.classList.toggle("no-wires", !e.target.checked));
  document.getElementById("sf-back").addEventListener("change", e => map.classList.toggle("no-back", !e.target.checked));
  window.addEventListener("resize", () => { if (fitted) fitAll(); });
  window.addEventListener("load", draw);
  window.addEventListener("hashchange", () => { if (stale) draw(); });
  draw();
})();
"""


def pack(sizes, gap, aspect=1.75):
    best = None
    for limit in sorted({sum(w for w, _ in sizes[i:j]) + gap * (j - i - 1) for i in range(len(sizes)) for j in range(i + 1, len(sizes) + 1)}):
        lines, width = [[]], 0
        for k, (w, _) in enumerate(sizes):
            if lines[-1] and width + gap + w > limit:
                lines.append([])
            width = w if not lines[-1] else width + gap + w
            lines[-1].append(k)
        W = max(sum(sizes[k][0] for k in l) + gap * (len(l) - 1) for l in lines)
        H = sum(max(sizes[k][1] for k in l) for l in lines) + gap * (len(lines) - 1)
        score = abs((W / H) / aspect - 1) if W > H * aspect else abs(aspect / (W / H) - 1)
        if best is None or score < best[0]:
            best = (score, lines)
    return best[1]


class Mock:
    def __init__(self, name, title, colors, font, css, created, size=(390, 844), sheet_width=1200):
        assert "sf-" not in css, "css styles the screens and sheets; the flow map's sf- classes belong to the page"
        self.name, self.title, self.c, self.font, self.css, self.created = name, title, colors, font, css, created
        self.w, self.h = size
        self.pw = sheet_width
        self.screens = {}
        self.sheets = {"parts": [], "spec": []}
        self.ids = {"Main"}

    def _new_id(self, id):
        assert ID.match(id) and not id.startswith("sf-"), f"bad id {id!r}: letters, digits and '-', not starting with sf-"
        assert id not in self.ids, f"id {id!r} used twice (Main is the tap table)"
        self.ids.add(id)

    def screen(self, id, title, root, links):
        self._new_id(id)
        for l in links:
            drawn = isinstance(l[1], str) and l[1].startswith("#")
            assert (drawn and (len(l) == 2 or (len(l) == 3 and l[2] == "back"))) or (l[1] is None and len(l) == 3), (id, l)
        self.screens[id] = (title, root, links)

    def sheet(self, id, title, root, height, page):
        assert page in self.sheets, page
        self._new_id(id)
        self.sheets[page].append((id, title, root, height))

    def build(self, flows, gen_file):
        ap = argparse.ArgumentParser(description="Write index.html beside gen.py; optionally a Claude Design canvas.")
        ap.add_argument("--canvas", type=Path, metavar="DIR", help="also write DIR/project/*.dc.html and canvas.json")
        args = ap.parse_args()
        self._check(flows)
        out = Path(gen_file).resolve().parent
        flow = self._flow()
        (out / "index.html").write_text(self._index(flows, flow[0]), encoding="utf-8")
        unlinked = self._check_plan(out.parent / "plan.md")
        if args.canvas:
            self._canvas(flows, flow, args.canvas / "project")
        linked = sum(1 for _, _, ls in self.screens.values() for l in ls if l[1])
        print(f"{len(self.screens)} screens, {len(self.sheets['parts'])} part sheets, {len(self.sheets['spec'])} spec sheets, "
              f"{linked} linked transitions, {self._not_drawn()} not drawn")
        print(f"wrote {out / 'index.html'}" + (f" and {args.canvas / 'project'}" if args.canvas else ""))
        if unlinked is None:
            print("no plan.md next to mock/: Mock links not checked")
        elif unlinked:
            print("plan.md Screens rows without a mock link (fine for system UI):", "; ".join(unlinked))

    def _not_drawn(self):
        return sum(1 for _, _, ls in self.screens.values() for l in ls if not l[1])

    def _check(self, flows):
        drawn = {(s, t) for s, (_, root, _) in self.screens.items() for t in HREF.findall(root)}
        listed = {(s, l[1][1:]) for s, (_, _, ls) in self.screens.items() for l in ls if l[1]}
        assert drawn == listed, {"drawn, not in the table": sorted(drawn - listed), "in the table, not drawn": sorted(listed - drawn)}
        missing = sorted({t for _, t in drawn} - set(self.screens))
        assert not missing, f"links to screens that do not exist: {missing}"
        for page, sheets in self.sheets.items():
            for id, _, root, _ in sheets:
                assert 'class="hot"' not in root and not HREF.search(root), f"{page} sheet {id} has a link; sheets stay inert"
        for title, grid in flows:
            assert isinstance(grid, list) and grid and all(isinstance(r, list) and any(r) for r in grid) and all(
                n is None or isinstance(n, str) for r in grid for n in r), (
                f"flow {title!r}: a grid is a list of rows, each a list of screen ids or None, with a screen in every row")
        placed = [n for _, grid in flows for r in grid for n in r if n]
        twice = sorted({n for n in placed if placed.count(n) > 1})
        assert not twice and set(placed) == set(self.screens), {
            "in two cells": twice, "in no flow": sorted(set(self.screens) - set(placed)), "not a screen": sorted(set(placed) - set(self.screens))}

    def _flow(self):
        c, rows = self.c, []
        for src, (stitle, _, links) in self.screens.items():
            for k, l in enumerate(links):
                tap, dst = l[0], l[1]
                s = f'<a href="#{src}" style="color:{c["fg"]};font-weight:600;text-decoration:none">{stitle}</a>' if k == 0 else ""
                d = (f'<a href="{dst}" style="color:{c["accent"]}">{self.screens[dst[1:]][0]}</a>' if dst
                     else f'<span style="color:{c["muted"]}">{l[2]} (not drawn)</span>')
                rows.append(f'<tr style="border-top:1px solid {c["border"] if k == 0 else "transparent"}"><td style="padding:9px 16px 9px 0;vertical-align:top;white-space:nowrap">{s}</td>'
                            f'<td style="padding:9px 16px 9px 0;color:{c["muted"]}">{tap}</td><td style="padding:9px 0">{d}</td></tr>')
        fh = 300 + 40 * len(rows)
        root = (f'<div style="width:{self.pw}px;height:{fh}px;box-sizing:border-box;background:{c["canvas"]};color:{c["fg"]};font-family:{self.font};padding:48px">'
                f'<h1 style="margin:0;font-size:32px;letter-spacing:-0.02em">Where each tap goes</h1>'
                f'<p style="margin:8px 0 24px;color:{c["muted"]};font-size:15px;max-width:72ch">Every control on every screen, and the screen it opens. '
                f'Names link to the screens; Play on a screen taps through the same paths. Rows marked “by itself” are what the app does without a tap; '
                f'in Play, tapping anywhere on those screens moves on.</p>'
                f'<table style="border-collapse:collapse;font-size:15px;width:100%"><thead><tr style="text-align:left;color:{c["muted"]};font-size:13px">'
                f'<th style="padding:0 16px 8px 0;font-weight:500">Screen</th><th style="padding:0 16px 8px 0;font-weight:500">Tap</th><th style="padding:0 0 8px;font-weight:500">Opens</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table></div>')
        return root, fh

    def _wires(self):
        out = {}
        for s, (_, _, links) in self.screens.items():
            for l in links:
                if l[1]:
                    kind = "back" if len(l) == 3 else "auto" if "by itself" in l[0] else "tap"
                    out.setdefault(s, []).append({"to": l[1][1:], "label": l[0], "kind": kind})
        return json.dumps(out, ensure_ascii=False).replace("</", "<\\/")

    def _index(self, flows, flow_root):
        c = self.c
        hexc = c["canvas"].lstrip("#")
        dark = len(hexc) == 6 and sum(int(hexc[i:i + 2], 16) for i in (0, 2, 4)) < 3 * 128
        css = (f':root{{color-scheme:{"dark" if dark else "light"};--canvas:{c["canvas"]};--fg:{c["fg"]};--muted:{c["muted"]};--accent:{c["accent"]};--border:{c["border"]};'
               f'--w:{self.w}px;--h:{self.h}px;--pw:{self.pw}px}}\nhtml{{font-family:{self.font}}}\n{self.css}\n{INDEX_CSS}')
        def cell(n):
            if n is None:
                return "<div></div>"
            return (f'<figure class="sf-frame" id="{n}"><figcaption><button class="sf-pin" type="button" data-id="{n}">{self.screens[n][0]}</button>'
                    f'<a class="sf-play" href="#{n}">Play</a><a class="sf-close" href="#sf-screens">Close</a></figcaption>'
                    f'<div class="sf-screen">{self.screens[n][1]}</div></figure>')
        def section(i):
            title, grid = flows[i]
            cols = max(len(r) for r in grid)
            return (f'<div class="sf-row" aria-label="{title}"><div class="sf-grid" style="grid-template-columns:repeat({cols},var(--w))">'
                    + "".join(cell(n) for r in grid for n in r + [None] * (cols - len(r))) + "</div></div>")
        sizes = [(len(max(g, key=len)) * (self.w + 150) - 150 + 90, len(g) * (self.h + 88) - 56 + 86) for _, g in flows]
        strips = "".join('<div class="sf-line">' + "".join(section(i) for i in line) + "</div>" for line in pack(sizes, 160))
        labels = "".join(f'<h2><button class="sf-flowname" type="button" data-flow="{i}">{t}</button></h2>' for i, (t, _) in enumerate(flows))
        sheets = {p: "".join(f'<div id="{id}">{root}</div>' for id, _, root, _ in s) for p, s in self.sheets.items()}
        nav = [("sf-screens", "Flow map"), ("sf-flow", "Where each tap goes")] + [
            (f"sf-{p}", t) for p, t in PAGES[2:] if self.sheets[p]]
        tools = ('<div class="sf-tools"><label><input type="checkbox" id="sf-show" checked> Arrows</label>'
                 '<label><input type="checkbox" id="sf-back"> Back and close</label>'
                 '<span class="sf-zoombar"><button type="button" id="sf-zout" aria-label="Zoom out" title="Zoom out (Shift+-)">−</button>'
                 '<button type="button" id="sf-z100" title="Zoom to 100% (Shift+0)">100%</button>'
                 '<button type="button" id="sf-zin" aria-label="Zoom in" title="Zoom in (Shift+=)">+</button>'
                 '<button type="button" id="sf-zfit" title="Zoom to fit (Shift+1)">Fit</button></span>'
                 '<span class="sf-key"><svg width="34" height="8" aria-hidden="true"><line x1="0" y1="4" x2="34" y2="4" class="sf-w sf-k-tap"></line></svg>tap'
                 '<svg width="34" height="8" aria-hidden="true"><line x1="0" y1="4" x2="34" y2="4" class="sf-w sf-k-back"></line></svg>back or close'
                 '<svg width="34" height="8" aria-hidden="true"><line x1="0" y1="4" x2="34" y2="4" class="sf-w sf-k-auto"></line></svg>by itself</span>'
                 '<span class="sf-hint">Drag or scroll to move; pinch or ⌘/Ctrl + scroll to zoom. Shift+1 fits everything, Shift+2 the selected screen, Shift+0 is 100%. '
                 'Click a flow\'s name to zoom to it. Each arrow starts at the control you tap; a control that repeats on the screens of a flow shows its arrow on the first of them. Point at a screen to follow its arrows; click it to keep them, and click empty space or press Esc to let go. '
                 'Play opens a screen alone to tap through.</span></div>')
        body = (f'<section class="sf-sec" id="sf-screens">{tools}<div class="sf-mapwrap" tabindex="0" aria-label="Flow map"><div class="sf-map no-back">'
                f'<svg class="sf-wires" aria-hidden="true"></svg>{strips}</div><div class="sf-labels">{labels}</div></div></section>'
                f'<section class="sf-sec" id="sf-flow"><div class="sf-sheets"><div>{flow_root}</div></div></section>'
                + "".join(f'<section class="sf-sec" id="sf-{p}"><div class="sf-sheets">{sheets[p]}</div></section>'
                          for p in ("parts", "spec") if self.sheets[p]))
        return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{self.title}</title>\n'
                f'<style>\n{css}\n</style>\n</head>\n<body>\n'
                f'<header class="sf-bar"><h1>{self.title}</h1><nav>'
                + "".join(f'<a href="#{i}">{t}</a>' for i, t in nav)
                + f'</nav></header>\n<main>{body}</main>\n'
                f'<script type="application/json" id="sf-data">{self._wires()}</script>\n'
                f'<script>\n{INDEX_JS}</script>\n</body>\n</html>\n')

    def _check_plan(self, plan):
        if not plan.exists():
            return None
        m = re.search(r"^## Screens[^\n]*\n(.*?)(?=^## |\Z)", plan.read_text(encoding="utf-8"), re.M | re.S)
        assert m, f"{plan}: no '## Screens' section; add one whose Mock column links mock/index.html#<screen id>"
        bad = sorted(set(re.findall(r"index\.html#([A-Za-z0-9-]+)", m[1])) - set(self.screens))
        assert not bad, f"{plan}: the Mock column links screens that do not exist: {bad}"
        rows = [r for r in m[1].splitlines() if r.startswith("|") and not set(r) <= set("|-: ")][1:]
        return [r.split("|")[1].strip() for r in rows if "index.html#" not in r]

    def _page(self, title, root, w, h):
        return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
{self.css}
</style>
</helmet>
{root}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
"""

    def _canvas(self, flows, flow, out):
        out.mkdir(parents=True, exist_ok=True)
        fl_root, fh = flow
        files = {"Main": (f"{self.name}: where each tap goes", fl_root, self.pw, fh)}
        files.update({i: (f"{self.name}: {t}", r, self.w, self.h) for i, (t, r, _) in self.screens.items()})
        for sheets in self.sheets.values():
            files.update({i: (f"{self.name}: {t}", r, self.pw, h) for i, t, r, h in sheets})
        for i, (title, root, w, h) in files.items():
            root = HREF.sub(lambda m: f'href="{m[1]}.dc.html"', root)
            (out / f"{i}.dc.html").write_text(self._page(title, root, w, h), encoding="utf-8")

        boards = {"Main.dc.html": {"x": 0, "y": 0, "w": self.pw, "h": fh, "page": "flow", "title": "Where each tap goes", "is_interactive": True}}
        order, notes = ["Main.dc.html"], {}
        sizes = [(len(max(g, key=len)) * (self.w + 80) - 80, len(g) * (self.h + 160) - 160) for _, g in flows]
        y = 0
        for line in pack(sizes, 400):
            x = 0
            for i in line:
                title, grid = flows[i]
                notes[f"row{i}"] = {"x": x, "y": y - 260, "text": title, "kind": "title1", "maxW": sizes[i][0], "page": "screens"}
                for k, r in enumerate(grid):
                    for j, n in enumerate(r):
                        if n:
                            boards[f"{n}.dc.html"] = {"x": x + j * (self.w + 80), "y": y + k * (self.h + 160), "w": self.w, "h": self.h,
                                                      "page": "screens", "title": self.screens[n][0], "is_interactive": True}
                            order.append(f"{n}.dc.html")
                x += sizes[i][0] + 400
            y += max(sizes[i][1] for i in line) + 400
        for page, sheets in self.sheets.items():
            y = 0
            for i in range(0, len(sheets), 2):
                pair = sheets[i:i + 2]
                for j, (n, t, _, h) in enumerate(pair):
                    boards[f"{n}.dc.html"] = {"x": j * (self.pw + 80), "y": y, "w": self.pw, "h": h, "page": page, "title": t}
                    order.append(f"{n}.dc.html")
                y += max(h for _, _, _, h in pair) + 120
        pages = [{"id": p, "name": n} for p, n in PAGES if p in ("flow", "screens") or self.sheets[p]]
        idx = {"v": 3, "createdOnFiles": {"v": 1, "at": self.created}, "title": self.title, "launch": {"view": "canvas", "page": "flow"},
               "pages": pages, "boards": boards, "order": order, "notes": notes, "designSystems": []}
        (out / "canvas.json").write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
