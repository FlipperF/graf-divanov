(() => {
  const groups = [...document.querySelectorAll(".service-price-group")];
  if (!groups.length || typeof Element.prototype.animate !== "function") return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const animations = new WeakMap();
  let expandedGroup = groups.find((group) => group.open);

  function setExpanded(group, expanded) {
    const list = group.querySelector("dl");
    const startHeight = group.open ? list.getBoundingClientRect().height : 0;
    animations.get(group)?.cancel();
    group.toggleAttribute("data-closing", !expanded);

    if (reducedMotion.matches) {
      group.open = expanded;
      group.removeAttribute("data-closing");
      animations.delete(group);
      return;
    }

    // Keep the content rendered until the closing animation finishes.
    group.open = true;
    const endHeight = expanded ? list.scrollHeight : 0;
    const animation = list.animate(
      { height: [`${startHeight}px`, `${endHeight}px`] },
      { duration: 230, easing: "cubic-bezier(.25, .75, .25, 1)", fill: "forwards" },
    );
    animations.set(group, animation);
    animation.onfinish = () => {
      if (animations.get(group) !== animation) return;
      group.open = expanded;
      group.removeAttribute("data-closing");
      animation.cancel();
      animations.delete(group);
    };
  }

  groups.forEach((group) => {
    // The native name attribute closes the previous category immediately.
    group.removeAttribute("name");
    group.querySelector("summary").addEventListener("click", (event) => {
      event.preventDefault();
      const previousGroup = expandedGroup;
      expandedGroup = previousGroup === group ? undefined : group;
      if (previousGroup) setExpanded(previousGroup, false);
      if (expandedGroup) setExpanded(expandedGroup, true);
    });
  });
})();
