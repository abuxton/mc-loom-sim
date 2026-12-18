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
      const el = document.createElement(p.type);
      for (const [k, v] of Object.entries(p.attrs || {})) el.setAttribute(k, v);
      el.style.cssText = `position:absolute;left:${p.left}px;top:${p.top}px`;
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
    for (const [a, b, colour] of diagram.connections) {
      if (a.startsWith("$") || b.startsWith("$")) continue;
      const [x1, y1] = pin(a), [x2, y2] = pin(b);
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
