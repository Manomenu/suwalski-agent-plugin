(() => {
  const { lang, notes } = JSON.parse(document.getElementById("suw-notes").textContent);
  const T = { en: { show: "Show notes", hide: "Hide notes", prev: "Previous note", next: "Next note" },
              pl: { show: "Pokaż opisy", hide: "Ukryj opisy", prev: "Poprzedni opis", next: "Następny opis" } }[lang];
  const GAP = 8, MIN_SIDE = 210, CONTROLS = "a,button,input,select,textarea,summary,svg,img,[role=button],[role=radio],[role=checkbox],[role=switch],[role=tab]";

  // A popover, so it stands above everything; home() keeps it outside <body>, or inside an open native modal, which
  // makes the rest of the page inert. Its events stop here, so clicking it closes no dialog of the app.
  const host = document.createElement("div");
  host.id = "suw-notes-layer";
  host.style.cssText = "all:initial;position:fixed;inset:0;z-index:2147483647;pointer-events:none;font:15px/1.35 system-ui,sans-serif";
  const root = host.attachShadow({ mode: "open" });
  root.innerHTML = `<style>
    :host { --pin: #f28c28; }
    * { box-sizing: border-box; }
    svg { position: absolute; inset: 0; width: 100%; height: 100%; }
    svg * { fill: none; stroke: var(--pin); stroke-width: 2.5; stroke-linejoin: round; }
    svg polygon { fill: var(--pin); stroke: none; }
    .note, .sheet { position: absolute; background: #2a2118; color: #fff; border: 2px solid var(--pin); border-radius: 8px; padding: 8px 12px; }
    b { color: var(--pin); margin-right: .5em; }
    button { font: 600 14px/1 system-ui, sans-serif; color: #fff; background: #2a2118; border: 2px solid var(--pin); border-radius: 99px; padding: 10px 14px; cursor: pointer; pointer-events: auto; }
    button:focus-visible { outline: 2px solid #fff; outline-offset: 2px; }
    .toggle { position: absolute; }
    .sheet .toggle { position: static; grid-column: 1 / -1; justify-self: center; }
    .sheet { left: 8px; right: 8px; display: grid; grid-template-columns: auto minmax(0, 1fr) auto; gap: 10px; align-items: center; pointer-events: auto; }
    small { opacity: .7; margin-left: .5em; }
    .bad { position: absolute; left: 8px; top: 8px; }
    [hidden] { display: none !important; }
  </style><svg aria-hidden="true"></svg><div class="notes"></div>
  <div class="sheet" hidden><button class="prev" aria-label="${T.prev}">‹</button><span></span><button class="next" aria-label="${T.next}">›</button></div>
  <button class="toggle" type="button"></button>`;
  host.popover = "manual";
  const home = () => {
    const place = [...document.querySelectorAll("dialog:modal")].pop() || document.documentElement;
    if (host.parentNode === place) return;
    place.append(host);
    host.showPopover();
  };
  home();
  for (const type of ["pointerdown", "mousedown", "touchstart", "click", "focusin"]) host.addEventListener(type, e => e.stopPropagation());
  host.addEventListener("mousedown", e => e.preventDefault());

  const $ = s => root.querySelector(s), svg = $("svg"), list = $(".notes"), sheet = $(".sheet"), toggle = $(".toggle");
  let on = true, current = 0, drawn = "", corner = 0;
  const good = notes.map((note, i) => ({ ...note, n: i + 1 })).filter(note => {
    try { document.querySelector(note.at); return true; } catch {
      const div = noteEl({ n: note.n, text: `✗ ${note.at}` });
      div.classList.add("bad");
      root.append(div);
      return false;
    }
  });

  const modalOf = el => el.closest("dialog[open],[aria-modal=true],[role=dialog]");
  const rendered = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility === "visible"; };
  const reachable = el => {
    if (!rendered(el) || el.closest("[aria-hidden=true],[inert]")) return false;
    const modal = [...document.querySelectorAll("dialog:modal,[aria-modal=true]")].filter(rendered).pop();
    return !modal || modal.contains(el);
  };
  const onTop = el => {
    const seen = box(el.getBoundingClientRect());
    for (let up = el.parentElement; up && up !== document.body; up = up.parentElement) {
      if (getComputedStyle(up).overflow === "visible") continue;
      const clip = up.getBoundingClientRect();
      Object.assign(seen, { l: Math.max(seen.l, clip.left), r: Math.min(seen.r, clip.right), t: Math.max(seen.t, clip.top), b: Math.min(seen.b, clip.bottom) });
    }
    if (seen.l >= seen.r || seen.t >= seen.b) return false;
    return [.5, .1, .9].some(part => {
      const hit = document.elementsFromPoint(seen.l + (seen.r - seen.l) * part, (seen.t + seen.b) / 2).find(e => e !== host);
      return hit && (el.contains(hit) || hit.contains(el));
    });
  };
  const found = () => good.flatMap(note => {
    const el = [...document.querySelectorAll(note.at)].find(reachable);
    return el ? [{ ...note, el }] : [];
  });

  const box = (r, by = 0) => ({ l: r.left - by, t: r.top - by, r: r.right + by, b: r.bottom + by });
  const meet = (a, b) => a.l < b.r && a.r > b.l && a.t < b.b && a.b > b.t;
  const strip = ([x1, y1], [x2, y2]) => ({ l: Math.min(x1, x2) - 3, r: Math.max(x1, x2) + 3, t: Math.min(y1, y2) - 3, b: Math.max(y1, y2) + 3 });

  function obstacles(scope) {
    const boxes = [];
    for (const el of scope.querySelectorAll(CONTROLS)) if (rendered(el)) boxes.push({ ...box(el.getBoundingClientRect()), el, cost: 100 });
    const walk = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT), range = document.createRange();
    while (walk.nextNode()) {
      if (!walk.currentNode.data.trim()) continue;
      range.selectNodeContents(walk.currentNode);
      for (const r of range.getClientRects()) if (r.width && r.height) boxes.push({ ...box(r), el: walk.currentNode.parentElement, cost: 10 });
    }
    return boxes;
  }

  // The way an arrow leaves its element: straight to the side, or first above or below it, whichever crosses the fewest controls and texts.
  function route(el, sides, blocks, used) {
    const f = box(el.getBoundingClientRect(), 6), cx = (f.l + f.r) / 2, cy = (f.t + f.b) / 2;
    const ways = sides.flatMap(side => {
      const from = side.dir > 0 ? f.r : f.l;
      const ways = [{ side, points: [[from, cy], [side.lane, cy]] }];
      for (let d = 12; d <= 60; d += 4) for (const [edge, y] of [[f.b, f.b + d], [f.t, f.t - d]])
        if (y > 4 && y < innerHeight - 4) ways.push({ side, points: [[cx, edge], [cx, y], [side.lane, y]] });
      return ways;
    });
    const others = blocks.filter(o => !el.contains(o.el) && !o.el.contains(el));
    for (const way of ways) {
      const parts = way.points.slice(1).map((p, i) => strip(way.points[i], p)), end = way.points.at(-1)[1];
      way.cost = way.points.length - 2 + Math.abs(way.points.at(-1)[0] - cx) / 2000
        + others.reduce((sum, o) => sum + (parts.some(p => meet(p, o)) ? o.cost : 0), 0)
        + used.filter(u => u.side === way.side && Math.abs(u.points.at(-1)[1] - end) < 7).length * 20;
    }
    return ways.reduce((best, way) => way.cost < best.cost ? way : best);
  }

  const frame = el => { const f = box(el.getBoundingClientRect(), 4); return `<rect x="${f.l}" y="${f.t}" width="${f.r - f.l}" height="${f.b - f.t}" rx="8"/>`; };
  const head = ([x, y], [px, py]) => {
    const dx = Math.sign(px - x), dy = Math.sign(py - y);
    return `<polygon points="${x},${y} ${x + dx * 10 + dy * 5},${y + dy * 10 + dx * 5} ${x + dx * 10 - dy * 5},${y + dy * 10 - dx * 5}"/>`;
  };
  function noteEl(note, side) {
    const div = document.createElement("div"), b = document.createElement("b");
    b.textContent = note.n;
    div.className = "note";
    div.append(b, note.text);
    if (side) Object.assign(div.style, { left: side.left + "px", width: side.width + "px" });
    return div;
  }

  function drawBeside(items) {
    const panelOf = el => modalOf(el) || el.closest("main"), panelEl = items.map(i => panelOf(i.el)).find(Boolean) || document.body;
    const scope = items.every(i => panelEl.contains(i.el)) ? panelEl : document.body, panel = panelEl.getBoundingClientRect();
    const free = [{ dir: 1, room: innerWidth - panel.right }, { dir: -1, room: panel.left }].filter(s => s.room >= MIN_SIDE).map(s => {
      const width = Math.min(300, s.room - 60);
      return { ...s, width, lane: s.dir > 0 ? panel.right + 10 : panel.left - 10, left: s.dir > 0 ? panel.right + 48 : panel.left - 48 - width };
    });
    const blocks = obstacles(scope), controls = usable();
    return [free, ...(free.length > 1 ? free.map(side => [side]) : [])].some(sides => sides.length && drawOn(sides, items, blocks, controls));
  }

  function drawOn(sides, items, blocks, controls) {
    const used = [];
    for (const item of items) used.push(Object.assign(route(item.el, sides, blocks, used), { item }));
    let lines = "";
    list.replaceChildren();
    for (const side of sides) {
      const mine = used.filter(u => u.side === side).sort((a, b) => a.points.at(-1)[1] - b.points.at(-1)[1]);
      const els = mine.map(u => noteEl(u.item, side));
      list.append(...els);
      const heights = els.map(el => el.offsetHeight), tops = [];
      let end = GAP;
      mine.forEach((u, i) => { tops[i] = Math.max(end, u.points.at(-1)[1] - heights[i] / 2); end = tops[i] + heights[i] + GAP; });
      let limit = innerHeight - 60;
      for (let i = els.length - 1; i >= 0; i--) { tops[i] = Math.min(tops[i], limit - heights[i]); limit = tops[i] - GAP; }
      const covers = c => tops.some((top, i) => meet(c, { l: side.left, r: side.left + side.width, t: top, b: top + heights[i] }));
      if (tops[0] < 0 || controls.some(covers)) return false;
      mine.forEach((u, i) => {
        els[i].style.top = tops[i] + "px";
        const [x, y] = u.points.at(-1), to = tops[i] + heights[i] / 2, edge = side.dir > 0 ? side.left : side.left + side.width;
        lines += frame(u.item.el) + `<path d="M${u.points.map(p => p.join(" ")).join("L")}C${x + side.dir * 20} ${y} ${edge - side.dir * 20} ${to} ${edge} ${to}"/>` + head(u.points[0], u.points[1]);
      });
    }
    svg.innerHTML = lines;
    return true;
  }

  function drawSheet(items) {
    current = Math.min(current, items.length - 1);
    const { el, n, text } = items[current], r = el.getBoundingClientRect();
    list.replaceChildren();
    svg.innerHTML = onTop(el) ? frame(el) : "";
    const b = document.createElement("b");
    const place = document.createElement("small");
    b.textContent = n;
    place.textContent = `(${current + 1}/${items.length})`;
    sheet.querySelector("span").replaceChildren(b, text, place);
    sheet.hidden = false;
    sheet.append(toggle);
    const h = sheet.offsetHeight, controls = usable();
    const cost = y => { const at = { l: 8, r: innerWidth - 8, t: y, b: y + h }; return controls.filter(c => meet(at, c)).length + (meet(at, box(r)) ? 100 : 0); };
    const bottom = innerHeight - h - 8;
    sheet.style.top = (cost(bottom) <= cost(8) ? bottom : 8) + "px";
  }

  const usable = () => [...document.querySelectorAll(CONTROLS)].filter(el => rendered(el) && onTop(el)).map(el => box(el.getBoundingClientRect()));

  function placeToggle() {
    toggle.textContent = on ? T.hide : T.show;
    const w = toggle.offsetWidth, h = toggle.offsetHeight, right = innerWidth - w - 8, bottom = innerHeight - h - 8;
    const corners = [[right, bottom], [8, bottom], [right, 8], [8, 8]];
    const controls = usable(), covers = ([x, y]) => controls.some(c => meet({ l: x, t: y, r: x + w, b: y + h }, c));
    if (covers(corners[corner])) corner = Math.max(0, corners.findIndex(c => !covers(c)));
    [toggle.style.left, toggle.style.top] = corners[corner].map(v => v + "px");
  }

  function draw() {
    home();
    const all = on ? found() : [], shown = all.filter(i => onTop(i.el));
    const state = [on, current, innerWidth, innerHeight, ...[...document.querySelectorAll(CONTROLS)].map(el => { const r = el.getBoundingClientRect(); return [r.x, r.y, r.width].join(); }),
      ...all.map(i => { const r = i.el.getBoundingClientRect(); return [i.n, r.x, r.y, r.width, r.height, shown.includes(i)].join(); })].join("|");
    if (state === drawn) return;
    drawn = state;
    root.append(toggle);
    placeToggle();
    sheet.hidden = true;
    if (!shown.length || !drawBeside(shown)) {
      list.replaceChildren();
      svg.innerHTML = "";
      if (all.length && innerWidth) drawSheet(all);
    }
  }

  function step(by) {
    const all = found();
    if (!all.length) return;
    current = (current + by + all.length) % all.length;
    all[current].el.scrollIntoView({ block: "center" });
  }
  toggle.addEventListener("click", () => { on = !on; });
  $(".prev").addEventListener("click", () => step(-1));
  $(".next").addEventListener("click", () => step(1));
  const loop = () => { draw(); requestAnimationFrame(loop); };
  loop();
})();
