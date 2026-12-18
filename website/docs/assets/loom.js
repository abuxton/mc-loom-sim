// Loom diagrams on the website.
//
// <div class="loom-svg" data-src="../assets/diagrams/day01-styled.svg"></div>
//   Inlines a WireViz SVG drawn by tools/restyle.py. Hover or tap a wire to
//   light it up (both halves, either side of the cable) and name its ends.
//
// <div class="loom-wokwi" data-src="../wokwi/day01/diagram.json" data-demo="flasher"></div>
//   Draws a Wokwi diagram.json with the @wokwi/elements parts, so the page shows
//   the same breadboard picture as wokwi.com. data-demo adds a little in-page
//   behaviour (it is not the simulator; the sketch runs on wokwi.com).
(() => {
  const ready = (fn) => (document.readyState === "loading" ? addEventListener("DOMContentLoaded", fn) : fn());

  // ---- WireViz: hoverable wires -------------------------------------------
  async function loomSvg(box) {
    const text = await (await fetch(box.dataset.src)).text();
    box.innerHTML = text.replace(/^[\s\S]*?(<svg)/, "$1");
    const svg = box.querySelector("svg");
    svg.removeAttribute("width");
    svg.removeAttribute("height");
    const caption = document.createElement("p");
    caption.className = "loom-caption";
    caption.textContent = "Hover over or tap a wire to trace it.";
    box.after(caption);
    let pinned = null;

    const keyOf = (el) => [...(el.closest(".wire")?.classList || [])].find((c) => c.startsWith("w-"));
    const show = (key) => {
      svg.classList.toggle("tracing", !!key);
      svg.querySelectorAll(".wire").forEach((w) => w.classList.toggle("on", w.classList.contains(key)));
      const title = key && svg.querySelector(`.${CSS.escape(key)} a`)?.getAttribute("xlink:title");
      caption.textContent = title || "Hover over or tap a wire to trace it.";
    };
    svg.addEventListener("pointerover", (e) => !pinned && show(keyOf(e.target)));
    svg.addEventListener("pointerleave", () => !pinned && show(null));
    svg.addEventListener("click", (e) => {
      e.preventDefault();
      const key = keyOf(e.target);
      pinned = key && key !== pinned ? key : null;
      show(pinned);
    });
  }

  // ---- Wokwi: breadboard picture from diagram.json --------------------------
  async function loomWokwi(box) {
    const diagram = await (await fetch(box.dataset.src)).json();
    await customElements.whenDefined("wokwi-arduino-mega");
    const stage = document.createElement("div");
    stage.className = "wokwi-stage";
    box.append(stage);
    const parts = {};
    for (const p of diagram.parts) {
      const el = p.type.startsWith("wokwi-breadboard") ? breadboard(p.type) : document.createElement(p.type);
      for (const [k, v] of Object.entries(p.attrs || {})) el.setAttribute(k, v);
      Object.assign(el.style, { position: "absolute", left: p.left + "px", top: p.top + "px" });
      stage.append(el);
      parts[p.id] = { el, p };
    }
    await Promise.all(Object.values(parts).map(({ el }) => el.updateComplete));
    // Parts have no size inside a hidden tab, so lay out once the box is visible.
    if (!box.clientWidth) await new Promise((go) => {
      const wait = new ResizeObserver(() => box.clientWidth && (wait.disconnect(), go()));
      wait.observe(box);
    });

    const pin = (ref) => {
      const [id, name] = ref.split(":");
      const { el, p } = parts[id];
      const info = el.pinInfo.find((i) => i.name === name);
      return [p.left + info.x, p.top + info.y];
    };
    const boxes = Object.values(parts).map(({ el, p }) => [p.left, p.top, p.left + el.offsetWidth, p.top + el.offsetHeight]);
    const minX = Math.min(...boxes.map((b) => b[0])) - 10, minY = Math.min(...boxes.map((b) => b[1])) - 10;
    const maxX = Math.max(...boxes.map((b) => b[2])) + 10, maxY = Math.max(...boxes.map((b) => b[3])) + 10;
    stage.style.cssText = `width:${maxX - minX}px;height:${maxY - minY}px`;
    stage.querySelectorAll(":scope > *").forEach((el) => {
      el.style.left = parseFloat(el.style.left) - minX + "px";
      el.style.top = parseFloat(el.style.top) - minY + "px";
    });

    const ns = "http://www.w3.org/2000/svg";
    const wires = document.createElementNS(ns, "svg");
    wires.setAttribute("class", "wokwi-wires");
    wires.setAttribute("viewBox", `${minX} ${minY} ${maxX - minX} ${maxY - minY}`);
    for (const [a, b, colour, route = []] of diagram.connections) {
      if (a.startsWith("$") || b.startsWith("$") || route.includes("$bb")) continue;  // $bb: joined by sitting in the breadboard
      const [x1, y1] = pin(a), [x2, y2] = pin(b);
      if (parts[a.split(":")[0]].el.isBreadboard && parts[b.split(":")[0]].el.isBreadboard) {
        const jumper = document.createElementNS(ns, "path");     // short jumper on the board: straight
        jumper.setAttribute("d", `M${x1},${y1} L${x2},${y2}`);
        jumper.setAttribute("stroke", colour || "#2e7d32");
        wires.append(jumper);
        continue;
      }
      const bend = Math.max(30, Math.abs(x2 - x1) / 2);
      const path = document.createElementNS(ns, "path");
      path.setAttribute("d", `M${x1},${y1} C${x1 + (x2 >= x1 ? bend : -bend) / 2},${y1 - 25} ${x2 - (x2 >= x1 ? bend : -bend) / 2},${y2 - 25} ${x2},${y2}`);
      path.setAttribute("stroke", colour || "#2e7d32");
      wires.append(path);
    }
    stage.append(wires);

    // Scale the stage to the column width.
    const fit = () => {
      const s = Math.min(1, box.clientWidth / (maxX - minX));
      stage.style.transform = `scale(${s})`;
      box.style.height = (maxY - minY) * s + "px";
    };
    new ResizeObserver(fit).observe(box);

    const demo = DEMOS[box.dataset.demo];
    if (demo) demo(Object.fromEntries(Object.entries(parts).map(([id, { el }]) => [id, el])), box);
  }

  // Wokwi's breadboard isn't in @wokwi/elements, so draw one. Full size: 63 columns,
  // rows a-e and f-j either side of the channel, two power rails top and bottom
  // (tn/tp, bp/bn, 50 holes each in groups of 5). Pin names as on wokwi.com:
  // "12t.a" (column 12, top half, row a), "20b.j", "tn.1", "bp.50".
  function breadboard(type) {
    const half = type === "wokwi-breadboard-half", cols = half ? 30 : 63, rail = half ? 25 : 50, P = 9.6;
    const X = (c) => 14 + (c - 1) * P;
    const Y = { tn: 12, tp: 21.6, bp: 165.6, bn: 175.2 };
    "abcde".split("").forEach((r, i) => (Y[r] = 45.6 + i * P));
    "fghij".split("").forEach((r, i) => (Y[r] = 103.2 + i * P));
    const w = X(cols) + 14, h = 188, pins = [];
    for (let c = 1; c <= cols; c++) for (const r of "abcdefghij") pins.push({ name: `${c}${r < "f" ? "t" : "b"}.${r}`, x: X(c), y: Y[r] });
    for (let n = 1; n <= rail; n++) for (const r of ["tn", "tp", "bp", "bn"]) pins.push({ name: `${r}.${n}`, x: X(n + Math.floor((n - 1) / 5) + 1), y: Y[r] });
    const hole = ({ x, y }) => `<rect x="${x - 2.2}" y="${y - 2.2}" width="4.4" height="4.4" rx=".8"/>`;
    const line = (y, c) => `<line x1="8" x2="${w - 8}" y1="${y}" y2="${y}" stroke="${c}" stroke-width="1"/>`;
    const el = document.createElement("div");
    el.isBreadboard = true;
    el.pinInfo = pins;
    el.updateComplete = Promise.resolve();
    el.style.width = w + "px";
    el.style.height = h + "px";
    el.innerHTML = `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="display:block">
      <rect width="${w}" height="${h}" rx="6" fill="#f3f3f0" stroke="#d6d6d0"/>
      <rect x="4" y="${(Y.e + Y.f) / 2 - 3}" width="${w - 8}" height="6" fill="#e2e2dc"/>
      ${line(Y.tn - 7, "#2f6fd1")}${line(Y.tp + 7, "#d33")}${line(Y.bp - 7, "#d33")}${line(Y.bn + 7, "#2f6fd1")}
      <g fill="#3b3b3b">${pins.map(hole).join("")}</g></svg>`;
    return el;
  }

  // In-page stand-ins for the sketches, so the picture does something on the site.
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const DEMOS = {
    flasher({ mega }) {               // day01/bench/flasher: the L LED at 90 flashes a minute
      mega.ledPower = true;
      if (!reduced) setInterval(() => (mega.led13 = !mega.led13), 333);
      else mega.led13 = true;
    },
    indicators({ mega, btnL, btnR, tt }, box) {   // press Left or Right to toggle the tell-tale
      mega.ledPower = true;
      let on = false, timer = null;
      const note = box.parentElement.querySelector(".wokwi-note");
      const toggle = () => {
        on = !on;
        clearInterval(timer);
        tt.value = on;
        if (on && !reduced) timer = setInterval(() => (tt.value = !tt.value), 333);
        if (note) note.textContent = on ? "Tell-tale flashing. Press a button again to cancel." : "Press Left or Right.";
      };
      btnL.addEventListener("button-press", toggle);
      btnR.addEventListener("button-press", toggle);
    },
  };

  const init = () => {
    document.querySelectorAll(".loom-svg[data-src]:not([data-done])").forEach((b) => (b.dataset.done = 1, loomSvg(b)));
    document.querySelectorAll(".loom-wokwi[data-src]:not([data-done])").forEach((b) => (b.dataset.done = 1, loomWokwi(b)));
  };
  // Material for MkDocs emits document$ on every page, including the first.
  if (window.document$?.subscribe) window.document$.subscribe(init);
  else ready(init);
})();
