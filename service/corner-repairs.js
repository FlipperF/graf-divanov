const repairDiagram = document.querySelector(".corner-repair-layout");
const repairMarkers = Array.from(repairDiagram.querySelectorAll(".corner-repair-markers button"), (button) => {
  const detailId = button.getAttribute("aria-controls");
  return {
    button,
    detail: document.getElementById(detailId),
    line: repairDiagram.querySelector(`[data-repair-line="${detailId}"]`),
  };
});

const sealToggle = repairDiagram.querySelector(".corner-repair-seal-toggle");
sealToggle.addEventListener("click", () => {
  const isSpinning = sealToggle.getAttribute("aria-pressed") === "true";
  sealToggle.setAttribute("aria-pressed", String(!isSpinning));
});
sealToggle.hidden = false;

for (const marker of repairMarkers) {
  marker.button.addEventListener("click", () => {
    const selectMarker = marker.button.getAttribute("aria-pressed") === "false";
    for (const { button, detail, line } of repairMarkers) {
      const active = selectMarker && button === marker.button;
      button.setAttribute("aria-pressed", String(active));
      detail.toggleAttribute("data-active", active);
      line.toggleAttribute("data-active", active);
    }
  });
}
