// The click script of the week page's "Usage by day" chart; daychart.py puts it into the chart's block.
// Click a segment: its project lights up in every day, and the projects pie selects that slice (by a click on the slice,
// so the pie's own script does the selecting). Click it again, or anywhere else, to clear. Double-click: jump to the
// project's card. The chart follows the pie, so a click on a slice lights up the bars too.
(function () {
  const DOUBLE_CLICK_MS = 450;
  const plot = document.currentScript.parentNode.querySelector(".bc-plot");
  if (!plot) return;
  const segments = [...plot.querySelectorAll(".bc-seg[data-name]")];
  const cardIds = new Map(
    [...document.querySelectorAll('.proj-btn[href^="#"]')].map((a) => [a.textContent.trim(), a.getAttribute("href").slice(1)]),
  );

  // A slice is named "<project>" or "<project> · <person>"; a card only "<project>".
  function cardOf(name) {
    const person = name.lastIndexOf(" · ");
    const id = cardIds.get(name) || (person > 0 && cardIds.get(name.slice(0, person)));
    return id ? document.getElementById(id) : null;
  }

  function followPie() {
    const active = document.querySelector("svg.pie .pie-slice.active[data-name]");
    const name = active && segments.some((s) => s.dataset.name === active.dataset.name) ? active.dataset.name : null;
    plot.toggleAttribute("data-sel", name !== null);
    segments.forEach((s) => s.classList.toggle("on", s.dataset.name === name));
  }

  // after the pie's own click handlers
  document.addEventListener("click", () => setTimeout(followPie), true);

  let lastName = null;
  let lastAt = 0;
  segments.forEach((segment) =>
    segment.addEventListener("click", (event) => {
      event.stopPropagation();
      const name = segment.dataset.name;
      if (name === lastName && Date.now() - lastAt < DOUBLE_CLICK_MS) {
        lastName = null;
        cardOf(name)?.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
      lastName = name;
      lastAt = Date.now();
      const slice = document.querySelector(`svg.pie .pie-slice[data-name="${CSS.escape(name)}"]`);
      slice?.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    }),
  );
})();
