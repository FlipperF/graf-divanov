{
  const cards = [...document.querySelectorAll(".company-scenes-content > .company-scene")];
  const motion = window.matchMedia("(min-width: 761px) and (min-height: 630px) and (prefers-reduced-motion: no-preference)");
  const backCards = cards.slice(0, -1);
  let frame = 0;

  function updateStack() {
    frame = 0;
    const tops = cards.map((card) => card.getBoundingClientRect().top);
    const progress = backCards.map((card, index) => {
      const next = cards[index + 1];
      const start = tops[index] + card.offsetHeight;
      const end = parseFloat(getComputedStyle(next).top);
      return Math.max(0, Math.min(1, (start - tops[index + 1]) / Math.max(1, start - end)));
    });

    backCards.forEach((card, index) => {
      card.style.setProperty("--scene-scale", 1 - 0.07 * progress[index]);
      card.style.setProperty("--scene-shade", 0.15 * progress[index]);
    });
  }

  function scheduleStackUpdate() {
    if (!frame) frame = requestAnimationFrame(updateStack);
  }

  function updateMotion() {
    if (motion.matches) {
      window.addEventListener("scroll", scheduleStackUpdate, { passive: true });
      window.addEventListener("resize", scheduleStackUpdate);
      scheduleStackUpdate();
    } else {
      window.removeEventListener("scroll", scheduleStackUpdate);
      window.removeEventListener("resize", scheduleStackUpdate);
      cancelAnimationFrame(frame);
      frame = 0;
      backCards.forEach((card) => {
        card.style.removeProperty("--scene-scale");
        card.style.removeProperty("--scene-shade");
      });
    }
  }

  motion.addEventListener("change", updateMotion);
  updateMotion();
}
