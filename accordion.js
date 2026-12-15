(() => {
  if (typeof Element.prototype.animate !== "function") return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const animations = new WeakMap();

  function setExpanded(group, panel, expanded) {
    const startHeight = group.open ? panel.getBoundingClientRect().height : 0;
    animations.get(group)?.cancel();
    group.toggleAttribute("data-closing", !expanded);
    panel.inert = !expanded;

    function settle() {
      group.open = expanded;
      group.removeAttribute("data-closing");
      panel.style.removeProperty("overflow");
      animations.delete(group);
    }

    if (reducedMotion.matches) {
      settle();
      return;
    }

    // Keep the content rendered until the closing animation finishes.
    group.open = true;
    panel.style.overflow = "hidden";
    const endHeight = expanded ? panel.getBoundingClientRect().height : 0;
    const animation = panel.animate(
      { height: [`${startHeight}px`, `${endHeight}px`] },
      { duration: 240, easing: "cubic-bezier(.23, 1, .32, 1)", fill: "forwards" },
    );
    animations.set(group, animation);
    animation.onfinish = () => {
      if (animations.get(group) !== animation) return;
      animation.cancel();
      settle();
    };
  }

  document.querySelectorAll(".service-price-groups, .company-team-roles").forEach((accordion) => {
    const items = [...accordion.querySelectorAll(":scope > details")].map((group) => {
      const summary = group.querySelector("summary");
      return { group, summary, panel: summary.nextElementSibling };
    });
    let active = items.find(({ group }) => group.open);

    items.forEach((item) => {
      const { group, summary, panel } = item;
      // Native exclusive groups would remove the outgoing panel before it can animate.
      group.removeAttribute("name");
      summary.addEventListener("click", (event) => {
        event.preventDefault();
        const previous = active;
        active = previous === item ? undefined : item;
        if (previous) setExpanded(previous.group, previous.panel, false);
        if (active) setExpanded(group, panel, true);
      });
    });
  });
})();
